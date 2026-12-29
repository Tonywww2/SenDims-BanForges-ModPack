"""Build SenDims giant Jigsaw rooms, template pools, graph decks and vanilla structure sets."""
from pathlib import Path
import argparse, gzip, importlib, io, json, struct, sys
from collections import Counter
from math import gcd,prod

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path.insert(0,str(HERE.parent/'relics'))
import blocks
from blocks import Model,C,S,I,L,n,save,state,ident
from plans import SITES, STEP, generate
from links import stair, corridor, elbow, landing
from loot import pool as loot_pool,item,uniform

DIRS=('north','east','south','west')
OLD=ROOT/'kubejs/data/sdbf'
TITLES=dict(well='回声晶井',port='望舒空港',tide='门瑞欧寺·潮生院',rain='雨幕隔离院',
            wax='六蜡育王宫',ring='双环停堆站',dock='冰封船坞')
SOURCE_POOLS={'well':'deep_realm_1/sites','tide':'relics/menril','rain':'relics/fallout','wax':'relics/hive','ring':'relics/reactor'}


def dump(path,data,compact=False):
    path.parent.mkdir(parents=True,exist_ok=True)
    raw=json.dumps(data,ensure_ascii=False,indent=None if compact else 2,separators=(',',':') if compact else None)
    path.write_text(raw+'\n',encoding='utf8')


def read(data,name):
    path=data/name
    if not path.exists():path=OLD/name
    return json.loads(path.read_text(encoding='utf-8-sig'))


def joint(m,p,site,dir,role):
    a,b=('room','bridge') if role=='room' else ('bridge','room')
    tag=C(id=S('minecraft:jigsaw'),name=S('sdbf:mega/'+site+'/'+a),target=S('sdbf:mega/'+site+'/'+b),
          pool=S('sdbf:mega/'+site+('/link' if role=='room' else '/hall')),joint=S('aligned'),final_state=S('minecraft:air'))
    m.put(*p,'jigsaw',tag,orientation=dir+'_up')


