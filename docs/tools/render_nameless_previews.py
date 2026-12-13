"""Render textured 3D previews of the five Nameless greatsword OBJ models.

Run from the Minecraft instance root with:
    python docs/tools/render_nameless_previews.py [--compare DIR_WITH_PREVIOUS_MODELS]

This CPU rasterizer draws the applied blade, back strap and item OBJ groups.
"""

from pathlib import Path
import argparse
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from crownless_model import AX


ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / "kubejs/assets/sdbf/model/nameless"
OUTPUT = ROOT / "docs/model-previews/nameless.png"
CROWNLESS_DETAIL = OUTPUT.with_name("crownless-detail.png")
STAGES = ("faded", "lone", "thunder", "judgement", "king")
TITLES = ("褪名", "孤高", "雷霆", "天罚", "无冠")
ACCENTS = ('#bcb7b0', '#84bfad', '#89cdf7', '#cb9dcc', '#efc374')


def load_obj(path):
    vertices, uvs = [], []
    groups = {}
    group = None
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("v "):
            vertices.append(tuple(map(float, line.split()[1:4])))
        elif line.startswith("vt "):
            uvs.append(tuple(map(float, line.split()[1:3])))
        elif line.startswith("g "):
            group = line[2:].strip()
            groups.setdefault(group, [])
        elif line.startswith("f ") and group:
            corners = []
            for token in line.split()[1:]:
                parts = token.split("/")
                if len(parts) < 2 or not parts[1]:
                    raise ValueError(f"Missing texture coordinate in {path}: {line}")
                corners.append((int(parts[0]) - 1, int(parts[1]) - 1))
            for i in range(1, len(corners) - 1):
                groups[group].append((corners[0], corners[i], corners[i + 1]))
    return np.asarray(vertices, dtype=np.float32), np.asarray(uvs, dtype=np.float32), groups


def rotated(vertices, yaw, pitch):
    yaw, pitch = math.radians(yaw), math.radians(pitch)
    cy, sy = math.cos(yaw), math.sin(yaw)
    cp, sp = math.cos(pitch), math.sin(pitch)
    x, y, z = vertices.T
    xx = x * cy + z * sy
    zz = -x * sy + z * cy
    yy = y * cp - zz * sp
    return np.column_stack((xx, yy, y * sp + zz * cp))


def render_group(vertices, uvs, faces, texture, size, yaw, pitch,
                 view=None, margin=24, cull_backfaces=True):
    width, height = size
    projected = rotated(vertices, yaw, pitch)
    used = np.fromiter((corner[0] for face in faces for corner in face),
                       dtype=np.int32)
    if view is None:
        sample = projected[used]
        xmin, ymin = sample[:, :2].min(axis=0)
        xmax, ymax = sample[:, :2].max(axis=0)
    else:
        xmin, xmax, ymin, ymax = view
    scale = min((width - 2 * margin) / max(xmax - xmin, 1),
                (height - 2 * margin) / max(ymax - ymin, 1))
    center_x, center_y = (xmin + xmax) / 2, (ymin + ymax) / 2
    screen = np.empty_like(projected)
    screen[:, 0] = (projected[:, 0] - center_x) * scale + width / 2
    screen[:, 1] = height / 2 - (projected[:, 1] - center_y) * scale
    screen[:, 2] = projected[:, 2]

    tex = np.asarray(texture.convert("RGBA"))
    th, tw = tex.shape[:2]
    pixels = np.zeros((height, width, 4), dtype=np.uint8)
    zbuffer = np.full((height, width), -np.inf, dtype=np.float32)
    light = np.array((0.25, 0.4, 0.88), dtype=np.float32)
    light /= np.linalg.norm(light)

    for face in faces:
        vi = [corner[0] for corner in face]
        ti = [corner[1] for corner in face]
        normal = np.cross(projected[vi[1]] - projected[vi[0]],
                          projected[vi[2]] - projected[vi[0]])
        # Camera looks down -Z. Match the game's backface culling so reversed
        # faces cannot silently look correct in generated previews.
        if cull_backfaces and normal[2] <= 1e-8:
            continue
        p = screen[vi]
        x0, x1, x2 = p[:, 0]
        y0, y1, y2 = p[:, 1]
        denominator = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
        if abs(denominator) < 1e-6:
            continue
        left = max(0, math.floor(min(x0, x1, x2)))
        right = min(width - 1, math.ceil(max(x0, x1, x2)))
        top = max(0, math.floor(min(y0, y1, y2)))
        bottom = min(height - 1, math.ceil(max(y0, y1, y2)))
        if left > right or top > bottom:
            continue
        yy, xx = np.mgrid[top:bottom + 1, left:right + 1]
        w0 = ((y1 - y2) * (xx - x2) + (x2 - x1) * (yy - y2)) / denominator
        w1 = ((y2 - y0) * (xx - x2) + (x0 - x2) * (yy - y2)) / denominator
        w2 = 1 - w0 - w1
        inside = (w0 >= -1e-5) & (w1 >= -1e-5) & (w2 >= -1e-5)
        if not inside.any():
            continue
        depth = w0 * p[0, 2] + w1 * p[1, 2] + w2 * p[2, 2]
        current_z = zbuffer[top:bottom + 1, left:right + 1]
        inside &= depth > current_z + 1e-5
        if not inside.any():
            continue
        uv = uvs[ti]
        uu = np.clip(w0 * uv[0, 0] + w1 * uv[1, 0] + w2 * uv[2, 0], 0, 1)
        vv = np.clip(w0 * uv[0, 1] + w1 * uv[1, 1] + w2 * uv[2, 1], 0, 1)
        tx = np.minimum((uu * tw).astype(np.int32), tw - 1)
        ty = np.minimum(((1 - vv) * th).astype(np.int32), th - 1)
        sampled = tex[ty, tx]
        inside &= sampled[:, :, 3] > 16
        if not inside.any():
            continue

        length = np.linalg.norm(normal)
        brightness = 0.9 if length < 1e-8 else 0.60 + 0.40 * max(
            float(np.dot(normal / length, light)), 0)
        shaded = sampled.copy()
        shaded[:, :, :3] = np.clip(sampled[:, :, :3].astype(np.float32)
                                     * brightness, 0, 255).astype(np.uint8)
        pixels[top:bottom + 1, left:right + 1][inside] = shaded[inside]
        current_z[inside] = depth[inside]
    return Image.fromarray(pixels)


