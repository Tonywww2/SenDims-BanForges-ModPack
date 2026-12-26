"""静态检查扩展包工程：元数据、脚本、数据、语言、贴图、任务章节，以及对主包物品和模组的引用。

用法：python check_dlc.py <工程目录> [--instance <实例的 minecraft 目录>] [--no-refs]
有错误时退出码为 1。提示需要人看一眼，不一定要改。只读文件，不改任何内容。
"""
import argparse
import json
import re
import shutil
import struct
import subprocess
import sys
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

from dlc_common import (Report, content_packs, find_instance, gradle_properties, installed_files, jar_toml, js_parts,
                        json_with_duplicates, mod_ids, mod_needs, open_jars, pack_dc, pack_files, parse_snbt, read_text,
                        read_toml, resource_roots)

VERSION = re.compile(r'\d+(?:\.\d+)*(?:[-+][A-Za-z0-9_.-]+)?')              # DLC Manager 的版本号格式
IDENTIFIER = re.compile(r'[a-z][a-z0-9_]{1,63}')                             # 同时满足模组 ID 与命名空间
QUEST_ID = re.compile(r'[0-7][0-9A-F]{15}')
RESOURCE_ID = re.compile(r'(?:\d+x\s*)?(#?)([a-z0-9_.-]+):([a-z0-9_./-]+)')
PLACEHOLDER = re.compile(r'%(?:\d+\$)?[-+.\d]*[a-zA-Z%]')
TOP_LEVEL = {'metadata', 'mods', 'config', 'defaultconfigs', 'kubejs', 'resourcepacks', 'shaderpacks', 'datapacks'}
CONTENT_DIRS = {'startup_scripts', 'server_scripts', 'client_scripts', 'common_scripts', 'mixin_scripts', 'assets', 'data'}
REFUSED = re.compile(r'config/dlc_manager/|sdbf_dlc/(?:tmp/|update/|info/(?:version|notice)\.dc|required/(?:notice\.dc|skip)$)', re.I)
SKIPPED_JARS = ('DLC-Manager-', 'architectury-', 'kotlinforforge-', 'fabric-language-kotlin-', 'malilib-', 'mafglib-', 'MaFgLib-')
SCRIPT_KINDS = ('startup_scripts', 'server_scripts', 'client_scripts', 'common_scripts')


def rel(path, project):
    return path.relative_to(project).as_posix()


# ---------------------------------------------------------------- 元数据

def check_metadata(project, instance, report):
    where = 'pack/metadata/pack.dc'
    try:
        meta = pack_dc(project)
    except (OSError, ValueError) as exc:
        report.error(where, f'读不出来：{exc}')
        return None
    basic, limits = meta.get('basic', {}), meta.get('modpack', {})
    identifier, version = str(basic.get('identifier', '')), str(basic.get('version', ''))
    if not IDENTIFIER.fullmatch(identifier):
        report.error(where, f'identifier「{identifier}」应为小写字母开头，只含小写字母、数字、下划线')
    if not VERSION.fullmatch(version):
        report.error(where, f'version「{version}」不合法，DLC Manager 会拒绝整个包。写成 1.2.0 或 1.2.0-beta1')
    if basic.get('platform', 'universal') not in ('universal', 'client', 'server'):
        report.error(where, 'platform 只能是 universal、client 或 server')
    if re.search(r'^\s*(?:modpack|base|dlc)\s*=\s*\[[^\]]*$', read_text(project / where), re.M):
        report.error(where, '[modpack] 的数组要写在一行里，换行后 DLC Manager 读成「不限制」')
    for section in ('DisplayName', 'description'):
        for lang in ('zh_cn', 'en_us'):
            if not meta.get(section, {}).get(lang):
                report.warn(where, f'[{section}] 缺少 {lang}')
    if instance:
        current = read_toml(instance / 'config/dlc_manager/config.dc').get('modpack', {}).get('modpack')
        allowed = limits.get('modpack', [])
        if allowed and current not in allowed:
            report.error(where, f'[modpack] 只允许 {allowed}，当前实例是 {current}，装上后会被自动卸载')

    versions, authors = {where: version}, {where: basic.get('author')}
    for folder in content_packs(project):
        data = json.loads(read_text(folder / 'contentpack.json'))
        name = rel(folder / 'contentpack.json', project)
        versions[name], authors[name] = str(data.get('version', '')), data.get('authors')
        if data.get('id') != folder.name or folder.name != identifier:
            report.warn(name, f'id「{data.get("id")}」、目录名「{folder.name}」与标识「{identifier}」最好一致')
    gradle = gradle_properties(project)
    if gradle:
        name = 'mod/gradle.properties'
        versions[name], authors[name] = gradle.get('mod_version', ''), gradle.get('mod_authors', '')
        if gradle.get('mod_id') != identifier:
            report.warn(name, f'mod_id「{gradle.get("mod_id")}」与标识「{identifier}」最好一致')
    if len(set(versions.values())) > 1:
        report.error('版本号', '各处不一致：' + '，'.join(f'{k} {v or "空"}' for k, v in versions.items()))
    as_set = lambda a: frozenset(x.strip() for x in (a if isinstance(a, list) else str(a or '').split(',')) if x.strip())
    if len({as_set(a) for a in authors.values()}) > 1:
        report.warn('作者', '各处不一致：' + '，'.join(f'{k} {v}' for k, v in authors.items()))
    return identifier


