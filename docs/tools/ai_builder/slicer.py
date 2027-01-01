"""Static file:// reader. Only export into the ignored local dist tree."""
from common import DIST, HERE, compact, write
from hashlib import sha256


def export(data, sources, rules):
    meta, records, langs, index, jars = data
    out = DIST / "slicer"
    classes = []
    for jar, key, base, files in sources:
        # A changed mapping/tool profile must also invalidate the browser shard.
        slug = sha256((base.parent / "index.json").read_bytes()).hexdigest()
        part = out / "src" / f"{slug}.js"
        if not part.is_file():
            contents = [(base / name).read_text("utf-8") for name in files]
            write(part, f'window.sources["{slug}"]=' + compact(contents) + ";\n")
        classes.append([jar, slug, files, key])
    info = dict(meta=meta, rows=records, langs=langs, mixins=index, classes=classes, rules=rules)
    # Data is always JSON, never interpolated into a script or an HTML fragment.
    shell = (HERE / "slicer.html").read_text("utf-8")
    write(out / "index.html", shell.replace("<!--LOCAL_DATA-->", compact(info).replace("<", r"\u003c")))
    print(f"离线页 {out / 'index.html'}，可查 {len(classes)}/{len(jars)} 个 JAR 的非空源码分片")
