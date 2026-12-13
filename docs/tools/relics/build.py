"""Compile only this add-on, using an existing ForgeGradle 1.20.1 workspace as a read-only SDK."""
import os, re, subprocess, sys, zipfile, tempfile, shutil
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
DEV = Path(os.getenv("SDBF_SDK", Path.home()/"Documents/EX/ForgeDev/SlashBlade-SenDims"))/"build/reobfJar"
JAVA = Path(os.getenv("SDBF_JAVA", "C:/Program Files/Java/jdk-17.0.5/bin"))
LOG = (DEV/"log.txt").read_text(encoding="utf-8")
LIBS = [Path(v) for v in re.findall(r"^lib: (.+)$", LOG, re.M) if Path(v).is_file()]
RENAMER = Path(re.search(r"^ - (.+renamer-.+-all.jar)$", LOG, re.M)[1])
OUTPUT = Path(os.getenv('SDBF_RELICS_OUTPUT',str(ROOT))).resolve()/'mods/sdbf_relics-1.1.0.jar'
def build(folder, dest, probe=False):
    with tempfile.TemporaryDirectory(dir=ROOT/'.codex-tmp') as tmp:
        t=Path(tmp)
        args=t/'args.txt'
        classes=t/'classes'
        classes.mkdir()
        args.write_text('-proc:none -encoding UTF-8 --release 17 -cp "'+';'.join(p.as_posix() for p in LIBS)+'"',encoding='utf8')
        subprocess.run([JAVA/'javac.exe','@'+str(args),'-d',classes,*folder.glob('*.java')],check=True)
        with zipfile.ZipFile(t/'in.jar','w',8) as jar:
            for p in classes.rglob('*.class'):
                jar.write(p,p.relative_to(classes).as_posix())
            for p in (folder/'resources').rglob('*'):
                if p.is_file():jar.write(p,p.relative_to(folder/'resources').as_posix())
        libs=[s for p in LIBS if not 'deobf_dependencies' in p.parts for s in ('--lib',p)]
        r=subprocess.run([JAVA/'java.exe','-jar',RENAMER,'--input',t/'in.jar','--output',t/'out.jar','--names',DEV/'mappings.tsrg',*libs,'--disable-abstract-param'],stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
        if r.returncode:
            print(r.stdout.decode('utf-8','replace')[-6500:])
            r.check_returncode()
        if not probe:
            with zipfile.ZipFile(t/'out.jar') as z:
                assert b'm_214086_' in z.read('sdbf/relics/Relic.class')
                assert 'META-INF/mods.toml' in z.namelist()
        shutil.copyfile(t/'out.jar',dest)
        print(dest, dest.stat().st_size)
if __name__=='__main__':
    (ROOT/'.codex-tmp').mkdir(exist_ok=True)
    OUTPUT.parent.mkdir(exist_ok=True,parents=True)
    build(HERE,OUTPUT)
