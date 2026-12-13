"""UV atlas for the five Nameless greatswords and their independent leather sling."""

import math
import random

from PIL import Image, ImageDraw


def pal(s):
    return tuple('#'+x for x in s.split())
IRON=pal('191c27 2e313b 464854 5f616c 80818b a8a7ac c4c5c6 eae5da')
SILVER=pal('1e2333 343a50 535d78 727e99 96a2ba b7c2d4 d2dae8 fff5e3')
BRASS=pal('281e1b 4d3326 684631 936335 b18449 d3a45e eecb80 fff1ba')
GOLD=pal('271a1b 472c1f 724625 975f31 c18b46 e2ab53 ffd783 fff1c0')
COPPER=pal('171d25 2e3539 394849 465f60 657f7a 90a59c b7c3b5 f1e8ce')
TEAL=pal('0b131a 102025 153036 1b4243 2d625c 4d8179 7bb3a3 b6e0c4')
AZURE=pal('0a1021 121f3b 182c4a 1d385c 294e72 4975a0 89bce0 cceef3')
PURPLE=pal('110f1d 211a2b 312337 49324f 68486a 885c86 b892b2 e4b4c5')
NIGHT=pal('0e101a 1a1923 252535 353644 474858 646071 989199 c8c1bb')
BONE=pal('221a19 493331 674e3d 81634d a48466 c7a981 e5cca5 f5e9c6')
RUST=pal('32221e 412c25 603b2b 7d5036 936c50 ae8a60 c3ae82 e3bd82')
SCHEMES=[
    (IRON,IRON,IRON,BONE),
    (COPPER,TEAL,BRASS,TEAL),
    (SILVER,AZURE,SILVER,AZURE),
    (BRASS,PURPLE,GOLD,PURPLE),
    (SILVER,NIGHT,GOLD,NIGHT)
]
TILES={'blade':(0,0,384,64),'strap':(0,64,64,64),'leather':(64,64,32,32),'grip':(384,0,128,32),
       'metal':(384,32,32,32),'dark':(416,32,32,32),'light':(448,32,32,32),'trim':(480,32,32,32),
       'core':(384,64,32,32),'mark':(416,64,48,48),'lip':(464,64,48,32),
       'cap':(384,96,32,32),'inset':(464,96,48,32)}
def uv(name,u,v):
    if name=='effect':return float(u),1-float(v)
    x,y,w,h=TILES[name]
    return ((x+1.5+u*(w-3))/512,1-(y+1.5+v*(h-3))/128)

def line(d,pts,c,width=1):d.line(pts,c,width=width,joint='curve')
def gem(d,x,y,r,s,col):
    d.polygon([(x-r,y),(x,y-s),(x+r,y),(x,y+s)],col)
def surface(im,rect,seed,amount=1):
    d=ImageDraw.Draw(im)
    rng=random.Random(seed)
    x0,y0,w,h=rect
    for _ in range(round(w*h*.067*amount)):
        x=rng.randrange(x0,x0+w);y=rng.randrange(y0,y0+h)
        a=rng.choice([-12,-9,-6,5,8,10,16])
        base=im.getpixel((x,y))
        c=tuple(max(0,min(255,v+a)) for v in base)
        d.rectangle((x,y,min(x0+w-1,x+rng.choice([0,1,1,2,4])),min(y0+h-1,y+rng.choice([0,1,1,2]))),c)
def lightning(d,path,hot,scale=1):
    p=('#1b0d16','#67311a','#b65f15','#ffb923','#fff6a2') if hot else ('#0c1329','#0a2d53','#1263a2','#33c7ff','#d8ffff')
    for i,w in enumerate((9,7,5,3,1) if scale else (6,4,3,2,1)):
        line(d,path,p[i],w)
