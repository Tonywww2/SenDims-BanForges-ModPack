"""扩展包工具共用的读取函数。需要 Python 3.11+，只用标准库。"""
import io
import json
import os
import re
import subprocess
import sys
import tomllib
import zipfile
from pathlib import Path

INSTANCE_MARK = Path('config/dlc_manager/config.dc')
SKIP_NAMES = {'.gitkeep', '.DS_Store', 'Thumbs.db', 'desktop.ini'}

for _stream in (sys.stdout, sys.stderr):
    _stream.reconfigure(errors='replace')       # 控制台编码缺字时不中断


class Report:
    """收集检查结果。错误要先改再打包，提示由人判断。"""

    def __init__(self):
        self.errors, self.warnings = [], []

    def error(self, where, text):
        self.errors.append((str(where), text))

    def warn(self, where, text):
        self.warnings.append((str(where), text))

    def show(self):
        for title, items in (('错误', self.errors), ('提示', self.warnings)):
            print(f'{title} {len(items)}')
            for where, text in items:
                print(f'  {where}  {text}')


def read_text(path):
    return Path(path).read_text(encoding='utf-8-sig')


def read_toml(path):
    return tomllib.loads(read_text(path))


def pack_dc(project):
    return read_toml(project / 'pack/metadata/pack.dc')


def gradle_properties(project):
    path = project / 'mod/gradle.properties'
    if not path.is_file():
        return {}
    pairs = (line.split('=', 1) for line in read_text(path).splitlines()
             if '=' in line and not line.lstrip().startswith(('#', '!')))
    decode = lambda text: re.sub(r'\\u([0-9a-fA-F]{4})', lambda m: chr(int(m[1], 16)), text.strip())
    return {key.strip(): decode(value) for key, value in pairs}


def content_packs(project):
    """内容包目录，正常只有一个。"""
    return sorted(p.parent for p in project.glob('pack/kubejs/contentpacks/*/contentpack.json'))


def resource_roots(project):
    """含 assets/ 与 data/ 的目录：内容包、模组的手写资源和生成资源。"""
    roots = content_packs(project) + sorted(project.glob('mod/src/*/resources'))
    return [r for r in roots if (r / 'assets').is_dir() or (r / 'data').is_dir()]


def find_instance(project, given=None):
    """实例的 minecraft 目录。依次取参数、环境变量 SDBF_INSTANCE、工程的上一级目录。"""
    if given:
        path = Path(given).resolve()
        if not (path / INSTANCE_MARK).is_file():
            sys.exit(f'{path} 里没有 {INSTANCE_MARK.as_posix()}，请指向实例的 minecraft 目录。')
        return path
    for candidate in (os.getenv('SDBF_INSTANCE'), project.parent):
        if candidate and (Path(candidate) / INSTANCE_MARK).is_file():
            return Path(candidate).resolve()
    return None


def installed_files(instance, identifier):
    """DLC Manager 记录的、这个扩展包已装进实例的文件。"""
    meta = instance / 'SDBF_DLC/tmp/pack' / identifier / 'meta.dc'
    return set(read_toml(meta).get('installed', [])) if meta.is_file() else set()


def pack_files(project):
    """pack/ 里要打包的文件（相对路径）。在 Git 仓库里按忽略规则过滤，包含还没跟踪的文件。"""
    root = project / 'pack'
    names = []
    try:
        result = subprocess.run(
            ['git', '-C', str(root), '-c', 'core.quotePath=false', 'ls-files', '-z',
             '--cached', '--others', '--exclude-standard', '--', '.'], capture_output=True)
        if result.returncode == 0:
            names = result.stdout.decode('utf-8').split('\0')
    except FileNotFoundError:
        pass
    if 'metadata/pack.dc' not in names:         # 没有 Git，或工程被外层仓库忽略
        names = [p.relative_to(root).as_posix() for p in root.rglob('*')]
    return sorted({n for n in names if n and Path(n).name not in SKIP_NAMES and (root / n).is_file()})


def json_with_duplicates(text):
    """解析 JSON，返回 (对象, 重复的键)。"""
    repeated = []

    def pairs(items):
        seen = {}
        for key, value in items:
            if key in seen:
                repeated.append(key)
            seen[key] = value
        return seen

    return json.loads(text, object_pairs_hook=pairs), repeated


SNBT_TOKEN = re.compile(r'\s*(?:("(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\')|([{}\[\]:;,])|([^\s{}\[\]:;,"\']+))')
SNBT_NUMBER = re.compile(r'[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?([bslfdBSLFD])?$')


