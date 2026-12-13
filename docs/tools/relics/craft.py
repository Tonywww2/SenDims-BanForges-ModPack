"""Architectural details and traversable approaches. Coordinates are relative to the main deck."""
from blocks import *
from math import sin,cos,pi,sqrt
VECTOR={'north':(0,-1),'south':(0,1),'east':(1,0),'west':(-1,0)}
WHITE='white_concrete'
BRASS='yellow_terracotta'
INK='polished_blackstone_bricks'
SKY='light_blue_stained_glass'
JASPER='red_terracotta'
MOON='ad_astra:moon_stone_bricks'
MARS='ad_astra:mars_stone_bricks'
OAK='dark_oak_planks'
RUBBLE='cobbled_deepslate'

def block(m,x,y,z):
    return m.blocks.get((x,y,z),('air',))[0].removeprefix('minecraft:')

def erase(m,x,y,z,X,Y,Z):
    for p in itertools.product(span(x,X),span(y,Y),span(z,Z)):
        m.blocks.pop(p,None)
        m.nbt.pop(p,None)

def lift_cache(m,source,dest):
    if 'LootTable' not in m.nbt.get(source,{}):raise ValueError(('missing cache',source))
    name=str(m.nbt[source]['LootTable']).rsplit('/',1)[1]
    m.put(*source,'air')
    m.loot(*dest,name)
    m.put(dest[0],dest[1]+1,dest[2],'air')

def gantry(m,x,y,z,X,Z,trim=BRASS,w=2,rails=True):
    """Continuous straight catwalk. Railings stop short of each landing."""
    assert x==X or z==Z
    vertical=x==X
    foot=min(z,Z) if vertical else min(x,X)
    end=max(z,Z) if vertical else max(x,X)
    for k in range(foot,end+1):
        for t in range(-w,w+1):
            a,b=(x+t,k) if vertical else (k,z+t)
            edge=abs(t)==w
            m.put(a,y,b,(trim if (k-foot)%4 else SEA) if edge else FLOOR)
            if rails and edge and foot+1<k<end-1:
                if k%6==0:m.put(a,y+1,b,STEEL)
                else:m.put(a,y+1,b,'iron_bars',**(dict(north='true',south='true') if vertical else dict(east='true',west='true')))
            if edge and k%5==0:m.put(a,y-1,b,STEEL)

def flight(m,x,y,z,h,face,trim=STEEL,width=3,stairs='polished_andesite_stairs'):
    """Bottom tread starts at (x,y+1,z). Keep headroom over the last step and both landings."""
    dx,dz=VECTOR[face]
    for k in range(h):
        u,v=x+k*dx,z+k*dz
        for i in range(-(width//2),width//2+1):
            a,b=u+i*dz,v-i*dx
            m.box(a,y+2+k,b,a,y+4+k,b,'air')
            m.put(a,y+k,b,trim)
            m.put(a,y+1+k,b,stairs,facing=face)
        for i in (-(width//2)-1,width//2+1):
            a,b=u+i*dz,v-i*dx
            m.put(a,y+1+k,b,trim)
            if k%5==0:m.put(a,y+k,b,LAMP)
    for k in (-1,h):
        for i in range(-1,2):
            a,b=x+k*dx+i*dz,z+k*dz-i*dx
            y0=y if k<0 else y+h
            m.put(a,y0,b,trim)
            m.box(a,y0+1,b,a,y0+3,b,'air')

def hoop(m,x,y,z,r,block_name,axis='z',inside=1):
    for a in range(-r,r+1):
        for b in range(-r,r+1):
            if (r-inside+.35)**2<=a*a+b*b<(r+.45)**2:
                m.put(x+(0 if axis=='x' else a),y+(0 if axis=='y' else b),z+(a if axis=='x' else b if axis=='y' else 0),block_name)

def rib(m,a,b,mat):
    """Face-connected bracing even when rising two axes at once."""
    t=list(a)
    n=max(1,max(abs(x-y) for x,y in zip(a,b)))
    m.put(*a,mat)
    for k in range(1,n+1):
        for j,v in enumerate(b):
            w=round(a[j]+k*(v-a[j])/n)
            if w!=t[j]:
                t[j]=w
                m.put(*t,mat)

def pennant(m,x,y,z,color,dx=1,dz=0,span=5):
    m.box(x,y,z,x,y+span+3,z,FRAME)
    m.put(x,y+span+4,z,LAMP)
    for k in range(1,span+1):
        u,v=x+dx*k,z+dz*k
        h=y+span+3-k//4
        m.box(u,h-2+(k==span),v,u,h,v,color)
        if k==2:m.put(u,h-1,v,'white_wool')

def steps_to_ground(m,x,z,outward,stone,run=13):
    """Paved slope markers stay at deck Y so the staircase stops at the first rising contour."""
    dx,dz=VECTOR[outward]
    face={'north':'south','south':'north','east':'west','west':'east'}[outward]
    if not hasattr(m,'landings'):m.landings=[]
    m.landings.extend([[x,run,z],[x+dx*(run-1),run,z+dz*(run-1)]])
    for k in range(run):
        u,v=x+dx*k,z+dz*k
        for i in range(-3,4):
            a,b=u+i*dz,v-i*dx
            if abs(i)<2:m.mark(a,0,b,f'grade/{k+1}/{ident(stone)}/{face}')
            else:m.mark(a,0,b,f'fill/{k+abs(i)-1}/{ident(stone)}')
        if k==0:
            for i in (-2,2):
                a,b=u+i*dz,v-i*dx
                m.put(a,0,b,STEEL)
                m.put(a,1,b,LAMP)
                m.foot(a,-1,b)

def terrain_edges(m,stone,radius=3):
    """Backfill the exposed shoulders of paved areas, with irregular low scarps outside them.
    Missing cells between disconnected decks are left open. Nothing fills through a void."""
    deck={(x,z) for (x,y,z),(b,_) in m.blocks.items() if y==0 and b not in ('air','structure_block','structure_void')}
    edge=set()
    for x,z in sorted(deck):
        if max(abs(x),abs(z))>=120:continue
        for dx,dz in VECTOR.values():
            if (x+dx,z+dz) not in deck:
                edge.add((x,z))
                for k in range(1,radius+1):
                    a,b=x+dx*k,z+dz*k
                    if (a,b) in deck or max(abs(a),abs(b))>119:break
                    if (a,0,b) in m.blocks or (a,-1,b) in m.blocks:continue
                    drop=1+k+((a*317+b*71)%5==1)
                    m.mark(a,-1,b,'fill/'+str(drop-1)+'/'+ident(stone))
    for x,z in sorted(edge):
        if (x,-1,z) not in m.blocks:m.mark(x,-1,z,'fill/0/'+ident(stone))
    # Allow the toe of a hill to meet the edge, while keeping ground-floor paths open.
    for x,z in sorted(deck):
        for y in (1,2,3,4):
            if (x,y,z) not in m.blocks:m.put(x,y,z,'air')
            elif block(m,x,y,z) not in ('air','structure_block'):break

def spread(m,x,z,r,variant,mat1,mat2,y=0):
    for dx in range(-r,r+1):
        for dz in range(-r,r+1):
            h=(dx*173+dz*129+dx*dz*37+variant)%29
            if dx*dx+dz*dz+h*.3>r*r:continue
            if block(m,x+dx,y,z+dz) in (FLOOR,TILE,STEEL,HOUSING,DARK,WHITE,OAK,'spruce_planks',WOOD):
                m.put(x+dx,y,z+dz,mat1 if h<21 else mat2)
