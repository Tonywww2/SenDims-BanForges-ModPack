"""Walkable, weatherproof Jigsaw connections. +Z is the direction of travel."""
from blocks import Model,span,STEEL,TILE,GLASS,WOOD,RUST,LAMP

# structural masonry, walking surface, trim, guide, light, windows
MATERIALS={
    'well':('deepslate_bricks','stone_bricks',RUST,'calcite','sea_lantern','light_blue_stained_glass'),
    'port':('smooth_stone','polished_andesite','ad_astra:moon_deepslate','ad_astra:desh_plating',LAMP,'gray_stained_glass'),
    'tide':('dark_oak_planks',WOOD,'deepslate_tiles','stripped_spruce_log',LAMP,'light_blue_stained_glass'),
    'rain':('deepslate_tiles','gray_concrete',STEEL,'yellow_terracotta',LAMP,'green_stained_glass'),
    'wax':('mud_bricks','smooth_sandstone','orange_terracotta','yellow_terracotta',LAMP,'orange_stained_glass'),
    'ring':(STEEL,'polished_deepslate','light_gray_concrete','blue_terracotta','sea_lantern',GLASS),
    'dock':('polished_deepslate','spruce_planks','red_terracotta','light_blue_terracotta','sea_lantern','blue_stained_glass')
}


