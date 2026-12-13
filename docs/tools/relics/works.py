"""Working spaces reclaimed by local creatures. Leave clear traverses through the machinery."""
from craft import *
from industry import LUNAR,RAPTOR,CRAWLER,RED,CYAN

def mine(m,variant):
    B,P=m.box,m.put
    # A split-level marshalling yard replaces the little square in the middle.
    erase(m,-10,0,-9,10,12,9)
    B(-10,0,-9,10,0,9,TILE)
    B(-10,1,-9,10,10,9,'air')
    for i in (-1,1):
        for z in (-8,-4,4,8):
            B(9*i,1,z,9*i,10,z,'dark_oak_log')
            B(9*i,1,z,9*i,2,z,RUST)
            P(9*i,6,z,LAMP)
            m.foot(i*9,-1,z)
        for x in (-8,0,8):m.foot(x,-1,8*i)
        B(-9,10,i*8,9,10,i*8,'dark_oak_log',axis='x')
        B(i*9,10,-8,i*9,10,8,'dark_oak_log',axis='z')
        B(-9,0,i*3,9,0,i*3,RUST)
        B(i*3,0,-9,i*3,0,9,RUST)
        for x in (i*10,i*7):
            P(x,1,0,'rail',shape='east_west')
        for x in range(11,39,4):
            P(i*x,0,1,STRIPE)
            if x%8==3:P(i*x,0,-1,SEA)
        for x,z in ((32*i,0),(0,23*i)):
            P(x+1,0,z,STRIPE)
        # End portals sit on bedrock shelves or splay into a natural cave.
        for x,z,dx,dz in [(39*i,0,0,1),(0,26*i,1,0)]:
            for j in (-1,1):
                u,v=x+j*2*dx,z+j*2*dz
                B(u,1,v,u,5,v,FRAME)
                P(u,3,v,LAMP)
                m.foot(u,-1,v)
            B(x-2*dx,5,z-2*dz,x+2*dx,5,z+2*dz,RUST)
    for z in (-7,7):
        gantry(m,-9,5,z,9,z,BRASS,2)
        for j in (-1,1):
            B(j*6,6,z,j*6,10,z,'chain')
    gantry(m,-8,5,-7,-8,7,BRASS,2)
    flight(m,7,0,0,5,'south',STEEL)
    m.ladder(3,1,-7,5)
    B(-7,10,-3,7,10,-3,STEEL)
    B(-3,7,-3,-3,9,-3,'chain')
    B(-4,6,-4,-2,6,-2,RUST)
    B(-4,7,-4,-4,7,-2,STRIPE)
    B(5,1,-6,8,1,-5,'spruce_planks')
    P(6,2,-5,'grindstone',face='floor')
    m.guard(-4,1,2,'zombie')
    m.guard(5,6,-7,'skeleton')
    if variant:
        B(-9,1,-2,-7,2,1,'tuff')
        B(-8,3,0,-8,4,0,'cobweb')
        P(-7,2,2,'gravel')
        B(15,1,-16,17,2,-15,RUBBLE)
    else:
        P(-9,1,-2,'crafting_table')
        B(10,1,17,13,2,17,'dark_oak_log',axis='x')
    lift_cache(m,(-26,1,-13),(-7,6,-7))
    return m

