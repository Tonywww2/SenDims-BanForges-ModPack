"""Mizushi blade. Use --out <.../model/sukuna> [--preview file.png].

A pierced double-edged blade, with eight open windows and the original hand/tip
anchors. No scabbard. All colors, including the guard and light, use one atlas.
"""
import argparse
import math
from pathlib import Path

from PIL import Image, ImageDraw

from domain_blades import export, Mesh, render, font
from generate_zenith_final_model import loft
from mizushi_guard import CENTER, add_guard, add_wheel, paint_guard, paint

ROOT, TIP, FRACTURE = 34., 315., 125.
EYES = tuple(range(80, 284, 29))
CUTS = ((-7.9, 0.), (-2.0, .246), (2., .246), (7.9, 0.))
RIDGE = .64


def uv(x, y):
    return (x + .5) / 256, 1 - (y + .5) / 256


def profile(s):
    t = (s - ROOT) / (TIP - ROOT)
    point = max(0., (s - 291.) / 24.)
    w = (8.65 - 3.1 * t) * (1 - .986 * point ** 1.54)
    if s == ROOT:
        w = 4.3
    d = (1.76 - .62 * t) * (1 - .95 * point ** 1.55)
    return 18 * t ** 2, w, d


def blade_uv(s, u):
    return uv(46 + u * 43, 2 + 251 * (s - ROOT) / (TIP - ROOT))


def edge(pose):
    """Paired cutting bevels around a continuous plate, open all the way through.

    Each section joins at the centre when the aperture width is zero. Where
    the rails part, their inner edges are joined front to back, leaving a hole.
    The broken hilt and detached tip share the same non-planar fracture.
    """
    mesh, index = Mesh(), {}
    stations = {ROOT: 0., 53.: 0., FRACTURE: 0., 297.: 0., 305.: 0., 311.: 0., TIP: 0.}
    stations.update((c + offset, width) for c in EYES for offset, width in CUTS)
    rows = sorted(s for s in stations
                  if not (pose == 'damaged' and s > FRACTURE)
                  and not (pose == 'fragment' and s < FRACTURE))

    def vertex(s, half, face, k):
        u = half * (stations[s], RIDGE, 1.)[k]
        z = 0 if k == 2 else face
        key = (s, u, z)
        if key not in index:
            y, w, d = profile(s)
            dx = 0.
            if s == FRACTURE and pose != 'whole':
                dx = (-4.75, 2.9, -.55)[k] if half > 0 else (-4.75, 3.3, -2.85)[k]
            index[key] = len(mesh.vertices)
            mesh.vertices.append((-s + dx, y + w * u, d * z))
        return index[key], blade_uv(s, u)

    def polygon(corners, flip, tint=None):
        if flip:
            corners = corners[::-1]
        indices, coords = zip(*corners)
        if tint:
            coords = [paint(tint)] * len(corners)
        for i in range(1, len(indices) - 1):
            ids = (0, i, i + 1)
            mesh.triangle([indices[j] for j in ids], [coords[j] for j in ids])

    for half in (1, -1):
        for a, b in zip(rows, rows[1:]):
            for face in (1, -1):
                for k in (0, 1):
                    polygon([vertex(a, half, face, k), vertex(a, half, face, k + 1),
                             vertex(b, half, face, k + 1), vertex(b, half, face, k)],
                            half * face < 0)
            if stations[a] or stations[b]:
                polygon([vertex(a, half, 1, 0), vertex(b, half, 1, 0),
                         vertex(b, half, -1, 0), vertex(a, half, -1, 0)],
                        half < 0, 'ruby' if stations[a] != stations[b] else 'lacquer')
        for s in (rows[0], rows[-1]):
            flip = (s == rows[0]) != (half > 0)
            corners = [vertex(s, half, 1, 1), vertex(s, half, 1, 0),
                       vertex(s, half, -1, 0), vertex(s, half, -1, 1)]
            polygon(corners, flip, 'ruby' if s == FRACTURE else 'iron')
            polygon([corners[0], corners[3], vertex(s, half, 1, 2)], flip, 'tip')
    return mesh


