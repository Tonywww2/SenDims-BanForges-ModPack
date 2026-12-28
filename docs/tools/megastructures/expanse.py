"""Author and export satellite Jigsaw districts. Only the compact routing deck goes on the registry."""
from collections import Counter, defaultdict, deque
from importlib import import_module
from math import ceil, hypot
from pathlib import Path
from random import Random
import re

from assemble import C, S, Model, DIRS, OLD, SOURCE_POOLS, SITES, dump, emit, n, pool, read
from expanse_links import span, window_bays

# Floor relative to the central landmark, allowed local deck interval.
ELEVATION = dict(well=(24, -16, 9), tide=(8, -4, 16), rain=(10, -6, 11),
                 wax=(10, -6, 20), ring=(24, -21, 23), dock=(20, -15, 25))
# The inner passage and the sealed door bays share a site palette.
# Plinth, framing, infill, light, stripe, pane. The same pigments mark the approach.
SKINS = {
    'well': ('polished_deepslate', 'deepslate_tiles', 'tuff', 'ochre_froglight', 'calcite', 'cyan_stained_glass'),
    'tide': ('stone_bricks', 'dark_oak_log', 'dark_prismarine', 'sea_lantern', 'smooth_sandstone', 'cyan_stained_glass'),
    'rain': ('undergarden:depthrock_tiles', 'polished_basalt', 'gray_concrete', 'ochre_froglight', 'yellow_terracotta', 'lime_stained_glass'),
    'wax': ('mud_bricks', 'brown_terracotta', 'orange_terracotta', 'ochre_froglight', 'cut_sandstone', 'yellow_stained_glass'),
    'ring': ('polished_deepslate', 'gray_concrete', 'smooth_stone', 'sea_lantern', 'light_blue_terracotta', 'blue_stained_glass'),
    'dock': ('polished_deepslate', 'deepslate_bricks', 'light_gray_concrete', 'pearlescent_froglight', 'stripped_spruce_wood', 'light_blue_stained_glass'),
}
MODES = ('hub', 'hall', 'cache', 'skirmish', 'crossfire', 'hold', 'ambush', 'elite', 'vault')
STEP = ((0, -1), (1, 0), (0, 1), (-1, 0))
SAFE = re.compile('[a-z0-9_]+')
AIR = {'air', 'minecraft:air', 'structure_void', 'minecraft:structure_void'}
COUNT = 64
# Common joint envelope. Keep in sync with Sendims ExpanseTemplates.
SPAN_HALF, SPAN_UNDER, SPAN_CROWN = 14, 3, 13


def graph(site, mod, rng):
    nodes, edges = mod.layout(rng)
    cells = {(x, z): (h, zone, mode, group) for x, z, h, zone, mode, group in nodes}
    if len(nodes) != len(cells) or len(nodes) > 400:
        raise ValueError((site, 'overlapping or excessive room slots'))
    _, lo, hi = ELEVATION[site]
    kinds = defaultdict(Counter)
    reach = 0
    for (x, z), (height, zone, mode, group) in cells.items():
        if not all(type(i) is int for i in (x, z, height, zone)) or max(abs(x), abs(z)) < 4:
            raise ValueError((site, 'invalid cell or central overlap', x, z))
        if site == 'tide' and max(abs(x), abs(z)) > 10:
            raise ValueError((site, 'outside the world-tree fitting grid', x, z))
        if not lo <= height <= hi or zone not in mod.ZONES or group not in mod.POOLS or mode not in MODES:
            raise ValueError((site, 'invalid room', x, z, height, zone, mode, group))
        if (mode == 'hub') != ((x, z) == (0, 4)) or mode == 'hub' and (height, zone) != (0, 1):
            raise ValueError((site, 'misplaced hub', x, z, height))
        reach = max(reach, hypot(abs(x) * 48 + 20, abs(z) * 48 + 20))
        kinds[zone][mode] += 1
    if (0, 4) not in cells or not 400 <= reach <= 800:
        raise ValueError((site, 'missing hub or invalid radius', reach))
    for zone in mod.ZONES:
        k = kinds[zone]
        if k['vault'] != 1 or not k['hall'] + k['cache'] or sum(k[key] for key in MODES[3:8]) < 4:
            raise ValueError((site, 'incomplete district', zone, k))
    masks = Counter()
    neighbors = defaultdict(set)
    for p, q in edges:
        if p not in cells or q not in cells or abs(cells[p][0] - cells[q][0]) > 6:
            raise ValueError((site, 'invalid connection', p, q))
        i = STEP.index((q[0] - p[0], q[1] - p[1]))
        masks[p] |= 1 << i
        masks[q] |= 1 << (i ^ 2)
        neighbors[p].add(q)
        neighbors[q].add(p)
    # A locked terminal must never be the only route to a different workplace.
    # Flood from the entrance with every terminal closed at the same time.
    ordinary = {p for p, row in cells.items() if row[2] != 'vault'}
    reached = {(0, 4)}
    queue = deque(reached)
    while queue:
        for p in (neighbors[queue.popleft()] & ordinary) - reached:
            reached.add(p)
            queue.append(p)
    if reached != ordinary:
        raise ValueError((site, 'inaccessible with terminals closed', sorted(ordinary - reached)))

    # Studs point down the shortest path through this district only. Leaving the
    # district would switch the destination of the next set of studs.
    guide = {}
    for zone in mod.ZONES:
        local = {p for p, row in cells.items() if row[1] == zone}
        target = next(p for p in local if cells[p][2] == 'vault')
        pending = deque([target])
        seen = {target}
        while pending:
            a = pending.popleft()
            for b in sorted(neighbors[a]):
                if b in seen or b not in local:
                    continue
                pending.append(b)
                seen.add(b)
                guide[b] = 1 << STEP.index((a[0] - b[0], a[1] - b[1]))
        if seen != local:
            raise ValueError((site, zone, 'disconnected district', sorted(local - seen)))
    groups = sorted(mod.POOLS)
    rows = []
    for (x, z), (h, zone, mode, group) in sorted(cells.items()):
        mask = masks[x, z]
        rows.append((x, z, h, zone, MODES.index(mode), groups.index(group), mask, guide.get((x, z), 0)))
    return rows, ceil(reach)