def greenhouse(m):
    B,P=m.box,m.put
    # A clerestory spans every growth bed. The two side walks stay clear of all sixty buds.
    B(-14,6,-18,14,10,18,'air')
    for x in range(-14,15):
        y=8+min(6,(15-abs(x))//2)
        B(x,7,-18,x,y-1,-18,PANEL)
        B(x,7,18,x,y-1,18,PANEL)
        B(x,y,-18,x,y,18,SKY if abs(x)%5 else WHITE)
        for z in (-18,-13,-5,5,13,18):
            B(x,y,z,x,y+1,z,STEEL if abs(z)==18 else WHITE)
        for z in (-18,18):P(x,6,z,'light_blue_concrete')
    for s in (-1,1):
        B(s*14,6,-18,s*14,8,18,STEEL)
        for z in (-13,-5,5,13):
            B(s*14,1,z,s*14,8,z,WHITE)
            B(s*14,5,z,s*11,5,z,STEEL)
            P(s*14,4,z,SEA)
        B(s*13,5,-16,s*9,5,16,FLOOR)
        B(s*9,6,-13,s*9,6,13,GLASS)
        for z in (-11,-3,3,11):P(s*9,6,z,LAMP)
        m.foot(s*13,-1,13)
        m.foot(s*13,-1,-13)
    B(-12,5,-16,12,5,-13,WHITE)
    B(-8,6,-13,8,6,-13,GLASS)
    B(-13,5,13,-6,5,16,FLOOR)
    B(7,5,13,13,5,16,FLOOR)
    lift_cache(m,(-7,1,15),(-11,6,-7))
    # Keep the second sample locker above the wet floor. Its front is visible past the beds.
    lift_cache(m,(7,1,-15),(7,3,-15))
    B(6,1,-16,8,2,-15,STEEL)
    P(6,2,-15,'light_blue_concrete')
    P(8,2,-15,'light_blue_concrete')
    B(6,1,-14,8,1,-14,'polished_andesite_stairs',facing='north')
    P(6,3,-16,'flower_pot')
    P(8,3,-16,SEA)
    # Free the former cache bay for the foot of the stair.
    B(-9,1,14,-4,3,16,'air')
    flight(m,-5,0,15,5,'west',STEEL)
    m.ladder(12,1,-14,5)
    B(6,11,-7,10,15,-2,'air')
    B(8,9,-8,8,10,-8,'chain')
    P(8,8,-8,RUST)
    P(8,11,-8,STEEL)
    B(-8,10,7,-8,11,7,'chain')
    P(-8,9,7,LAMP)
    P(-8,12,7,STEEL)
    B(-6,7,2,-3,8,5,'air')
    for i in (-1,1):
        B(i*3,0,-12,i*3,0,12,'light_blue_terracotta')
        for j in (-10,0,10):P(i*3,0,j,LAMP)
    m.guard(11,6,-3,'skeleton')
    m.sampling_desk(7,2,15,'north')
    return m

def extraction(m,kind):
    B,P=m.box,m.put
    tint={'acid':'lime_terracotta','oil':'orange_terracotta','brine':'light_blue_terracotta'}[kind]
    # Trussed transfer deck, a second means of escape, low pipe saddles and a loading hook.
    for i in (-1,1):
        for z in (-11,12):
            u=i*16
            B(u,0,z,u,7,z,FRAME)
            P(u,6,z,SEA)
            m.foot(u,-1,z,PIPE)
    gantry(m,-16,8,-11,16,-11,tint,2)
    gantry(m,16,8,-11,16,12,tint,2)
    gantry(m,-16,8,12,16,12,tint,2)
    for z in (-11,12):
        B(14,9,z-1,17,9,z+1,'air')
        for j in (-1,1):
            rib(m,(16*j,3,z),(9*j,7,z),RUST)
        B(-16,7,z,16,7,z,STEEL)
    m.ladder(17,1,6,8)
    m.ladder(-15,1,-10,8)
    B(-15,9,-10,-15,11,-10,'air')
    for y in (5,11,17):
        for s in (-1,1):P(8+s*(4-y//6),y,4-y//6,tint)
    for k in range(4):
        a,b=4-k,3-k
        for j in (-1,1):
            rib(m,(8+j*a,6*k,-a),(8+j*b,min(21,6*k+5),b),RUST)
    B(-1,8,10,2,8,20,STEEL)
    B(-1,9,15,-1,14,15,FRAME)
    B(-1,14,11,-1,14,24,tint)
    B(-1,4,24,-1,13,24,'chain')
    B(-2,3,23,0,4,25,RUST)
    B(-2,4,24,0,4,24,tint)
    rib(m,(-1,10,15),(-1,14,21),FRAME)
    # Ramp and berth face away from the intake. A hull ladder reaches above the acid.
    if kind=='acid':
        B(-10,-2,14,9,-2,18,STEEL)
        for j in (-9,-4,4,8):
            m.foot(j,-3,17,PIPE)
            P(j,-1,17,LAMP)
        B(-2,-1,15,2,-1,15,'polished_andesite_stairs',facing='north')
        B(-2,0,14,2,0,14,'polished_andesite_stairs',facing='north')
        B(-2,1,14,2,2,14,'air')
        B(8,-4,0,8,-1,0,'lime_stained_glass')
        for s in (-1,1):
            # Service lines wrap around the outside of the open lower combat deck.
            B(17*s,1,-8,17*s,2,3,PIPE,axis='z')
            B(17*s,2,3,17*s,6,3,PIPE)
            B(17*s,6,3,16*s,6,3,PIPE,axis='x')
            B(16*s,6,3,16*s,7,3,STEEL)
            for z in (-7,-2,2):
                B(17*s,1,z,17*s,2,z,RUST)
                B(16*s,0,z,14*s,0,z,STRIPE)
            B(s*8,1,9,s*11,2,11,RUST)
            B(s*9,1,9,s*9,2,11,tint)
            P(s*10,3,10,PIPE)
        for u,v in POINTS:
            rib(m,(u*18,-1,v*13),(u*14,-4,v*10),RUST)
        m.guard(6,8+1,12,'skeleton')
    else:
        for j in (-8,8):
            B(j-3,0,-19,j+3,0,-14,FLOOR)
            B(j-1,1,-14,j+1,3,-14,'air')
            steps_to_ground(m,j,-20,'north',MOON if kind=='oil' else MARS,9)
        m.guard(10,9,-11,CRAWLER)
        if kind=='brine':
            B(-22,0,-9,-19,0,10,STEEL)
            for j in [-6,0,6]:
                B(-21,1,j,-21,6,j,'light_blue_stained_glass')
                B(-21,6,j,-17,6,j,PIPE,axis='x')
                P(-21,7,j,SEA)
        else:
            B(-21,0,-10,-19,0,10,STEEL)
            for j in [-7,-3,1,5]:
                B(-20,1,j,-20,3,j,'black_terracotta')
                B(-20,4,j,-20,4,j+2,PIPE,axis='z')
    lift_cache(m,(-14,1,-3),(14,9,-11))
    if kind=='acid':
        m.sampling_desk(-10,2,-9,drive=False)
        P(-9,2,-9,'lever',face='floor',facing='south',powered='false')
        P(-11,2,-9,'lime_carpet')
    return m


def sawmill(m):
    B,P=m.box,m.put
    # Salient cantilever and a return balcony over the old blade line.
    B(-16,5,-12,16,5,-9,'spruce_planks')
    for x in (-16,-8,0,8,16):
        B(x,1,-12,x,7,-12,'spruce_log')
        for j in (-1,1):
            rib(m,(x,3,-12),(x+3*j,5,-12),'stripped_spruce_log')
            rib(m,(x,7,-7-j*6),(x,10,-7),'dark_oak_log')
        P(x,4,-10,'lantern',hanging='true')
    for x in range(-15,16,3):
        B(x,6,-9,x+1,6,-9,'spruce_slab')
    B(-15,6,-13,15,9,-9,'air')
    for k in range(7):
        for s in (-1,1):
            z=-7+(6-k)*s
            B(-17,9+k//2,z,17,9+k//2,z,'dark_oak_stairs',facing='north' if s>0 else 'south')
    B(-17,13,-7,17,13,-7,'dark_oak_log',axis='x')
    # Clear the old low eave above the catwalk and restore high straps.
    B(-15,7,-13,15,8,-9,'air')
    for x in range(-14,16,7):
        B(x,9,-13,x,9,-2,'spruce_log',axis='z')
        P(x,8,-6,'lantern',hanging='true')
    flight(m,13,0,-4,5,'north','spruce_log',3,'spruce_stairs')
    m.ladder(-13,1,-11,5)
    lift_cache(m,(-10,1,-10),(-4,6,-11))
    for i in (-1,1):
        B(i*13,1,11,i*13,3,11,'spruce_log')
        B(i*13,4,11,i*13,4,11,'moss_block')
        B(i*5,0,13,i*11,0,17,'spruce_planks')
        steps_to_ground(m,8*i,18,'south','coarse_dirt',8)
        for j in range(3):
            x=i*(19+j*2)
            P(x,0,3+2*j,'spruce_log')
            m.foot(x,-1,3+2*j,'spruce_log')
            B(x,1,3+2*j,x,1+j%2,3+2*j,'spruce_log')
    B(-16,0,1,-24,0,4,'spruce_log',axis='x')
    for j in (1,4):B(-16,1,j,-24,1,j,'dark_oak_log',axis='x')
    for x in range(-23,-16,2):B(x,1,2,x,1,3,'spruce_log',axis='z')
    B(-15,1,-1,15,4,1,'air')
    m.guard(2,6,-11,'twilightforest:redcap')
    return m

def island_study(m,kind):
    B,P=m.box,m.put
    trim='lime_terracotta' if kind=='ecology' else 'cyan_terracotta'
    # Wing tips echo the underside of a Skyroot island. The central well is left open.
    for i,j in POINTS:
        rib(m,(0,7,9*j),(10*i,10,9*j),'aether:skyroot_log')
        B(i*10,7,j*9,i*10,10,j*9,'aether:skyroot_log')
        rib(m,(i*13,0,j*9),(i*5,-4,j*6),FRAME)
        P(i*5,-5,j*6,LAMP)
        B(i*9,8,j*6,i*9,10,j*6,trim)
        B(i*8,10,j*6,i*10,10,j*6,WHITE)
    for s in (-1,1):
        B(5*s,-5,-6,5*s,-5,6,'aether:skyroot_planks')
        B(6*s,1,-9,6*s,7,-9,FRAME)
        B(s*6,7,-9,s*12,7,-9,STEEL)
        if kind=='ecology':
            B(s*7,1,12,s*7,4,12,'aether:skyroot_log')
            B(s*7,4,12,s*7,4,16,'aether:skyroot_planks')
            for n in range(5):
                B(s*(7-n),5+n//2,12,s*(7-n),5+n//2,16,'lime_stained_glass')
            B(s*10,7,0,s*10,9,0,'aether:skyroot_log')
            m.disk(s*10,10,0,3,'green_stained_glass')
        else:
            B(s*5,-5,6,s*5,-5,12,STEEL)
            B(s*5,-4,11,s*5,-1,11,'chain')
            P(s*5,0,11,STEEL)
            B(s*5,0,11,s*5,0,10,STEEL)
            P(s*5,-6,11,LAMP)
    B(-6,-5,2,6,-5,5,'aether:skyroot_planks')
    B(-3,-4,2,3,-1,3,'air')
    for s in (-1,1):
        P(s*4,-4,4,trim)
        P(s*4,-3,4,'aether:holystone' if kind=='assay' else 'flower_pot')
    lift_cache(m,(11,1,-5),(2,-4,4))
    # Keep the original suspension points at the ends. The middle pylon carries the crossbar.
    return m

def empty_hall(m):
    B,P=m.box,m.put
    # Dismantling bay behind the rack hall. Empty cradles and floor outlines stand in for drives.
    B(-19,0,-14,19,0,-25,WOOD)
    for i in (-1,1):
        x=i*15
        for z in (-24,-17):
            B(x,1,z,x,10,z,BEAM)
            m.foot(x,-1,z,BEAM)
            B(x-2,0,z,x+2,0,z,BLUE)
            P(x,7,z,LAMP)
        B(x,10,-24,x,10,-15,BEAM)
        B(19*i,1,-22,19*i,2,-16,BEAM)
        B(i*5,1,-13,i*8,4,-13,'air')
        for j in (-17,-22):
            m.edge(i*4,0,j-1,i*11,0,j+1,BLUE)
            P(i*7,0,j,LAMP)
        for z in (-7,0,7):
            B(i*22,0,z,i*26,0,z,WOOD)
            m.foot(i*26,-1,z,BEAM)
            P(i*26,1,z,'integrateddynamics:menril_leaves',persistent='true')
        m.guard(i*12,1,-19,'drowned')
    B(-17,10,-21,17,10,-21,BEAM)
    B(-1,5,-21,-1,9,-21,'chain')
    B(-3,4,-21,1,4,-21,RUST)
    for x in (-3,1):P(x,3,-21,BLUE)
    B(-4,0,-13,4,0,-25,BLUE)
    B(-2,0,-13,2,0,-25,WOOD)
    B(-3,1,-12,3,6,-14,'air')
    for x in (-7,7):
        m.foot(x,-1,-25,BEAM)
        m.foot(x,-1,16,BEAM)
    # A return path on the abandoned cable tray, reached from both ends.
    B(-4,6,-10,4,6,-8,STEEL)
    B(-17,6,-11,17,6,-9,STEEL)
    B(-16,7,-10,16,9,-10,'air')
    for s in (-1,1):m.ladder(13*s,1,-10,6)
    lift_cache(m,(14,1,9),(6,7,-10))
    return m

def furnace(m):
    B,P=m.box,m.put
    # Five tall ribs hold the cinder gallery over the ash floor.
    B(-19,0,9,19,0,16,'polished_blackstone_bricks')
    for x in (-17,-10,0,10,17):
        B(x,1,15,x,10,15,'polished_basalt')
        m.foot(x,-1,15,'basalt')
        P(x,8,15,'shroomlight')
        for s in (-1,1):
            rib(m,(x,6,15),(x+3*s,9,15),'nether_bricks')
        if abs(x)==17:
            B(x,1,-9,x,9,-9,FRAME)
            m.foot(x,-1,-9)
            B(x,9,-10,x,9,14,'nether_bricks')
    B(-20,10,15,20,10,15,'nether_bricks')
    B(-18,0,-10,-15,0,12,'polished_blackstone_bricks')
    B(15,0,-10,18,0,12,'polished_blackstone_bricks')
    gantry(m,-17,7,8,17,8,RED)
    for s in (-1,1):
        gantry(m,16*s,7,-6,16*s,8,RED)
        B(14*s,7,-8,17*s,7,-2,'nether_bricks')
        m.ladder(16*s,1,-3,7)
        B(16*s,8,-3,16*s,11,-3,'air')
        B(16*s,8,7,16*s,10,9,'air')
    for x in (-10,0,10):
        B(x,8,0,x,8,6,'polished_basalt',axis='z')
        B(x,9,0,x,9,5,'orange_stained_glass')
        P(x,9,2,'shroomlight')
        P(x,9,4,'shroomlight')
    B(-14,0,12,14,0,12,RED)
    B(-13,1,10,13,5,13,'air')
    m.guard(-3,8,8,'blaze')
    lift_cache(m,(12,1,7),(16,8,-6))
    return m

def fieldwork(m,kind):
    B,P=m.box,m.put
    # Offer a tall destination and a recognisable horizon line on each body.
    if kind=='winch':
        # Central bedrock sockets, trussed outriggers in place of corner piles in vacuum.
        for a,b in POINTS:
            erase(m,15*a,-1,10*b,15*a,-1,10*b)
            rib(m,(a*15,-1,b*10),(a*5,-3,b*4),RUST)
            B(a*5,-3,b*4,a*5,-1,b*4,FRAME)
            m.foot(a*5,-4,b*4,FRAME)
        m.foot(0,-1,0,PIPE)
        B(16,-5,-5,22,-5,5,STEEL)
        B(17,-4,-2,21,-3,2,'ad_astra:moon_stone')
        m.ladder(17,-4,1,0)
        B(15,0,0,17,0,0,STRIPE)
        m.ladder(7,1,-5,14)
        B(6,14,-6,10,14,5,RUST)
        B(7,14,-5,7,14,-5,'ladder',facing='north')
        B(6,14,-1,20,14,1,STRIPE)
        B(17,14,-4,20,14,4,STEEL)
        B(7,15,-5,7,17,-5,'air')
        lift_cache(m,(-12,1,6),(19,15,0))
        m.guard(10,15,0,CRAWLER)
    elif kind=='mist':
        # Condenser collars and a grated walkway through the mist.
        for z in (-6,6):
            for i in range(3):
                m.disk(8,15+i,z,5+i,'yellow_stained_glass' if i==1 else STEEL,4+i)
            for s in (-1,1):
                rib(m,(8+s*3,13,z),(8+s*7,17,z),STRIPE)
        gantry(m,-8,8,0,18,0,STRIPE,1)
        B(15,0,-3,19,0,3,STEEL)
        B(15,8,-3,19,8,3,STEEL)
        m.ladder(17,1,-1,8)
        m.foot(17,-1,2)
        B(-8,7,0,-8,9,0,'air')
        m.ladder(-8,1,0,8)
        lift_cache(m,(-12,1,6),(16,9,-2))
        B(7,9,-1,9,12,1,'air')
    else:
        # A long gnomon, staggered mirrors and the elevated calibration desk.
        u,v=-9,-1
        B(u-3,7,v-3,u+3,18,v+3,'air')
        B(u,7,v,u,24,v,FRAME)
        for k in (12,18,24):
            B(u-3,k,v,u+3,k,v,BRASS)
            P(u,k+1,v,'yellow_stained_glass')
        B(u-4,12,v-4,u+4,12,v+4,STEEL)
        m.ladder(-8,1,3,12)
        B(-8,13,3,-8,15,3,'air')
        for i in (-1,1):
            rib(m,(u+4*i,7,1),(u,20,1),RUST)
        lift_cache(m,(-12,1,6),(u-3,13,v))
        m.guard(11,1,4,'magma_cube')
        for x in (3,9,15):
            for z in (-7,0,7):B(x-2,1,z+2,x+2,1,z+2,STRIPE)
    if kind!='winch':
        # Ground-bound guardians on unbroken floors, not in a tank or a mirror socket.
        m.guard(6,1,-2,'magma_cube')
        m.guard(-6,1,3,'blaze')
        for x,z in ((6,-2),(-6,3)):
            P(x,0,z,FLOOR)
            B(x,2,z,x,3,z,'air')
        B(-12,1,9,-10,4,9,'air')
        B(-13,0,11,-7,0,14,STEEL)
        steps_to_ground(m,-10,15,'south','ad_astra:venus_stone' if kind=='mist' else 'ad_astra:mercury_stone',7)
        # Vanilla delta edges can replace a whole exposed deck from an adjacent chunk.
        # Lay a refractory tread under the public walk, retaining the coloured machinery.
        for (x,y,z),(mat,_) in list(m.blocks.items()):
            if y!=0 or mat in ('structure_block','air','ladder'):continue
            if block(m,x,1,z) in ('air','structure_block','ladder'):
                P(x,0,z,'nether_bricks')
        for x in (-13,-5,3,11):
            if block(m,x,1,8)=='air':
                P(x,0,8,STEEL)
                P(x,1,8,LAMP)
    return m