def band(mesh, rings, colors, cap='iron', loop=False):
    """Cast stepped sections with a distinct material on each bevel."""
    shade = paint(cap)
    part = loft(rings, lambda i, j: shade, shade, shade, closed_path=loop)
    n = len(rings[0])
    for i, color in enumerate(colors):
        for j in range(n):
            start = 2 * (i * n + j)
            name = color if isinstance(color, str) else color[j % len(color)]
            part.uvs[start] = part.uvs[start + 1] = (paint(name),) * 3
    mesh.add(part)


def oval(x, height, depth, n=8):
    return [(x, height * math.cos(2 * math.pi * j/n), depth * math.sin(2 * math.pi * j/n))
            for j in range(n)]


def jewel(mesh, x, y, side, sections, colors, cap):
    rings = [[(x - a, y, side * z), (x, y + b, side * z),
              (x + a, y, side * z), (x, y - b, side * z)] for z, a, b in sections]
    band(mesh, rings, colors, cap)


def embers(light, positions):
    # Short burning lozenges between the open windows, clear of the break.
    for s in positions:
        y, w, d = profile(s)
        length = 3.1 if s == 296 else 4.3
        for side in (-1, 1):
            jewel(light, -s, y, side, [(d - .14, length, .165*w), (d + .17, length * .9, .12*w)],
                  ['coal'], 'fire')


def open_seals(light, centers):
    # The eight openings stay hollow until the domain lights them from within.
    # Both faces have the same tapered, incandescent core and a single dark slit.
    for s in centers:
        y, w, depth = profile(s)
        for sign in (-1, 1):
            rings = []
            for z, k in [(-depth, .72), (0, 1.), (depth, .72)]:
                rings.append([(-s + sign*x*k, y + dy*w*k, z)
                              for x, dy in [(7.8, 0.), (.36, .245), (1.36, 0.), (.36, -.245)]])
            band(light, rings, ['ruby', 'ruby'], 'gold')


def hilt(mesh, light):
    add_guard(mesh)
    # The broad front of the habaki tapers to the two faces of the plate.
    band(mesh, [oval(*p) for p in [(-36.5, 9.7, 6.1), (-38., 10.6, 6.05),
                                    (-39.4, 10.6, 6.05), (-41.1, 9.9, 5.8),
                                    (-44., 9.45, 4.2), (-52., 8.5, 3.9), (-53., 8.55, 3.2)]],
         ['bronze', 'glint', 'brass', 'black', 'lacquer', 'brass'], 'iron')
    for side in (-1, 1):
        # Bronze diamond bezel and a small inset coal.
        jewel(mesh, -47.1, 0, side, [(3.25, 7.0, 5.5), (4.95, 6., 4.4), (5.18, 4.5, 3.35)],
              [('brass', 'bronze', 'brass', 'gold'), 'glint'], 'black')
        jewel(light, -47.1, 0, side, [(5.14, 3.35, 1.32), (5.55, 2.6, .83)], ['ruby'], 'fire')
        # A matched pair of split ivory teeth against the blackened steel.
        rings = [[(x, side * (y + q * w), z * d)
                  for q, z in [(1, 0), (.45, 1), (-.61, .89), (-1., 0), (-.61, -.89), (.45, -1)]]
                 for x, y, w, d in [(-40.1, 7.3, 1.45, 1.6), (-45., 7.8, 2.9, 2.7),
                                     (-51., 7.05, 2.3, 2.15), (-56.5, 5.4, 1.55, 1.98),
                                     (-61., 3., .14, 1.8)]]
        band(mesh, rings, ['bronze', ('bone', 'marrow', 'ochre', 'ochre', 'marrow', 'bone'),
                           ('tip', 'bone', 'marrow', 'marrow', 'bone', 'tip'),
                           ('bone', 'tip', 'bone', 'bone', 'tip', 'bone')], 'tip')

    band(mesh, [oval(*p) for p in [(-31.2, 7., 5.9), (-29.2, 7.2, 5.8), (-26., 6.85, 5.8),
                                    (-24.75, 6.95, 5.95), (-23.6, 6.05, 5.4)]],
         ['glint', 'black', 'gold', 'bronze'])
    mesh.add(wrap([(-24., 6.1, 5.43), (3., 5.6, 5.),
                   (30., 5.96, 5.25)]))
    band(mesh, [oval(*p) for p in [(29.7, 5.96, 5.36), (30.7, 6.9, 5.9), (32., 6.9, 5.96),
                                    (33.6, 6.5, 5.6), (37., 6.9, 5.83), (40., 5.3, 4.85),
                                    (41.8, 3.3, 3.3), (43., 2.4, 2.4)]],
         ['bronze', 'gold', 'black', 'lacquer', ('marrow', 'bone', 'bone', 'marrow'),
          'brass', 'glint'], 'iron')
    for side in (-1, 1):
        jewel(mesh, 35.7, 0., side, [(5.2, 4.45, 3.12), (6., 3.95, 2.45)],
              [('brass', 'bronze', 'gold', 'glint')], 'iron')
        jewel(light, 35.7, 0, side, [(5.95, 2.5, 1.38), (6.34, 2., .92)], ['ruby'], 'ruby')


