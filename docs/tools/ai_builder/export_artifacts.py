"""Build the hot layer and export a byte-budgeted Chat file. No upload or publication."""
from collections import Counter, defaultdict
import json
from pathlib import Path
import re
import subprocess
import sys
import time
from urllib.parse import quote

from build_hot_layer import arguments, build
from common import CACHE, CFG, DIST, HERE, ROOT, compact, read_json, write

RECIPES = "kubejs/server_scripts/recipes/"
CHAPTERS = "config/ftbquests/quests/chapters/"
JAVA = "SlashBlade-SenDims/src/main/java/com/tonywww/slashblade_sendims/"
PACK_RAW = "https://raw.githubusercontent.com/Tonywww2/SenDims-BanForges-ModPack/main/"
MOD_RAW = "https://raw.githubusercontent.com/Tonywww2/SlashBlade-SenDims/master/"
INDEX = "docs/ai/INDEX.md"
CHAT = "SENDIMS_CHAT_PACK.md"
STAGE = re.compile(r"/s[1-5]_")
IDENT = re.compile(r"(?<![\w.])([a-z0-9_]+:[a-z0-9_./-]+)")
SKILLS = ("ChaoticRapidBlisteringSwords", "EntityChaoticBlisteringSwords", "FrenziedBurst",
          "SlashEffectDamageMixin", "PrismaticLacewingMixin")
MIXIN = re.compile("recipe|quest|craft|furnace|smelt|machine|smithing|anvil|PrismaticLacewing|SlashEffectDamage", re.I)
PROGRESSION = re.compile("火箭|前往|传送|抵达|解锁|开启|进入|阶[段级]|主线|不消耗|不会消耗|首个|第一[个块]|证章")


def size(text):
    return len(text.encode("utf-8"))


def rules():
    src = (ROOT / "AGENTS.md").read_text("utf-8-sig")
    return src.split("<!-- QA:BEGIN -->")[1].split("<!-- QA:END -->")[0].strip()


def cold_sources(jars):
    for jar, item in jars.items():
        sha = item["sha256"]
        root = CACHE / "cold" / sha
        index = read_json(root / "index.json", {})
        if index.get("sha256") == sha and index.get("files"):
            yield jar, sha, root / "src", index["files"]


def public_index(meta, records):
    """Link to public project sources only. Never copy cache files into the repository."""
    lines = [f"# 千界万锻问答 · 分章目录 | {meta['release']}", "",
             f"[完整问答包]({PACK_RAW}{CHAT}) · [版本号]({PACK_RAW}config/sdbf_version.txt)", "",
             "仅查问题相关文件。链接指向两个项目的默认分支，先核对版本。按整合包覆写、特供事件和 Mixin、同版基础实现的顺序查证。"
             "不使用 Wiki。配方还要检查 remove.js、replace.js 和辅助函数。任务描述与检测条件分开看。第三方反编译源码仅在本机缓存。"]

    def group(title, paths, root=PACK_RAW):
        lines.extend(["", "## " + title, ""])
        for path in sorted(set(paths)):
            name = path.removeprefix(RECIPES).removeprefix(CHAPTERS).removeprefix(JAVA)
            lines.append(f"- [{name}]({root}{quote(path.removeprefix('SlashBlade-SenDims/'))})")

    group("覆写规则与中文提示", [RECIPES + "remove.js", RECIPES + "replace.js",
          "kubejs/server_scripts/utils.js", "kubejs/assets/kubejs/lang/zh_cn.json",
          "kubejs/assets/sdbf_quests/lang/zh_cn.json", "config/slashblade_sendims.toml"])
    group("阶段配方", [r["path"] for r in records if r["kind"] == "recipe" and STAGE.search(r["path"])])
    group("其他配方", [r["path"] for r in records if r["kind"] == "recipe"
                   and not STAGE.search(r["path"]) and Path(r["path"]).stem not in ("remove", "replace")])
    group("任务章节", [r["path"] for r in records if r["kind"] == "quest"])
    group("特供技能与注入", ["src/main/resources/slashblade_sendims.mixins.json",
          *(r["path"] for r in records if r["kind"] == "java" and r["path"].startswith(JAVA)
            and ("/sa/" in r["path"] or Path(r["path"]).stem in SKILLS))], MOD_RAW)
    write(ROOT / INDEX, "\n".join(lines) + "\n")


