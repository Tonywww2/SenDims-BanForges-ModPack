"""Conservation work. Read the original templates, keep each quest, cache and machine in place."""
from legacy import load
from craft import *
from revision import anchors

def lab(m):
    B,P=m.box,m.put
    # The quarantine doors, workbench and two crystal exhibits stay where the first crew left them.
    # The western service route goes around the closed bulkhead, with a second entry on the upper floor.
    B(-5,1,17,-1,1,40,STEEL)
    B(-5,2,17,-1,5,40,'air')
    B(-5,1,38,10,1,42,STEEL)
    B(-5,2,38,7,4,42,'air')
    B(-4,1,40,10,1,40,BRASS)
    B(-3,1,21,7,1,23,STEEL)
    B(-3,2,21,7,4,23,'air')
    B(-3,1,22,7,1,22,BRASS)
    for z in (17,23,30,37,42):
        for x in (-5,-1):
            if z!=23 or x<0:
                B(x,1,z,x,5,z,FRAME)
                P(x,4,z,SEA)
            m.foot(x,0,z)
        B(-5,6,z,0,6,z,STEEL)
    B(-5,6,17,-1,6,37,PANEL)
    B(-5,6,17,4,6,20,STEEL)
    B(-4,7,17,4,9,20,'air')
    B(5,7,19,6,9,20,'air')
    B(-4,6,18,6,6,18,BRASS)
    B(-5,7,17,-5,7,20,RUST)
    for z in range(24,37):
        P(-5,2,z,RUST if z%3 else LAMP)
        if z%4==1:P(-1,3,z,PIPE)
    m.ladder(-3,2,19,6)
    B(-4,2,17,-2,4,18,'air')
    for x in (7,11,12):m.foot(x,0,42,FRAME)
    for x in range(10,13):P(x,1,43,'polished_andesite_stairs',facing='north')
    B(9,0,43,13,0,45,FLOOR)
    B(9,1,44,13,4,45,'air')
    for x in (9,13):m.foot(x,-1,45)
    # No caches balanced on vines or guards on quartz buds. Leave the buds themselves intact.
    for x,y,z in ((7,2,13),(12,2,24),(16,8,12),(11,2,18)):
        P(x,y-1,z,STEEL)
    P(16,4,6,'air')
    m.guard(1,2,22,'confluence:big_bones')
    B(7,1,12,7,1,14,RUST)
    for i in (-1,1):
        P(11+i,1,18,STEEL)
        P(11+i,1,17,FLOOR)
        P(11+i,1,16,LAMP)
    # No new crafting equipment. Missing catwalk handrails and the exposed data cabinet mark the breach.
    for x in (-4,-2):
        B(x,6,17,x,9,17,RUST)
        P(x,9,17,LAMP)
    B(-4,10,17,0,10,17,STEEL)
    return m

def acid_platform(m):
    B,P=m.box,m.put
    # The original platform is at local Y=5. Keep the sea in the spaces
    # between the piles and the open corners when the deck meets the acid.
    for p,(block,_) in list(m.blocks.items()):
        if p[1]<=5 and block in ('air','minecraft:air','minecraft:cave_air'):
            del m.blocks[p]
    P(5,5,4,STRIPE)
    B(3,5,8,7,5,13,STEEL)
    B(3,6,8,7,9,13,'air')
    P(5,6,8,'ad_astra:small_light_blue_industrial_lamp',face='floor',facing='south')
    for s in (-1,1):
        x=5+s*2
        B(x,6,10,x,6,12,STRIPE)
        P(x,6,13,LAMP)
        m.foot(x,4,12,PIPE)
    B(4,5,11,6,5,11,STRIPE)
    B(10,5,2,10,10,2,PIPE)
    B(10,10,2,10,10,6,BRASS)
    B(10,7,6,10,9,6,'chain')
    P(10,6,6,RUST)
    m.foot(10,4,2,PIPE)