# ---------------------------------------------------------------- 文件清单

def check_files(project, instance, identifier, files, report):
    owned = installed_files(instance, identifier) if instance else set()
    for name in files:
        top = name.split('/')[0]
        if REFUSED.match(name):
            report.error('pack/' + name, 'DLC Manager 禁止安装这个路径')
        elif top not in TOP_LEVEL and name != 'manifest.json':
            report.warn('pack/' + name, f'实例根目录下一般没有「{top}」，确认位置')
        elif Path(name).name.startswith(SKIPPED_JARS):
            report.warn('pack/' + name, 'DLC Manager 会跳过这个 jar')
        elif instance and top != 'metadata' and name not in owned and (instance / name).is_file():
            report.warn('pack/' + name, '实例里已有同名文件。安装时旧文件会被移走，卸载时放回')


def check_content_pack(project, report):
    folders = content_packs(project)
    if len(folders) != 1:
        report.warn('pack/kubejs/contentpacks', f'找到 {len(folders)} 个内容包，一般是一个')
    for folder in folders:
        for child in folder.iterdir():
            if child.is_dir() and child.name not in CONTENT_DIRS:
                report.warn(rel(child, project), 'KubeLoader 不读这个目录')
        if not (folder / 'common_scripts').is_dir():
            report.warn(rel(folder, project), '缺少 common_scripts 目录，每次加载脚本日志里都会有一段 NoSuchFileException')


# ---------------------------------------------------------------- 脚本

def script_files(project):
    return sorted((project / 'pack/kubejs').rglob('*.js'))


def check_syntax(project, paths, report):
    node = shutil.which('node')
    if not node:
        report.warn('脚本', '没有找到 node，跳过语法检查')
        return
    program = ('let fs=require("fs"),vm=require("vm");for(let f of JSON.parse(fs.readFileSync(0,"utf8")))'
               'try{new vm.Script(fs.readFileSync(f,"utf8"),{filename:f})}catch(e){'
               'let m=/:(\\d+)\\n/.exec(e.stack||"");console.log(JSON.stringify([f,m?m[1]:"",e.message]))}')
    result = subprocess.run([node, '-e', program], input=json.dumps([str(p) for p in paths]),
                            capture_output=True, text=True, encoding='utf-8')
    for line in result.stdout.splitlines():
        path, number, message = json.loads(line)
        report.error(f'{rel(Path(path), project)}:{number}', '语法错误：' + message)