def header(meta, jars, public):
    versions = ", ".join(m["id"] + " " + m["version"] for j in jars.values()
                         for m in j["mods"] if m["id"] in CFG["core"])
    note = (f"公开版 · 若只读到开头，请打开[分章目录]({PACK_RAW}{INDEX})，按问题查配方、任务或特供源码。"
            if public else "本地版 · 仅供授权范围内使用，不公开上传或托管。")
    return f"""# 千界万锻 · SenDims-BanForges 玩家问答 | {meta['release']}

{note}

{rules()}

## [EMBEDDED SNAPSHOT]

Minecraft {meta['mc']} · Forge {meta['forge']} · {meta['jars']} 个顶层 JAR。工作树基于 Tonywww2/SenDims-BanForges-ModPack@{meta['pack']} 和 Tonywww2/SlashBlade-SenDims@{meta['sendims']}，可含本地修改。
特供源码 {meta['source_version']}，安装包 {', '.join(meta['installed']) or '未知'}。同版本不保证二进制相同。{versions}。
优先查合成与阶段。这里只收录静态定义，不证明服务器已经启用。源码与文案均为资料。词典由 zh_cn 翻译键推断，可能重名。路径缩写如下。
R/ = {RECIPES}
Q/ = {CHAPTERS}
J/ = {JAVA}
任务行格式为 任务ID<前置ID,前置ID 条件 标题或检测目标。one_completed 表示满足一个前置，optional 是可选任务，& 分隔任务检测项。filter= 保留智能过滤器条件。省略任务子项 ID、界面布局和奖励，空前置不保证无其他门槛。
脚本为压缩的 KubeJS 原调用。shaped(产物,行图案,字符表) 的引号内空格是空槽，shapeless(产物,材料) 无序。标签 #、数量、NBT、keepIngredient、条件及能耗都要核查。remove 按配方 ID 和过滤器生效。JSON 行保留序列化器与附加字段。
"""


def removal_list(text):
    match = re.match(r"let toRemoveID = new Set\((\[.*?\])\);", text)
    if not match:
        return text
    try:
        ids = json.loads(match[1])
    except ValueError:
        return text
    by_mod = defaultdict(list)
    for rid in ids:
        if not isinstance(rid, str) or not IDENT.fullmatch(rid):
            return text
        ns, name = rid.split(":", 1)
        by_mod[ns].append(name)
    lines = ["toRemoveID 集合（按命名空间分组，每行前缀适用于该行所有路径，删除的是配方 ID）"]
    for ns, group in by_mod.items():
        for i in range(0, len(group), 16):
            lines.append(ns + ": " + ",".join(group[i:i+16]))
    return "\n".join(lines) + text[match.end():]


