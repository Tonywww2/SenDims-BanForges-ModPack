"""A public moon terminal, a rail head on Mars and two multi-deck stations."""
from craft import *
from industry import LUNAR,RAPTOR,CRAWLER,RED

def terminal(m,mars=False):
    B,P=m.box,m.put
    trim=RED if mars else 'blue_terracotta'
    stone=MARS if mars else MOON
    half=43 if mars else 61
    width=94 if mars else 116
    front=72 if mars else 94
    cargo=width-24
    tower=half-6
    z0=front-20
    # A vaulted atrium with open trusses, skylights and twin luggage conveyors.
    B(-21,8,z0-12,21,11,z0+12,'air')
    for dx in range(-22,23):
        rise=10+round(11*(1-(abs(dx)/22)**1.8))
        for z in range(z0-13,z0+14):
            P(dx,rise,z,GLASS if (dx+1)%8 not in (0,1) else WHITE)
            if abs(dx)==22:B(dx,9,z,dx,rise,z,STEEL)
            if (z-z0)%6==0:
                B(dx,rise-1,z,dx,rise+1,z,WHITE if not mars else trim)
                if dx%10==0:P(dx,rise-2,z,SEA)
        for s in (-1,1):
            B(dx,9,z0+s*13,dx,rise,z0+s*13,PANEL)
            if dx%6==0:B(dx,9,z0+s*13,dx,rise,z0+s*13,STEEL)
    for s in (-1,1):
        u=14*s
        # The exposed back of the arch is visible from both the ground and the catwalk.
        rib(m,(u,11,z0-4),(s*7,16,z0-4),WHITE)
        rib(m,(s*7,16,z0-4),(0,18,z0-4),trim)
        for x in (-4,4):
            B(u+x,1,z0+4,u+x,1,z0+6,STEEL)
            P(u+x,2,z0+5,'spruce_slab',type='bottom')
        for dz in (4,6):B(u-3,1,z0+dz,u+3,1,z0+dz,FRAME)
        B(u-3,1,z0+5,u+3,1,z0+5,'black_concrete')
        P(u-2,2,z0+4,'brown_terracotta')
        P(u-1,2,z0+4,'dark_oak_slab',type='bottom')
        P(u+3,2,z0+6,'gray_wool')
        B(u,1,z0-4,u,13,z0-4,FRAME)
        P(u,6,z0-4,LAMP)
        rib(m,(u,11,z0-4),(s*21,11,z0-4),WHITE)
        # Front canopies sweep down to the taxi stands.
        for k in range(0,21,5):
            v=s*(7+k)
            B(v,1,front-4,v,7,front-4,STEEL)
            rib(m,(v,6,front-4),(v,11,front-11),trim)
            P(v,5,front-4,SEA)
        for z in range(front-11,front-1):
            y=7+(front-2-z)//2
            B(4*s,y,z,27*s,y,z,GLASS if z%4 else trim)
        B(s*3,0,z0-13,s*3,0,front,trim)
        B(s*31,0,33,s*31,0,z0-12,trim)
    # A winged shuttle for the passenger terminal and a launch vehicle for freight.
    # Both have a matching pair of floor chevrons leading towards security.
    for s in (-1,1):
        for i in range(3):
            for dz in (-5,4):
                P(s*i,0,z0+dz+i,SEA if not i else trim)
        x=4*s
        top=next(y for y in range(15,20) if block(m,x,y,z0-4)==trim)
        B(x,15,z0-4,x,top-1,z0-4,'chain')
    B(-6,7,z0-4,6,13,z0-4,trim)
    B(-5,6,z0-4,5,14,z0-4,DARK)
    silhouette=(
        ('....#....','...###...','...#*#...','...###...','..#####..','..#...#..','....*....')
        if mars else
        ('....*....','....#....','...###...','.#######.','##..#..##','....#....','...###...')
    )
    for dy,row in enumerate(silhouette):
        for dx,pixel in enumerate(row):
            if pixel!='.':P(dx-4,13-dy,z0-4,SEA if pixel=='*' else WHITE)
    B(-6,0,front-5,6,0,front,stone)
    steps_to_ground(m,0,front+1,'south',stone)
    arrivals(m,front,trim,mars)
    # Northbound departure lane. Both aprons have a continuous route back to arrivals.
    for x in (-half+18,0,half-18):
        B(x-2,0,-51,x+2,0,-38,DARK)
        for j in (-2,2):
            for z in range(-50,-37,4):P(x+j,0,z,SEA)
        if not mars:B(x-2,0,-74,x+2,0,-65,DARK)
    for s in (-1,1):
        u=cargo*s
        B(u-4,0,41,u+4,0,44,STEEL)
        steps_to_ground(m,u,45,'south',stone,10)
        # Keep a clear combat lane between the two freight cranes.
        B(u-13,1,4,u+13,5,8,'air')
        B(u-13,0,7,u+13,0,7,BRASS)
        for k in range(-11,12,5):
            P(u+k,0,7,LAMP)
        m.guard(u+9,1,7,RAPTOR if mars else LUNAR)
        B(u-14,15,23,u+14,15,27,STRIPE)
        B(u-14,16,23,u-14,18,23,'air')
        for j in (-1,1):
            rib(m,(u+14*j,8,15),(u+8*j,14,15),STRIPE)
            B(u+14*j,15,15,u+14*j,15,34,STEEL)
            P(u+14*j,16,34,SEA)
        m.ladder(u-14,1,23,15)
        # A narrow maintenance path makes the crane shortcut optional.
        gantry(m,u,11,6,u,24,trim,1)
        m.ladder(u+2,10,23,15)
        B(u,11,22,u+2,11,22,STEEL)
        B(u+2,11,22,u+2,11,23,STEEL)
        B(u+2,11,23,u+2,15,23,'ladder',facing='north')
        B(u+2,16,23,u+2,18,23,'air')
        gantry(m,u,11,6,tower*s,6,trim,2)
        B(u-2,12,4,u+2,14,8,'air')
        for x in [s*(half+3),s*(cargo-3)]:
            for z in (4,8):
                B(x,0,z,x,10,z,FRAME)
                m.foot(x,-1,z,FRAME)
                P(x,8,z,LAMP)
    # An uninterrupted high line above the security hall. A six-block-deep transfer gallery
    # opens over the luggage floor, leaving the original long walk and side gates intact.
    gantry(m,-tower,11,6,tower,6,trim,2)
    for i in (-1,1):
        B(i*2,1,6,i*2,10,6,STEEL)
        P(i*2,7,6,SEA)
    B(-8,8,11,8,10,18,'air')
    for x in range(-8,9):
        y=10+round((8-abs(x))*.6)
        B(x,y,11,x,y,18,GLASS if x%4 else WHITE)
        B(x,8,18,x,y,18,PANEL)
        B(x,9,11,x,y,11,PANEL)
    flight(m,0,0,18,11,'north',trim)
    B(-2,11,5,2,11,7,STEEL)
    B(-2,12,4,2,16,8,'air')
    # The old wall supports the original ladder to the control cab.
    B(tower-4,16,9,tower+4,16,13,STEEL)
    flight(m,tower,11,7,5,'south',trim)
    B(tower-1,17,12,tower+1,20,13,'air')
    B(tower-7,16,12,tower-4,16,21,STEEL)
    B(tower-4,17,15,tower-4,19,17,'air')
    # Hangar loft: reachable by ladder from the repair bay and by the apron catwalk.
    x=-cargo
    B(x-14,8,-37,x-9,8,-9,STEEL)
    for v in (-37,-21,-10):
        B(x-14,1,v,x-14,7,v,FRAME)
        P(x-14,7,v,SEA)
    B(x-14,9,-37,x-9,11,-9,'air')
    m.ladder(x-9,1,-31,8)
    gantry(m,x-11,8,-10,x-11,6,trim,2)
    B(x-13,9,-11,x-9,11,-4,'air')
    B(x-11,8,4,x,8,8,STEEL)
    flight(m,x-5,8,6,3,'east',trim)
    B(x-2,11,4,x+2,11,8,STEEL)
    B(x-2,12,5,x+2,14,7,'air')
    m.guard(x-11,9,-14,CRAWLER)
    m.guard(10,12,6,RAPTOR if mars else LUNAR)
    lift_cache(m,(x+12,1,-35),(x-12,9,-34))
    # Give each port its own skyline. Mars has a long gantry crane and two parked ore trains,
    # the Moon has twin departure arches and beacons to separate the concourses.
    if mars:
        u=cargo
        for dx in (-19,19):
            for z in (-39,-16,3):
                B(u+dx,1,z,u+dx,19,z,FRAME)
                B(u-20,19,z,u+20,20,z,RED)
                P(u+dx,21,z,LAMP)
                rib(m,(u+dx,12,z),(u+dx//2,19,z),STRIPE)
            B(u+dx,20,-39,u+dx,20,4,RUST)
        B(u,20,-39,u,20,4,STRIPE)
        B(u,6,-27,u,20,-27,'chain')
        B(u-3,5,-27,u+3,5,-27,STEEL)
        for s in (-1,1):
            for k in (-33,-22,-11):
                v=-cargo+s*20
                B(v-1,1,k,v+1,1,k+7,FRAME)
                B(v-1,2,k,v+1,3,k+7,RED)
                B(v,3,k+1,v,3,k+6,'ad_astra:mars_stone')
                for z in (k+1,k+6):P(v,2,z,STEEL)
    else:
        for j in (-1,1):
            u=24*j
            for z in (35,53):
                for dx in (-6,6):
                    B(u+dx,0,z,u+dx,16,z,WHITE)
                    if z==53:m.foot(u+dx,-1,z)
                    rib(m,(u+dx,16,z),(u,21,z),WHITE)
                    P(u+dx,14,z,SEA)
                B(u-8,0,z,u+8,0,z,FLOOR)
            B(u,21,35,u,21,53,trim)
            B(u-6,16,35,u-6,16,53,trim)
            B(u+6,16,35,u+6,16,53,trim)
            for z in range(36,53,3):
                for dx in (-6,6):rib(m,(u+dx,16,z),(u,21,z),GLASS)
            B(u-7,0,35,u+7,0,58,FLOOR)
            for dx in (-3,3):B(u+dx,0,35,u+dx,0,58,trim)
            for z in (33,60):B(u-2,1,z,u+2,4,z,'air')
            for dx in (-6,6):
                for z in (39,50):m.foot(u+dx,-1,z,FRAME)
    return m


def arrivals(m,front,trim,mars):
    """Large illuminated gate for the passenger hall. Side bays are legible from either curb."""
    B,P=m.box,m.put
    z=front-6
    flame='orange_concrete' if mars else 'cyan_concrete'
    B(-4,1,z-1,4,5,z+2,'air')
    B(-3,6,z-1,3,6,z+2,'air')
    B(-5,0,z-1,5,0,front,STEEL)
    B(-2,0,z-1,2,0,front,WHITE)
    for i in (-1,1):
        x=i*5
        B(x,1,z,x,7,z+3,WHITE)
        B(x,1,z+4,x,5,z+4,trim)
        B(x,2,z+4,x,4,z+4,SEA)
        B(4*i,6,z,5*i,7,z+4,flame)
        B(3*i,0,z-1,3*i,0,front,flame)
        B(i*6,8,z+3,i*9,8,z+3,WHITE)
        rib(m,(x,4,z+4),(x,7,z+6),trim)
        # The braces carry the canopy up to the glazed entrance arch.
        B(i*4,8,z+2,i*4,11,z+2,WHITE)
        rib(m,(i*4,11,z+2),(0,15 if not mars else 12,z+2),trim)
        rib(m,(i*4,11,z+1),(0,15 if not mars else 12,z+1),WHITE)
        B(i*3,8,z+3,i*3,9,z+3,'chain')
        P(i*3,10,z+3,STEEL)
        P(i*3,9,z+3,LAMP)
        # Two weathered side canopies lead to the departure counters and the cargo lane.
        x=i*24
        B(x-2,1,z-3,x+2,4,z+1,'air')
        B(x-3,0,z-3,x+3,0,front,STEEL)
        B(x-1,0,z-3,x+1,0,front,trim)
        B(x-3,5,z,x+3,5,z+3,flame)
        for j in (-3,3):
            B(x+j,1,z+1,x+j,5,z+1,WHITE)
            P(x+j,3,z+2,SEA)
            P(x+j,1,z+3,STEEL)
    B(-5,7,z,5,7,z+6,trim)
    B(-4,7,z+5,4,7,z+6,WHITE)
    B(-3,7,z+5,3,7,z+5,SEA)
    for x in range(-3,4):
        upper=15-abs(x) if not mars else 12
        B(x,8,z+2,x,upper-1,z+2,GLASS)
        P(x,upper,z+2,flame if abs(x)>1 else WHITE)
    B(-4,10,z+3,4,10,z+3,trim)
    B(-4,10,z+2,4,10,z+2,WHITE)
    # Scraped tarmac, a disused boarding ramp and a missing pane at the back of the clerestory.
    for i in (-1,1):
        for k in range(3):
            u=i*(8+k*2)
            B(u,0,z-9,u,0,z-6,STEEL if k%2 else RUST)
            P(u,0,z-8,BRASS)
    for x in (-10,-9,-8):
        h=10+round(11*(1-(abs(x)/22)**1.8))
        B(x,h,z-23,x,h,z-22,'air')
        P(x,h,z-24,RUST)
    B(-10,12,z-24,-10,17,z-24,'chain')
    P(-10,11,z-24,'red_stained_glass')


def orbitals(m,plant):
    B,P=m.box,m.put
    stripe='yellow_concrete' if plant else 'orange_concrete'
    # A second, open staircase runs along the outside of the lift. Gravity assists optional skips.
    for idx in range(7):
        y=11*idx
        side=-1 if idx%2==0 else 1
        B(7*side-2,y,-18,7*side+2,y,-6,STEEL)
        B(7*side-1,y,-18,7*side+1,y,-5,FLOOR)
        B(7*side,y,-16,5*side,y,-16,FLOOR)
        B(7*side-1,y+1,-17,7*side+1,y+3,-6,'air')
        for j in (-17,-11):
            P(9*side,y+1,j,SEA)
            if idx<6:B(9*side,y+2,j,9*side,y+11,j,FRAME)
        if idx<6:flight(m,side*5,y,-16,11,'east' if side<0 else 'west',stripe)
    for s in (-1,1):
        B(s*10,0,-18,s*10,66,-18,FRAME)
        for h in range(0,67,11):
            P(s*10,h+1,-18,stripe)
            B(s*10,h,-18,s*9,h,-16,STEEL)
        for t in range(3):
            h=22*t
            rib(m,(s*10,h+1,-18),(-s*10,h+21,-18),FRAME)
    # Re-open the old ladder after the transfer decks have been connected.
    m.ladder(0,1,-8,66)
    if plant:
        for s in (-1,1):
            x=s*45
            # Hollow turbine casings. A high catwalk links the two banks.
            B(x-10,57,-9,x+10,59,-7,'air')
            B(x-10,57,7,x+10,59,9,'air')
            B(x-11,62,-8,x+11,62,8,FRAME)
            B(x-10,62,-6,x+10,62,6,STEEL)
            B(x-7,62,-4,x+7,62,4,'air')
            for i,j in POINTS:
                B(x+9*i,56,4*j,x+9*i,61,4*j,FRAME)
                P(x+9*i,60,4*j,SEA)
                B(x+9*i,63,4*j,x+9*i,67,4*j,PIPE)
                B(x+9*i,67,4*j,x+9*i,67,8*j,PIPE,axis='z')
            m.ladder(x-8,56,1,62)
            m.guard(x+8,63,-1,CRAWLER)
            for y in (0,22):
                for z in (-9,9):
                    B(s*17-3,y+1,z,s*17+3,y+2,z,'black_concrete')
                    B(s*17-1,y+2,z,s*17+1,y+2,z,stripe)
        lift_cache(m,(51,34,7),(55,63,4))
        # The old nuclear regulator was removed from the centre. Outline it on the upper landing.
        for y in (33,44,55):
            for radius in (10,11):
                hoop(m,0,y+6,0,radius,STEEL if radius==10 else stripe,'y')
            for a,b in POINTS:
                B(a*7,y+1,b*7,a*7,y+9,b*7,'light_blue_stained_glass')
                P(a*7,y+6,b*7,LAMP)
    else:
        # Contrasting berthing collars extend far enough to read from below the ring plane.
        for s in (-1,1):
            x=45*s
            for i in (-1,1):
                z=i*12
                rib(m,(x,55,z),(x-9*s,47,z),STEEL)
                rib(m,(x-9*s,47,z),(x-20*s,54,z),stripe)
                B(x-20*s,54,z,x,54,z,FRAME)
                for dx in (0,10,19):P(x-dx*s,53,z,LAMP)
            # Two detached halves of the docking jaw surround the vacant pad.
            for z in (-12,12):
                rib(m,(x-8,56,z),(x-5,65,z),WHITE)
                rib(m,(x+8,56,z),(x+5,65,z),WHITE)
                B(x-5,65,z,x+5,65,z,stripe)
                P(x,64,z,SEA)
            B(x+9*s,55,-3,x+13*s,55,3,FLOOR)
            B(x+12*s,56,-2,x+12*s,59,2,GLASS)
        for s in (-1,1):
            x=45*s
            for j in (-1,1):
                B(x+j*10,31,-8,x+j*10,32,8,FRAME)
                B(x+j*10,30,-7,x+j*10,30,7,STEEL)
        B(-48,37,4,-42,37,4,GLASS)
        P(-45,37,4,SEA)
    return m
