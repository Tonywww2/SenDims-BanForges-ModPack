"""Create a CurseForge-format client ZIP from the live instance and verified file IDs."""
import html
import fnmatch
import json
from pathlib import Path
import re
import zipfile

import cf_mods
import curseforge
from pack import TOOL, custom_files, digest, metadata, read_json, require, select_mods


def replace_mods(mods, settings, mc, forge, offline, refresh):
    """Use the verified release JAR for the build plan, leaving the instance and its ID cache intact."""
    for index, (source, item) in enumerate(mods):
        rule = settings.get("mod_replacements", {}).get(source.name)
        if not rule:
            continue
        require(digest(source) == rule["source_sha256"], f"替换源文件已变化，请重新审核 {source.name}")
        filename = rule["file"]
        require(Path(filename).name == filename and filename.endswith(".jar") and ":" not in filename,
                f"替换文件名无效 {filename}")
        require(rule["fileID"] not in settings.get("rejected_file_ids", []), f"替换文件已被平台拒绝 {filename}")
        target = cf_mods.CACHE / "downloads" / filename
        if refresh or not target.is_file():
            require(not offline, f"缺少客户端替换缓存，请先联网预检 {filename}")
            download = rule.copy()
            cf_mods.validate_new([download], mc, forge, keep_downloads=True)
            require(download["mode"] == "auto", f"无法自动验证替换文件 {filename}")
        require(target.is_file() and digest(target) == rule["sha256"], f"客户端替换文件校验失败 {filename}")
        ids, _, needs = metadata(target, for_client=True)
        require(ids and set(ids) == set(item["ids"]), f"替换前后模组 ID 不一致 {source.name}")
        missing = needs - {"minecraft", "forge"} - {i for _, m in mods for i in m["ids"]}
        require(not missing, f"替换文件 {filename} 缺少依赖 {sorted(missing)}")
        ref = {key: rule[key] for key in ("name", "file", "projectID", "fileID", "sha256")}
        mods[index] = (target, dict(ref, ids=ids, origin="replacement", replaces=source.name))


def lightspeed_205_config(data):
    # Forge checks comments too. Match the 2.0.5+hotfix spec without changing shared option values.
    data = re.sub(rb"(?m)^[ \t]*#Enable writing Lightspeed's -javaagent [^\r\n]*",
                  b"\t#Explicitly install bootstrap Agent JVM arguments for the next launch. Disabled by default "
                  b"to keep exported modpacks free of machine-specific startup paths. Restart after changing this option.",
                  data)
    data = data.replace(b"#Do not show the Java runtime recommendation after startup.",
                        b"#Do not show Lightspeed's bootstrap Agent recommendation on startup.")
    return re.sub(rb"(?m)^(?:[ \t]*#Show the completed JVM-to-menu[^\n]*\n)?"
                  rb"[ \t]*showStartupTime[ \t]*=[^\n]*(?:\n|$)", b"", data)


def client_files(settings, profile, release=None, *, lightspeed_205=False):
    # Share directory safety and backup exclusions, not the dedicated server's client filters.
    rules = read_json(TOOL / "files.json")
    rules["required"].extend(settings["required"])
    rules["optional"] = settings["optional"]
    rules["exclude_paths"] = settings["exclude_paths"] + profile["exclude_paths"]
    refs = settings["shader_refs"]
    embedded = set(settings["embedded_assets"])
    present = set()
    for path, src in curseforge.clean_overrides(custom_files(rules, release)):
        if path == "options.txt":
            lines = src.read_text(encoding="utf-8-sig").splitlines()
            src = ("\n".join("lastServer:" if line.startswith("lastServer:") else line
                             for line in lines) + "\n").encode()
        elif path == "config/lightspeed-common.toml" and lightspeed_205:
            src = lightspeed_205_config(src.read_bytes())
        elif path == "config/resolutionscaler.json":
            # Keep frame generation opt-in even if the developer enabled it locally.
            cfg = read_json(src)
            cfg.update(frameGenMode="OFF", upscalingEnabled=False, frameGenHudEnabled=False)
            for key in ("customGpuLabel", "customShaderProfile", "shaderAaBackup"):
                cfg.pop(key, None)
            src = (json.dumps(cfg, ensure_ascii=False, indent=2) + "\n").encode()
        elif path in ("config/oculus.properties", "config/embeddium-shaders.properties"):
            text = src.read_bytes().decode("utf-8")
            for name, ref in refs.items():
                text = text.replace("shaderPack=" + name, "shaderPack=" + ref["filename"])
            def select_shader(match):
                filename = match[1].replace("\\ ", " ")
                if replacement := settings.get("shader_replacements", {}).get(filename):
                    return "shaderPack=" + replacement
                selected = "shaderpacks/" + filename
                if any(fnmatch.fnmatchcase(selected.casefold(), pattern.casefold()) for pattern in settings["exclude_paths"]):
                    return "shaderPack=photon_v1.4_sdbf.zip"
                return match[0]
            text = re.sub(r"(?m)^shaderPack=([^\r\n]+)", select_shader, text)
            src = text.encode()
        elif path.startswith("shaderpacks/"):
            filename = path.removeprefix("shaderpacks/")
            if filename in refs:
                ref = refs[filename]
                require(digest(src) == ref["sha256"], f"光影内容已改变，请核对项目和文件 ID {path}")
                present.add(filename)
                continue
            if filename.endswith(".txt") and filename[:-4] in refs:
                path = "shaderpacks/" + refs[filename[:-4]]["filename"] + ".txt"
            elif path not in embedded and not (filename.endswith(".txt") and path[:-4] in embedded):
                raise ValueError(f"未分类的光影，请检查 client.json {path}")
        if path in embedded:
            require(zipfile.is_zipfile(src), f"损坏的资源包或光影 {path}")
            present.add(path)
        elif path.startswith("resourcepacks/"):
            raise ValueError(f"未分类的资源包，请检查 client.json {path}")
        require(not path.lower().endswith((".jar", ".exe", ".dll", ".ps1", ".bat", ".cmd")),
                f"客户端配置中混入程序文件 {path}")
        yield "overrides/" + path, src
    missing = (set(refs) | embedded) - present
    require(not missing, f"缺少客户端资源 {sorted(missing)}")


