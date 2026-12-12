"""Catalog sheets assembled exclusively from the shipped game sprites."""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


ROUTES = [
    ('生化', 'bio', 'astral_biomembrane', '#aed881'),
    ('天境', 'aether', 'celestial_lattice_lens', '#7ad9ef'),
    ('魔力', 'mana', 'iridescent_resonance_chamber', '#d397f6'),
    ('热力', 'thermal', 'cryogenic_phase_housing', '#82dbcd'),
    ('工程', 'engineering', 'stargate_coupling_coil', '#e7a270'),
    ('气动', 'pneumatic', 'hydrogen_logic_valve_bank', '#95b9f4'),
    ('核工', 'nuclear', 'neutron_confinement_ring', '#d0e471'),
    ('精密', 'precision', 'omni_calibration_grating', '#c4b3f2'),
]
FINAL = ('omni_seed', 'omni_billet', 'omni_alloy_ingot')
BG, PANEL, LINE = '#14171f', '#1d222e', '#353c4a'
WHITE, GRAY, GOLD = '#f4f1e7', '#abb5c8', '#f3c979'


def font(size, bold=False):
    for file in ('C:/Windows/Fonts/msyhbd.ttc' if bold else 'C:/Windows/Fonts/msyh.ttc',
                 '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',
                 '/System/Library/Fonts/PingFang.ttc'):
        if Path(file).exists():
            return ImageFont.truetype(file, size)
    return ImageFont.load_default()


def sprite(assets, spec):
    resource = spec.get('texture') or spec['still_texture']
    ns, path = resource.split(':')
    with Image.open(Path(assets) / ns / 'textures' / (path+'.png')) as src:
        return src.convert('RGBA')


def place(im, tile, cx, cy, zoom):
    size = 16*zoom
    icon = tile.crop((0,0,16,16)).resize((size,size), Image.Resampling.NEAREST)
    im.paste(icon, (cx-size//2,cy-size//2),icon)


def highlights(catalog, assets, output):
    im = Image.new('RGB', (1264, 798), BG)
    d = ImageDraw.Draw(im)
    title, label, body, small = font(55,True), font(23,True), font(20), font(17,True)
    d.text((54,46),'SDBF    /    材料图鉴',fill=GOLD,font=small)
    d.text((50,83),'万象合金',fill=WHITE,font=title)
    d.text((54,179),'八路部件与合金成型',fill=GRAY,font=body)
    for col, item in enumerate(FINAL):
        spec = catalog['items']['kubejs:'+item]
        x = 565+col*262
        place(im,sprite(assets,spec),x,117,10 if col == 2 else 8)
        d.text((x,225),spec['name'],font=body,anchor='mm',fill=GOLD if col==2 else WHITE)
        if col<2:
            d.line((x+113,117,x+145,117),fill=GRAY,width=2)
            d.line([(x+137,109),(x+145,117),(x+137,125)],fill=GRAY,width=2)
    for i, (branch, key, item, colour) in enumerate(ROUTES):
        left, top = 40+i%4*300, 280+i//4*245
        spec = catalog['items']['kubejs:'+item]
        d.rectangle((left,top,left+282,top+227),fill=PANEL)
        d.text((left+18,top+16),branch,fill=colour,font=small)
        place(im,sprite(assets,spec),left+141,top+104,8)
        d.text((left+141,top+195),spec['name'],font=label,fill=WHITE,anchor='mm')
    im.save(output)


def catalog_sheet(catalog, assets, output):
    # Items, block faces and the first still frame, grouped by production line.
    groups = []
    for label, key, final, colour in ROUTES:
        group = [spec for entries in catalog.values() for spec in entries.values()
                 if spec['branch']==key]
        groups.append((label, colour, group))
    cols, width, height = 12, 136, 112
    total = sum(50 + height*((len(g)+cols-1)//cols) for _,_,g in groups)
    im = Image.new('RGB', (64+cols*width, total+142), BG)
    d = ImageDraw.Draw(im)
    heading, groupname, name = font(34,True), font(21,True), font(15)
    d.text((36,26),'万象合金   /   八条材料支线',font=heading,fill=WHITE)
    d.text((36,82),'物品、方块与流体静止首帧    ·    4 倍原生像素',font=font(17),fill=GRAY)
    y = 118
    for label,colour,entries in groups:
        d.line((34,y,im.width-34,y),fill=LINE,width=2)
        d.text((38,y+11),label,font=groupname,fill=colour)
        y += 50
        for i, spec in enumerate(entries):
            x, top = 32+width*(i%cols)+width//2, y+(i//cols)*height
            place(im,sprite(assets,spec),x,top+32,4)
            text = spec['name']
            lines = [text]
            if d.textlength(text,font=name) > width-8:
                # Break on a Latin prefix where present, otherwise near the midpoint.
                n = text.find(' ')+1 if ' ' in text else (len(text)+1)//2
                lines = [text[:n].strip(),text[n:]]
            for j,line in enumerate(lines):
                d.text((x,top+79+18*j),line,font=name,anchor='mm',fill='#dae1e7')
        y += height*((len(entries)+cols-1)//cols)
    im.save(output)


def liquids(catalog, assets, output):
    # 48 ticks per still loop, 32 per flowing loop. Only encode ticks when a tile changes.
    from math import lcm
    from build import FRAMETIME
    times = (FRAMETIME['fluid_still'], FRAMETIME['fluid_flow'])
    period = lcm(*(16*t for t in times))
    canvas = Image.new('RGB', (1104, 836), BG)
    d = ImageDraw.Draw(canvas)
    d.text((28,20),'万象合金   /   流体',font=font(29,True),fill=WHITE)
    d.text((1070,40),'左侧静止    ·    右侧流动    /    游戏原速',anchor='rm',font=font(17),fill=GRAY)
    tiles = []
    caption = font(16)
    for i,spec in enumerate(catalog['fluids'].values()):
        x,y = 22+212*(i%5), 82+125*(i//5)
        d.text((x+106,y+93),spec['name'],font=caption,anchor='mm',fill=WHITE)
        for j,field in enumerate(('still_texture','flowing_texture')):
            strip = sprite(assets, {'texture':spec[field]})
            s = strip.width
            frames = [strip.crop((0,f*s,s,(f+1)*s)).resize((64,64), Image.Resampling.NEAREST)
                      for f in range(16)]
            tiles.append((frames, (x+38+j*72,y), times[j]))
    ticks = [t for t in range(period) if any(t % step == 0 for step in times)]
    frames = []
    for tick in ticks:
        for strip,pos,step in tiles:
            canvas.paste(strip[(tick//step)%16],pos)
        frames.append(canvas.quantize(256, dither=Image.Dither.NONE))
    durations = [50*(b-a) for a,b in zip(ticks,ticks[1:]+[period])]
    frames[0].save(output, save_all=True, append_images=frames[1:], duration=durations, loop=0)


if __name__ == '__main__':
    import sys
    root = Path(__file__).resolve().parents[3]
    sys.path.insert(0, str(root / 'docs/tools'))
    from omni_alloy_sources import read_catalog
    dest = root / 'docs/assets/omni-alloy'
    dest.mkdir(parents=True,exist_ok=True)
    reg = read_catalog()['registrations']
    base = root / 'kubejs/assets'
    highlights(reg,base,dest/'omni-alloy.png')
    catalog_sheet(reg,base,dest/'omni-materials.png')
    liquids(reg,base,dest/'omni-fluids.gif')