def corridor(site,variant):
    m=Model()
    base,floor,beam,line,light,glass=MATERIALS[site]
    for z in range(-3,4):
        strong=abs(z)==3 or (variant and z==0)
        for x in range(-4,5):
            u=abs(x)
            m.put(x,-1,z,base if u in (3,4) else beam)
            m.put(x,0,z,beam if u==4 else (line if u==3 else floor))
            if u==4:
                m.box(x,1,z,x,5,z,base if strong else glass)
                if not strong:m.put(x,1,z,beam)
                m.put(x,6,z,beam)
            else:
                m.put(x,6,z,beam if strong else (glass if u<=1 else base))
            if u==3 and strong:
                m.box(x,1,z,x,5,z,beam)
                m.put(x,3,z,light if not z else line)
            if u==2 and strong:m.put(x,5,z,line)
        if not z:m.put(0,6,z,light)
    if site=='tide':
        for x in range(-4,5):
            m.box(x,7+(4-abs(x))//2,-3,x,7+(4-abs(x))//2,3,'deepslate_tiles')
    return m


def elbow(site,side):
    """The arena is centered between two room axes. Join the 15-block offset inside its nine-block gap."""
    m=Model()
    base,floor,beam,line,light,glass=MATERIALS[site]
    # Origin is the centre of the entrance row on the small-room side.
    for a in range(-4,20):
        x=a*side
        for z in range(9):
            if z==0 or z==8 or a in (-4,19):
                rib=a in (-4,19,-3,3,7,12,18)
                m.box(x,1,z,x,5,z,beam if rib else glass)
                m.put(x,1,z,base)
            m.put(x,-1,z,base)
            m.put(x,0,z,floor if 1<=z<=7 else beam)
            if z==4 and 0<=a<=15 or a==0 and z<4 or a==15 and z>4:
                m.put(x,0,z,light if a in (0,15) and z==4 else line)
            m.put(x,6,z,beam if a%5==0 else base if z in (0,8) else glass)
    return m


def landing(site):
    m=Model()
    base,floor,beam,line,light,glass=MATERIALS[site]
    for z in range(-3,4):
        for x in range(-4,5):
            m.put(x,-1,z,base)
            m.put(x,0,z,beam if abs(x)==4 else line if abs(x)==3 else floor)
        for side in (-1,1):
            x=side*4
            m.put(x,1,z,beam if z!=3 else light)
            if abs(z)==3:
                m.box(x,2,z,x,5,z,base)
            if z==-3:
                m.put(x,4,z,light)
            elif z==3:
                # The outer two ties also meet the porch at Y6, one in from the posts.
                m.box(x,6,-2,x,6,3,beam)
                m.put(side*3,6,z,line)
    m.box(-4,6,-3,4,6,-3,beam)
    return m


def stair(site,variant):
    """A 4-wide switchback, eight rises per flight with a full landing. Never a ladder."""
    m=Model()
    base,floor,beam,line,light,glass=MATERIALS[site]
    blocks={'well':'stone_brick_stairs','port':'smooth_quartz_stairs','tide':'spruce_stairs',
            'rain':'deepslate_tile_stairs','wax':'sandstone_stairs','ring':'polished_deepslate_stairs',
            'dock':'spruce_stairs'}
    sign=1 if variant==0 else -1
    B=m.box
    P=m.put
    for y in (0,16):
        B(-11,y-1,-11,11,y-1,11,base)
        B(-11,y,-11,11,y,11,floor)
        for s in (-1,1):
            for cross in (True,False):
                for t in span(-11,11):
                    x,z=(s*11,t) if cross else (t,s*11)
                    post=abs(t) in (11,9,4,3)
                    B(x,y+1,z,x,y+11,z,base if post else glass)
                    B(x,y+1,z,x,y+1,z,beam)
                    P(x,y+9,z,line)
                    if abs(t)==3:
                        P(x,y+4,z,light)
                        P(x,y+10,z,light)
        # Four clear blocks above the Y8 landing, also under the cross-beams.
        ceiling=13 if y==0 else y+11
        m.edge(-10,ceiling,-10,10,ceiling,10,beam)
        for t in (-9,-3,3,9):
            B(-10,ceiling+1,t,10,ceiling+1,t,beam)
            B(t,ceiling,-10,t,ceiling,10,beam)
        for x in (-9,9):
            for z in (-9,9):
                B(x,y+1,z,x,ceiling,z,beam)
                P(x,y+4,z,light)
        for z in (5,6,7):
            B(-7,y,z,7,y,z,line if z==5 else floor)
    m.edge(-11,12,-11,11,16,11,beam)
    B(-11,28,-11,11,28,11,base)
    B(-4,28,-4,4,28,4,glass)
    # Treads at |X|=3..6 leave three lanes both in the middle and outside each rail.
    # Cut only the well itself. The upper rails keep their floor and backing.
    for k in range(3,7):
        for z in range(-7,4):
            for y in range(13,17):
                m.blocks.pop((k*sign,y,z),None)
    B(-8,8,-8,8,8,-5,floor)
    B(-8,7,-8,8,7,-5,beam)
    B(-8,9,-8,8,9,-8,base)
    # Project the inner parapet by one block, leaving Z=-7..-5 usable end to end.
    B(-2,7,-4,2,9,-4,beam)
    B(-2,10,-4,2,10,-4,glass)
    for x in (-8,8):
        B(x,0,-8,x,16,-8,beam)
        P(x,11,-8,light)
        B(x,9,-7,x,9,-5,base)
    for i in range(8):
        for side in (-1,1):
            z,y,f=(3-i,1+i,'north') if side==-1 else (-4+i,9+i,'south')
            for k in range(3,7):
                x=k*side*sign
                P(x,y-1,z,base)
                P(x,y,z,blocks[site],facing=f,shape='straight',half='bottom')
            for k in (2,7):
                x=side*sign*k
                B(x,y-1,z,x,y+1,z,beam)
                P(x,y+1,z,light if i in (1,6) else line)
    # Rails follow the upper opening, leaving the topmost tread accessible.
    for k in (2,7):
        B(k*sign,17,-8,k*sign,17,3,beam)
    B(2*sign,17,-8,7*sign,17,-8,line)
    for side in (-1,1):
        for z in (-2,2):
            B(2*side,23,z,2*side,27,z,'chain',axis='y')
            P(2*side,22,z,light)
            B(side,11,z,side,14,z,'chain',axis='y')
            P(side,10,z,light)
    return m
