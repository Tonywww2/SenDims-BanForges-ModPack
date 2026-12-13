"""Isometric drawings made from the shipped NBT. Colour keys indicate material families."""
from blocks import *
from PIL import Image,ImageDraw,ImageFont
import os,math
from functools import lru_cache
COLOR=[
 ('lantern|froglight|lamp|torch','fff6bd'),('quartz_bud|quartz_cluster','a2c3ff'),
 ('cold_aercloud|skyroot_planks','e5ebd2'),('icestone','64a6ce'),('skyroot_log','755f49'),('holystone','b7c6ce'),
 ('light_gray_concrete','becbd5'),('iron_plate','849ab0'),('honeycomb','e7a743'),
 ('ancient_wax','e0b574'),('ad_astra','abafc3'),('sculk','246471'),
 ('moon_stone','9b9a9a'),('mars_stone','be7551'),('tinted','304856'),('amethyst','ba8ee3'),
 ('yellow|gold','f5ba4c'),('purple|purpur','bf8fd5'),('light_blue|ice|crystalized','66c4d7'),
 ('mangrove|red_|rust','ac5440'),('orange','e58443'),('cyan|prismarine','317a86'),
 ('blue_','4068aa'),('lime|moss|green|leaves','83a557'),('black_stained|black_framed','326271'),
 ('glass','6fbacc'),('barrel','f5ac44'),('menril_log','514345'),('menril|skyroot','b6a683'),
 ('dark_oak|spruce_log','674737'),('planks|log|crafting','b18055'),
 ('nether_brick','854455'),('quartz|smooth_sand|white|calcite','f3e9d2'),
 ('black|deepslate|basalt|ladder|chain|rail|bars|gray_concrete','465165'),
 ('iron|pipe|pillar|stonecutter|compressor','8595a6'),
 ('concrete|terracotta','c5ccd5'),('stone|andesite','949aa0')]
@lru_cache(maxsize=512)
def rgb(b):
    color=next((c for names,c in COLOR if any(q in b for q in names.split('|'))),'b4b5b1')
    return [int(color[i:i+2],16) for i in (0,2,4)]
def shade(c,l):
    return tuple(min(255,round(v*l)) for v in c)
def draw(t,cut,width,height,angle):
    img=Image.new('RGB',(width,height),'#142331')
    canvas=ImageDraw.Draw(img)
    keys={}
    for part in t:
        f=n.load(DATA/('structures/'+part['id'].split(':')[1]+'.nbt'))
        pal=[str(i['Name']).split(':')[-1] for i in f['palette']]
        for b in f['blocks']:
            name=pal[b['state']]
            if name in ['air','cave_air','structure_block','structure_void']:continue
            p=tuple(int(k)+delta for k,delta in zip(b['pos'],part['offset']))
            if p[1]<=cut:keys[p]=name
    def project(x,y,z):
        return (.87*(x-z),angle*(x+z)-y)
    points=[project(*v) for v in keys]
    left,top=map(min,zip(*points))
    right,bottom=map(max,zip(*points))
    step=min((width-48)/(right-left+2),(height-32)/(bottom-top+3))
    def xy(x,y,z):
        u,v=project(x,y,z)
        return (round(width/2+(u-(left+right)/2)*step),round(height/2+(v-(top+bottom)/2)*step))
    normal=1 if angle>0 else -1
    outer={}
    for x,y,z in keys:outer[x,z]=max(normal*y,outer.get((x,z),-1000))
    for x,y,z in sorted(keys,key=lambda v:v[0]+v[2]+v[1]*2*normal):
        b=keys[x,y,z]
        c=rgb(b)
        factor=.96+(((x*233+y*67+z*79)%19)/240)
        if not any(q in b for q in ('lamp','lantern','torch','froglight')):
            # The side of a wall facing into a court stays darker than a clear outer facade.
            edge=int(outer.get((x+1,z),-500)>normal*y)+int(outer.get((x,z+1),-500)>normal*y)
            factor*=1-.08*edge-.12*(outer[x,z]>normal*y)
        def face(coords,light):
            canvas.polygon([xy(*p) for p in coords],fill=shade(c,factor*light))
        u=.49
        l=y-.5
        v=y+.5
        if 'rail' in b or 'carpet' in b:v=y-.38
        if 'slab' in b:v=y
        if b!='sea_lantern' and any(q in b for q in ('lantern','chain','bars','quartz_bud','torch')):u=.24
        a,d=x-u,x+u
        f,g=z-u,z+u
        if (x+1,y,z) not in keys or u<.4:face([(d,l,f),(d,l,g),(d,v,g),(d,v,f)],.56)
        if (x,y,z+1) not in keys or u<.4:face([(a,l,g),(d,l,g),(d,v,g),(a,v,g)],.79)
        underside=v if normal>0 else l
        if (x,y+normal,z) not in keys or u<.4:
            face([(a,underside,f),(d,underside,f),(d,underside,g),(a,underside,g)],1.08 if normal>0 else .98)
    return img
