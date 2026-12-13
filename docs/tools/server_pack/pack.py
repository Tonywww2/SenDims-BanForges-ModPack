"""Build a clean dedicated-server ZIP from the active Prism instance (Python 3.11+)."""
import argparse
import fnmatch
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import tomllib
import urllib.request
import zipfile
from datetime import datetime

TOOL = Path(__file__).resolve().parent
ROOT = TOOL.parents[2]
CACHE = ROOT / ".cache" / "server-pack"
OUTPUT = ROOT / "docs" / "releases" / "server"
LIBS = ROOT.parents[2] / "libraries"


def require(ok, detail):
    if not ok:
        raise ValueError(detail)


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def digest(path, algorithm="sha256"):
    with path.open("rb") as f:
        return hashlib.file_digest(f, algorithm).hexdigest()


def versions():
    comps = read_json(ROOT.parent / "mmc-pack.json")["components"]
    versions = {c["uid"]: c.get("version") or c.get("cachedVersion") for c in comps}
    mc, forge = versions["net.minecraft"], versions["net.minecraftforge"]
    require(mc == "1.20.1" and re.fullmatch(r"47\.\d+\.\d+", forge),
            f"请先审核新游戏版本的运行库和额外模组兼容性 ({mc}, {forge})")
    return mc, forge


def java():
    if env := os.getenv("SDBF_JAVA"):
        return env
    if os.name == "nt":
        for folder in sorted(Path("C:/Program Files/Java").glob("*21*")):
            exe = folder / "bin/java.exe"
            if exe.is_file():
                return str(exe)
    return "java"


def download(url, target, expected, offline):
    require(re.fullmatch("[0-9a-f]{64}", expected), f"缺少正确的 SHA-256 {target.name}")
    if not target.is_file():
        require(not offline, f"离线缓存缺失 {target.name}")
        require(url.startswith("https://"), "下载只支持 HTTPS")
        target.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=target.parent) as tmp:
            part = Path(tmp) / "download"
            with urllib.request.urlopen(url, timeout=60) as response, part.open("wb") as out:
                require(response.url.startswith("https://"), "重定向未使用 HTTPS")
                shutil.copyfileobj(response, out)
            require(digest(part) == expected, f"下载校验失败 {target.name}")
            part.replace(target)
    require(digest(target) == expected, f"本地缓存校验失败 {target}")
    return target


def forge_files(mc, forge, offline):
    version = f"{mc}-{forge}"
    rt = CACHE / version
    sub = Path("libraries/net/minecraftforge/forge") / version
    installed = rt / sub / f"forge-{version}-server.jar"
    if not installed.is_file():
        require(not offline, f"本机尚未安装 Forge 服务端 {version}，请先联网构建一次")
        installer = LIBS / sub.relative_to("libraries") / f"forge-{version}-installer.jar"
        require(installer.is_file(), f"请先在 Prism 启动本实例，缺少 {installer}")
        rt.mkdir(parents=True, exist_ok=True)
        print("准备专用服务端运行库", version, flush=True)
        # Seed only artifacts whose hashes match the active Forge installer.
        with zipfile.ZipFile(installer) as z:
            for name in ("install_profile.json", "version.json"):
                for lib in json.loads(z.read(name))["libraries"]:
                    a = lib.get("downloads", {}).get("artifact")
                    if not a or not a.get("sha1"):
                        continue
                    src = LIBS / a["path"]
                    if src.is_file() and digest(src, "sha1") == a["sha1"]:
                        dest = rt / "libraries" / a["path"]
                        dest.parent.mkdir(parents=True, exist_ok=True)
                        shutil.copyfile(src, dest)
        shutil.copyfile(installer, rt / "installer.jar")
        log = rt / "install.log"
        with log.open("wb") as out:
            result = subprocess.run([java(), "-jar", "installer.jar", "--installServer", "."],
                                    cwd=rt, stdout=out, stderr=subprocess.STDOUT)
        require(result.returncode == 0 and installed.is_file(), f"Forge 安装失败，见 {log}")

    # FML discovers the language providers, patched server and SRG JAR separately.
    files = set()
    for platform in ("win", "unix"):
        argfile = rt / sub / f"{platform}_args.txt"
        args = argfile.read_text(encoding="utf-8")
        for key, value in (("mcVersion", mc), ("forgeVersion", forge)):
            require(f"--fml.{key} {value}" in args.splitlines(), f"版本不匹配 {argfile}")
        files.add(argfile)
        files.update(rt / rel for rel in re.findall(r"libraries/[^;:\s]+\.jar", args))
    mcp = re.search(r"--fml\.mcpVersion ([\d.]+)", args).group(1)
    files.add(rt / f"libraries/net/minecraft/server/{mc}-{mcp}/server-{mc}-{mcp}-srg.jar")
    for suffix in ("universal", "server"):
        files.add(rt / sub / f"forge-{version}-{suffix}.jar")
    for lib in ("fmlcore", "fmlloader", "fmlearlydisplay", "javafmllanguage", "lowcodelanguage", "mclanguage"):
        files.add(rt / f"libraries/net/minecraftforge/{lib}/{version}/{lib}-{version}.jar")
    for path in sorted(files):
        require(path.resolve().is_relative_to((rt / "libraries").resolve()) and path.is_file(),
                f"Forge 运行库缺失 {path}")
        if path.suffix == ".jar":
            require(zipfile.is_zipfile(path), f"损坏的运行库 {path}")
        yield path.relative_to(rt).as_posix(), path
    for name in ("run.bat", "run.sh", "user_jvm_args.txt"):
        data = (TOOL / name).read_text(encoding="utf-8").replace("@VERSION@", version)
        if name == "run.bat":
            data = data.replace("\n", "\r\n")
        yield name, data.encode("utf-8")