def wrap(stations):
    n = len(stations) - 1
    return loft([oval(*section) for section in stations],
                lambda i, j: uv(100 + 10.5 * j, 2 + 251 * i / n), paint('black'), paint('black'))


def materials():
    atlas = Image.new('RGB', (256, 256), '#231a23')
    paint_guard(atlas)
    colors = atlas.load()
    for row in range(256):
        s = ROOT + (TIP - ROOT) * (row - 2) / 251
        delta = min(abs(s - c) for c in EYES)
        aperture = max(0., min(.246, (7.9 - delta) * .246 / 5.9))
        # Along each pierced ridge, ink -> crimson -> cinnabar -> dark steel.
        # A wavy hamon and a narrow reflected glint follow both cutting edges.
        for x in range(93):
            u = abs((x - 46) / 43.)
            bevel = .79 + .054 * math.sin(.49 * s) + .026 * math.sin(.92 * s + .33)
            dist = u - aperture
            if u >= .96:
                color = (255, 245, 212)
            elif u > bevel:
                color = (220, 210, 197) if u < .905 else (243, 232, 205)
            elif u > bevel - .038:
                color = (255, 245, 222)
            elif u >= RIDGE:
                color = (142, 135, 151)
            elif u > .58:
                color = (79, 67, 82)
            elif u > .537:
                color = (30, 21, 37)
            elif delta <= 8.9 and dist < .06:
                color = (242, 70, 48)
            elif delta <= 10.4 and dist < .128:
                color = (162, 31, 44)
            elif delta <= 10.7 and dist < .163:
                color = (86, 23, 40)
            elif delta > 8 and abs((delta - 8) / 12 - u) < .044:
                color = (195, 108, 56) if delta < 13 else (109, 49, 57)
            elif abs(u - .467) < .021:
                color = (115, 51, 48)
            elif u < .14:
                color = (62, 20, 34)
            else:
                color = (43, 34, 50)
            pulse = int(6 * math.cos(s * .07) + 3 * math.sin(22 * u + .11 * s))
            colors[x, row] = tuple(min(255, c + pulse) for c in color)

        # Black silk in alternating over/under plaits. Red ray skin shows
        # through seven tapered windows on either broad face of the tsuka.
        v = 7 * (row - 2) / 251
        for x in range(96, 189):
            u = (x - 100) / 42
            a, b = ((v + direction * u) % 1 for direction in (1, -1))
            m = min(a, 1-a)
            n = min(b, 1-b)
            if min(m, n) > .168:
                color = (182, 29, 49) if min(m, n) > .24 else (115, 24, 36)
                if min(m, n) > .395:
                    color = (243, 128, 66)
                elif (x + 2 * row) % 5 == 1:
                    color = (217, 50, 55)
            else:
                signed = a if (m < .168 and (n >= .168 or int(v + u + .5) % 2)) else b
                signed = (signed + .5) % 1 - .5
                if abs(signed) > .124:
                    color = (14, 9, 19)
                elif signed < -.076:
                    color = (99, 79, 84)
                elif signed < -.034:
                    color = (68, 56, 68)
                elif signed < .05:
                    color = (44, 35, 49)
                else:
                    color = (32, 25, 37)
            colors[x, row] = color
    return atlas