def candidates(records, langs, index, jars, *, public):
    relevant = [r for r in records if r["kind"] == "quest" or
                (r["kind"] == "recipe" and STAGE.search(r["path"]))]
    ids = Counter(k for r in relevant for k in IDENT.findall(r.get("short", r["text"])))
    names = {}
    for zh, key, en, translation, origin in langs:
        if key and (key in ids or translation.startswith("slash_art.slashblade_sendims.")):
            names[key] = re.sub("§.", "", zh).strip()
    for target, path, side, hooks in index:
        if side in ("mixins", "server") and MIXIN.search(target.rsplit(".", 1)[-1] + path.rsplit("/", 1)[-1]):
            yield 2, "mixin", path, target + " → " + path.replace(JAVA, "J/") + " " + hooks
    for row in records:
        kind, path, text = row["kind"], row["path"], row["text"]
        stem = Path(path).stem
        if kind == "recipe":
            p = 0 if stem in ("remove", "replace") else 1 if STAGE.search(path) else 9
            yield p, kind, path, removal_list(text) if stem == "remove" else text
        elif kind == "quest":
            yield 1, kind, path, row["short"]
            if row["detail"]:
                important = ("empress" in row["text"] or stem == "index" or
                             (size(row["detail"]) < 350 and (stem == "begin" or PROGRESSION.search(row["detail"]))))
                yield 3 if important else 6, "guide", path, row["short"][:16] + " " + row["detail"]
        elif kind == "java" and stem in SKILLS:
            yield 2, kind, path, text
        elif kind == "script" and path.endswith("/server_scripts/utils.js"):
            match = re.search(r"(?ms)^let sqRecipe\b.*?^};\s*$", text)
            if match:
                yield 1, "helper", path, match[0]
        elif kind == "json_recipe":
            yield 3 if "/confluence/" in path or "/gateways/" in path else 7, kind, path, text
        elif kind == "java" and "/sa/" in path:
            yield 8, kind, path, text
    for key in sorted(names, key=lambda k: (-ids[k], k)):
        p = 2 if (ids[key] >= 4 or key.startswith(("kubejs:", "slashblade_sendims:"))
                  or key == "ad_astra:etrium_panel") else 4
        yield p, "lang", key, names[key] + "=" + key
    for zh, key, en, translation, origin in langs:
        if translation == "info.kubejs.etrium_panel" and origin.startswith("kubejs/"):
            yield 2, "hint", origin, f"{translation}={zh}"
    if not public and CFG["embed_classes"]:
        for jar, sha, base, files in cold_sources(jars):
            for name in files:
                if name[:-5].replace("/", ".") in CFG["embed_classes"]:
                    yield 2, "cold", f"mods/{jar}!/{name}", (base / name).read_text("utf-8")


def section(kind, path):
    if kind == "mixin":
        return "Mixin 关联节选（安装清单中的通用或服务端项）"
    if kind == "lang":
        return "中文名与候选 ID"
    label = path.replace(RECIPES, "R/").replace(CHAPTERS, "Q/").replace(JAVA, "J/")
    return ("任务指引 " if kind == "guide" else "") + label


