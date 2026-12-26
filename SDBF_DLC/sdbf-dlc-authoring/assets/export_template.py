"""生成脚本样例：从一张定义表写出数据文件和语言文件。复制到 <工程>/tools/export.py 后改写。

用法：python tools/export.py [--out 目录]
不加 --out 时直接写到 GENERATED。先写到别的目录，用 diff_export.py 比对后再覆盖。
GENERATED 里只放生成结果，本次没有写到的旧文件会被删掉，不要把手写文件放进去。
"""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ID = 'my_pack'
GENERATED = ROOT / 'mod/src/generated/resources'
HAND_LANG = ROOT / 'tools/lang'                 # 手写的语言条目：zh_cn.json、en_us.json

# 定义表。每个数值只在这里写一次，按档给出（1–4 档）。
EFFECTS = [
    dict(id='ember_burst', zh='余烬爆发', en='Ember Burst', trigger='third_combo', cooldown=4,
         unit='ratio', values={2: 0.612, 3: 0.834, 4: 1.17},
         desc_zh='第三段连击命中时爆开余烬', desc_en='The third combo hit bursts into embers'),
]

STEPS = (100, 10, 5, 1, 0.5, 0.1, 0.05, 0.01)


def nice(x, tolerance=0.05):
    """取整到改动不超过 tolerance 的最粗一级。"""
    for step in STEPS:
        rounded = round(x / step) * step
        if rounded and abs(rounded - x) <= tolerance * abs(x) + 1e-12:
            return round(rounded, 2)
    return x


def nice_ratio(x):
    """比例按百分点取整：0.612 → 0.6。"""
    return round(nice(x * 100) / 100, 6)


class Output:
    """先在内存里收齐全部文件，finish() 时一次写出。"""

    def __init__(self, root):
        self.root, self.files = root, {}

    def write(self, name, data):
        path = self.root / name
        if path in self.files:
            raise ValueError(f'重复写入 {name}')
        self.files[path] = json.dumps(data, ensure_ascii=False, indent=2) + '\n'

    def finish(self):
        """写出文件，删掉这次没有生成的旧文件。目录里没有一个文件认得时停下，防止指错目录。"""
        old = {p for p in self.root.rglob('*') if p.is_file()}
        if old and not old & self.files.keys():
            sys.exit(f'{self.root} 里没有以前生成的文件，像是指错了目录，没有写入。')
        for path, text in self.files.items():
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding='utf-8', newline='\n')
        for path in old - self.files.keys():
            path.unlink()
        for path in sorted(self.root.rglob('*'), reverse=True):
            if path.is_dir() and not any(path.iterdir()):
                path.rmdir()
        print(f'写入 {len(self.files)} 个文件，删除 {len(old - self.files.keys())} 个旧文件：{self.root}')


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--out', type=Path, default=GENERATED)
    out = Output(parser.parse_args().out.resolve())
    lang = {'zh_cn': {}, 'en_us': {}}

    effects = []
    for effect in EFFECTS:
        rounding = nice_ratio if effect['unit'] == 'ratio' else nice
        effects.append(dict(id=effect['id'], trigger=effect['trigger'], cooldown=effect['cooldown'],
                            values={str(tier): rounding(x) for tier, x in effect['values'].items()}))
        key = f'effect_text.{ID}.{effect["id"]}'
        for code, short in (('zh_cn', 'zh'), ('en_us', 'en')):
            lang[code][key + '.name'] = effect[short]
            lang[code][key + '.description'] = effect['desc_' + short]
    out.write(f'data/{ID}/effects.json', {'effects': effects})

    for code, entries in lang.items():
        hand = HAND_LANG / f'{code}.json'
        extra = json.loads(hand.read_text(encoding='utf-8')) if hand.is_file() else {}
        if entries.keys() & extra.keys():
            raise ValueError(f'手写与生成的语言键重复：{sorted(entries.keys() & extra.keys())}')
        out.write(f'assets/{ID}/lang/{code}.json', dict(sorted({**entries, **extra}.items())))

    out.finish()


if __name__ == '__main__':
    main()