def icon(broken):
    """A tilted eight-spoke silhouette fits inside the actual 16px inventory slot."""
    body, glow = Mesh(), Mesh()
    # The small blade has broader bevels so even its 16px view has a light edge.
    sections = [(0, .0, 1.18), (3, -.16, 1.17), (6.25, -.19, 1.12)]
    if not broken:
        sections.extend([(10., -.12, 1.02), (12.6, .02, .85), (13.94, .04, .06)])
    profile2d = [(-1, 0, -.51), (-.42, .41, .42), (.42, .41, .08),
                 (1, 0, .28), (.42, -.41, .08), (-.42, -.41, .42)]
    rings = [[(x + (jag if broken and x == 6.25 else 0), y + across*w, z)
              for across, z, jag in profile2d] for x, y, w in sections]
    body.add(loft(rings, lambda i, j: blade_uv(ROOT + (TIP-ROOT)*sections[i][0] / 13.94,
                                               profile2d[j % 6][0]), paint('iron'), paint('tip')))
    for s in ((2.9, 4.9) if broken else (2.9, 5.72, 8.54, 11.36)):
        jewel(glow, s, -.12, 1, [(.39, .94, .34), (.49, .72, .27)], ['ruby'], 'fire')
    body.add(wrap([(-5.74, .72, .56), (.0, .78, .55)]))
    band(body, [oval(*p) for p in [(-6.61, .38, .25), (-6.19, .83, .58), (-5.55, .77, .57)]],
         ['glint', 'brass'])
    # Tilt the small wheel to reveal the circle and its round tips at GUI scale.
    # Its near side leans over the grip, so the blade always lies on top of the far side.
    ring, shine = Mesh(), Mesh()
    add_guard(ring, small=True)
    add_wheel(ring, shine, small=True)
    for mesh, part in ((body, ring), (glow, shine)):
        mesh.add(part, lambda p: ((-.855*(p[0]-CENTER) + .519*p[2]) * .108,
                                  p[1]*.108, (-.519*(p[0]-CENTER) - .855*p[2]) * .108 + .33))
    origin = 0.5 if broken else 2.5
    for part in (body, glow):
        part.vertices = [(((x+y)/math.sqrt(2) - origin)/.128,
                          ((y-x)/math.sqrt(2) + origin)/.128, 26 + 5.8*z)
                         for x, y, z in part.vertices]
    return body, glow


def model():
    groups = {}
    for pose, name in [('whole', 'blade'), ('damaged', 'blade_damaged'), ('fragment', 'blade_fragment')]:
        body, light = edge(pose), Mesh()
        if pose != 'fragment':
            hilt(body, light)
        else:
            embers(light, [152.5, 181.5])
        groups[name], groups[name + '_luminous'] = body, light
    wheel, rim = Mesh(), Mesh()
    add_wheel(wheel, rim)
    groups['shrine_wheel'], groups['shrine_wheel_luminous'] = wheel, rim
    for band_id, positions in enumerate([(65.5, 94.5, 123.5), (152.5, 181.5, 210.5), (239.5, 268.5, 296.)]):
        marks = Mesh()
        embers(marks, positions)
        open_seals(marks, EYES[3 * band_id:3 * band_id + 3])
        groups[f'shrine_embers_{band_id}'] = marks
    for name in ('item_blade', 'item_bladens', 'item_damaged'):
        groups[name], groups[name + '_luminous'] = icon(name == 'item_damaged')
    return groups