def loads_after_main(folder):
    try:
        needs = json.loads(read_text(folder / 'contentpack.json')).get('dependencies', [])
    except (OSError, ValueError):
        return False
    return any((d.get('source'), d.get('id'), d.get('ordering')) == ('pack', 'kubejs', 'after') for d in needs)


def check_scripts(project, instance, identifier, report):
    paths = script_files(project)
    if not paths:
        return
    check_syntax(project, paths, report)
    recipe_ids = defaultdict(list)
    for path in paths:
        name, text = rel(path, project), read_text(path)
        code, strings = js_parts(text)
        parts = path.relative_to(project / 'pack/kubejs').parts
        in_content_pack, is_mixin = parts[0] == 'contentpacks', 'mixin_scripts' in parts
        banned = ('var', 'const') if is_mixin else ('var', 'const', 'function')
        for word in banned:
            if re.search(rf'(?<![\w$.]){word}(?![\w$:])', code):
                report.warn(name, f'用了 {word}，主包约定只用 let 和箭头函数')
        if in_content_pack and not is_mixin and re.search(r'(?<![\w$.])SDBF\s*[.\[]', code):
            if parts[2] != 'server_scripts':
                report.error(name, 'SDBF 接口只在 server_scripts 里可用')
            elif not loads_after_main(project / 'pack/kubejs/contentpacks' / parts[1]):
                report.warn(name, '用了 SDBF，contentpack.json 却没有声明在 kubejs 之后加载。写在脚本顶层会时好时坏')
        for m in re.finditer(r'(?:\bSDBF\s*\.\s*removeRecipes|\.\s*addRemovedIdStr)\s*\(', code):
            before = code[:m.start()]
            if before.count('{') == before.count('}'):
                line = before.count('\n') + 1
                report.error(f'{name}:{line}', '移除配方要写在 ServerEvents.recipes 里，写在脚本顶层会被清空，不起作用')
        if not in_content_pack and parts[0] in SCRIPT_KINDS and (len(parts) < 3 or parts[1] != identifier):
            report.warn(name, f'放在主包脚本目录里的文件应收在 {parts[0]}/{identifier}/ 下')
        for line, value, before in strings:
            if re.search(r'\.id\(\s*$', before):
                recipe_ids[value].append(f'{name}:{line}')
                if ':' in value and value.split(':')[0] != identifier:
                    report.warn(f'{name}:{line}', f'配方 ID「{value}」没有用扩展包自己的命名空间')
        if is_mixin:
            check_mixin(name, text, instance, report)
    for value, places in recipe_ids.items():
        if len(places) > 1:
            report.error(places[1], f'配方 ID「{value}」重复，另一处在 {places[0]}')


def check_mixin(name, text, instance, report):
    target = re.search(r'//\s*mixin\s*\(\s*value\s*=\s*"([^"]+)"', text)
    if not target:
        report.error(name, '开头缺少 //mixin(value = "server_scripts:路径.js")')
        return
    if 'EventSubscription' in text:
        report.error(name, 'KubeLoader 0.1.0-Alpha 的 EventSubscription 注入不生效，日志里却照样写 Apply mixin。改用别的办法')
    if not instance or ':' not in target[1]:
        return
    kind, path = target[1].split(':', 1)
    source = instance / 'kubejs' / kind / path
    if not source.is_file():
        report.error(name, f'找不到目标脚本 {target[1]}')
        return
    code, _ = js_parts(read_text(source))
    for function in re.findall(r"FunctionDeclaration.*?\.in\(\s*['\"]([^'\"]+)", text, re.S):
        last = function.split('>')[-1].strip()
        if not re.search(rf'\bfunction\s+{re.escape(last)}\s*\(', code):
            report.error(name, f'{target[1]} 里没有 function {last}(…) 这样的声明，箭头函数注入不进去')


# ---------------------------------------------------------------- 数据、语言、贴图