def four(m,site,radius,y=1):
    for dir,(dx,dz) in zip(DIRS,STEP):
        joint(m,(dx//30*radius,y,dz//30*radius),site,dir,'room')


# Footing, short pier and coping. The four corners are invariant under room rotation.
BEARINGS={
    'well':('polished_deepslate','deepslate_bricks','chiseled_deepslate'),
    'port':('ad_astra:moon_stone_bricks','smooth_stone','ad_astra:moon_deepslate'),
    'tide':('stone_bricks','dark_oak_log','chiseled_stone_bricks'),
    'rain':('undergarden:depthrock_tiles','polished_basalt','polished_deepslate'),
    'wax':('brown_terracotta','mud_bricks','cut_sandstone'),
    'ring':('polished_deepslate','quark:iron_plate','chiseled_deepslate'),
    'dock':('polished_deepslate','stripped_spruce_log','chiseled_deepslate'),
}


def fit_bearings(m,site,role):
    """Join the actual skin to MegaPiece's ties without running posts through rooms."""
    foot,pier,cap=BEARINGS[site]
    if role in ('hall','side') and (-2,-1,2) not in m.blocks:
        # MegaFittings may exchange this deck tile for a removable supply barrel.
        m.put(-2,-1,2,foot)

    arena=role=='arena'
    r=20 if arena else 9
    for sx in (-1,1):
        for sz in (-1,1):
            x,z=sx*r,sz*r
            if (x,0,z) not in m.blocks:
                raise ValueError(('missing bearing seat',site,role,x,z))
            if (x,-1,z) not in m.blocks:
                m.put(x,-1,z,foot)
            # The central arena never stacks. Only rain hangs from above, on its flat lid.
            if arena:
                continue
            roof=next((y for y in range(12,7,-1) if (x,y,z) in m.blocks),None)
            if roof is None:
                raise ValueError(('missing roof at bearing',site,role,x,z))
            if roof==12:
                continue
            # Spread taller piers onto the two adjoining tiles of the same roof course.
            if roof<=9:
                for u,v in ((x-sx,z),(x,z-sz)):
                    tile=m.blocks.get((u,roof,v))
                    if tile and not tile[0].endswith(('_stairs','_slab')) and (u,roof+1,v) not in m.blocks:
                        m.put(u,roof+1,v,foot)
            for y in range(roof+1,12):
                m.put(x,y,z,pier)
            m.put(x,12,z,cap)


def check_room(m,name,r=11,hi=12):
    if m.nbt:raise ValueError(('unexpected block entities',name,list(m.nbt)[:3]))
    for p,(b,props) in m.blocks.items():
        x,y,z=p
        if max(abs(x),abs(z))>r or not -1<=y<=hi:raise ValueError(('bounds',name,p,b))
        if y in (1,2,3,4,5) and max(abs(x),abs(z))<r and min(abs(x),abs(z))<=1 and b not in ('air','minecraft:air'):
            raise ValueError(('passage',name,p,b))
        if any(term in b for term in ('_sign','_banner','command_block','_head','spawner')):raise ValueError((name,p,b))
    for dx,dz in STEP:
        for j in range(r+1):
            for w in range(-1,2):
                p=(dx//30*j+dz//30*w,0,dz//30*j-dx//30*w)
                if m.blocks.get(p,('air',))[0] in ('air','minecraft:air'):raise ValueError(('floor',name,p))


def emit(path,model,lo,hi):
    """Fixed-size sparse template. Use a homogeneous binary TAG_List body for the hot block loop."""
    X,Y,Z=lo
    size=tuple(hi[i]-lo[i]+1 for i in range(3))
    rows=[];palette={};nbt=model.nbt
    for p,key in model.blocks.items():
        if key[0] in ('air','minecraft:air','structure_void','minecraft:structure_void'):continue
        x,y,z=p
        x-=X;y-=Y;z-=Z
        if not (0<=x<size[0] and 0<=y<size[1] and 0<=z<size[2]):
            raise ValueError(('outside',path,p,lo,hi))
        rows.append((y,z,x,palette.setdefault(key,len(palette)),nbt.get(p)))
    if not palette:raise ValueError(('empty template',path))
    rows.sort()
    # Preserve TAG_Compound named 'nbt' for Jigsaw sockets. All other cells are plain states.
    out=io.BytesIO()
    meta=n.File(dict(DataVersion=I(3465),size=L[I](size),palette=L[C]([state(*k) for k in palette]),entities=L[C]()))
    meta.write(out);out.seek(-1,2)
    out.write(b'\x09\x00\x06blocks\x0a'+struct.pack('>I',len(rows)))
    write=out.write
    prefix=b'\x09\x00\x03pos\x03\x00\x00\x00\x03'
    mid=b'\x03\x00\x05state'
    pos=struct.Struct('>iii').pack;ix=struct.Struct('>i').pack
    for y,z,x,k,tag in rows:
        write(prefix);write(pos(x,y,z));write(mid);write(ix(k))
        if tag is not None:
            write(b'\x0a\x00\x03nbt');tag.write(out)
        write(b'\x00')
    write(b'\x00')
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_bytes(gzip.compress(out.getvalue(),compresslevel=4,mtime=0))
    return len(rows)


def pool(data,site,name,items):
    if not items:raise ValueError((site,name))
    entries=[dict(weight=w,element=dict(element_type='minecraft:single_pool_element',location='sdbf:mega/'+site+'/'+k,
                  processors='minecraft:empty',projection='rigid')) for k,w in items]
    dump(data/f'worldgen/template_pool/mega/{site}/{name}.json',dict(name=f'sdbf:mega/{site}/{name}',fallback='minecraft:empty',elements=entries))


def templates(data,s):
    site=s.site
    mod=importlib.import_module(site)
    nt=data/'structures/mega'/site
    counts={}
    def add(k,m,lo=(-11,-1,-11),hi=(11,12,11)):
        counts[k]=emit(nt/(k+'.nbt'),m,lo,hi)
        return (k,1)
    dedicated={
        'tide':{'alternate':'pollen_garden'},
        'ring':{'alternate':'pattern_loft'},
        'dock':{'alternate':'outer_fracture','sample':'sample_recovery'},
    }.get(site,{})
    dedicated_roles={id:role for role,id in dedicated.items()}
    for role,ids in mod.ROOMS.items():
        elems=[]
        for id in ids:
            assert id in mod.LABELS and id.replace('_','').isalnum() and id.isascii() and id.islower(),id
            for v in range(3):
                name=id+'_'+str(v)
                m=mod.build(id,v)
                fit_bearings(m,site,dedicated_roles.get(id,role))
                check_room(m,name)
                four(m,site,11)
                row=add(name,m)
                if id not in dedicated_roles:elems.append(row)
        pool(data,site,role,elems)
    for role,id in dedicated.items():
        pool(data,site,role,[(id+'_'+str(v),1) for v in range(3)])
    for n,boss in enumerate(s.boss):
        name='arena_'+str(n)
        m=mod.arena(boss)
        fit_bearings(m,site,'arena')
        check_room(m,name,24,30);four(m,site,24)
        pool(data,site,name,[add(name,m,(-24,-1,-24),(24,30,24))])
    for name,fn,lo,hi in [('stair',stair,(-11,-1,-11),(11,28,11)),('link',corridor,(-4,-1,-3),(4,9,3))]:
        pieces=[]
        for v in (0,1):
            m=fn(site,v)
            if name=='stair':four(m,site,11);four(m,site,11,17)
            else:
                joint(m,(0,1,-3),site,'north','bridge')
                joint(m,(0,1,3),site,'south','bridge')
            pieces.append(add(name+'_'+str(v),m,lo,hi))
        pool(data,site,name,pieces)
    for v,side in enumerate((-1,1)):
        m=elbow(site,side)
        joint(m,(0,1,0),site,'north','bridge')
        joint(m,(15*side,1,8),site,'south','bridge')
        name='elbow_'+str(v)
        pool(data,site,name,[add(name,m,(-4 if side==1 else -19,-1,0),(19 if side==1 else 4,6,8))])
    m=landing(site)
    joint(m,(0,1,-3),site,'north','bridge')
    pool(data,site,'porch',[add('porch',m,(-4,-1,-3),(4,6,3))])
    return counts


def caches(data,s):
    directory=data/'loot_tables/chests/mega'/s.site
    if s.site=='port':
        from airfreight import export
        stock='ad_astra:iron_rod ad_astra:iron_plate ad_astra:steel_nugget redstone ad_astra:cheese'
        supply=loot_pool(*(item(k,2 if ':' in k else 4) for k in stock.split()),rolls=uniform(2,4))
        dump(directory/'supply.json',dict(type='minecraft:chest',pools=[supply]))
        export(directory,dump)
    else:
        from workshop import supplies
        dump(directory/'supply.json',supplies(s.site))


def sid(s):
    return 'relics/moon_port' if s.site=='port' else 'mega/'+s.site


def structures(data,s,frame):
    k=s.site
    if k!='dock':
        original=read(data,f'worldgen/structure/relics/{s.old}.json')
        biomes=original['biomes']
    else:biomes=['ad_astra:glacio_ice_peaks','ad_astra:glacio_snowy_barrens']
    if k in SOURCE_POOLS:
        name=f'worldgen/structure_set/{SOURCE_POOLS[k]}.json'
        placement=read(data,name)
        old=next(i for i in placement['structures'] if i['structure']=='sdbf:relics/'+s.old)
        # Keep all original draws outside the seven culture tickets in Deep I unchanged.
        # Other dimensions have one ordinary entry in the pool, with a smaller share for the landmark.
        if not any(e['structure']=='sdbf:'+sid(s) for e in placement['structures']):
            weight=old['weight']
            factor=s.divisor//gcd(weight,s.divisor)
            for e in placement['structures']:e['weight']*=factor
            split=weight*factor//s.divisor
            old['weight']-=split
            original_index=placement['structures'].index(old)
            placement['structures'].insert(original_index+1,dict(structure='sdbf:'+sid(s),weight=split))
        dump(data/name,placement)
    if k=='port':
        # Keep the same discoverable map ID. A hub at chunk +8/+8 intersects 401 x 391 chunks.
        dump(data/'worldgen/structure_set/relics/moon_port.json',
             dict(structures=[dict(structure='sdbf:relics/moon_port',weight=1)],
                  placement=dict(type='minecraft:random_spread',spacing=1792,separation=512,salt=121226019)))
    if k=='dock':
        dump(data/'worldgen/structure_set/mega/dock.json',
             dict(structures=[dict(structure='sdbf:mega/dock',weight=1)],
                  placement=dict(type='minecraft:random_spread',spacing=80,separation=32,salt=21122632,
                                 exclusion_zone=dict(other_set='cataclysm:frosted_prison',chunk_count=14))))
    codes=list(generate(s))
    mid=len(codes)//2
    if len(set(codes))!=len(codes):raise ValueError(('duplicate route codes',k))
    obj=dict(type='slashblade_sendims:mega',step='top_layer_modification',spawn_overrides={},
             terrain_adaptation='none',biomes=biomes,site=k,radius=s.radius,
             dais=[s.arena[0],s.podium*16,s.arena[1]],generation_frequency=0.5,
             chance=s.chance,bosses=list(s.boss),
             normal=codes[:mid],challenge=codes[mid:],frames=frame)
    dump(data/f'worldgen/structure/{sid(s)}.json',obj)
    return len(codes)


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--out',type=Path,required=True,help='Pack root or an isolated staging root')
    ap.add_argument('--only',choices=['rooms','plans','all'],default='all')
    ap.add_argument('sites',nargs='*')
    args=ap.parse_args()
    data=args.out.resolve()/'kubejs/data/sdbf'
    lang=args.out.resolve()/'kubejs/assets/sdbf/lang/zh_cn.json'
    source=lang if lang.exists() else ROOT/'kubejs/assets/sdbf/lang/zh_cn.json'
    names=json.loads(source.read_text(encoding='utf-8-sig'))
    for k in args.sites or SITES:
        s=SITES[k]
        if args.only!='plans':
            counts=templates(data,s)
            caches(data,s)
            print(k,len(counts),'templates',sum(counts.values()),'blocks',flush=True)
        if args.only!='rooms':
            from shell import export
            frames=export(data,s,emit)
            print(k,structures(data,s,frames),'layouts',len(frames),'facade parts',flush=True)
            names['structure.sdbf.'+sid(s)]=TITLES[k]
        if k!='port':
            from expanse import export as districts
            districts(data,k,geometry=args.only!='plans')
    if args.only!='rooms':
        lang.parent.mkdir(parents=True,exist_ok=True)
        lang.write_text(json.dumps(names,ensure_ascii=False,indent=4)+'\n',encoding='utf8')


if __name__=='__main__':main()
