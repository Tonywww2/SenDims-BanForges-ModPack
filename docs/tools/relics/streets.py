"""Regional finishes and alternate routes for the former colonies."""
from craft import *
from industry import LUNAR,RAPTOR,CRAWLER,RED

def borough(m,kind):
    B,P=m.box,m.put
    a,b,trim={
        'habitat':(51,34,'orange_terracotta'),
        'field_lab':(42,28,'cyan_concrete'),
        'farm':(46,30,'green_terracotta'),
        'polar':(40,29,'blue_terracotta')
    }[kind]
    mars=kind=='polar'
    stone=MARS if mars else MOON
    # A clear axis below the skylight and horseshoe gallery above the returning traffic.
    for s in (-1,1):
        B(s*9,7,-9,s*14,7,9,FLOOR)
        B(s*9,8,-9,s*9,8,9,GLASS)
        B(s*9,7,-10,s*9,7,10,trim)
        for j in (-8,-3,3,8):
            P(s*9,8,j,SEA)
            B(s*12,1,j,s*12,6,j,FRAME)
            P(s*12,5,j,LAMP)
        # Approach stairs adapt to the local surface instead of trenching 12 blocks into high ground.
        u=(a+5)*s
        erase(m,u+s,-14,4,u+s*5,0,16)
        steps_to_ground(m,u+3*s,4,'south',stone)
        B(u+2*s,0,-3,u+5*s,0,3,STEEL)
        B(u+5*s,1,-3,u+5*s,2,3,trim)
        B(u+3*s,1,-3,u+3*s,4,-3,WHITE)
        P(u+3*s,5,-3,SEA)
        # Directional floor seams are interrupted at the public crossing.
        B(s*3,0,0,s*(a-6),0,0,trim)
        for k in range(6,a-6,6):
            P(s*k,0,0,SEA)
            P(s*(k-1),0,1,trim)
            P(s*(k-1),0,-1,trim)
        for j in (-1,1):
            x,z=a*s,b*j
            if kind!='farm':
                B(x-12,1,z+j*13,x-5,1,z+j*13,stone)
                B(x+5,1,z+j*13,x+12,1,z+j*13,stone)
            for idx in (5,10):
                P(x-idx,0,z-j*14,trim)
                P(x+idx,0,z-j*14,trim)
            # Missing facade panels are small and stay above eye height.
            if s!=j and kind!='farm':
                B(x+7,4,z+j*11,x+8,4,z+j*11,RUST)
                P(x+9,3,z+j*11,'cobweb')
    B(-14,7,-10,14,7,-7,FLOOR)
    B(-9,8,-7,9,8,-7,GLASS)
    B(-6,8,-7,-4,8,-7,'air')
    B(4,8,-7,6,8,-7,'air')
    for x in (-5,5):
        flight(m,x,0,0,7,'north',trim)
    # Maintain a three-wide lane around the stairs for the lower path.
    for s in (-1,1):m.ladder(s*13,1,1,7)
    m.guard(11,8,-3,RAPTOR if mars else CRAWLER)
    for z in (-3,3):
        B(-1,0,z,1,0,z,trim)
        P(0,0,z,SEA)
    if kind=='habitat':
        # A faded mural and a roof playground under a half-collapsed garden awning.
        B(-7,2,b-12,-4,6,b-12,'light_blue_terracotta')
        for k in (0,1,2):P(-7+k,k+3,b-12,WHITE)
        B(-7,9,-b-2,-5,9,-b+2,WHITE)
        B(-11,9,-b,-1,9,-b,'red_terracotta')
        for i in (-1,1):
            u,v=26*i,-17
            B(u-8,10,v-10,u+8,10,v+10,trim if i>0 else 'green_terracotta')
            B(u-6,10,v-8,u+6,10,v+8,'lime_stained_glass' if i<0 else SKY)
            for k in (-7,-3,3,7):B(u-7,11,v+k,u+7,11,v+k,WHITE)
        B(-31,10,-21,-27,11,-18,'air')
        m.ladder(-27,1,-12,10)
        B(-27,11,-12,-27,13,-12,'air')
        B(-26,0,17,-26,0,21,WHITE)
        B(-26,0,0,-26,0,9,WHITE)
        B(-26,0,-9,-26,0,-1,'green_terracotta')
        # Wide benches and a small school insignia flank the warm atrium.
        for i in (-1,1):
            P(i*3,1,8,'flower_pot')
            B(i*8,4,-11,i*10,5,-11,trim)
    elif kind=='field_lab':
        # Two secondary tracking fins, triangulated against the main dish.
        for j in (-1,1):
            u,v=a*j,-b
            for i in (-1,1):
                B(u+12*i,10,v-8,u+12*i,21,v-8,STEEL)
                B(u+12*i,18,v-10,u+12*i,18,v-6,trim)
                P(u+12*i,22,v-8,SEA)
            B(u-12,16,v-8,u+12,16,v-8,PIPE,axis='x')
        B(-9,12,-8,9,12,-6,FLOOR)
        B(-7,12,-7,7,12,-7,trim)
        m.bench(-5,8,-9)
        m.sampling_desk(-5,9,-9)
        P(-4,9,-9,'medium_amethyst_bud',facing='up')
        B(-4,1,-b-11,4,4,-b-11,'air')
    elif kind=='farm':
        # A bridge above the common tank gallery leads to an open seed exchange.
        for s in (-1,1):
            B(s*12,2,-2,s*12,6,2,'green_stained_glass')
            for z in range(-6,7,3):
                P(s*11,8,z,'moss_block')
                P(s*11,9,z,'azalea')
        B(-4,8,-10,-1,8,-10,'spruce_planks')
        P(-3,9,-10,'flower_pot')
        for i,j in POINTS:
            x,z=i*a,j*b
            # Give the four former greenhouses related but distinct cap colours.
            tint={(-1,-1):'orange_terracotta',(1,-1):'light_blue_terracotta',(-1,1):'green_terracotta',(1,1):'red_terracotta'}[i,j]
            for k in (-13,13):B(x-3,13,z+k,x+3,13,z+k,tint)
    else:
        B(-4,8,-10,4,8,-10,RED)
        m.sampling_desk(0,9,-10,drive=False)
        # A cold core and a dry core under the same pair of inspection lamps.
        for side,sample in [(-1,'packed_ice'),(1,'ad_astra:mars_stone')]:
            P(3*side,8,-10,STEEL)
            P(3*side,9,-10,sample)
            P(3*side,10,-10,'light_blue_stained_glass')
            P(3*side,11,-10,SEA)
            B(4*side,9,-10,4*side,10,-10,FRAME)
        P(-1,9,-10,'light_gray_carpet')
        P(2,9,-10,'polished_andesite_slab',type='bottom')
        for s in (-1,1):
            B(s*12,1,-b+11,s*12,5,-b+11,'red_terracotta')
            B(s*12,6,-b+11,s*12,12,-b+11,STEEL)
        # Wind scoops and drifts at the lee of each dormitory.
        for i in (-1,1):
            for k in range(4):
                B(i*a-13+k,1,b+13,i*a-7,1+(3-k)//2,b+14,'ad_astra:mars_stone')
            B(i*a+6,13,b+8,i*a+6,20,b+8,PIPE)
            B(i*a+6,19,b+8,i*a+10,19,b+8,RED)
            P(i*a+6,21,b+8,SEA)
    return m

def vault(m):
    """Undergarden. Preserve the upper truss and add a maintenance loop under two suspended bays."""
    B,P=m.box,m.put
    for i in (-1,1):
        # Move outer ties inboard so critical anchors probe the stone over the strong back.
        for j in (-1,1):
            erase(m,46*i,11,26*j,46*i,11,26*j)
            B(33*i,10,26*j,33*i,10,9*j,STEEL)
            m.hanger(33*i,11,12*j,FRAME)
            rib(m,(i*46,1,j*26),(i*36,10,j*26),RUST)
            B(33*i,-6,17*j,33*i,-2,17*j,'yellow_stained_glass')
            P(33*i,-7,17*j,LAMP)
        gantry(m,4*i,-7,0,33*i,0,STRIPE)
        B(4*i,-6,-1,6*i,-3,1,'air')
        B(25*i,-7,-3,35*i,-7,3,STEEL)
        B(24*i,-6,-2,33*i,-4,2,'air')
        m.ladder(31*i,-6,0,0)
        for x in (12,19,27):
            for z in (-2,2):B(i*x,-6,z,i*x,-1,z,'chain')
        # The old upper hanger on the centreline remains exposed above the crossbar.
        for x in (12,16,24):
            P(i*x,1,-3,'undergarden:cracked_depthrock_bricks')
            P(i*x,2,-3,'undergarden:shiverstone')
        B(20*i,1,-3,20*i,5,-3,STRIPE)
    m.sampling_desk(27,2,-23)
    P(28,2,-23,'undergarden:depthrock')
    P(28,3,-23,'yellow_stained_glass')
    return m

def orbital_gardens(m):
    B,P=m.box,m.put
    # Raked solar wings and service braces under the central docking hub.
    for i,j in POINTS:
        for n0 in range(3):
            x=i*(19+n0*9)
            z=j*21
            rib(m,(i*7,36,j*7),(x,37,z),FRAME)
            for k in range(-3,4):
                h=37+(k+3)//2
                B(x+k,h,z-7,x+k,h,z+7,'blue_stained_glass' if k not in (-3,0,3) else STEEL)
                for s in (-1,1):P(x+k,h,z+7*s,'light_gray_concrete')
            B(x,36,z-8,x,36,z+8,FRAME)
        rib(m,(i*13,36,j*10),(i*11,20,j*16),STEEL)
        B(i*11,19,j*16,i*11,19,j*19,FRAME)
        P(i*11,18,j*16,SEA)
    for h in (6,24,42):
        hoop(m,0,h,0,11,'orange_terracotta','y',1)
        for j in (-1,1):
            B(-4,h,10*j,4,h,10*j,STEEL)
            P(0,h,11*j,SEA)
    # Give the return journey through the vertical core a visible landmark at every stop.
    for y in (0,18,36):
        B(-3,y,2,3,y,2,'orange_terracotta')
        for j in (-1,1):P(3*j,y,2,SEA)
    return m