def references(manifest):
    return [item for item in manifest["included"] if item["mode"] in ("auto", "manual")] + manifest["shaders"]


def descriptor(manifest):
    refs = sorted(references(manifest), key=lambda i: i["projectID"])
    require(all(type(i[k]) is int and i[k] > 0 for i in refs for k in ("projectID", "fileID")),
            "客户端项目或文件 ID 无效")
    require(len({i["projectID"] for i in refs}) == len(refs), "客户端清单内有重复项目 ID")
    require(len({i["fileID"] for i in refs}) == len(refs), "客户端清单内有重复文件 ID")
    rejected = set(manifest.get("rejected_file_ids", [])) & {i["fileID"] for i in refs}
    require(not rejected, f"客户端仍在引用已被平台拒绝的文件 ID {sorted(rejected)}")
    game = dict(version=manifest["minecraft"], recommendedRam=manifest["recommendedRam"],
                modLoaders=[dict(id="forge-" + manifest["forge"], primary=True)])
    return dict(minecraft=game, manifestType="minecraftModpack", manifestVersion=1,
                name=manifest["name"], version=manifest["release"], author=manifest["author"],
                files=[dict(projectID=i["projectID"], fileID=i["fileID"], required=True) for i in refs],
                overrides="overrides")


def assemble(mc, forge, release, offline, refresh, shared):
    settings = read_json(TOOL / "client.json")
    profile = read_json(TOOL / "curseforge.json")
    # A client-only exception takes precedence over fingerprint results and cached IDs.
    profile["approved_jars"].update(settings.get("approved_jars", {}))
    settings["exclude_ids"].update(profile["exclude_ids"])
    mods, skipped = select_mods(settings, mc, offline, for_client=True)
    replace_mods(mods, settings, mc, forge, offline, refresh)
    missing = set(settings["required_ids"]) - {mid for _, item in mods for mid in item["ids"]}
    require(not missing, f"客户端缺少必要模组 {sorted(missing)}")
    info = dict(minecraft=mc, forge=forge, release=release, name=settings["name"], author=settings["author"],
                recommendedRam=settings["recommendedRam"], included=[m for _, m in mods], excluded=skipped,
                shaders=list(settings["shader_refs"].values()), curseforge={}, review=[],
                rejected_file_ids=settings.get("rejected_file_ids", []))
    cf_mods.resolve(mods, info, profile, offline, refresh, shared=shared, client=True)
    old_lightspeed = any(m.get("fileID") == 9219287 for _, m in mods)
    entries = list(client_files(settings, profile, release, lightspeed_205=old_lightspeed))
    for path, mod in mods:
        if "replaces" in mod:
            info["review"].append(f'客户端替换 {mod["replaces"]} → {mod["file"]}，'
                                  f'引用 CurseForge {mod["projectID"]} / {mod["fileID"]}。')
        if mod["mode"] == "bundled":
            entries.append(("overrides/mods/" + path.name, path))
            for mid in mod["ids"]:
                if mid in settings["review"]:
                    info["review"].append(mod["file"] + "  " + settings["review"][mid])
    desc = descriptor(info)
    entries.append(("manifest.json", (json.dumps(desc, indent=2, ensure_ascii=False) + "\n").encode()))
    links = [f'<li><a href="https://www.curseforge.com/projects/{r["projectID"]}">'
             f'{html.escape(r["name"])}</a></li>' for r in sorted(references(info), key=lambda r: r["name"].casefold())]
    entries.append(("modlist.html", ("<ul>\n" + "\n".join(links) + "\n</ul>\n").encode()))
    print(f"客户端共 {len(mods)} 个模组，排除 {len(skipped)} 个，另引用 {len(info['shaders'])} 个光影")
    return entries, info, mods


