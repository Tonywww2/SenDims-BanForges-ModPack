"""CurseForge Additional File. Build from the current server selection, never a client export."""
import hashlib
import json
from pathlib import Path
import re
import zipfile
import cf_mods


def clean_overrides(entries):
    """Apply the same public exclusions to both exports, never to the live instance."""
    for rel, src in entries:
        if rel == "config/dlc_manager/order.dc":
            lines = src.read_text(encoding="utf-8-sig").splitlines(keepends=True)
            src = "".join(s for s in lines if not re.search(r"sdbf[-_]dlc3[-_]tetra", s, re.I)).encode()
        elif rel in ("config/jade/plugins.json", "config/jade/sort-order.json"):
            data = json.loads(src.read_text(encoding="utf-8-sig"))
            clean = {k: v for k, v in data.items() if k.partition(":")[0] != "yes_steve_model"}
            if len(clean) != len(data):
                src = (json.dumps(clean, indent=2, ensure_ascii=False) + "\n").encode()
        yield rel, src


def prepare(entries, manifest, libs, cache, tool, mods, profile, offline, refresh, shared=None):
    mc, forge = manifest["minecraft"], manifest["forge"]
    version = f"{mc}-{forge}"
    name = f"forge-{version}-installer.jar"
    installer = libs / "net/minecraftforge/forge" / version / name
    if not installer.is_file():
        installer = cache / version / "installer.jar"
    with zipfile.ZipFile(installer) as jar:
        installer_profile = json.loads(jar.read("install_profile.json"))
        if installer_profile.get("version") != f"{mc}-forge-{forge}":
            raise ValueError(f"Forge 安装器版本错误 {installer}")
        # Forge checks both lists in order, including repeated coordinates.
        libraries = len(installer_profile["libraries"]) + len(json.loads(jar.read("version.json"))["libraries"])
        processors = sum("server" in p.get("sides", ["server"]) for p in installer_profile["processors"])
    sha = hashlib.sha256(installer.read_bytes()).hexdigest()
    url = f"https://maven.minecraftforge.net/net/minecraftforge/forge/{version}/{name}"
    manifest["curseforge"] = dict(installer_sha256=sha, installer_url=url)
    cf_mods.resolve(mods, manifest, profile, offline, refresh, shared=shared)
    result = list(cf_mods.generated(manifest))
    lock_sha = cf_mods.sha(dict(result)["server-pack/mods.lock"])
    result.extend(("mods/" + p.name, p) for p, info in mods if info["mode"] == "bundled")
    result.extend(clean_overrides(entries))
    for filename in ("start.bat", "start.sh", "README-Server.txt", "user_jvm_args.txt", "InstallMods.java", "StartupProgress.java"):
        data = (tool / filename).read_text(encoding="utf-8")
        data = data.replace("@VERSION@", version).replace("@SHA256@", sha).replace("@URL@", url)
        data = data.replace("@PW_URL@", cf_mods.INSTALL_URL).replace("@PW_SHA@", cf_mods.INSTALL_SHA)
        data = data.replace("@PW_MAIN@", cf_mods.INSTALL_MAIN)
        data = data.replace("@LOCK_SHA@", lock_sha)
        data = data.replace("@LIBRARIES@", str(libraries)).replace("@PROCESSORS@", str(processors))
        data = data.replace("@STATUS@", "PREVIEW / 待处理，勿发布" if manifest["curseforge"]["counts"]["pending"] else "Server Pack")
        if filename == "README-Server.txt" and manifest.get("release"):
            data = "SDBF " + manifest["release"] + "\n" + data
        if filename == "start.bat":
            data = data.replace("\n", "\r\n")
        result.append((filename, data.encode("utf-8")))
    return result


def verify(archive, manifest):
    with zipfile.ZipFile(archive) as z:
        names = set(z.namelist())
        required = {"start.bat", "start.sh", "user_jvm_args.txt", "server.properties",
                    "README-Server.txt", "InstallMods.java", "StartupProgress.java", "config/dlc_manager/order.dc"}
        if missing := required - names:
            raise ValueError(f"附件缺少 {missing}")
        for folder in ("mods/", "config/", "kubejs/"):
            if not any(n.startswith(folder) for n in names):
                raise ValueError(f"未找到服务端根目录 {folder}")
        policy = cf_mods.read_json(Path(__file__).with_name("curseforge.json"))
        approved = policy["approved_jars"]
        jars = {"mods/" + m["file"]: m for m in manifest["included"] if m["mode"] == "bundled"}
        if jars.keys() != {n for n in names if n.lower().endswith(".jar")}:
            raise ValueError("附件含未批准的 JAR 或缺少指定例外")
        for path, item in jars.items():
            checksum = item["sha256"]
            allowed = (approved.get(item["file"]) == checksum or
                       (item.get("bundled_unmatched") and cf_mods.can_bundle_unmatched(item, policy)))
            if not allowed or cf_mods.sha(z.read(path)) != checksum:
                raise ValueError("内附模组未经允许或 SHA-256 不一致 " + path)
        expected = dict(cf_mods.generated(manifest))
        if {n for n in names if n.startswith("server-pack/") or n == "MANUAL-MODS.txt"} != expected.keys():
            raise ValueError("附件中的 packwiz 清单不完整或包含未知文件")
        for path, data in expected.items():
            if z.read(path) != data:
                raise ValueError("模组安装清单不一致 " + path)
        for n in names:
            key = n.casefold()
            if (key.startswith(("libraries/", "overrides/", "world/", "saves/", "backups/", "logs/",
                                "config/offlinepass/", "kubejs/probe/", "hotai/"))
                    or key in ("manifest.json", "ops.json", "whitelist.json", "usercache.json", "eula.txt")
                    or re.search(r"(/|^)(yes_steve_model|yesstevemodel|ysm)([/._-]|$)|dlc3[-_]", key)
                    or not Path(n).parts or ".." in Path(n).parts or "\\" in n or ":" in n or n.startswith("/")):
                raise ValueError(f"附件含禁用路径 {n}")
        if b"dlc3" in z.read("config/dlc_manager/order.dc").lower():
            raise ValueError("附件仍在启用 DLC3")
        if re.search(rb"(?mi)^[ \t]*(?:rcon\.password|server-ip)[ \t]*=[ \t]*\S", z.read("server.properties")):
            raise ValueError("请勿在发布版设置固定 IP 或 RCON 密码")
        for script in ("start.sh", "start.bat"):
            data = z.read(script)
            if b"InstallMods.java" not in data or b"StartupProgress.java" not in data:
                raise ValueError(f"未调用服务端安装器或启动进度提示 {script}")
        pins = (cf_mods.INSTALL_URL, cf_mods.INSTALL_SHA, cf_mods.INSTALL_MAIN, cf_mods.sha(z.read("server-pack/mods.lock")),
                manifest["curseforge"]["installer_url"], manifest["curseforge"]["installer_sha256"])
        if not all(s.encode() in z.read("InstallMods.java") for s in pins):
            raise ValueError("未锁定 Forge、packwiz 安装器或模组清单")
    print("CurseForge Server Pack 目录和发布规则检查通过", flush=True)
