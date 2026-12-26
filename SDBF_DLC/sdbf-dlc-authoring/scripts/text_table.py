"""把扩展包里玩家看得到的文字收成一张 CSV，供审校。只读文件，不把表格内容写回去。

用法：python text_table.py <工程目录> [--out docs/文案表.csv] [--java]
来源：pack.dc、语言文件、任务章节、脚本里带中文的字符串；--java 另收 Java 源码里带中文的字符串。
按「定位键」改对应的源文件，改完重新生成表格。用 Excel 或 UTF-8 编辑器打开。
"""
import argparse
import csv
import json
import re
from collections import Counter
from pathlib import Path

from dlc_common import js_parts, pack_dc, parse_snbt, read_text, resource_roots

KEEP = re.compile(r'%(?:\d+\$)?[-+.\d]*[a-zA-Z%]|[§&][0-9a-fk-or]|\$\{[^}]*\}|\{\d*\}')
CHINESE = re.compile(r'[一-鿿]')
KINDS = (('item.', '物品'), ('block.', '方块'), ('tooltip.', '物品提示'), ('jei.', 'JEI 说明'), ('effect.', '状态效果'),
         ('death.', '死亡消息'), ('key.', '按键'), ('itemGroup.', '创造栏'), ('curios.', '饰品位'),
         ('tetra.material.', 'Tetra 材料'), ('tetra.improvement.', 'Tetra 改造'), ('tetra.module.', 'Tetra 模块'),
         ('tetra.variant.', 'Tetra 部件'), ('tetra.slot.', 'Tetra 部位'), ('tetra/schematic/', 'Tetra 原理图'))


def collect(project, java):
    def row(kind, key, zh, en, source, note=''):
        return dict(类别=kind, 定位键=key, 中文=zh, 英文=en, 保留符号=' '.join(KEEP.findall(zh)), 源文件=source, 上下文=note)

    source = lambda path: path.relative_to(project).as_posix()
    meta = pack_dc(project)
    for section, kind in (('DisplayName', '正式名称'), ('description', '简介')):
        text = meta.get(section, {})
        yield row(kind, 'pack.' + section, text.get('zh_cn', ''), text.get('en_us', ''), 'pack/metadata/pack.dc')

    for root in resource_roots(project):
        for path in sorted(root.glob('assets/*/lang/zh_cn.json')):
            other = path.with_name('en_us.json')
            en = json.loads(read_text(other)) if other.is_file() else {}
            for key, zh in json.loads(read_text(path)).items():
                kind = next((name for prefix, name in KINDS if key.startswith(prefix)), '其他')
                yield row(kind, key, str(zh), str(en.get(key, '')), source(path))

    for path in sorted((project / 'pack').glob('config/ftbquests/quests/chapters/*.snbt')):
        chapter = parse_snbt(read_text(path))
        yield row('任务章节', f'chapter.{chapter["id"]}.title', chapter.get('title', ''), '', source(path))
        for quest in chapter.get('quests', []):
            title = quest.get('title', '')
            for field in ('title', 'subtitle'):
                if quest.get(field):
                    yield row('任务标题', f'quest.{quest["id"]}.{field}', quest[field], '', source(path))
            for i, line in enumerate(quest.get('description', [])):
                if line:
                    yield row('任务说明', f'quest.{quest["id"]}.description[{i}]', line, '', source(path), title)
            for task in quest.get('tasks', []):
                if task.get('title'):
                    yield row('任务条件', f'task.{task["id"]}.title', task['title'], '', source(path), title)

    scripts = sorted((project / 'pack/kubejs').rglob('*.js'))
    sources = sorted(project.glob('mod/src/main/java/**/*.java')) if java else []
    for path in scripts + sources:
        for line, value, before in js_parts(read_text(path))[1]:
            if CHINESE.search(value):
                yield row('脚本' if path.suffix == '.js' else 'Java', f'{source(path)}:{line}', value, '', source(path),
                          before.split('\n')[-1].strip())


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('project', type=Path)
    parser.add_argument('--out', type=Path, help='默认写到 <工程目录>/docs/文案表.csv')
    parser.add_argument('--java', action='store_true')
    opts = parser.parse_args()
    project = opts.project.resolve()
    rows = list(collect(project, opts.java))
    out = opts.out or project / 'docs/文案表.csv'
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open('w', encoding='utf-8-sig', newline='') as stream:
        writer = csv.DictWriter(stream, list(rows[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    print(f'{out}：{len(rows)} 条')
    print('，'.join(f'{k} {v}' for k, v in Counter(r['类别'] for r in rows).most_common()))
    missing = sum(1 for r in rows if not r['英文'] and r['类别'] not in ('脚本', 'Java') and not r['类别'].startswith('任务'))
    if missing:
        print(f'{missing} 条没有英文')


if __name__ == '__main__':
    main()
