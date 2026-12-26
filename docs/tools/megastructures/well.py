"""深一 · 回声晶井。只绘制房间，四面接口、进度与遭遇由装配器处理。"""
from blocks import Model, span, STEEL, RUST, TILE, FLOOR, LAMP


ROOMS = {
    'entry': ('ore_mouth', 'vent_mouth'),
    'hall': ('ore_screen', 'crystal_beds', 'miners_refuge', 'lifting_beam'),
    'fight': ('rubble_chute', 'broken_rail', 'catch_net'),
    'switch': ('crane_stage', 'brake_drum'),
    'side': ('counterweight', 'dry_samples', 'blind_spur'),
    'core': ('prism_cradle', 'offset_cradle', 'cage_cradle'),
}
LABELS = {
    'ore_mouth': '古矿车口', 'vent_mouth': '停风井口',
    'ore_screen': '分矿筛选台', 'crystal_beds': '赛特斯养晶床',
    'miners_refuge': '工人躲避硐', 'lifting_beam': '跨井起吊梁',
    'rubble_chute': '双向碎石槽', 'broken_rail': '断轨台', 'catch_net': '接料网',
    'crane_stage': '吊车保险台', 'brake_drum': '绞盘制动间',
    'counterweight': '回梯配重室', 'dry_samples': '干燥样品廊', 'blind_spur': '废矿岔线',
    'prism_cradle': '三爪承晶盘', 'offset_cradle': '错层侧承盘', 'cage_cradle': '吊笼承盘',
}

# Cold light follows the crystal, amber light follows the miners' routes.
COLD = 'verdant_froglight'
WHITE = 'calcite'
ICE = 'light_blue_stained_glass'
GLAZE = 'cyan_stained_glass'
AZURE = 'light_blue_concrete'
PATINA = 'cyan_terracotta'
COPPER = 'orange_terracotta'
DARK = 'deepslate_tiles'
OAK = 'dark_oak_log'
WOOD = 'spruce_planks'
BAND = 'factory_blocks:hazard'
MESH = 'factory_blocks:grate'
LATTICE = 'factory_blocks:rusty_scaffold'
DUCT = 'factory_blocks:vent'
WIRE = 'factory_blocks:cables'
CASE = 'factory_blocks:metalbox'
SHOE = 'quark:rusty_iron_plate_slab'
LIP = 'quark:iron_plate_slab'
FACES = ('south', 'west', 'north', 'east')
SIGNS = (-1, 1)


class _Face:
    """Build against the south wall in (along, height, out), rotating states with it."""
    def __init__(self, model, turn):
        self.model = model
        self.turn = turn % 4

    def _xyz(self, x, y, z):
        return ((x, y, z), (-z, y, x), (-x, y, -z), (z, y, -x))[self.turn]

    def _orient(self, props):
        facing = props.get('facing')
        if facing in FACES:
            props['facing'] = FACES[(FACES.index(facing) + self.turn) % 4]
        if self.turn % 2:
            if props.get('axis') in ('x', 'z'):
                props['axis'] = 'z' if props['axis'] == 'x' else 'x'
            if props.get('shape') in ('north_south', 'east_west'):
                props['shape'] = 'north_south' if props['shape'] == 'east_west' else 'east_west'
        return props

    def put(self, x, y, z, block, **props):
        self.model.put(*self._xyz(x, y, z), block, **self._orient(props))

    def box(self, x, y, z, X, Y, Z, block, **props):
        self.model.box(*self._xyz(x, y, z), *self._xyz(X, Y, Z), block, **self._orient(props))


def _ring(m, r, y, metal, gap=0, rise=None):
    """Bevelled octagon with face-connected mitres. Each split arc has a ceiling tie."""
    cut = r + (r + 1) // 2
    for x in span(-r, r):
        for z in span(-r, r):
            a, b = sorted((abs(x), abs(z)))
            if a < gap or a + b > cut or (b < r and a + b < cut - 1):
                continue
            m.put(x, y, z, RUST if gap and a == gap else metal)
    if rise is not None:
        for i in SIGNS:
            for j in SIGNS:
                x, z = i * (r - 1), j * (cut - r + 1)
                m.box(x, y + 1, z, x, rise, z, LATTICE)
                m.put(x, y, z, STEEL)


