"""Related structures on either side of the End, and the wax sorting houses."""
from craft import *
from industry import CRAWLER

def observatory(kind):
    m=Model()
    B,P=m.box,m.put
    inside=kind=='parallax'
    deck='polished_blackstone_bricks' if inside else 'end_stone_bricks'
    frame='polished_basalt' if inside else 'purpur_block'
    trim='crying_obsidian' if inside else 'purple_terracotta'
    lens='purple_stained_glass' if inside else 'magenta_stained_glass'
    # Each axis has a second, shorter sight line. The inner instrument is offset by a quarter turn.
    for k in range(-20,21):
        w=6 if abs(k)>13 else 10 if abs(k)<9 else 4
        B(-w,0,k,w,0,k,deck)
        for i in (-1,1):
            P(i*w,0,k,frame)
            if k%6==0:m.foot(i*w,-1,k,deck)
        if k%5==0:P(0,0,k,SEA)
    for s in (-1,1):
        B(s*2,0,-20,s*2,0,20,frame)
        B(s*7,0,-6,s*16,0,6,deck)
        for z in (-4,4):
            B(s*14,1,z,s*14,6,z,frame)
            m.foot(s*14,-1,z,deck)
            P(s*14,5,z,SEA)
        B(s*11,6,-5,s*16,6,5,deck)
        B(s*11,7,-5,s*16,7,-5,frame)
        P(s*15,8,-5,'end_rod')
        m.ladder(s*12,1,3,6)
        for z in (-16,16):
            B(s*5,1,z,s*5,5,z,frame)
            P(s*5,6,z,'end_rod')
            m.foot(s*5,-1,z,deck)
    R=14 if inside else 12
    for z in (-2,-1,0,1,2):
        hoop(m,0,R+1,z,R,frame if abs(z)!=1 else lens,'z',2)
        B(-6,0,z,6,2,z,deck)
        B(-3,1,z,3,6,z,'air')
        B(-1,0,z,1,0,z,FLOOR if inside else deck)
    # Sling the sighting lens from the crown, not at ground level.
    B(0,R+5,0,0,2*R,0,'chain')
    hoop(m,0,R+1,0,4,frame,'z',1)
    for i in range(-3,4):
        for j in range(-3,4):
            if i*i+j*j<=12:P(i,R+1+j,0,lens)
    P(0,R+1,0,SEA)
    for x in (-2,0,2):P(x,2*R+2,0,'end_rod')
    for s in (-1,1):
        B(s*12,0,-2,s*12,2,2,deck)
        if inside:
            for x in (-1,0,1):hoop(m,x,9,s*13,8,frame if x else lens,'x',1)
            B(-2,1,s*10,2,5,s*18,'air')
        else:
            for z in (s*12,s*13):hoop(m,0,8,z,7,frame if abs(z)==12 else lens,'z',1)
            B(-2,1,12*s,2,5,13*s,'air')
        B(3*s,1,13*s,4*s,4,13*s,frame)
        B(3*s,1,12*s,3*s,5,12*s,trim)
        # Short hop to the lower crossbar, or use the standing ladder on the other side.
        for k in range(3):
            a,b=s*(6+3*k),s*(7-k*2)
            B(a-1,1+k,b-1,a+1,1+k,b+1,frame)
            P(a,1+k,b,SEA)
            B(a,0,b,a,k,b,deck)
            m.foot(a,-1,b,deck)
    B(-12,6,-6,12,6,-4,deck)
    for i in (-1,1):
        B(i*9,0,-5,i*9,6,-5,frame)
        rib(m,(i*9,2,-5),(i*6,5,-5),frame)
        m.guard(i*6,1,i*4,'endermite')
    B(-11,7,-5,11,7,-5,'air')
    m.loot(15,7,1,kind)
    m.loot(-4,1,-19,kind)
    if inside:
        m.guard(-9,7,-4,'enderman')
        # Fragments of the outer lens are still embedded in the far landing.
        for i,j in ((3,-16),(4,-16),(5,-17),(-5,16),(-4,17)):
            P(i,0,j,'purple_stained_glass')
    steps_to_ground(m,0,21,'south','end_stone',8)
    return m

