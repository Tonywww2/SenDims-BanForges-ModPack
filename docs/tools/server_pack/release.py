"""Build the SDBF client and server release together. Python 3.11+."""
import argparse
from datetime import date, datetime
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import zipfile

import client
import cf_mods
import pack
from pack import require

OUTPUT = pack.OUTPUT.parent / "packs"
TARGETS = {"1": "both", "2": "client", "3": "server", "4": "local", "5": "check", "6": "audit"}
TITLES = dict(both="客户端 + 服务端附件", client="客户端", server="服务端附件",
              local="本地完整服务端", check="双端预检", audit="核对已有客户端 ZIP")


def version(raw, today=None):
    raw = raw.strip()
    require(re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,39}", raw)
            and ".." not in raw and not raw.endswith("."), "版本号可用字母、数字、点、下划线和短横线")
    match = re.fullmatch(r"(r_|pr_)?(\d{4}|\d{6})([a-zA-Z]|[._-][A-Za-z0-9_.-]+)?", raw, re.I)
    if match:
        prefix, digits, suffix = match.groups()
        if len(digits) == 4:
            digits = (today or date.today()).strftime("%y") + digits
        try:
            date(2000 + int(digits[:2]), int(digits[2:4]), int(digits[4:]))
        except ValueError as exc:
            raise ValueError(f"无效日期 {digits}，请用 MMDD 或 YYMMDD") from exc
        return (prefix or "r_").lower() + digits + (suffix or "")
    require(raw.lower() not in ("r", "pr") and not raw.lower().startswith(("r_", "pr_"))
            and not raw.isdigit(), "请输入有效日期，例如 r_261228、261228 或 1228")
    return raw


def menu():
    print("\n  SDBF  |  千界万锻 · 打包工具\n  " + "─" * 36)
    for key, mode in TARGETS.items():
        print(f"   {key}   {TITLES[mode]}")
    print("   0   退出\n")
    while True:
        value = input("选择操作 [1] > ").strip() or "1"
        if value == "0":
            return None
        if value in TARGETS:
            return TARGETS[value]
        print("请选择 0 到 6。")


def ask_version():
    today = date.today()
    default = today.strftime("r_%y%m%d")
    print("\n  回车使用当天版本 r_YYMMDD。输入 MMDD 自动补年份，输入 YYMMDD 自动补 r_。")
    while True:
        raw = input(f"发布版本 [{default}] > ").strip() or default
        try:
            return version(raw, today)
        except ValueError as exc:
            print(exc)


def compare(cli, srv):
    """The server can omit client-only files and add explicit server-only mods."""
    require(all(cli[k] == srv[k] for k in ("minecraft", "forge", "release")), "双端游戏、Forge 或发布版本不同")
    by_file = {i["file"]: i for i in cli["included"]}
    shared = 0
    for item in srv["included"]:
        name = item["file"]
        if item["origin"] != "client":
            require(name not in by_file and not any(set(item["ids"]) & set(i["ids"]) for i in by_file.values()),
                    f"服务端额外模组混入客户端 {name}")
            continue
        other = by_file.get(name)
        require(other and all(other.get(k) == item.get(k) for k in ("sha256", "projectID", "fileID", "mode")),
                f"双端模组缺失或版本不同 {name}")
        shared += 1
    count = 0
    for path, checksum in srv["files"].items():
        if path.startswith(("kubejs/", "defaultconfigs/", "SDBF_DLC/", "config/", "configs/")):
            require(cli["files"].get("overrides/" + path) == checksum, f"双端共有配置缺失或不同 {path}")
            count += 1
    print(f"双端校验通过，共有 {shared} 个模组和 {count} 个配置、脚本或补丁文件")
    return shared, count


def hashes(entries):
    return {n: pack.digest(src) if isinstance(src, Path) else cf_mods.sha(src) for n, src in entries}


def write_client(path, bundle):
    entries, info, _ = bundle
    info["files"] = pack.write_zip(path, entries)
    client.check_zip(path, info, info["files"])
    info["sha256"] = pack.digest(path)
    path.with_suffix(".json").write_text(json.dumps(info, ensure_ascii=False, indent=2), encoding="utf-8")
    path.with_suffix(".md").write_text(client.report(info), encoding="utf-8")


def publish(work, final, tag):
    """Commit the version only after all ZIPs, tests and cross-checks succeeded."""
    target = pack.ROOT / pack.VERSION_FILE
    staged = work.parent / target.name
    staged.write_bytes(pack.version_bytes(tag))
    work.rename(final)
    try:
        staged.replace(target)
    except OSError:
        final.rename(work)
        raise


