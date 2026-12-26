"""取物品贴图的平均色，给 Tetra 材料的 tints（setTints）用。需要 Pillow。

用法：python item_tints.py --from <jar、放 jar 的目录或含 assets/ 的目录> [--from …] 物品ID [物品ID …]
      python item_tints.py --instance <实例的 minecraft 目录> 物品ID …
先找 textures/item 与 textures/block，再沿物品模型及父模型找贴图。--instance 会查全部模组、主包资源和原版。
输出 JSON：{"物品ID": "十六进制颜色"}。找不到的写到标准错误。
"""
import argparse
import io
import json
import sys
import zipfile
from pathlib import Path

from check_dlc import client_jar

try:
    from PIL import Image
except ImportError:
    sys.exit('需要 Pillow：python -m pip install pillow')


class Folder:
    """含 assets/ 的目录，读法与 ZipFile 相同。"""

    def __init__(self, root):
        self.root = Path(root)

    def namelist(self):
        return [p.relative_to(self.root).as_posix() for p in (self.root / 'assets').rglob('*') if p.is_file()]

    def read(self, name):
        return (self.root / name).read_bytes()


def sources(paths):
    for path in map(Path, paths):
        if (path / 'assets').is_dir():
            yield Folder(path)
        elif path.is_dir():
            for jar in sorted(path.glob('*.jar')):
                try:
                    yield zipfile.ZipFile(jar)
                except zipfile.BadZipFile:
                    print(f'跳过损坏的 jar：{jar.name}', file=sys.stderr)
        else:
            yield zipfile.ZipFile(path)


def split(ref):
    return ref.split(':', 1) if ':' in ref else ('minecraft', ref)


def texture(source, names, item):
    space, path = split(item)
    for kind in ('item', 'block'):
        if (name := f'assets/{space}/textures/{kind}/{path}.png') in names:
            return source.read(name)
    ref = f'{space}:item/{path}'
    for _ in range(5):                          # 物品模型最多往上找几层父模型
        space, path = split(ref)
        if (name := f'assets/{space}/models/{path}.json') not in names:
            return None
        model = json.loads(source.read(name))
        found = {k: v for k, v in model.get('textures', {}).items() if isinstance(v, str) and not v.startswith('#')}
        pick = next((found[k] for k in ('layer0', 'all', 'side', 'top', 'end') if k in found), next(iter(found.values()), None))
        if pick:
            space, path = split(pick)
            name = f'assets/{space}/textures/{path}.png'
            return source.read(name) if name in names else None
        if 'parent' not in model:
            return None
        ref = model['parent']


def average(png):
    data = Image.open(io.BytesIO(png)).convert('RGBA').tobytes()
    pixels = [data[i:i + 3] for i in range(0, len(data), 4) if data[i + 3] > 128]
    return '%02x%02x%02x' % tuple(sum(p[c] for p in pixels) // len(pixels) for c in range(3)) if pixels else None


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('items', nargs='+')
    parser.add_argument('--from', dest='paths', action='append', default=[])
    parser.add_argument('--instance', type=Path)
    opts = parser.parse_args()
    paths = list(opts.paths)
    if opts.instance:
        root = opts.instance.resolve()
        paths += [p for p in (root / 'kubejs', client_jar(root), root / 'mods') if p]
    pending, result = set(opts.items), {}
    for source in sources(paths):
        names = set(source.namelist()) if pending else set()
        for item in sorted(pending):
            png = texture(source, names, item)
            color = average(png) if png else None
            if color:
                result[item] = color
        pending -= result.keys()
    print(json.dumps({i: result[i] for i in opts.items if i in result}, ensure_ascii=False, indent=2))
    for item in sorted(pending):
        print(f'没有找到贴图：{item}', file=sys.stderr)


if __name__ == '__main__':
    main()
