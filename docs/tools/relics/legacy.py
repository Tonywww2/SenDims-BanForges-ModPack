"""One-time migration of the hand-built structures. Keep legacy IDs, in particular the lab quest."""
from blocks import *
from collections import Counter
import math
def load(path):
    t=n.load(path)
    m=Model()
    size=list(map(int,t['size']))
    for row in t['blocks']:
        st=t['palette'][row['state']]
        key=str(st['Name'])
        props={k:str(v) for k,v in st.get('Properties',{}).items()}
        m.put(*map(int,row['pos']),key,row.get('nbt'),**props)
    return m,size

def outfit(name,m,w,h,d):
    X,Z=w//2,d//2
    def free(p):
        return m.blocks.get(p,('air',))[0] in ['minecraft:air','air','minecraft:cave_air']
    def pads(y_min,y_max):
        for y in span(y_min,y_max):
            for x in range(2,w-2):
                for z in range(2,d-2):
                    if not free((x,y,z)) or not free((x,y+1,z)): continue
                    top=m.blocks.get((x,y-1,z),('',))[0]
                    if top in ('minecraft:air','air','') or top.endswith(('stairs','wall','slab','pane','carpet','barrel','fence','chest','spawner')):continue
                    if all(free((x+i,y+k,z+j)) for i,j in [(1,0),(-1,0),(0,-1),(0,1)] for k in (0,1)):
                        yield x,y,z
    if name=='ae_lab':
        # Reclaim failed cage positions for lighting/exhibits and move their guards to actual floors.
        for p,b in list(m.nbt.items()):
            if b.get('id')=='minecraft:mob_spawner':
                m.put(*p, LAMP if p[1]<5 else RUST)
        for goal,role in [((6,2,15),'lab'),((16,7,13),'lab'),((12,3,32),'lab'),
                          ((11,2,19),'short_bones'),((13,2,9),'big_bones'),((10,7,10),'big_anger_bones')]:
            q=min(pads(2,10),key=lambda p:math.dist(p,goal))
            if role=='lab':m.loot(*q,role)
            else:m.guard(*q,'confluence:'+role)
        # Weathered equipment wing and an external threshold with a protected ramp.
        for p,(b,props) in list(m.blocks.items()):
            x,y,z=p
            if b=='minecraft:smooth_quartz' and (y in (1,6) or x in (4,18)) and (x+z)%7==1:m.put(*p,STEEL)
        for x in [8,14]:
            m.box(x,0,40,x,4,40,FRAME)
            m.put(x,3,40,LAMP)
        m.box(8,5,40,14,5,40,STEEL)
        m.box(10,1,38,12,1,44,RUST)
        m.box(10,2,38,12,4,44,'air')
    elif name=='apron_1':
        for p,b in list(m.nbt.items()):
            if 'LootTable' in b:m.loot(*p,'apron')
        for i,j in POINTS:
            m.foot(X+i*4,-1,Z+j*3,PIPE)
            m.box(X+i*4,0,Z+j*3,X+i*4,3,Z+j*3,PIPE)
        m.edge(3,4,2,7,4,6,STRIPE)
        m.put(5,4,4,LAMP)
        m.box(0,5,0,0,9,0,PIPE)
        m.put(0,10,0,'red_stained_glass')
        m.guard(5,5,2,'husk')
    elif name=='broken_wither':
        m.box(0,0,-3,4,0,-1,TILE)
        for i in (0,4):
            m.box(i,1,-2,i,3,-2,RUST)
            m.put(i,4,-2,LAMP)
        m.loot(1,1,-1,'wither')
    else:
        mob,rock,accent,lo,hi={
            'sulfide_huts':('husk','stone','mossy_cobblestone',4,7),
            'amethyst_altar':('skeleton','deepslate','polished_deepslate',1,4),
            'amethyst_geode':('silverfish','deepslate','tuff',10,16),
            'dinosaur':('husk','blackstone','polished_blackstone_bricks',2,6),
            'knuckle_trap':('magma_cube','stone','basalt',3,17),
            'deep_dark_temple':('confluence:short_bones','end_stone_bricks','deepslate_bricks',3,16)
        }[name]
        for p,(b,props) in list(m.blocks.items()):
            x,y,z=p
            if b=='minecraft:'+rock and (name=='deep_dark_temple' or (x+z)%9==0 or (x-z)%13==0):
                m.put(*p,accent)
        # Archaeological survey tripod, tool cache and one local encounter, off the main route.
        positions=list(pads(lo,hi))
        if positions:
            x,y,z=min(positions,key=lambda p:math.dist(p,(X+4,lo,Z+4)))
            m.put(x,y,z,STEEL)
            m.put(x,y+1,z,'lantern')
            m.put(x-1,y,z,'crafting_table')
            if name=='amethyst_altar':m.loot(x+1,y,z,'altar')
            other=list(pads(lo,hi))
            if other:m.guard(*min(other,key=lambda p:math.dist(p,(X-4,lo,Z-4))),mob)
        if name=='deep_dark_temple':
            for a,b in [(0,0),*POINTS]:m.hanger(X+a*13,h,Z+b*13,FRAME)
        if name=='sulfide_huts':
            for x in range(4,w-2,9):
                for z in range(4,d-2,9):
                    if not free((x,0,z)):m.foot(x,-1,z,FRAME)
    return m

def refit():
    for name in ['ae_lab','apron_1','broken_wither','deep_realm_1/amethyst_altar','deep_realm_1/amethyst_geode',
                 'deep_realm_1/deep_dark_temple','deep_realm_1/dinosaur','deep_realm_1/knuckle_trap','deep_realm_1/sulfide_huts']:
        path=DATA/f'structures/{name}.nbt'
        cfg=DATA/f'worldgen/structure/{name}.json'
        old=json.loads(cfg.read_text(encoding='utf8'))
        if path.stem=='knuckle_trap' and 'cavernous:volcanic_caves' not in old['biomes']:
            old['biomes'].append('cavernous:volcanic_caves')
            if old['type']=='slashblade_sendims:relic_site':write(cfg,old)
        if path.stem in ('deep_dark_temple','sulfide_huts'):
            # Both uppermost and lower cave biomes occur at the same acid-sea shoreline.
            old['biomes']=list(dict.fromkeys(old['biomes']+['sdbf:deep_realm_1/deeprock_caverns','sdbf:deep_realm_1/amethyst_caves','regions_unexplored:ancient_delta']))
            if old['type']=='slashblade_sendims:relic_site':write(cfg,old)
        if old['type']=='slashblade_sendims:relic_site':continue
        m,size=load(path)
        w,h,d=size
        m=outfit(path.stem,m,w,h,d)
        offset,size=m.export(path)
        offset[0]+=w//2
        offset[2]+=d//2
        if name=='apron_1':offset[1]+=4
        site={'apron_1':'deep_shore','sulfide_huts':'deep_shore','deep_dark_temple':'deep_roof'}.get(path.stem,'deep_cave')
        write(cfg,dict(type='slashblade_sendims:relic_site',site=site,deck=offset,templates=['sdbf:'+name],
            biomes=old['biomes'],step='top_layer_modification',spawn_overrides={},terrain_adaptation='none'))


