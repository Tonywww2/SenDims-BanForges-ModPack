"""Render textured 3D previews of the five Nameless King OBJ models.

Run from the Minecraft instance root with:
    python docs/tools/render_nameless_previews.py

This CPU rasterizer draws the applied blade, scabbard and item OBJ groups.
"""

from pathlib import Path
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / "kubejs/assets/sdbf/model/nameless"
OUTPUT = ROOT / "docs/model-previews/nameless.png"
CROWNLESS_DETAIL = OUTPUT.with_name("crownless-detail.png")
STAGES = ("faded", "lone", "thunder", "judgement", "king")
TITLES = ("褪名", "孤高", "雷霆", "天罚", "无冠")
ACCENTS = ("#B3B9C4", "#91AA94", "#8BCCF3", "#BC9AD8", "#E5BF78")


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
    return Image.fromarray(pixels, "RGBA")


def font(size):
    name = "msyh.ttc"
    path = Path("C:/Windows/Fonts") / name
    return ImageFont.truetype(str(path), size) if path.exists() else ImageFont.load_default()


def crownless_detail():
    sheet = Image.new("RGBA", (1520, 1010), "#242830")
    draw = ImageDraw.Draw(sheet)
    draw.text((35, 20), "无名王者「无冠」", font=font(31), fill="#E5E6DF")
    stem = ASSETS / "nameless_king"
    vertices, uvs, groups = load_obj(stem.with_suffix(".obj"))
    with Image.open(OUTPUT.with_name("crownless-reference.png")) as reference:
        strip = reference.crop((0, 22, 1672, 264)).resize((1452,210), Image.Resampling.LANCZOS)
        sheet.paste(strip,(34,64))
        draw.text((48,74), "确认图", font=font(18), fill="#B5BCC7")
    with Image.open(stem.with_suffix(".png")) as texture:
        for label, group, box, angles, view in (
            ("模型 · 同向侧视", "blade", (34,282,1452,211), (0,180), (-300,48,-31,19)),
            ("刀鞘", "sheath", (34,503,1452,175), (0,180), (-305,-30,-33,18)),
            ("护手与叠鳞 · 斜视", "blade", (34,690,1070,295), (14,151), (-126,44,-36,30)),
            ("物品栏", "item_blade", (1186,690,289,295), (0,0), (-62.5,62.5,-62.5,62.5)),
        ):
            x,y,w,h = box
            draw.rectangle((x,y,x+w,y+h), fill="#2C3039")
            model = render_group(vertices, uvs, groups[group], texture,
                                 (w,h), *angles, view=view, margin=6)
            sheet.alpha_composite(model,(x,y))
            draw.text((x+13,y+11), label, font=font(18), fill="#B5BCC7")
    sheet.convert("RGB").save(CROWNLESS_DETAIL, optimize=True)
    print(CROWNLESS_DETAIL.relative_to(ROOT))