def font(size,bold=False):
    return ImageFont.truetype(os.getenv('RELIC_FONT','C:/Windows/Fonts/msyh'+('bd' if bold else '')+'.ttc'),size)
def sheet(items,rows,index,section=False,compare=False):
    w,h=1120,830
    bg=Image.new('RGB',(w*2+92,h*rows+152),'#0a1722')
    g=ImageDraw.Draw(bg)
    g.text((36,17),'S D B F     /     遗址图录      '+index,font=font(42,True),fill='#f3f6f6')
    g.text((w*2+52,34),'NBT 轴测图   ·   颜色按材质归类',anchor='ra',font=font(26),fill='#80b6bc')
    for i,r in enumerate(items):
        u=32+(i%2)*(w+26)
        v=108+(i//2)*h
        name=r['key']
        config=json.loads((DATA/f'worldgen/structure/relics/{name}.json').read_text())
        t=[dict(id=r['templates'][0],offset=[0,0,0]),*config.get('wings',[])]
        cut={'data':4,'ecology':9,'assay':9}.get(name,200)
        if section:cut=config['deck'][1]+(21 if name=='ring_habitat' else 3)
        angle=.72 if section else .42
        if name in ('cloud','deep'):angle=-.38
        if compare:
            angle=-.49 if not i%2 else .83
            cut=config['deck'][1]+3 if i%2 else 300
        view=draw(t,cut,w,h-130,angle)
        bg.paste(view,(u,v))
        g.text((u+6,v+h-118),r['title'],font=font(36,True),fill='#f5f1e6')
        g.text((u+w-10,v+h-108),' × '.join(map(str,r['size'])),font=font(27),fill='#ffcc84',anchor='ra')
        info=('   /   '+str(r['berths'])+' 铺位') if 'berths' in r else ''
        if cut<200:info+='   /   水平剖面'
        if angle<0:info+='   /   仰视'
        g.text((u+8,v+h-66),r['id']+info,font=font(23),fill='#8ac4c7')
    bg.resize((bg.width//2,bg.height//2),Image.Resampling.LANCZOS).save(DOC/(index+'.png'))
if __name__=='__main__':
    records=json.loads((DOC/'sites.json').read_text(encoding='utf8'))
    settlements=[r for r in records if 'berths' in r]
    sheet(settlements,3,'08')
    sheet(settlements,3,'09',True)
    # The ring colony has its own illustration in the settlement supplement.
    main=[r for r in records if r['key']!='ring_habitat']
    for i in range(0,len(main),4):sheet(main[i:i+4],2,'%02d'%(i//4+1))
    key=['deep','moon_port','culture','ring_port','menril','acid']
    sheet([next(r for r in records if r['key']==k) for k in key],3,'00')
    sheet([next(r for r in records if r['key']==k) for k in ['deep','cloud','fallout'] for _ in range(2)],3,'10',compare=True)
