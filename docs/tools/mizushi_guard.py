"""Eight-spoked guard for Mizushi. All coordinates and UVs use the blade's native convention."""

from math import cos, sin, pi

from generate_zenith_final_model import loft

CENTER = -34.0
GUARD_PALETTE = {
    'iron': (47, 36, 46), 'black': (28, 21, 30),
    'bronze': (123, 70, 51), 'brass': (187, 121, 67), 'gold': (235, 168, 88), 'glint': (255, 221, 149),
    'bone': (228, 199, 154), 'marrow': (167, 117, 83), 'tip': (255, 232, 189), 'ochre': (98, 57, 55),
    'lacquer': (104, 25, 39), 'ruby': (176, 34, 49), 'fire': (223, 53, 37), 'coal': (146, 24, 29),
    'sheen': (86, 57, 21),
}
_SWATCH = {name: (192 + i % 4 * 16, i // 4 * 16) for i, name in enumerate(GUARD_PALETTE)}


def paint(name):
    x, y = _SWATCH[name]
    return (x + 8.5) / 256, 1 - (y + 8.5) / 256


def paint_guard(atlas):
    """Swatches for the fittings and a polar map of polished warm gold."""
    for name, (x, y) in _SWATCH.items():
        atlas.paste(GUARD_PALETTE[name], (x, y, x + 16, y + 16))
    # The shoulder catches light from above and has a softer reflected edge
    # underneath. Sample the same lighting at the wrap seam and the two poles.
    finish = [(94, 52, 29), (131, 76, 41), (164, 100, 52), (193, 131, 73),
              (210, 149, 82), (227, 174, 102), (242, 196, 129), (250, 219, 156)]
    pixels = atlas.load()
    for j in range(96):
        lat = max(-.5, min(.5, (j - 48) / 88)) * pi
        for i in range(64):
            lon = 2 * pi * (i - 2) / 59
            x, y, z = sin(lat), cos(lat)*cos(lon), cos(lat)*sin(lon)
            shoulder = .54 - .43*x + .15*y + .075*z
            reflected = max(0, .586*x - .22*y + .78*z) ** 14
            highlight = max(0, -.46*x + .33*y + .825*z) ** 28
            band = max(0, 1 - abs(x + .38 + .15*y) * 7)
            level = max(0., min(.999, shoulder + .3 * reflected + .1*band))
            color = finish[int(level * len(finish))]
            if highlight > .63:
                color = (255, 248, 221)
            elif highlight > .24:
                color = (255, 233, 179)
            pixels[192 + i, 80 + j] = color


def _cast(mesh, rings, finishes, loop=False):
    """Apply independent gold tones to the flat faces and narrow bevels."""
    cap = paint('brass')
    part = loft(rings, lambda i, j: cap, cap, cap, closed_path=loop)
    for i in range(len(rings) if loop else len(rings)-1):
        for j, name in enumerate(finishes):
            start = 2 * (i * len(finishes) + j)
            part.uvs[start] = part.uvs[start+1] = (paint(name),) * 3
    mesh.add(part)


def _point(a, dx, r, across=0.):
    return (CENTER + dx, cos(a)*r - sin(a)*across, sin(a)*r + cos(a)*across)


def _bead(mesh, center, radius, angle=0., small=False):
    # The outer beads sit clear of the rim on visible lengths of straight shaft.
    # The pole caps face along the sword, keeping the silhouette round in profile.
    n = 6 if small else 10
    latitudes = [-68, -23, 23, 68] if small else [-80, -55, -27, 0, 27, 55, 80]
    rings = []
    for degrees in latitudes:
        lat = degrees * pi/180
        ring = []
        for j in range(n):
            a = angle + 2*pi*j/n
            ring.append((center[0] + radius*sin(lat),
                         center[1] + radius*cos(lat)*cos(a),
                         center[2] + radius*cos(lat)*sin(a)))
        rings.append(ring)

    def mapping(i, j):
        return (194.5 + 59*j/n) / 256, 1 - (128.5 + latitudes[i] * 88/180) / 256
    mesh.add(loft(rings, mapping, mapping(0, 0), mapping(-1, 0)))


def add_guard(mesh, small=False):
    # A single spherical boss is fixed on the tang, independent of the wheel.
    _bead(mesh, (CENTER, 0., 0.), 7.55 if small else 6.12, small=small)


def add_wheel(mesh, light=None, small=False):
    """Plain gold hoop, eight straight spokes, eight round finials."""
    if small:
        section = [(-1.93, 18.5), (-1.93, 22.65), (1.93, 22.65), (1.93, 18.5)]
        colors = ['glint', 'gold', 'brass', 'bronze']
        size, radius, half = 16, 6.15, 1.82
    else:
        section = [(-1.18, 19.32), (-1.18, 21.47), (-.84, 21.81),
                   (.84, 21.81), (1.18, 21.47), (1.18, 19.32),
                   (.85, 18.99), (-.85, 18.99)]
        colors = ['gold', 'glint', 'brass', 'gold', 'gold', 'brass', 'bronze', 'brass']
        size, radius, half = 32, 4.63, 1.24
    angles = [2*pi*i/size for i in range(size)]
    _cast(mesh, [[_point(a, x, r) for x, r in section] for a in angles], colors, loop=True)
    if light is not None:
        # A narrow warm reflection pulses on the outer edge with every turn. The icon wears it on its shaded face.
        edge = [(-1.98, 18.7), (-2.02, 20.6), (-1.98, 22.45)] if small else [(-.71, 21.77), (-.31, 21.93), (.26, 21.77)]
        rim = [[_point(a, x, r) for x, r in edge] for a in angles]
        _cast(light, rim, ['sheen'] * 3, loop=True)
    for i in range(8):
        a = pi * i / 4
        rail = [[_point(a, dx * half, radius_at, dz * half)
                 for dx, dz in [(-.89, -1), (-.89, 1), (.89, 1), (.89, -1)]]
                for radius_at in [5.65, 31.36]]
        _cast(mesh, rail, ['gold', 'brass', 'gold', 'brass'])
        _bead(mesh, _point(a, 0, 31.36), radius, a, small)