def font(size):
    name = "msyh.ttc"
    path = Path("C:/Windows/Fonts") / name
    return ImageFont.truetype(str(path), size) if path.exists() else ImageFont.load_default()


def paint_model(sheet, model, names, box, *, angles=(0,180), view=None, pad=5):
    """Render the actual OBJ with backface culling and 2x edge supersampling."""
    v, uv, groups, tex = model
    faces = [face for name in names.split() for face in groups[name]]
    x, y, w, h = box
    pic = render_group(v,uv,faces,tex,(2*w,2*h),*angles,view=view,margin=pad*2)
    sheet.alpha_composite(pic.resize((w,h),Image.Resampling.LANCZOS),(x,y))


def asset(stage, folder=None):
    stem = (folder or ASSETS) / ('nameless_' + stage)
    with Image.open(stem.with_suffix('.png')) as img:
        return (*load_obj(stem.with_suffix('.obj')), img.convert('RGBA'))


BG='#0c101b'
PANEL='#161e2d'
GREY='#8d9db5'
RULE='#2c384a'
GOLD='#d7b476'
WHITE='#f1e8d6'


def obj(i,vertical=False):
    v,uv,g,tex = asset(STAGES[i])
    if vertical:
        v=np.column_stack((v[:,1]-AX,-v[:,0],v[:,2]))
    return v,uv,g,tex



def board(w,h,sub,idx):
    im=Image.new('RGBA',(w,h),BG)
    d=ImageDraw.Draw(im)
    d.text((44,24),'无名系列',font=font(41),fill=WHITE)
    d.text((248,40),'大剑  /  '+sub,font=font(23),fill=GOLD)
    d.text((w-44,51),'SDBF      /      '+idx,font=font(21),fill=GREY,anchor='rm')
    d.line((42,102,w-42,102),fill=RULE,width=2)
    return im,d


def front():
    im,d=board(1600,1364,'正面预览','01')
    for i in range(5):
        x=40+304*i
        d.rectangle((x+3,118,x+300,1242),fill='#121a29' if i%2==0 else '#101724')
        d.line((x+21,1219,x+284,1219),fill=RULE,width=2)
        d.line((x+131,1219,x+173,1219),fill=ACCENTS[i],width=3)
        d.text((x+152,1280),TITLES[i],font=font(34),fill=ACCENTS[i],anchor='mm')
        paint_model(im,obj(i,True),'blade',(x+2,121,300,1085),angles=(0,0),view=(-46,46,-54,306),pad=2)
    im.convert('RGB').save(OUTPUT.with_name('nameless-greatsword.png'))


def kit():
    im,d=board(1856,1232,'背带与物品栏','02')
    for x,label in ((535,'手持'),(1285,'背负'),(1720,'物品栏')):
        d.text((x,136),label,font=font(21),fill=GREY,anchor='mm')
    for i in range(5):
        y=169+208*i
        d.rectangle((34,y,1821,y+198),fill=PANEL)
        d.line((36,y+67,36,y+129),fill=ACCENTS[i],width=4)
        d.text((64,y+99),TITLES[i],font=font(30),fill=ACCENTS[i],anchor='lm')
        o=obj(i)
        for x,part in [(158,'blade'),(896,'blade sheath')]:
            paint_model(im,o,part,(x,y+4,727,190),view=(-307,54,-50,42),pad=3)
        d.line((890,y+21,890,y+178),fill=RULE,width=2)
        paint_model(im,o,'item_blade',(1632,y+17,171,171),angles=(0,0),view=(-62.5,62.5,-62.5,62.5),pad=3)
    im.convert('RGB').save(OUTPUT.with_name('nameless-greatsword-kit.png'))

