"""Shallow inlays in the existing World Tree rooms, preserving the seals."""
from craft import *
from districts import FLOORS

INLAYS={
    'canopy_lookout':(WOOD,LAMP),
    'old_reed_landing':(WOOD,LAMP),
    'resin_collection_station':(BLUE,SEA),
    'root_shrine':('chiseled_stone_bricks',LAMP),
    'submerged_sampling_capsule':(BLUE,SEA),
    'canopy_village':(WOOD,LAMP),
    'hollow_heart_corridors':(RUST,LAMP),
    'sunken_root_observatory':(BLUE,SEA)
}
FLOOR_MATERIALS=FLOORS|{BEAM,RUST,ident('spruce_planks'),ident('chiseled_stone_bricks'),ident('stripped_spruce_wood')}

def inlay(path,dest):
    t=n.load(path)
    rows={tuple(map(int,b['pos'])):b for b in t['blocks']}
    key=path.parent.name
    trim,lamp=INLAYS[key]
    def current(p):
        return str(t['palette'][rows[p]['state']]['Name']) if p in rows else ''
    palette={}
    def setblock(p,name,props=()):
        if p not in rows or 'nbt' in rows[p]:raise ValueError((path,p))
        if (name,props) not in palette:
            palette[name,props]=I(len(t['palette']))
            t['palette'].append(state(name,props))
        rows[p]['state']=palette[name,props]
    w,h,d=map(int,t['size'])
    used=set()
    for (x,y,z),r in list(rows.items()):
        if 'LootTable' not in r.get('nbt',{}) or current((x,y,z))!='minecraft:chest':continue
        choices=[]
        for u in span(max(x-8,0),min(x+8,w-1)):
            for v in span(max(z-8,0),min(z+8,d-1)):
                q=(u,y-1,v)
                p=(u,y,v)
                if current(q) not in FLOOR_MATERIALS or 'nbt' in rows[q]:continue
                if current(p)!='minecraft:air' or 'nbt' in rows[p]:continue
                dist=abs(x-u)+abs(z-v)
                if dist==0 or dist>9:continue
                # Never replace a marker, a machine, a hole in the floor or a route through water.
                if dist<=4 and (u==x or v==z or (dist==2 and x!=u and z!=v)):
                    setblock(q,trim)
                if (u,v) in used or dist<2:continue
                for i,j in VECTOR.values():
                    if current((u+i,y,v+j))!='minecraft:air':continue
                    if current((u+i,y-1,v+j)) not in FLOOR_MATERIALS:continue
                    behind=current((u-i,y,v-j))
                    if behind.endswith(('jigsaw','structure_block','chest','ladder','barrel','trapdoor','door')):continue
                    rank=(behind=='minecraft:air',u==w//2 or v==d//2,abs(dist-4),abs(w-2*(u+i))+abs(d-2*(v+j)))
                    choices.append((rank,q))
        if choices:
            _,q=min(choices)
            setblock(q,lamp)
            used.add((q[0],q[2]))
    t['SDBF_Path']=I(2)
    save(dest,t)

def treewalk():
    # The generator uses the segments /core_ and /entrance to validate a dungeon. Retain both.
    for key in INLAYS:
        if not (DATA/f'worldgen/structure/world_tree/{key}.json').is_file():continue
        cfg=DATA/f'worldgen/structure/world_tree/{key}.json'
        doc=json.loads(cfg.read_text(encoding='utf8'))
        base=f'world_tree/{key}'
        names=[]
        for name in doc['templates']:
            code=name.rsplit('/',1)[1]
            target=f'{base}/ii/{code}'
            inlay(DATA/f'structures/{base}/{code}.nbt',DATA/f'structures/{target}.nbt')
            names.append('sdbf:'+target)
        doc['templates']=names
        write(cfg,doc)
    for key in INLAYS:
        if not (DATA/f'worldgen/structure/world_tree_dungeons/{key}.json').is_file():continue
        base=f'world_tree_dungeons/{key}'
        pool=DATA/f'worldgen/template_pool/{base}/core.json'
        doc=json.loads(pool.read_text(encoding='utf8'))
        for ref in doc['elements']:
            item=ref['element']
            if 'location' not in item:continue
            name=item['location'].rsplit('/',1)[1]
            if not name.startswith('core_'):continue
            target=f'{base}/ii/{name}'
            inlay(DATA/f'structures/{base}/{name}.nbt',DATA/f'structures/{target}.nbt')
            item['location']='sdbf:'+target
        write(pool,doc)