def view_layers(groups, atlas, name, active=False, angle=0.):
    if name == 'wheel':
        hub = Mesh()
        add_guard(hub)
        yield hub, atlas, False
        yield groups['shrine_wheel'], atlas, False
        yield groups['shrine_wheel_luminous'], atlas, True
        return
    yield groups[name], atlas, False
    yield groups[name + '_luminous'], atlas, True
    if name in ('blade', 'blade_damaged'):
        def spin(p):
            return (p[0], math.cos(angle)*p[1] - math.sin(angle)*p[2],
                    math.sin(angle)*p[1] + math.cos(angle)*p[2])
        for glow in (False, True):
            part = Mesh()
            part.add(groups['shrine_wheel' + ('_luminous' if glow else '')], spin)
            yield part, atlas, glow
        if active:
            for i in range(3):
                yield groups[f'shrine_embers_{i}'], atlas, True


def presentation(path, groups, atlas):
    canvas = Image.new('RGB', (1560, 1030), '#160f17')
    d = ImageDraw.Draw(canvas)
    d.text((38, 20), '咒王刀「御厨子」', font=font(36), fill='#fff0d2')
    d.text((365, 35), 'MIZUSHI    /    SEN DIMS', font=font(19), fill='#ffad77')
    d.text((1516, 49), '领 域 展 开    ·    伏 魔 御 厨 子', anchor='rm', font=font(20), fill='#ffd8ba')
    d.line((42, 96, 1518, 96), fill='#75453a', width=2)

    def view(title, box, name, camera, active=False, focus=None):
        x, y, w, h = box
        d.rectangle((x, y, x+w, y+h), fill='#302631')
        d.text((x+18, y+13), title, font=font(18), fill='#efc5ab')
        parts = list(view_layers(groups, atlas, name, active, .4 if active else 0.))
        render(canvas, parts, (x + 4, y + 42, x + w - 4, y + h - 4), camera,
               inventory=name.startswith('item_'), focus=focus)

    view('01    常态', (40, 120, 236, 865), 'blade', (0, .03, 1))
    view('02    领域展开', (290, 120, 236, 865), 'blade', (.14, -.14, 1), True)
    view('03    折损', (540, 120, 236, 865), 'blade_damaged', (.42, .05, 1))
    view('04    轮轴与刃根', (790, 120, 354, 563), 'blade', (.52, .015, 1), True,
         focus=((-43, 0, 0), 4.38))
    view('05    八辐法轮', (1158, 120, 362, 563), 'wheel', (-1, .23, .72),
         focus=((CENTER, 0, 0), 4.68))
    view('06    物品栏', (790, 697, 234, 288), 'item_blade', (0, 0, 1))
    view('07    折损图标', (1038, 697, 234, 288), 'item_damaged', (0, 0, 1))
    view('08    碎刃', (1286, 697, 234, 288), 'blade_fragment', (0, .07, 1))
    path.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(path)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--out', required=True, type=Path)
    cli.add_argument('--preview', type=Path)
    args = cli.parse_args()
    groups = model()
    atlas = materials()
    args.out.mkdir(parents=True, exist_ok=True)
    export(args.out / 'mizushi.obj', groups)
    atlas.save(args.out / 'mizushi.png')
    if args.preview:
        presentation(args.preview, groups, atlas)
    print({key: len(m.faces) for key, m in groups.items()})


if __name__ == '__main__':
    main()
