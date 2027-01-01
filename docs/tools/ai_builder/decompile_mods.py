"""Offline Forge SRG -> Mojmap -> Vineflower. Never writes into mods/."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import time
from zipfile import ZipFile

from common import CACHE, CFG, ROOT, VISUAL, compact, digest, inventory, mod_ids, read_json, write

COLD = CFG["cold"]
GRADLE = Path(os.environ.get("GRADLE_USER_HOME", Path.home() / ".gradle")) / "caches"
MC = CFG["minecraft"]
SRG = re.compile(r"\b[mf]_\d+_\b")
EXCLUDE = VISUAL | {"network", "packet", "packets", "vendors", "soundlibs"}
LIBRARIES = ("com/oracle/truffle/", "com/github/alexthe666/citadel/repack/")


def locate(key, paths):
    options = [Path(COLD[key]).expanduser()] if COLD.get(key) else paths
    for path in options:
        if path.is_file():
            return str(path.resolve())
    raise SystemExit(f"找不到 {key}，请在 config.toml 的 [cold] 中设置本机工具路径")


def library(group, name, version):
    base = GRADLE / "modules-2/files-2.1" / group / name / version
    return locate(name, base.glob(f"*/{name}-{version}.jar"))


def tools():
    java = locate("java", [Path(os.getenv("JAVA_HOME", ".")) / "bin" / ("java.exe" if os.name == "nt" else "java"),
                           Path(shutil.which("java") or ".")])
    tiny = COLD["tiny_classpath"] or os.pathsep.join([
        library("net.fabricmc", "tiny-remapper", "0.12.3"),
        library("net.fabricmc", "mapping-io", "0.8.0"),
        *(library("org.ow2.asm", a, "9.9") for a in ("asm", "asm-commons", "asm-tree", "asm-util", "asm-analysis"))
    ])
    vine = locate("vineflower", []) if COLD["vineflower"] else library("org.vineflower", "vineflower", "1.11.2")
    mapping = locate("mappings", sorted((GRADLE / "fabric-loom" / MC).glob("*/mappings-srg.tiny"), reverse=True))
    libs = Path(os.getenv("APPDATA", Path.home())) / "PrismLauncher/libraries/net/minecraft/client"
    game = locate("game_srg", libs.glob(f"{MC}-*/client-*-srg.jar"))
    return java, tiny, vine, mapping, game


def symbol_names(path):
    # Cross-mod inheritance may be unknown to Tiny. Only resolve globally unique SRG
    # member names. Do not replace descriptors, string literals or comments.
    names = {}
    with open(path, encoding="utf-8") as f:
        header = next(f).rstrip().split("\t")[3:]
        src, dst = header.index("srg") + 3, header.index("named") + 3
        for line in f:
            if line.startswith(("\tm\t", "\tf\t")):
                cols = line.rstrip("\n").split("\t")
                old, new = cols[src], cols[dst]
                if SRG.fullmatch(old) and new and not SRG.fullmatch(new):
                    names[old] = new if names.get(old, new) == new else None
    if not names:
        raise ValueError("映射文件没有 SRG → named 成员")
    return names


JAVA_TOKEN = re.compile(r'''//[^\n]*|/\*.*?\*/|""".*?"""|"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'|\b[mf]_\d+_\b''', re.S)


def normalize(text, names, missing):
    def replace(match):
        old = match[0]
        if not SRG.fullmatch(old):
            return old
        if not names.get(old):
            missing.add(old)
            return old
        return names[old]
    return JAVA_TOKEN.sub(replace, text) if SRG.search(text) else text


def allowed(name):
    return (name.endswith(".class") and not name.startswith(("META-INF/", "module-info.", "icyllis/arc3d/", *LIBRARIES))
            and not EXCLUDE.intersection(name.lower().split("/")[:-1]))


def invoke(args, log):
    with log.open("ab") as f:
        result = subprocess.run(args, stdout=f, stderr=subprocess.STDOUT, timeout=180)
    if result.returncode:
        raise RuntimeError(f"Java 退出码 {result.returncode}，详见 {log}")


def fallback(jvm, base, remapped, name, log):
    """CFR is optional. Only pass the failed class, never the complete game or mod."""
    cfr = CACHE / "cfr-0.152.jar"
    if not cfr.is_file() or digest(cfr) != "f686e8f3ded377d7bc87d216a90e9e9512df4156e75b06c655a16648ae8765b2":
        return None
    target = base / "retry.class"
    with ZipFile(remapped) as z:
        entry = name[:-5] + ".class"
        if entry not in z.namelist():
            return None
        target.write_bytes(z.read(entry))
    out = base / "retry"
    invoke([*jvm, "-jar", cfr, target, "--extraclasspath", remapped, "--outputdir", out, "--silent", "true"], log)
    source = out / name
    if not source.is_file():
        return None
    text = source.read_text("utf-8")
    if "Could not decompile" in text or "Decompilation failed" in text:
        return None
    return text


def compile_jar(jar, dest, toolset, names, single=None, retry=False):
    java, tiny, vine, mapping, game = toolset
    log = dest / "build.log"
    dest.mkdir(parents=True, exist_ok=True)
    write(log, "")
    missing, errors, files, recovered = set(), [], [], []
    with TemporaryDirectory(dir=CACHE) as tmp:
        base = Path(tmp)
        src, remapped, output = (base / n for n in ("classes.jar", "mapped.jar", "java.zip"))
        with ZipFile(jar) as z, ZipFile(src, "w") as subset:
            for name in z.namelist():
                if (name == single if single else allowed(name)):
                    subset.writestr(name, z.read(name))
            if not subset.namelist():
                if single:
                    raise ValueError(f"{jar.name} 无此类 {single}")
                return dict(files=[], unresolved=[], errors=[])
        jvm = [java, "-Xmx2304m", "-Xss8m", "-Dfile.encoding=UTF-8", f"-XX:ActiveProcessorCount={COLD['threads']}"]
        invoke([*jvm, "-cp", tiny, "net.fabricmc.tinyremapper.Main", src, remapped,
                mapping, "srg", "named", game], log)
        if retry:
            matches = sorted((GRADLE / "modules-2/files-2.1/org.vineflower/vineflower/1.12.0").glob("*/vineflower-1.12.0.jar"))
            vine = matches[0] if matches else vine
        invoke([*jvm, "-jar", vine, "--file", "--log-level=WARN", f"--thread-count={COLD['threads']}",
                *(["--decompile-generics=false"] if retry else []),
                remapped, output], log)
        with ZipFile(output) as z:
            for name in z.namelist():
                if not name.endswith(".java"):
                    continue
                if not re.fullmatch(r"[\w.$/-]+", name) or ".." in name or PurePosixPath(name).is_absolute():
                    raise ValueError(f"非法类路径 {name}")
                data = z.read(name).decode("utf-8")
                if "$VF: Couldn't be decompiled" in data or "$VF: Could not decompile" in data:
                    fixed = fallback(jvm, base, remapped, name, log)
                    if fixed:
                        data = fixed
                        recovered.append(name)
                    else:
                        errors.append(name)
                data = normalize(data, names, missing)
                if single:
                    print(data)
                else:
                    path = dest / "src" / name
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.write_text(data, encoding="utf-8", newline="\n")
                files.append(name)
        if not files:
            raise ValueError(f"{jar.name} 未生成 Java，请查 {log}")
    if errors and not retry and not single:
        return compile_jar(jar, dest, toolset, names, retry=True)
    return dict(files=sorted(files), unresolved=sorted(missing), errors=errors,
                decompiler=Path(vine).name, generics=not retry, cfr=recovered)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--core", action="store_true")
    group.add_argument("--all", action="store_true")
    group.add_argument("--mod", nargs="+", help="精确 modId 或 JAR 文件名")
    parser.add_argument("--class", dest="cls", help="配合 --mod，仅反编译这个全限定类名到 stdout")
    parser.add_argument("--rehash", action="store_true")
    parser.add_argument("--verify-sources", action="store_true", help="逐个检查已缓存 Java 文件是否仍存在，缺失时重建对应 JAR")
    parser.add_argument("--jobs", type=int, choices=(1, 2, 3), default=1, help="并发 JAR 数，每份最多用约 2.3 GiB Java 堆")
    opts = parser.parse_args()
    start = time.monotonic()
    jars = inventory(opts.rehash)
    wanted = set(opts.mod or CFG["core"])
    hits = {n: j for n, j in jars.items() if opts.all or (wanted & (mod_ids(j) | {n}))}
    if opts.mod:
        absent = wanted.difference(hits, *(mod_ids(j) for j in hits.values()))
        if absent:
            parser.error(f"无法匹配 {sorted(absent)}")
    if not hits or (opts.cls and (len(hits) != 1 or not opts.mod)):
        parser.error("请选择匹配的 JAR，单类模式只能选一个")
    toolset = tools()
    _, tiny, vine, mapping, game = toolset
    profile = ["srg-v2", sorted(EXCLUDE), list(LIBRARIES),
               *[digest(Path(p)) for p in [*tiny.split(os.pathsep), vine, mapping, game]]]
    pending = {}
    for filename, item in sorted(hits.items(), key=lambda pair: next(
            (i for i, key in enumerate(CFG["core"]) if key in mod_ids(pair[1])), len(CFG["core"]))):
        dest = CACHE / "cold" / item["sha256"]
        done = dest / "index.json"
        old = read_json(done, {})
        if (not opts.cls and old.get("sha256") == item["sha256"] and old.get("profile") == profile
                and (not old["files"] or (dest / "src").is_dir())
                and (not opts.verify_sources or all((dest / "src" / name).is_file() for name in old["files"]))):
            continue
        pending[item["sha256"]] = filename
    names = symbol_names(mapping) if pending else {}

    def process(key):
        filename = pending[key]
        dest = CACHE / "cold" / key
        done = dest / "index.json"
        print("处理", filename, file=sys.stderr, flush=True)
        jar = ROOT / "mods" / filename
        if opts.cls:
            with TemporaryDirectory(dir=CACHE) as temp:
                out = compile_jar(jar, Path(temp), toolset, names, opts.cls.replace(".", "/") + ".class")
            if out["errors"] or out["unresolved"]:
                print("单类存在反编译失败或未映射成员，请核对 javap 字节码", file=sys.stderr)
                return True
            return False
        try:
            write(done, "{}")
            result = compile_jar(jar, dest, toolset, names)
            if digest(jar) != key:
                raise ValueError("编译期间 JAR 已变更")
            print(f"  {len(result['files'])} 个源码文件，未解析符号 {len(result['unresolved'])}，异常 {len(result['errors'])}")
            if result["errors"] or result["unresolved"]:
                write(dest / "partial.json", compact(result))
                raise ValueError("有未还原成员或反编译失败的方法，见 partial.json")
            write(done, compact(dict(result, profile=profile, sha256=key)))
            return False
        except (ValueError, OSError, RuntimeError, subprocess.TimeoutExpired) as error:
            print(filename, error, file=sys.stderr)
            return True

    with ThreadPoolExecutor(max_workers=opts.jobs) as pool:
        failed = sum(pool.map(process, pending))
    built = len(pending) - failed
    if not failed and (opts.all or opts.core):
        mode = "all" if opts.all else "core"
        if not (CACHE / "mode").exists() or (CACHE / "mode").read_text("utf-8") != mode:
            write(CACHE / "mode", mode)
    print(f"冷层 {time.monotonic()-start:.2f}s，构建 {built}，失败 {failed}，命中 {len(hits)-built-failed}")
    return int(bool(failed))


if __name__ == "__main__":
    sys.exit(main())