def check_resources(project, identifier, report):
    for root in resource_roots(project):
        for path in sorted(root.rglob('*')):
            if not path.is_file():
                continue
            name, inner = rel(path, project), path.relative_to(root).as_posix()
            if inner.split('/')[0] in ('assets', 'data') and not re.fullmatch(r'[a-z0-9_./-]+', inner):
                report.error(name, '资源路径只能用小写字母、数字和 _ . / -，否则游戏读不到')
            if path.suffix in ('.json', '.mcmeta'):
                try:
                    data, repeated = json_with_duplicates(read_text(path))
                except ValueError as exc:
                    report.error(name, f'JSON 错误：{exc}')
                    continue
                if repeated:
                    report.error(name, '重复的键：' + '、'.join(sorted(set(repeated))[:5]))
                if '/models/' in inner:
                    check_model(project, name, data, identifier, report)
            elif path.suffix == '.png' and '/textures/item/' in inner:
                check_texture(path, name, report)


def check_model(project, name, model, identifier, report):
    for ref in (model.get('textures') or {}).values():
        if isinstance(ref, str) and ref.startswith(identifier + ':'):
            path = f'assets/{identifier}/textures/{ref.split(":", 1)[1]}.png'
            if not any((root / path).is_file() for root in resource_roots(project)):
                report.error(name, f'缺少贴图 {ref}')


def check_texture(path, name, report):
    head = path.read_bytes()[:24]
    if head[:8] != b'\x89PNG\r\n\x1a\n':
        report.error(name, '不是 PNG 文件')
        return
    width, height = struct.unpack('>II', head[16:24])
    animated = path.with_name(path.name + '.mcmeta').is_file() and width == 16 and height % 16 == 0
    if (width, height) != (16, 16) and not animated:
        report.warn(name, f'尺寸 {width}×{height}，物品贴图应为原生 16×16')


def languages(project):
    merged = {'zh_cn': {}, 'en_us': {}}
    for root in resource_roots(project):
        for code, entries in merged.items():
            for path in root.glob(f'assets/*/lang/{code}.json'):
                try:
                    entries.update(json.loads(read_text(path)))
                except ValueError:
                    pass                        # check_resources 已经报过
    return merged


def check_languages(project, report):
    merged = languages(project)
    zh, en = merged['zh_cn'], merged['en_us']
    for title, keys in (('en_us', zh.keys() - en.keys()), ('zh_cn', en.keys() - zh.keys())):
        if keys:
            report.warn('语言文件', f'{title} 缺少 {len(keys)} 个键：' + '、'.join(sorted(keys)[:5]))
    count = lambda text: Counter(PLACEHOLDER.findall(str(text)))
    for key in sorted(zh.keys() & en.keys()):
        if count(zh[key]) != count(en[key]):
            report.error('语言文件', f'{key} 中英文的占位符不同')
    for key, value in sorted(zh.items()):
        if not str(value).strip():
            report.warn('语言文件', f'{key} 是空的')


def registered(project):
    """启动脚本里直接写出 ID 的注册项：{(类别, ID): (文件, 注册类型)}。"""
    out = {}
    for path in script_files(project):
        if 'startup_scripts' not in path.parts:
            continue
        text = read_text(path)
        for block in re.finditer(r"StartupEvents\.registry\(\s*['\"](item|block)['\"]", text):
            end = text.find('StartupEvents.registry', block.end())
            body = text[block.end():end if end > 0 else len(text)]
            for m in re.finditer(r"\.create\(\s*['\"]([a-z0-9_.:/-]+)['\"]\s*(?:,\s*['\"]([^'\"]+)['\"])?", body):
                key = m[1] if ':' in m[1] else 'kubejs:' + m[1]
                out[block[1], key] = (rel(path, project), m[2] or '')
    return out


def check_registered(project, report):
    zh, roots = languages(project)['zh_cn'], resource_roots(project)
    for (kind, key), (where, builder) in registered(project).items():
        space, path = key.split(':', 1)
        if 'Tetra' in builder:                  # 模块化物品的名称和贴图来自模块
            continue
        if f'{kind}.{space}.{path.replace("/", ".")}' not in zh:
            report.warn(where, f'{key} 没有中文名（{kind}.{space}.{path}）')
        looks = (f'textures/{kind}/{path}.png', f'models/{kind}/{path}.json')
        if not any((root / 'assets' / space / look).is_file() for root in roots for look in looks):
            report.warn(where, f'{key} 没有贴图 assets/{space}/{looks[0]}')


