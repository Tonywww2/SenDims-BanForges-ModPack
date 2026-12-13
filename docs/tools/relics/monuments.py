"""Large sites. Local deck offsets are retained across horizontal tile boundaries."""
from industry import *
from outposts import ring,data_hall
from sanctuaries import shrine

def bridge(m,x,z,X,Z,y,trim,ground=False):
    # Three-wide clear lane, warning edges and spaced truss piers.
    assert x==X or z==Z
    along=x==X
    for k in span(z if along else x,Z if along else X):
        a,b=(x,k) if along else (k,z)
        for i in range(-3,4):
            u,v=(a+i,b) if along else (a,b+i)
            m.put(u,y,v,FLOOR if abs(i)<3 else trim)
            if abs(i)==3:
                m.put(u,y+1,v,STEEL)
                if k%12==0:
                    m.box(u,y+1,v,u,y+3,v,FRAME)
                    m.put(u,y+4,v,SEA)
                    if ground:m.foot(u,y-1,v)
                if not ground:m.put(u,y-1-min(k%12,12-k%12),v,STEEL)

def concourse(m,x,z,w,trim,kind):
    B,P=m.box,m.put
    m.platform(x,0,z,w,16,trim)
    m.cabin(x,0,z,w-2,14,trim,h=9)
    for side in [-1,1]:
        B(x+side*(w-2),1,z-2,x+side*(w-2),4,z+2,'air')
        for i in range(6,w-6,9):
            u=x+i*side
            for j in [-1,1]:
                B(u,1,z+j*9,u+4*side,1,z+j*9,'spruce_stairs',facing='south' if j>0 else 'north')
                B(u,1,z+j*11,u,8,z+j*11,STEEL)
                m.foot(u,-1,z+j*11)
                P(u,5,z+j*11,SEA)
        m.bench(x+side*(w-6),1,z+4)
        m.guard(x+side*12,1,z+5,CRAWLER)
    m.loot(x+4,1,z-10,kind)

def airport(mars=False):
    m=port(mars)
    B,P=m.box,m.put
    trim=RED if mars else 'blue_terracotta'
    kind='mars_port' if mars else 'moon_port'
    width=94 if mars else 116
    depth=72 if mars else 94
    core=43 if mars else 61
    # A raised transit link and approach plaza, facing the public terminal.
    bridge(m,0,38,0,depth,0,trim,True)
    concourse(m,0,depth-20,core-5,trim,kind)
    for s in [-1,1]:
        m.platform(38*s if not mars else 25*s,0,depth-5,15,5,trim)
        for k in range(3):
            x=(25 if mars else 38)*s+(k-1)*10
            B(x-3,1,depth-4,x+3,2,depth-1,STEEL)
            B(x-2,3,depth-4,x+2,3,depth-1,trim)
            P(x,2,depth-1,SEA)
        bridge(m,core*s,0,width*s,0,0,trim,True)
        # Industrial transfer sidings on both sides of the apron.
        x=(width-24)*s
        m.platform(x,0,0,24,43,trim)
        for u in range(x-20,x+21,10):
            for z in range(-40,41,10):m.foot(u,-1,z)
        for u in [x-19,x+19]:
            B(u,1,-41,u,1,41,'rail',shape='north_south')
        for z in [-34,-23,16,30]:
            for dx in [-12,-3,6]:
                if s<0 and z<0:continue
                B(x+dx,1,z,x+dx+6,3,z+4,trim if dx!=6 else RUST)
                for i in [1,5]:B(x+dx+i,1,z,x+dx+i,3,z+4,STEEL)
                B(x+dx,3,z+2,x+dx+6,3,z+2,DARK)
        for j in [-14,12]:
            B(x+j,1,15,x+j,15,15,FRAME)
            B(x+j,1,34,x+j,15,34,FRAME)
            B(x+j,15,15,x+j,15,34,STRIPE)
        B(x-16,14,26,x+16,15,26,STRIPE)
        B(x,6,26,x,13,26,'chain')
        P(x,5,26,STEEL)
        m.guard(x+9,1,5,RAPTOR if mars else LUNAR)
        if s<0:
            # Ribbed barrel-vault service hangar open to the north and south.
            for dx in range(-17,18):
                yy=11+(17-abs(dx))//3
                B(x+dx,yy,-40,x+dx,yy,-6,GLASS if dx%7 in (0,1) else STEEL)
                if abs(dx)==17:B(x+dx,1,-40,x+dx,yy,-6,HOUSING)
                for z in range(-40,-5,6):
                    P(x+dx,yy-1,z,trim)
                    if abs(dx)==16:B(x+dx,1,z,x+dx,yy-1,z,FRAME)
            shuttle(m,x,0,-24,trim,True)
            for dx in [-12,12]:
                m.bench(x+dx,1,-10)
                B(x+dx,1,-28,x+dx,2,-22,RUST)
                P(x+dx,3,-25,'anvil')
            m.loot(x+12,1,-35,kind)
    # Parallel lit runways with threshold stripes and a break in the centre line.
    for z in ([-58] if mars else [-57,-81]):
        m.platform(0,0,z,width,9,trim)
        for x in range(-width+4,width-3):
            for j in [-7,7]:
                P(x,0,z+j,SEA if x%9==0 else 'white_concrete')
                if x%12==0:m.foot(x,-1,z+j)
            if x%10<6:P(x,0,z,'white_concrete')
            if abs(x)>width-22 and x%4<2:B(x,0,z-5,x,0,z+5,STRIPE)
    for x in [-core+18,0,core-18]:
        bridge(m,x,-38,x,(-47 if mars else -71),0,trim,True)
        for z in range(-45,-37):B(x-2,0,z,x+2,0,z,DARK)
    return m

