"""CurseForge fingerprints and server-side packwiz metadata. Never run detect in a live instance."""
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import tomllib
import zipfile

from pack import CACHE, digest, download, java, read_json, require

PW_URL = "https://nightly.link/packwiz/packwiz/actions/artifacts/11863212042.zip"
PW_ARCHIVE = "0f67c098635adabccfb34f160f7c938bc27054c265ae4c337230c375b9dcbc66"
PW_EXE = "e7725797ff784c10117a60abe7699d54865cef7b2cbee07449d4a6197d87b5f4"
INSTALL_URL = "https://github.com/packwiz/packwiz-installer/releases/download/v0.5.14/packwiz-installer.jar"
INSTALL_SHA = "c9f646908d340d84773948a9a7d98bc1dae250d35e1016dc6e2b8459760b5598"
INSTALL_MAIN = "link.infra.packwiz.installer.Main"
LOCK = CACHE / "curseforge-lock.json"
META = "server-pack"
MOD_URL = "https://www.curseforge.com/minecraft/mc-mods/"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def detector():
    if custom := os.getenv("SDBF_PACKWIZ"):
        exe = Path(custom).resolve(strict=True)
        require(exe.is_file(), f"SDBF_PACKWIZ 必须为可执行文件 {exe}")
        return exe
    require(os.name == "nt", "请通过 SDBF_PACKWIZ 指定本机的 packwiz 路径")
    exe = CACHE / "packwiz.exe"
    if not exe.is_file():
        archive = download(PW_URL, CACHE / "packwiz-windows.zip", PW_ARCHIVE, False)
        with zipfile.ZipFile(archive) as z:
            data = z.read("packwiz.exe")
        require(sha(data) == PW_EXE, "packwiz 解压校验失败")
        exe.write_bytes(data)
    require(digest(exe) == PW_EXE, "packwiz 校验失败，请检查 .cache/server-pack/packwiz.exe")
    return exe


def metadata(mods, mc, forge, release=None):
    """Paths are relative to pack.toml. Only install the automatic subset via packwiz."""
    index = 'hash-format = "sha256"\n'
    for m in sorted(mods, key=lambda x: x["fileID"]):
        name = f'mods/{m["projectID"]}-{m["fileID"]}.pw.toml'
        data = (f'name = {json.dumps(m["name"], ensure_ascii=False)}\n'
                f'filename = {json.dumps(m["file"], ensure_ascii=False)}\nside = "server"\n\n'
                f'[download]\nhash-format = "sha256"\nhash = "{m["sha256"]}"\n'
                'mode = "metadata:curseforge"\n\n[update.curseforge]\n'
                f'project-id = {m["projectID"]}\nfile-id = {m["fileID"]}\n').encode()
        index += f'\n[[files]]\nfile = "{name}"\nhash = "{sha(data)}"\nmetafile = true\n'
        yield name, data
    yield "index.toml", index.encode()
    version = release or f"{mc}-{forge}"
    yield "pack.toml", (f'name = "SDBF Server"\nversion = {json.dumps(version)}\npack-format = "packwiz:1.1.0"\n'
                        f'\n[index]\nfile = "index.toml"\nhash-format = "sha256"\nhash = "{sha(index.encode())}"\n'
                        f'\n[versions]\nforge = "{forge}"\nminecraft = "{mc}"\n').encode()


def write_meta(root, *args):
    for name, data in metadata(*args):
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)


def run(cmd, work, logname, timeout):
    log = CACHE / logname
    with log.open("wb") as out:
        try:
            result = subprocess.run(cmd, cwd=work, stdin=subprocess.DEVNULL, stdout=out,
                                    stderr=subprocess.STDOUT, timeout=timeout)
        except subprocess.TimeoutExpired as exc:
            raise ValueError(f"联网查询超时，详见 {log}") from exc
    return result.returncode, log.read_text(encoding="utf-8", errors="replace"), log