# ---------------------------------------------------------------- Tetra 数据

def check_tetra(project, report):
    zh = languages(project)['zh_cn']
    for root in resource_roots(project):
        for path in sorted(root.glob('data/tetra/schematics/**/*.json')):
            try:
                data = json.loads(read_text(path))
            except ValueError:
                continue
            name, slots = rel(path, project), data.get('materialSlotCount', 0)
            if slots > 3:
                report.error(name, f'材料格有 {slots} 个，Tetra 工作台最多放 3 个')
            used = {o.get('materialSlot', 0) for o in data.get('outcomes', [])}
            if slots and data.get('outcomes') and used != set(range(slots)):
                report.error(name, f'材料格 {slots} 个，outcomes 却写了 {sorted(used)}。每一格都要有对应的结果项')
            key = data.get('localizationKey')
            if key and f'tetra/schematic/{key}.name' not in zh:
                report.warn(name, f'缺少名称 tetra/schematic/{key}.name')


# ---------------------------------------------------------------- 任务章节

def quest_objects(chapter):
    yield chapter
    for quest in chapter.get('quests', []):
        yield quest
        yield from quest.get('tasks', [])
        yield from quest.get('rewards', [])
    yield from chapter.get('quest_links', [])


def check_quests(project, instance, report):
    chapters = sorted((project / 'pack').glob('config/ftbquests/quests/chapters/*.snbt'))
    if not chapters:
        return
    others, groups = {}, None
    if instance:
        base = instance / 'config/ftbquests/quests'
        for path in sorted((base / 'chapters').glob('*.snbt')):
            if not any(path.name == c.name for c in chapters):
                try:
                    others.update({o['id']: path.name for o in quest_objects(parse_snbt(read_text(path))) if 'id' in o})
                except ValueError as exc:
                    report.warn(path.name, f'主包章节读不出来：{exc}')
        if (base / 'chapter_groups.snbt').is_file():
            groups = {g['id'] for g in parse_snbt(read_text(base / 'chapter_groups.snbt')).get('chapter_groups', [])}
    for path in chapters:
        name = rel(path, project)
        try:
            chapter = parse_snbt(read_text(path))
        except ValueError as exc:
            report.error(name, f'SNBT 错误：{exc}')
            continue
        ids = Counter(o.get('id', '') for o in quest_objects(chapter))
        bad = [i for i in ids if not QUEST_ID.fullmatch(i)]
        if bad:
            report.error(name, f'{len(bad)} 个 ID 不合法（要 16 位大写十六进制，首位 0–7，否则载入时被换成随机 ID）：'
                         + '、'.join(i or '空' for i in bad[:5]))
        for key in [i for i, n in ids.items() if n > 1 and i][:5]:
            report.error(name, f'ID {key} 重复')
        for key in sorted(ids.keys() & others.keys())[:5]:
            report.error(name, f'ID {key} 与主包章节 {others[key]} 重复')
        for quest in chapter.get('quests', []):
            for key in quest.get('dependencies', []):
                if key not in ids and key not in others and (instance or not QUEST_ID.fullmatch(key)):
                    report.error(name, f'任务「{quest.get("title", quest.get("id"))}」的前置 {key} 不存在')
        if groups is not None and chapter.get('group') and chapter['group'] not in groups:
            report.error(name, f'章节组 {chapter["group"]} 不存在')


# ---------------------------------------------------------------- 引用主包的物品与模组