def dockyard(plant):
    m=ring(plant)
    B,P=m.box,m.put
    trim='yellow_concrete' if plant else 'orange_concrete'
    step=11
    name='reactor' if plant else 'ring_port'
    top=6*step
    # Central lift spine. Upper industrial decks face across the central void.
    for i in [-1,1]:
        B(i*8,1,0,i*8,top,0,FRAME)
        for y in range(0,top,4):
            P(i*8,y+2,0,trim)
    for idx in range(3,7):
        y=step*idx
        m.disk(0,y,0,10,TILE)
        m.disk(0,y,0,9,trim,8)
        for i in [-1,1]:
            for j in [-1,1]:
                B(i*5,y-step,j*5,i*5,y,j*5,STEEL)
                P(i*5,y-2,j*5,SEA)
        for s in [-1,1]:
            x,z=(s*45,0) if idx%2 else (0,s*40)
            bridge(m,0,0,x,z,y,trim)
            if plant:
                # Paired heat exchangers, turbine deck, ice buffers and two radiator combs.
                m.platform(x,y,z,14,13,trim,False)
                if idx==4:
                    for j in [-1,1]:
                        m.tank(x+7*j,y+1,z,5,8,trim,'light_blue_stained_glass')
                        B(x+7*j,y+3,z-9,x+7*j,y+3,z-4,PIPE,axis='z')
                    B(x-7,y+3,z-9,x+7,y+3,z-9,PIPE,axis='x')
                elif idx==5:
                    for j in [-8,8]:
                        B(x-12,y+1,z+j-2,x+12,y+5,z+j+2,STEEL)
                        for k in range(-10,11,5):
                            m.edge(x+k,y+1,z+j-3,x+k+1,y+6,z+j+3,DARK)
                            P(x+k,y+3,z+j-3,SEA)
                elif idx==6:
                    for j in [-11,11]:
                        B(x+j,y,z-17,x+j,y+2,z+17,FRAME)
                        for k in range(-16,17,3):
                            B(x+j,y+2,z+k,x+j+(15 if j>0 else -15),y+5,z+k,'light_blue_stained_glass')
                    m.dish(x,y+1,z)
                else:
                    m.cabin(x,y,z,10,9,trim)
                    m.bench(x,y+1,z-6)
                    m.loot(x+6,y+1,z+7,name)
            elif idx in [3,6]:
                m.platform(x,y,z,14,12,trim,False)
                m.cabin(x,y,z,11,10,trim,h=7)
                for j in [-1,1]:
                    B(x+j*11,y+1,z-1,x+j*11,y+3,z+1,'air')
                    m.bench(x+j*6,y+1,z-6)
                    B(x+j*8,y+1,z+2,x+j*8,y+1,z+7,'dark_oak_stairs',facing='east' if j>0 else 'west')
                if idx==6:m.loot(x+7,y+1,z+8,name)
            else:
                m.disk(x,y,z,15,STEEL)
                m.disk(x,y,z,14,DARK)
                m.disk(x,y,z,13,trim,12)
                if idx==4 and s==1:shuttle(m,x,y,z,trim,False)
                for j,k in POINTS:
                    B(x+j*10,y+1,z+k*10,x+j*10,y+6,z+k*10,FRAME)
                    P(x+j*10,y+7,z+k*10,LAMP)
            if idx in (3,5):m.guard(x+2,y+1,z-3,CRAWLER)
    m.ladder(0,1,-8,top)
    if not plant:m.dish(0,top+1,0)
    return m