def angles():
    im,d=board(1712,1220,'侧视与断刃','03')
    for x,label in ((490,'背负'),(1114,'断刃'),(1530,'破损物品栏')):
        d.text((x,136),label,font=font(21),fill=GREY,anchor='mm')
    for i,title in enumerate(TITLES):
        y=164+i*208
        d.rectangle((34,y,1678,y+197),fill=PANEL)
        d.text((65,y+99),title,font=font(29),fill=ACCENTS[i],anchor='lm')
        model=obj(i)
        paint_model(im,model,'blade sheath',(160,y+3,696,191),angles=(-9,157),pad=5)
        paint_model(im,model,'blade_damaged',(870,y+3,486,191),angles=(12,166),pad=5)
        paint_model(im,model,'item_damaged',(1434,y+3,192,191),angles=(0,0),
                    view=(-62.5,62.5,-62.5,62.5),pad=3)
    im.convert('RGB').save(OUTPUT)


def crownless_detail():
    model=asset('king')
    im,d=board(1616,1160,'无冠','04')
    d.rectangle((40,122,1576,538),fill=PANEL)
    paint_model(im,model,'blade sheath',(45,126,1526,408),angles=(0,180),pad=15)
    for x,width,label in ((40,704,'背带与扣具'),(764,470,'断刃'),(1254,322,'物品栏')):
        d.text((x+width/2,592),label,font=font(24),fill=GOLD,anchor='mm')
        d.rectangle((x,636,x+width,1115),fill=PANEL)
    paint_model(im,model,'blade sheath',(40,636,704,479),angles=(0,180),
                view=(-132,-3,-48,40),pad=0)
    paint_model(im,model,'blade_damaged',(775,646,448,459),angles=(-14,154),pad=9)
    paint_model(im,model,'item_blade',(1255,717,320,319),angles=(0,0),
                view=(-62.5,62.5,-62.5,62.5),pad=10)
    im.convert('RGB').save(CROWNLESS_DETAIL)


def stage_comparison():
    im,d=board(1632,1110,'前四阶段对照','05')
    for i in range(4):
        x,y=40+786*(i%2),125+488*(i//2)
        d.rectangle((x,y,x+766,y+468),fill=PANEL)
        d.text((x+35,y+33),TITLES[i],font=font(31),fill=ACCENTS[i])
        model=obj(i)
        for j,part in enumerate(('blade','blade sheath')):
            paint_model(im,model,part,(x+5,y+78+j*192,756,187),angles=(0,180),
                        view=(-307,54,-48,40),pad=4)
    im.convert('RGB').save(OUTPUT.with_name('nameless-four-comparison.png'))


def before_after(old):
    """Compare two sets of meshes at identical scale, aligned on the hand origin."""
    sheet = Image.new('RGBA',(1820,1970),BG)
    d = ImageDraw.Draw(sheet)
    d.text((38,26),'无名系列',font=font(38),fill=WHITE)
    d.text((554,58),'上一版剑枪',font=font(25),fill=GREY,anchor='mm')
    d.text((1380,58),'大剑与背带',font=font(25),fill=GOLD,anchor='mm')
    for i,(stage,title,tint) in enumerate(zip(STAGES,TITLES,ACCENTS)):
        y = 104+i*370
        d.rectangle((30,y,1790,y+358),fill=PANEL)
        d.rectangle((30,y+133,34,y+225),fill=tint)
        d.line((965,y+21,965,y+337),fill=RULE,width=2)
        d.text((62,y+60),'手持',font=font(18),fill=GREY)
        d.text((60,y+158),title,font=font(32),fill=tint)
        d.text((62,y+248),'佩挂',font=font(18),fill=GREY)
        for x,folder in ((147,old),(971,ASSETS)):
            obj=asset(stage,folder)
            for part,top,height in [('blade',1,177),('blade sheath',179,177)]:
                paint_model(sheet,obj,part,(x,y+top,812,height),
                            view=(-316,124,-50,42),pad=3)
    out = OUTPUT.with_name("nameless-before-after.png")
    sheet.convert("RGB").save(out,optimize=True)
    print(out.relative_to(ROOT))


def main():
    OUTPUT.parent.mkdir(parents=True,exist_ok=True)
    front()
    kit()
    angles()
    crownless_detail()
    stage_comparison()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--compare',type=Path,help='Folder containing previous OBJ and PNG files')
    args = parser.parse_args()
    main()
    if args.compare:
        before_after(args.compare)
