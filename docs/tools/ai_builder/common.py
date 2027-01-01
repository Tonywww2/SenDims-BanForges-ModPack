"""SDBF local-only index. Python 3.11+, standard library."""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
from tempfile import NamedTemporaryFile
import tomllib
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CACHE = ROOT / ".ai_build_cache"
DIST = ROOT / "dist"
CFG = tomllib.loads((HERE / "config.toml").read_text("utf-8"))
VISUAL = {"client", "render", "renderer", "renderers", "rendering", "gui", "model", "models",
          "datagen", "assets", "screens", "textures"}
INDEX_VERSION = 1


def compact(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":"))


def read_json(path, default=None):
    if not path.is_file():
        return default
    return json.loads(path.read_text("utf-8-sig"))


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile("w", encoding="utf-8", newline="\n", dir=path.parent, delete=False) as f:
        f.write(data)
    Path(f.name).replace(path)


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def sendims_root(option):
    override = option or os.getenv("SENDIMS_SRC") or CFG["sendims"]
    clone = ROOT / ".ai_cache/SlashBlade-SenDims"
    paths = [Path(override).expanduser()] if override else [
        ROOT.parent / "SlashBlade-SenDims", Path.home() / "Documents/EX/ForgeDev/SlashBlade-SenDims", clone]
    for path in paths:
        if (path / "src/main/java/com/tonywww/slashblade_sendims").is_dir():
            return path.resolve()
    if override or clone.exists():
        raise SystemExit("找不到特供源码，请用 --sendims 指向 SlashBlade-SenDims 根目录")
    subprocess.run(["git", "clone", "--depth", "1",
                    "https://github.com/Tonywww2/SlashBlade-SenDims.git", str(clone)], check=True)
    return clone


def metadata(z, names, warnings):
    mods = []
    manifest = ""
    if "META-INF/MANIFEST.MF" in names:
        manifest = re.sub(r"\r?\n ", "", z.read("META-INF/MANIFEST.MF").decode("utf-8", "replace"))
    ver = re.search(r"(?im)^Implementation-Version:\s*(.+)$", manifest)
    version = ver[1].strip() if ver else "?"
    for name in ("META-INF/mods.toml", "META-INF/neoforge.mods.toml", "fabric.mod.json"):
        if name not in names:
            continue
        try:
            raw = z.read(name).decode("utf-8-sig")
            fabric = name.endswith("json")
            doc = json.loads(raw) if fabric else tomllib.loads(raw)
            for m in [doc] if fabric else doc.get("mods", []):
                contact = m.get("contact") or {}
                mods.append(dict(id=m["id" if fabric else "modId"],
                                 version=str(m.get("version", version)).replace("$"+"{file.jarVersion}", version),
                                 source=contact.get("sources") or m.get("sourceURL") or doc.get("sourceURL"),
                                 issues=contact.get("issues") or doc.get("issueTrackerURL"),
                                 homepage=contact.get("homepage") or m.get("displayURL"),
                                 license=m.get("license", doc.get("license")), descriptor=name))
            if mods:
                break
        except (ValueError, KeyError, AttributeError, TypeError) as e:
            warnings.append(f"{name}: {e}")
    return mods


def read_lang(raw, name, warnings):
    text = raw.decode("utf-8-sig")
    try:
        return json.loads(text, strict=False)
    except ValueError:
        # Some mods ship JSON with whole-line comments and trailing commas.
        try:
            return json.loads(re.sub(r",\s*}\s*$", "}", re.sub(r"(?m)^\s*//.*$", "", text)), strict=False)
        except ValueError as e:
            warnings.append(f"{name}: {e}")
            return {}


def scan(jar, key):
    warnings, langs = [], []
    with ZipFile(jar) as z:
        names = set(z.namelist())
        mods = metadata(z, names, warnings)
        for name in sorted(names):
            if re.fullmatch("assets/[^/]+/lang/zh_cn.json", name):
                zh = read_lang(z.read(name), name, warnings)
                en_file = name.replace("/zh_cn.", "/en_us.")
                en = read_lang(z.read(en_file), en_file, warnings) if en_file in names else {}
                langs.extend([name, k, v, en.get(k, "")] for k, v in zh.items() if isinstance(v, str))
        nested = sorted(n for n in names if n.endswith(".jar") and n.startswith("META-INF/"))
    write(CACHE / "lang" / (key + ".json"), compact(langs))
    return dict(sha256=key, mods=mods, nested=nested, warnings=warnings, lang_count=len(langs))


def inventory(rehash=False):
    """Reuse by stat within this workspace. Content-addressed metadata survives renames."""
    idx = CACHE / "mods.json"
    old = read_json(idx, {})
    valid = old.get("format") == INDEX_VERSION
    prev = old.get("jars", {}) if valid else {}
    jars = {}
    scanned = 0
    for jar in sorted((ROOT / "mods").glob("*.jar")):
        stat = jar.stat()
        stamp = [stat.st_size, stat.st_mtime_ns, stat.st_ctime_ns, stat.st_ino]
        last = prev.get(jar.name, {})
        key = last["sha256"] if not rehash and last.get("stamp") == stamp else digest(jar)
        entry = CACHE / "metadata" / f"{INDEX_VERSION}-{key}.json"
        if not (CACHE / "lang" / (key + ".json")).is_file() or not entry.is_file():
            item = scan(jar, key)
            write(entry, compact(item))
            scanned += 1
        else:
            item = last if key == last.get("sha256") else read_json(entry)
        jars[jar.name] = dict(item, stamp=stamp)
    if not jars:
        raise SystemExit("mods/ 没有可扫描的 JAR，拒绝用空索引覆盖现有知识包")
    if jars != prev:
        write(idx, json.dumps(dict(format=INDEX_VERSION, jars=jars), ensure_ascii=False, indent=1))
    repos = ["JAR\tmodId\t版本\t声明源码\t仓库线索（待核实）\t问题页\t主页\tSHA-256"]
    for filename, item in jars.items():
        for m in item["mods"] or [{}]:
            links = [str(m.get(k) or "") for k in ("source", "issues", "homepage")]
            hint = re.search(r"https?://(?:www\.)?(?:github\.com|gitlab\.com|codeberg\.org)/[\w.-]+/[\w.-]+",
                             " ".join(links), re.I)
            fields = [filename, m.get("id", "?"), m.get("version", "?"), links[0],
                      hint[0] if hint else "", *links[1:], item["sha256"]]
            repos.append("\t".join(re.sub(r"[\r\n\t]", " ", s) for s in fields))
    if jars != prev or not (CACHE / "repositories.tsv").is_file():
        write(CACHE / "repositories.tsv", "\n".join(repos) + "\n")
    print(f"JAR {len(jars)}，新扫描 {scanned}，元数据/语言警告 {sum(len(j['warnings']) for j in jars.values())}")
    return jars


def mod_ids(item):
    return {m["id"] for m in item["mods"]}
