from blocks import *

def gallery(variant=0):
    m=Model()
    # Rail spurs have open faces to expose native ore, alternating refuges and a return loop.
    B,P=m.box,m.put
    def run(x,z,X,Z):
        along=x==X
        for t in span(x+z,X+Z):
            a,b=(x,t-x) if along else (t-z,z)
            for j in range(-2,3):
                u,v=(a+j,b) if along else (a,b+j)
                B(u,1,v,u,4,v,'air')
                P(u,0,v,'dark_oak_planks' if j else TILE)
                if abs(j)==2 and t%8==0:
                    B(u,1,v,u,4,v,'dark_oak_log')
                    P(u,1,v,RUST)
                    m.foot(u,-1,v)
                if t%8==0:P(u,4,v,STEEL)
            if t%16==0:P(a,4,b,LAMP)
            if t%13!=5:P(a,1,b,'rail',shape='north_south' if along else 'east_west')
    run(-40,0,40,0)
    for x in [-24,0,24]:run(x,-27,x,27)
    for z in [-16,16]:run(-24,z,24,z)
    for x,z in [(-24,-16),(24,16),(0,0)]:
        B(x-4,0,z-4,x+4,0,z+4,FLOOR)
        B(x-4,1,z-4,x+4,5,z+4,'air')
        for i,j in POINTS:
            B(x+4*i,1,z+4*j,x+4*i,5,z+4*j,FRAME)
            m.foot(x+4*i,-1,z+4*j)
        m.edge(x-4,5,z-4,x+4,5,z+4,STEEL)
        B(x-4,5,z,x+4,5,z,RUST)
        P(x,5,z,LAMP)
        B(x+2,1,z-3,x+3,1,z-2,'spruce_planks')
        P(x+2,2,z-2,'grindstone')
        P(x-3,1,z+3,'crafting_table')
        if x:m.loot(x-2,1,z+3,'gallery')
        m.guard(x+2,1,z+2,'cave_spider' if x else 'zombie')
    for i in [-1,1]:
        for j in range(4):
            P(i*(10+variant*9),1+j,i*2,'cobweb')
        B(i*32,0,2,i*32,3,2,STRIPE)
        for t in range(4):
            P(i*(13+t),1,1,'gravel' if variant else 'cobblestone')
    return m

