"""Loss-aware projections. No JS, Java, SNBT or JAR content is executed."""
import json
import re
from common import compact

QUOTED = r'''"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*' '''.strip()
CODE = re.compile(r'"""[\s\S]*?"""|' + QUOTED + r'|\x60(?:\\.|[^\x60\\])*\x60|//[^\n]*|/\*[\s\S]*?\*/|\s+')
SNBT = re.compile(QUOTED + r'|[{}\[\]:,]|[^\s{}\[\]:,]+')
REGISTRY = re.compile(r"(?:item|block|entity|fluid|effect|enchantment|biome|attribute|potion|slash_art|special_effect)\.([a-z0-9_-]+)\.([a-z0-9_/-]+)$")


def candidate(key):
    match = REGISTRY.fullmatch(key)
    return ":".join(match.groups()) if match else ""


def clean_code(src, inline=False):
    def replace(m):
        token = m[0]
        if token.startswith(("//", "/*")):
            return " " if inline or "\n" not in token else "\n"
        if not token[0].isspace():
            return token
        if "\n" in token and not inline:
            return "\n"
        left, right = src[m.start()-1:m.start()], src[m.end():m.end()+1]
        # Only trim next to delimiters. Keep word and operator boundaries intact.
        return "" if left in "([{.,:" or right in ")]}.,:;" else " "
    return CODE.sub(replace, src).strip()


def recipe_script(src):
    # Keep wrappers, helper declarations, conditions and callback scope. Only fold
    # multiline expressions inside brackets, preserving quoted spaces in grids.
    lines = clean_code(src).splitlines()
    out, pending, depth = [], [], 0
    for i, line in enumerate(lines):
        line = line.strip()
        if not line:
            continue
        bare = CODE.sub("", line)
        pending.append(line)
        depth += sum(bare.count(c) for c in "([{") - sum(bare.count(c) for c in ")]}")
        if line.endswith("=> {") or line.endswith("=>{"):
            depth = 0
        if depth <= 0 and (i+1 == len(lines) or not lines[i+1].lstrip().startswith(".")):
            out.append("".join(pending))
            depth, pending = 0, []
    if pending:
        out.append("".join(pending))
    return "\n".join(out)


def json_recipe(doc):
    """Leave unknown serializers and all non-default modifiers intact."""
    if not isinstance(doc, dict):
        return compact(doc)
    extra = doc.copy()
    serializer = extra.pop("type", "?")
    result = extra.pop("result", None)
    if result is None or not any(k in doc for k in ("ingredients", "ingredient", "key")):
        return compact(doc)
    ingredients = {k: extra.pop(k) for k in ("pattern", "key", "ingredient", "ingredients") if k in extra}
    return f"[{serializer}]{compact(ingredients)} -> {compact(result)}" + (" " + compact(extra) if extra else "")


def snbt(src):
    """Parse FTB's newline-separated compounds. Preserve numeric type suffixes."""
    tokens = iter(SNBT.findall(re.sub(r"(?m)^\s*//.*$", "", src)))

    def value(token):
        if token == "{":
            obj = {}
            for key in tokens:
                if key == "}":
                    return obj
                if key == ",":
                    continue
                if next(tokens) != ":":
                    raise ValueError(f"无效 SNBT 键 {key}")
                obj[value(key)] = value(next(tokens))
        elif token == "[":
            items = []
            for part in tokens:
                if part == "]":
                    return items
                if part != ",":
                    items.append(value(part))
        elif token.startswith('"'):
            return json.loads(token)
        elif token.startswith("'"):
            return token[1:-1].replace("\\'", "'").replace("\\\\", "\\")
        else:
            return token
        raise ValueError("SNBT 括号未闭合")

    doc = value(next(tokens))
    if next(tokens, None) is not None:
        raise ValueError("SNBT 尾部多余内容")
    return doc


def task_text(task):
    data = task.copy()
    data.pop("id", None)
    kind = data.pop("type", "?")
    if kind == "item" and isinstance(data.get("item"), str):
        kind = data.pop("item")
    elif kind == "item" and isinstance(data.get("item"), dict):
        stack = data.pop("item").copy()
        kind = stack.pop("id", "item")
        if stack.get("Count") == "1":
            stack.pop("Count")
        if kind == "ftbfiltersystem:smart_filter" and "ftbfiltersystem:filter" in stack.get("tag", {}):
            tag = stack["tag"].copy()
            kind = "filter=" + tag.pop("ftbfiltersystem:filter")
            tag.pop("display", None)
            if tag:
                stack["tag"] = tag
            else:
                stack.pop("tag")
        if stack:
            data["stack"] = stack
    elif kind == "kill" and "entity" in data:
        kind += " " + data.pop("entity")
    return kind + (compact(data) if data else "")


def quest(q, translations):
    def tr(s):
        return re.sub(r"\{([\w./-]+)\}", lambda m: translations.get(m[1], m[0]), s)
    deps = ",".join(q.get("dependencies", []))
    rule = q.get("dependency_requirement", "")
    body = " & ".join(task_text(t) for t in q.get("tasks", []))
    title = tr(q.get("title", ""))
    caption = title + " " if title else ""
    flags = " ".join(k for k in ("optional", "can_repeat") if q.get(k) == "true")
    short = " ".join(filter(None, (f"{q['id']}<{deps}", rule, flags, caption + body)))
    detail = " | ".join(tr(s) for s in [q.get("subtitle"), *q.get("description", [])] if s)
    extra = {k: v for k, v in q.items() if k not in {"shape", "size", "x", "y", "icon_scale", "icon"}
             and not k.startswith("quest_enhance_")}
    return short, detail, compact(extra)


def mixins(src):
    imports = {t.split(".")[-1]: t for t in re.findall(r"\bimport\s+([\w.$]+);", src)}
    for m in re.finditer(r"@Mixin\s*\(([^)]*)\)", src, re.S):
        targets = []
        for lit, cls in re.findall(r'"([\w.$/]+)"|([\w.$]+)\.class\b', m[1]):
            if cls:
                outer, dot, inner = cls.partition(".")
                cls = imports.get(outer, outer) + dot + inner
            targets.append((lit or cls).replace("/", "."))
        for target in targets:
            yield target


def hooks(src):
    result = []
    for m in re.finditer(r"@(Inject|Redirect|Modify\w+|Wrap\w+|Overwrite|Accessor|Invoker)\b([^@;]*)", src):
        method = re.search(r'\bmethod\s*=\s*(\{[^}]*\}|"[^"]*"|[\w.$]+)', m[2])
        result.append(m[1] + (" " + method[1] if method else ""))
    return " ".join(", ".join(dict.fromkeys(result)).split())