def joint(m, site, p, direction, wing, data=None):
    key = f'sdbf:mega/{site}/district/'
    a, b = ('room', 'link') if wing else ('link', 'room')
    tag = C(id=S('minecraft:jigsaw'), name=S(key + a), target=S(key + b),
            pool=S(key + b), joint=S('aligned'), final_state=S('minecraft:air'))
    if data:
        for kind, points in data.items():
            tag[kind] = n.IntArray([v for point in points for v in point])
    m.put(*p, 'jigsaw', tag, orientation=direction + '_up')


def patrol_posts(m, cargo, posts):
    """Walk the authored floor once at export. Keep sniper decks in Posts, and give
    every room a second set of spread-out, reachable positions for ordinary guards.
    No runtime flood fill, light checks or natural-spawn rules."""
    def solid(x, y, z):
        return m.blocks.get((x, y, z), ('air', ()))[0] not in AIR

    taken = {(x, z) for x, y, z in cargo if y < 4}
    walk = {(x, z) for z in range(-15, 16) for x in range(-15, 16)
            if (x, z) not in taken and solid(x, 0, z)
            and not solid(x, 1, z) and not solid(x, 2, z)}
    queue = deque([(0, 0)])
    reachable = {(0, 0)}
    while queue:
        x, z = queue.popleft()
        for dx, dz in STEP:
            p = (x + dx, z + dz)
            if p in walk and p not in reachable:
                reachable.add(p)
                queue.append(p)

    # Keep a wide guard's whole body on the deck when possible. An unobstructed
    # 1x1 footing is still useful for infantry in narrow workshops.
    occupied = {(x, z) for x, y, z in posts if y <= 2}
    candidates = {}
    for x, z in sorted(reachable):
        r = x*x + z*z
        if r < 25 or r > 225 or (x, z) in occupied or solid(x, 3, z):
            continue
        width = sum((x+i, z+j) in walk for i in (-1, 0, 1) for j in (-1, 0, 1))
        if width >= 5:
            candidates[x, z] = (22 if width == 9 else width) - abs(r-104) // 12
    # Farthest-point sampling avoids a single dense spawn cluster or coincident front ranks.
    chosen = []
    for dx, dz in STEP:
        if not candidates:
            break
        p = max(candidates, key=lambda q: candidates[q] + 3*(dx*q[0]+dz*q[1]) - abs(dx*q[1]-dz*q[0]))
        chosen.append(p)
        candidates.pop(p)
    scores = {q: min((x-q[0])**2 + (z-q[1])**2 for x, z in chosen) for q in candidates}
    while candidates and len(chosen) < 16:
        q = max(candidates, key=lambda p: scores[p] + candidates[p])
        x, z = q
        if scores[q] < 9 and len(chosen) >= 10:
            break
        chosen.append(q)
        del candidates[q]
        for p in candidates:
            scores[p] = min(scores[p], (p[0]-x)**2 + (p[1]-z)**2)
    return [(x, 0, z) for x, z in chosen]