def _shard(m, x, y, z, height, width, lean=1):
    """Faceted calcite spine, a blue shadow face and a translucent cutting edge.
    Negative heights grow from a ceiling socket. Each offset overlaps the prior slice.
    """
    n, dy = abs(height), 1 if height > 0 else -1
    for k in range(n):
        h = y + dy * k
        r = min(width, (n - k + 1) * (width + 1) // (n + 1))
        if k == n - 1:
            r = 0
        u = x + lean * min(width, k * (width + 1) // n)
        for i in span(-r, r):
            for j in span(-r, r):
                if abs(i) + abs(j) > r + r // 2:
                    continue
                b = WHITE
                if not r:
                    b = ICE
                elif (i, j) == (0, 0) and k in (1, n - 2):
                    b = COLD
                elif i == -r or (j == r and i <= 0):
                    b = AZURE
                elif i == r or (j == -r and i + k % 2 > 0):
                    b = ICE
                m.put(u + i, h, z + j, b)


def _deck(m, radius, cut, material):
    # The continuous floor sits on a keel, radial ties and a rim at -1.
    for x in span(-radius, radius):
        for z in span(-radius, radius):
            a, b = sorted((abs(x), abs(z)))
            d = min(radius - b, cut - a - b)
            if d < 0:
                continue
            if not d or a in (0, 3) or a == b:
                m.put(x, -1, z, TILE)
            if d == 0 or a == 2:
                block = DARK
            elif a == 1:
                block = FLOOR
            elif a == 0:
                block = TILE if b % 4 else STEEL
            elif a == 3 and b % 4 == 2:
                block = LAMP
            elif d == 1 or a == b:
                block = TILE
            else:
                block = material
            m.put(x, 0, z, block)
    _ring(m, 3, 0, STEEL)
    m.put(0, 0, 0, 'chiseled_deepslate')


def _shell(m, kind, v):
    pit = kind in ('ore_mouth', 'miners_refuge', 'blind_spur', 'rubble_chute')
    glass = kind in ('crystal_beds', 'dry_samples') or kind in ROOMS['core']
    cut = 18 if pit else 20 if glass else 19
    trim = OAK if pit else PATINA if glass else RUST
    _deck(m, 11, cut, WOOD if pit else FLOOR if glass else 'stone_bricks')
    # Two vault profiles: a transverse barrel for the old mine and a ribbed lantern
    # over the metal-lined bays. The underside steps up from a continuous stone skirt.
    for x in span(-11, 11):
        for z in span(-11, 11):
            a, b = sorted((abs(x), abs(z)))
            d = min(11 - b, cut - a - b)
            if d < 0:
                continue
            slope = abs(x) if pit else max(b, (a + b + 1) * 2 // 3)
            top = 12 - (slope > 5) - (slope > 8) - (slope > 10)
            if not d:
                m.box(x, 1, z, x, top, z, 'tuff' if pit else 'deepslate_bricks')
                for y in (1, 6, 8):
                    m.put(x, y, z, trim if y == 6 else TILE)
                if a >= 8:
                    m.box(x, 2, z, x, 5, z, 'stone' if pit else TILE)
                    if a == b or a + b == cut and a == 8:
                        m.put(x, 4, z, LAMP)
            rib = abs(z) in (3, 8) if pit else a == b or a == 3
            roof = trim if rib else DARK
            if glass and a < 3 and 1 < b < 5:
                roof = GLAZE if b == 4 else ICE
            m.put(x, top, z, roof)
            if d > 0 and rib:
                m.put(x, top - 1, z, OAK if pit else STEEL)
    for side in range(4):
        f = _Face(m, side)
        # The flush 5x5 infill is left intact on all four faces.
        f.box(-2, 1, 11, 2, 5, 11, TILE)
        f.box(-3, 6, 11, 3, 6, 11, trim)
        f.box(-2, 7, 11, 2, 7, 11, STEEL)
        f.put(0, 6, 11, LAMP)
        for s in SIGNS:
            f.box(3*s, 1, 11, 3*s, 8, 11, trim)
            f.put(3*s, 2, 11, STEEL)
            f.put(3*s, 5, 11, RUST)
            f.box(4*s, 2, 11, 7*s, 2, 11, DARK)
            f.box(4*s, 6, 11, 7*s, 6, 11, STEEL)
            f.box(4*s, 3, 11, 7*s, 5, 11, GLAZE if not pit else 'gray_stained_glass')
            f.box(6*s, 3, 11, 6*s, 5, 11, trim)
            if (side + v + s) % 3 == 1:
                f.box(4*s, 4, 11, 5*s, 5, 11, DUCT if not pit else WOOD)
            if glass:
                f.box(5*s, 2, 11, 5*s, 7, 11, ICE)
            if kind == 'cage_cradle':
                f.box(4*s, 6, 11, 7*s, 7, 11, LATTICE)
                f.box(6*s, 1, 11, 6*s, 8, 11, STEEL)
                f.put(6*s, 5, 11, LAMP)
            elif kind == 'offset_cradle':
                f.box(4*s, 3, 11, 7*s, 4, 11, ICE)
                f.box(4*s, 2, 11, 7*s, 2, 11, COPPER)
                f.box(4*s, 5, 11, 7*s, 5, 11, DARK)
            elif kind == 'vent_mouth':
                f.box(4*s, 1, 11, 7*s, 2, 11, DUCT)
                f.box(5*s, 6, 11, 6*s, 8, 11, PATINA)
            f.box(4*s, 8, 10, 7*s, 8, 10, trim)
            f.put(4*s, 8, 10, STEEL)
            f.put(7*s, 7, 10, LIP, type='top')
        if (side + v) % 2 == 0:
            f.box(-3, 8, 10, 3, 8, 10, LATTICE)
            f.put(0, 8, 10, COLD if glass else LAMP)


def _steps(f, x, z, width, height, base=TILE):
    """Solid stair cheeks, climbing away from the centre towards a local +Z landing."""
    for i in range(height):
        if i:
            f.box(x, 1, z+i, x+width-1, i, z+i, base)
        f.box(x, i+1, z+i, x+width-1, i+1, z+i, 'polished_andesite_stairs', facing='south')


def _bin(f, x, z, height, ore):
    f.box(x-1, 1, z-1, x+1, height, z+1, DARK)
    f.box(x-1, height, z-1, x+1, height, z+1, RUST)
    for i in SIGNS:
        for j in SIGNS:
            f.box(x+i, 1, z+j, x+i, height, z+j, STEEL)
    f.put(x, height, z, ore)
    f.put(x-1, height+1, z, SHOE, type='bottom')
    f.put(x+1, height+1, z, SHOE, type='bottom')


def _bent(f, z, opening, h):
    for s in SIGNS:
        x = s * opening
        f.box(x, 1, z, x, h, z, OAK)
        f.put(x, 1, z, RUST)
        f.put(x, h-1, z, STEEL)
        f.put(x-s, h-1, z, 'dark_oak_stairs', half='top', facing='east' if s > 0 else 'west')
    f.box(-opening, h, z, opening, h, z, OAK, axis='x')
    for x in (-opening+2, opening-2):
        f.put(x, h, z, LAMP)


def _track(f, x, y, z, end):
    for t in span(z, end):
        if t % 2:
            f.box(x-1, y, t, x+1, y, t, 'stripped_spruce_log', axis='x')
        else:
            f.box(x-1, y, t, x+1, y, t, TILE)
        f.put(x, y+1, t, 'rail', shape='north_south', waterlogged='false')


def _ore_mouth(m, v):
    # Looking down the approach, the old pit props give way to a broken steel collar.
    f = _Face(m, 0)
    for z in (-8, -4, (4, 7, 5)[v]):
        _bent(f, z, 4 if z < 0 else 5, 7 if z < 0 else 8)
    f.box(-1, 0, -10, 1, 0, 5, WOOD)
    for x in (-2, 2):
        f.box(x, 0, -10, x, 0, 4, OAK, axis='z')
    for i in range(2):
        g = _Face(m, i*2)
        _track(g, 6, 0, -7 if (v+i) % 3 == 0 else -4, -3)
        # Fallen roof closes one line. A stratum of white rock leads into the fracture.
        for t, h in enumerate(((5, 5, 3, 1), (3, 2, 1), (7, 6, 5, 3, 2))[(v+i) % 3]):
            z = 7-t
            g.box(7, 1, z, 9, h, z, 'tuff')
            g.box(10, 1, z, 10, h+1, z, 'andesite')
            g.put(7, h, z, WHITE if t % 3 else 'granite')
            g.put(8, h, z, 'copper_ore' if i == t == 0 else 'diorite')
            g.put(6, 1, z, 'cobblestone_slab', type='bottom')
        if (v+i) % 3 != 0:
            _bin(g, 6, -6, 1+i, 'granite')
        else:
            g.box(8, 1, -6, 9, 1, -3, OAK, axis='z')
            g.box(8, 2, -6, 8, 2, -4, OAK, axis='z')
    _ring(m, 4, 9, STEEL, 1, 12)
    m.box(-2, 11, -2, 2, 11, 2, RUST)
    _shard(m, 0, 10, 0, -5, 2, v-1)
    for side in (1, 3):
        _shard(_Face(m, side), 0, 10, 2, -4, 1, 1)


def _vent_mouth(m, v):
    # The rotor is fixed to the shaft. One of the four vanes has sheared away.
    _ring(m, 5, 0, PATINA)
    _ring(m, 7, 9, TILE)
    _ring(m, 6, 9, STEEL, 1, 11)
    m.box(-1, 8, -1, 1, 11, 1, DARK)
    m.put(0, 8, 0, LAMP)
    for i in range(4):
        f = _Face(m, i)
        for d in range(2, 5):
            f.box(0, 0, d, d-2, 0, d, DUCT)
        for d in range(2, 4 if i == v else 6):
            x = (d - 2) // 2
            f.box(x-1, 9, d, x+1, 9, d, PATINA if i != v else RUST)
            f.put(x+1, 8, d, LIP, type='top')
        if i in ((0, 2), (1,), (0, 1, 3))[v]:
            # Walk over the filter box to look down the intake.
            _steps(f, 5, 3, 2, 3)
            f.box(4, 1, 6, 8, 3, 9, TILE)
            f.box(5, 2, 6, 7, 2, 6, DUCT)
            f.box(4, 3, 6, 8, 3, 9, MESH)
            f.box(8, 4, 6, 8, 4, 9, RUST)
            f.put(4, 3, 6, LAMP)
        else:
            f.box(5, 1, 6, 8, 7, 8, PATINA)
            for y in (1, 4, 7):
                f.box(5, y, 6, 8, y, 8, STEEL)
            f.box(6, 2, 6, 7, 3, 6, DUCT)
            f.box(5, 5, 6, 5, 6, 8, DUCT)
            f.box(6, 7, 8, 7, 8, 10, LATTICE)
            f.put(5, 4, 6, COLD)
            for x in (5, 7):
                f.box(x, 1, 4, x+1, 1, 5, SHOE, type='bottom')


def _ore_screen(m, v):
    for i in range(4):
        f = _Face(m, i)
        if i in ((0, 2), (1, 2, 3), (3,))[v]:
            # Raised input hopper, slotted separation bed, pale fines beneath the sieve.
            h = 4 + (v+i) % 2
            f.box(5, h+1, 9, 7, h+2, 10, RUST)
            f.box(5, h+2, 9, 7, h+2, 9, DUCT)
            for s in SIGNS:
                f.box(6+2*s, 1, 8, 6+2*s, h+3, 8, LATTICE)
                f.put(6+2*s, h, 8, STEEL)
                f.box(6+2*s, 1, 4, 6+2*s, 2, 4, STEEL)
            for z in span(4, 9):
                y = 2 + (z-4)*(h-2)//5
                f.box(4, y, z, 8, y, z, MESH)
                for x in (4, 8):
                    f.put(x, y, z, RUST)
                    f.put(x, y+1, z, SHOE, type='bottom')
                if z % 2:
                    f.put(5+(i+z) % 3, y+1, z, 'granite' if z > 6 else WHITE)
            f.box(5, 0, 4, 7, 0, 8, 'diorite')
            for t in range(3):
                f.box(2+t, 0, t, 4+t, 0, t, MESH)
                f.put(3+t, 0, t, ('granite', 'diorite', WHITE)[t])
            f.box(5, 1, 3, 7, 1, 3, LIP, type='bottom')
            f.put(6, 1, 3, 'copper_ore' if i == (0, 1, 3)[v] else 'andesite')
            f.box(4, h+3, 8, 8, h+3, 8, RUST)
            f.put(6, h+3, 8, LAMP)
        else:
            _bin(f, 6, 5+v, 1+i % 2, ('granite', 'iron_ore', WHITE, 'andesite')[i])
            f.box(8, 1, 4, 9, 1, 7, WOOD)
            f.put(9, 2, 6, CASE)
            f.put(8, 2, 4, 'smooth_stone_slab', type='bottom')


def _crystal_beds(m, v):
    # Two live specimens per template. Even eighteen copies would fit the site cap.
    live = ((0, 2), (1, 2), (0, 3))[v]
    for i in range(4):
        f = _Face(m, i)
        if i not in live:
            if i == (1, 0, 2)[v]:
                _bin(f, 7, 7, 1, WHITE)
                _shard(f, 7, 2, 7, 5+v, 1, -1)
            else:
                _steps(f, 4, 3, 2, 2)
                f.box(4, 1, 5, 8, 2, 8, TILE)
                f.box(4, 2, 5, 8, 2, 8, WOOD)
                f.box(8, 3, 5, 8, 3, 8, GLAZE)
                f.box(5, 3, 8, 7, 3, 8, LIP, type='bottom')
            continue
        x = (5, 7, 6)[(v+i) % 3]
        f.box(x-1, 1, 3, x+1, 1, 9, PATINA)
        for t in (3, 9):
            f.box(x-1, 1, t, x-1, 4, t, STEEL)
            f.box(x-1, 4, t, x+1, 4, t, STEEL)
            f.put(x, 2, t, GLAZE)
        f.box(x-1, 2, 4, x-1, 3, 8, ICE)
        f.box(x, 4, 4, x, 4, 8, WHITE)
        f.put(x, 4, 6, COLD)
        f.box(x+1, 2, 3, x+1, 2, 9, LIP, type='bottom')
        f.box(x, 1, 4, x, 1, 8, WHITE)
        f.put(x, 2, 4, ICE)
        f.put(x, 2, 8, AZURE)
        bud = 'quartz_cluster' if i == live[0] else ('small_quartz_bud', 'medium_quartz_bud', 'large_quartz_bud')[v]
        f.put(x, 2, 6, 'ae2:'+bud, facing='up', waterlogged='false')
        f.box(x, 5, 6, x, 11, 6, WIRE)
        f.box(2, 0, 5, x-1, 0, 7, PATINA)
        f.box(2, 0, 6, x-1, 0, 6, WHITE)
        f.put(2, 0, 6, COLD)


def _miners_refuge(m, v):
    for i in range(4):
        f = _Face(m, i)
        if i in ((0, 1), (0, 2, 3), (2,))[v]:
            # Double bunks cut into the rock, folded blankets left at the foot.
            f.box(7, 1, 4, 9, 4, 9, 'tuff')
            f.box(4, 5, 4, 9, 5, 9, WOOD)
            for z in (4, 9):
                f.box(4, 1, z, 4, 5, z, OAK)
                f.box(4, 5, z, 9, 5, z, OAK, axis='x')
                f.put(4, 4, z, LAMP)
            for y in (1, 3):
                f.box(5, y, 5, 6, y, 8, WOOD)
                f.box(5, y, 5, 6, y, 5, 'white_wool')
                f.box(5, y, 6, 6, y, 7, 'cyan_wool' if y == 3 else 'brown_wool')
                f.box(5, y+1, 8, 6, y+1, 8, 'spruce_slab', type='bottom')
        else:
            f.box(3, 0, 3, 9, 0, 9, 'brown_terracotta')
            f.box(4, 0, 4, 8, 0, 8, 'red_terracotta')
            f.box(4, 1, 6, 8, 1, 7, WOOD)
            for x in (4, 8):
                f.put(x, 1, 6, OAK)
                f.put(x, 2, 7, 'smooth_stone_slab', type='bottom')
            f.box(5, 1, 9, 7, 1, 9, 'spruce_stairs', facing='south')
            f.put(4+v, 1, 4, 'spruce_stairs', facing='north')
            f.put(7, 2, 6, 'brown_carpet')
    # Empty, cream-lined cat basket slung from the crossbeam.
    f = _Face(m, (2, 1, 0)[v])
    f.box(-7, 7, 5, 10, 7, 5, OAK, axis='x')
    f.box(-7, 7, 5, -7, 11, 5, OAK)
    for x in (5, 7):
        f.box(x, 5, 5, x, 6, 5, 'chain')
    f.box(5, 4, 4, 7, 4, 6, 'spruce_slab', type='top')
    f.put(6, 4, 5, 'white_wool')
    f.box(5, 5, 6, 7, 5, 6, 'spruce_slab', type='bottom')
    for x in (5, 7):
        f.put(x, 5, 4, 'spruce_slab', type='bottom')
    f.put(6, 5, 5, 'yellow_carpet')


def _lifting_beam(m, v):
    # Two independent stair flights land on a walkable overhead traverse.
    m.box(-10, 6, -1, 10, 6, 1, STEEL)
    m.box(-10, 6, 0, 10, 6, 0, WOOD)
    for x in (-9, 9):
        m.box(x, 7, -1, x, 9, 1, LATTICE)
        m.box(x, 9, -1, x, 9, 1, RUST)
        m.put(x, 8, 0, LAMP)
    for side, x in (((0, 6), (2, 6)), ((0, -8), (0, 5)), ((2, 4), (0, 7)))[v]:
        f = _Face(m, side)
        _steps(f, x, -8, 2, 6, 'deepslate_bricks')
        f.box(x, 6, -2, x+1, 6, -2, STEEL)
        for k in range(1, 6):
            f.put(x, k, k-8, RUST)
        f.put(x, 6, -1, LAMP)
    for side in (0, 2):
        f = _Face(m, side)
        f.box(-3, 7, 1, -1, 7, 1, LIP, type='bottom')
        if v != side:
            f.box(2, 7, 1, 3, 7, 1, LIP, type='bottom')
        f.box(-3, 6, 1, -3, 11, 1, LATTICE)
        f.box(-3, 10, 1, -3, 10, 10, RUST)
        f.box(-3, 5, 5, -3, 9, 5, 'chain')
        f.put(-3, 4, 5, CASE)
        f.put(-3, 3, 5, SHOE, type='top')
    _bin(_Face(m, 0), 6, 7, 2, 'diorite')


def _gallery(f, h, iron=False):
    """Small flank firing position, with a gap in the parapet and a two-wide approach."""
    _steps(f, 5, 8-h, 2, h)
    f.box(5, h, 8, 8, h, 9, MESH if iron else WOOD)
    f.box(5, h, 10, 7, h, 10, MESH if iron else WOOD)
    for x in (5, 8):
        for z in (8, 9):
            f.box(x, 1, z, x, h-1, z, RUST if iron else OAK)
    f.box(7, h+1, 8, 8, h+1, 8, LIP, type='bottom')
    f.put(8, h+1, 9, TILE)
    f.put(5, h, 8, LAMP)


def _rubble_chute(m, v):
    # The head of each skip is held in the rock seam, the toe has split open.
    for i in range(4):
        f = _Face(m, i)
        if i in ((0, 2), (1, 2), (0, 1, 3))[v]:
            h = (6, 8, 5)[(i+v) % 3]
            f.box(5, h, 10, 8, h+1, 10, RUST)
            f.box(6, h, 10, 7, h+1, 10, DARK)
            for z in range(5, 10):
                y = 1 + (h-1)*(z-5)//5
                f.box(5, 1, z, 8, y, z, 'tuff')
                f.box(5, y, z, 8, y, z, RUST)
                f.box(6, y, z, 7, y+1, z, 'cobblestone')
                f.put(6+z % 2, y+1, z, 'andesite' if z % 3 else 'granite')
                for x in (5, 8):
                    if x == 5 and z < 7:
                        continue
                    f.put(x, y+1, z, SHOE, type='bottom')
            for x, z, rock in ((6, 4, 'tuff'), (6, 3, 'andesite'), (5, 3, 'tuff'),
                               (5, 2, 'granite'), (4, 2, 'andesite'), (4, 1, 'tuff')):
                f.put(x, 0, z, rock)
            f.box(9, 1, 6, 9, 3, 8, 'andesite')
            f.put(9, 4, 8, 'copper_ore')
            f.put(9, 4, 7, 'cobblestone_slab', type='bottom')
        elif i == (1, 0, 2)[v]:
            _gallery(f, 2 if v == 0 else 3)
        else:
            _bin(f, 6, 7, 2, 'granite')
    for z in (-6, 6):
        m.box(-8, 9, z, 8, 9, z, OAK, axis='x')
        for x in (-8, 8):
            m.box(x, 8, z, x, 10, z, RUST)
            m.put(x, 7, z, LAMP)
        m.put(0, 8, z, LATTICE)


def _broken_rail(m, v):
    # The severed viaduct has stubs of unequal length. The line below is offset.
    for i in range(4):
        f = _Face(m, i)
        if i in (0, 2):
            end = ((2, 3), (5, 1), (3, 6))[v][i//2]
            axis = 6 if i == 0 else -6
            _track(f, axis, 8, end, 10)
            for x in (axis-1, axis+1):
                f.box(x, 1, 8, x, 7, 8, LATTICE)
                f.box(x, 6, 8, x, 7, 9, RUST)
                f.put(x, 7, 7, LIP, type='top')
                f.box(x, 8, end, x, 8, 10, RUST if x < axis else STEEL)
            f.put(axis, 8, end, LAMP)
            # Buried rails continue through the flat approach to the visible stubs.
            for t in span(-4, 4):
                f.box(5, 0, t, 7, 0, t, OAK if t % 2 else TILE)
                f.put(6, 0, t, STEEL if t % 3 else RUST)
            _track(f, 6, 0, 5, 9)
            f.box(5, 1, 10, 7, 2, 10, WOOD)
            f.put(6, 2, 10, BAND)
            if v == i:
                f.box(8, 1, 5, 9, 2, 6, CASE)
        elif i == 1 or v == 2:
            _gallery(f, 2 if v == 0 else 3, True)
            _track(f, 6, 2 if v == 0 else 3, 8, 10)
        else:
            _bin(f, 7, 6, 2+v, 'andesite')
            f.box(5, 1, 8, 8, 1, 9, OAK, axis='x')


def _catch_net(m, v):
    # Flat, supported catch surface. Folded webbing rises only beyond the combat axes.
    for x in span(-6, 6):
        for z in span(-6, 6):
            if abs(x)+abs(z) <= 9:
                m.put(x, -1, z, TILE)
                m.put(x, 0, z, MESH if max(abs(x), abs(z)) % 3 else PATINA)
    _ring(m, 6, 0, STEEL)
    _ring(m, 5, 8, RUST, 1, 12)
    for i in range(4):
        f = _Face(m, i)
        if i in ((1,), (0, 2), (1, 2))[v]:
            _gallery(f, 3, True)
            continue
        h = 4 + (i+v) % 3
        f.box(8, 1, 7, 8, h+1, 8, STEEL)
        f.box(8, h+2, 8, 8, 10, 8, LATTICE)
        for z in range(5, 9):
            y = 1 + (z-5)*(h-1)//3
            f.box(5, y, z, 7, y, z, MESH)
            if z > 5:
                f.box(5, 1+(z-6)*(h-1)//3, z, 5, y, z, RUST)
            f.put(7, y, z, PATINA)
        f.put(8, h+1, 7, LAMP)
        f.box(6, 1, 6, 7, 1, 7, 'tuff')
    # Ripped mesh still on two of the high arcs.
    for side in ((0, 2), (2, 3), (0, 1))[v]:
        f = _Face(m, side)
        for x in range(1, 4):
            f.box(x, 8, x-1, x, 8, 4, MESH)
        f.put(1, 8, 0, COLD)


def _pin(m, v):
    # The amber keeper and worn shoes bracket the clear event position.
    _ring(m, 4, 0, RUST)
    f = _Face(m, v)
    for s in SIGNS:
        f.box(-1, 0, s*3, 1, 0, s*3, BAND)
        f.box(s*3, 0, -1, s*3, 0, 1, STEEL)
        f.put(s*3, 0, 0, LAMP)
    f.box(0, 0, -2, 0, 0, 2, COPPER)
    f.put(0, 0, 0, 'waxed_cut_copper')


def _crane_stage(m, v):
    _pin(m, v)
    f = _Face(m, v)
    # Portal crane, from the masonry pivot through the braced jib to the open hook.
    f.box(5, 1, 4, 7, 2, 6, TILE)
    f.box(5, 3, 4, 7, 3, 6, BAND)
    for x in (5, 7):
        for z in (4, 6):
            f.box(x, 4, z, x, 9, z, LATTICE)
            f.put(x, 7, z, RUST)
    f.box(5, 9, 4, 7, 9, 6, STEEL)
    f.box(-2, 8, 4, 9, 8, 5, RUST)
    f.box(-2, 10, 4, 9, 10, 5, STEEL)
    for x in (-2, 0, 3, 6, 9):
        f.box(x, 9, 4, x, 9, 5, LATTICE)
    f.box(8, 5+v, 4, 9, 7, 5, DARK)
    f.box(8, 5+v, 4, 9, 5+v, 5, COPPER)
    f.box(-1, 9, -3, 1, 9, 4, LATTICE)
    f.box(0, 8, -3, 0, 8, 4, WIRE)
    for x in (-1, 1):
        f.box(x, 7, 0, x, 8, 0, RUST)
        f.put(x, 6, 0, SHOE, type='top')
    f.put(0, 7, 0, LAMP)
    f.box(5, 0, 0, 6, 0, 4, WIRE)
    f.box(1, 0, 0, 5, 0, 0, WIRE)
    _gallery(_Face(m, v+1), 2 + (v == 1), True)
    g = _Face(m, v+2)
    if v == 0:
        _bin(g, 5, 5, 1, WHITE)
    elif v == 1:
        g.box(5, 1, 4, 6, 4, 8, LATTICE)
        g.box(4, 4, 4, 7, 4, 8, RUST)
        g.box(7, 1, 4, 7, 2, 5, CASE)
    else:
        _steps(g, 6, 3, 2, 4)
        g.box(5, 4, 7, 8, 4, 10, STEEL)
        g.box(5, 1, 8, 8, 3, 9, TILE)
    _bin(_Face(m, v+3), 7, 7, 1+v, 'andesite')


def _brake_drum(m, v):
    _pin(m, v)
    for i in (v, v+2):
        f = _Face(m, i)
        r = 2 if (i == 1 or i == 4) else 3
        # A static flanged spool, cut through by a copper-coloured dead axle.
        for x in span(-r, r):
            for y in span(-r, r):
                if x*x + y*y > r*r + 1:
                    continue
                a, b = 6+x, 1+r+y
                f.put(a, b, 5, RUST if abs(x)+abs(y) > r-1 else TILE)
                f.put(a, b, 9, STEEL)
                if x*x+y*y <= (r-1)**2 + 1:
                    f.box(a, b, 6, a, b, 8, WIRE)
                if abs(x)+abs(y) == r and x*y == 0:
                    f.put(a, b, 5, STEEL)
        f.box(6, r+1, 4, 6, r+1, 10, COPPER)
        f.put(6, r+1, 4, LAMP)
        f.box(6, 1, 10, 6, r+2, 10, TILE)
        f.box(5, 0, 0, 5, 0, 5, WIRE)
        f.box(2, 0, 0, 5, 0, 0, WIRE)
        f.box(6, r*2+1, 7, 6, 9, 7, WIRE)
        f.box(0, 9, 7, 6, 9, 7, STEEL)
        f.box(0, 9, 0, 0, 9, 7, WIRE)
    _ring(m, 3, 7, COPPER, 1, 11)
    m.box(-1, 8, -1, 1, 9, 1, TILE)
    m.put(0, 7, 0, LAMP)
    _gallery(_Face(m, v+1), 3 if v else 2)
    f = _Face(m, v+3)
    for x in ((5, 8), (4, 6, 8), (7,))[v]:
        f.box(x, 1, 5, x, 1+(x+v) % 3, 8, CASE)
        f.put(x, 2+(x+v) % 3, 5, LIP, type='bottom')


def _counterweight(m, v):
    # Weight pairs hang at complementary heights. A clear gap under the high one
    # reveals the second approach to the return landing behind the guide rails.
    for i in (0, 2):
        f = _Face(m, i)
        low = (1, 3, 5)[v] if not i else (5, 3, 1)[v]
        f.box(4, 0, 5, 8, 0, 8, MESH)
        for x in (4, 8):
            f.box(x, 1, 6, x, 10, 6, STEEL)
            f.put(x, 2, 6, BAND)
            f.box(x, 8, 6, x, 8, 10, LATTICE)
        f.box(4, 10, 5, 8, 10, 7, RUST)
        for x in (5, 7):
            f.box(x, low+3, 6, x, 9, 6, 'chain')
        for j in range(3):
            f.box(5, low+j, 5, 7, low+j, 7, TILE if j == 1 else DARK)
            f.put(6, low+j, 5, LAMP if j == 0 else RUST)
        f.box(4, 1, 9, 7, 1, 9, WOOD)
        f.put(5, 2, 9, CASE)
    m.box(-6, 10, 6, 6, 10, 6, WIRE)
    m.box(-6, 10, -6, -6, 10, 6, WIRE)
    _gallery(_Face(m, 1), 3, True)
    if v == 1:
        _gallery(_Face(m, 3), 2)
    else:
        _bin(_Face(m, 3), 7-v, 6, 2, WHITE)


def _dry_samples(m, v):
    for i in range(4):
        f = _Face(m, i)
        if i in ((0, 1, 2), (1, 3), (0, 2))[v]:
            # Glazed, dry specimen presses. The removed slides leave an irregular gap.
            for z in (4, 7, 10):
                f.box(8, 1, z, 8, 6, z, OAK)
                f.box(9, 1, z, 9, 6, z, PATINA)
            for y in (1, 3, 5):
                f.box(8, y, 4, 9, y, 10, WOOD)
                for j, z in enumerate((5, 8)):
                    if (i+j+v) % 3 == y//2:
                        continue
                    f.box(8, y+1, z, 8, y+1, z+1, ICE)
                    f.put(9, y+1, z, (WHITE, 'diorite', 'granite')[y//2])
                    f.put(9, y+1, z+1, COLD if y == 3 else AZURE)
            f.box(8, 7, 4, 9, 7, 10, STEEL)
            f.box(4, 1, 4, 4, 1, 8, WOOD)
            f.put(4, 2, 4, CASE)
            f.put(4, 2, 7, 'smooth_stone_slab', type='bottom')
        else:
            _bin(f, 5+v, 6, 1, WHITE)
            _shard(f, 5+v, 2, 6, 3+i, 1, 1 if v == 0 else -1)
            f.box(4, 1, 9, 8, 1, 9, 'spruce_stairs', facing='south')
    for z in ((-4, 4), (-6, 0, 6), (0,))[v]:
        m.box(-10, 8, z, 10, 8, z, OAK, axis='x')
        m.box(-2, 7, z, 2, 7, z, LIP, type='top')
        m.put(0, 7, z, LAMP)


def _blind_spur(m, v):
    f = _Face(m, 0)
    _bent(f, -7, 5, 7)
    _bent(f, 7, 5, 7)
    # Two surviving elbows, with the outside tie of one bend buried by a rockfall.
    for x, z, dx, dz, curve in ((4, 4, 1, 1, 'south_east'), (-4, -4, -1, -1, 'north_west')):
        for t in range(1, 6):
            m.put(x+dx*t, 0, z, WOOD)
            m.put(x, 0, z+dz*t, WOOD)
            m.put(x+dx*t, 1, z, 'rail', shape='east_west')
            m.put(x, 1, z+dz*t, 'rail', shape='north_south')
        m.put(x, 1, z, 'rail', shape=curve)
        m.put(x+dx*6, 1, z, RUST)
        m.put(x, 1, z+dz*6, OAK)
    for i in (1, 3):
        f = _Face(m, i)
        h = (6, 4, 8)[(i+v) % 3]
        for j in range(4):
            f.box(4+j, 1, 8-j, 9, h-j, 8, 'andesite' if j % 2 else 'tuff')
            f.put(4+j, h-j, 8-j, 'iron_ore' if i == 1 and j == 2 else WHITE)
        _shard(f, 6, 1, 5, h-1, 1, -1)
    _bin(_Face(m, 2 if v else 0), 7, 7, 1+v, 'coal_ore')


def _talon(f, x, y, live):
    # The return behind each jaw stays open at z=10. The toe curls above headroom.
    f.box(x-1, 1, 9, x+1, 2, 9, RUST)
    f.box(x, 2, 9, x, 5, 9, TILE)
    f.box(x, 6, 9, x, y, 9, WIRE if live else LATTICE)
    f.box(x-1, 4, 9, x+1, 4, 9, STEEL)
    f.put(x, 4, 9, LAMP if live else DUCT)
    f.box(x-1, y, 7, x+1, y, 10, RUST)
    f.box(x, y, 5, x, y, 8, COPPER)
    f.put(x, y-1, 7, LIP, type='top')
    f.box(x-1, 0, 6, x+1, 0, 9, STEEL)
    f.box(x, 0, 4, x, 0, 8, COPPER if live else PATINA)
    f.put(x, 0, 7, LAMP if live else TILE)


def _cradle(m, v, start):
    # Three sight breaks outside the 17-square. Which hoist is still carrying load
    # is visible both from its amber shoe and the unfaded strip running to the tray.
    sockets = (((0, 4), (1, -5), (3, 5)),
               ((0, -6), (2, 4), (3, 6)),
               ((1, 5), (2, -4), (3, -4)))[v]
    for j, (side, x) in enumerate(sockets):
        f = _Face(m, side+start)
        _talon(f, x, 9 + (j+v) % 2, j == v)
        if j == v:
            f.put(x, 1, 9, 'waxed_cut_copper')
    # The fourth recess holds the single exhausted growth stone in a glass shoe.
    spare = _Face(m, (2, 1, 0)[v]+start)
    spare.box(-6, 1, 9, -4, 1, 10, PATINA)
    spare.box(-6, 2, 10, -4, 2, 10, WHITE)
    spare.put(-5, 2, 10, 'ae2:damaged_budding_quartz')
    spare.box(-6, 3, 10, -4, 3, 10, STEEL)
    spare.box(-6, 2, 9, -4, 2, 9, ICE)
    if v != 1:
        spare.box(4, 1, 9, 7, 1, 9, SHOE, type='bottom')
        spare.box(5, 1, 10, 6, v+1, 10, CASE)
    m.put(0, 0, 0, 'chiseled_deepslate')


def _prism_cradle(m, v):
    m.disk(0, 0, 0, 8, RUST)
    m.disk(0, 0, 0, 6, COPPER)
    m.disk(0, 0, 0, 4, FLOOR)
    for r, block in ((8, TILE), (7, STEEL), (5, RUST), (3, WHITE)):
        _ring(m, r, 0, block)
    for i in range(4):
        f = _Face(m, i)
        f.box(-1, 0, 4, 1, 0, 8, TILE)
        f.box(0, 0, 4, 0, 0, 7, MESH)
        f.put(0, 0, 8, LAMP)
    _cradle(m, v, 0)
    for r, y, gap in ((7, 10, 2), (5, 9, 1+v), (3, 8, 1)):
        _ring(m, r, y, STEEL if r != 5 else RUST, gap, 11)
    _shard(m, 0, 11, 0, -4, 3, 0)
    for i in ((0, 2), (1, 2, 3), (0,))[v]:
        _shard(_Face(m, i), 0, 11, 4, -3, 1, 1)


def _offset_cradle(m, v):
    # Two eccentric channels and their split draw-beams, seen broadside from the rim.
    for i in (0, 2):
        f = _Face(m, i)
        for x in span(-7, 7):
            z = 2 + (abs(x-1)+1)//2
            f.box(x, 0, z-1, x, 0, z+1, COPPER)
            f.put(x, 0, z+1, RUST)
            f.put(x, 0, z-1, STEEL)
            if x in (-5, 1, 6):
                f.put(x, 0, z, LAMP)
        f.box(-9, 9, 4, 10, 9, 5, STEEL)
        f.box(-9, 10, 4, 10, 10, 4, LATTICE)
        f.box(-9, 8, 5, 10, 8, 5, SHOE, type='top')
        x = ((2, 3), (5, -2), (-3, 4))[v][i//2]
        f.box(x-1, 9, 1, x+1, 9, 5, RUST)
        f.box(x, 10, 1, x, 11, 3, PATINA)
        _shard(f, x, 10, 2, -3, 1, -1)
        f.put(x, 8, 5, COLD)
    m.box(-8, 0, -1, 8, 0, 1, TILE)
    m.box(-8, 0, 0, 8, 0, 0, MESH)
    _cradle(m, v, 1)


def _cage_cradle(m, v):
    for x in span(-8, 8):
        for z in span(-8, 8):
            d = abs(x)+abs(z)
            if d <= 10:
                block = (TILE, COPPER, RUST, STEEL, MESH, PATINA)[d//2]
                m.put(x, 0, z, block if d != 7 or x*z else LAMP)
    _cradle(m, v, 2)
    # Open underside of a returning cage. Missing slats expose the suspended load.
    for k in (8, 11):
        m.edge(-4, k, -4, 4, k, 4, STEEL if k == 8 else RUST)
    for i in range(4):
        f = _Face(m, i)
        f.box(4, 8, 4, 4, 11, 4, RUST)
        f.put(4, 8, 4, LAMP)
        f.box(4, 10, 4, 4, 10, 10, LATTICE)
        if i != v:
            for x in (-2, 0, 2):
                f.box(x, 9, 4, x, 10, 4, 'chain')
            f.box(-3, 8, 3, 3, 8, 3, MESH)
        else:
            f.box(-1, 11, 4, 1, 11, 4, BAND)
    _shard(m, 0, 11, 0, -4, 2, v-1)


_BUILDERS = {
    'ore_mouth': _ore_mouth, 'vent_mouth': _vent_mouth,
    'ore_screen': _ore_screen, 'crystal_beds': _crystal_beds,
    'miners_refuge': _miners_refuge, 'lifting_beam': _lifting_beam,
    'rubble_chute': _rubble_chute, 'broken_rail': _broken_rail, 'catch_net': _catch_net,
    'crane_stage': _crane_stage, 'brake_drum': _brake_drum,
    'counterweight': _counterweight, 'dry_samples': _dry_samples, 'blind_spur': _blind_spur,
    'prism_cradle': _prism_cradle, 'offset_cradle': _offset_cradle, 'cage_cradle': _cage_cradle,
}


def build(kind, variant):
    if variant not in range(3):
        raise ValueError(variant)
    room = _BUILDERS[kind]
    m = Model()
    _shell(m, kind, variant)
    room(m, variant)
    return m


# 结晶回收厅. The dismantled ribs in the small rooms reappear at full scale here.
def _recovery_shell(m):
    _deck(m, 24, 39, 'stone_bricks')
    # The four foundation ties are one step outside the bevel. Key each shoe
    # into both faces of the rim at (19,20) and (20,19), below the gallery.
    for sx in SIGNS:
        for sz in SIGNS:
            m.put(20*sx, 0, 20*sz, RUST)
    for x in span(-24, 24):
        for z in span(-24, 24):
            a, b = sorted((abs(x), abs(z)))
            d = min(24-b, 39-a-b)
            if d < 0:
                continue
            slope = max(b, 3*(a+b)//5)
            top = 30 - max(0, (slope-8)//2)
            if d == 0:
                m.box(x, 1, z, x, top, z, 'deepslate_bricks')
                for y in (1, 6, 9, 17, 21):
                    m.put(x, y, z, TILE if y % 2 else RUST)
                if a >= 16:
                    m.box(x, 10, z, x, 16, z, PATINA if a == 17 else 'tuff')
                    if a == 19:
                        m.box(x, 8, z, x, 20, z, STEEL)
                    else:
                        m.box(x, 11, z, x, 14, z, GLAZE)
                        m.put(x, 15, z, COLD)
            rib = a == b or a == 5 or not a
            m.put(x, top, z, RUST if rib else TILE if slope % 6 == 0 else DARK)
            if rib:
                m.put(x, top-1, z, STEEL)
            elif slope < 7:
                m.put(x, top, z, WHITE if a % 2 else GLAZE)
    for side in range(4):
        f = _Face(m, side)
        f.box(-2, 1, 24, 2, 5, 24, TILE)
        f.box(-3, 6, 24, 3, 6, 24, RUST)
        f.box(-2, 7, 24, 2, 7, 24, STEEL)
        f.put(0, 6, 24, LAMP)
        for y in (9, 17):
            f.box(-15, y, 21, 15, y, 22, STEEL)
            f.box(-15, y+1, 21, 15, y+1, 21, RUST)
        for s in SIGNS:
            f.box(3*s, 1, 24, 3*s, 6, 24, RUST)
            f.box(4*s, 2, 24, 14*s, 5, 24, PATINA)
            f.box(7*s, 3, 24, 12*s, 4, 24, GLAZE)
            # Deep-set, tall observation lights behind the two orders of buttresses.
            for t in range(1, 15):
                x = t*s
                h = 19-abs(9-t)
                if 6 <= t <= 13:
                    f.box(x, 10, 24, x, h, 24, ICE if t in (8, 11) else GLAZE)
                    f.put(x, h+1, 24, WHITE)
                elif t < 5:
                    f.box(x, 11, 24, x, 16-t, 24, GLAZE)
            for t in (5, 14):
                x = t*s
                f.box(x, 1, 21, x, 22, 22, TILE)
                f.box(x, 2, 20, x, 8, 20, LATTICE)
                f.box(x, 11, 21, x, 16, 21, PATINA)
                for h in (1, 8, 16):
                    f.box(x, h, 20, x, h, 23, RUST)
                    f.put(x, h, 20, LAMP)
                    if h > 1:
                        f.box(x-1, h, 21, x+1, h, 22, STEEL)
                        f.box(x-2, h+1, 21, x+2, h+1, 21, TILE)
            for x in (7*s, 12*s):
                f.box(x, 11, 21, x, 15, 21, LATTICE)
                f.put(x, 13, 21, COLD)
            f.box(8*s, 7, 24, 11*s, 7, 24, DUCT)
            f.put(9*s, 5, 24, LAMP)
        f.box(-1, 11, 23, 1, 18, 23, WIRE)
        f.box(-1, 13, 22, 1, 15, 22, RUST)
        f.put(0, 14, 22, COLD)


def _recovery_floor(m):
    # A copper saucer, compressed rings and a flush, dry return gutter. The diagonals
    # remain walkable all the way to the inner corners of the four raised galleries.
    m.disk(0, 0, 0, 14, TILE)
    m.disk(0, 0, 0, 12, FLOOR)
    m.disk(0, 0, 0, 7, COPPER)
    m.disk(0, 0, 0, 4, TILE)
    for r, b in ((15, RUST), (14, MESH), (13, PATINA), (11, STEEL),
                 (8, RUST), (6, STEEL), (3, WHITE)):
        _ring(m, r, 0, b)
    for i in range(4):
        f = _Face(m, i)
        f.box(-1, 0, 9, 1, 0, 15, TILE)
        f.box(0, 0, 10, 0, 0, 14, STEEL)
        for s in SIGNS:
            f.box(3*s, 0, 7, 3*s, 0, 11, PATINA)
            f.put(3*s, 0, 10, COLD)
            f.put(2*s, 0, 14, LAMP)
            f.put(5*s, 0, 5, LAMP)
            f.box(7*s, 0, 10, 7*s, 0, 15, RUST)
            f.put(7*s, 0, 13, LAMP)
        f.put(0, 0, 4, COLD)
    m.put(0, 0, 0, 'chiseled_deepslate')


def _recovery_gallery(f):
    # Walk up one side of a corner, look down on the separation line and return
    # on the other side. The two opposite stairways belong to consecutive faces.
    for x in (-20, 19):
        _steps(f, x, 7, 2, 6, 'deepslate_bricks')
        for k in range(1, 6):
            f.put(x, k, k+7, RUST)
    f.box(13, 6, 16, 19, 6, 19, MESH)
    f.box(16, 6, 13, 19, 6, 16, MESH)
    f.box(13, 6, 20, 15, 6, 20, MESH)
    f.box(20, 6, 13, 20, 6, 15, MESH)
    for x, z in ((13, 16), (13, 19), (16, 13), (19, 13), (16, 16), (19, 19)):
        f.box(x, 1, z, x, 5, z, TILE)
        f.put(x, 4, z, LAMP)
        f.put(x, 6, z, STEEL)
    for x, z in ((16, 19), (19, 16), (18, 18)):
        f.box(x, 7, z, x, 21, z, LATTICE)
        f.put(x, 8, z, LAMP)
        f.put(x, 16, z, RUST)
    f.box(16, 7, 19, 19, 7, 19, RUST)
    f.box(19, 7, 16, 19, 7, 19, RUST)
    f.box(13, 7, 16, 15, 7, 16, LIP, type='bottom')
    f.box(16, 7, 13, 16, 7, 15, LIP, type='bottom')
    f.box(16, 7, 16, 16, 12, 16, STEEL)
    f.box(14, 12, 16, 18, 12, 16, LATTICE)
    f.box(16, 12, 14, 16, 12, 18, LATTICE)
    f.box(16, 12, 16, 18, 12, 18, RUST)
    f.put(16, 11, 16, COLD)


def _recovery_line(f, station):
    # One processing step on each face of the chamber. The pocket between the two
    # short rows and the outside arcade lets a player flank either half from behind.
    f.box(-11, 1, 15, -6, 1, 18, RUST)
    f.box(-10, 1, 16, -7, 1, 17, MESH)
    for x in (-11, -6):
        f.box(x, 2, 15, x, 2, 18, LIP, type='bottom')
        f.put(x, 1, 15, LAMP)
    if station == 0:
        f.box(-10, 2, 16, -7, 3, 18, 'tuff')
        _shard(f, -9, 3, 16, 9, 2, 1)
        _shard(f, -7, 2, 17, 5, 1, 1)
        _shard(f, -10, 2, 15, 4, 1, -1)
    elif station == 1:
        for x in (-10, -8, -6):
            f.box(x, 2, 15, x, 5, 18, STEEL)
            f.put(x, 4, 15, BAND)
        for x, h in ((-9, 7), (-7, 5)):
            f.box(x, 2, 15, x, h, 17, WHITE)
            f.box(x, 2, 15, x, h-1, 15, ICE)
            f.put(x, h, 16, COLD)
            f.put(x, h+1, 17, AZURE)
    elif station == 2:
        # One pallet is still in the slings above the empty receiving shoe.
        f.box(-10, 6, 15, -7, 6, 18, STEEL)
        for x in (-10, -7):
            f.box(x, 7, 16, x, 16, 16, WIRE)
            f.put(x, 6, 16, LAMP)
        f.box(-10, 17, 16, -7, 17, 21, RUST)
        _shard(f, -9, 7, 17, 6, 1, 1)
        f.box(-9, 2, 16, -8, 2, 17, CASE)
    else:
        for x in range(-10, -6):
            h = -x-5
            f.box(x, 2, 16, x, h, 18, 'andesite')
            f.put(x, h, 16, 'granite')
            if x % 2:
                f.put(x, h+1, 17, WHITE)
            else:
                f.put(x, h+1, 17, 'diorite_slab', type='bottom')
        f.box(-11, 3, 18, -11, 8, 18, LATTICE)
        f.box(-11, 8, 17, -9, 8, 21, RUST)
        f.put(-10, 8, 17, DUCT)
    # Inboard turning shoes. The open pair leaves a long diagonal across the arena.
    if station in (0, 2):
        _bin(f, 9, 16, 2, WHITE)
        f.box(8, 3, 17, 10, 4, 17, RUST)
        f.put(9, 4, 17, COLD)
    else:
        f.box(6, 1, 16, 10, 1, 17, SHOE, type='bottom')
        f.box(7, 1, 16, 8, 1, 17, CASE)


def _pendant(m):
    # Three interrupted steel hoops. The heavy upper arc is carried by the roof
    # trusses, the lower two still have their separate lifting eyes and stays.
    for r, y, stop, gap in ((13, 25, 28, 3), (10, 21, 29, 2), (7, 17, 30, 1)):
        _ring(m, r, y, STEEL, gap, stop)
        for side in range(4):
            f = _Face(m, side)
            for s in SIGNS:
                f.box(s*gap, y-1, r, s*(gap+2), y-1, r, RUST)
                f.put(s*gap, y-1, r, COLD)
            x = gap + 1
            f.box(x, y, r, x, y+1, r+1, RUST)
            if r == 13:
                f.box(x, y, r+1, x, y, 17, LATTICE)
                f.box(x, 22, 17, x, 25, 17, STEEL)
            if r == 7:
                f.box(x, y, r+1, x, y, 21, LATTICE)
                f.put(x, y, 14, LAMP)
    m.disk(0, 29, 0, 7, RUST)
    _shard(m, 0, 29, 0, -14, 4, 0)
    for side, height in enumerate((9, 6, 11, 8)):
        f = _Face(m, side)
        f.box(-2, 28, 4, 2, 28, 7, STEEL)
        _shard(f, 0, 27, 5, -height, 2, 1)
        _shard(f, 4, 28, 3, -6, 1, -1)
        f.box(0, 23, 6, 0, 26, 6, GLAZE)


def arena(boss):
    """结晶回收厅 · ordinary mythic encounter, with a clear 27 x 27 x 15 floor."""
    if boss != 'apoth':
        raise ValueError(boss)
    m = Model()
    _recovery_shell(m)
    _recovery_floor(m)
    for side in range(4):
        f = _Face(m, side)
        _recovery_gallery(f)
        _recovery_line(f, side)
    _pendant(m)
    return m
