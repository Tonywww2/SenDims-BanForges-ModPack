"""比对两次导出的结果。生成脚本先写到另一个目录，看清改了什么，再覆盖正式目录。

用法：python diff_export.py <现有目录> <新导出的目录> [--limit 每个文件最多列几处] [--apply]
JSON 按值比较，列出「路径: 旧 → 新」；其他文件只说明不同。--apply 用新目录覆盖现有目录，并删掉新目录里没有的文件。
"""
import argparse
import json
import shutil
import sys
from collections import Counter
from pathlib import Path

import dlc_common                                                       # noqa: F401  设置控制台输出


def leaves(node, path=''):
    if isinstance(node, dict) and node:
        for key, value in node.items():
            yield from leaves(value, f'{path}/{key}')
    elif isinstance(node, list) and node:
        for i, value in enumerate(node):
            yield from leaves(value, f'{path}[{i}]')
    else:
        yield path or '/', node


def changes(old, new):
    try:
        a, b = (dict(leaves(json.loads(p.read_text(encoding='utf-8-sig')))) for p in (old, new))
    except ValueError:
        return ['内容不同']
    show = lambda table, key: json.dumps(table[key], ensure_ascii=False) if key in table else '无'
    return [f'{key}: {show(a, key)} → {show(b, key)}' for key in dict.fromkeys([*a, *b])
            if key not in a or key not in b or a[key] != b[key]]


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('current', type=Path)
    parser.add_argument('exported', type=Path)
    parser.add_argument('--limit', type=int, default=8)
    parser.add_argument('--apply', action='store_true')
    opts = parser.parse_args()
    if not opts.exported.is_dir():
        sys.exit(f'没有这个目录：{opts.exported}')
    listing = lambda root: {p.relative_to(root).as_posix(): p for p in root.rglob('*') if p.is_file()} if root.is_dir() else {}
    old, new = listing(opts.current), listing(opts.exported)
    count = Counter()
    for name in sorted(old.keys() | new.keys()):
        if name not in new:
            count['删除'] += 1
            print(f'- {name}')
        elif name not in old:
            count['新增'] += 1
            print(f'+ {name}')
        elif old[name].read_bytes() != new[name].read_bytes():
            lines = changes(old[name], new[name])
            count['修改' if lines else '只有格式不同'] += 1
            print(f'* {name}' + ('' if lines else '（只有格式不同）'))
            for line in lines[:opts.limit]:
                print('    ' + line)
            if len(lines) > opts.limit:
                print(f'    另有 {len(lines) - opts.limit} 处')
    print('，'.join(f'{k} {v}' for k, v in count.items()) or '完全相同')
    if opts.apply and old and not old.keys() & new.keys():
        sys.exit('两个目录没有一个文件同名，像是指错了目录，没有覆盖。')
    if opts.apply and count:
        for name in old.keys() - new.keys():
            old[name].unlink()
        shutil.copytree(opts.exported, opts.current, dirs_exist_ok=True)
        print(f'已覆盖 {opts.current}')


if __name__ == '__main__':
    main()