def room_model(site, mod, name, combat=False, rich=False):
    m = Model()
    markers = mod.build(m, name)
    if m.nbt:
        raise ValueError((site, name, 'block entities in authored scenery'))
    if not isinstance(markers, dict) or not markers.get('loot'):
        raise ValueError((site, name, 'missing cargo'))
    posts = list(markers.get('spawns', ()))
    cases = list(markers['loot'])
    if combat and len(posts) < 6 or rich and len(cases) < 2:
        raise ValueError((site, name, 'insufficient positions', len(posts), len(cases)))

    def solid(p):
        return m.blocks.get(p, ('air', ()))[0] not in AIR

    for point in posts + cases:
        x, y, z = point
        if not solid(point) or not all(not solid((x, y + dy, z)) for dy in (1, 2)):
            raise ValueError((site, name, 'obstructed marker', point, [m.blocks.get((x,y+j,z)) for j in range(3)]))
        if max(abs(x), abs(z)) <= 1 or max(abs(x), abs(z)) > 19 or y > 17:
            raise ValueError((site, name, 'marker in control or outside', point))
    if len(set(posts + cases)) != len(posts + cases):
        raise ValueError((site, name, 'duplicate marker'))
    if any(not solid((x, 0, z)) or solid((x, 1, z)) or solid((x, 2, z))
           for x in (-1, 0, 1) for z in (-1, 0, 1)):
        raise ValueError((site, name, 'blocked control'))
    patrol = patrol_posts(m, cases, posts)
    if len(patrol) < 8:
        raise ValueError((site, name, 'inaccessible patrol floor', len(patrol)))
    bays = window_bays(site, name, SKINS[site])
    for side, (dx, dz), bay in zip(DIRS, STEP, bays, strict=True):
        for w in range(-2, 3):
            for i in (19, 20):
                x, z = i * dx + w * dz, i * dz - w * dx
                if not solid((x, 0, z)):
                    m.put(x, 0, z, SKINS[site][0])
                for y in range(1, 6):
                    if i == 19:
                        m.put(x, y, z, 'air')
                    elif (w, y) in bay:
                        m.put(x, y, z, bay[w, y])
                    elif not solid((x, y, z)):
                        m.put(x, y, z, SKINS[site][2])
        joint(m, site, (20 * dx, 1, 20 * dz), side, True,
              {'Posts': posts, 'Patrol': patrol, 'Cargo': cases} if side == 'north' else None)
    return m


def bearings(m, face, distance, floor):
    """Two wing contact sets in the wall plane, looking outwards from the room."""
    dx, dz = STEP[face]
    return tuple({(w, h) for w in range(5, SPAN_HALF + 1)
                  for h in range(-SPAN_UNDER, SPAN_CROWN + 1)
                  if m.blocks.get((dx * distance - sign * w * dz, floor + h,
                                   dz * distance + sign * w * dx), ('air',))[0] not in AIR}
                 for sign in (-1, 1))


def coupler(site, rise, variant):
    """Seven-block Jigsaw run, low end at north. Walking clearance stays five across and five high."""
    m = Model()
    span(m, site, rise, variant, SKINS[site])
    import_module('expanse_' + site).tie(m, rise, variant)
    if m.nbt:
        raise ValueError((site, rise, variant, 'unexpected block entities in passage'))
    for z in range(-3, 4):
        y = ((z + 3) * rise + 3) // 6
        for x in range(-2, 3):
            if m.blocks.get((x, y, z), ('air',))[0] in AIR or any(
                    m.blocks.get((x, y + dy, z), ('air',))[0] not in AIR for dy in range(1, 6)):
                raise ValueError((site, rise, variant, 'obstructed passage', x, y, z))
    joint(m, site, (0, 1, -3), 'north', False)
    joint(m, site, (0, rise + 1, 3), 'south', False)
    return m


def designs(site, mod):
    """Stable layout deck shared by the export and the offline profile report."""
    for i in range(COUNT):
        yield graph(site, mod, Random(0x1E4E1 + i * 97))


