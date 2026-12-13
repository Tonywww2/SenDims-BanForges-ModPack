"""Sparse templates. Local X east, Z south. Y=0 is always the walking deck."""
from pathlib import Path
import json, gzip, io, itertools, os
import nbtlib as n
from nbtlib import Compound as C, String as S, Int as I, List as L
PROJECT=Path(__file__).resolve().parents[3]
ROOT=Path(os.getenv('SDBF_RELICS_OUTPUT',str(PROJECT))).resolve()
DATA=ROOT/'kubejs/data/sdbf'
DOC=ROOT/'docs/relics'
def ident(name):
    return name if ':' in name else 'minecraft:'+name
def span(a,b):
    return range(min(a,b), max(a,b)+1)
def write(path,obj):
    path.parent.mkdir(exist_ok=True,parents=True)
    path.write_text(json.dumps(obj,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
def save(path,tag):
    path.parent.mkdir(exist_ok=True,parents=True)
    if 'ii' in path.parts:
        remove_signs(tag)
    buffer=io.BytesIO()
    tag.write(buffer)
    path.write_bytes(gzip.compress(buffer.getvalue(),compresslevel=6,mtime=0))
def state(block,props):
    result=C(Name=S(ident(block)))
    if props: result['Properties']=C({k:S(v) for k,v in props})
    return result

STEEL='quark:iron_plate'
RUST='quark:rusty_iron_plate'
TILE='polished_deepslate'
GLASS='cyan_stained_glass'
LAMP='ochre_froglight'
WOOD='integrateddynamics:menril_planks'
BEAM='integrateddynamics:menril_log'
BLUE='integrateddynamics:crystalized_menril_brick'
FRAME='polished_basalt'
RIB='deepslate_tiles'
PIPE='ad_astra:iron_pillar'
PAPER='smooth_sandstone'
PANEL='quark:black_framed_glass'
FLOOR='polished_andesite'
STRIPE='yellow_terracotta'
DARK='gray_concrete'
HOUSING='light_gray_concrete'
SEA='sea_lantern'
POINTS=[(-1,-1),(-1,1),(1,-1),(1,1)]

def remove_signs(tag):
    """Only strip signs and boards from the generated copy. Preserve workshop and library data."""
    removed=set()
    for i,entry in enumerate(tag['palette']):
        name=str(entry['Name']).partition(':')[2]
        if not (name=='sign' or name.endswith('_sign') or
                any(k in name.replace('_','') for k in ('signpost','blackboard','whiteboard','chalkboard','noticeboard'))):
            continue
        wet=entry.get('Properties',{}).get('waterlogged')=='true'
        tag['palette'][i]=state('water' if wet else 'air',())
        removed.add(i)
    if not removed:return
    for b in tag['blocks']:
        if b['state'] in removed:
            b.pop('nbt',None)

class Model:
    def __init__(self):
        self.blocks={}
        self.nbt={}
    def put(self,x,y,z,b,tag=None,**props):
        p=(x,y,z)
        self.blocks[p]=(b,tuple(sorted(props.items())))
        if tag is not None: self.nbt[p]=tag
        else: self.nbt.pop(p,None)
    def box(self,x,y,z,X,Y,Z,b,**props):
        for xx,yy,zz in itertools.product(span(x,X),span(y,Y),span(z,Z)):
            self.put(xx,yy,zz,b,**props)
    def edge(self,x,y,z,X,Y,Z,b,**props):
        for xx in (x,X):self.box(xx,y,z,xx,Y,Z,b,**props)
        for zz in (z,Z):self.box(x,y,zz,X,Y,zz,b,**props)
    def disk(self,x,y,z,r,b,inner=0):
        for i,j in itertools.product(span(-r,r),repeat=2):
            if inner**2<=i*i+j*j<(r+0.45)**2:self.put(x+i,y,z+j,b)
    def mark(self,x,y,z,msg):
        self.put(x,y,z,'structure_block',C(id=S('minecraft:structure_block'),mode=S('DATA'),metadata=S(msg)),mode='data')
    def foot(self,x,y,z,b=FRAME):
        self.mark(x,y,z,'down/'+ident(b))
    def hanger(self,x,y,z,b='chain'):
        self.mark(x,y,z,'up/'+ident(b))
    def guard(self,x,y,z,mob):
        self.put(x,y+1,z,'air')
        self.mark(x,y,z,'guard/'+ident(mob))
    def loot(self,x,y,z,name):
        self.put(x,y,z,'barrel',C(id=S('minecraft:barrel'),LootTable=S('sdbf:chests/relics/'+name)),facing='up')
    def clear_lids(self):
        # Missing cells keep the original terrain, even immediately above a cache.
        for (x,y,z),tag in self.nbt.items():
            if str(tag.get('LootTable','')).startswith('sdbf:chests/relics/') and (x,y+1,z) not in self.blocks:
                self.put(x,y+1,z,'air')
    def bench(self,x,y,z,sign=1):
        self.box(x-1,y,z,x+1,y,z,STEEL)
        self.put(x,y+1,z,'smooth_stone_slab',type='bottom')
        self.put(x-sign,y+1,z,'light_gray_carpet')
        self.put(x+sign,y+1,z,'flower_pot')
        self.put(x,y,z+sign,'dark_oak_stairs',facing='south' if sign==1 else 'north')
    def sampling_desk(self,x,y,z,face='south',drive=True):
        """Put a blank workstation on a counter. CC assigns its own ID when used."""
        computer='computercraft:computer_normal'
        self.put(x,y,z,computer,C(id=S(computer),On=n.Byte(0)),facing=face,state='off')
        if drive:
            device='computercraft:disk_drive'
            self.put(x+(-1 if face=='south' else 1),y,z,device,C(id=S(device)),facing=face,state='empty')
    def rails(self,x,y,z,X,Z):
        for i in span(x,X):
            for j in (z,Z):
                if abs(i-(x+X)//2)>1:
                    self.put(i,y,j,STEEL if (i-x)%5==0 else 'iron_bars',**({} if (i-x)%5==0 else dict(east='true',west='true')))
        for i in (x,X):
            for j in span(z,Z):
                if abs(j-(z+Z)//2)>1:
                    self.put(i,y,j,STEEL if (j-z)%5==0 else 'iron_bars',**({} if (j-z)%5==0 else dict(north='true',south='true')))
    def platform(self,x,y,z,w,d,trim=STRIPE,feet=True):
        self.box(x-w,y,z-d,x+w,y,z+d,FLOOR)
        self.edge(x-w,y,z-d,x+w,y,z+d,STEEL)
        for i in range(-w+2,w,5):
            for j in (-d,d):self.put(x+i,y,z+j,trim)
        for i,j in POINTS:
            a,b=x+i*(w-1),z+j*(d-1)
            self.put(a,y,b,LAMP)
            if feet:self.foot(a,y-1,b)
    def cabin(self,x,y,z,w,d,trim,wall=HOUSING,roof=STEEL,h=5):
        """Clipped pressure shell with two vestibules, stepped glazed canopy and service ribs."""
        B=self.box
        B(x-w+1,y+1,z-d+1,x+w-1,y+h-1,z+d-1,'air')
        B(x-w+1,y,z-d+1,x+w-1,y,z+d-1,FLOOR)
        for side in [-1,1]:
            for along,width,depth in [(True,w,d),(False,d,w)]:
                for i in span(1-width,width-1):
                    a,b=(x+i,z+side*depth) if along else (x+side*depth,z+i)
                    rib=(abs(i)==width-1 or (i+width)%5==0)
                    B(a,y,b,a,y+h-1,b,wall if not rib else STEEL)
                    if not rib:B(a,y+2,b,a,y+3,b,PANEL)
                    self.put(a,y+h-1,b,trim)
                    self.put(a,y+h,b,roof)
            for j in [-1,1]:
                a,b=x+side*(w-1),z+j*(d-1)
                B(a,y,b,a,y+h,b,STEEL)
                self.put(a,y+3,b,LAMP)
        for i in [-1,1]:
            zz=z+i*d
            B(x-1,y+1,zz,x+1,y+3,zz,'air')
            B(x-1,y,zz,x+1,y,zz,trim)
            self.put(x,y+4,zz,SEA)
            for j in [-2,2]:B(x+j,y+1,zz,x+j,y+3,zz,STEEL)
        B(x-w+1,y+h,z-d+1,x+w-1,y+h,z+d-1,roof)
        B(x-w+2,y+h+1,z-d+2,x+w-2,y+h+1,z+d-2,wall)
        for dx in range(3-w,w-2,4):
            B(x+dx,y+h,z-d+2,x+dx,y+h+1,z+d-2,GLASS)
            self.put(x+dx,y+h,z,LAMP)
        for i,j in POINTS:self.put(x+i*(w-2),y+h+2,z+j*(d-2),'stone_slab')
    def ladder(self,x,y,z,Y):
        self.box(x,y,z+1,x,Y,z+1,STEEL)
        self.box(x,y,z,x,Y,z,'ladder',facing='north')
        self.put(x,Y+1,z,'air')
        self.put(x,Y+2,z,'air')
    def tank(self,x,y,z,r,h,trim,fluid='lime_stained_glass'):
        for i in range(h+1):
            rim=i in [0,1,h-1,h]
            self.disk(x,y+i,z,r,STEEL if rim else fluid,0 if i in [0,h] else r-1)
            for u,v in [(1,0),(-1,0),(0,1),(0,-1)]:
                self.put(x+u*r,y+i,z+v*r,trim if i in (1,h-1) else FRAME)
        self.put(x,y+h+1,z,PIPE)
    def dish(self,x,y,z,r=4):
        self.box(x,y,z,x,y+3,z,PIPE)
        for i in range(r+1):
            self.disk(x,y+3+i*i//(r+1),z,i,HOUSING if i!=r else STEEL,max(0,i-1))
        self.box(x,y+4,z,x,y+r+3,z,'end_rod')
        self.put(x,y+r+4,z,'red_stained_glass')
    def export(self,path):
        points=sorted(self.blocks,key=lambda p:(p in self.nbt,p[1],p[2],p[0]))
        lo=[min(a) for a in zip(*points)]
        size=[max(a)-b+1 for a,b in zip(zip(*points),lo)]
        palette={}
        rows=L[C]()
        for p in points:
            key=self.blocks[p]
            row=C(pos=L[I]([a-b for a,b in zip(p,lo)]),state=I(palette.setdefault(key,len(palette))))
            if p in self.nbt:row['nbt']=self.nbt[p]
            rows.append(row)
        tag=n.File(dict(DataVersion=I(3465),size=L[I](size),palette=L[C]([state(*k) for k in palette]),blocks=rows,entities=L[C]()))
        save(path,tag)
        return [-a for a in lo],size
