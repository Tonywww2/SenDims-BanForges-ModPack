"""Run the newly built server from a fresh ZIP extraction on loopback only."""
import os
from pathlib import Path
import re
import shutil
import socket
import subprocess
import tempfile
import time
import zipfile


def smoke(archive, cache, java, eula, version, runtime=None, mods=None):
    if not re.search(rb"(?mi)^\s*eula\s*=\s*true\s*$", eula.read_bytes()):
        raise ValueError(f"测试服需要已接受的 Minecraft EULA 文件 {eula}")
    logfile = cache / (archive.stem + "-test.log")
    print(f"本机启动验证，日志 {logfile}", flush=True)
    with tempfile.TemporaryDirectory(prefix="test-", dir=cache) as tmp:
        work = Path(tmp)
        with zipfile.ZipFile(archive) as z:
            z.extractall(work)
        if runtime:
            libraries = runtime / "libraries"
            if not (libraries / "net/minecraftforge/forge" / version / f"forge-{version}-server.jar").is_file():
                raise ValueError("请先构建一次本地完整版以准备同版本 Forge 测试运行库")
            shutil.copytree(libraries, work / "libraries")
            # Keep --offline hermetic for the build. Exercise the real launcher
            # integrity checks against exact source files before Minecraft starts.
            (work / "mods").mkdir(exist_ok=True)
            for src, info in mods:
                if info["mode"] != "bundled":
                    shutil.copyfile(src, work / "mods" / src.name)
            cmd = ["cmd.exe", "/d", "/c", "start.bat"] if os.name == "nt" else ["sh", "start.sh"]
            if subprocess.run([*cmd, "--mods-only"], cwd=work, env={**os.environ, "SDBF_JAVA": str(java)}).returncode:
                raise ValueError("服务端模组启动前校验失败")
        shutil.copyfile(eula, work / "eula.txt")
        with socket.socket() as sock:
            sock.bind(("127.0.0.1", 0))
            port = sock.getsockname()[1]
        conf = work / "server.properties"
        props = conf.read_bytes()
        for key, value in {"server-ip": "127.0.0.1", "server-port": str(port),
                           "enable-rcon": "false", "enable-query": "false"}.items():
            props, count = re.subn(rb"(?m)^" + key.encode() + rb"=.*$", (key+"="+value).encode(), props)
            if count != 1:
                raise ValueError(f"测试端网络配置缺失或重复 {key}")
        conf.write_bytes(props)
        args = "win_args.txt" if os.name == "nt" else "unix_args.txt"
        cmd = [java, "@user_jvm_args.txt", f"@libraries/net/minecraftforge/forge/{version}/{args}", "nogui"]
        ready = False
        with logfile.open("wb") as out, logfile.open("rb") as read:
            proc = subprocess.Popen(cmd, cwd=work, stdin=subprocess.PIPE, stdout=out, stderr=subprocess.STDOUT)
            try:
                limit = time.monotonic() + 720
                tail = b""
                while proc.poll() is None and time.monotonic() < limit:
                    tail = (tail + read.read())[-65536:]
                    if b"Done (" in tail and b'For help, type "help"' in tail:
                        ready = True
                        print("服务器已就绪，发送 list 和 stop", flush=True)
                        proc.stdin.write(b"list\nstop\n")
                        proc.stdin.flush()
                        proc.wait(timeout=300)
                        break
                    time.sleep(1)
            finally:
                if proc.poll() is None:
                    proc.terminate()
                    try:
                        proc.wait(timeout=20)
                    except subprocess.TimeoutExpired:
                        proc.kill()
                        proc.wait()
                proc.stdin.close()
                for name in ("latest", "debug"):
                    src = work / "logs" / (name + ".log")
                    if src.is_file():
                        shutil.copyfile(src, cache / (archive.stem + "-" + name + ".log"))
        log = logfile.read_bytes()
        if not ready or proc.returncode != 0 or b"Stopping server" not in log:
            raise ValueError(f"启动或停止验证未通过，退出码 {proc.returncode}，请查看 {logfile}")
        return dict(ready=ready, exit_code=proc.returncode, host="127.0.0.1", port=port)