def run(target, tag, opts):
    mc, forge = pack.versions()
    print(f"\n{TITLES[target]}  |  SDBF_{tag}  |  Minecraft {mc}  |  Forge {forge}")
    plan = opts.plan or target in ("check", "audit")
    cli = srv = None
    shared = {}
    if target in ("both", "client", "check", "audit"):
        print("\n正在核对客户端模组、资源和发布设置…")
        cli = client.assemble(mc, forge, tag, opts.offline, opts.refresh, shared)
        for text in cli[1]["review"]:
            print("提示  " + text)
    if target in ("both", "server", "check", "local"):
        print("\n正在核对服务端模组和配置…")
        srv = pack.assemble(mc, forge, opts.offline, target != "local", opts.refresh, tag, shared)
    pending = {item["file"]: item for bundle in (cli, srv) if bundle
               for item in bundle[1]["included"] if item.get("mode") == "pending"}
    if plan:
        for bundle in (cli, srv):
            if bundle:
                bundle[1]["files"] = hashes(bundle[0])
        if cli and srv:
            compare(cli[1], srv[1])
        if target == "audit":
            client.check_zip(opts.audit, cli[1], cli[1]["files"], external=True)
        require(not pending, f"预检有 {len(pending)} 个未匹配文件，请检查上方清单")
        print("检查完成，没有生成 ZIP。")
        return 0
    dest = OUTPUT / ("pending" if pending else "builds")
    dest.mkdir(parents=True, exist_ok=True)
    prefix = ("PREVIEW-" if pending else "") + "SDBF_" + tag
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    final = dest / f"{prefix}_{target}_{stamp}"
    require(not final.exists(), "同一秒已经生成过此版本，请稍后重试")
    with tempfile.TemporaryDirectory(dir=dest, prefix="stage-") as stage:
        work = Path(stage) / "result"
        work.mkdir()
        paths = []
        if cli:
            path = work / (prefix + ".zip")
            print("\n生成客户端 " + path.name)
            write_client(path, cli)
            paths.append(path)
        if srv:
            suffix = "-LocalServer" if target == "local" else "-ServerPack"
            path = work / (prefix + suffix + ".zip")
            print("\n生成服务端 " + path.name)
            pack.write_server(path, srv, opts.test)
            paths.append(path)
        summary = [f"# SDBF {tag}", "", f"Minecraft {mc} / Forge {forge}", ""]
        if cli and srv:
            common, count = compare(cli[1], srv[1])
            summary += [f"双端共有 {common} 个模组，{count} 个配置、脚本及补丁文件已逐一核对。", ""]
        if pending:
            summary += ["**预览包，不能发布。**", ""] + [
                f'- {i["file"]}  {i["note"]}  {i["sha256"]}' for i in pending.values()]
        if cli:
            summary += ["", "## 平台审核提示", "",
                        "客户端为自动生成的 CurseForge 格式包。官方提交要求使用 CurseForge App 导出。"]
            summary += ["- " + s for s in cli[1]["review"]]
        fallback_warnings = sorted({i["note"] for bundle in (cli, srv) if bundle
                                    for i in bundle[1]["included"] if i.get("bundled_unmatched")})
        if fallback_warnings:
            summary += ["", "## 未匹配的自有模组已直接内附", ""] + ["- " + s for s in fallback_warnings]
        summary += ["", "## SHA-256", ""] + [f"- {p.name}  {pack.digest(p)}" for p in paths]
        (work / "README.md").write_text("\n".join(summary) + "\n", encoding="utf-8")
        if getattr(opts, "ai", False) and not pending:
            # Build locally before committing the release. Never add private caches or sources to a ZIP.
            builder = pack.ROOT / "docs/tools/ai_builder/export_artifacts.py"
            result = subprocess.run([sys.executable, "-X", "utf8", builder, "--release", tag, "--rehash"])
            require(result.returncode == 0, "问答知识包构建失败，未发布此次打包结果")
        publish(work, final, tag)
    print(f"已写入 {pack.VERSION_FILE}  {tag}")
    print("\n输出目录  " + str(final))
    for path in paths:
        print(f"  {path.name}  {(final / path.name).stat().st_size / 1048576:.1f} MiB")
    if pending:
        print(f"有 {len(pending)} 个未匹配的文件，仅生成预览，请查看 README.md。")
        return 2
    if cli:
        print("客户端为自动生成的 CurseForge 格式包。官方提交请用 CurseForge App 导出，再用菜单 6 核对。")
    return 0


def main():
    parser = argparse.ArgumentParser(description="SDBF 双端打包工具，直接运行打开菜单")
    parser.add_argument("target", nargs="?", choices=tuple(TITLES))
    parser.add_argument("-v", "--version", metavar="VERSION", help="发布版本 r_YYMMDD，可简写为 YYMMDD 或 MMDD，例如 r_261228")
    parser.add_argument("--plan", action="store_true", help="只检查，不写入发布目录")
    parser.add_argument("--ai", action="store_true", help="正式打包时同步生成本地 dist/SENDIMS_CHAT_PACK.md，不放入 ZIP")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--offline", action="store_true", help="仅使用本地缓存")
    group.add_argument("--refresh", action="store_true", help="重新识别并验证所有模组")
    parser.add_argument("--test", metavar="EULA", type=Path, help="使用已接受的 eula.txt 进行服务端启动测试")
    parser.add_argument("--audit", metavar="ZIP", type=Path, help="核对现有的客户端 ZIP")
    opts = parser.parse_args()
    target = opts.target or ("audit" if opts.audit else "both" if opts.version else menu())
    if target is None:
        return 0
    if opts.test and (opts.plan or target not in ("both", "server", "local") or not opts.test.is_file()):
        parser.error("--test 需要生成服务端并提供已有的 eula.txt")
    if opts.refresh and target == "local":
        parser.error("本地完整版无需 --refresh")
    if opts.audit and target != "audit":
        parser.error("--audit 仅适用于核对已有客户端 ZIP")
    if target == "audit" and not opts.audit:
        opts.audit = Path(input("客户端 ZIP 路径 > ").strip().strip('"'))
    if target == "audit":
        require(opts.audit.is_file(), "未找到客户端 ZIP")
    tag = version(opts.version) if opts.version is not None else ask_version()
    return run(target, tag, opts)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, KeyError, zipfile.BadZipFile) as exc:
        sys.exit(f"\n操作未完成，{exc}")
    except (KeyboardInterrupt, EOFError):
        sys.exit("\n已取消。")
