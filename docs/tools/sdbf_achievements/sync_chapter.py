"""Update the generated FTB achievement nodes from the KubeJS definitions."""

import argparse
import json
from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[3]
DEFINITIONS = ROOT / 'kubejs/server_scripts/achievements/definitions.js'
CHAPTER = ROOT / 'config/ftbquests/quests/chapters/advancement.snbt'
QUEST_NODE = re.compile(r'(?ms)^\t\t\{\n.*?^\t\t\}')
GENERATED_ID = re.compile(r'(?m)^\t\t\tid: "(5DBFA001[0-9A-F]{8})"')


def ftb_id(achievement_id, prefix):
    value = 0
    for char in achievement_id:
        value = (value * 31 + ord(char)) & 0xffffffff
    return f'{prefix}{value:08X}'


def snbt_string(text):
    return json.dumps(text, ensure_ascii=False)


def quest_node(definition, route, existing=None):
    quest_id = ftb_id(definition['id'], '5DBFA001')
    task_id = ftb_id(definition['id'], '5DBFA002')
    x, y = definition['position']
    description = ['正在读取个人成就…', definition['description']]
    if definition['criteria'].get('noOtto'):
        description.append('创建世界时选择 otto 空岛，或曾加入使用 otto 空岛的队伍，均无法获得此成就。退队后限制仍然有效。')
    if definition['criteria'].get('route'):
        for index, step in enumerate(route):
            if index % 7 == 0:
                description.append('{@pagebreak}')
            description.append(f'{index + 1}. ' + '、'.join(goal['label'] for goal in step))
    lines = '\n'.join('\t\t\t\t' + snbt_string(text) for text in description)
    description = '[\n' + lines + '\n\t\t\t]'
    if existing:
        # FTB reorders fields on save. Keep the editor's positions and node settings.
        fields = {'description': description, 'title': snbt_string(definition['title'])}
        if '\n\t\t\ticon: "' in existing:
            fields['icon'] = snbt_string(definition['icon'])
        for field, value in fields.items():
            pattern = rf'(?ms)^\t\t\t{field}: .*?(?=^\t\t\t\w+:|^\t\t\}})'
            existing, count = re.subn(pattern, lambda _: f'\t\t\t{field}: {value}\n', existing)
            if count != 1:
                raise ValueError(f'Expected one {field} on {quest_id}')
        return existing
    return '\n'.join([
        '\t\t{',
        f'\t\t\tid: "{quest_id}"',
        f'\t\t\ttitle: {snbt_string(definition["title"])}',
        f'\t\t\ticon: {snbt_string(definition["icon"])}',
        f'\t\t\tdescription: {description}',
        '\t\t\tshape: "hexagon"',
        '\t\t\toptional: true',
        '\t\t\ttasks: [{',
        f'\t\t\t\tid: "{task_id}"',
        '\t\t\t\ttype: "custom"',
        '\t\t\t\ttitle: "个人成就"',
        '\t\t\t}]',
        f'\t\t\tx: {float(x)}d',
        f'\t\t\ty: {float(y)}d',
        '\t\t}',
    ])


def render_existing_chapter(source, definitions, route):
    generated = {match[1]: node for node in QUEST_NODE.finditer(source)
                 if (match := GENERATED_ID.search(node[0]))}
    closing = source.index('\n\t]\n\ttitle:')
    boundary = next(iter(generated.values())).start() if generated else closing
    trimmed = source[:boundary].rstrip(',\n')
    existing_ids = set(re.findall(r'(?m)^\s*id: "([0-9A-F]+)"', trimmed))
    ids = set()
    nodes = []
    for definition in definitions:
        identity = definition['id']
        if not re.fullmatch('[a-z][a-z0-9_]*', identity):
            raise ValueError(f'Invalid achievement ID: {identity}')
        quest_id = ftb_id(identity, '5DBFA001')
        if quest_id in ids or quest_id in existing_ids or ftb_id(identity, '5DBFA002') in existing_ids:
            raise ValueError(f'Colliding FTB ID for {identity}: {quest_id}')
        ids.add(quest_id)
        old = generated.get(quest_id)
        nodes.append(quest_node(definition, route, old[0] if old else None))
    # Keep a hand-placed chapter introduction or any other valid editor focus.
    focus = re.search(r'(?m)^\tautofocus_id: "([0-9A-F]+)"$', trimmed)
    if focus and focus[1] not in existing_ids | ids:
        fallback = ftb_id(definitions[0]['id'], '5DBFA001')
        trimmed = trimmed[:focus.start(1)] + fallback + trimmed[focus.end(1):]
    return trimmed + '\n' + '\n'.join(nodes) + source[closing:]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='Check for stale generated nodes without updating the chapter')
    args = parser.parse_args()
    data = DEFINITIONS.read_text(encoding='utf-8')
    definitions = json.loads(data.split('let sdbfAchievementDefinitions = ', 1)[1].strip().removesuffix(';'))
    observed = set()
    for step in definitions['route']:
        if not step:
            raise ValueError('An ordered route step needs at least one goal')
        for goal in step:
            key = goal['kind'], goal['target']
            if key in observed:
                raise ValueError(f'Repeated ordered route goal: {key}')
            observed.add(key)
    source = CHAPTER.read_text(encoding='utf-8')
    output = render_existing_chapter(source, definitions['achievements'], definitions['route'])
    if args.check:
        if source != output:
            parser.exit(1, 'The generated FTB achievement chapter is out of date.\n')
    elif source != output:
        CHAPTER.write_text(output, encoding='utf-8')


if __name__ == '__main__':
    main()