def metadata(path):
    with zipfile.ZipFile(path) as z:
        if "META-INF/mods.toml" not in z.namelist():
            return [], False, set()
        try:
            meta = tomllib.loads(z.read("META-INF/mods.toml").decode("utf-8-sig"))
        except ValueError as exc:
            raise ValueError(f"{path.name} 的 mods.toml 无法读取 {exc}") from exc
    ids = [m["modId"] for m in meta.get("mods", [])]
    deps = meta.get("dependencies", {})
    if isinstance(deps, dict):
        deps = [d for group in deps.values() for d in group]
    needs = {d["modId"] for d in deps if d.get("mandatory") and d.get("side", "BOTH") != "CLIENT"}
    return ids, meta.get("clientSideOnly") is True, needs


def select_mods(rules, mc, offline):
    selected, skipped, owners, dependencies = [], [], {}, {}
    pending = [(p, "client", None) for p in sorted((ROOT / "mods").glob("*.jar"))]
    require(pending, "mods 目录没有可用 JAR")
    for extra in rules["extra_mods"]:
        name = extra["file"]
        require(Path(name).name == name and name.endswith(".jar"), f"非法文件名 {name}")
        require(extra["minecraft"] == mc, f"额外模组版本不匹配 {name}")
        file = download(extra["url"], CACHE / "downloads" / name, extra["sha256"], offline)
        pending.append((file, "download", extra["id"]))
    pending.extend((p, "local", None) for p in sorted((TOOL / "extra-mods").glob("*.jar")))
    for path, origin, expected in pending:
        ids, client, needs = metadata(path)
        require(not expected or expected in ids, f"{path.name} 缺少预期模组 ID {expected}")
        reason = next((rules["exclude_ids"][i] for i in ids if i in rules["exclude_ids"]), "")
        for pattern, why in rules["exclude_files"].items():
            if fnmatch.fnmatchcase(path.name.lower(), pattern.lower()):
                reason = why
                break
        if client and not reason:
            reason = "JAR 明确声明 clientSideOnly=true。"
        if reason:
            require(origin == "client", f"额外模组与排除规则或客户端声明冲突 {path.name}")
            skipped.append(dict(file=path.name, ids=ids, reason=reason))
            continue
        for i in ids:
            require(i not in owners, f"重复模组 ID {i}，{owners.get(i)} 和 {path.name}")
            owners[i] = path.name
        dependencies[path.name] = needs
        selected.append((path, dict(file=path.name, ids=ids, origin=origin)))
    removed = {i for m in skipped for i in m["ids"]} - owners.keys()
    for name, needs in dependencies.items():
        require(not needs & removed, f"{name} 强制依赖被排除的模组 {needs & removed}")
    return selected, skipped


def filtered(name, rules, is_dir):
    parts = name.casefold().split("/")
    base = parts[-1]
    if is_dir and base in rules["exclude_dirs"]:
        return True
    if parts[0] in ("config", "configs"):
        dirs = parts[1:] if is_dir else parts[1:-1]
        if any(i in rules["ysm_dirs"] or i == "offlinepass" for i in dirs):
            return True
    if any(fnmatch.fnmatchcase(base, p) for p in rules["exclude_names"]):
        return True
    return any(fnmatch.fnmatchcase(name.casefold(), p) for p in rules["exclude_paths"])


