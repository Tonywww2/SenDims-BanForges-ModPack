"""Read local HotAI verification builds, logs and heap histograms. No game file writes."""
import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TARGETS = {
    'worlds': 'net.minecraft.client.multiplayer.ClientLevel',
    'players': 'net.minecraft.client.player.LocalPlayer',
    'client_caches': 'net.minecraft.client.multiplayer.ClientChunkCache',
    'pipelines': 'net.irisshaders.iris.pipeline.IrisRenderingPipeline',
    'chunks': 'net.minecraft.world.level.chunk.LevelChunk',
    'chunk_holders': 'net.minecraft.server.level.ChunkHolder',
    'positions': 'net.minecraft.core.BlockPos',
    'template_blocks': 'net.minecraft.world.level.levelgen.structure.templatesystem.StructureTemplate$StructureBlockInfo',
    'ecopt_entries': 'first.ecopt.EcoptBlockCache$Entry',
    'ecopt_tables': '[Lfirst.ecopt.EcoptBlockCache$Entry;',
    'ysm_constants': 'com.elfmcys.yesstevemodel.oOoOoOOooOOO0OO0oooO00oO',
    'ysm_triples': 'com.elfmcys.yesstevemodel.o0oO0ooOo0o0OOO0oo0Ooooo',
    'particle_players': 'org.confluence.lib.api.animation.third_person.PlayerGeoAnimatable$WithParticle',
    'altar_entities': 'org.confluence.mod.common.block.functional.crafting.AltarBlock$BEntity',
    'safe_entities': 'org.confluence.mod.common.block.functional.SafeBlock$BEntity',
    'anvil_menus': 'net.minecraft.world.inventory.AnvilMenu',
    'grindstone_menus': 'net.minecraft.world.inventory.GrindstoneMenu',
    'inventory_menus': 'net.minecraft.world.inventory.InventoryMenu',
}
UNIFORMS = 'net.irisshaders.iris.uniforms.IrisExclusiveUniforms$WorldInfoUniforms$$Lambda'

def snapshot(file):
    names = {v:k for k,v in TARGETS.items()}
    x = {'stage':file.name.removesuffix('-histo.txt'), 'world_suppliers':0,
         **dict.fromkeys(TARGETS, 0)}
    module_bytes = {'yes_steve_model':0, 'ecopt':0, 'oculus':0, 'ultraterraforged':0}
    with file.open(encoding='utf8',errors='replace') as stream:
        for line in stream:
            columns = line.split()
            if len(columns)==3 and columns[0]=='Total':
                x['objects_MiB'] = round(int(columns[2])/1048576, 2)
            if len(columns)<4 or not columns[0].endswith(':'):
                continue
            name = columns[3]
            if name in names:
                x[names[name]] += int(columns[1])
            elif name.startswith(UNIFORMS):
                x['world_suppliers'] += int(columns[1])
            if len(columns)>4:
                module = columns[4].lstrip('(').split('@')[0]
                if module in module_bytes:
                    module_bytes[module]+=int(columns[2])
    if 'objects_MiB' not in x:
        raise ValueError(f'Incomplete histogram {file}')
    for key,n in module_bytes.items():
        x[key+'_MiB'] = round(n/1048576,2)
    after=file.with_name(x['stage']+'-after.txt')
    if after.exists():
        heap=re.search(r'ZHeap\s+used (\d+)M, capacity (\d+)M',after.read_text('utf8',errors='replace'))
        if heap:
            x['heap_used_after_MiB']=int(heap[1])
            x['heap_committed_after_MiB']=int(heap[2])
    nmt=file.with_name(x['stage']+'-nmt.txt')
    if nmt.exists():
        detail=nmt.read_text('utf8',errors='replace')
        totals=re.search(r'^Total: reserved=\d+KB, committed=(\d+)KB',detail,re.M)
        groups=dict(re.findall(r'^-\s+(.+?) \(reserved=\d+KB, committed=(\d+)KB\)',detail,re.M))
        if totals and 'Java Heap' in groups:
            x['nmt_total_committed_MiB']=round(int(totals[1])/1024,2)
            x['nmt_outside_heap_committed_MiB']=round((int(totals[1])-int(groups['Java Heap']))/1024,2)
            x['nmt_committed_MiB']={k:round(int(v)/1024,2) for k,v in groups.items()}
    return x