def apiary():
    m=Model()
    B,P=m.box,m.put
    comb='the_bumblezone:porous_honeycomb_block'
    wax='the_bumblezone:ancient_wax_bricks'
    amber='yellow_stained_glass'
    ribs='brown_terracotta'
    # Clipped hexagons with descending eaves. Narrow sample rooms flank a clear central well.
    for j,(x,z) in enumerate([(0,0),(-12,0),(12,0),(-6,-10),(6,-10),(-6,10),(6,10)]):
        top=14 if not j else 8 if j in (3,4) else 6
        for dz in range(-6,7):
            w=6-max(0,abs(dz)-2)
            for dx in range(-w,w+1):
                u,v=x+dx,z+dz
                rim=abs(dx)==w or abs(dz)==6
                if not j or block(m,u,0,v)=='air':
                    P(u,0,v,comb if not rim else ribs)
                if rim:
                    B(u,1,v,u,top-1,v,amber if dz%5 or abs(dx)<w else wax)
                    P(u,1,v,wax)
                else:B(u,1,v,u,top-1,v,'air')
                P(u,top,v,wax if rim else amber)
                if rim:P(u,top+1,v,ribs)
        m.foot(x,-1,z,wax)
        if j:
            for s in (-1,1):
                B(x+3*s,1,z-1,x+3*s,1,z+1,'honeycomb_block')
                P(x+3*s,2,z,'flower_pot')
        else:
            for h in range(2,7):m.disk(0,top+h-1,0,8-h,wax if h%2 else amber,max(0,7-h))
            m.disk(0,top+6,0,2,LAMP)
    for s in (-1,1):
        B(-17,1,-1,17,4,1,'air')
        B(s*6,1,-16,s*6,4,16,'air')
        B(s*6-2,1,-16,s*6+2,4,16,'air')
        for z in (-10,10):
            B(-10,1,z-1,10,4,z+1,'air')
            B(-9,0,z-1,9,0,z+1,comb)
            B(s*6-2,0,z,s*6+2,0,0,comb)
        for j in (-1,1):
            B(s*15,1,j*4,s*15,6,j*4,ribs)
            m.foot(s*15,-1,j*4,wax)
            P(s*15,5,j*4,LAMP)
        P(s*3,0,0,SEA)
    # Perforated raised sorting floor crossing the well.
    B(-12,6,-2,12,6,2,wax)
    B(-12,7,-1,12,10,1,'air')
    B(-3,6,-2,3,6,2,'air')
    B(-4,6,2,4,6,4,wax)
    for s in (-1,1):
        B(10*s,6,0,15*s,6,4,wax)
        m.ladder(14*s,1,2,6)
        B(14*s,7,2,14*s,10,2,'air')
        P(s*5,6,0,LAMP)
    B(-11,7,2,-7,7,2,'honeycomb_block')
    B(-10,6,1,-8,6,2,wax)
    # Amber paving leads between the six collection cells. Use dressed stone only on paths
    # to distinguish their clearances from the crystal formations in unoccupied side bays.
    for x in range(-16,17):
        for z in range(-14,15):
            axial=abs(z)<=1 or abs(abs(x)-6)<=1 or (abs(x)<=10 and abs(abs(z)-10)<=1)
            crossing=abs(x)<=2 and abs(z)<=2
            if axial or crossing:
                if block(m,x,0,z) in (comb,ribs,wax):
                    P(x,0,z,'cut_red_sandstone' if 0 in (x,z) or abs(x)==6 else 'smooth_sandstone')
            if abs(x)<=13 and -1<=z<=4 and block(m,x,6,z)==wax and block(m,x,7,z)=='air':
                P(x,6,z,'cut_red_sandstone' if z==0 else 'smooth_sandstone')
    for s in (-1,1):
        m.guard(12*s,1,0,'the_bumblezone:honey_slime')
    m.loot(-10,7,1,'hive')
    m.loot(8,1,13,'hive')
    m.guard(0,1,2,'the_bumblezone:rootmin')
    m.guard(7,7,0,'the_bumblezone:rootmin')
    return m
