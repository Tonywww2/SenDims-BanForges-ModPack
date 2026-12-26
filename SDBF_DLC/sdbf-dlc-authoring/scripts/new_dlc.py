"""新建扩展包工程：目录、元数据、内容包骨架、设计文档和测试清单模板，可选 Forge 子工程。

用法：python new_dlc.py <标识> --name 中文名 --en-name 英文名 --author 作者 [--author 作者 …]
      [--dir 目标目录] [--version 0.1.0] [--mod] [--group com.example.mydlc] [--wrapper-from 已有的 Forge 工程]
目标目录已存在且不为空时停止，不覆盖任何文件。
"""
import argparse
import json
import re
import shutil
import sys
from pathlib import Path

import dlc_common                                                       # noqa: F401  设置控制台输出
from check_dlc import IDENTIFIER, VERSION

ASSETS = Path(__file__).resolve().parents[1] / 'assets'
WRAPPER = ('gradlew', 'gradlew.bat', 'gradle/wrapper/gradle-wrapper.jar', 'gradle/wrapper/gradle-wrapper.properties')


def copy_template(source, target, values):
    for path in sorted(source.rglob('*')):
        if path.is_dir():
            continue
        name = fill(path.relative_to(source).as_posix(), values).removesuffix('.tmpl')
        out = target / name
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(fill(path.read_text(encoding='utf-8'), values), encoding='utf-8', newline='\n')


def fill(text, values):
    return re.sub(r'\{\{(\w+)\}\}', lambda m: values[m[1]], text)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('id', help='标识，同时用作命名空间、内容包 ID 和模组 ID。发布后不能再改')
    parser.add_argument('--name', required=True, help='中文名')
    parser.add_argument('--en-name', required=True, help='英文名')
    parser.add_argument('--author', action='append', required=True, help='作者，可写多次')
    parser.add_argument('--dir', type=Path, help='目标目录，默认是当前目录下的 <标识>')
    parser.add_argument('--version', default='0.1.0')
    parser.add_argument('--mod', action='store_true', help='同时生成 Forge 子工程 mod/')
    parser.add_argument('--group', help='Java 包名，默认 com.sdbf.<标识>')
    parser.add_argument('--wrapper-from', type=Path, help='从这个 Forge 工程复制 Gradle 包装器')
    opts = parser.parse_args()
    if not IDENTIFIER.fullmatch(opts.id):
        sys.exit('标识要以小写字母开头，只含小写字母、数字、下划线，至少两个字符。')
    if not VERSION.fullmatch(opts.version):
        sys.exit('版本号写成 0.1.0 或 0.1.0-beta1。')
    target = (opts.dir or Path(opts.id)).resolve()
    if target.exists() and any(target.iterdir()):
        sys.exit(f'{target} 不是空目录。')

    group = opts.group or f'com.sdbf.{opts.id}'
    values = dict(
        ID=opts.id, VERSION=opts.version, NAME_ZH=opts.name, NAME_EN=opts.en_name,
        AUTHORS='、'.join(opts.author),
        AUTHORS_PROP=''.join(c if ord(c) < 128 else f'\\u{ord(c):04x}' for c in ', '.join(opts.author)),
        AUTHORS_LIST=json.dumps(opts.author, ensure_ascii=False),
        GROUP=group, GROUP_PATH=group.replace('.', '/'),
        CLASS=''.join(word.capitalize() for word in opts.id.split('_')))
    copy_template(ASSETS / 'project', target, values)
    if opts.mod:
        copy_template(ASSETS / 'mod', target / 'mod', values)
        for name in WRAPPER if opts.wrapper_from else ():
            (target / 'mod' / name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(opts.wrapper_from / name, target / 'mod' / name)
    print(f'已生成 {target}')
    print('接着：补全 pack/metadata/pack.dc 的简介，填 docs/设计.md，再开始写内容。')
    if opts.mod and not opts.wrapper_from:
        print('mod/ 还缺 Gradle 包装器：从已有的 Forge 工程复制 ' + '、'.join(WRAPPER))


if __name__ == '__main__':
    main()