LANG_KEY = re.compile(r'(?:item|block|entity|effect|enchantment|fluid|fluid_type|biome|gas)\.([a-z0-9_-]+)\.([a-z0-9_./-]+)')
MODEL = re.compile(r'(?:.*/)?assets/([^/]+)/(?:models/item|blockstates)/(.+)\.json')
TAG = re.compile(r'(?:.*/)?data/([^/]+)/tags/[^/]+/(.+)\.json')
JSON_KEYS = {'item', 'items', 'block', 'blocks', 'entity', 'fluid'}


class Index:
    """已知的模组、命名空间、ID 与标签。ID 取自物品模型、方块状态和语言文件，所以只能提示「没查到」。"""

    def __init__(self):
        self.mods, self.spaces, self.ids, self.tags = defaultdict(set), {'minecraft', 'forge'}, set(), set()

    def add_names(self, names, read):
        for name in names:
            if m := MODEL.fullmatch(name):
                self.ids.add(f'{m[1]}:{m[2]}')
            elif m := TAG.fullmatch(name):
                self.tags.add(f'{m[1]}:{m[2]}')
            elif re.fullmatch(r'(?:.*/)?assets/[^/]+/lang/(?:en_us|zh_cn)\.json', name):
                try:
                    keys = json.loads(read(name).decode('utf-8-sig'))
                except ValueError:
                    continue
                for key in keys:
                    if m := LANG_KEY.fullmatch(key):
                        self.ids.update((f'{m[1]}:{m[2]}', f'{m[1]}:{m[2].replace(".", "/")}'))

    def add_folder(self, folder):
        if folder.is_dir():
            files = {p.relative_to(folder).as_posix(): p for p in folder.rglob('*') if p.suffix == '.json'}
            self.add_names(files, lambda name: files[name].read_bytes())


def client_jar(instance):
    root = instance.parents[2] / 'libraries/com/mojang/minecraft' if len(instance.parents) > 2 else None
    found = list(root.glob('1.20.1/*client.jar')) if root and root.is_dir() else []
    return found[0] if found else next(iter(instance.parent.glob('1.20.1/1.20.1.jar')), None)


def build_index(project, instance, owned):
    index = Index()
    for folder in (instance / 'mods', project / 'pack/mods'):
        for file, jar, nested in open_jars(folder):
            if folder == instance / 'mods' and f'mods/{file}' in owned:
                continue
            for mod in mod_ids(jar_toml(jar)):
                index.spaces.add(mod)
                if not nested:
                    index.mods[mod].add(('实例 ' if folder == instance / 'mods' else 'pack/') + 'mods/' + file)
            index.add_names(jar.namelist(), jar.read)
    vanilla = client_jar(instance)
    if vanilla:
        with zipfile.ZipFile(vanilla) as jar:
            index.add_names(jar.namelist(), jar.read)
    index.add_folder(instance / 'kubejs/assets')
    index.add_folder(instance / 'kubejs/data')
    index.spaces.update(i.split(':')[0] for i in index.ids | index.tags)
    for kind in SCRIPT_KINDS:                   # 主包脚本里已经在用的 ID 视为有效
        for path in (instance / 'kubejs' / kind).rglob('*.js'):
            for _, value, before in js_parts(read_text(path))[1]:
                if m := RESOURCE_ID.fullmatch(value):
                    (index.tags if m[1] else index.ids).add(f'{m[2]}:{m[3]}')
                    if kind == 'startup_scripts' and re.search(r'\.create\(\s*$', before):
                        index.spaces.add(m[2])
    return index, vanilla


