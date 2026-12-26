"""Six Eyes katana. Build the Forge assets with --out <.../model/limitless>.
Use --preview <path.png> for orthographic inspection of the actual model groups.

The native grip pivot is (0,0,0), the tip faces -X. The scabbard uses the same
sori as the blade. All material colors, including additive passes, share one
256 x 256 atlas. No external models, textures, or runtime shader are needed.
"""
import argparse
import math
from pathlib import Path

from PIL import Image, ImageDraw

from domain_blades import export, Mesh, render, font
from generate_zenith_final_model import loft

ROOT, LENGTH = -36.0, 286.0
BREAK = .37
# Strips on the material atlas. Keep the texel at each end inside its strip.
EDGE, SAYA, HILT = (2, 59), (66, 121), (130, 169)
INKS = {
    'black': '0a0a1b', 'ink': '171733', 'steel': '37496c', 'titanium': '7d93b8',
    'silver': 'bddaff', 'porcelain': 'ecf5ff', 'white': 'ffffff', 'indigo': '2b2180',
    'violet': '744aff', 'lilac': 'c399ff', 'ocean': '1144bd', 'cyan': '10caff',
    'ice': '83eeff', 'ruby': 'cd1346', 'flare': 'ff596e', 'violet_light': 'cb66ff',
    'azure_light': '0889c7', 'ice_light': '17cff8', 'red_light': 'ce183c',
    'glint': '99d9ff', 'night': '121032', 'pearl': 'ddddff',
}


def uv(x, y):
    return (x + .5) / 256, 1 - (y + .5) / 256


def strip(region, u, t):
    return uv(region[0] + u * (region[1] - region[0]), 2 + t * 251)


def paint(name):
    return uv(249, 5 + list(INKS).index(name) * 11)


def solid(rings, material, caps=None, loop=False):
    color = paint(material)
    mapping = lambda i, j: color
    cap = paint(caps) if caps else color
    return loft(rings, mapping, cap, cap, closed_path=loop)


