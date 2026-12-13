"""Former population centres. Service decks are local y=0, apartment floors are six blocks apart."""
from industry import *

WHITE='white_concrete'
MINT='cyan_concrete'
LEAF='green_terracotta'
SUN='orange_terracotta'
ICE='blue_terracotta'

def lane(m,x,z,X,Z,y,trim,feet=True):
    """Glazed passage. Leave the last tile at each end open for junctions."""
    along=x==X
    assert along or z==Z
    for k in span(z if along else x,Z if along else X):
        a,b=(x,k) if along else (k,z)
        dx,dz=(1,0) if along else (0,1)
        m.box(a-3*dx,y,b-3*dz,a+3*dx,y,b+3*dz,FLOOR)
        m.box(a-2*dx,y+1,b-2*dz,a+2*dx,y+4,b+2*dz,'air')
        m.box(a-3*dx,y+5,b-3*dz,a+3*dx,y+5,b+3*dz,STEEL if k%5==0 else GLASS)
        for i in (-3,3):
            u,v=a+i*dx,b+i*dz
            m.box(u,y+1,v,u,y+4,v,STEEL if k%5==0 else PANEL)
            m.put(u,y+1,v,trim)
            m.put(u-dx*i//3,y,v-dz*i//3,trim)
            if k%10==0 and feet:m.foot(u,y-1,v)
        if k%5==0:m.put(a,y+5,b,SEA)

def piles(m,x,z,w,d):
    for i in (-w+1,0,w-1):
        for j in (-d+1,0,d-1):
            m.box(x+i-1,-1,z+j,x+i+1,-1,z+j,FRAME)
            m.foot(x+i,-2,z+j,FRAME)

def cot(m,x,y,z,s,color):
    # Decorative freestanding bunks. A mattress never binds a respawn or triggers a dimension bed explosion.
    m.box(x,y,z,x,y,z+2*s,'spruce_planks')
    m.box(x,y+1,z,x,y+1,z+s,color+'_carpet')
    m.put(x,y+1,z+2*s,'white_carpet')
    m.berths=getattr(m,'berths',0)+1

def housing(m,x,y,z,levels,trim,doors,kind):
    """Four three-berth suites per floor, with a two-wide return stair and side galleries."""
    B,P=m.box,m.put
    for i in range(levels):
        f=y+6*i
        B(x-14,f,z-11,x+14,f,z+11,FLOOR)
        B(x-13,f+1,z-10,x+13,f+5,z+10,'air')
        for s in (-1,1):
            for k in range(-14,15):
                u,v=x+k,z+s*11
                rib=abs(k) in (2,6,10,14)
                B(u,f+1,v,u,f+5,v,STEEL if rib else WHITE)
                if not rib:B(u,f+2,v,u,f+3,v,PANEL)
                if rib:B(u,f,v+s,u,f+5,v+s,HOUSING)
                P(u,f+5,v+s,trim)
            for k in range(-11,12):
                u,v=x+s*14,z+k
                B(u,f+1,v,u,f+5,v,STEEL if k%5==0 else WHITE)
                if k%5:B(u,f+2,v,u,f+3,v,GLASS)
                P(u+s,f+5,v,trim)
                if k in (-10,0,10):B(u+s,f,v,u+s,f+4,v,STEEL)
            # Window seats and a common landing at either end of the stair.
            B(x+s*12,f+1,z-1,x+s*12,f+1,z+1,'spruce_stairs',facing='east' if s>0 else 'west')
            B(x+s*2,f+1,z+4,x+s*2,f+5,z+10,HOUSING)
            B(x+s*2,f+1,z-4,x+s*2,f+5,z-10,HOUSING)
            for j in (-1,1):
                u,v=x+s*8,z+j*3
                B(x+s*2,f+1,v,x+s*13,f+5,v,HOUSING)
                B(u-1,f+1,v,u+1,f+3,v,'air')
                P(u,f+4,v,SEA)
                for k in (4,8,12):
                    cot(m,x+s*k,f+1,z+j*7,j,['blue','cyan','orange','green'][(i+s+2*j+k//4)%4])
                B(x+s*10,f+1,z+j*9,x+s*10,f+3,z+j*9,'spruce_planks')
                P(x+s*5,f+1,z+j*4,'spruce_slab',type='top')
                P(x+s*5,f+1,z+j*5,'spruce_stairs',facing='south' if j>0 else 'north')
                if (i+j+s)%3==0:P(x+s*5,f+2,z+j*4,'flower_pot')
                if i==0 and s==j:P(x+s*10,f+4,z+j*9,'cobweb')
        for dx,dz in doors.get(i,[]):
            u,v=x+dx*14,z+dz*11
            B(u-abs(dz),f+1,v-abs(dx),u+abs(dz),f+3,v+abs(dx),'air')
            if dx:B(u-2*dx,f+1,v-1,u+dx,f+3,v+1,'air')
            P(u,f+4,v,SEA)
    roof=y+levels*6
    B(x-14,roof,z-11,x+14,roof,z+11,WHITE)
    m.edge(x-14,roof+1,z-11,x+14,roof+1,z+11,STEEL)
    for s in (-1,1):
        B(x+3*s,roof+1,z-8,x+11*s,roof+1,z+8,DARK)
        for k in range(-7,9,3):
            B(x+4*s,roof+2,z+k,x+10*s,roof+2,z+k,'blue_stained_glass')
        B(x-1,roof+1,z+s*7,x+1,roof+2,z+s*8,STEEL)
        B(x-1,roof+3,z+s*7,x+1,roof+3,z+s*8,'iron_trapdoor')
    for i in range(levels-1):
        f=y+i*6
        B(x-3,f+6,z,x+1,f+6,z+1,'air')
        for j in range(6):
            B(x-3+j,f+1+j,z,x-3+j,f+1+j,z+1,'polished_andesite_stairs',facing='east')
            B(x-3+j,f+1+j,z-1,x-3+j,f+2+j,z-1,GLASS)
        for u in (-5,5):P(x+u,f+5,z,SEA)
    # A separate escape shaft along the windows, clear of the central stair and all suites.
    m.ladder(x+10,y+1,z-1,roof-6)
    for i in range(levels):
        f=y+6*i
        P(x+10,f+(4 if i<levels-1 else 6),z,SEA)
        P(x+9,f,z-1,STRIPE)
        # Wayfinding survives on the emergency cabinets, even in the unlit wings.
        for side in (-1,1):
            B(x+side*4,f+1,z+3,x+side*4,f+4,z+3,trim)
            for q in range(i+1):P(x+side*4,f+1+q,z+3,WHITE)
            P(x+side*5,f+4,z+3,trim)
    # Not every rooftop was stripped, and the remaining collector racks are different on each block.
    if x<0 and z<0:
        B(x-10,roof+2,z-7,x-5,roof+2,z-4,'air')
        B(x-10,roof+1,z-7,x-5,roof+1,z-7,RUST)
        B(x-9,roof+2,z-5,x-6,roof+2,z-5,STEEL)
        P(x-6,roof+3,z-5,'red_stained_glass')
    if x>0 and z>0:
        B(x,roof+1,z-4,x,roof+7,z-4,PIPE)
        B(x-2,roof+5,z-4,x+2,roof+5,z-4,STEEL)
        P(x,roof+8,z-4,SEA)
        B(x+6,roof+2,z+2,x+9,roof+2,z+3,'air')
        B(x+6,roof+1,z+2,x+9,roof+1,z+3,RUST)
    m.loot(x-10,roof-5,z+5,kind)

def dining(m,x,y,z):
    for s in (-1,1):
        for v in (-5,0,5):
            m.box(x+4*s,y+1,z+v,x+10*s,y+1,z+v,'smooth_stone_slab',type='top')
            for i in (-1,1):
                for j in (4,6,8,10):
                    m.put(x+j*s,y+1,z+v+i,'spruce_stairs',facing='south' if i>0 else 'north')
        m.box(x+4*s,y+1,z-9,x+11*s,y+1,z-9,STEEL)
        m.put(x+6*s,y+1,z-9,'smoker',facing='south')
        m.put(x+9*s,y+1,z-9,'cauldron')
        m.put(x+10*s,y+2,z-9,'flower_pot')

def junction(m,x,z,trim,doors=True,y=0):
    m.platform(x,y,z,5,5,trim,False)
    m.box(x-4,y+1,z-4,x+4,y+5,z+4,'air')
    m.box(x-5,y+5,z-5,x+5,y+5,z+5,STEEL)
    m.box(x-3,y+5,z-3,x+3,y+5,z+3,GLASS)
    for i,j in POINTS:
        m.box(x+4*i,y+1,z+4*j,x+4*i,y+5,z+4*j,trim)
        m.put(x+4*i,y+4,z+4*j,SEA)
    if not doors:m.box(x+(5 if x>0 else -5),y+1,z-4,x+(5 if x>0 else -5),y+4,z+4,PANEL)

def palm(m,x,y,z):
    m.box(x-1,y+1,z-1,x+1,y+1,z+1,'moss_block')
    m.box(x,y+2,z,x,y+4,z,'jungle_log')
    m.disk(x,y+5,z,2,'moss_block')
    for i in (-1,1):
        m.put(x+i*2,y+4,z,'jungle_leaves',persistent='true')
        m.put(x,y+4,z+i*2,'jungle_leaves',persistent='true')
    m.put(x,y+6,z,'jungle_leaves',persistent='true')


def hall(m,x,z,trim,job,kind):
    B,P=m.box,m.put
    m.cabin(x,0,z,15,12,trim,WHITE,h=9)
    if job=='dining':
        dining(m,x,0,z)
        for i in [-1,1]:palm(m,x+10*i,0,z+9)
    elif job=='clinic':
        for i in (-1,1):
            u=x+8*i
            if i<0:
                # An unmarked slate with a chalk ledge, flanked by two specimen cases.
                B(u-3,1,z-10,u+3,1,z-10,'spruce_planks')
                B(u-3,2,z-10,u+3,4,z-10,DARK)
                B(u-3,5,z-10,u+3,5,z-10,'spruce_slab',type='bottom')
                for side in (-1,1):
                    B(u+5*side,1,z-10,u+5*side,4,z-10,'bookshelf')
                    B(u+4*side,1,z-10,u+4*side,4,z-10,'stripped_spruce_log')
                    B(u+4*side,5,z-10,u+5*side,5,z-10,'spruce_slab',type='bottom')
                    P(u+5*side,1,z-9,STEEL)
                    P(u+5*side,2,z-9,'ad_astra:moon_stone' if side<0 else 'calcite')
                    P(u+5*side,3,z-9,GLASS)
                B(u-1,1,z-9,u+1,1,z-9,'spruce_slab',type='top')
                for k in range(-7,10,4):
                    for dx in (-3,0,3):
                        B(u+dx-1,1,z+k,u+dx,1,z+k,'spruce_slab',type='top')
                        P(u+dx,1,z+k+1,'spruce_stairs',facing='south')
                P(u-2,1,z-9,'lectern',facing='south')
            else:
                B(u-5,1,z-9,u-5,5,z+9,PANEL)
                B(u-5,1,z-1,u-5,3,z+1,'air')
                for k in [-7,-3,3,7]:
                    B(u+1,1,z+k,u+5,1,z+k,WHITE)
                    B(u+1,2,z+k,u+3,2,z+k,'light_blue_carpet')
                    P(u+4,2,z+k,'white_carpet')
                    B(u+5,2,z+k,u+5,4,z+k,STEEL)
                    P(u+5,4,z+k-1,SEA)
                    if k<7:B(u+3,1,z+k+2,u+6,4,z+k+2,'white_stained_glass')
                m.bench(u-2,1,z-8)
        B(x-2,12,z,x+2,12,z,'red_concrete')
        B(x,12,z-2,x,12,z+2,'red_concrete')
        B(x-2,11,z-2,x+2,11,z+2,WHITE)
    elif job in ('sample','freeze','optics'):
        for i,j in POINTS:
            u,v=x+i*10,z+j*7
            m.tank(u,1,v,3,6,trim,'light_blue_stained_glass' if job=='freeze' else 'orange_stained_glass')
            B(u,2,v,u,5,v,'packed_ice' if job=='freeze' else 'ad_astra:moon_stone')
            m.bench(x+i*4,1,v,-j)
            B(u,8,v,u,8,z,PIPE,axis='z')
        B(x-10,8,z,x+10,8,z,PIPE,axis='x')
        if job!='optics':P(x-12,1,z,'ad_astra:compressor')
        else:
            for s in (-1,1):m.dish(x+8*s,11,z,6)
    elif job=='archive':
        for s in (-1,1):
            for dx in [5,9,13]:
                for dz in (-6,6):
                    u,v=x+s*dx,z+dz
                    B(u,1,v-3,u,5,v+3,STEEL)
                    for k in range(2,6,2):
                        B(u, k,v-2,u,k,v+2,HOUSING)
                        P(u,k,v,'bookshelf' if dx==5 else DARK)
            m.bench(x+s*5,1,z)
        m.dish(x,11,z,8)
    elif job in ('sorting','hangar'):
        for s in (-1,1):
            u=x+7*s
            B(u,1,z-10,u,1,z+10,'rail',shape='north_south')
            for k in [-9,-3,3,9]:
                B(u+s*3,1,z+k-1,u+s*6,2,z+k+1,trim if k<4 else RUST)
                B(u+s*4,1,z+k-1,u+s*4,2,z+k+1,STEEL)
            if job=='sorting':
                B(u,1,z-8,u,1,z+8,DARK)
                for k in [-6,2,6]:P(u,2,z+k,'melon' if s<0 else 'pumpkin')
                P(u,1,z+10,'composter')
            else:
                B(u-1,2,z-4,u+1,3,z+2,STEEL)
                B(u-1,4,z-4,u+1,5,z-2,GLASS)
                for i in (-2,2):
                    for k in (-3,1):B(u+i,1,z+k,u+i,2,z+k,DARK)
                P(u,2,z-5,SEA)
        m.bench(x+4,1,z-9)
    m.loot(x-(4 if job in ('hangar','sorting') else 12),1,z+10,kind)

def greenhouse(m,x,z,specimen):
    B,P=m.box,m.put
    for k in span(-19,19):
        u=x+k
        h=5+min(7,(19-abs(k)+1)//2)
        B(u,1,z-13,u,h-1,z+13,'air')
        for s in (-1,1):
            v=z+14*s
            B(u,1,v,u,h,v,STEEL if k%6==0 else GLASS)
            B(u,1,v,u,2,v,LEAF)
            if abs(k)==19:B(u,1,z-14,u,h,z+14,STEEL)
        B(u,h,z-14,u,h,z+14,'light_blue_stained_glass')
        for dz in (-12,-6,0,6,12):B(u,h,z+dz,u,h+1,z+dz,WHITE)
        if k in (-18,-3,3,18):B(u,h,z-14,u,h+1,z+14,LEAF)
    for s in (-1,1):
        B(x-2,1,z+s*14,x+2,4,z+s*14,'air')
        for j in (5,10,15):
            u=x+j*s
            for off in (-7,7):
                v=z+off
                B(u-1,1,v-4,u+1,1,v+4,'dirt' if specimen!=2 else 'moss_block')
                for k in range(-4,5,2):
                    if (j+k+off+s)%4:
                        P(u,2,v+k,['pumpkin','melon','azalea','brown_mushroom_block'][specimen])
                for k in (-2,2):P(u+s,2,v+k,'green_carpet')
                B(u,5,v-4,u,5,v+4,STEEL)
                P(u,5,v,SEA)
                for k in (-4,4):B(u,6,v+k,u,5+min(7,(20-j)//2),v+k,'chain')
    P(x-17,1,z+12,'composter')
    if specimen in (0,3):m.loot(x+17,1,z-12,'farm')
    if specimen==3:
        B(x-8,11,z+2,x-6,12,z+4,'air')
        B(x-8,1,z+2,x-6,1,z+4,RUST)

def commons(m,kind,trim):
    B,P=m.box,m.put
    m.platform(0,0,0,17,13,trim)
    piles(m,0,0,17,13)
    m.cabin(0,0,0,15,11,trim,WHITE,h=11)
    for s in (-1,1):
        B(s*15,1,-2,s*15,4,2,'air')
        m.bench(s*10,1,-7)
        if kind=='habitat':
            palm(m,s*8,0,6)
            B(s*5,1,3,s*10,1,3,'spruce_stairs',facing='south')
            B(s*11,1,5,s*11,1,8,'spruce_stairs',facing='east' if s>0 else 'west')
        else:
            m.tank(s*9,1,6,3,7,trim,'light_blue_stained_glass')
            P(s*5,1,6,'enderio:fluid_tank')
    # A high glazed clerestory with transverse ribs and the original route colour.
    for i in range(6):
        w=11-i
        m.edge(-w,12+i,-7,w,12+i,7,trim if i==0 else GLASS)
        B(-w+1,12+i,-6,w-1,12+i,6,'air')
        for s in (-1,1):
            for j in (-6,0,6):P(s*w,12+i,j,WHITE)
    B(-6,18,-7,6,18,7,GLASS)
    for j in (-6,0,6):B(-6,18,j,6,18,j,WHITE)
    if kind=='field_lab':m.dish(0,19,0,7)
    if kind=='polar':
        for j in (-1,1):
            u=j*5
            B(u,19,0,u,30,0,PIPE)
            for y in (22,26):B(u-2,y,0,u+2,y,0,STEEL)
            P(u,31,0,'red_stained_glass')
    m.guard(3,1,-4,RAPTOR if kind=='polar' else LUNAR)

def campus(kind):
    m=Model()
    B,P=m.box,m.put
    # NW, NE, SW, SE wings, then the north and south public buildings.
    a,b,trim,jobs={
        'habitat':(51,34,SUN,[4,4,3,3,'clinic','dining']),
        'field_lab':(42,28,MINT,['optics','sample','archive',3,'dining','clinic']),
        'farm':(46,30,LEAF,['crop']*4+['sorting',2]),
        'polar':(40,29,ICE,['freeze','hangar',2,2,'archive','dining'])
    }[kind]
    commons(m,kind,trim)
    for s in (-1,1):
        lane(m,s*16,0,s*a,0,0,trim)
        lane(m,s*a,-b+12,s*a,b-12,0,trim)
        lane(m,0,s*12,0,s*(b-12),0,trim)
        junction(m,s*a,0,trim,False)
        if kind=='habitat':
            lane(m,s*a,-b+12,s*a,b-12,6,trim,False)
            for j in (-1,1):
                B(s*a+j*3,1,-5,s*a+j*3,5,-5,STEEL)
                B(s*a+j*3,1,5,s*a+j*3,5,5,STEEL)
        # Recessed approach steps run down the outside of each interchange.
        u=s*(a+5)
        B(u,1,-2,u,3,2,'air')
        B(u,0,-3,u+4*s,0,3,HOUSING)
        for j in range(12):
            B(u+2*s,-j-1,4+j,u+4*s,-j-1,4+j,'polished_andesite_stairs',facing='north')
            for k in (1,5):
                P(u+k*s,-j-1,4+j,STEEL)
                if j%4==0:m.foot(u+k*s,-j-2,4+j)
        for offset in (-1,1):
            m.foot(s*a+offset*4,-1,0)
    for index,(dx,dz) in enumerate([(-1,-1),(1,-1),(-1,1),(1,1),(0,-1),(0,1)]):
        x,z=dx*a,dz*b
        job=jobs[index]
        w,d=(21,16) if job=='crop' else (17,14)
        m.platform(x,0,z,w,d,trim)
        piles(m,x,z,w,d)
        if isinstance(job,int):
            doors={0:[(0,-dz),(0,dz),(-dx,0)]}
            if kind=='habitat':doors[1]=[(0,-dz)]
            if not dx:doors[0]=[(0,-dz),(0,dz),(-1,0),(1,0)]
            housing(m,x,0,z,job,trim,doors,kind)
        elif job=='crop':greenhouse(m,x,z,index)
        else:hall(m,x,z,trim,job,kind)
        if dx:
            r=19 if job=='crop' else 15 if not isinstance(job,int) else 14
            lane(m,dx*15,z,x-dx*r,z,0,trim)
            # The gallery cuts through both end walls and connects to the public building.
            for u in (dx*15,x-dx*r):
                B(u,1,z-1,u,3,z+1,'air')
            m.guard(x+5*dx if isinstance(job,int) else x,1,z if isinstance(job,int) else z-5*dz,
                    RAPTOR if kind=='polar' else LUNAR if dx<0 else CRAWLER)
    # Complete the cross-passages after the centre halls have written their facades.
    for s in (-1,1):
        for j in (-1,1):
            B(s*15,1,j*b-1,s*15,3,j*b+1,'air')
            if kind=='farm' and j==1:B(s*14,1,j*b-1,s*14,3,j*b+1,'air')
    annexes(m,kind,a,b)
    return m


def ring_homes():
    m=Model()
    B,P=m.box,m.put
    kind='ring_habitat'
    # Three exchange floors. The inhabited axis twists through 90 degrees above the first deck.
    for y in (0,18,36):
        for h in range(18):
            r=12 if h in (0,1,16,17) else 10
            m.disk(0,y+h,0,r,STEEL if h in (0,17) else SUN if h in (1,16) else GLASS,0 if h in (0,17) else r-2)
        for i,j in POINTS:
            B(7*i,y,7*j,7*i,y+17,7*j,WHITE)
            P(7*i,y+6,7*j,LAMP)
        for s in (-1,1):
            if y==18:
                m.platform(0,y,s*39,17,14,SUN,False)
                housing(m,0,y,s*39,3,ICE,{0:[(0,-s)]},kind)
                lane(m,0,s*8,0,s*27,y,ICE,False)
                for u in (-11,11):
                    B(u,1,s*39,u,17,s*39,FRAME)
                    m.tank(u,2,s*39,3,12,SUN,'cyan_stained_glass')
                m.guard(0,y+1,s*31,CRAWLER)
            elif y==0:
                m.platform(s*41,y,0,17,14,SUN,False)
                housing(m,s*41,y,0,3,SUN,{0:[(-s,0)]},kind)
                lane(m,s*8,0,s*26,0,y,SUN,False)
                m.guard(s*32,y+1,0,CRAWLER)
            else:
                m.platform(s*41,y,0,17,14,LEAF,False)
                m.cabin(s*41,y,0,15,12,LEAF,WHITE,h=10)
                if s<0:dining(m,s*41,y,0)
                else:
                    for i,j in POINTS:
                        palm(m,s*41+i*9,y,j*6)
                        B(s*41+i*4,y+1,j*3,s*41+i*11,y+1,j*3,LEAF)
                    m.loot(51,y+1,9,kind)
                lane(m,s*8,0,s*27,0,y,LEAF,False)
                for j in (-1,1):
                    B(s*41,19,j*11,s*41,35,j*11,FRAME)
                    m.tank(s*41,22,j*11,4,10,MINT,'light_blue_stained_glass')
                    B(s*41,33,j*11,s*41,35,j*11,PIPE)
                    B(s*41,37,j*12,s*41,40,j*12,GLASS)
                m.guard(s*19,y+1,1,CRAWLER)
        # Low gravity boarding openings and service decks.
        if y==0:
            B(-2,1,7,2,4,12,'air')
            m.platform(0,0,18,8,7,SUN,False)
            B(-2,0,9,2,0,18,STEEL)
            for j in (-1,1):B(j*4,0,13,j*4,0,23,WHITE)
        m.bench(-4,y+1,-5)
    m.ladder(3,1,-4,36)
    m.dish(0,54,0,6)
    return m

def suspended():
    m=Model()
    B,P=m.box,m.put
    kind='fallout'
    lane(m,-33,0,33,0,0,STRIPE,False)
    for x in (-33,33):
        lane(m,x,-17,x,17,0,STRIPE,False)
        junction(m,x,0,STRIPE,False)
    for i,j in POINTS:
        x,z=i*33,j*17
        m.platform(x,0,z,14,10,STRIPE,False)
        m.cabin(x,0,z,12,9,STRIPE,h=7)
        B(x-1,1,z+j*9,x+1,3,z+j*9,PANEL)
        if i<0 and j>0:
            for u in (-9,-6,-3,3,6,9):
                for k in (-1,1):cot(m,x+u,1,z+k*4,k,'yellow')
            m.bench(x+6,1,z,-1)
        elif i>0 and j>0:
            for u in (-8,8):
                m.tank(x+u,1,z,3,5,STRIPE,'yellow_stained_glass')
                B(x+u,5,z,x,5,z,PIPE,axis='x')
            B(x-3,1,z+5,x+3,1,z+5,RUST)
            P(x,2,z+5,'cauldron')
        else:
            for s in (-1,1):
                m.bench(x+6*s,1,z-6)
                for u in (3,6,9):
                    P(x+s*u,1,z+4,STEEL)
                    P(x+s*u,2,z+4,'undergarden:depthrock' if i<0 else 'black_stained_glass')
                    P(x+s*u,3,z+4,GLASS)
        if i!=j or i>0:m.loot(x-4 if i>0 and j>0 else x-10,1,z+2,kind)
        m.guard(x,1,z,'undergarden:brute' if j>0 else 'undergarden:rotwalker')
        # A continuous load-bearing truss and a downward sampling cage under each lab.
        for dx in (-13,13):
            B(x+dx,0,z+j*9,x+dx,10,z+j*9,FRAME)
            B(x+dx,10,z+j*9,x+dx,10,0,STEEL)
            m.hanger(x+dx,11,z+j*9,FRAME)
            B(x+dx,-4,z,x+dx,-1,z,FRAME)
            B(x+dx,-4,z,x,-4,z,RUST)
        B(x-13,10,z+j*9,x+13,10,z+j*9,STEEL)
        m.disk(x,-5,z,4,STEEL)
        m.disk(x,-6,z,3,'yellow_stained_glass')
        P(x,-7,z,LAMP)
    m.platform(0,0,0,11,11,STRIPE,False)
    m.cabin(0,0,0,10,10,STRIPE,h=8)
    for s in (-1,1):
        B(s*10,1,-2,s*10,4,2,'air')
        B(s*9,0,-9,s*9,10,-9,FRAME)
        B(s*9,10,-9,s*9,10,0,FRAME)
        B(s*20,0,0,s*20,10,0,STEEL)
        m.hanger(s*20,11,0)
        m.guard(s*6,1,5,'undergarden:rotling')
        for z in (-10,10):
            B(-1,1,z,1,3,z,'air')
    B(-46,10,0,46,10,0,STEEL)
    B(-20,1,-2,-20,4,2,'air')
    B(20,1,-2,20,4,2,'air')
    for x in (-20,20):
        B(x,1,3,x,10,3,FRAME)
        B(x,10,0,x,10,3,FRAME)
    m.hanger(0,11,0,FRAME)
    for y in range(-7,1):
        m.disk(0,y,0,6,GLASS,0 if y in (-7,0) else 5)
        if -7<y<0:m.disk(0,y,0,4,'air')
    m.ladder(0,-6,0,0)
    m.loot(3,-6,0,kind)
    return m


def extend_module(src,dest):
    """Keep ports fixed relative to the airlock. Extend the far bulkhead ten blocks into the rock."""
    t=n.load(src)
    assert tuple(t['size'])==(17,13,19)
    job=src.stem.split('_')[0]
    m=Model()
    B,P=m.box,m.put
    trim={'habitation':LEAF,'research':MINT,'mining':STRIPE}[src.parent.name]
    # The two openings avoid the broken centre panel in ruined1. Leave the original damage markers.
    B(1,1,1,15,9,10,STEEL)
    B(2,3,2,14,8,10,'air')
    B(2,2,2,14,2,10,'ad_astra:iron_panel')
    B(2,8,2,14,8,10,HOUSING)
    for z in (3,8):
        B(1,2,z,15,2,z,trim)
        B(1,8,z,15,8,z,STEEL)
        for x in (4,12):P(x,8,z,SEA)
    for x in (4,12):
        B(x-1 if x<8 else x,3,11,x if x<8 else x+1,5,11,'air')
        B(x-1,6,10,x+1,6,10,trim)
        B(x-1,4,1,x+1,5,1,'tinted_glass')
    B(8,3,2,8,7,6,HOUSING)
    B(8,4,3,8,5,5,PANEL)
    for x in (3,6):cot(m,x,3,5,-1,'cyan')
    if job=='quarters':
        for x in (10,13):cot(m,x,3,5,-1,'green')
    elif job in ('greenhouse','mess'):
        B(10,3,3,13,3,6,'dirt' if job=='greenhouse' else STEEL)
        if job=='greenhouse':
            for x in (10,13):
                P(x,4,4,'melon')
                P(x,4,6,'pumpkin')
        else:
            P(13,3,6,'smoker',facing='south')
            P(11,3,6,'cauldron')
    elif job in ('lab','observatory'):
        m.bench(11,3,3)
        B(13,3,6,13,5,6,GLASS)
        P(13,4,6,'amethyst_block')
    elif job in ('drill','workshop'):
        B(10,3,3,13,3,4,RUST)
        P(11,4,4,'stonecutter')
        B(10,3,6,13,3,6,'ad_astra:moon_stone')
        B(10,4,6,13,4,6,'rail',shape='east_west')
    elif job=='storage':
        for x in (10,13):
            for k in (3,6):
                B(x-1,3,k,x,5,k,trim)
                B(x-1,4,k,x,4,k,STEEL)
    else:raise ValueError(src)
    if 'ruined' in src.stem:
        P(2,6,3,'cobweb')
        B(8,2,7,8,2,9,RUST)
    # Ports and pressure walls stay fixed. The two aisles loop around separate sleeping and duty bays.
    for x in (3,13):
        B(x,2,7,x,2,11,trim)
        P(x,2,9,LAMP)
        B(x-1,7,9,x+1,7,9,STEEL)
        P(x,7,9,SEA)
        for z in (3,6):
            side=1 if x==3 else 15
            B(side,4,z,side,6,z,PANEL)
    for z in (4,5):
        B(8,7,z,8,7,z,trim)
    for x in (6,10):
        B(x,6,9,x,7,9,STEEL)
        P(x,5,9,LAMP)
    B(6,6,9,10,6,9,trim)
    if src.stem.endswith('ruined0'):
        B(6,3,7,7,3,7,RUST)
        P(6,4,7,'cobweb')
        P(3,7,9,RUST)
    elif src.stem.endswith('ruined1'):
        B(10,3,8,11,3,8,RUST)
        B(11,4,8,11,5,8,'chain')
        P(13,7,9,RUST)
        P(14,5,8,'cobweb')
    # Reuse all original NBT, including the block entities, sensors, pipe modes and jigsaw names.
    for row in t['blocks']:row['pos'][2]=I(int(row['pos'][2])+10)
    t['size'][2]=I(29)
    rows={tuple(map(int,b['pos'])):b for b in t['blocks']}
    pal={}
    for pos,key in m.blocks.items():
        if pos in rows and 'nbt' in rows[pos]:raise ValueError((src,pos))
        if key not in pal:
            pal[key]=I(len(t['palette']))
            t['palette'].append(state(*key))
        rows[pos]=C(pos=L[I](pos),state=pal[key])
        if pos in m.nbt:rows[pos]['nbt']=m.nbt[pos]
    t['blocks']=L[C](list(rows.values()))
    save(dest,t)

def expand_belt():
    cache=set()
    for group in ('mining','habitation','research'):
        for level in ('upper','lower','upper_intact','lower_intact'):
            path=DATA/f'worldgen/template_pool/asteroid_belt/{group}/{level}.json'
            pool=json.loads(path.read_text(encoding='utf8'))
            for entry in pool['elements']:
                element=entry['element']
                if 'location' not in element:continue
                name=element['location'].rsplit('/',1)[1]
                key=f'asteroid_belt/{group}/{name}'
                enlarged=f'asteroid_belt/{group}/ii/{name}'
                if key not in cache:
                    extend_module(DATA/f'structures/{key}.nbt',DATA/f'structures/{enlarged}.nbt')
                    cache.add(key)
                element['location']='sdbf:'+enlarged
            write(path,pool)
    print('extended asteroid modules',len(cache),flush=True)


def neighbourhood(m,x,z,job):
    """Secondary arcades connect residential towers to the two main concourses."""
    s=1 if z>0 else -1
    B,P=m.box,m.put
    lane(m,x,3*s,x,31*s,0,SUN)
    m.platform(x,0,z,9,11,SUN)
    m.cabin(x,0,z,8,10,SUN,WHITE,h=8)
    if job=='garden':
        for i,j in POINTS:
            palm(m,x+4*i,0,z+5*j)
            B(x+3*i,1,z+j*2,x+6*i,1,z+j*2,'spruce_stairs',facing='north' if j>0 else 'south')
    elif job=='gym':
        B(x-6,0,z-9,x+6,0,z+9,'spruce_planks')
        m.edge(x-5,0,z-8,x+5,0,z+8,WHITE)
        m.disk(x,0,z,3,SUN,2)
        B(x-5,0,z,x+5,0,z,WHITE)
        for j in (-1,1):
            B(x-2,4,z+j*9,x+2,6,z+j*9,WHITE)
            P(x,4,z+j*8,'orange_stained_glass')
            B(x-1,7,z+j*9,x+1,8,z+j*9,STEEL)
    elif job=='shops':
        for i,j in POINTS:
            u,v=x+4*i,z+5*j
            B(u,1,v-2,u,1,v+2,'spruce_planks')
            B(u,4,v-2,u+3*i,4,v+2,'orange_wool' if i==j else 'cyan_wool')
            for k in [-2,2]:B(u,2,v+k,u,4,v+k,STEEL)
            P(u+2*i,1,v,('loom' if j<0 else 'crafting_table') if i<0 else ('smoker' if j<0 else 'composter'))
            P(u,2,v,'flower_pot' if j>0 else 'melon')
    else:
        for i in (-1,1):
            for j in (-7,-2,3,8):
                B(x+i*4,1,z+j,x+i*7,2,z+j,'bookshelf')
                B(x+i*4,3,z+j,x+i*7,3,z+j,'spruce_slab')
            m.bench(x+i*5,1,z-5)
        P(x,1,z+5,'lectern',facing='north')

def annexes(m,kind,a,b):
    B,P=m.box,m.put
    if kind=='habitat':
        for (i,j),job in zip(POINTS,['garden','gym','shops','library']):
            neighbourhood(m,26*i,17*j,job)
    elif kind=='farm':
        for i,j in POINTS:
            u,v=22*i,18*j
            m.platform(u,0,v,4,5,LEAF)
            m.tank(u,1,v,4,16,LEAF,'lime_stained_glass' if j>0 else HOUSING)
            B(u,15,v,u,15,b*j,PIPE,axis='z')
            B(u,6,b*j,u,15,b*j,PIPE)
            B(u+3*i,1,v,u+5*i,1,v,STEEL)
    elif kind=='polar':
        # Paired hoists above the cold store, and a broken roll-up door on the rover shed.
        for x in [-a-8,-a+8]:
            for j in (-1,1):B(x,10,-b+5*j,x,21,-b+5*j,RED)
            for y in (15,21):B(x,y,-b-5,x,y,-b+5,STEEL)
            B(x,11,-b,x,20,-b,'chain')
        B(-a-8,21,-b,-a+8,21,-b,RED)
        B(a-9,1,-b-12,a-5,5,-b-12,'air')
        B(a-9,6,-b-12,a-5,7,-b-12,RUST)
        B(a-10,0,-b-14,a-4,0,-b-10,DARK)
        for x in (a-10,a-4):B(x,0,-b-14,x,0,-b-10,STRIPE)
    else:
        for i in (-1,1):
            u,v=a+8*i,-b
            B(u-4,10,v-5,u+4,10,v+5,WHITE)
            for h in range(7):
                m.disk(u,11+h,v,5-h//2,'light_blue_stained_glass',max(0,4-h//2))
            m.disk(u,18,v,2,STEEL)
            P(u,19,v,SEA)
