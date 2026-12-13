"""The five Nameless greatswords, in SlashBlade's hand space (negative X to tip)."""

from generate_damnation_models import Mesh
from generate_zenith_model import orient
from gen_nameless_textures import uv
from crownless_model import AX, crossguard, plate, rect

STAGES=('faded','lone','thunder','judgement','king')
BASE=-41.4
PROFILES=[
    (244,18.3,36.8,46.5),
    (246,17.5,33.8,46.5),
    (249,18.8,36.2,46.8),
    (252,21.0,38.8,47.6),
    (256,22.2,40,48.2),
]

def solid(x,y,w,d,profile,cut=None):
    front=[]
    for i,(t,z) in enumerate(profile):
        pos=y+t*w
        if profile==BLADE and y!=AX:
            # Chips cut a single bevel. Keep the fuller straight through each station.
            ref=AX+18.3*t
            pos=ref+(pos-ref)*max(0,(abs(t)-.56)/.44)
        front.append((x+(cut[i] if cut else 0),pos,z*d))
    return front+[(a,b,-c) for a,b,c in reversed(front)]

def sweep(rows,profile,mat):
    m=Mesh()
    n=len(profile)*2
    coords=[]
    for x,y,w,d,s,cut in rows:
        m.vertices.extend(solid(x,y,w,d,profile,cut))
        front=[uv(mat,s,(t+1)/2) for t,_ in profile]
        coords.extend(front+front[::-1])
    def tri(a,b,c):
        m.triangle((a,b,c),(coords[a],coords[b],coords[c]))
    for i in range(len(rows)-1):
        for j in range(n):
            a=i*n+j;b=i*n+(j+1)%n
            tri(a,b,b+n);tri(a,b+n,a+n)
    for i in (0,n*(len(rows)-1)):
        for j in range(n//2-1):
            a,b=i+j,i+n-1-j
            for ids in ((a,a+1,b-1),(a,b-1,b)):
                m.triangle(ids if i else ids[::-1],[uv('cap',.4,.3)]*3)
    return orient(m)

BLADE=((-1,.09),(-.69,.89),(-.56,1),(-.48,.75),(0,.81),(.48,.75),(.56,1),(.69,.89),(1,.09))
GRIP=((-1,.37),(-.62,1),(.62,1),(1,.37))
BREAK=.33

def steel(stage,a,b):
    L,W,_,_=PROFILES[stage]
    shoulder=(.854,.861,.84,.852,.832)[stage]
    s=[(0,0,1),(.055,0,1),(.33,0,.992),(.60,0,.974),(shoulder,0,.954),(1,0,.004)]
    if stage==0:
        s=[(0,0,1),(.08,0,1),(.13,0,1),(.143,.105,.895),(.156,0,1),
           (.312,0,1),(.33,-.116,.884),(.344,-.105,.895),(.35,0,1),
           (.39,0,1),(.407,.112,.877),(.427,.121,.875),(.439,0,1),
           (.676,0,.99),(.699,.12,.865),(.713,0,.99),(.795,0,.99),
           (.804,-.112,.874),(.826,0,.99),(shoulder,0,.978),(1,0,.004)]
    rows=[]
    for t,offset,w in s:
        if not a<=t<=b:continue
        z=(2.28+.17*stage)*(1-.085*t) if t!=1 else .048
        cut=None
        if t==BREAK and (a==BREAK or b==BREAK):
            cut=(.6,-1.5,.35,-1.2,1.95,.2,-1,.7,-1) if not stage else (2,-4,-1,-3,4,-1,2,-1,1)
        rows.append((BASE-L*t,AX+offset*W,W*w,z,1-t,cut))
    return sweep(rows,BLADE,'blade')

def grip(stage):
    _,_,g,end=PROFILES[stage]
    r=6.86+stage*.14
    m=sweep([(-25,AX,r+.5,4.7,0,None),(-21,AX,r,4.2,.10,None),
             (end-20,AX,r-.45,4.05,.93,None),(end-15,AX,r,4.3,1,None)],GRIP,'grip')
    def mount(profile):
        m.add(sweep([(x,AX,w,z,(x-profile[0][0])/(profile[-1][0]-profile[0][0]),None) for x,w,z in profile],GRIP,'lip'))
    mount([(-28,11.1,6.45),(-25.2,10.7,6.2),(-24.1,8,5),(-22.6,7.5,4.3)])
    mount([(end-19.5,7.35,4.25),(end-18,8.3,5.0),(end-15.5,8.3,5.4)])
    mount([(end-16,8.1,5.1),(end-13,10.5,6.1),
           (end-6,10.6+.37*stage,6.9),(end-1.5,7.8,5.2),(end,5.7,4)])
    m.add(plate(rect(0,0,6.75,7.3,1.1),7.15,'metal',.77,'light',center=end-8.3))
    m.add(plate(rect(0,0,4.2,4.65,.6),7.73,'dark' if stage in (1,4) else 'core',.86,'metal',center=end-8.3))
    m.add(crossguard(stage,PROFILES[stage][1],g))
    return m


# Keep the B hardpoint independent of the blade. Both ends of the leather
# loop must remain open even on the damaged blade and during the draw.
SLING_X = -83
BIAS = .40


def sling(stage,aura=False):
    width = PROFILES[stage][1]
    inside = width+1.05
    outside = width+3.1
    half = 8.35
    depth = 5.9
    mat = 'effect' if aura else 'strap'
    m=Mesh()
    coords=[]
    # Each section is a chamfered rectangle around the broad faces of the sword.
    rows=[(-half,inside,3.83),(-half,outside-.68,depth-.54),
          (-half+.92,outside,depth),(half-.92,outside,depth),
          (half,outside-.68,depth-.54),(half,inside,3.83)]
    if aura:
        # Offset the charge pass from the buckle and keep it on the strap.
        half = 10.6
        rows = [(-half,outside+.65,8.15),(-half,outside+1,8.5),
                (half,outside+1,8.5),(half,outside+.65,8.15)]
    for x,y,z in rows:
        for t,k in [(-1,-.57),(-.83,-1),(.83,-1),(1,-.57),
                    (1,.57),(.83,1),(-.83,1),(-1,.57)]:
            m.vertices.append((SLING_X+x+BIAS*y*t,AX+y*t,z*k))
            coords.append(uv(mat,(x/half+1)/2,(t+1)/2))
    for i in range(len(rows)):
        nxt=(i+1)%len(rows)
        for j in range(8):
            a,b=i*8+j,i*8+(j+1)%8
            c,d=nxt*8+(j+1)%8,nxt*8+j
            for tri in ((a,b,c),(a,c,d)):
                m.triangle(tri,[coords[k] for k in tri])
    m=orient(m)
    if aura:
        return m

    # Fastener, keeper and folded shoulder tab. All hardware stays outside
    # the blade channel, with a metal colour matching the individual guard.
    def fitting(x,y,rx,ry,z,h,material):
        tab=Mesh()
        for c in (-h,h):
            for a,b in ((-rx,-ry),(rx,-ry),(rx,ry),(-rx,ry)):
                tab.vertices.append((SLING_X+x+a+BIAS*(b+y),AX+b+y,z+c))

        def quad(ids,tile):
            coords = [uv(tile,u,v) for u,v in ((0,0),(1,0),(1,1),(0,1))]
            for tri in ((0,1,2),(0,2,3)):
                tab.triangle(tuple(ids[k] for k in tri),[coords[k] for k in tri])

        quad((3,2,1,0),material)
        quad((4,5,6,7),material)
        for j in range(4):
            k=(j+1)%4
            edge='light' if material=='metal' and j in (1,2) else 'dark'
            quad((j,k,k+4,j+4),edge)
        m.add(tab)
    cy=-width*.34
    for side in (-1,1):
        z=side*6.65
        for dy in (-6.25,6.25):
            fitting(0,cy+dy,10.2,1.18,z,.96,'metal')
        for dx in (-9.06,9.06):
            fitting(dx,cy,1.14,5.76,z,.9,'metal')
        fitting(0,cy-2.3,1.03,4.46,side*6.71,.96,'metal')
        fitting(0,width*.63,9,1.58,side*6.17,.86,'leather')
    # A short return behind the blade makes the leather read as a sling
    # from oblique angles. It does not extend down the exposed edge.
    fitting(0,-width-1.1,6.9,10.6,5.1,1.6,'leather')
    for dx in (-5.6,5.6):
        fitting(dx,-width-10,1.1,4.95,5,1.79,'metal')
    fitting(0,-width-14.6,6.5,1.1,5,1.84,'metal')
    fitting(0,-width-6.9,7.35,1.25,6.88,1.06,'leather')
    return m


def parts(i):
    h=grip(i)
    blade=steel(i,0,1)
    broken=steel(i,0,BREAK)
    blade.add(h)
    broken.add(h)
    return {'blade':blade,'blade_damaged':broken,'blade_fragment':steel(i,BREAK,1),
            'sheath':sling(i),'effect':sling(i,True)}
