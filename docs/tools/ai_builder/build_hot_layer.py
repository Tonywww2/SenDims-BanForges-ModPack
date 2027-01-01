"""Compile the installed pack and matching SenDims working tree into a searchable snapshot."""
from collections import Counter
import argparse
import json
from pathlib import Path
import re
import subprocess
import time
from zipfile import ZipFile

from common import (CACHE, CFG, ROOT, VISUAL, compact, inventory, mod_ids, read_json,
                    read_lang, sendims_root, write)
from formats import candidate, clean_code, hooks, json_recipe, mixins, quest, recipe_script, snbt


def revision(root):
    try:
        proc = subprocess.run(["git", "-C", root, "rev-parse", "--short=12", "HEAD"],
                              capture_output=True, text=True)
    except FileNotFoundError:
        return "未记录"
    return proc.stdout.strip() or "未记录"


def build(opts):
    started = time.monotonic()
    sb = sendims_root(opts.sendims)
    release = opts.release or (ROOT / "config/sdbf_version.txt").read_text("utf-8-sig").strip()
    if not re.fullmatch(r"[\w.-]+", release):
        raise ValueError("无法确定整合包版本")
    prism = read_json(ROOT.parent / "mmc-pack.json", {})
    versions = {c["uid"]: c.get("version", c.get("cachedVersion")) for c in prism.get("components", [])}
    mc = versions.get("net.minecraft", CFG["minecraft"])
    forge = versions.get("net.minecraftforge", CFG["forge"])
    if mc != CFG["minecraft"]:
        raise ValueError("游戏版本与 config.toml 不一致，请核对映射与数据路径")
    jars = inventory(opts.rehash)
    records, langs, index, warnings = [], [], [], []
    translations = {}
    source_version = re.search(r"(?m)^mod_version\s*=\s*(\S+)", (sb / "gradle.properties").read_text("utf-8"))[1]
    installed = [n for n, j in jars.items() if "slashblade_sendims" in mod_ids(j)]
    active = {}
    if len(installed) == 1:
        with ZipFile(ROOT / "mods" / installed[0]) as z:
            desc = json.loads(z.read("slashblade_sendims.mixins.json"))
            for side in ("mixins", "client", "server"):
                active.update({desc["package"] + "." + m: side for m in desc.get(side, [])})
        if not any(m["version"] == source_version for m in jars[installed[0]]["mods"]):
            warnings.append(f"特供源码 {source_version} 与 {installed[0]} 版本可能不一致")
    else:
        warnings.append("未能唯一确定已安装的特供模组")

    def record(kind, path, text, **kwargs):
        records.append(dict(kind=kind, path=path, text=text, **kwargs))

    def language(path, key, zh, en):
        if isinstance(zh, str):
            langs.append([zh, candidate(key), en, key, path])
            translations[key] = zh

    for filename, item in jars.items():
        for name, key, zh, en in read_json(CACHE / "lang" / (item["sha256"] + ".json")):
            language("mods/" + filename + "!/" + name, key, zh, en)
        warnings.extend(filename + " " + w for w in item["warnings"])
    resources = [sb / "src/generated/resources", sb / "src/main/resources", ROOT / "kubejs"]
    for base in resources:
        for file in sorted(base.glob("assets/*/lang/zh_cn.json")):
            en = file.with_name("en_us.json")
            english = read_lang(en.read_bytes(), en.name, warnings) if en.is_file() else {}
            for key, value in read_lang(file.read_bytes(), file.name, warnings).items():
                language(relative(file, sb), key, value, english.get(key, ""))
    def cell(value):
        # Java resource strings can contain CRLF, bare CR and Unicode line separators.
        return re.sub(r"[\r\n\v\f\x1c-\x1e\x85\u2028\u2029]", r"\\n",
                      str(value).replace("\r\n", "\n").replace("\t", " "))
    write(CACHE / "dictionary.tsv", "中文\t候选ID\t英文\t翻译键\t来源\n" + "".join(
        "\t".join(map(cell, row)) + "\n" for row in langs))

    for source in ("main", "pack"):
        root = sb / "src" / source / "java"
        for file in sorted(root.rglob("*.java")):
            fqcn = ".".join(file.relative_to(root).with_suffix("").parts)
            path = relative(file, sb)
            src = file.read_text("utf-8-sig")
            targets = []
            if "@Mixin" in src:
                cleaned = clean_code(src)
                targets = list(mixins(cleaned))
                if "@Mixin(" in cleaned and not targets:
                    warnings.append("未解析 Mixin " + path)
                for target in targets:
                    index.append([target, path, active.get(fqcn, "未列入"), hooks(cleaned)])
            if not VISUAL.intersection(file.relative_to(root).parts) and not file.name.endswith("Visuals.java"):
                body = re.sub(r"(?m)^(?:package|import) .*?;\s*", "", src)
                record("java", path, clean_code(body), targets=targets)
    index.sort()
    write(CACHE / "mixins.tsv", "目标类\t特供源码\t安装包清单分组（仍需查插件）\t注入\n" +
          "".join("\t".join(row) + "\n" for row in index))

    for folder in ("server_scripts", "startup_scripts", "common_scripts", "mixin_scripts", "client_scripts"):
        for file in sorted((ROOT / "kubejs" / folder).rglob("*.js")):
            path = relative(file, sb)
            src = file.read_text("utf-8-sig")
            if "/recipes/" in path:
                record("recipe", path, recipe_script(src))
            else:
                record("script", path, clean_code(src))
    for file in sorted((ROOT / "scripts").rglob("*.zs")):
        record("script", relative(file, sb), file.read_text("utf-8-sig"))
    for data in [base / "data" for base in resources] + [ROOT / "datapacks"]:
        for file in sorted(data.rglob("*.json")):
            path = relative(file, sb)
            try:
                doc = read_json(file)
            except ValueError:
                warnings.append(f"保留原始非标准 JSON {path}")
                record("data", path, file.read_text("utf-8-sig"))
                continue
            if re.search(r"(?:^|/)data/[^/]+/recipes/", path):
                record("json_recipe", path, json_recipe(doc))
            else:
                record("data", path, compact(doc))
    for file in sorted({p for glob in CFG["config_globs"] for p in ROOT.glob(glob) if p.is_file()}):
        path = relative(file, sb)
        src = file.read_text("utf-8-sig")
        if "/quests/chapters/" in path:
            doc = snbt(src)
            for q in doc["quests"]:
                short, detail, full = quest(q, translations)
                record("quest", path, full, short=short, detail=detail)
        else:
            record("config", path, "\n".join(s.strip() for s in src.splitlines()
                                             if s.strip() and not s.lstrip().startswith("#")))

    meta = dict(release=release, mc=mc, forge=forge, pack=revision(ROOT), sendims=revision(sb),
                source_version=source_version, installed=installed, jars=len(jars), warnings=warnings,
                counts=Counter(row["kind"] for row in records), translations=len(langs), mixins=len(index))
    write(CACHE / "hot.jsonl", "".join(compact(r) + "\n" for r in records))
    write(CACHE / "snapshot.json", json.dumps(meta, ensure_ascii=False, indent=2))
    print(f"热层 {time.monotonic()-started:.2f}s，{release}，翻译 {len(langs)}，Mixin 关联 {len(index)}，"
          f"警告 {len(warnings)}，详情见 .ai_build_cache/snapshot.json")
    print(dict(meta["counts"]))
    return meta, records, langs, index, jars


def relative(path, sb):
    return ("SlashBlade-SenDims/" + path.relative_to(sb).as_posix() if path.is_relative_to(sb)
            else path.relative_to(ROOT).as_posix())


def arguments():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sendims", type=Path, help="SlashBlade-SenDims 源码根目录")
    parser.add_argument("--release", help="由打包工具传入待发布版本，默认读实例文件")
    parser.add_argument("--rehash", action="store_true", help="重新计算全部 JAR 的 SHA-256")
    return parser


if __name__ == "__main__":
    build(arguments().parse_args())