def references(project):
    """产出 (位置, 是否标签, 命名空间, 路径)。"""
    def split(where, value):
        if isinstance(value, str) and (m := RESOURCE_ID.fullmatch(value)):
            yield where, bool(m[1]), m[2], m[3]

    def walk(where, node, keys, key=''):
        if isinstance(node, dict):
            for k, v in node.items():
                yield from walk(where, v, keys, k)
        elif isinstance(node, list):
            for v in node:
                yield from walk(where, v, keys, key)
        elif key in keys:
            yield from split(where, node)

    for path in script_files(project):
        if 'mixin_scripts' in path.parts:
            continue
        text = read_text(path)
        skip = [r'\.id', 'loadClass', 'addRemovedIdStr', 'removeRecipes', r'\.create']
        for m in re.finditer(r'\blet (\w+) = \((\w+)', text):      # 第一个参数就是配方 ID 的辅助函数
            if re.search(rf'\.id\(\s*{m[2]}\s*\)', text[m.end():]):
                skip.append(rf'\b{m[1]}')
        for line, value, before in js_parts(text)[1]:
            if not re.search(rf'(?:{"|".join(skip)})\(\s*\[?\s*$', before):
                yield from split(f'{rel(path, project)}:{line}', value)
    for root in resource_roots(project):
        for path in sorted(root.glob('data/**/*.json')):
            try:
                yield from walk(rel(path, project), json.loads(read_text(path)), JSON_KEYS)
            except ValueError:
                pass
    for path in sorted((project / 'pack').glob('config/ftbquests/quests/chapters/*.snbt')):
        try:
            yield from walk(rel(path, project), parse_snbt(read_text(path)), JSON_KEYS | {'icon'})
        except ValueError:
            pass


def check_references(project, instance, identifier, report):
    index, vanilla = build_index(project, instance, installed_files(instance, identifier))
    for mod, places in sorted(index.mods.items()):
        if len(places) > 1 and any(p.startswith('pack/') for p in places):
            report.error('模组', f'{mod} 重复：' + '、'.join(sorted(places)))
    for path in sorted((project / 'pack/mods').glob('*.jar')):
        with zipfile.ZipFile(path) as jar:
            missing = mod_needs(jar_toml(jar)) - set(index.mods) - index.spaces - {'minecraft', 'forge', identifier}
        if missing:
            report.error('pack/mods/' + path.name, '缺少依赖模组 ' + '、'.join(sorted(missing)))

    own = Index()
    for root in resource_roots(project):
        own.add_folder(root)
    own.ids.update(key for _, key in registered(project))
    unknown, no_mod = {}, {}
    for where, is_tag, space, path in references(project):
        key = f'{space}:{path}'
        if space not in index.spaces and space != identifier and space not in {i.split(':')[0] for i in own.ids}:
            no_mod.setdefault(space, (where, key))
        elif is_tag:
            if key not in index.tags and key not in own.tags:
                unknown.setdefault('#' + key, where)
        elif key not in index.ids and key not in own.ids:
            if space == 'minecraft' and (not vanilla or '.' in path):       # 声音、属性等
                continue
            unknown.setdefault(key, where)
    for space, (where, key) in sorted(no_mod.items()):
        report.error(where, f'{key}：实例和 pack/mods 里都没有模组或命名空间 {space}')
    for key, where in sorted(unknown.items()):
        report.warn(where, f'没有查到 {key}，核对拼写')


def run(project, instance=None, refs=True):
    report = Report()
    identifier = check_metadata(project, instance, report)
    if identifier is None:
        return report
    check_files(project, instance, identifier, pack_files(project), report)
    check_content_pack(project, report)
    check_scripts(project, instance, identifier, report)
    check_resources(project, identifier, report)
    check_languages(project, report)
    check_registered(project, report)
    check_tetra(project, report)
    check_quests(project, instance, report)
    if refs and instance:
        check_references(project, instance, identifier, report)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('project', type=Path, help='扩展包工程目录（里面有 pack/）')
    parser.add_argument('--instance', help='实例的 minecraft 目录。默认取环境变量 SDBF_INSTANCE 或工程的上一级目录')
    parser.add_argument('--no-refs', action='store_true', help='不核对主包的物品与模组（要读全部 jar，约 20 秒）')
    opts = parser.parse_args()
    project = opts.project.resolve()
    instance = find_instance(project, opts.instance)
    if not instance:
        print('没有找到实例，跳过与主包有关的检查。用 --instance 指定。')
    report = run(project, instance, not opts.no_refs)
    report.show()
    sys.exit(1 if report.errors else 0)


if __name__ == '__main__':
    main()
