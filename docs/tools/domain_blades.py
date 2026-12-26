"""OBJ export and matched-angle, matched-scale inspection of two SenDims blade builds."""

import argparse
import zlib
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile

import numpy as np
from PIL import GifImagePlugin, Image, ImageDraw

from generate_zenith_final_model import Mesh, render, font


def export(path, groups):
    # Reuse UV and normal records across poses. The SlashBlade OBJ reader
    # requires decimal coordinates, global positive indices and triangles.
    lines = [f'# SenDims {path.stem}. Closed solids, native katana pivot.']
    coords, normals = {}, {}
    vo = 0
    for name, mesh in groups.items():
        mesh.validate()
        lines.append('g ' + name)
        lines.extend('v ' + ' '.join(f'{v:.6f}' for v in p) for p in mesh.vertices)
        faces = []
        for tri, mapping in zip(mesh.faces, mesh.uvs):
            a, b, c = np.asarray([mesh.vertices[i] for i in tri])
            n = np.cross(b - a, c - a)
            normal = 'vn ' + ' '.join(f'{v:.6f}' for v in n / np.linalg.norm(n))
            if normal not in normals:
                normals[normal] = len(normals) + 1
                lines.append(normal)
            parts = []
            for v, (s, t) in zip(tri, mapping):
                tex = f'vt {s:.6f} {t:.6f}'
                if tex not in coords:
                    coords[tex] = len(coords) + 1
                    lines.append(tex)
                parts.append(f'{vo + v + 1}/{coords[tex]}/{normals[normal]}')
            faces.append('f ' + ' '.join(parts))
        lines.extend(faces)
        vo += len(mesh.vertices)
    path.write_text('\n'.join(lines) + '\n', encoding='ascii')


def read_blade(archive, name):
    """Read the individual OBJ groups back from a release, including older native poses."""
    folder = 'sukuna' if name == 'mizushi' else name
    path = f'assets/slashblade_sendims/model/{folder}/{name}'
    vertices, uvs, groups = [], [], {}
    for line in archive.read(path + '.obj').decode('ascii').splitlines():
        parts = line.split()
        if not parts:
            continue
        tag, *rest = parts
        if tag == 'v':
            vertices.append(tuple(map(float, rest)))
        elif tag == 'vt':
            uvs.append(tuple(map(float, rest[:2])))
        elif tag == 'g':
            current = Mesh()
            local = {}
            groups[rest[0]] = current
        elif tag == 'f':
            ids, mapping = [], []
            for corner in rest:
                v, uv, normal = map(int, corner.split('/'))
                if v not in local:
                    local[v] = len(current.vertices)
                    current.vertices.append(vertices[v - 1])
                ids.append(local[v])
                mapping.append(uvs[uv - 1])
            current.triangle(ids, mapping)
    atlas = Image.open(BytesIO(archive.read(path + '.png'))).convert('RGB')
    return groups, atlas


def layers(model, group):
    groups, atlas = model
    yield groups[group], atlas, False
    glow = group + '_luminous'
    if glow in groups:
        yield groups[glow], atlas, True


def smooth(t):
    t = max(0., min(1., t))
    return t*t*(3-2*t)


def lit(atlas, amount):
    return Image.fromarray((np.asarray(atlas) * amount).astype('uint8'))


def pose(model, name, age):
    """Mirror DomainBladeRenderer with a single uninterrupted cast."""
    from generate_limitless_model import veil_layers
    from generate_mizushi_model import view_layers

    groups, texture = model
    if name == 'limitless':
        opening = smooth(age / 6) * (1 - smooth((age - 60) / 7))
        parts = list(layers(model, 'blade'))
        parts.extend(layer for layer in veil_layers(groups, texture, opening) if not layer[2])
        glow = smooth((opening - .42) / .50)
        if glow:
            amount = glow * (1 - .27 * smooth(age % 10 / 5))
            parts.append((groups['void_eye_luminous'], lit(texture, amount), True))
        return parts
    active = 0 <= age < 150
    phase = age % 10 if active else 0.
    angle = np.pi/4 * (int(age/10) + smooth(phase/7.5)) if active else 0.
    parts = list(view_layers(groups, texture, 'blade', False, angle))
    wheel = .68 + .32 * (1 - smooth(phase/7.5)) if active else .68
    parts[-1] = parts[-1][0], lit(texture, wheel), True
    if active:
        fade = smooth((150-age)/6)
        for i in range(3):
            amount = smooth((age-2*i)/3) * fade * (1 - .54 * smooth((phase-2*i) % 10 / 6))
            if amount:
                parts.append((groups[f'shrine_embers_{i}'], lit(texture, amount), True))
    return parts


