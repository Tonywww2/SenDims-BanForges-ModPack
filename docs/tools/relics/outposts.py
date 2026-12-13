from industry import *

def ring(plant):
    m=Model()
    B,P=m.box,m.put
    name='reactor' if plant else 'ring_port'
    trim='yellow_concrete' if plant else 'orange_concrete'
    levels=[0,11,22]
    for idx,y in enumerate(levels):
        sign=1 if idx!=1 else -1
        m.disk(0,y,0,10,STEEL)
        m.disk(0,y,0,9,TILE)
        m.disk(0,y,0,8,trim,7)
        B(-5,y,-3,5,y,3,HOUSING)
        for j in [-1,1]:
            for x in [-4,4]:
                if idx<2:B(x,y,j*4,x,levels[idx+1],j*4,FRAME)
                P(x,y+1,j*4,SEA)
        if plant:
            m.disk(0,y+1,0,4,FRAME)
            for y2 in span(y+2,y+9):
                m.disk(0,y2,0,3,GLASS if y2%4 else STEEL,2)
            B(0,y+2,0,0,y+9,0,'cyan_stained_glass')
            for dx,dz in POINTS:P(dx*2,y+1,dz*2,'nuclearcraft:fission_reactor_casing')
            for side in [-1,1]:
                x=side*17
                B(side*7,y,-2,x,y,2,STEEL)
                m.platform(x,y,0,6,9,trim,False)
                if idx==1:
                    m.cabin(x,y,0,5,7,trim)
                    m.bench(x,y+1,-4)
                    m.loot(x+2,y+1,5,name)
                else:
                    m.tank(x,y+1,0,4,8,trim,'blue_ice' if not idx else 'light_gray_stained_glass')
                    B(side*3,y+4,0,x,y+4,0,PIPE,axis='x')
                    for z in [-6,6]:
                        B(x-4,y+1,z,x+4,y+2,z,STEEL)
                        P(x,y+1,z,'nuclearcraft:turbine_casing')
            if idx!=1:m.guard(16,y+1,7,CRAWLER)
        else:
            x=sign*21
            B(sign*6,y,-3,x,y,3,STEEL)
            m.disk(x,y,0,11,DARK)
            m.disk(x,y,0,10,trim,9)
            for j in [-1,1]:
                B(x+j*9,y,j*5,x+j*9,y+4,j*5,STEEL)
                P(x+j*9,y+5,j*5,SEA)
            if idx==1:shuttle(m,x,y,0,trim,True)
            m.cabin(0,y,0,5,5,trim)
            B(sign*5,y+1,-1,sign*5,y+3,1,'air')
            m.bench(0,y+1,-3)
            m.loot(-3*sign,y+1,3,name)
            m.guard(3*sign,y+1,-2,CRAWLER)
    m.ladder(0,1,-8,levels[-1])

    return m

def data_hall():
    m=Model()
    B,P=m.box,m.put
    m.platform(0,0,0,22,16,BLUE)
    m.cabin(0,0,0,19,13,BLUE,WOOD,h=8)
    for x in [-15,-10,-5,5,10,15]:
        for z in [-6,4]:
            # Empty racks: no drives or functional ME infrastructure remains.
            B(x,1,z-2,x,1,z+2,RUST)
            B(x,5,z-2,x,5,z+2,STEEL)
            for j in [-2,2]:B(x,2,z+j,x,4,z+j,FRAME)
            B(x,3,z-1,x,3,z+1,'iron_trapdoor',half='top')
            B(x,6,z-2,x,6,z+2,'chain',axis='z')
            if x*z%4==0:P(x,2,z,'cobweb')
        m.foot(x,-1,0,BEAM)
    for x in [-12,12]:
        B(x,1,10,x+4,1,10,WOOD)
        P(x+1,2,10,'flower_pot')
        m.loot(x+2,1,9,'data')
        m.guard(x-1,1,4,'stray')
    return m