def courtyard():
    m=shrine('menril')
    B,P=m.box,m.put
    # Three processional courts on piers, two side libraries, a waterside pavilion and a pagoda.
    for sign in [-1,1]:
        for x,z in [(sign*50,0),(0,sign*52)]:
            m.platform(x,0,z,16,16,BLUE)
            B(x-15,0,z-15,x+15,0,z+15,WOOD)
            if x:bridge(m,sign*27,0,sign*36,0,0,BLUE,True)
            else:bridge(m,0,sign*28,0,sign*38,0,BLUE,True)
            for i,j in POINTS:
                m.foot(x+i*10,-1,z+j*10,BEAM)
                B(x+i*12,1,z+j*12,x+i*12,6,z+j*12,BEAM)
                P(x+i*12,5,z+j*12,LAMP)
            for k in [-1,1]:
                for i in [-1,1]:
                    B(x+12*k,1,z+i*12,x+12*k,1,z+i*4,WOOD)
                    B(x+12*k,1,z+i*12,x+4*k,1,z+i*12,WOOD)
            levels=4 if z<0 else 2 if x else 1
            for level in range(levels):
                y=1+level*9
                w=10-level
                B(x-w,y-1,z-w,x+w,y-1,z+w,WOOD)
                for i,j in POINTS:
                    for u,v in [(i*w,j*w),(i*w,j*4),(i*4,j*w)]:
                        B(x+u,y,z+v,x+u,y+6,z+v,BEAM)
                        P(x+u,y+4,z+v,LAMP)
                    if x:B(x+i*(w-1),y,z+j*4,x+i*(w-1),y+2,z+j*(w-1),'bookshelf')
                m.edge(x-w,y+5,z-w,x+w,y+5,z+w,BLUE)
                # The next storey's floor lies at y + 8. A full roof cap above that
                # would cover its climbing exit, inlaid lamps and the upper landing.
                top=level+1==levels
                for inc in range(4 if top else 3):
                    r=w+2-2*inc
                    B(x-r,y+6+inc,z-r,x+r,y+6+inc,z+r,'dark_prismarine')
                    m.edge(x-r,y+6+inc,z-r,x+r,y+6+inc,z+r,BLUE)
                    if top or inc<2:
                        for i,j in POINTS:P(x+r*i,y+7+inc,z+r*j,BLUE)
                if level:m.ladder(x+2,y-9,z-2,y-1)
                if not level and z<0:
                    m.loot(x-4,y,z-5,'menril')
                    m.guard(x-3,y,z+3,'stray')
                if not level and z>0:
                    B(x,y+4,z,x,y+5,z,'chain')
                    P(x,y+3,z,'bell',attachment='ceiling')
                if level==3:
                    B(x,y+10,z,x,y+15,z,BEAM)
                    P(x,y+16,z,LAMP)
    # A covered circular route around the shrines; the open quadrants leave water and roots intact.
    for dx,dz in POINTS:
        bridge(m,dx*50,dz*15,dx*50,dz*52,0,BLUE,True)
        bridge(m,dx*50,dz*52,dx*15,dz*52,0,BLUE,True)
        for k in range(20,51,6):
            for i in [-3,3]:
                B(dx*50+i,1,dz*k,dx*50+i,5,dz*k,BEAM)
                B(dx*k,1,dz*52+i,dx*k,5,dz*52+i,BEAM)
        B(dx*46,6,dz*16,dx*54,6,dz*56,'dark_prismarine')
        B(dx*16,6,dz*48,dx*54,6,dz*56,'dark_prismarine')
        B(dx*50,7,dz*16,dx*50,7,dz*52,BLUE)
        B(dx*16,7,dz*52,dx*50,7,dz*52,BLUE)
    return m

def emit(m,name):
    # Split on the two horizontal axes only. A pillar/guard and the entire column it uses
    # always have a single owner. Chunks skip the other wings when traversing StructureStart.
    lo=[min(v) for v in zip(*m.blocks)]
    hi=[max(v) for v in zip(*m.blocks)]
    size=[b-a+1 for a,b in zip(lo,hi)]
    if max(abs(x) for x in (lo[0],lo[2],hi[0],hi[2]))>119:raise ValueError(name)
    if max(size[0],size[2])<=85:
        deck,size=m.export(DATA/f'structures/{name}.nbt')
        return deck,size,{}
    parts={}
    for p,(b,props) in m.blocks.items():
        x,y,z=p
        key=((x+20)//40,(z+20)//40)
        if key not in parts:parts[key]=Model()
        parts[key].put(*p,b,m.nbt.get(p),**dict(props))
    c=parts.pop((0,0))
    origin,size0=c.export(DATA/f'structures/{name}.nbt')
    wings=[]
    for (u,v),part in sorted(parts.items()):
        path=f'{name}_parts/{u+4}_{v+4}'
        off,_=part.export(DATA/f'structures/{path}.nbt')
        wings.append(dict(id='sdbf:'+path,offset=[a-b for a,b in zip(origin,off)]))
    # Keep exact bounds even if the centre tile has no pier or footing.
    return origin,size,dict(bounds=[size[0],hi[1]+1+origin[1],size[2]],wings=wings)