def rim(rings, materials):
    # Each facet samples a single swatch. Adjacent sides must not interpolate
    # through unrelated swatches when the model is mipmapped.
    mesh = solid(rings, materials[0], loop=True)
    mesh.uvs = [(paint(materials[i // 2 % len(materials)]),) * 3
                for i in range(len(mesh.faces))]
    return mesh


def center(t):
    # A shallow arc joins the hilt tangentially at the collar.
    return 2.4 - 24 * max(t, 0) ** 2


def profile(t):
    # The yokote begins at 89%. Taper towards the spine instead of ending
    # the katana in a symmetric spear point.
    k = max(0, (t - .89) / .11)
    width = 6.65 - 1.6 * t
    back = center(t) - width + .5 * k * k
    cut = back + 2 * width * (1 - .985 * k ** 2.1)
    return back, cut, 1.36 * (1 - .34 * t) * (1 - .93 * k ** 2)


def blade_section(t, broken):
    low, high, d = profile(t)
    section = [(0, 0), (.055, .61), (.29, 1), (.68, .67), (1, 0),
               (.68, -.67), (.29, -1), (.055, -.61)]
    # A single fracture contour is shared by the broken sword and its loose tip.
    jag = [-2.6, -1, 4, -4.4, 1.1, -4.4, 4, -1] if broken else [0] * len(section)
    return [(ROOT - LENGTH * t + jag[j], low + u * (high - low), z * d)
            for j, (u, z) in enumerate(section)]


STATIONS = (0, .045, .11, .18, .25, .32, BREAK, .44, .51, .59, .67, .75,
            .82, .89, .93, .96, .98, .993, 1)


def edge(part):
    ts = STATIONS
    if part == 'damaged':
        ts = [t for t in ts if t <= BREAK]
    if part == 'fragment':
        ts = [t for t in ts if t >= BREAK]
    rings = [blade_section(t, part != 'blade' and t == BREAK) for t in ts]
    coords = (0, .055, .29, .68, 1, .68, .29, .055)
    return loft(rings, lambda i, j: strip(EDGE, coords[j % 8], ts[i]),
                paint('lilac'), paint('ice'))


def seam(part):
    # The luminous inlay follows the cutting bevel on both sides. Use the
    # same stations as the edge so it never wanders under the metal at the tip.
    lights = Mesh()
    start, end = {'blade': (.058, .941), 'damaged': (.058, .343),
                  'fragment': (.399, .941)}[part]
    ts = [start] + [t for t in STATIONS if start < t < end] + [end]
    for sign in (1, -1):
        rings = []
        for t in ts:
            low, high, depth = profile(t)
            half = .003 if t in (start, end) else .027
            ring = []
            for u, lift in ((.348 - half, .04), (.348 + half, .04),
                            (.348 + half, .115), (.348 - half, .115)):
                z = depth * (1 - .33 * (u - .29) / (.68 - .29))
                ring.append((ROOT - LENGTH * t, low + (high - low) * u, sign * (z + lift)))
            rings.append(ring)
        lights.add(solid(rings, 'azure_light'))
    return lights


def oval_rail(sections, n=8, y=lambda x: 2.4):
    return [[(x, y(x) + a * math.cos(j * math.tau / n), b * math.sin(j * math.tau / n))
             for j in range(n)] for x, a, b in sections]


def gem(x, y, depth, width, height, r, material, side=1, segments=8):
    rings = []
    for dz, s in ((0, .77), (.36, 1), (1, .45)):
        rings.append([(x + width * s * math.cos(a), y + height * s * math.sin(a),
                       side * (depth + r * dz))
                      for a in (i * math.tau / segments for i in range(segments))])
    return solid(rings, material)


def stepped(rings, finishes, cap):
    """A closed fitting with a separate metal finish on each bevel."""
    part = solid(rings, cap)
    n = 2 * len(rings[0])
    assert len(finishes) == len(rings) - 1
    for i, color in enumerate(finishes):
        part.uvs[i*n:(i+1)*n] = [(paint(color),) * 3] * n
    return part


def lens(x, y, side, sections, tile, n=12):
    """A faceted cabochon with an upright, continuous image across its table."""
    rings = []
    for depth, radius in sections:
        rings.append([(x + radius * math.cos(a), y + radius * math.sin(a), side * depth)
                      for a in (i * math.tau / n for i in range(n))])
    part = solid(rings, 'night')
    u, v, span = tile
    scale = span / max(r for _, r in sections)
    coords = [uv(u + side * (py - y) * scale, v + (px - x) * scale)
              for px, py, _ in part.vertices]
    part.uvs = [tuple(coords[i] for i in face) for face in part.faces]
    return part


def iris(mesh, light, side):
    # An almond-shaped, bevelled outer eyelid. The lens is set into the final
    # step, deep enough to keep the two facets in contact at oblique angles.
    rings = []
    for depth, size in ((4.96, .79), (6.2, 1), (7.0, .94), (7.5, .86)):
        ring = []
        for i in range(16):
            a = math.tau * i / 16
            x = -33 + size * 8.35 * math.cos(a) * (1 - .41 * abs(math.sin(a)))
            y = 2.4 + size * 12.6 * math.sin(a)
            ring.append((x, y, side * depth))
        rings.append(ring)
    lid = stepped(rings, ['ink', 'silver', 'steel'], 'ink')
    # Map the upper face only; the facets of the setting stay metallic.
    for i in range(len(lid.faces) - 14, len(lid.faces)):
        lid.uvs[i] = tuple(uv(210 + side * (lid.vertices[v][1] - 2.4) * 2.65,
                               24 + (lid.vertices[v][0] + 33) * 2.65)
                           for v in lid.faces[i])
    mesh.add(lid)
    mesh.add(lens(-33, 2.4, side, [(7.34, 5.81), (8.38, 4.95), (9.16, 3.24)],
                  (210, 88, 30), 16))
    # Restrict fullbright to the catchlight, keeping the pupil pitch-black.
    light.add(gem(-35.1, 2.4 - side * 2.45, 8.89, .68, .84, .52, 'glint', side, 6))


def socket(mesh, light, sign):
    # The last arc of each lobe tucks into a gunmetal socket; both sides of
    # the mount have a raised silver lip and a recessed crown-cut gemstone.
    x, y = -39.5, 2.4 + sign * 26.45
    rings = []
    for z, r in ((-3.26, 4.42), (-2.7, 5.09), (-1.25, 5.31),
                 (1.25, 5.31), (2.7, 5.09), (3.26, 4.42)):
        rings.append([(x + r * math.cos(a), y + r * math.sin(a), z)
                      for a in (j * math.tau / 10 for j in range(10))])
    mesh.add(stepped(rings, ['silver', 'steel', 'ink', 'steel', 'silver'], 'night'))
    for side in (1, -1):
        tile = (226 if sign == 1 else 193, 145, 14.6)
        mesh.add(lens(x, y, side, [(3.12, 3.96), (4.44, 3.09), (5.65, 1.81)], tile, 8))
        # A tiny bright kite on the crown. Light never covers the edge facets.
        light.add(gem(x - .05, y, 5.43, 1.48, 1.12, .51,
                      'azure_light' if sign == 1 else 'red_light', side, 4))


def guard(mesh, light):
    # Each open lobe has a narrow satin spine, a polished bevel and a dark
    # inner facet. The coloured trace is inset on the outer bevel only.
    n = 24
    for sign in (1, -1):
        rail, filament = [], []
        for i in range(n):
            a = math.tau * i / n
            t = (1 - math.cos(a)) / 2
            x = -33 - 6.5 * t + 10.4 * math.sin(a) * (.7 + .5 * t)
            y = 2.4 + sign * (3.6 + 26.05 * t)
            z = sign * 4.3 * math.sin(a)
            w = 2.22 + .64 * math.cos(a - .72)
            dx, dy = math.sin(a), -sign * 1.1 * math.cos(a)
            rail.append([(x + u * w * dx, y + u * w * dy, z + 2.15 * v)
                         for u, v in [(-1, 0), (-.37, 1), (.56, .82),
                                      (1, 0), (.56, -.82), (-.37, -1)]])
            if 2 <= i <= 10:
                s = .08 if i in (2, 10) else .55
                filament.append([(x + (w + u * s) * dx, y + (w + u * s) * dy, z + v)
                                 for u, v in [(-.9, -.84), (.3, -.65), (.3, .65), (-.9, .84)]])
        mesh.add(rim(rail, ['ink', 'silver', 'porcelain', 'titanium', 'silver', 'ink']))
        light.add(solid(filament, 'azure_light' if sign == 1 else 'red_light'))
        socket(mesh, light, sign)

    # Low transverse six-point support frame behind the central eye.
    rails = []
    for j in range(12):
        a = j * math.tau / 12
        ry, rz = (14.5, 5.4) if j % 2 == 0 else (10.2, 3.65)
        rails.append([(-33 + dx, 2.4 + (ry + w) * math.cos(a), (rz + w) * math.sin(a))
                      for dx, w in ((-.8, -1.6), (-1.5, .55), (0, 1.4), (1.5, .55), (.8, -1.6))])
    mesh.add(rim(rails, ['black', 'silver', 'titanium', 'steel', 'ink']))
    mesh.add(solid(oval_rail([(-40, 7.7, 6), (-32.5, 8.8, 6.35), (-26.8, 6.3, 5.2)]), 'ink'))
    for side in (1, -1):
        iris(mesh, light, side)


def grip(mesh, light):
    # A lightly waisted oval grip. Each crossing of the silk lies on a raised
    # turn, registered to the warp in the hilt strip of the atlas.
    sections = []
    for i in range(17):
        t = i / 16
        lift = .3 * abs(2 * t - 1) + (.18 if i % 2 else -.05)
        sections.append((-28 + t * 67, 4.96 + lift, 3.95 + lift))
    mesh.add(loft(oval_rail(sections), lambda i, j: strip(HILT, j / 8, i / 16),
                  paint('silver'), paint('silver')))
    mesh.add(stepped(oval_rail([(-29, 6.15, 5.12), (-27.4, 6.3, 5.31),
                                (-25.2, 6, 5), (-24.5, 5.56, 4.55)]),
                     ['silver', 'ink', 'titanium'], 'ink'))
    mesh.add(stepped(oval_rail([(36.8, 5.5, 4.52), (37.7, 5.86, 4.82),
                                (39.2, 5.86, 4.82), (42.9, 5.35, 4.51),
                                (44.7, 5.11, 4.29), (47.1, 4.15, 3.05), (48.2, 2.25, 2.05)]),
                     ['ink', 'silver', 'steel', 'ink', 'night', 'titanium'], 'steel'))
    light.add(solid(oval_rail([(43.05, 5.48, 4.65), (43.86, 5.38, 4.55)]), 'violet_light'))
    # A stepped habaki breaks the polished blade into steel / ink / silver.
    mesh.add(stepped(oval_rail([(-37.4, 7.15, 3.8), (-41.8, 7.32, 3.1),
                                (-43.45, 7.42, 3.12), (-44.7, 7.12, 2.9),
                                (-46.05, 6.96, 2.72), (-47.7, 6.66, 2.24)]),
                     ['silver', 'porcelain', 'ink', 'titanium', 'silver'], 'steel'))
    guard(mesh, light)


def scabbard():
    mesh, light = Mesh(), Mesh()
    ts = [0, .018, .07, .135, .21, .285, .36, .445, .53, .615, .7, .785,
          .87, .94, .985, 1.02]
    sections = [(ROOT - t * LENGTH, 9.25 - 1.68 * t, 4.32 - .58 * t) for t in ts]
    axis = lambda x: center((ROOT - x) / LENGTH)
    rings = oval_rail(sections, 12, axis)
    mesh.add(loft(rings, lambda i, j: strip(SAYA, j / 12, ts[i] / ts[-1]),
                  paint('black'), paint('steel')))
    mesh.add(stepped(oval_rail([(-36.6, 9.4, 4.7), (-37.8, 9.9, 4.95),
                                (-42.4, 9.89, 4.98), (-43.55, 10, 5.01),
                                (-45.3, 9.5, 4.71), (-46.2, 9.36, 4.52)], 12, axis),
                     ['titanium', 'ink', 'steel', 'silver', 'night'], 'ink'))
    mesh.add(stepped(oval_rail([(-318.5, 7.88, 3.94), (-319.7, 8.2, 4.1),
                                (-321.8, 8.3, 4.18), (-323.2, 8.18, 4.12),
                                (-330, 7.5, 3.75), (-333.7, 4.62, 3.28),
                                (-335, 2., 1.5)], 12, axis),
                     ['ink', 'silver', 'titanium', 'steel', 'ink', 'silver'], 'steel'))
    light.add(solid(oval_rail([(-40.2, 10, 5.14), (-41.15, 10, 5.14)], 12, axis), 'azure_light'))
    # The black binding crosses the lacquered saya, with two split fabric ends.
    for sign in (-1, 1):
        band = []
        for x in (-79, -74):
            band.append([(x + 7 * sign * math.cos(a), axis(x) + 9.6 * math.cos(a),
                          (5.15 + sign * .2) * math.sin(a))
                         for a in (j * math.tau / 12 for j in range(12))])
        mesh.add(solid(band, 'ink'))
    # A knotted silver clasp with the two colours mixed into an amethyst.
    for side in (-1, 1):
        rings = []
        for z, r in ((4.42, .82), (5.56, 1), (6.36, .88), (6.67, .7)):
            rings.append([(-76.7 + r * 7.18 * math.cos(a), .7 + r * 5.1 * math.sin(a), z * side)
                          for a in (i * math.tau / 6 for i in range(6))])
        mesh.add(stepped(rings, ['ink', 'silver', 'titanium'], 'night'))
        mesh.add(gem(-76.7, .7, 6.48, 3.95, 2.25, 1.35, 'violet', side, 4))
        light.add(gem(-77.05, .7, 7.42, 2.19, 1.12, .66, 'lilac', side, 4))

    # Flat silk tails twist along separate rails. Woven silver borders remain
    # continuous across the fold, with the undersides a darker blue.
    for sign in (1, -1):
        strip_rings = []
        tail_x, tail_y = -129 - 6 * sign, -16 + 3.8 * sign
        for x, y, z, w, twist in [(-77, .7, 5.41, 1.86, .4), (-86, -7, 5.38, 2.7, -.25),
                                    (-96, -9 + 1.8 * sign, 5.37, 2.82, .88),
                                    (-106, -9.7 + 4.25 * sign, 4.69, 2.71, .21),
                                    (-118, -10.1 + 4.21 * sign, 5.1, 2.48, -.93),
                                    (-124 - 4 * sign, -14 + 3.7 * sign, 4.56, 2.24, -.68),
                                    (tail_x, tail_y, 4.5, 1.82, -.08)]:
            strip_rings.append([(x, y + w * u, z + sign * .21 + .35 * v + twist * sign * u)
                                for u, v in [(-1, -1), (-1, 1), (1, 1), (1, -1)]])
        x0 = 178 if sign > 0 else 211
        mesh.add(loft(strip_rings, lambda i, j: uv(x0 + (0, 0, 27, 27)[j % 4], 168 + i * 13),
                      paint('steel'), paint('silver')))
        # Small crimped tips, with a different stone enamel on each tail.
        ferrule = []
        for along, width, depth in ((-2.3, 2.2, .73), (-1.1, 2.3, .8),
                                    (.8, 2.18, .77), (2.55, .77, .53)):
            ferrule.append([(tail_x - along, tail_y - .33 * along + u * width,
                             4.54 + sign * .21 + depth * v - .19 * u * sign)
                            for u, v in [(-1, -1), (-1, 1), (1, 1), (1, -1)]])
        accent = 'ice' if sign > 0 else 'lilac'
        mesh.add(stepped(ferrule, ['silver', accent, 'porcelain'], 'titanium'))
    return mesh, light


def icon(slot):
    """Small, purpose-built inventory solids, authored in 16-pixel slot space.
    Keep the two coloured foci on pixel centres at the smallest GUI scale.
    """
    damaged = slot == 'item_damaged'
    mesh, light = Mesh(), Mesh()
    # Local +X is up the blade. +Y is across the blade.
    sections = [(0, 0), (.21, .18), (.47, .3)]
    if not damaged:
        sections.extend([(.67, .25), (.87, .09), (.95, -.15), (1, -.57)])
    rings = []
    for t, shift in sections:
        w = (.99 - .25 * t) * (max(.035, (1 - t) / .13) if t > .87 else 1)
        rings.append([(t * 13.52 + (jag if damaged and t == .47 else 0),
                       shift + across * w, z)
                      for across, z, jag in [(-1, 0, -.28), (-.5, .40, .31), (1, 0, -.37), (-.5, -.4, .31)]])
    mesh.add(loft(rings, lambda i, j: strip(EDGE, (0, .25, 1, .25)[j % 4], sections[i][0]),
                  paint('steel'), paint('ice')))
    if slot == 'item_blade':
        rings = []
        for t in (0., .25, .55, .82, .97, 1.):
            w = .78 if t < .97 else .64
            rings.append([(t * 10.3, 2.15 + .4 * math.sin(math.pi * t) + w * math.cos(a),
                           -1.4 + .36 * math.sin(a))
                          for a in (j * math.tau / 8 for j in range(8))])
        mesh.add(loft(rings, lambda i, j: strip(SAYA, j / 8, (0, .25, .55, .82, .97, 1)[i]),
                      paint('black'), paint('silver')))
    mesh.add(loft(oval_rail([(-6.31, .76, .47), (-.1, .73, .47)], y=lambda x: 0),
                  lambda i, j: strip(HILT, j / 8, 1 - i), paint('ink'), paint('silver')))
    mesh.add(solid(oval_rail([(-6.62, .47, .32), (-6.14, .85, .49), (-5.78, .82, .49)],
                             y=lambda x: 0), 'ink'))
    for sign, tx, glow in ((-1, 226, 'azure_light'), (1, 193, 'red_light')):
        rail = []
        for j in range(12):
            a = math.tau * j / 12
            rail.append([((1.11 + .34 * w) * math.sin(a),
                          sign * (1.69 - (1.58 + .34 * w) * math.cos(a)), .42 + dz)
                         for w, dz in [(-1, 0), (0, .29), (1, 0), (0, -.29)]])
        mesh.add(rim(rail, ['ink', 'silver', 'ink', 'steel']))
        cy = sign * math.sqrt(8)
        mesh.add(gem(0, cy, .3, .93, .93, .42, 'steel', segments=6))
        mesh.add(lens(0, cy, 1, [(.59, .78), (.95, .46)], (tx, 145, 14), 8))
        light.add(gem(0, cy, .9, .36, .42, .13, glow, segments=4))
    # A single black pixel over the pupil used to hide the iris at GUI scale 1.
    # Reserve the centre pixel for the catchlight instead. The iris striations
    # and metal frame resolve independently on larger GUI scales.
    mesh.add(gem(0, 0, .31, 1.47, 1.82, .62, 'titanium', segments=8))
    mesh.add(lens(0, 0, 1, [(.72, 1.19), (1.13, .87)], (210, 88, 28), 8))
    light.add(gem(.105, -.08, 1.09, .3, .33, .15, 'ice_light', segments=5))
    x0, y0 = (7.5, 8.5) if damaged else (5.5, 10.5)
    # SlashBladeTEISR maps 0.008 slot widths per unit; the item model's
    # JSON gui transform does not apply to these inventory groups.
    for part in (mesh, light):
        part.vertices = [((x0 - 8 + (x + y) / math.sqrt(2)) / .128,
                          (y0 - 8 + (y - x) / math.sqrt(2)) / .128, 17. + z * 5.8)
                         for x, y, z in part.vertices]
    return mesh, light


def blindfold(upper):
    """Two sides of one sliding fold, permanently in native blade space.

    The wrap bows out over the cabochon and turns under at both ends. Its
    upper selvedge sits slightly above the lower one along the diagonal seam.
    Neither half needs a depth override or an animated texture.
    """
    mesh = Mesh()
    direction = -1 if upper else 1
    # Cross-section from the back corner over the padded fabric to the hem.
    section = [(0, -1.54), (0, -.32), (.14, .04), (.42, .12),
               (.73, .08), (.935, .10), (1, -.05), (1, -.76)]
    for side in (-1, 1):
        rings = []
        steps = 12
        for i in range(steps + 1):
            r = 2 * i / steps - 1
            y = 2.4 + 13.35 * r
            edge = direction * (7.97 - 1.74 * r * r - 2.23 * r ** 6)
            seam = .51 * math.sin(r * math.pi) - .55 * r - direction * .72
            ring = []
            for u, fold in section:
                offset = edge + (seam - edge) * u
                depth = 10.28 - 2.75 * r * r - 2.52 * r ** 6 - .034 * offset * offset
                if upper:
                    depth += .82 * u
                ring.append((-33 + offset, y, side * (depth + fold)))
            rings.append(ring)

        def mapping(i, j):
            # Each half samples a dedicated silk strip between the original
            # tiles. The inner return is unlit and uses the black ink swatch.
            if j == 0 or j >= 7:
                return paint('black')
            return uv(210 + side * (i / steps - .5) * 60,
                      (46 if upper else 121) + 7 * section[j][0])

        part = loft(rings, mapping, paint('ink'), paint('ink'))
        for row in range(steps):
            # Do not interpolate from a cloth tile into unrelated UV swatches
            # across either of the narrow vertical returns.
            for j in (0, 6, 7):
                index = 2 * (row * len(section) + j)
                color = paint('ink' if j == 0 else 'black')
                part.uvs[index:index+2] = [(color,) * 3] * 2
        mesh.add(part)
    return mesh


def awakened_eye():
    """Two iris haloes and six flares. Leave the dark pupil uncovered."""
    mesh = Mesh()
    for side in (-1, 1):
        for radius, width, tile in ((1.89, .22, (246, 245)), (4.75, .27, (252, 245))):
            rings = []
            for i in range(18):
                a = math.tau * i / 18
                ring = []
                for dr, rise in ((-width, .045), (0, .145), (width, .045), (0, -.075)):
                    r = radius + dr
                    z = 9.16 - .456 * max(0, r - 3.24) + rise
                    ring.append((-33 + r * math.sin(a), 2.4 + r * math.cos(a), side * z))
                rings.append(ring)
            mesh.add(loft(rings, lambda i, j: uv(*tile), closed_path=True))
        for i in range(6):
            a = math.tau * i / 6
            c, s = math.cos(a), math.sin(a)
            rings = []
            for r, width in ((2.28, .08), (3.23, .38), (4.41, .07)):
                z = 9.16 - .456 * max(0, r - 3.24)
                rings.append([(-33 + r*s + w*c, 2.4 + r*c - w*s, side * (z + rise))
                              for w, rise in [(-width, .03), (0, .14), (width, .03), (0, -.08)]])
            mesh.add(loft(rings, lambda i, j: uv(246, 252), uv(246, 252), uv(246, 252)))
    return mesh


def model():
    groups = {}
    for name in ('blade', 'damaged', 'fragment'):
        body, glow = edge(name), seam(name)
        if name != 'fragment':
            grip(body, glow)
        key = 'blade' if name == 'blade' else 'blade_' + name
        groups[key], groups[key + '_luminous'] = body, glow
    saya, accent = scabbard()
    groups['sheath'], groups['sheath_luminous'] = saya, accent
    for slot in ('item_blade', 'item_bladens', 'item_damaged'):
        groups[slot], groups[slot + '_luminous'] = icon(slot)
    # Extra parts are submitted explicitly by the in-hand blade renderer.
    # GUI and fragment poses retain their original mesh, UVs and lighting.
    groups['void_veil_upper'] = blindfold(True)
    groups['void_veil_lower'] = blindfold(False)
    groups['void_eye_luminous'] = awakened_eye()
    return groups


def materials():
    """Procedural UV strips, separate from the index of solid-color faces."""
    ink = {k: tuple(bytes.fromhex(v)) for k, v in INKS.items()}
    atlas = Image.new('RGB', (256, 256), ink['black'])
    px = atlas.load()
    def tint(a, b, t):
        t = min(max(t, 0.), 1.)
        return tuple(round(v + (w - v) * t) for v, w in zip(ink[a], ink[b]))

    for y in range(256):
        # Polished mune, black fuller, and a two-tone cloud temper. Reduce the
        # width of the fuller where it folds into the point of the kissaki.
        k = max(0, y - 221) / 34
        wave = round(42 + 2.5 * math.sin(.19 * y) + 1.7 * math.sin(.47 * y)
                     - 3 * abs(math.sin(.11 * y)) - 4 * k)
        for x in range(64):
            back = 20 - round(11 * k)
            if x < 5:
                c = 'porcelain'
            elif x < 8:
                c = 'titanium'
            elif x < back:
                c = 'black' if x < 10 or x >= back - 2 else 'ink'
            elif x < back + 2:
                c = 'ice'
            elif x < back + 5:
                c = 'steel' if y < 12 else 'ocean'
            elif x < 31 - 5 * k:
                c = tint('indigo', 'ocean', .28 + .3 * math.sin(.045 * y) + .12 * (x - back - 4))
            elif x < wave - 2:
                c = tint('violet' if y < 66 else 'ocean', 'cyan', .27 + .1 * (x - 30))
            elif x < wave + 1:
                c = 'cyan'
            elif x < wave + 4:
                c = 'ice'
            elif x < 55:
                c = 'white' if (x + y) % 83 < 28 else 'porcelain'
            else:
                c = 'silver' if x < 57 else 'white'
            px[x, y] = ink[c] if isinstance(c, str) else c

        # The paired black / silver margins of the saya frame a porcelain
        # panel. Its thread of blue turns to purple at the chape.
        for x in range(64, 125):
            u = (x - 66) / 55
            a = math.cos(u * math.tau)
            v = y - 5 * a
            if v < 25 or 44 < v < 49 or 218 < v:
                c = 'ink' if abs(a) < .56 else 'steel' if a > .56 else 'black'
                if 18 < v < 21 or 224 < v < 226:
                    c = 'titanium'
                if 13 < v < 14 or 233 < v < 234:
                    c = 'violet' if v > 100 else 'ocean'
            elif v < 27 or v > 215:
                c = 'cyan' if v < 100 else 'violet'
            elif abs(a) > .89:
                c = 'ink'
            elif a > .74:
                c = 'titanium'
            elif a > .63:
                c = 'steel'
            elif a > .48:
                c = 'silver'
            elif a < -.72:
                c = 'steel'
            elif a < -.61:
                c = 'ice' if v < 137 else 'lilac'
            elif a < -.43:
                c = 'silver'
            elif a < -.2:
                c = 'porcelain'
            else:
                c = 'white'
            px[x, y] = ink[c]

        # Crossed black silk with a woven light selvedge. The visible diamonds
        # are the mother-of-pearl grip below it, edged by a narrow cast shadow.
        for x in range(128, 173):
            a = (x - 130) / 39 * math.tau
            w = 9.6 * math.cos(a)
            s = (y - 2) * 32 / (251 / 8)
            u, v = (s + w) % 32, (s - w) % 32
            gap = max(abs(u - 16), abs(v - 16))
            if gap < 8.5:
                if abs(u - 16) + abs(v - 16) < 5:
                    c = 'ocean' if y < 128 else 'violet'
                else:
                    c = 'porcelain' if gap < 6.5 else 'silver'
            else:
                over = u if ((s // 16) % 2 == 0) == (w < 0) else v
                t = min(over, 32 - over)
                if t < 1.2:
                    c = 'titanium'
                elif t < 3.1:
                    c = 'steel'
                elif t < 6.8:
                    c = 'ink'
                else:
                    c = 'black'
            px[x, y] = ink[c]

    d = ImageDraw.Draw(atlas)
    # Six inlaid marks on each face; the spacing opens out like the orbits
    # of the two stars. Keep their centres large enough to read at a distance.
    for i, y in enumerate((20, 38, 59, 83, 111, 144)):
        d.polygon([(14, y - 6), (18, y), (14, y + 6), (10, y)], ink['silver'])
        d.polygon([(14, y - 4), (17, y), (14, y + 4), (11, y)], ink['indigo'])
        d.line((14, y - 2, 14, y + 2), ink['cyan'] if i > 1 else ink['lilac'])
        d.point((14, y), ink['white'])
        d.point((14, y + 9), ink['titanium'])
    for side, x0 in ((1, 80), (-1, 107)):
        positions = [(x0 + side * round(1.6 * math.sin(y * .066)), y) for y in (70, 88, 112, 140, 172, 204)]
        d.line(positions, ink['silver'])
        for i, (x, y) in enumerate(positions):
            d.polygon([(x, y - 6), (x + 3, y), (x, y + 6), (x - 3, y)], ink['titanium'])
            d.polygon([(x, y - 4), (x + 2, y), (x, y + 4), (x - 2, y)], ink['ink'])
            d.line((x, y - 2, x, y + 2), ink['cyan'] if i < 3 else ink['lilac'])
            d.point((x, y), ink['white'])
        for dx, dy in [(-4, 73), (4, 116), (-3, 164), (-4, 192), (5, 90)]:
            d.point((x0 + side * dx, dy), ink['ocean'])
        d.line((x0, 227, x0, 242), ink['silver'])
        d.polygon([(x0 - 4, 233), (x0, 228), (x0 + 4, 233), (x0, 238)], ink['titanium'])
        d.polygon([(x0 - 2, 233), (x0, 230), (x0 + 2, 233), (x0, 236)], ink['ink'])
        d.line((x0, 232, x0, 234), ink['lilac'])
    for j, key in enumerate(INKS):
        d.rectangle((244, 11 * j, 255, 11 * j + 10), fill=ink[key])

    # Recessed enamel between the faceted lid and the iris.
    for y in range(49):
        for x in range(177, 243):
            dx, dy = x - 210, y - 24
            edge = abs(dy) / 17 + (abs(dx) / 28) ** 1.48
            if edge > .98:
                c = 'ink'
            elif edge > .88:
                c = 'silver'
            elif edge > .77:
                c = 'titanium' if dy < 0 else 'porcelain'
            elif dy < -2:
                c = 'steel'
            else:
                c = 'silver'
            px[x, y] = ink[c]

    # The iris has six icy spokes, fine broken radial striations and a dark
    # centre. Upper and lower highlights are deliberately unequal.
    for y in range(56, 121):
        for x in range(178, 243):
            dx, dy = x - 210, y - 88
            r = math.hypot(dx, dy)
            a = math.atan2(dy, dx)
            ray = ((a + math.pi / 6) % (math.pi / 3)) - math.pi / 6
            striae = .23 * math.sin(39 * a) + .11 * math.cos(57 * a)
            if r < 8.1:
                c = 'black'
            elif r < 9.9:
                c = 'ice'
            elif r < 12:
                c = 'ocean'
            elif r < 23.3:
                if abs(ray) < .047 + .049 * (20 - r) / 5:
                    c = 'ice'
                else:
                    c = tint('indigo', 'cyan', .56 + striae + .17 * math.cos(a * 6) + .021 * dy)
            elif r < 24.8:
                c = 'ice' if abs(ray) < .15 else 'cyan'
            elif r < 26.4:
                c = 'indigo'
            elif r < 28.9:
                c = 'titanium' if dy > 0 else 'silver'
            else:
                c = 'night'
            px[x, y] = ink[c] if isinstance(c, str) else c
    d.ellipse((194, 74, 200, 80), fill=ink['white'])
    d.line((216, 101, 219, 99), ink['white'], width=2)

    # Rose-cut foci. The table, star facets and kite facets use disjoint
    # quadrilaterals so the reds and blues stay jewel-like at small sizes.
    for cx, bright, dark, mid, shine in [(193, 'flare', '5b1135', 'b0164b', 'ffacc1'),
                                          (226, 'ice', '102769', '0878ce', 'b7ffff')]:
        palette = [tuple(bytes.fromhex(v)) for v in (dark, mid, shine)] + [ink[bright]]
        def pt(i, radius, phase=0):
            a = math.tau * i / 8 + phase
            return cx + round(radius * math.cos(a)), 145 + round(radius * math.sin(a))
        d.rectangle((cx-15, 130, cx+15, 160), palette[0])
        for i in range(8):
            d.polygon([pt(i, 15), pt(i+1, 15), pt(i, 11, math.pi / 8)],
                      palette[(1, 0, 1, 0, 1, 3, 1, 0)[i]])
            d.polygon([pt(i, 15), pt(i, 11, math.pi / 8), pt(i, 6), pt(i-1, 11, math.pi / 8)],
                      palette[(1, 3, 1, 3, 1, 2, 3, 1)[i]])
            d.polygon([pt(i, 6), pt(i, 11, math.pi / 8), pt(i+1, 6)],
                      palette[(3, 1, 1, 3, 2, 3, 1, 3)[i]])
        d.polygon([pt(i, 6) for i in range(8)], ink[bright])
        d.line((cx - 7, 139, cx - 3, 136), ink['white'], width=2)

    # Two separately unwrapped silk tails with folded metal thread at the ends.
    for x0, base, trim in ((178, 'ink', 'ice'), (211, 'steel', 'lilac')):
        d.rectangle((x0 - 1, 166, x0 + 28, 250), ink[base])
        for dx, color, width in ((0, 'silver', 4), (4, 'black', 3), (17, 'ink', 3),
                                 (21, 'night', 3), (24, 'titanium', 4)):
            d.line((x0+dx, 166, x0+dx, 249), fill=ink[color], width=width)
        for y, color in ((178, 'silver'), (228, 'black'), (233, trim)):
            d.line((x0, y, x0+27, y-5), ink[color], width=3)
    # The veil's thin satin folds sit in the two unused horizontal gutters.
    # Each strip runs from its outer hem toward the overlapping centre seam.
    for y0, flip in ((46, 1), (121, -1)):
        for i in range(-32, 33):
            v = abs(i)
            shift = round(1.3 * math.sin(.13 * i * flip) - .025 * v)
            for row in range(8):
                lift = (0, 18, 9, 3, 1, 0, 6, 0)[row]
                if row == 4 + shift and abs(i) > 7:
                    lift += 12
                if (i + flip * row) % 7 < 2:
                    lift += 3
                if row == 6 and v > 12:
                    lift += 10
                px[210+i, y0+row] = (8 + lift, 10 + lift, 26 + round(lift * 1.55))
        for sign in (-1, 1):
            for r in (11, 17, 23):
                x = 210 + r * sign
                d.line((x-sign, y0+4, x+sign, y0+2), ink['steel'])
                d.point((x, y0+3), ink['titanium'])
        d.line([(205, y0+7), (210, y0+4), (215, y0+7)], ink['steel'])
        d.line([(209, y0+7), (210, y0+6), (211, y0+7)], ink['glint'])
    d.rectangle((244, 242, 249, 248), fill='#299bc6')
    d.rectangle((250, 242, 255, 248), fill='#146887')
    d.rectangle((244, 249, 249, 255), fill='#1590bc')
    return atlas


def veil_layers(groups, atlas, t):
    """Use exactly the same transforms as the in-game pose stack."""
    layers = []
    for name, sign in (('void_veil_upper', -1), ('void_veil_lower', 1)):
        part = Mesh()
        def retract(p):
            return (-33 + sign * 6.35 * t + (p[0] + 33) * (1 - .76 * t),
                    2.4 + (p[1] - 2.4) * (1 - .46 * t), p[2] * (1 - .24 * t * t))
        part.add(groups[name], retract)
        layers.append((part, atlas, False))
    if t >= .65:
        layers.append((groups['void_eye_luminous'], atlas, True))
    return layers


def veil_preview(path, groups, atlas):
    canvas = Image.new('RGB', (1560, 808), '#0a101e')
    d = ImageDraw.Draw(canvas)
    d.text((38, 18), '六眼刀「无下限」', font=font(36), fill='#f1fbff')
    d.text((365, 32), 'LIMITLESS    /    SEN DIMS', font=font(19), fill='#79dbff')
    d.text((1516, 45), '领 域 展 开    ·    无 量 空 处', anchor='rm', font=font(20), fill='#cfd9ff')
    d.line((42, 88, 1518, 88), fill='#30526d', width=2)
    for i, (title, t) in enumerate((('01    常态', 0), ('02    揭幕', .5), ('03    领域展开', 1))):
        x = 40 + i * 498
        d.rectangle((x, 110, x+482, 767), fill='#19263a')
        d.text((x+18, 119), title, font=font(19), fill='#acc8e2')
        layers = [(groups['blade'], atlas, False), (groups['blade_luminous'], atlas, True)]
        layers.extend(veil_layers(groups, atlas, t))
        render(canvas, layers, (x+6, 160, x+476, 464), (.04, .05, 1), focus=((-33, 2.4, 0), 6.88))
        d.line((x+12, 477, x+470, 477), fill='#30526d')
        render(canvas, layers, (x+6, 490, x+476, 756), (.3, -.62, -1), focus=((-33, 2.4, 0), 7.05))
    canvas.save(path)


def presentation(path, groups, atlas):
    canvas = Image.new('RGB', (1560, 1030), '#0a101e')
    d = ImageDraw.Draw(canvas)
    d.text((38, 20), '六眼刀「无下限」', font=font(36), fill='#f1fbff')
    d.text((365, 35), 'LIMITLESS    /    SEN DIMS', font=font(19), fill='#79dbff')
    d.text((1516, 49), '领 域 展 开    ·    无 量 空 处', anchor='rm', font=font(20), fill='#cfd9ff')
    d.line((42, 96, 1518, 96), fill='#30526d', width=2)

    def view(title, box, names, camera, slot=False, focus=None, opening=0):
        x, y, w, h = box
        d.rectangle((x, y, x+w, y+h), fill='#19263a')
        d.text((x+18, y+13), title, font=font(18), fill='#acc8e2')
        layers = []
        for part in names:
            for glow in (False, True):
                mesh = groups[part + ('_luminous' if glow else '')]
                layers.append((mesh, atlas, glow))
        if 'blade' in names:
            layers.extend(veil_layers(groups, atlas, opening))
        render(canvas, layers, (x + 4, y + 42, x + w - 4, y + h - 4), camera,
               inventory=slot, focus=focus)
    view('01    出鞘', (40, 120, 236, 865), ['blade'], (0, .03, 1))
    view('02    佩刀', (290, 120, 236, 865), ['blade', 'sheath'], (.018, -.08, 1))
    view('03    侧视', (540, 120, 236, 865), ['blade'], (.08, -.83, -1))
    view('04    领域展开', (790, 120, 354, 563), ['blade'], (.12, .10, 1),
         focus=((-37, 2.4, 0), 4.85), opening=1)
    view('05    鞘口与系带', (1158, 120, 362, 563), ['blade', 'sheath'], (-.12, .13, 1),
         focus=((-80, -2, 0), 4.3))
    for j, (group, title) in enumerate([('item_blade', '佩刀'), ('item_bladens', '无鞘'),
                                         ('item_damaged', '折损')]):
        view('0' + str(6 + j) + '    ' + title, (790 + j * 248, 697, 234, 288),
             [group], (0, 0, 1), True)
    path.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(path)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--out', required=True, type=Path)
    cli.add_argument('--preview', type=Path)
    cli.add_argument('--veil-preview', type=Path)
    args = cli.parse_args()
    groups = model()
    atlas = materials()
    args.out.mkdir(parents=True, exist_ok=True)
    export(args.out / 'limitless.obj', groups)
    atlas.save(args.out / 'limitless.png')
    if args.preview:
        presentation(args.preview, groups, atlas)
    if args.veil_preview:
        args.veil_preview.parent.mkdir(parents=True, exist_ok=True)
        veil_preview(args.veil_preview, groups, atlas)
    print({key: len(m.faces) for key, m in groups.items()})


if __name__ == '__main__':
    main()
