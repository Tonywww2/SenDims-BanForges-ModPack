"""Build against the same mapped classpath and SRG names as SenDims, without editing it."""
import argparse
import os
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZIP_DEFLATED

here = Path(__file__).resolve().parent
root = here.parents[2]
parser = argparse.ArgumentParser()
parser.add_argument("sendims", type=Path, help="SenDims source with a completed ForgeGradle build")
parser.add_argument("--jdk", type=Path, default=Path(os.environ.get("JAVA_HOME", "")))
parser.add_argument("--compile-only", action="store_true")
args = parser.parse_args()
build = args.sendims.resolve() / "build"
reobf = build / "reobfJar"
log = (reobf / "log.txt").read_text(encoding="utf8")
libs = [Path(x) for x in re.findall(r"--lib, (.*?\.jar)(?=,|')", log.splitlines()[1])]
renamer = Path(re.search(r"Classpath:\s*-\s*([^\n]+)", log)[1].strip())
classpath = [build / "classes/java/main", *libs, *root.glob("mods/ftb-library-forge-*.jar"),
             *root.glob("mods/appliedenergistics2-forge-*.jar")]
java = args.jdk / "bin"
target = root / "mods/sdbf_tutorials-1.0.0.jar"

def run(tool, params, tmp):
    argfile = tmp / (tool + ".txt")
    argfile.write_text("\n".join('"' + str(a).replace("\\", "/") + '"' for a in params), encoding="utf8")
    proc = subprocess.run([str(java / tool), "@" + str(argfile)], cwd=tmp,
                          stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    if proc.returncode:
        print(proc.stdout.decode("gb18030", errors="replace")[-5500:])
        proc.check_returncode()

with TemporaryDirectory(prefix="sdbf_guides_") as td:
    tmp = Path(td)
    confluence, = root.glob("mods/ConfluenceOtherworld-forge-*.jar")
    with ZipFile(confluence) as archive:
        magic_lib, = [n for n in archive.namelist() if n.startswith("META-INF/jarjar/org.confluence.lib.confluence_magic_lib-") and n.endswith(".jar")]
        (tmp / "confluence-api.jar").write_bytes(archive.read(magic_lib))
    classpath.extend([confluence, tmp / "confluence-api.jar", *root.glob("mods/MesdagPortLib-*.jar")])
    classes = tmp / "classes"
    classes.mkdir()
    run("javac", ["-proc:none", "--release", "17", "-encoding", "UTF-8", "-cp",
                  os.pathsep.join(map(str, classpath)), "-d", classes, *sorted(here.glob("*.java"))], tmp)
    if args.compile_only:
        print("Compiled", len(list(classes.rglob("*.class"))), "classes")
        raise SystemExit
    with ZipFile(tmp / "named.jar", "w", ZIP_DEFLATED) as jar:
        for f in sorted(classes.rglob("*.class")):
            jar.write(f, f.relative_to(classes).as_posix())
    run("java", ["-Xmx1500m", "-jar", renamer, "--input", "named.jar", "--output", "srg.jar",
                 "--names", reobf / "mappings.tsrg", "--disable-abstract-param",
                 *[arg for lib in libs for arg in ("--lib", lib)]], tmp)
    with ZipFile(tmp / "srg.jar") as src, ZipFile(tmp / target.name, "w", ZIP_DEFLATED) as jar:
        for name in src.namelist():
            if name.endswith(".class"):
                jar.writestr(name, src.read(name))
        jar.writestr("META-INF/MANIFEST.MF", "Manifest-Version: 1.0\r\nMixinConfigs: sdbf_tutorials.mixins.json\r\n\r\n")
        for f in sorted((here / "resources").rglob("*")):
            if f.is_file():
                jar.write(f, f.relative_to(here / "resources").as_posix())
    staged = target.with_suffix(".jar.new")
    staged.write_bytes((tmp / target.name).read_bytes())
    staged.replace(target)
    print("Installed", target, target.stat().st_size)
