from blocks import *
LUNAR='ad_astra:corrupted_lunarian'
CRAWLER='ad_astra:star_crawler'
RAPTOR='ad_astra:martian_raptor'
RED='red_terracotta'
CYAN='cyan_terracotta'

def rig(kind):
    m=Model()
    B,P=m.box,m.put
    acid=kind=='acid'
    mars=kind=='brine'
    trim='lime_terracotta' if acid else RED if mars else STRIPE
    m.platform(0,0,0,19,14,trim)
    m.rails(-19,1,-14,19,14)
    for x in [-14,0,14]:
        for z in [-10,10]:
            m.foot(x,-1,z,PIPE)
            B(x-2,-1,z,x+2,-1,z,RUST)
            m.foot(x,-2,z,PIPE)
    # Four narrowing legs and service decks, with an exposed intake below the deck.
    for i in range(22):
        r=4-i//6
        for u,v in POINTS:P(8+u*r,i,v*r,RUST if i%4 else trim)
        if i%6==5:m.edge(8-r,i,-r,8+r,i,r,STEEL)
    B(6,22,-2,10,22,2,trim)
    B(8,-7,0,8,22,0,PIPE)
    m.foot(8,-8,0,PIPE)
    m.ladder(6,1,-2,22)
    B(8,2,0,8,2,8,PIPE,axis='z')
    B(-12,2,8,8,2,8,PIPE,axis='x')
    for x in [-12,-4]:
        m.tank(x,1,8,3,7,trim,'lime_stained_glass' if acid else 'light_blue_stained_glass' if mars else 'brown_stained_glass')
        P(x,1,4,'enderio:fluid_tank')
        B(x,8,8,x,8,12,PIPE,axis='z')
    m.cabin(-9,0,-6,7,5,trim)
    m.bench(-10,1,-9)
    m.loot(-14,1,-3,kind)
    P(-4,1,-9,'ad_astra:coal_generator')
    P(-4,1,-8,'furnace')
    m.guard(-7,1,-5,'husk' if acid else RAPTOR if mars else LUNAR)
    if not acid:
        for i in range(3):
            B(13,1,5+i*2,17,1,5+i*2,'ad_astra:mars_stone' if mars else 'ad_astra:moon_stone')
            P(13,2,5+i*2,'rail',shape='east_west')
        P(15,2,7,'stonecutter')
    m.guard(15,1,-5,'skeleton' if acid else CRAWLER)
    return m

def shuttle(m,x,y,z,trim,broken):
    B,P=m.box,m.put
    for k in range(-8,9):
        w=1 if k<-5 else 2
        B(x-w,y+2,z+k,x+w,y+3,z+k,HOUSING)
        B(x-w,y+1,z+k,x+w,y+1,z+k,DARK)
        if -6<k<1:B(x-1,y+4,z+k,x+1,y+4,z+k,PANEL)
        if k>=-2:
            wing=min(k+4,8)
            B(x-wing,y+2,z+k,x+wing,y+2,z+k,STEEL)
            P(x+wing,y+2,z+k,trim)
            P(x-wing,y+2,z+k,trim)
    B(x-1,y+2,z-4,x+1,y+3,z+4,'air')
    B(x-1,y+2,z+4,x+1,y+3,z+8,'air')
    m.bench(x,y+2,z-4)
    for i in [-1,1]:
        B(x+3*i,y+2,z+4,x+3*i,y+5,z+7,trim)
        B(x+3*i,y+2,z+8,x+3*i,y+3,z+8,'blast_furnace')
        B(x+i,y+1,z+4,x+i,y+1,z+8,FRAME)
    P(x,y+1,z+8,'stone_stairs',facing='north')
    if broken:
        B(x+4,y+2,z+3,x+8,y+2,z+8,'air')
        B(x+3,y+3,z+6,x+3,y+4,z+7,RUST)
        P(x+4,y+1,z+4,'cobweb')