def texture(stage):
    edge,field,metal,wrap=SCHEMES[stage]
    img=Image.new('RGB',(512,128),NIGHT[0])
    steel=Image.new('RGB',(384,64))
    d=ImageDraw.Draw(steel)
    rng=random.Random(3841+stage)
    # Broad bevel, dark recessed fuller, angled stair-step reflections.
    k=(8,13,14,10,17)[stage]
    for x in range(384):
        for y in range(64):
            r=abs(y-31.5)
            u=(x+int(y*.79))%151
            shine=2 if u in range(41,51) else 1 if u<41 or 72<=u<103 else 0
            if r>29:
                c=edge[min(7,5+shine+int(y<32))]
            elif r>21:
                c=edge[(4 if y<32 else 3)+shine]
            elif r>19:
                c=edge[1+shine]
            elif r>k and stage!=4:
                c=edge[(2 if y<32 else 1)+shine]
            elif r>k-1:
                c=metal[4 if stage in (1,3,4) and y<32 else 2]
            elif r>k-3:c=field[0]
            else:c=field[1+int(y<32)+int(shine>0)]
            if x<49 and r<18 and stage==0:c=IRON[3+shine]
            d.point((x,y),c)
    surface(steel,(0,0,384,64),101+stage,1.8)
    # Small worn facets; keep the cool outer line continuous.
    for _ in range((190,75,45,95,28)[stage]):
        x=rng.randrange(8,375)
        y=rng.choice([rng.randint(4,14),rng.randint(48,59)])
        p=RUST if stage in (0,1) and rng.random()<(.50 if stage==0 else .14) else edge
        c=p[rng.randint(1,4)]
        d.rectangle((x,y,x+rng.randint(1,5),y+rng.randint(0,2)),c)
        if rng.random()<.4:d.point((x,y-1),p[5])
    if stage==0:
        d.polygon([(44,32),(61,25),(76,25),(76,38),(61,38)],IRON[1])
        for x,y,sign in ((53,2,1),(116,61,-1),(212,3,1),(278,60,-1),(325,4,1)):
            path=[(x,y),(x-6,y+8*sign),(x-4,y+11*sign),(x-12,y+19*sign)]
            line(d,[(a+1,b) for a,b in path],RUST[3],3)
            line(d,path,IRON[0],2)
            line(d,[(x+4,y),(x+2,y+6*sign)],IRON[6],1)
    if stage==1:
        line(d,[(5,31),(378,31)],BRASS[2],4)
        line(d,[(5,30),(378,30)],BRASS[6],2)
        x=109
        for a in range(0,360,45):
            ax,ay=math.cos(math.radians(a)),math.sin(math.radians(a))
            line(d,[(x+9*ax,31+9*ay),(x+14*ax,31+14*ay)],BRASS[5],2)
        d.rectangle((x-7,24,x+7,38),BRASS[6])
        d.rectangle((x-5,26,x+5,36),TEAL[0])
        d.rectangle((x-3,28,x+3,34),TEAL[3])
    if stage==2:
        path=[(14,30),(51,31),(68,37),(86,36),(109,27),(106,30),(124,26),
              (143,27),(161,34),(178,32),(201,38),(213,36),(209,32),(233,33),
              (250,27),(272,28),(286,23),(298,29),(314,29),(337,35),(346,32),(376,31)]
        lightning(d,path,False)
        for a,b,c in [(68,37,1),(126,26,-1),(200,37,1),(285,24,-1),(336,35,1)]:
            line(d,[(a,b),(a+6,b+4*c),(a+4,b+4*c),(a+12,b+8*c)],'#6be3ff',1)
    if stage==3:
        for y in (20,43):
            line(d,[(39,y),(380,y)],GOLD[5],2)
        for x in (113,212,310):
            gem(d,x,32,12,10,BRASS[0])
            gem(d,x,31,10,9,GOLD[5]);gem(d,x,31,8,7,GOLD[2])
            gem(d,x,31,5,4,GOLD[6]);gem(d,x-1,30,2,2,GOLD[7])
    if stage==4:
        for y in (29,34):line(d,[(0,y),(380,y)],BRASS[4],1)
        line(d,[(0,31),(377,31)],GOLD[5],1)
        path=[(51,31),(76,32),(79,37),(111,42),(125,40),(132,41),(160,31),
              (183,30),(196,22),(216,21),(223,18),(246,20),(253,26),
              (276,33),(299,35),(313,29),(321,31),(349,31)]
        lightning(d,path,True)
        for a,b,c in [(110,42,1),(184,30,-1),(248,22,-1),(292,34,1)]:
            line(d,[(a,b),(a+11,b+5*c),(a+9,b+6*c),(a+18,b+9*c)],GOLD[6],1)
        # Sunbeams above the hilt seal.
        for a in (-58,-30,0,30,58):
            dx,dy=math.cos(math.radians(a)),math.sin(math.radians(a))
            line(d,[(383-21*dx,32-18*dy),(383-29*dx,32-25*dy)],GOLD[5],2)
    img.paste(steel,(0,0))

    # The strap maps across the width of the leather (U) and along its
    # length (V). Keep the blade and grip texels identical to the concept.
    leather=pal(('201919 382826 573c2f 755444 956e52 c5a47c',
                 '181d1e 292625 453b34 605044 866644 c99b63',
                 '151825 242735 353642 514946 7e7261 b8b5ae',
                 '211921 382630 49323a 714d42 9b6f4f ca9e69',
                 '1b161a 2b2022 443334 60443c 8a6145 c59a62')[stage])
    strap=Image.new('RGB',(64,64),leather[2])
    d=ImageDraw.Draw(strap)
    for x,k in [(0,0),(4,4),(6,1),(9,3),(13,2),(48,3),(52,1),(56,4),(59,0)]:
        d.rectangle((x,0,63,63),leather[k])
    for x in (9,53):
        for y in range(2,63,6):
            line(d,[(x,y),(x,y+3)],leather[5],2)
    for y in (35,44,53):
        d.ellipse((28,y-1,35,y+2),leather[4])
        d.ellipse((28,y-2,35,y+1),leather[0])
    surface(strap,(0,0,64,64),810+stage,1.2)
    img.paste(strap,(0,64))
    d=ImageDraw.Draw(img)
    for y in range(32):
        line(d,[(64,64+y),(95,64+y)],leather[3 if y<9 else 2 if y<23 else 1])
    surface(img,(64,64,32,32),840+stage,1)
    grip=Image.new('RGB',(128,32),wrap[0])
    d=ImageDraw.Draw(grip)
    for x in range(-26,145,16):
        sign=1 if x<62 or stage in (0,4) else -1
        for y,j in ((0,1),(4,3),(10,2),(20,1),(28,2)):
            y2={0:4,4:10,10:20,20:28,28:32}[y]
            for i in range(y,y2):
                a=x+round(sign*i*.43)
                d.line((a,i,a+14,i),wrap[j+(stage==0)])
                d.point((a+1,i),wrap[j+1+(stage==0)])
                d.point((a+14,i),wrap[max(j-1,0)])
    surface(grip,(0,0,128,32),43+stage,1.2)
    img.paste(grip,(384,0))
    for mat,p,levels in [('metal',metal,[5,4,3,3,2]),('light',metal,[7,6,6,5,4]),
                         ('dark',metal,[3,2,2,1,0]),('trim',field,[3,2,2,1,0]),
                         ('core',NIGHT if stage==4 else field,[4,3,2,2,1]),
                         ('lip',metal,[6,5,4,2,3]),('cap',metal,[4,3,2,1,1]),('inset',NIGHT,[4,3,2,1,0])]:
        x,y,w,h=TILES[mat]
        d=ImageDraw.Draw(img)
        for a in range(w):
            for b in range(h):
                k=min(4,int((a/w*.52+b/h*.48)*5))
                d.point((x+a,y+b),p[levels[k]])
        if mat=='lip':
            for a in (4,7,w-7):
                line(d,[(x+a,y+2),(x+a,y+h-3)],p[1],2)
            line(d,[(x+3,y+6),(x+w-3,y+6)],p[6],2)
        surface(img,(x,y,w,h),314+stage,1.7)
    seal=Image.new('RGB',(48,48),NIGHT[1])
    d=ImageDraw.Draw(seal)
    d.ellipse((3,3,44,44),fill=NIGHT[0],outline=GOLD[3],width=4)
    d.arc((4,4,43,43),132,326,GOLD[6],2)
    d.rectangle((1,26,46,32),NIGHT[1])
    for y,col in ((2,GOLD[2]),(0,GOLD[5])):
        d.polygon([(12,18+y),(19,22+y),(24,12+y),(29,22+y),(36,18+y),
                   (34,29+y),(14,29+y)],col)
        line(d,[(15,32+y),(33,32+y)],col,2)
    line(d,[(22,16),(26,16)],GOLD[7],2)
    surface(seal,(0,0,48,48),991,1.2)
    img.paste(seal,(416,64))
    return img