def parse_snbt(text):
    """解析 FTB Quests 的 SNBT。数字去掉类型后缀，其余与 JSON 相同。"""
    tokens, pos = [], 0
    text = text.rstrip()
    while pos < len(text):
        m = SNBT_TOKEN.match(text, pos)
        if not m:
            raise ValueError(f'第 {text.count(chr(10), 0, pos) + 1} 行无法解析')
        tokens.append((m.group(1), m.group(2), m.group(3), pos))
        pos = m.end()
    index = 0

    def fail(what):
        at = tokens[index][3] if index < len(tokens) else len(text)
        raise ValueError(f'第 {text.count(chr(10), 0, at) + 1} 行附近{what}')

    def mark(symbol):
        nonlocal index
        if index < len(tokens) and tokens[index][1] == symbol:
            index += 1
            return True
        return False

    def string(raw):
        return re.sub(r'\\(.)', lambda m: {'n': '\n', 't': '\t'}.get(m[1], m[1]), raw[1:-1])

    def value():
        nonlocal index
        if mark('{'):
            out = {}
            while not mark('}'):
                if mark(','):
                    continue
                if index >= len(tokens):
                    fail('缺少 }')
                quoted, symbol, word, _ = tokens[index]
                if symbol:
                    fail(f'多出 {symbol}')
                index += 1
                if not mark(':'):
                    fail('缺少冒号')
                out[string(quoted) if quoted else word] = value()
            return out
        if mark('['):
            if index + 1 < len(tokens) and tokens[index][2] in ('I', 'B', 'L') and tokens[index + 1][1] == ';':
                index += 2
            out = []
            while not mark(']'):
                if mark(','):
                    continue
                if index >= len(tokens):
                    fail('缺少 ]')
                out.append(value())
            return out
        if index >= len(tokens) or tokens[index][1]:
            fail('缺少值')
        quoted, _, word, _ = tokens[index]
        index += 1
        if quoted:
            return string(quoted)
        if word in ('true', 'false'):
            return word == 'true'
        m = SNBT_NUMBER.match(word)
        if m:
            number = word[:-1] if m[1] else word
            return float(number) if '.' in number or 'e' in number.lower() else int(number)
        return word

    result = value()
    if index != len(tokens):
        fail('多出内容')
    return result


JS_TOKEN = re.compile(
    r'(?P<comment>//[^\n]*|/\*.*?\*/)'
    r'|(?P<string>"(?:\\.|[^"\\\n])*"|\'(?:\\.|[^\'\\\n])*\')'
    r'|(?P<template>`(?:\\.|[^`\\])*`)'
    r'|(?P<regex>(?<=[(,=:\[!&|?{};\n])[ \t]*/(?![*/])(?:\\.|\[(?:\\.|[^\]\\\n])*\]|[^/\\\n])+/[a-z]*)', re.S)


def js_parts(text):
    """返回 (去掉注释和字符串内容的代码, [(行号, 字符串, 前面的代码)])。含 ${} 的模板字符串不列出。"""
    code, strings, last = [], [], 0
    for m in JS_TOKEN.finditer(text):
        code.append(text[last:m.start()])
        last = m.end()
        kind, raw = m.lastgroup, m.group()
        if kind == 'comment' or kind == 'regex':
            code.append('\n' * raw.count('\n') or ' ')
            continue
        if not (kind == 'template' and '${' in raw):
            body = re.sub(r'\\(.)', lambda e: {'n': '\n', 't': '\t'}.get(e[1], e[1]), raw[1:-1])
            strings.append((text.count('\n', 0, m.start()) + 1, body, text[max(0, m.start() - 40):m.start()]))
        code.append('""' + '\n' * raw.count('\n'))
    code.append(text[last:])
    return ''.join(code), strings


def jar_toml(archive):
    """读取 jar 里的 mods.toml，没有时返回空表。"""
    try:
        text = archive.read('META-INF/mods.toml').decode('utf-8-sig')
        return tomllib.loads(re.sub(r'\$\{[^}]*\}', '0', text))
    except (KeyError, ValueError):
        return {}


def mod_ids(meta):
    return [m['modId'] for m in meta.get('mods', []) if 'modId' in m]


def mod_needs(meta):
    """强制依赖的模组 ID，不含只在某一端需要的。"""
    groups = meta.get('dependencies', {})
    items = [d for group in groups.values() for d in group] if isinstance(groups, dict) else groups
    return {d['modId'] for d in items if d.get('mandatory') and d.get('side', 'BOTH') == 'BOTH' and 'modId' in d}


def open_jars(folder):
    """逐个打开目录里的 jar，也打开 jar 内嵌的 jar。产出 (文件名, ZipFile, 是否内嵌)。"""
    for path in sorted(Path(folder).glob('*.jar')):
        try:
            with zipfile.ZipFile(path) as jar:
                yield path.name, jar, False
                for name in jar.namelist():
                    if name.startswith('META-INF/jarjar/') and name.endswith('.jar'):
                        with zipfile.ZipFile(io.BytesIO(jar.read(name))) as inner:
                            yield path.name, inner, True
        except zipfile.BadZipFile:
            print(f'跳过损坏的 jar：{path.name}')