def validate_install(root, manifest, build=None):
    issues = []
    for group, entries in manifest.items():
        for path,expected in entries.items():
            live = root/path
            if not live.is_file() or hashlib.sha256(live.read_bytes()).hexdigest()!=expected:
                issues.append('Missing or changed '+path)
            if live.with_suffix('.class').exists():
                issues.append('Competing .class '+path)
            if build:
                product=build/group
                if group!='pipeline_release':
                    product=product/'release'
                f=product/path
                if not f.is_file() or hashlib.sha256(f.read_bytes()).hexdigest()!=expected:
                    issues.append('Build mismatch '+str(f))
    return issues

def analyze(run, manifest):
    path=next((run/n for n in ['game.log','console.txt'] if (run/n).is_file()),None)
    log=path.read_text('utf8',errors='replace') if path else ''
    gc=(run/'gc.log').read_text('utf8',errors='replace') if (run/'gc.log').exists() else ''
    want={p.removeprefix('hotai/').removesuffix('.badiff') for m in manifest.values() for p in m}
    loaded=set(re.findall(r'\[Hotai/\]: Patched class: (\S+)',log))
    return {
        'heap_MiB':{k:int(v) for k,v in re.findall(r'\] (Min|Initial|Max|Soft Max) Capacity: (\d+)M',gc)},
        'loaded':sorted(loaded & want), 'unobserved':sorted(want-loaded),
        'all_dimensions_saved':'All dimensions are saved' in log,
        'jei_ingredients':[int(n) for n in re.findall(r'Added (\d+) ingredients',log)],
        'obj_reloads':[dict(zip(('models','parsed','disk_hits','fallback_parses'), map(int, m)))
                       for m in re.findall(r'OBJ reload: models=(\d+) workers=\d+ parsed=(\d+) diskHits=(\d+) fallbackParses=(\d+)',log)],
        'runtime_errors':sorted(set(re.findall(r'\b(?:NoSuchMethodError|NoSuchFieldError|VerifyError|OutOfMemoryError|'
                                               r'AbstractMethodError|IncompatibleClassChangeError|ClassFormatError|LinkageError|'
                                               r'MixinApplyError|InvalidMixinException)\b', log))),
        'shader_pipeline_destroy_calls':log.count('Destroying pipeline NamespacedId'),
        'dfc_root_logs':log.count('[C2ME dfc] compiled root '),
        'snapshots':[snapshot(p) for p in sorted(run.glob('*-histo.txt'),key=lambda p:p.stat().st_mtime)]
    }

def check_route(result):
    """Strict acceptance checks for this local, shader-enabled singleplayer test."""
    issues = []
    for field in ('Min','Initial','Max'):
        if result['heap_MiB'].get(field) != 12288:
            issues.append(f'{field} heap is missing or not 12288 MiB')
    if result['runtime_errors']:
        issues.append('Runtime errors: '+', '.join(result['runtime_errors']))
    if not result['all_dimensions_saved']:
        issues.append('Missing final world save')
    if not result['jei_ingredients']:
        issues.append('Missing JEI ingredient publication')
    for name in result['unobserved']:
        if name.endswith('/ObjMeshData$Tokens') and any(
                row['disk_hits'] and not row['parsed'] and not row['fallback_parses']
                for row in result['obj_reloads']):
            continue
        issues.append('Patch not observed: '+name)
    stages = {row['stage']:row for row in result['snapshots']}
    if result['shader_pipeline_destroy_calls'] < 6:
        issues.append('Fewer than six shader pipeline destructions')
    for tag in ('base','far','back1','back2','back3','last'):
        if tag not in stages:
            issues.append('Missing snapshot: '+tag)
            continue
        if tag not in ('base','last'):
            continue
        for key in ('worlds','players','client_caches','pipelines'):
            count=stages[tag][key]
            if count != 1:
                issues.append(f'{tag} {key}: {count}, expected 1')
    return issues

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--run',type=Path,help='Local measurement directory, with gc.log, game.log and *-histo.txt')
    ap.add_argument('--build',type=Path,help='Directory with per-patch build outputs')
    ap.add_argument('--root',type=Path,default=ROOT,help='Game directory to verify')
    ap.add_argument('--check-route',action='store_true',help='Check the completed 12 GiB Photon test against the local acceptance criteria.')
    args=ap.parse_args()
    if args.check_route and not args.run:
        ap.error('--check-route requires --run')
    spec=json.loads((HERE/'patches.json').read_text('utf8'))
    errors=validate_install(args.root,spec,args.build)
    result={'install_issues':errors}
    if args.run:
        result['run']=analyze(args.run,spec)
        if args.check_route:
            result['route_issues']=check_route(result['run'])
    print(json.dumps(result,indent=2,ensure_ascii=False))
    return int(bool(errors or result.get('route_issues')))

if __name__=='__main__':
    sys.exit(main())