def check_zip(archive, info, expected, *, external=False):
    """Re-open generated ZIPs, or audit an untouched CurseForge App export against the build plan."""
    with zipfile.ZipFile(archive) as z:
        files = [i for i in z.infolist() if not i.is_dir()]
        names = {i.filename for i in files}
        require(len({n.casefold() for n in names}) == len(files), "客户端 ZIP 存在重名路径")
        require("manifest.json" in names, "缺少根目录 manifest.json")
        desc = json.loads(z.read("manifest.json").decode("utf-8-sig"))
        wanted = descriptor(info)
        problems = []
        for key in ("manifestType", "manifestVersion", "overrides", "version"):
            if desc.get(key) != wanted[key]:
                problems.append(f"{key} 应为 {wanted[key]}")
        for key in ("version", "modLoaders"):
            if desc.get("minecraft", {}).get(key) != wanted["minecraft"][key]:
                problems.append(f"Minecraft {key} 与当前实例不一致")
        actual = {item["projectID"]: item["fileID"] for item in desc["files"]}
        bad = set(info.get("rejected_file_ids", [])) & set(actual.values())
        if bad:
            problems.append(f"清单引用了已被平台拒绝的文件 ID {sorted(bad)}")
        if len(actual) != len(desc["files"]) or not all(r.get("required") is True for r in desc["files"]):
            problems.append("存在重复项目或非必选文件")
        for ref in references(info):
            pid, fid = ref["projectID"], ref["fileID"]
            if actual.pop(pid, None) != fid:
                problems.append(f'{ref["name"]} 应引用 {pid} / {fid}')
        if actual:
            problems.append(f"额外项目 {sorted(actual)}")
        extras = names - expected.keys()
        absent = expected.keys() - names
        if external:
            absent -= {"modlist.html"}
        if extras:
            problems.append(f"多出 {len(extras)} 个文件，包括 " + "、".join(sorted(extras)[:6]))
        if absent:
            problems.append(f"缺少 {len(absent)} 个文件，包括 " + "、".join(sorted(absent)[:6]))
        diff = [p for p in sorted(names & expected.keys()) if p.startswith("overrides/")
                and cf_mods.sha(z.read(p)) != expected[p]]
        if diff:
            problems.append(f"内容不同的文件共 {len(diff)} 个，包括 " + "、".join(diff[:8]))
        require(not problems, "客户端发布检查未通过\n" + "\n".join(problems))
        jars = {"overrides/mods/" + i["file"]: i["sha256"] for i in info["included"] if i["mode"] == "bundled"}
        require({p for p in names if p.lower().endswith(".jar")} == jars.keys(), "客户端内附 JAR 与批准清单不一致")
        for p, checksum in jars.items():
            require(cf_mods.sha(z.read(p)) == checksum, f"内附模组校验失败 {p}")
        for path in names:
            key = path.casefold()
            require(key in ("manifest.json", "modlist.html") or key.startswith("overrides/"), f"非法根目录项 {path}")
            require(".." not in Path(key).parts and "\\" not in key and ":" not in key and not re.search(
                r"/(?:yes_steve_model|yesstevemodel|ysm|probe|dlc3|sdbf[-_]dlc3)(?:[/._-]|$)"
                r"|/jei/world/|/offlinepass/|/servers\.dat|\.bak(?:\.|$)", key), f"客户端禁用路径 {path}")
        require(b"dlc3" not in z.read("overrides/config/dlc_manager/order.dc").lower(), "DLC3 仍处于启用状态")
        require(not re.search(rb"(?m)^lastServer:[^\r\n]+", z.read("overrides/options.txt")), "残留上次连接记录")
    print("客户端 ZIP、项目 ID、光影引用、内附例外和隐私检查通过")


def report(info):
    lines = ["# SDBF 客户端 " + info["release"], "",
             f"Minecraft {info['minecraft']} / Forge {info['forge']}，共 {len(info['included'])} 个模组。",
             "由本机脚本生成，未经过 CurseForge App 导出或平台审核。", ""]
    for mode, title in (("pending", "待处理"), ("bundled", "本地批准内附"), ("excluded", "排除")):
        lines += ["## " + title, ""]
        items = info["excluded"] if mode == "excluded" else [i for i in info["included"] if i["mode"] == mode]
        if not items:
            lines.append("无。")
        for m in items:
            lines.append(f'- `{m["file"]}`  ' + (m.get("reason") or m.get("note") or m["sha256"]))
        lines.append("")
    lines += ["## 发布前核对", ""] + ["- " + s for s in info["review"]]
    lines += ["", "## CurseForge 引用", "", "| 模组或光影 | 项目 ID | 文件 ID |", "| --- | ---: | ---: |"]
    for item in references(info):
        lines.append(f'| {item["name"].replace("|", " ")} | {item["projectID"]} | {item["fileID"]} |')
    return "\n".join(lines) + "\n"