def presentation(path, archive):
    """Render the installed meshes at 25 fps, including native cast durations."""
    with ZipFile(archive) as source:
        blades = {key: read_blade(source, key) for key in ('limitless', 'mizushi')}
    panel_w, panel_h = 554, 400
    headers = [
        ('limitless', '六眼刀「无下限」', '无量空处', '#17283c', '#82d8ff', 60),
        ('mizushi', '咒王刀「御厨子」', '伏魔御厨子', '#302531', '#ffb47c', 150)
    ]
    panels = {}

    def panel(key, bg, age):
        # The wheel's detents have eightfold symmetry. After ignition the same
        # phase recurs every ten ticks. Reuse identical frames for the preview.
        if key == 'limitless':
            step = -1. if age < 0 or age >= 67 else age % 10 + 20 if 6 <= age < 60 else age
        else:
            step = -1. if age < 0 or age >= 150 else age % 10 + 20 if 8 <= age < 144 else age
        index = key, round(step, 2)
        if index in panels:
            return Image.frombytes('RGB', (panel_w, panel_h), zlib.decompress(panels[index]))
        parts = pose(blades[key], key, age)
        frame = Image.new('RGB', (panel_w, panel_h), bg)
        eye = key == 'limitless'
        camera = (.07, .1, 1) if eye else (.83, .05, 1)
        focus = ((-35, 2.4, 0), 6.25) if eye else ((-50, 0, 0), 5.36)
        render(frame, parts, (0, 0, 106, panel_h), (.04, .06, 1))
        render(frame, parts, (106, 0, panel_w, panel_h), camera, focus=focus)
        panels[index] = zlib.compress(frame.tobytes(), 1)
        return frame

    title, small = font(24), font(17)
    base = Image.new('RGB', (1156, 512), '#0e111b')
    draw = ImageDraw.Draw(base)
    for j, (key, text, art, bg, tint, duration) in enumerate(headers):
        x = 16 + (panel_w + 16) * j
        draw.text((x+4, 29), text, font=title, fill='#f6f3f3', anchor='lm')
        draw.text((x+panel_w-6, 29), art, font=small, fill=tint, anchor='rm')
        draw.text((x, 482), f'{duration/20:g} s', font=small, fill=tint, anchor='lm')
        draw.rectangle((x+56, 481, x+panel_w, 484), fill=bg)

    def frame(age):
        image = base.copy()
        draw = ImageDraw.Draw(image)
        for i, (key, _, _, bg, tint, duration) in enumerate(headers):
            x = 16 + (panel_w + 16) * i
            image.paste(panel(key, bg, age), (x, 57))
            if 0 < age <= duration:
                distance = int((panel_w - 56) * age / duration)
                draw.rectangle((x+56, 481, x+56+distance, 484), fill=tint)
            for pos in range(10, duration, 10):
                unit = x + 56 + (panel_w - 56) * pos / duration
                draw.line((unit, 481, unit, 484), fill='#0e111b', width=2)
        return image

    # Keep one palette so the ink and metal colors stay stable across frames.
    sheet = Image.new('RGB', (base.width, base.height * 3))
    for i, t in enumerate((-1, 3.2, 10.4)):
        sheet.paste(frame(t), (0, base.height*i))
    palette = sheet.quantize(colors=256, dither=Image.Dither.NONE)
    del sheet
    path.parent.mkdir(parents=True, exist_ok=True)
    # Stream each changed rectangle instead of keeping a full 8.5s filmstrip
    # in memory. Equal frames still have a 40ms delay on a one-pixel region.
    previous = None
    with path.open('wb') as stream:
        for i in range(-12, 201):
            picture = frame(i * .8).quantize(palette=palette, dither=Image.Dither.NONE)
            indices = np.asarray(picture)
            if previous is None:
                stream.writelines(GifImagePlugin.getheader(picture, info={'loop': 0})[0])
                rect = (0, 0, picture.width, picture.height)
            else:
                changed = indices != previous
                cols = np.flatnonzero(changed.any(axis=0))
                rows = np.flatnonzero(changed.any(axis=1))
                rect = ((int(cols[0]), int(rows[0]), int(cols[-1])+1, int(rows[-1])+1)
                        if len(cols) else (0, 0, 1, 1))
            stream.writelines(GifImagePlugin.getdata(picture.crop(rect), offset=rect[:2],
                                                     duration=40, disposal=1))
            previous = indices
        stream.write(b';')


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('jar', type=Path)
    cli.add_argument('output', type=Path, help='Animated GIF path')
    args = cli.parse_args()
    presentation(args.output, args.jar)