def geode(m):
    B,P=m.box,m.put
    # Preserve the budding blocks. Approach the broken face via a narrow prospector's stair.
    P(4,11,6,'air')
    m.guard(5,10,6,'silverfish')
    # Small sampling shelves beside each original barrel. The central crystal bowl stays exposed.
    for x,z,side in ((5,12,1),(10,4,-1)):
        u=x+side
        P(u,10,z,TILE)
        B(u,11,z,u,12,z,'air')
        P(x,12,z,'air')
        P(u,10,z-side,'polished_andesite_stairs',facing='south' if side>0 else 'north')
        B(u,11,z-side,u,12,z-side,'air')
    B(7,9,13,9,9,16,TILE)
    B(7,10,14,9,13,17,'air')
    flight(m,8,0,25,9,'north',FRAME)
    for s in (-1,1):
        for k in (0,4,8):
            x,z=8+s*2,25-k
            B(x,0,z,x,k+1,z,RUBBLE)
            m.foot(x,-1,z,RUBBLE)
            P(x,k+2,z,LAMP if k!=4 else 'amethyst_block')
    B(6,0,25,10,0,27,RUBBLE)
    B(6,1,26,10,4,27,'air')

def coast(m):
    B,P=m.box,m.put
    # A fishing quay in broken sections. The boardwalk follows the old inhabited shelf.
    B(21,4,34,25,4,47,'spruce_planks')
    B(22,5,36,24,7,47,'air')
    B(16,4,45,30,4,48,'spruce_planks')
    B(17,5,45,29,7,48,'air')
    for x in (16,21,25,30):
        for z in (45,48):
            B(x,4,z,x,6,z,'stripped_spruce_log')
            m.foot(x,3,z,'stripped_spruce_log')
            if (x+z)%2:P(x,7,z,'lantern')
    for x in (21,25):
        for z in (36,40,43):m.foot(x,3,z,FRAME)
    B(16,5,46,18,5,46,'spruce_stairs',facing='north')
    P(17,6,46,'flower_pot')

def catacomb(m):
    B,P=m.box,m.put
    # The old maze stands on the cave floor. Its roof has no hanging supports.
    for p,t in list(m.nbt.items()):
        if str(t.get('metadata','')).startswith('up/'):
            del m.nbt[p],m.blocks[p]
    for r in (18,14,10,6):
        m.edge(21-r,0,21-r,21+r,0,21+r,INK if r%3 else TILE)
    for s in (-1,1):
        for j in (-1,1):
            x,z=21+17*s,21+17*j
            B(x-2,0,z-2,x+2,0,z+2,RIB)
            B(x,2,z,x,20,z,TILE)
            for y in (3,11,19):
                B(x-1,y,z,x+1,y,z,INK)
                P(x,y,z,'sculk')
        for k in (16,26):
            B(1,2,k,1,6,k,INK)
            P(1,5,k,SEA)
    B(1,7,15,1,7,27,RIB)
    B(1,6,16,1,6,26,INK)
    B(0,1,21,10,1,21,'cracked_deepslate_tiles')
    # Close the downhill edge with a retaining wall, with actual floor probes
    # at its corners, at the entrance and across the inner foundation.
    for i in range(43):
        for x,z in ((i,0),(i,42),(0,i),(42,i)):
            m.mark(x,-1,z,'fill/0/minecraft:deepslate_bricks')
    for x in (1,11,21,31,41):
        for z in (1,11,21,31,41):
            m.foot(x,-1,z,'deepslate_tiles')
    B(1,2,18,2,4,24,'air')
    # Two sentries on the exterior circuit, leaving the inner landmark and barrel pairs intact.
    m.guard(34,2,20,'confluence:short_bones')
    m.guard(9,2,34,'confluence:short_bones')

