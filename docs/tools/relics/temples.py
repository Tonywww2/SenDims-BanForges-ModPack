"""Three related sanctuaries. The two hanging ones have a working lower gallery facing the sea."""
from craft import *

def seal(m,x,y,z,r,bright,dark,border):
    m.disk(x,y,z,r+1,border)
    for i in range(-r,r+1):
        for j in range(-r,r+1):
            if i*i+j*j>r*r:continue
            light=i<0
            if i*i+(j+r//2)**2 <= (r//2)**2:light=True
            if i*i+(j-r//2)**2 <= (r//2)**2:light=False
            if not i and abs(j)==r//2:light=not light
            m.put(x+i,y,z+j,bright if light else dark)
    for dx,dz in VECTOR.values():
        m.put(x+(r+1)*dx,y,z+(r+1)*dz,LAMP)

def hanging(style):
    m=Model()
    cloud=style=='cloud'
    wall='smooth_quartz' if cloud else 'smooth_sandstone'
    base='aether:holystone_bricks' if cloud else 'deepslate_bricks'
    post='aether:skyroot_log' if cloud else 'stripped_mangrove_log'
    wood='aether:skyroot_planks' if cloud else OAK
    roof='aether:holystone' if cloud else 'deepslate_tiles'
    ridge='aether:icestone' if cloud else INK
    accent='light_blue_terracotta' if cloud else 'red_terracotta'
    motif='aether:holystone_bricks' if cloud else 'chiseled_polished_blackstone'
    lamps='soul_lantern' if cloud else 'lantern'
    B,P=m.box,m.put
    B(-15,0,-24,15,0,26,base)
    B(-13,0,-23,13,0,24,wood)
    for i in (-1,1):
        B(12*i,0,-21,29*i,0,-4,base)
        B(12*i,0,-3,25*i,0,0,wood)
        B(12*i,0,1,29*i,0,18,base)
        B(27*i,0,-6,29*i,0,3,wood)
        B(15*i,1,-23,15*i,1,-18,post)
        for k in (-22,-2,18):
            B(15*i,1,k,15*i,9,k,post)
            B(15*i,9,k,15*i,9,18,wood)
        # The high brace crosses the roof of the occupied halls without splitting the main court.
        B(-15,10,i*17,15,10,i*17,post)
        B(-15,10,0,15,10,0,post)
        B(i*15,10,-20,i*15,10,21,ridge)
        for j in (-1,1):
            x,z=i*15,j*17
            B(x,10,z,x,11,z,base)
            m.hanger(x,12,z,post)
            rib(m,(i*27,1,j*13),(i*15,10,j*17),wood)
        for z in range(-18,18,5):
            if z not in (-3,2):B(29*i,1,z,29*i,2,z,post)
        B(i*28,1,-2,i*28,1,1,'air')
        B(i*4,1,24,i*4,8,24,post)
        B(i*4,6,22,i*4,6,26,wood)
        P(i*4,5,26,LAMP)
        B(i*4,0,10,i*4,0,24,ridge)
        m.bench(11*i,1,4)
        P(11*i,2,4,'cracked_stone_bricks')
    m.hanger(0,11,0,FRAME)
    B(-8,8,24,8,8,24,ridge)
    B(-7,7,24,7,7,24,post)
    P(0,7,24,motif)
    for s in (-1,1):
        B(7*s,1,22,7*s,4,22,post)
        P(7*s,5,22,lamps)
        B(s*3,0,-22,s*3,0,-2,accent)
    seal(m,0,0,5,6,wall,ridge,accent)

    def hall(x,z,w,d,main=False):
        B(x-w,0,z-d,x+w,0,z+d,wood)
        B(x-w,1,z-d,x+w,6,z+d,'air')
        m.edge(x-w,1,z-d,x+w,5,z+d,wall)
        B(x-w-1,7,z-d-1,x+w+1,7,z+d+1,wood)
        for s in (-1,1):
            for k in range(-w,w+1):
                u,v=x+k,z+s*d
                if k%4==0 or abs(k)==w:B(u,1,v,u,6,v,post)
                elif abs(k)>2:B(u,2,v,u,4,v,'white_stained_glass')
                P(u,6,v,accent)
            B(x-2,1,z+s*d,x+2,4,z+s*d,'air')
            for j in (-1,1):
                u,v=x+s*w,z+j*d
                B(u,1,v,u,7,v,post)
                B(u,5,v,u+s*2,5,v,wood)
                B(u,5,v,u,5,v+j*2,wood)
                P(u+s,4,v,LAMP)
            if not main:B(x+s*w,1,z-1,x+s*w,3,z+1,'air')
            B(x+s*(w-2),1,z-2,x+s*(w-2),1,z+2,accent)
            P(x+s*(w-2),2,z-2,lamps)
            P(x+s*(w-2),2,z+2,'flower_pot')
            B(x+s*3,6,z-1,x+s*3,6,z+1,post)
        # Bracket clusters follow the inverted eave downwards. The ridge has paired horns.
        u0,v0=w+3,d+3
        for step in range(v0+1):
            y=-1-step
            u,v=u0-step,v0-step
            B(x-u,y,z-v,x+u,y,z+v,roof)
            if v:
                m.edge(x-u,y,z-v,x+u,y,z+v,ridge if step%4==0 else roof)
                if step in (1,5):
                    band='cyan_concrete' if cloud else 'red_terracotta'
                    m.edge(x-u,y,z-v,x+u,y,z+v,band)
            for i,j in POINTS:
                for k in range(max(0,4-step)):
                    P(x+i*(u+k),y-k,z+j*v,ridge)
                    P(x+i*u,y-k,z+j*(v+k),ridge)
                    if k:
                        P(x+i*(u+k-1),y-k,z+j*v,wood)
                        P(x+i*u,y-k,z+j*(v+k-1),wood)
                P(x+i*u,y-1,z+j*v,accent if step%3==0 else ridge)
                if step==1:
                    B(x+i*u,y-3,z+j*v,x+i*u,y-1,z+j*v,'chain')
                    P(x+i*u,y-4,z+j*v,LAMP)
                if step in (1,5):
                    P(x+i*(u-1),y,z+j*v,SEA if cloud else BRASS)
                    P(x+i*u,y,z+j*(v-1),SEA if cloud else BRASS)
        yy=-2-v0
        B(x-u0+v0-2,yy,z,x+u0-v0+2,yy,z,ridge)
        for j in (-1,1):
            P(x+j*(u0-v0+2),yy-1,z,motif)
            B(x+j*3,yy-1,z,x+j*3,yy-3,z,'chain')
            P(x+j*3,yy-4,z,LAMP)
        if main:
            B(x,yy-8,z,x,yy,z,ridge)
            for k,r in [(1,4),(2,3),(3,2),(5,2),(6,1)]:
                m.disk(x,yy-k,z,r,accent if k in (1,5) else roof)
            P(x,yy-9,z,LAMP)
        else:
            B(x-1,1,z-2,x+1,1,z-2,wood)
            P(x,2,z-2,motif)
            m.loot(x-w+1,1,z+d-1,style)
        m.guard(x+2,1,z+2,'aether:cockatrice' if cloud else 'skeleton')
    hall(0,-12,10,7,True)
    for s in (-1,1):
        hall(21*s,9,6,5)
        x,z=21*s,-12
        m.disk(x,0,z,6,wood)
        m.disk(x,0,z,5,ridge,4)
        for i,j in POINTS:
            B(x+4*i,1,z+4*j,x+4*i,6,z+4*j,post)
            P(x+4*i,5,z+4*j,LAMP)
        m.edge(x-4,7,z-4,x+4,7,z+4,wood)
        for k in range(6):m.disk(x,-1-k,z,7-k,roof if k%3 else ridge)
        B(x,-9,z,x,-6,z,'chain')
        P(x,-10,z,LAMP)
        P(x,1,z,motif)
        P(x,2,z,lamps)
    # The lower moon-viewing gallery is reached by stairs or a second maintenance ladder.
    B(-16,-7,19,16,-7,26,wood)
    B(-16,-7,20,16,-7,20,accent)
    for x in (-15,-10,0,10,15):
        for z in (19,26):
            B(x,-7,z,x,0,z,post)
            P(x,-4,z,LAMP)
    for z in (19,26):B(-16,-6,z,16,-6,z,ridge)
    B(-13,-5,26,-1,-5,26,'air')
    flight(m,-8,-7,22,7,'east',post,3,'dark_oak_stairs' if not cloud else 'aether:skyroot_stairs')
    m.ladder(14,-6,21,0)
    m.loot(-13,-6,21,style)
    m.guard(-5,-6,24,'aether:cockatrice' if cloud else 'skeleton')
    # The court and the altar remain upright. The centre aisle divides around the incense table.
    B(-3,1,-13,3,1,-13,wood)
    for i in (-1,1):
        P(i*3,2,-13,lamps)
        B(i*6,1,-17,i*6,1,-9,'bookshelf')
        B(i*6,2,-17,i*6,2,-9,'spruce_slab')
        for z in (-16,-12,-10):P(i*6,1,z,accent)
        B(i*4,1,-11,i*4,1,-9,'light_blue_carpet' if cloud else 'red_carpet')
        # The sea-facing landing projects beyond the inverted roofs. Its centre is clear for a drop.
        B(i*3,-7,26,i*3,-7,32,ridge)
        B(i*3,-6,31,i*3,-3,31,post)
        P(i*3,-2,31,SEA if cloud else LAMP)
        B(i*3,-6,27,i*3,-6,30,accent)
        B(i*3,-8,31,i*3,-10,31,'chain')
        P(i*3,-11,31,SEA if cloud else LAMP)
        rib(m,(i*3,-8,32),(i*3,-10,23),wood)
        rib(m,(i*3,-10,23),(i*3,-8,19),wood)
        B(i*3,-7,19,i*3,-7,26,wood)
        # Aether wind vanes fan out over the sides. The acid station instead hung a row of
        # three warm lamps below its lintel.
        if cloud:
            for n0 in range(9):
                x=i*(27+n0)
                h=3+n0//2
                z=-12+n0
                B(x,h,z-4,x,h,z+3-n0//2,wood if n0 in (0,4,8) else wall)
                P(x,h,z-4,ridge)
                P(x,h,z+3-n0//2,ridge)
                if n0%4==0:
                    B(x,h-3,z,x,h-1,z,'chain')
                    P(x,h-4,z,SEA)
            rib(m,(i*25,6,-12),(i*35,7,-4),post)
            rib(m,(i*25,0,-9),(i*35,7,-4),base)
            for z in (-4,3,12):
                B(i*28,0,z,i*28,4,z,post)
                P(i*28,5,z,SEA)
            B(i*27,5,-4,i*27,5,12,wood)
        else:
            for k in (10,17):
                B(i*k,-2,18,i*k,-5,18,'chain')
                P(i*k,-6,18,LAMP)
            for z in (-19,-8):
                B(i*19,2,z,i*19,5,z,post)
                B(i*19,5,z,i*23,5,z,wood)
                B(i*20,2,z,i*22,4,z,'red_wool')
                P(i*21,3,z,BRASS)
                B(i*19,1,z,i*19,1,z,base)
    P(0,2,-13,'flower_pot')
    B(-2,-7,26,2,-7,32,wood)
    B(-2,-6,26,2,-3,32,'air')
    B(-2,-7,32,2,-7,32,accent)
    P(0,-7,29,SEA if cloud else LAMP)
    if not cloud:
        B(0,-8,32,0,-12,32,'chain')
        P(0,-13,32,LAMP)
    # Twin gaps leave the central practice court and the outer beams visible from below.
    for s in (-1,1):
        for i in range(3):
            P(s*(5+i),0,16-i,accent if i==1 else ridge)
        P(s*5,-7,24,SEA if cloud else LAMP)
    return m


def waterside(m):
    B,P=m.box,m.put
    # Open all four covered corners and connect each threshold without a raised rail in the middle.
    for a,b in POINTS:
        u,v=50*a,52*b
        B(u-2,0,v-2,u+2,0,v+2,WOOD)
        B(u-2,1,v-2,u+2,4,v+2,'air')
        for k in (18,30,42):
            for i in (-1,1):
                P(u+i*3,4,b*k,LAMP)
                P(k*a,4,v+i*3,LAMP)
            B(u-3,5,k*b,u+3,5,k*b,WOOD)
            B(k*a,5,v-3,k*a,5,v+3,WOOD)
        # Wind chimes and small idling skiffs in the open water.
        x,z=36*a,32*b
        for j in (-1,1):
            B(x+j*2,0,z-5,x+j*2,0,z+5,WOOD)
        B(x-1,0,z-6,x+1,0,z+6,WOOD)
        for j in (-5,0,5):B(x-2,1,z+j,x+2,1,z+j,BEAM)
        B(x,2,z,x,7,z,BEAM)
        B(x,7,z-2,x,7,z+3,WOOD)
        B(x,3,z+1,x,6,z+3,'cyan_wool')
        B(x,4,z+1,x,5,z+1,'white_wool')
        for j in (-4,4):m.foot(x,-1,z+j,BEAM)
        # Stepping stones give a second, exposed line between the cloister and inner court.
        for t in range(1,6):
            i=round(22+t*4.7)
            zz=round(21+t*2.2)
            if t==3:continue
            m.disk(i*a,0,zz*b,2,'mossy_stone_bricks')
            P(i*a,0,zz*b,BLUE if t%2 else 'moss_block')
            m.foot(i*a,-1,zz*b,BEAM)
    # The open porch faces a two-branch landing at the water, with no wall across the axis.
    for s in (-1,1):
        for i in range(5):
            x=s*(6+i)
            B(x,0,63,x,0,64,WOOD)
            B(x,1,64,x,4,73,'air')
            for z in range(65,74):
                m.mark(x,0,z,f'quay/{z-64}/'+('edge' if i in (0,4) else 'walk'))
        for z in (66,72):
            B(s*11,-1,z,s*11,2,z,BEAM)
            P(s*11,3,z,LAMP)
            m.foot(s*11,-2,z,BEAM)
        B(s*6,0,62,s*6,0,64,WOOD)
        B(s*6,1,62,s*6,9,62,BEAM)
        P(s*6,7,63,LAMP)
        B(s*7,8,62,s*9,8,62,BLUE)
        # Swept eave tips on the freestanding pagoda and both libraries.
    B(-9,9,62,9,9,62,'dark_prismarine')
    B(-8,8,62,8,8,62,BEAM)
    for x,z,floors in ((0,-52,4),(50,0,2),(-50,0,2),(0,52,1)):
        for lev in range(floors):
            r=12-lev
            y=7+lev*9
            for a,b in POINTS:
                u,v=x+a*r,z+b*r
                B(u-a,y-1,v-b,u+a,y-1,v-b,WOOD)
                B(u-a,y-1,v-b,u-a,y-1,v+b,WOOD)
                P(u,y+1,v,BLUE)
                P(u+a,y+2,v+b,BLUE)
                P(u+a,y+1,v+b,BEAM)
                P(u,y,v+b,'dark_prismarine')
                P(u,y-2,v-b,'chain')
                P(u,y-3,v-b,LAMP)
            for s in (-1,1):
                B(x-3,y-1,z+r*s,x+3,y-1,z+r*s,WOOD)
                P(x,y-1,z+r*s,BLUE)
        if z<0:
            # The cloth streamers remain visible through the open lower three levels.
            for k in (0,1,2):
                j=1+9*k
                B(-6,j,z+5,-6,j+4,z+5,BEAM)
                B(-6,j+4,z+5,-3,j+4,z+5,BEAM)
                B(-4,j+1,z+5,-4,j+3,z+5,'cyan_wool')
                P(-4,j+2,z+5,BLUE)
            lift_cache(m,(-4,1,z-5),(-4,28,z-5))
    for x in (-50,50):
        for j in (-1,1):
            B(x-4,1,j*6,x-2,1,j*6,WOOD)
            P(x-3,2,j*6,'flower_pot')
            P(x+5,1,j*6,'lectern',facing='west')
    for x in (-31,31):
        # Moon gates on the bridge axes.
        # The old six-block rhythm of the perimeter fence put a lantern post directly in
        # the middle of each crossing. Part the fence and carry it into the gate jambs.
        u=x-(2 if x>0 else -2)
        B(u,1,-2,u,6,2,'air')
        B(u,5,-3,u,5,3,'air')
        B(u,0,-2,u,0,2,WOOD)
        for s in (-1,1):
            B(u,1,s*4,u,7,s*4,BEAM)
            P(u,3,s*4,LAMP)
            P(u,6,s*4,BLUE)
            B(u,7,s*3,u,7,s*4,WOOD)
            B(u,8,s*2,u,8,s*3,BLUE)
            P(u,8,s,BLUE)
            P(u,9,s,WOOD)
        P(u,9,0,BLUE)
        P(u,8,0,LAMP)
        for q in (x-1,x,x+1):
            hoop(m,q,4,0,5,BLUE if q==x else 'dark_prismarine','x',1)
            B(q,0,-2,q,0,2,WOOD)
            B(q,1,-2,q,6,2,'air')
        for s in (-1,1):
            B(x,0,s*5,x,4,s*5,BEAM)
            m.foot(x,-1,s*5,BEAM)
    seal(m,0,0,10,7,'calcite',BLUE,'dark_prismarine')
    # A trail through one library, then high into the tower. Either cloister is a route home.
    B(-55,2,11,-55,6,11,'cyan_wool')
    B(-54,3,11,-54,6,11,'cyan_wool')
    B(-56,7,11,-53,7,11,BEAM)
    m.guard(-46,10,2,'stray')
    m.guard(5,28,-49,'stray')
    return m