def detect(paths, mc, forge):
    exe = detector()
    with tempfile.TemporaryDirectory(dir=CACHE, prefix="detect-") as tmp:
        work = Path(tmp)
        write_meta(work, [], mc, forge)
        folder = work / "mods"
        folder.mkdir()
        # packwiz deletes matched inputs. Copies only, never symlink this folder.
        hashes = {}
        for key, src in paths.items():
            copy = folder / src.name
            shutil.copyfile(src, copy)
            require(digest(copy) == key, f"查询时文件发生变化 {src}")
            for alg in ("sha1", "md5"):
                hashes[alg, digest(copy, alg)] = key
        code, output, log = run([exe, "curseforge", "detect"], work, "cf-detect.log", 300)
        # Some builds issue an invalid empty /mods request after finding zero matches.
        if "Successfully matched 0 files" in output and "400 Bad Request" in output:
            return {}
        require(not code and "Detection complete!" in output, f"CurseForge 指纹查询未完成，详见 {log}")
        matches = {}
        for path in folder.rglob("*.pw.toml"):
            meta = tomllib.loads(path.read_text(encoding="utf-8"))
            h, ids = meta["download"], meta["update"]["curseforge"]
            key = hashes.get((h["hash-format"], h["hash"].lower()))
            if not key:
                print("忽略摘要不匹配的候选文件", meta["filename"])
                continue
            require(key not in matches, f"同一摘要匹配到多个文件 {paths[key]}")
            matches[key] = dict(name=meta["name"], projectID=ids["project-id"], fileID=ids["file-id"])
        return matches


def validate_new(items, mc, forge, *, keep_downloads=False):
    """Stock installer reports opted-out projects before downloading the rest."""
    installer = download(INSTALL_URL, CACHE / "packwiz-installer.jar", INSTALL_SHA, False)
    remaining = {m["fileID"]: m for m in items}
    require(len(remaining) == len(items), "CurseForge 文件 ID 重复")
    cmd = [java(), "-Djava.awt.headless=true", "-Dfile.encoding=UTF-8", "-cp", installer,
           INSTALL_MAIN, "-g", "-s", "server", META + "/pack.toml"]
    with tempfile.TemporaryDirectory(dir=CACHE, prefix="validate-") as tmp:
        work = Path(tmp)
        while remaining:
            write_meta(work / META, remaining.values(), mc, forge)
            code, output, log = run(cmd, work, "cf-validate.log", 1800)
            if not code:
                for m in remaining.values():
                    target = work / "mods" / m["file"]
                    require(target.is_file() and digest(target) == m["sha256"],
                            "在线文件校验失败 " + m["file"])
                    if keep_downloads:
                        dest = CACHE / "downloads" / m["file"]
                        dest.parent.mkdir(parents=True, exist_ok=True)
                        target.replace(dest)
                    m["mode"] = "auto"
                break
            links = re.findall(r"excluded from the CurseForge API[^\n]*\nPlease go to ("
                               + re.escape(MOD_URL) + r"[a-zA-Z0-9_-]+/files/(\d+)) and save", output)
            blocked = {int(fid): url for url, fid in links if int(fid) in remaining}
            require(blocked, f"无法确认 CurseForge 文件下载情况，详见 {log}")
            for fid, url in blocked.items():
                remaining.pop(fid).update(mode="manual", url=url)
                print("packwiz 无法直接下载，服务端将尝试 Curse Maven", url, flush=True)


def can_bundle_unmatched(item, profile):
    # Only explicitly permitted, single-ID mods from the instance's mods folder.
    ids = item["ids"]
    return (item.get("origin") == "client" and len(ids) == 1
            and ids[0] in profile.get("bundle_if_unmatched", ()))


def bundle_warning(item):
    return (f'{item["file"]}：未找到与本地 JAR 完全匹配的 CurseForge 文件，'
            '已直接内附到 mods。若已上传，请联网重新打包；内附发布仍需平台审核。')