def culture():
    m=Model()
    B,P=m.box,m.put
    m.platform(0,0,0,16,20,'light_blue_terracotta')
    m.cabin(0,0,0,14,18,'light_blue_concrete',wall='white_terracotta',h=7)
    buds=['small_quartz_bud','medium_quartz_bud','large_quartz_bud','quartz_cluster']
    for x in [-10,-5,5,10]:
        for z in [-9,0,9]:
            B(x-1,1,z-3,x+1,1,z+3,STEEL)
            B(x,1,z-2,x,1,z+2,'calcite')
            for k in [-2,-1,0,1,2]:
                if not k and abs(x)==5:
                    P(x,1,z,'ae2:'+['damaged','chipped','flawed'][z//9+1]+'_budding_quartz')
                elif k==1 and abs(x)==10:P(x,1,z,'ae2:quartz_block')
                P(x,2,z+k,'ae2:'+buds[(x+z+k)%4],facing='up')
            for k in [-3,3]:
                B(x-1,2,z+k,x-1,4,z+k,FRAME)
                B(x-1,4,z+k,x,4,z+k,STEEL)
            B(x,4,z-2,x,4,z+2,GLASS)
            P(x,4,z,SEA)
    for sign in [-1,1]:
        m.bench(7*sign,1,15*sign,-sign)
        m.loot(-7*sign,1,15*sign,'culture')
        m.guard(3*sign,1,12*sign,'zombie')
        B(13*sign,1,-3,13*sign,1,-2,'integrateddynamics:cable')
        for x in [-12,-8,8,12]:
            P(x,1,sign*14,'moss_carpet')
            P(x,6,sign*14,'cobweb')
    B(-6,7,2,-3,8,5,'air')
    return m

def shrine(style):
    m=Model()
    B,P=m.box,m.put
    upright=style=='menril'
    cloud=style=='cloud'
    wood,post,roof,ridge,base=(
        (WOOD,BEAM,'dark_prismarine',BLUE,'mossy_stone_bricks') if upright else
        ('aether:skyroot_planks','aether:skyroot_log','aether:holystone_bricks','aether:icestone','aether:holystone') if cloud else
        ('dark_oak_planks','stripped_mangrove_log','deepslate_tiles','polished_blackstone_bricks','deepslate_bricks'))
    width,depth=(30,32) if upright else (18,19)
    # The decks, offering tables and openings stay upright. Only the roof and its corbels turn over.
    B(-width,0,-depth,width,0,depth,base)
    m.edge(-width,0,-depth,width,0,depth,ridge)
    for side in [-1,1]:
        for i in range(-depth+2,depth,6):
            B(side*(width-1),1,i,side*(width-1),4,i,post)
            P(side*(width-1),3,i,LAMP)
            if upright:m.foot(side*(width-1),-1,i,BEAM)
        B(side*(width-1),5,-depth+1,side*(width-1),5,depth-1,roof)
        B(side*(width-1),1,-depth,side*(width-1),1,depth,wood)
        B(side*2,0,-depth,side*2,0,depth,ridge)
    if upright:
        for x in [-15,0,15]:
            for z in [-29,-14,0,14,29]:m.foot(x,-1,z,BEAM)
    else:
        m.edge(-width,7,-depth,width,7,depth,base)
        B(-width,7,0,width,7,0,base)
        B(0,7,-depth,0,7,depth,base)
        for x,z in [(0,0),*[(i*12,j*12) for i,j in POINTS]]:
            B(x,7,z,x,9,z,ridge)
            m.hanger(x,10,z,FRAME if x==0 else 'chain')
        for x,z in POINTS:
            B(x*width,0,z*depth,x*width,7,z*depth,post)
            B(x*width,7,z*depth,x*12,7,z*depth,ridge)
            B(x*12,7,z*depth,x*12,7,z*12,ridge)
    def hall(x,z,w,d,main):
        B(x-w,0,z-d,x+w,0,z+d,wood)
        B(x-w,1,z-d,x+w,6,z+d,'air')
        m.edge(x-w,1,z-d,x+w,5,z+d,PAPER)
        m.edge(x-w,6,z-d,x+w,6,z+d,post)
        for side in [-1,1]:
            for i in range(-w,w+1,2):
                if abs(i)>1:B(x+i,2,z+side*d,x+i,4,z+side*d,'white_stained_glass')
            for i in range(-w,w+1,4):
                B(x+i,1,z+side*d,x+i,6,z+side*d,post)
            B(x-1,1,z+side*d,x+1,4,z+side*d,'air')
            for k in [-1,1]:
                a,b=x+side*w,z+k*d
                B(a,1,b,a,6,b,post)
                B(a,5,b,a+side*2,5,b,wood)
                B(a,5,b,a,5,b+2*k,wood)
                P(a+side,4,b,LAMP)
        B(x-w,6,z-d,x+w,6,z+d,wood)
        B(x-1,0,z-d,x+1,0,z+d,'red_terracotta' if not cloud else 'light_blue_terracotta')
        # Alternating trim, swept corners, carved ridge and hanging finials.
        sign=1 if upright else -1
        for step in range(d+3):
            u,v=w+2-step,d+2-step
            yy=7+step if upright else -1-step
            B(x-u,yy,z-v,x+u,yy,z+v,roof)
            m.edge(x-u,yy,z-v,x+u,yy,z+v,ridge if step in (0,d+2) else roof)
            if step<3:
                for i,j in POINTS:
                    for k in [0,1]:
                        P(x+i*(u+k),yy+sign*(k+1),z+j*v,ridge)
                        P(x+i*u,yy+sign*(k+1),z+j*(v+k),ridge)
                    P(x+i*u,yy+sign,z+j*v,LAMP)
        B(x-2,1,z-2,x+2,1,z-2,wood)
        for i in [-2,2]:
            P(x+i,2,z-2,'soul_lantern' if cloud else 'lantern')
        P(x,2,z-2,'flower_pot')
        P(x,3,z-d,'chiseled_stone_bricks')
        for k in [-1,1]:
            B(x+3*k,1,z-1,x+3*k,1,z+1,'brown_carpet')
            if main:P(x+4*k,1,z-d+1,'chiseled_bookshelf')
        m.loot(x-w+1,1,z-d+1,style)
        m.guard(x+2,1,z+2,'aether:cockatrice' if cloud else 'skeleton' if not upright else 'stray')
    hall(0,-12 if upright else -6,12 if upright else 8,8 if upright else 5,True)
    for side in [-1,1]:
        hall(side*(19 if upright else 10),10 if upright else 11,6 if upright else 4,4 if upright else 3,False)
        B(4*side,1,depth-3,4*side,6,depth-3,post)
        P(4*side,4,depth-2,LAMP)
        m.bench(side*(24 if upright else 15),1,-2)
        P(side*(24 if upright else 15),2,-2,'cracked_stone_bricks')
        B(4*side,1,1,4*side,2,1,base)
        P(4*side,3,1,'lantern')
    B(-7,6,depth-3,7,6,depth-3,roof)
    B(-6,5,depth-3,6,5,depth-3,post)
    if upright:
        for x in [-20,20]:
            for z in [-19,-7,22]:
                m.disk(x,0,z,4,'moss_block')
                B(x,1,z,x,5,z,BEAM)
                for k in [4,5,6]:m.disk(x,k,z,8-k,'green_stained_glass')
        m.disk(0,0,10,7,BLUE,5)
    else:
        # Paired inverted belfries and a graduated pendant ridge visible from the sea.
        for i,j in POINTS:
            u,v=i*16,j*17
            for step in range(4):
                m.disk(u,-1-step,v,3-step,roof if step%2==0 else ridge)
            B(u,-7,v,u,-5,v,'chain')
            P(u,-8,v,LAMP)
            B(u,0,v,u,6,v,post)
            for dx in [-1,1]:
                P(u+dx,5,v,ridge)
        B(0,-12,-6,0,-9,-6,ridge)
        m.disk(0,-10,-6,2,roof)
        P(0,-13,-6,LAMP)
    return m

def logging():
    m=Model()
    B,P=m.box,m.put
    m.platform(0,0,0,16,13,'spruce_planks')
    B(-16,0,-13,16,0,13,'spruce_planks')
    for x in (-15,-3,3,15):
        for z in (-12,-2):
            B(x,1,z,x,6,z,'spruce_log')
            m.foot(x,-1,z,'spruce_log')
        B(x,6,-12,x,6,-2,'spruce_log',axis='z')
    for i in range(7):
        for k in [-1,1]:
            B(-16,7+i//2,-7+k*(6-i),16,7+i//2,-7+k*(6-i),'dark_oak_planks')
    B(-15,5,-8,15,5,-8,FRAME,axis='x')
    B(6,2,-8,6,4,-8,'chain')
    B(2,2,-8,12,2,-8,'twilightforest:canopy_log',axis='x')
    B(-14,1,-6,1,1,-4,STEEL)
    for x in range(-13,1,2):B(x,2,-6,x,2,-4,'spruce_log',axis='z')
    for x in [-9,-3,12]:P(x,3,-5,'stonecutter')
    B(-10,1,6,-10,9,6,FRAME)
    B(-13,9,6,4,9,6,RUST)
    B(3,3,6,3,8,6,'chain')
    B(-1,2,6,9,2,6,'spruce_log',axis='x')
    for x in [-12,-8]:
        B(x,1,7,x,1,9,'crafting_table')
        P(x,2,7,'grindstone')
    for j in range(4):
        B(12,1,4+j*2,14,2+j%2,4+j*2,'twilightforest:canopy_log',axis='x')
    m.loot(-10,1,-10,'mill')
    m.guard(-1,1,-10,'twilightforest:redcap')
    m.guard(7,1,3,'twilightforest:hedge_spider')
    return m
