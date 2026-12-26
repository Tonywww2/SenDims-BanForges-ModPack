"""把扩展包工程打成 DLC Manager 能装的 ZIP。

用法：python build_dlc.py <工程目录> [--test] [--skip-mod] [--name 前缀] [--instance <实例的 minecraft 目录>]
先做静态检查（有错误就停），再构建 mod/（有的话），最后写 dist/<前缀>-<版本>.zip。
--test 改写到实例的 SDBF_DLC/pack/<前缀>-dev.zip，供 DLC 管理器安装。前缀默认是工程目录名。
pack/ 里有 manifest.json 时打成 CurseForge 格式：清单放根目录，其余文件放进 overrides/。
"""
import argparse
import hashlib
import json
import os
import subprocess
import sys
import zipfile
from pathlib import Path

import check_dlc
from dlc_common import find_instance, gradle_properties, jar_toml, mod_ids, pack_dc, pack_files

STORED = ('.jar', '.zip', '.png', '.jpg', '.ogg')


def build_mod(project, skip):
    """构建模组并返回 jar。jar 名固定为 <mod_id>-<mod_version>.jar。"""
    props = gradle_properties(project)
    if not props:
        return None
    folder = project / 'mod'
    if not skip:
        wrapper = folder / ('gradlew.bat' if os.name == 'nt' else 'gradlew')
        if not wrapper.is_file():
            sys.exit(f'缺少 {wrapper}。从已有的 Forge 工程复制 gradlew、gradlew.bat 和 gradle/wrapper/。')
        if os.name != 'nt':
            wrapper.chmod(0o755)
        if subprocess.run([str(wrapper), '-p', str(folder), 'build'], cwd=folder).returncode:
            sys.exit('模组构建失败。')
    jar = folder / 'build/libs' / f'{props["mod_id"]}-{props["mod_version"]}.jar'
    if not jar.is_file():
        sys.exit(f'找不到 {jar}。去掉 --skip-mod 重新构建。')
    check_jar(jar, props)
    return jar


def check_jar(jar, props):
    """确认 jar 的模组 ID 正确，用到 Mixin 时映射表不为空。"""
    with zipfile.ZipFile(jar) as archive:
        if props['mod_id'] not in mod_ids(jar_toml(archive)):
            sys.exit(f'{jar.name} 的 mods.toml 里没有模组 {props["mod_id"]}。')
        names = set(archive.namelist())
        for name in names:
            if '/' in name or not name.endswith('.mixins.json'):
                continue
            config = json.loads(archive.read(name))
            if not any(config.get(side) for side in ('mixins', 'client', 'server')) or 'refmap' not in config:
                continue
            refmap = config['refmap']
            if refmap not in names or not json.loads(archive.read(refmap)).get('mappings'):
                sys.exit(f'{jar.name} 的 Mixin 映射表 {refmap} 缺失或为空，进游戏会找不到注入点。'
                         '在 mod/ 里运行 gradlew build --rerun-tasks 后再打包。')


def entries_of(project, jar):
    root = project / 'pack'
    files = {name: root / name for name in pack_files(project)}
    if 'metadata/pack.dc' not in files:
        sys.exit('pack/ 里缺少 metadata/pack.dc，或者它被 .gitignore 忽略了。')
    if jar:
        if f'mods/{jar.name}' in files:
            sys.exit(f'删掉 pack/mods/{jar.name}，扩展包自己的模组由本脚本放进去。')
        files[f'mods/{jar.name}'] = jar
    if 'manifest.json' in files:
        refs = json.loads(files['manifest.json'].read_text(encoding='utf-8-sig')).get('files', [])
        if not refs or not all(isinstance(r.get(k), int) for r in refs for k in ('projectID', 'fileID')):
            sys.exit('pack/manifest.json 的 files 要列出 projectID 与 fileID（整数）。')
        files = {n if n == 'manifest.json' else 'overrides/' + n: p for n, p in files.items()}
    return sorted(files.items())


def write_zip(target, entries):
    """先写临时文件，完成后再替换，时间戳固定，内容相同则 ZIP 相同。"""
    target.parent.mkdir(parents=True, exist_ok=True)
    temporary = target.with_name(f'.{target.name}.tmp')
    try:
        with zipfile.ZipFile(temporary, 'w') as archive:
            for name, source in entries:
                info = zipfile.ZipInfo(name, (1980, 1, 1, 0, 0, 0))
                info.external_attr = 0o100644 << 16
                info.compress_type = zipfile.ZIP_STORED if name.lower().endswith(STORED) else zipfile.ZIP_DEFLATED
                archive.writestr(info, source.read_bytes())
        with zipfile.ZipFile(temporary) as archive:
            if archive.testzip():
                sys.exit('ZIP 校验失败。')
        temporary.replace(target)
    finally:
        temporary.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('project', type=Path, nargs='?', default=Path('.'), help='扩展包工程目录，默认当前目录')
    parser.add_argument('--test', action='store_true', help='写到实例的 SDBF_DLC/pack/，不写 dist/')
    parser.add_argument('--skip-mod', action='store_true', help='用上次构建的 jar')
    parser.add_argument('--name', help='ZIP 文件名前缀')
    parser.add_argument('--instance', help='实例的 minecraft 目录')
    opts = parser.parse_args()
    project = opts.project.resolve()
    instance = find_instance(project, opts.instance)
    if opts.test and not instance:
        sys.exit('--test 需要实例。用 --instance 指定实例的 minecraft 目录。')

    report = check_dlc.run(project, instance, refs=False)
    if report.errors:
        report.show()
        sys.exit('先改掉上面的错误再打包。')
    jar = build_mod(project, opts.skip_mod)
    entries = entries_of(project, jar)

    prefix = opts.name or project.name
    if opts.test:
        target = instance / 'SDBF_DLC/pack' / f'{prefix}-dev.zip'
    else:
        target = project / 'dist' / f'{prefix}-{pack_dc(project)["basic"]["version"]}.zip'
    write_zip(target, entries)
    print(f'{target}\n{len(entries)} 个文件，{target.stat().st_size / 1024:.0f} KB，'
          f'SHA-256 {hashlib.sha256(target.read_bytes()).hexdigest()}')
    mods = [Path(name).name for name, _ in entries if name.endswith('.jar')]
    if mods:
        print('模组：' + '、'.join(mods))
    if report.warnings:
        print(f'另有 {len(report.warnings)} 条提示，运行 check_dlc.py 查看。')
    if opts.test:
        print('在游戏的拓展包管理器里安装并重启。已装同一版本时先卸载再装。')


if __name__ == '__main__':
    main()