def custom_files(settings):
    rules = {key: [s.casefold() for s in values] for key, values in settings.items()}
    targets = set()

    def visit(path):
        rel = path.relative_to(ROOT).as_posix()
        directory = path.is_dir()
        if filtered(rel, rules, directory):
            return
        attrs = path.lstat()
        require(not stat.S_ISLNK(attrs.st_mode) and not
                getattr(attrs, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT,
                f"不允许链接或重解析点 {rel}")
        if directory:
            for child in sorted(path.iterdir()):
                yield from visit(child)
        else:
            if rel.startswith("hotai/"):
                if path.suffix not in (".class", ".badiff"):
                    return
                key = rel.rsplit(".", 1)[0].casefold()
                require(key not in targets, f"HotAI 目标类重复 {key}")
                targets.add(key)
            yield rel, path

    for name in settings["required"] + settings["optional"]:
        require(Path(name).name == name and name not in ("", "..", "."), f"只接受整合包根目录项 {name}")
        if name in settings["required"]:
            require((ROOT / name).exists(), f"缺少必需文件或目录 {name}")
        if (ROOT / name).exists():
            yield from visit(ROOT / name)


def assemble(mc, forge, offline):
    rules = read_json(TOOL / "mods.json")
    mods, skipped = select_mods(rules, mc, offline)
    props = (TOOL / "server.properties").read_bytes()
    if any("offlinepass" in info["ids"] for _, info in mods):
        require(re.findall(rb"(?m)^online-mode=(\S+)", props) == [b"true"],
                "安装 OfflinePassForge 时要求 online-mode=true")
    entries = [("server.properties", props)]
    entries.extend(("mods/" + p.name, p) for p, _ in mods)
    entries.extend(custom_files(read_json(TOOL / "files.json")))
    entries.extend(forge_files(mc, forge, offline))
    require(len({name.casefold() for name, _ in entries}) == len(entries), "发现重名打包路径")
    print(f"Minecraft {mc} / Forge {forge}，共 {len(entries)} 个文件，"
          f"服务端 {len(mods)} 个 JAR，排除 {len(skipped)} 个", flush=True)
    return entries, dict(minecraft=mc, forge=forge, included=[m for _, m in mods], excluded=skipped)


def write_zip(dest, entries):
    hashes = {}
    with zipfile.ZipFile(dest, "x", compresslevel=3) as archive:
        for name, src in sorted(entries):
            data = src if isinstance(src, bytes) else src.read_bytes()
            hashes[name] = hashlib.sha256(data).hexdigest()
            info = zipfile.ZipInfo(name)
            info.external_attr = (0o100755 if name == "run.sh" else 0o100644) << 16
            info.create_system = 3
            if not name.lower().endswith((".jar", ".zip", ".png", ".ogg", ".jpg", ".gif")):
                info.compress_type = zipfile.ZIP_DEFLATED
            archive.writestr(info, data, compresslevel=3)
    print("逐文件校验 ZIP", flush=True)
    with zipfile.ZipFile(dest) as archive:
        require(archive.namelist() == sorted(hashes), "压缩包清单不一致")
        for name, sha in hashes.items():
            require(hashlib.sha256(archive.read(name)).hexdigest() == sha, f"压缩包校验失败 {name}")
    return hashes


def report(manifest):
    extra = [m for m in manifest["included"] if m["origin"] != "client"]
    excluded = manifest["excluded"]
    lines = ["# SDBF 服务端打包清单", "",
             f"Minecraft {manifest['minecraft']} / Forge {manifest['forge']}",
             f"客户端保留 {len(manifest['included'])-len(extra)} 个 JAR，排除 {len(excluded)} 个，另加 {len(extra)} 个。", "",
             "## 服务端额外模组", ""]
    lines.extend("- " + m["file"] for m in extra)
    lines += ["", "## 未复制的客户端 JAR", "", "| 文件名 | 模组 ID | 排除依据 |", "|---|---|---|"]
    for m in excluded:
        lines.append("| " + " | ".join([m["file"], ", ".join(m["ids"]), m["reason"]]) + " |")
    lines += ["", "## 已保留且没有顶层 mods.toml 的库或加载组件", ""]
    lines.extend("- " + m["file"] for m in manifest["included"] if not m["ids"])
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plan", action="store_true", help="只打印清单，不生成发行包")
    parser.add_argument("--offline", action="store_true", help="仅使用已安装的运行库和本地下载缓存")
    parser.add_argument("--test", metavar="EULA", type=Path, help="使用已接受的 eula.txt 在临时目录中做启动测试")
    opts = parser.parse_args()
    if opts.test and (opts.plan or not opts.test.is_file()):
        parser.error("--test 需要已有的 eula.txt，不能与 --plan 同用")
    mc, forge = versions()
    entries, manifest = assemble(mc, forge, opts.offline)
    if opts.plan:
        print(report(manifest))
        return
    OUTPUT.mkdir(parents=True, exist_ok=True)
    name = f"SDBF_Server-{mc}-{forge}-" + datetime.now().strftime("%Y%m%d-%H%M%S")
    with tempfile.TemporaryDirectory(dir=OUTPUT) as tmp:
        archive = Path(tmp) / (name + ".zip")
        manifest["files"] = write_zip(archive, entries)
        manifest["sha256"] = digest(archive)
        if opts.test:
            from smoke import smoke
            manifest["test"] = smoke(archive, CACHE, java(), opts.test, f"{mc}-{forge}")
        archive.with_suffix(".json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
        archive.with_suffix(".md").write_text(report(manifest), encoding="utf-8")
        for f in sorted(Path(tmp).iterdir()):
            require(not (OUTPUT / f.name).exists(), f"输出已存在 {f.name}")
            f.rename(OUTPUT / f.name)
    print(OUTPUT / archive.name)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, zipfile.BadZipFile) as exc:
        sys.exit(f"打包失败，{exc}")