def export(data, site, geometry=True):
    if site not in ELEVATION:
        return
    mod = import_module('expanse_' + site)
    groups = sorted(mod.POOLS)
    if not 5 <= len(mod.ZONES) <= 9 or sorted(mod.ZONES) != list(range(1, len(mod.ZONES) + 1)):
        raise ValueError((site, 'invalid district list'))
    aligned = set(getattr(mod, 'ORIENTED', ()))
    if not aligned.issubset(groups):
        raise ValueError((site, 'unknown aligned rooms', aligned - set(groups)))
    modes = defaultdict(set)
    faces = defaultdict(int)
    routes, stats, footprints = {}, [], set()
    for rows, reach in designs(site, mod):
        footprints.add(tuple(row[:2] for row in rows))
        for x, z, h, zone, mode, group, mask, guide in rows:
            for name in mod.POOLS[groups[group]]:
                modes[name].add(MODES[mode])
                # A free turn can bring any local wall to the joint. Aligned hulls
                # may deliberately taper to a point at an unused end.
                faces[name] |= mask if mode == 0 or groups[group] in aligned else 15
        code = ';'.join(','.join(map(str, row)) for row in rows)
        routes[code] = None
        wars = sum(row[4] >= 3 for row in rows)
        stats.append((reach, len(rows), wars, sum(row[6].bit_count() for row in rows) // 2))
    if len(routes) != COUNT or len(footprints) < 2:
        raise ValueError((site, 'insufficient distinct layouts', len(routes), len(footprints)))
    name = 'worldgen/structure/mega/' + site + '.json'
    obj = read(data, name)
    obj['radius'] = max(r[0] for r in stats)
    obj['expanse'] = dict(central_radius=SITES[site].radius, deck=ELEVATION[site][0],
                          source='sdbf:' + SOURCE_POOLS.get(site, 'mega/dock'),
                          pools=groups, aligned=[groups.index(k) for k in sorted(aligned)], layouts=list(routes))
    if geometry:
        site_dir = site + '/district'
        directory = data / 'structures/mega' / site_dir
        walls = {}
        for group in groups:
            if not SAFE.fullmatch(group) or group in ('link', 'room') or group.startswith('ramp_'):
                raise ValueError((site, 'reserved pool name', group))
            pool(data, site_dir, group, [(key, 1) for key in mod.POOLS[group]])
        for key in sorted({key for ids in mod.POOLS.values() for key in ids}):
            if not SAFE.fullmatch(key) or key.startswith('ramp_'):
                raise ValueError((site, 'invalid name', key))
            if not modes[key]:
                raise ValueError((site, 'unused template', key))
            model = room_model(site, mod, key, modes[key].intersection(MODES[3:]), modes[key].intersection(MODES[7:]))
            for face in range(4):
                if faces[key] & (1 << face):
                    walls[key, face] = bearings(model, face, 20, 0)
            emit(directory / (key + '.nbt'), model, (-20, -3, -20), (20, 20, 20))
        for rise in range(7):
            ramps = []
            for variant in (0, 1):
                key = f'ramp_{rise}_{variant}'
                model = coupler(site, rise, variant)
                # North end of a ramp meets the south wall of the low room.
                for face, floor in ((2, 0), (0, rise)):
                    left, right = bearings(model, face, -3, floor)
                    for (room_name, side), (a, b) in walls.items():
                        if left.isdisjoint(a) or right.isdisjoint(b):
                            raise ValueError((site, key, floor, 'detached wing', room_name, DIRS[side]))
                emit(directory / (key + '.nbt'), model,
                     (-SPAN_HALF, -SPAN_UNDER, -3), (SPAN_HALF, rise + SPAN_CROWN, 3))
                ramps.append((key, 1))
            pool(data, site_dir, f'ramp_{rise}', ramps)
        from expanse_halls import export_halls
        export_halls(directory, site, mod.ZONES, joint)
        # Fallback mouths for datapack tools. The assembler knows the correct group and grade at each socket.
        pool(data, site_dir, 'link', [('ramp_0_0', 1)])
        pool(data, site_dir, 'room', [(next(k for k in sorted(modes) if 'hub' in modes[k]), 1)])
        from expanse_loot import export_loot
        export_loot(data, site, mod.ZONES)
    dump(data / name, obj)
    fmt = lambda values: str(min(values)) + '..' + str(max(values))
    print(site, len(routes), 'designs', len(modes), 'templates', len(mod.ZONES), 'districts',
          *[fmt(v) for v in zip(*stats)], '(radius/rooms/fights/links)', flush=True)


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('sites', nargs='*')
    args = parser.parse_args()
    for key in args.sites or ELEVATION:
        export(args.out.resolve() / 'kubejs/data/sdbf', key)