def port(mars=False):
    m=Model()
    B,P=m.box,m.put
    trim=RED if mars else 'blue_terracotta'
    kind='mars_port' if mars else 'moon_port'
    mob=RAPTOR if mars else LUNAR
    w=43 if mars else 61
    m.platform(0,0,0,w,38,trim)
    for x in range(-w+2,w,12):
        for z in range(-36,37,12):
            m.foot(x,-1,z)
            B(x-2,-1,z,x+2,-1,z,FRAME)
            m.foot(x,-2,z)
    for x in [-w+5,w-5]:
        for z in range(-33,32,4):
            B(x,0,z,x,0,z+2,STRIPE)
            P(x,0,z+3,LAMP)
    # Arrivals at +Z. Screening, luggage belt, departures, then two independent gates.
    m.cabin(0,0,19,w-10,14,trim,h=8)
    for side in [-1,1]:
        B(side*3,0,33,side*3,0,7,trim)
        B(side*5,1,21,side*5,4,21,STEEL)
        B(side*9,1,21,side*9,4,21,STEEL)
        B(side*5,4,21,side*9,4,21,SEA)
        B(side,1,21,side*4,2,21,GLASS)
        B(side*10,1,21,side*(w-12),2,21,GLASS)
        B(0,1,21,0,2,21,GLASS)
        m.bench(side*13,1,24)
        for x in range(13,w-13,7):
            for z in [12,15,18]:
                B(side*x,1,z,side*(x+3),1,z,'dark_oak_stairs',facing='south')
        for x in range(9,w-10,10):
            B(side*x,1,8,side*x,7,8,FRAME)
            P(side*x,4,9,SEA)
        gate=side*(w-20)
        B(gate-2,1,5,gate+2,4,5,'air')
        B(gate-2,0,5,gate+2,0,-6,trim)
        for x in [gate-3,gate+3]:
            B(x,1,4,x,2,-6,PANEL)
            B(x,4,4,x,4,-6,STEEL)
        B(gate-2,4,4,gate+2,4,-6,GLASS)
        m.edge(gate-6,1,25,gate+6,1,29,DARK)
        for k in [-4,0,4]:P(gate+k,2,29,'brown_concrete')
        m.loot(gate,1,27,kind)
        m.guard(side*9,1,16,mob)
        m.guard(gate,1,3,CRAWLER)
    for index,x in enumerate([-w+20,0,w-20]):
        m.disk(x,0,-20,12,DARK)
        m.disk(x,0,-20,11,'white_concrete',10)
        for k in [-1,1]:B(x+3*k,0,-24,x+3*k,0,-16,STRIPE)
        B(x-3,0,-20,x+3,0,-20,STRIPE)
        for dx,dz in POINTS:P(x+dx*9,0,-20+dz*9,SEA)
        if index==0 or index==2 and not mars:shuttle(m,x,0,-20,trim,index==0)
    # West sorting annex, east control tower. A separate route reaches the upper radar by ladder.
    for i in [-1,1]:
        x=i*(w-6)
        B(x-4,0,2,x+4,0,32,STEEL)
        if i<0:
            for z in [6,13,20,27]:
                B(x-2,1,z,x+2,2,z+3,trim if z!=20 else RUST)
                B(x-2,1,z+1,x+2,2,z+1,STEEL)
            m.loot(x,1,4,kind)
        else:
            B(x-2,1,16,x+2,15,20,HOUSING)
            m.platform(x,16,18,5,6,trim,False)
            m.cabin(x,16,18,4,5,trim)
            m.ladder(x,1,15,16)
            m.bench(x,17,21,-1)
            m.loot(x+2,17,21,kind)
            m.dish(x,23,18)
    return m