def relics(m,key):
    B,P=m.box,m.put
    if key=='broken_wither':
        B(-1,0,-2,5,0,-1,TILE)
        for x in (-1,5):
            B(x,0,-1,x,3,-1,FRAME)
            P(x,4,-1,SEA)
            m.foot(x,-1,-1)
    if key=='amethyst_altar':
        for x,z in ((2,2),(17,2),(2,17),(17,17)):
            B(x,0,z,x,4,z,TILE)
            P(x,3,z,'amethyst_block')
            P(x,5,z,'end_rod')
            m.foot(x,-1,z,RUBBLE)
        for x in (7,13):
            B(x,0,19,x,5,19,FRAME)
            B(x,4,18,x,4,20,'amethyst_block')
            P(x,6,19,LAMP)
        B(6,6,19,14,6,19,TILE)
        B(8,0,17,12,0,21,'polished_andesite')
        B(8,1,18,12,4,21,'air')
    if key=='dinosaur':
        # A raised survey scaffold follows only the outside of the dig. Leave the bones in situ.
        for z in (8,20,31):
            for x in (-4,0):
                B(x,0,z,x,6,z,'stripped_spruce_log')
                m.foot(x,-1,z,RUBBLE)
                P(x,7,z,'lantern')
            B(-4,5,z,0,5,z,STEEL)
        B(-4,0,7,-1,0,35,RUBBLE)
        B(-3,1,7,-1,4,35,'air')
        B(-4,5,7,-1,5,32,'spruce_planks')
        B(-4,6,7,-1,9,32,'air')
        B(-4,6,7,-4,6,32,'spruce_planks')
        for z in (8,20,31):P(-4,7,z,'lantern')
        for z in (9,30):m.ladder(-2,1,z,5)
        for z in (13,25):
            B(-4,5,z,-4,9,z,FRAME)
            B(-4,9,z,5,9,z,STRIPE)
            B(5,7,z,5,8,z,'chain')
            P(5,6,z,LAMP)
    if key=='knuckle_trap':
        # Keep the old trap, including its triggers. A broken survey camp warns approaching visitors.
        B(10,0,19,14,0,24,RUBBLE)
        B(10,1,21,14,4,24,'air')
        B(10,1,22,10,6,22,FRAME)
        B(10,6,22,13,6,22,STRIPE)
        B(13,4,22,13,5,22,'chain')
        P(13,3,22,LAMP)
        B(14,1,21,14,1,22,RUST)
        P(14,2,22,'cobweb')

def conservation(only=None):
    for key in ['ae_lab','apron_1','broken_wither','amethyst_altar','amethyst_geode',
                'deep_dark_temple','dinosaur','knuckle_trap','sulfide_huts']:
        if only is not None and key not in only:continue
        name=key if key in ('ae_lab','apron_1','broken_wither') else 'deep_realm_1/'+key
        cfg=DATA/f'worldgen/structure/{name}.json'
        doc=json.loads(cfg.read_text(encoding='utf8'))
        m,size=load(DATA/f'structures/{name}.nbt')
        required={p:t for p,t in m.nbt.items() if str(t.get('id',''))!='minecraft:structure_block'}
        if key=='ae_lab':lab(m)
        elif key=='apron_1':acid_platform(m)
        elif key=='amethyst_geode':geode(m)
        elif key=='deep_dark_temple':catacomb(m)
        elif key=='sulfide_huts':coast(m)
        else:relics(m,key)
        m.clear_lids()
        for p,tag in required.items():
            if m.nbt.get(p)!=tag:raise ValueError(('reserved block entity',name,p))
        v='relics/ii/legacy/'+key
        offset,size=m.export(DATA/f'structures/{v}.nbt')
        ref=[size[0]//2-offset[0],{'sulfide_huts':1,'apron_1':5}.get(key,0),size[2]//2-offset[2]]
        doc['deck']=[a+b for a,b in zip(ref,offset)]
        doc['templates']=['sdbf:'+v]
        doc.pop('buffers',None)
        doc.pop('ties',None)
        if key=='apron_1':doc['site']='deep_apron'
        if key=='deep_dark_temple':doc['site']='deep_temple'
        ties=anchors(m,doc['site'],ref)
        if ties:doc['ties']=ties
        if key=='deep_dark_temple':
            # Delta pools can replace the library floor after the temple has been placed.
            doc['biomes']=[b for b in doc['biomes'] if b!='regions_unexplored:ancient_delta']
        write(cfg,doc)