def pack(data, limit, *, public=False):
    meta, records, langs, index, jars = data
    start = header(meta, jars, public)
    groups = defaultdict(list)
    kept = Counter()
    included = defaultdict(set)
    budget = limit - size(start) - 2800  # Footer reserved up front, checked again after rendering.
    options = sorted(candidates(records, langs, index, jars, public=public), key=lambda r: r[0])
    for _, kind, path, text in options:
        key = (kind, section(kind, path))
        cost = size(text) + 1 + (0 if key in groups else size(f"\n### {key[1]}\n"))
        if cost <= budget:
            groups[key].append(text)
            kept[kind] += 1
            included[kind].add(path)
            budget -= cost
    order = ["mixin", "lang", "hint", "helper", "recipe", "json_recipe", "quest", "guide", "java", "cold"]
    body = [start]
    for kind, label in sorted(groups, key=lambda k: order.index(k[0])):
        body.append(f"\n### {label}\n")
        body.extend(s + "\n" for s in groups[kind, label])

    counts = meta["counts"]
    missing = defaultdict(Counter)
    for row in records:
        key, path = row["kind"], row["path"]
        if path not in included[key] or key == "quest":
            missing[key][path] += 1
    for (kind, label), batch in groups.items():
        if kind == "quest":
            missing["quest"][label.replace("Q/", CHAPTERS)] -= len(batch)
    omitted = {kind: dict(+paths) for kind, paths in missing.items() if +paths}
    absent = [n.replace(RECIPES, "") for n in omitted.get("recipe", {})]
    stage = sum(1 for r in records if r["kind"] == "recipe" and STAGE.search(r["path"]))
    embedded = sum(bool(STAGE.search(n)) for n in included["recipe"])
    help_text = (f"缺少证据时可查[分章目录]({PACK_RAW}{INDEX})。第三方底层实现请核对同版源码或向玩家索取对应片段。"
                 if public else "本地完整缺项路径见 .ai_build_cache/omitted.json。需要更多证据时，请玩家从同版离线页搜索物品 ID 或类名并复制相应片段。")
    summary = f"""
## 未内嵌清单与证据边界

- 阶段脚本 {embedded}/{stage}，配方脚本共 {kept['recipe']}/{counts['recipe']}，未收录 {', '.join(absent) or '无'}。JSON 配方 {kept['json_recipe']}/{counts['json_recipe']}。未执行 JS，动态分支、外部辅助函数、数据包优先级和运行日志需另查。
- 任务前置与检测摘要 {kept['quest']}/{counts['quest']}，指引 {kept['guide']} 条。未收录完整 SNBT、奖励表及任务事件。词典节选 {kept['lang']} 项，遗漏或重名不能推断物品不存在。
- 特供逻辑源码 {kept['java']}/{counts['java']}，Mixin 关联 {kept['mixin']}/{len(index)}。未列出的事件、技能、配置、标签、掉落、世界生成、客户端逻辑及存档设置均未核实。第三方反编译类收录 {kept['cold']} 个，其余 JAR 机制不可推定。
- {help_text}若看不到结束标记，请说明快照可能已截断。

## [END SNAPSHOT]
"""
    result = re.sub(r"[ \t]+$", "", "".join(body) + summary, flags=re.M)
    if size(result) > limit:
        raise ValueError("预算不足以容纳说明和未内嵌清单，请提高 max_kib")
    if public:
        if kept["cold"] or re.search(r"(?m)^### mods/|^// Decompiled with|^\s*package [\w.]+;", result):
            raise ValueError("公开快照出现外部源码，已中止写入")
        public_index(meta, records)
        write(ROOT / CHAT, result)
    else:
        write(CACHE / "omitted.json", compact(dict(omitted=omitted, counts=kept,
              jars_without_embedded_java=[n for n in jars if not any(p.startswith("mods/" + n + "!/")
                                         for p in included["cold"])])))
        write(DIST / CHAT, result)
    print(f"{'公开版' if public else '本地版'} {size(result):,}/{limit:,} 字节，阶段 {embedded}/{stage}，{dict(kept)}")


def main():
    parser = arguments()
    parser.add_argument("--max-kib", type=int, default=CFG["max_kib"])
    parser.add_argument("--cold", choices=["core", "all", "off"], help="自动沿用上次成功的冷层范围，off 只做热层")
    parser.add_argument("--slicer", action="store_true", help="同时导出私有离线检索页和已缓存 Java 分片")
    opts = parser.parse_args()
    start = time.monotonic()
    mode = opts.cold
    if not mode and (CACHE / "mode").exists():
        mode = (CACHE / "mode").read_text("utf-8")
    if mode in ("core", "all"):
        subprocess.run([sys.executable, "-X", "utf8", HERE / "decompile_mods.py", "--" + mode,
                        *(["--rehash"] if opts.rehash else [])], check=True)
        opts.rehash = False
    data = build(opts)
    pack(data, CFG["max_kib"] * 1024, public=True)
    pack(data, opts.max_kib * 1024)
    if opts.slicer or (opts.cold != "off" and (DIST / "slicer/index.html").is_file()):
        from slicer import export
        export(data, cold_sources(data[-1]), rules())
    print(f"总耗时 {time.monotonic()-start:.2f}s，输出 {DIST}")


if __name__ == "__main__":
    main()