def base(kind):
    m=Model()
    B,P=m.box,m.put
    trim={'habitat':'orange_terracotta','field_lab':'cyan_concrete','farm':'green_terracotta','polar':'blue_terracotta'}[kind]
    m.platform(0,0,0,18,12,trim)
    for s in [-1,1]:
        x=s*9
        m.cabin(x,0,0,7,9,trim)
        B(s*2,1,-1,s*2,3,1,'air')
        B(s*2,4,-1,s*2,4,1,SEA)
        if kind=='habitat':
            for j in [-5,5]:
                for z in [-5,0,5]:
                    B(x+j,1,z-1,x+j,1,z+1,'spruce_planks')
                    B(x+j,2,z-1,x+j,2,z,'blue_carpet')
                    P(x+j,2,z+1,'white_carpet')
                    P(x+j,3,z+1,'lantern')
            m.bench(x,1,-5)
        elif kind in ('field_lab','polar'):
            m.bench(x,1,5,-1)
            for j in [-4,4]:
                m.tank(x+j,1,-4,2,4,trim,'blue_ice' if kind=='polar' else 'orange_stained_glass')
                P(x+j,1,4,'ad_astra:compressor' if j==-4 and s<0 else 'blast_furnace')
            m.dish(x,7,0)
        else:
            for j in [-4,4]:
                B(x+j-1,1,-6,x+j+1,1,6,'dirt')
                for k in range(-5,6,2):
                    P(x+j,2,k,'pumpkin' if k<0 else 'melon')
                B(x+j,4,-6,x+j,4,6,GLASS)
                P(x+j,4,0,SEA)
        if s==1:m.loot(x+3,1,7,kind)
        m.guard(x-2,1,2,RAPTOR if kind=='polar' else LUNAR)
    B(-2,4,-1,2,4,1,GLASS)
    B(-1,1,-2,1,3,-2,PANEL)
    B(-1,1,2,1,3,2,PANEL)
    return m

def aerial(kind):
    m=Model()
    B,P=m.box,m.put
    under=kind=='fallout'
    width=22 if under else 14
    trim=STRIPE if under else ('lime_terracotta' if kind=='ecology' else CYAN)
    m.platform(0,0,0,width,10,trim,False)
    m.rails(-width,1,-10,width,10)
    for x,z in POINTS:
        u,v=x*(width-1),z*9
        B(u,1,v,u,7,v,FRAME)
        B(u,7,v,0,7,v,STEEL)
        m.hanger(u,8,v)
    B(0,7,-9,0,7,9,STEEL)
    m.hanger(0,8,0,FRAME)
    for side in [-1,1]:
        x=side*(width-6)
        m.cabin(x,0,0,5,7,trim)
        m.bench(x,1,-5)
        m.loot(x+3,1,-5,kind)
        m.guard(x-2,1,0,('undergarden:rotwalker' if side<0 else 'undergarden:brute') if under else 'aether:cockatrice')
        for dx in [-3,3]:
            P(x+dx,1,4,STEEL)
            P(x+dx,2,4,('undergarden:depthrock' if dx<0 else 'black_stained_glass') if under else
              ('aether:ambrosium_ore' if dx<0 else 'aether:icestone') if kind=='assay' else
              ('aether:skyroot_log' if dx<0 else 'aether:holystone'))
            P(x+dx,3,4,GLASS)
    # A downward-facing glazed observation well with a grating and ladder.
    m.disk(0,0,0,3,GLASS)
    for y in range(-5,0):m.disk(0,y,0,3,GLASS,2)
    m.disk(0,-5,0,3,GLASS)
    m.ladder(0,-4,0,0)
    if under:
        for s in [-1,1]:
            m.tank(6*s,1,0,2,5,trim,'yellow_stained_glass')
            m.guard(6*s,1,-6,'undergarden:rotling')
            B(s*10,1,-7,s*10,4,-7,RUST)
            B(s*10,5,-7,s*10,5,7,PIPE,axis='z')
            B(s*6,-3,-7,s*6,-1,-7,FRAME)
            P(s*6,-4,-7,'red_stained_glass')
    elif kind=='assay':
        # An instrument rack open to the clouds, hanging below the ore sample lab.
        for i,j in POINTS:
            B(i*10,-6,j*4,i*10,-1,j*4,FRAME)
            B(i*10,-6,j*4,i*4,-6,j*4,STEEL)
            P(i*10,-7,j*4,LAMP)
        for i in [-1,1]:
            m.disk(7*i,-6,0,4,STEEL)
            m.disk(7*i,-7,0,3,GLASS)
            m.disk(7*i,-8,0,2,'aether:icestone')
    else:
        for i in [-1,1]:
            m.platform(0,0,i*13,7,3,'green_terracotta',False)
            B(-7,1,i*16,7,2,i*16,GLASS)
            for x in [-5,-3,3,5]:
                P(x,1,i*14,'aether:aether_dirt')
                P(x,2,i*14,'aether:skyroot_sapling')
            P(0,1,i*15,'composter')
    return m