def resolve(mods, manifest, profile, offline, refresh, *, shared=None, client=False):
    mc, forge = manifest["minecraft"], manifest["forge"]
    CACHE.mkdir(parents=True, exist_ok=True)
    cache = read_json(LOCK) if LOCK.exists() else {}
    old = {} if refresh else cache.copy()
    if shared is not None:
        old.update(shared)
    approvals = profile["approved_jars"]
    query, seen = {}, set()
    for path, m in mods:
        name = m["file"]
        require(name == path.name and not re.search(r'[\x00-\x1f|\\/:*?"<>]', name), f"文件名不安全 {name}")
        key = digest(path)
        require(key not in seen, f"发现重复 JAR 内容 {name}")
        seen.add(key)
        if client and m.get("origin") == "replacement":
            require(m["sha256"] == key, f"替换文件内容已改变 {name}")
            m["mode"] = "auto"
            continue
        m["sha256"] = key
        if name in approvals:
            require(approvals[name] == key, f"内附文件校验失败，请重新审核 {name}")
            m["mode"] = "bundled"
        elif key in old and old[key]["mode"] in ("auto", "manual"):
            require(old[key]["sha256"] == key, f"缓存摘要不一致 {name}")
            for prop in ("mode", "name", "projectID", "fileID", "url"):
                if prop in old[key]:
                    m[prop] = old[key][prop]
        else:
            query[key] = path
    fresh = {}
    if shared is not None:
        query = {key: src for key, src in query.items() if key not in shared}
    if query and not offline:
        print(f"按内容查询 {len(query)} 个模组的 CurseForge ID", flush=True)
        fresh = detect(query, mc, forge)
    new = []
    for _, m in mods:
        key = m["sha256"]
        if key in fresh:
            m.update(fresh[key])
            new.append(m)
        elif "mode" not in m and can_bundle_unmatched(m, profile):
            m.update(mode="bundled", bundled_unmatched=True, note=bundle_warning(m))
            print("警告  " + m["note"], flush=True)
        elif "mode" not in m:
            m["mode"] = "pending"
            m["note"] = next((profile["pending_notes"][mid] for mid in m["ids"]
                              if mid in profile["pending_notes"]), "无已验证的 ID，需确认。")
            print("待确认", m["file"], m["note"], flush=True)
    if new:
        print(f"验证 {len(new)} 个新匹配文件的下载权限和 SHA-256", flush=True)
        validate_new(new, mc, forge)
    items = manifest["included"]
    matched = [m for m in items if m["mode"] in ("auto", "manual")]
    for m in matched:
        require(all(type(m[k]) is int and m[k] > 0 for k in ("projectID", "fileID")), "无效的 CurseForge ID")
        if m["mode"] == "manual":
            require(re.fullmatch(re.escape(MOD_URL) + r"[\w-]+/files/" + str(m["fileID"]), m["url"]),
                    "手动下载链接错误")
    require(len({m["fileID"] for m in matched}) == len(matched), "重复的 CurseForge 文件 ID")
    # A client-only run must not evict server extras and vice versa.
    records = {m["sha256"]: m for m in matched}
    if shared is not None:
        shared.update(records)
        # Share negative results in this run only. An upload may match on the next run.
        shared.update({m["sha256"]: m for m in items if m["mode"] == "pending" or m.get("bundled_unmatched")})
    if not offline and query:
        for key in query:
            cache.pop(key, None)
        cache.update(records)
        with tempfile.TemporaryDirectory(dir=CACHE) as tmp:
            lock = Path(tmp) / "lock.json"
            lock.write_text(json.dumps(cache, ensure_ascii=False, indent=2), encoding="utf-8")
            lock.replace(LOCK)
    counts = {k: sum(m["mode"] == k for m in items) for k in ("auto", "manual", "bundled", "pending")}
    manifest["curseforge"].update(counts=counts)
    if client:
        print(f"客户端引用 {len(matched)} 个模组，内附 {counts['bundled']} 个，待处理 {counts['pending']} 个")
    else:
        manifest["curseforge"].update(packwiz_url=INSTALL_URL, packwiz_sha256=INSTALL_SHA)
        print("packwiz 自动下载 {auto}，Curse Maven 自动下载 {manual}，内附 {bundled}，待处理 {pending}".format(**counts))


def generated(manifest):
    mods = manifest["included"]
    for name, data in metadata((m for m in mods if m["mode"] == "auto"), manifest["minecraft"], manifest["forge"], manifest.get("release")):
        yield META + "/" + name, data
    rows = ["|".join(str(m.get(k, "")) for k in ("sha256", "mode", "file", "projectID", "fileID", "url"))
            for m in mods]
    yield META + "/mods.lock", ("\n".join(rows) + "\n").encode()
    lines = ["Run start.bat or sh start.sh first. The installer tries Curse Maven for the files linked below.",
             "If a download fails or an entry is PENDING, supply the exact JAR in mods/ or set SDBF_CLIENT_MODS.",
             "请先运行 start.bat 或 sh start.sh。脚本会通过 Curse Maven 自动下载下方有链接的模组。",
             "仅在下载失败或标记为 PENDING 时，才需将对应文件放入 mods/ 或设置 SDBF_CLIENT_MODS 指向配套客户端的 mods 目录。", ""]
    for m in mods:
        if m["mode"] in ("manual", "pending"):
            lines += [m["file"], m.get("url", "PENDING  " + m.get("note", "")), "SHA-256  " + m["sha256"], ""]
    yield "MANUAL-MODS.txt", "\n".join(lines).encode()