def outpost(kind):
    m=Model()
    B,P=m.box,m.put
    if kind=='hive':
        for x,z in [(0,0),(10,0),(-5,-9),(-5,9)]:
            for y in range(7):
                r=5 if y in (0,5) else 4
                m.disk(x,y,z,r,'the_bumblezone:porous_honeycomb_block' if y in (0,5) else 'yellow_stained_glass',0 if y in (0,5,6) else 3)
            for side in [-1,1]:
                B(x-1,1,z,x+1,3,z+4*side,'air')
                B(x,1,z-1,x+4*side,3,z+1,'air')
                P(x+2*side,1,z+2,'honeycomb_block')
            P(x,5,z,LAMP)
            m.foot(x,-1,z)
        B(-6,0,-9,-2,0,9,'honeycomb_block')
        B(-5,1,-6,-2,3,6,'air')
        B(0,0,-1,10,0,1,STEEL)
        m.loot(-4,1,9,kind)
        m.loot(-4,1,-9,kind)
        m.guard(10,1,0,'the_bumblezone:honey_slime')
        m.guard(-5,1,7,'the_bumblezone:rootmin')
        return m
    if kind in ['echo','parallax']:
        inside=kind=='parallax'
        for i in range(3 if inside else 2):
            zz=(i-1)*9
            r=10 if i==1 else 7
            for x in span(-r,r):
                for y in span(-r,r):
                    if (r-1)**2<=x*x+y*y<=(r+.45)**2:
                        B(x,y+r,zz-1,x,y+r,zz+1,'purpur_block' if not inside else 'blackstone')
                        if (x+y)%4==0:P(x,y+r,zz+1,'purple_stained_glass')
            for s in [-1,1]:
                B(s*r,0,zz,s*r,r,zz,'end_stone_bricks')
                m.foot(s*r,-1,zz,'end_stone_bricks')
        B(-3,0,-16,3,0,16,'end_stone_bricks')
        for x in [-3,3]:
            B(x,0,-15,x,0,15,'purpur_pillar',axis='z')
            for z in [-14,0,14]:
                m.foot(x,-1,z)
                P(x,1,z,'end_rod')
        m.loot(2,1,13,kind)
        m.guard(-1,1,8,'endermite')
        m.guard(2,1,-6,'enderman' if inside else 'endermite')
        if inside:m.guard(-2,1,-14,'endermite')
        return m
    if kind=='kiln':
        m.platform(0,0,0,15,11,RED)
        B(-15,0,-11,15,0,11,'polished_blackstone_bricks')
        for x in [-10,0,10]:
            for z in [-8,8]:m.foot(x,-1,z,'basalt')
            for y in range(1,14):
                m.disk(x,y,-4,4 if y<6 else 2,'nether_bricks' if y%3 else 'polished_basalt',1)
            B(x-1,1,-2,x+1,3,1,'air')
            B(x-1,1,-2,x+1,1,-2,'magma_block')
            P(x,1,2,'blast_furnace')
            m.guard(x,1,5,'magma_cube' if x else 'blaze')
        m.loot(12,1,7,kind)
        return m
    trim={'mist':'yellow_terracotta','mirror':'orange_terracotta','winch':STRIPE}[kind]
    m.platform(0,0,0,16,11,trim)
    m.cabin(-8,0,0,6,9,trim)
    m.bench(-8,1,-6)
    m.loot(-12,1,6,kind)
    if kind=='mist':
        for z in [-6,6]:
            m.tank(8,1,z,3,12,trim,'yellow_stained_glass')
            m.disk(8,14,z,4,STEEL,3)
        B(8,9,-6,8,9,6,PIPE,axis='z')
        P(8,1,1,'enderio:fluid_tank')
    if kind=='mirror':
        for x in [3,9,15]:
            for z in [-7,0,7]:
                B(x,1,z,x,4,z,PIPE)
                for i in range(-2,3):B(x+i,5+i,z-2,x+i,5+i,z+2,'blue_stained_glass')
        m.dish(-8,7,0)
    if kind=='winch':
        for side in [-1,1]:
            B(7,1,side*4,7,13,side*4,STEEL)
            B(7,14,side*4,19,14,side*4,RUST)
            B(19,-4,side*4,19,14,side*4,'chain')
            B(18,-5,side*4,20,-5,side*4,STRIPE)
        B(7,12,-4,7,12,4,FRAME,axis='z')
        B(1,1,-7,1,1,7,'rail',shape='north_south')
        B(9,1,-3,13,1,3,'ad_astra:moon_stone')
        P(10,2,1,'stonecutter')
    m.guard(-6,1,3,CRAWLER if kind=='winch' else 'blaze')
    m.guard(6,1,-2,CRAWLER if kind=='winch' else 'magma_cube')
    return m