def stage_comparison():
    """Show matching broadside views and the actual crossed inventory group."""
    rows = (
        ((101,42,993,137), (1063,51,1734,137)),
        ((76,174,992,311), (1064,212,1742,297)),
        ((77,330,992,484), (1064,370,1743,464)),
        ((70,486,994,667), (1060,535,1746,640)),
    )
    sheet = Image.new("RGBA",(1660,1044),"#242830")
    draw = ImageDraw.Draw(sheet)
    draw.text((25,16),"无名系列",font=font(32),fill="#E5E6DF")
    for x,label in ((140,"原设定"),(806,"模型 · 同向侧视"),(1480,"物品栏")):
        draw.text((x,60),label,font=font(20),fill="#BFc3CD")
    with Image.open(OUTPUT.with_name("nameless-series-reference.png")) as reference:
        for i,(blade_box,sheath_box) in enumerate(rows):
            y = 96 + 235*i
            draw.rectangle((18,y,1642,y+226),fill="#2C3039")
            draw.text((35,y+92),TITLES[i],font=font(26),fill=ACCENTS[i])
            stem = ASSETS / f"nameless_{STAGES[i]}"
            vertices,uvs,groups = load_obj(stem.with_suffix(".obj"))
            with Image.open(stem.with_suffix(".png")) as texture:
                concept_scale = min(640/(blade_box[2]-blade_box[0]),128/(blade_box[3]-blade_box[1]))
                projected = rotated(vertices,0,180)
                limits = {}
                for group in ("blade","sheath"):
                    ids = np.fromiter((i for face in groups[group] for i,_ in face),dtype=np.int32)
                    coords = projected[ids,:2]
                    limits[group] = coords.min(axis=0),coords.max(axis=0)
                span = limits["blade"][1]-limits["blade"][0]
                mesh_scale = min(640/span[0],128/span[1])
                for group,box,top,h in (("blade",blade_box,2,132),("sheath",sheath_box,135,90)):
                    crop = reference.crop(box)
                    if i == 3 and group == "blade":
                        # The adjacent design's two wing tips enter the bottom corners.
                        for left,right in ((0,707),(750,crop.width)):
                            ImageDraw.Draw(crop).rectangle((left,169,right,crop.height),fill=crop.getpixel((0,167)))
                    sprite = crop.resize((round(crop.width*concept_scale),round(crop.height*concept_scale)),
                                         Image.Resampling.LANCZOS)
                    sheet.paste(sprite,(137+(650-sprite.width)//2,y+top+(h-sprite.height)//2))
                    cx,cy = (limits[group][0]+limits[group][1])/2
                    view = (cx-325/mesh_scale,cx+325/mesh_scale,cy-h/(2*mesh_scale),cy+h/(2*mesh_scale))
                    model = render_group(vertices,uvs,groups[group],texture,(650,h),0,180,view=view,margin=0)
                    sheet.alpha_composite(model,(802,y+top))
                icon = render_group(vertices,uvs,groups["item_blade"],texture,
                                    (164,170),0,0,view=(-62.5,62.5,-62.5,62.5),margin=4)
                sheet.alpha_composite(icon,(1468,y+29))
    out = OUTPUT.with_name("nameless-four-comparison.png")
    sheet.convert("RGB").save(out,optimize=True)
    print(out.relative_to(ROOT))


def main():
    sheet = Image.new("RGBA", (1620, 930), "#242830")
    draw = ImageDraw.Draw(sheet)
    draw.text((32, 22), "无名系列", font=font(30), fill="#E5E6DF")
    for x, label in ((415, "刀身"), (1040, "刀鞘"), (1378, "物品栏"), (1510, "断刀")):
        draw.text((x, 46), label, font=font(19), fill="#ADB3BE")
    for row, (stage, title, accent) in enumerate(zip(STAGES, TITLES, ACCENTS)):
        y = 76 + row * 165
        draw.rectangle((24, y, 1596, y + 154), fill="#2C3039")
        draw.text((39, y + 59), title, font=font(25), fill=accent)
        stem = ASSETS / f"nameless_{stage}"
        vertices, uvs, groups = load_obj(stem.with_suffix(".obj"))
        with Image.open(stem.with_suffix(".png")) as texture:
            for group, x, width, view in (
                ("blade", 133, 650, (-306, 46, -40, 39)),
                ("sheath", 804, 520, (-314, -30, -41, 29)),
                ("item_blade", 1350, 123, (-62.5, 62.5, -62.5, 62.5)),
                ("item_damaged", 1480, 108, (-62.5, 62.5, -62.5, 62.5)),
            ):
                yaw, pitch = (0, 0) if group.startswith("item_") else (4, 176)
                rendered = render_group(vertices, uvs, groups[group], texture,
                                        (width, 149), yaw, pitch, view=view, margin=3)
                sheet.alpha_composite(rendered, (x, y + 2))
    sheet.convert("RGB").save(OUTPUT, optimize=True)
    print(OUTPUT.relative_to(ROOT))
    crownless_detail()
    stage_comparison()


if __name__ == "__main__":
    main()
