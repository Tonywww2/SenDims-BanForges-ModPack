"""六蜡育王宫。房间使用局部坐标，四个盲口由拼图装配时统一开凿。"""

from blocks import Model, span


ROOMS = {
    'entry': ('pollen_inlet', 'split_comb'),
    'hall': ('pollen_sieve', 'pollination_gallery', 'spent_vein', 'high_comb_bridge'),
    'fight': ('nectar_wash', 'root_court', 'throne_undercroft'),
    'switch': ('wax_cradle', 'forked_nursery'),
    'side': ('sun_curing', 'cage_loft'),
    'core': ('lateral_brood', 'hatching_crown', 'vacant_throne'),
}

LABELS = {
    'pollen_inlet': '花粉口', 'split_comb': '破巢口',
    'pollen_sieve': '筛粉台', 'pollination_gallery': '授粉廊',
    'spent_vein': '枯蜡道', 'high_comb_bridge': '高位巢桥',
    'nectar_wash': '沉蜜滩', 'root_court': '破土花庭',
    'throne_undercroft': '王台下沿',
    'wax_cradle': '合蜡育房', 'forked_nursery': '分槽育房',
    'sun_curing': '晒蜜场', 'cage_loft': '空笼阁',
    'lateral_brood': '侧育幼室', 'hatching_crown': '顶部孵室',
    'vacant_throne': '空蜕王台',
}

# 古蜡可转换成 Tetra 材料。外壳用普通蜂房和陶土，细部只用蜂脾可制的雕蜡。
COMB = 'the_bumblezone:porous_honeycomb_block'
WAX = 'the_bumblezone:carvable_wax'
CAP = 'honeycomb_block'
HUSK = 'brown_terracotta'
BARK = 'stripped_dark_oak_log'
BRICK = 'mud_bricks'
CLAY = 'terracotta'
GOLD = 'yellow_terracotta'
OCHRE = 'smooth_red_sandstone'
IVORY = 'smooth_sandstone'
TRIM = 'cut_sandstone'
PATINA = 'warped_planks'
COPPER = 'waxed_cut_copper_slab'
AMBER = 'orange_stained_glass'
CLEAR = 'yellow_stained_glass'
LIT = 'shroomlight'
PEARL = 'ochre_froglight'
DIRECTIONS = ('north', 'east', 'south', 'west')


def _hex(x, z):
    """平顶六角的逐圈距离；相邻两行至多收进一格。"""
    return max(abs(z), abs(x) + abs(z) // 2)


def _turn(x, z, side):
    return ((x, z), (-z, x), (-x, -z), (z, -x))[side % 4]


class _Bay:
    """沿墙的局部坐标，+z 朝外，+x 顺着墙走；连同楼梯与木纹一起旋转。"""

    def __init__(self, model, side):
        self.model = model
        self.side = side

    def put(self, u, y, d, block, **state):
        x, z = _turn(u, d, self.side)
        self.model.put(x, y, z, block, **state)

    def box(self, u, y, d, v, top, back, block, **state):
        x, z = _turn(u, d, self.side)
        a, b = _turn(v, back, self.side)
        self.model.box(x, y, z, a, top, b, block, **state)

    def step(self, u, y, d, toward, material='smooth_sandstone', half='bottom'):
        facing = DIRECTIONS[(DIRECTIONS.index(toward) + self.side) % 4]
        self.put(u, y, d, material + '_stairs', facing=facing, half=half, shape='straight')

    def beam(self, u, v, y, d):
        self.box(u, y, d, v, y, d, BARK, axis='xz'[self.side % 2])


def _deck(m, r, ring, kind):
    # 整块实底。浅色干道连通四个接口，黏滞泥只落在干道内侧的断弧上。
    dry = kind in ('spent_vein', 'split_comb')
    garden = kind in ('pollination_gallery', 'root_court')
    nursery = kind in ROOMS['switch']
    workshop = kind in ('pollen_sieve', 'sun_curing', 'cage_loft')
    m.box(-r, -1, -r, r, -1, r, HUSK)
    for x in span(-r, r):
        for z in span(-r, r):
            a, b = sorted((abs(x), abs(z)))
            h = _hex(x, z)
            if a < 2:
                block = TRIM if a == 0 else IVORY
            elif a == 2:
                block = LIT if b in (5, r - 2) else OCHRE
            elif h in (ring, ring + 1):
                block = IVORY if h == ring else TRIM
            elif h in (ring - 1, ring + 2):
                block = GOLD
            elif b >= r - 1:
                block = HUSK
            else:
                block = BRICK if h > ring else CLAY
            # 同一条干道在岔口可辨，肩部则接上当地的花床、分流槽或烘架。
            if a >= 2 and b >= 4 and block != LIT:
                if dry:
                    if a == 2:
                        block = BRICK if b in (4, 7, 8) else CLAY
                    elif h < 9:
                        block = 'packed_mud' if (x + 2*z) % 7 else HUSK
                elif garden:
                    if a + b in (8, 9) and a >= 3:
                        block = 'moss_block'
                    elif a == 2 and b in (4, 6, 7):
                        block = PATINA
                elif nursery and (a == 2 or h == 7):
                    block = PATINA if b != 6 else CAP
                elif workshop and 3 <= a <= 8:
                    block = 'dark_oak_planks' if a % 3 == 0 else 'jungle_planks'
            if h <= 3:
                block = (GOLD, IVORY, TRIM, OCHRE)[h]
            if a <= 2 and b >= r-1:
                block = IVORY
            m.put(x, 0, z, block)
    m.put(0, 0, 0, WAX, carving='flower')


def _seal(w, r, kind):
    """只有五格盲口内有完整封蜡，开口后两边不会残留半个纹章。"""
    if kind in ('spent_vein', 'split_comb'):
        rows = ('#---#', '--x--', '-xx--', '--xx-', '#--x#')
    elif kind in ROOMS['core'] or kind == 'queen_bee':
        rows = ('#-o-#', 'o-o-o', 'o+++o', '-ooo-', '#---#')
    elif kind in ROOMS['switch']:
        rows = ('#-+-#', '-+o+-', '+o*o+', '-+o+-', '#-+-#')
    else:
        rows = ('#---#', '-ooo-', 'o+*+o', '-ooo-', '#---#')
    materials = {'#': HUSK, '-': BRICK, 'o': OCHRE, '+': PATINA, 'x': BARK, '*': COMB}
    for y, row in enumerate(reversed(rows), 1):
        for x, tile in enumerate(row, -2):
            w.put(x, y, r, materials[tile])


def _window(w, sign, style):
    # 玻璃分成窄的翅脉、六角格眼或枯裂缝。窗框也从外侧可见。
    for y, width in enumerate(((0, 1, 2, 2, 1, 0),
                               (1, 2, 2, 1, 1, 0),
                               (0, 1, 0, 1, 0, 0))[style], 2):
        center = sign * (7 + ((y - 3) // 2 if style == 1 else 0))
        for i in span(-width, width):
            u = center + i
            if abs(u) > 10:
                continue
            if abs(i) == width:
                block = COMB if style != 2 else BRICK
            elif style == 1 and i == 0 and y == 4:
                block = GOLD
            else:
                block = CLEAR if i == 0 else AMBER
            w.put(u, y, 11, block)
            if style == 2 and i == 0:
                w.put(u, y, 11, AMBER if y in (3, 4, 5) else HUSK)


def _vault_height(x, z, profile):
    # 三类屋顶分别沿单巢、双叶、长脊收分。外角低于拱心，檐口仍然封闭。
    if profile == 0:
        h = _hex(x, z)
    elif profile == 1:
        h = _hex(abs(x) - 4, z) + 1
    else:
        h = max(abs(x), abs(z) - 3) + abs(z) // 3
    return 12 - (h >= 5) - (h >= 8) - (h >= 10) - (h >= 13)


def _shell(m, kind, v):
    _deck(m, 11, 7, kind)
    battle = kind in ROOMS['fight'] + ROOMS['core']
    dry = kind in ('split_comb', 'spent_vein', 'throne_undercroft')
    profile = (0 if kind in ROOMS['core'] else 1 if kind in
               ('forked_nursery', 'pollination_gallery', 'sun_curing') else v)
    for side in range(4):
        w = _Bay(m, side)
        for u in span(-11, 11):
            a = abs(u)
            w.box(u, 1, 11, u, 8, 11, BRICK if dry else GOLD)
            w.box(u, 1, 11, u, 2, 11, HUSK if a >= 3 else BRICK)
            w.put(u, 8, 11, OCHRE if a <= 4 else HUSK)
            if a in (3, 10, 11):
                w.box(u, 1, 11, u, 8, 11, BARK)
                w.put(u, 2, 11, PATINA)
            if 3 <= a <= 5:
                w.put(u, 9 - a, 11, TRIM)
            if a == 3:
                w.put(u, 3, 11, LIT)
                w.put(u, 1, 11, WAX, carving='diamond')
        _seal(w, 11, kind)
        for sign in (-1, 1):
            _window(w, sign, 2 if dry else (side + v) % 2)
        w.beam(-3, 3, 6, 11)
        w.put(0, 6, 11, WAX, carving='flower')
        bridge = kind == 'high_comb_bridge' and side == v
        if not battle and not bridge:
            for u in (-3, 3):
                w.step(u, 6, 10, 'south', 'mud_brick', 'top')
            w.box(-2, 7, 10, 2, 7, 10, 'smooth_sandstone_slab', type='top')
            w.put(0, 7, 10, LIT)
        # 两端主肋自门楣起，另四根从高窗外侧起。
        for u in ((-6, 6) if side % 2 == 0 else (0,)):
            w.box(u, 7 if u == 0 else 1, 11, u, 8, 11, CLAY)
            w.put(u, 8, 11, PATINA)
            if not bridge:
                w.put(u, 8, 10, COPPER, type='top')

    # 相邻高差用整格封边，避免错层顶的斜缝露天。六根肋围出一口采光眼。
    for x in span(-11, 11):
        for z in span(-11, 11):
            y = _vault_height(x, z, profile)
            if kind == 'high_comb_bridge':
                y = max(11, y)
            h = _hex(x, z)
            rib = z == 0 or abs(x) == (abs(z) + 1) // 2
            cover = BRICK if dry else (OCHRE if h < 8 else GOLD)
            if h <= 2:
                cover = (PEARL, CLEAR, COMB)[h]
            elif h in (3, 8):
                cover = HUSK
            if rib and h >= 3:
                cover = PATINA if h in (4, 9) else CLAY
            m.put(x, y, z, cover)
            if max(abs(x), abs(z)) == 11:
                if y > 9:
                    m.box(x, 9, z, x, y - 1, z, BRICK)
            elif y > 8:
                if rib and h >= 3:
                    if h == 5:
                        m.put(x, y-1, z, COPPER, type='top')
                    elif h == 6:
                        m.put(x, y-1, z, LIT)
                    else:
                        m.put(x, y-1, z, PATINA if h == 9 else BARK)
                elif any(_vault_height(x+i, z+j, profile) < y
                         for i, j in ((0, 1), (0, -1), (1, 0), (-1, 0))):
                    m.put(x, y - 1, z, TRIM if h < 6 else BRICK)


def _cell(w, u, y, d, face=AMBER):
    """从后墙长出的育幼格。封蜡、半透、空壳共用一圈凸出的唇边。"""
    for dy, radius in enumerate((1, 2, 2, 2, 1), -2):
        w.box(u - radius, y + dy, d + 1, u + radius, y + dy, d + 1, COMB)
        for dx in span(-radius, radius):
            edge = abs(dy) == 2 or abs(dx) == radius
            if edge:
                w.put(u + dx, y + dy, d, GOLD if dy < 0 else TRIM)
            elif face:
                w.put(u + dx, y + dy, d, CLEAR if dy == 1 and face == AMBER else face)
    w.put(u, y, d + 1, LIT if face == AMBER else HUSK)
    w.put(u, y - 2, d, WAX, carving='chiseled', facing=DIRECTIONS[w.side % 4])
    w.put(u, y - 2, d - 1, 'smooth_red_sandstone_slab', type='top')


def _drift(w, u, d, height):
    # 用固体与半砖铺出偏斜的花粉堆，避开具有重力或分层更新的花粉块。
    for dz, width in enumerate((1, 2, 2, 1)):
        for dx in span(-width, width):
            depth = abs(dx) + abs(dz - 2)
            y = max(1, height - depth)
            x = u + dx + int(dz == 0)
            if y > 1:
                w.box(x, 1, d + dz, x, y - 1, d + dz, GOLD)
            if depth >= height:
                w.put(x, y, d + dz, 'smooth_red_sandstone_slab', type='bottom')
            else:
                w.put(x, y, d + dz, 'yellow_concrete' if depth < 2 else OCHRE)
    w.put(u, height, d + 2, CAP)


def _pollen_inlet(m, v):
    # 花粉口一侧为成对的喇叭状泄口，散落的粉堆向内衰减，另一侧留出整备地。
    for side, center, height in (
        ((0, 6, 4), (0, -6, 3), (2, 5, 2)),
        ((1, 7, 3), (2, -6, 4)),
        ((0, 7, 2), (1, 5, 4), (2, 6, 2), (3, 7, 3)),
    )[v]:
        w = _Bay(m, side)
        _drift(w, center, 6, height)
        for y, radius in ((5, 1), (6, 2), (7, 2), (8, 3)):
            w.box(center-radius, y, 9, center+radius, y, 10, COMB if y != 6 else BRICK)
            for sign in (-1, 1):
                w.step(center + sign * radius, y, 8, 'south', 'smooth_sandstone', 'top')
            w.put(center, y, 8, LIT if y == 5 else CAP)
        w.box(center-1, 5, 10, center+1, 5, 11, OCHRE)
        # 花粉沟口的可拆滤板与干道错开。
        for i in span(3, 6):
            if i == 4:
                w.put(center, 0, i, WAX, carving='grate')
            else:
                w.put(center, 0, i, GOLD)
            w.put(center-1, 0, i, HUSK)
            w.put(center+1, 0, i, HUSK)


def _split_comb(m, v):
    # 两段相向又错开的断肋。顶段从墙头向内探出，倒地的下段可攀上去。
    for side, start, length in (
        ((0, 4, 5), (2, 6, 3)),
        ((0, 6, 3), (1, 3, 6), (2, 5, 4)),
        ((1, 4, 5), (3, 3, 4)),
    )[v]:
        w = _Bay(m, side)
        _cell(w, 7, 5, 10, None)
        for i in range(length):
            u = start + i
            d = 4 + i // 2
            rise = 1 + i // 2
            w.box(u, 1, d, u, rise, d + 1, BRICK)
            w.put(u, rise, d, COMB)
            w.step(u, rise, d + 1, 'east', 'mud_brick')
            if i == length - 1:
                w.put(u, rise + 1, d, COPPER, type='bottom')
            y = 7 - i // 3
            w.box(u, y, 7, u, y + 1, 8, HUSK)
            w.put(u, y, 6, PATINA if i == 0 else OCHRE)
            if i == 0:
                w.put(u, y - 1, 7, 'cut_red_sandstone_slab', type='top')
        w.box(start, 8, 8, start + 1, 8, 11, BRICK)
        w.put(start, 7, 6, LIT)
        w.put(start, 1, 3, 'mud_brick_slab', type='bottom')
    _drift(_Bay(m, (1, 3, 0)[v]), 6, 5, 2)


def _pollen_sieve(m, v):
    # 矮筛可跨过，高筛可从背面和筛网下穿过。三种放法分别留内廊、双侧廊、斜穿口。
    for side, d, height in (
        ((0, 6, 2), (2, 6, 3)),
        ((0, 4, 3), (1, 4, 3), (2, 4, 3), (3, 4, 3)),
        ((1, 6, 2), (2, 4, 4), (3, 5, 2)),
    )[v]:
        w = _Bay(m, side)
        for u in (4, 9):
            for z in (d, d + 3):
                w.box(u, 1, z, u, height, z, BARK)
                w.put(u, height + 1, z, COPPER, type='bottom')
        for z in (d, d + 3):
            w.beam(4, 9, height, z)
        for u in span(5, 8):
            for z in (d + 1, d + 2):
                w.put(u, height, z, WAX, carving='grate')
                w.put(u, 0, z, GOLD if u != 5 else LIT)
        for u in (4, 9):
            w.box(u, height, d + 1, u, height, d + 2, TRIM)
        w.box(7, height + 1, d + 1, 8, height + 1, d + 2, CAP)
        w.put(6, height + 1, d + 2, 'smooth_red_sandstone_slab', type='bottom')
        for u in (5, 8):
            w.box(u, height + 2, d + 3, u, 8, d + 3, BARK)
            w.box(u, 8, d + 3, u, 8, 11, BRICK)
            w.put(u, height + 1, d + 3, PATINA)
        w.beam(5, 8, 6, d + 3)
        w.put(6, 6, d + 3, LIT)
        w.put(7, 6, d + 3, WAX, carving='flower')


def _blossom(w, x, y, d, color):
    # 五瓣蜡花正面，层叠花心的背板也作为茎的着力点。
    for dy, width in enumerate((0, 1, 2, 2, 1), -2):
        w.box(x-width, y+dy, d+1, x+width, y+dy, d+1, 'moss_block')
    for dx, dy in ((-1, -1), (1, -1), (-2, 0), (2, 0), (0, 2)):
        w.put(x+dx, y+dy, d, color)
    for i in (-1, 1):
        w.put(x+i, y+1, d, color)
        w.put(x+i, y, d, IVORY)
    w.put(x, y+1, d, IVORY)
    w.put(x, y-1, d, IVORY)
    w.put(x, y, d, LIT)
    w.put(x, y, d-1, WAX, carving='flower')


def _pollination_gallery(m, v):
    for side, x, d in (
        ((0, 6, 8), (2, 6, 8), (0, -6, 8), (2, -6, 8)),
        ((0, 7, 6), (1, 5, 9), (3, 6, 7)),
        ((1, 7, 5), (3, 7, 5)),
    )[v]:
        w = _Bay(m, side)
        y = 4 if d < 7 else 5
        w.box(x-2, 1, d, x+2, 1, d+2, BRICK)
        w.box(x-1, 2, d+1, x+1, 2, d+2, 'moss_block')
        w.box(x, 2, d+1, x, y, d+1, 'stripped_warped_stem')
        for dx in (-2, 2):
            w.step(x+dx, 2, d, 'south', 'warped')
        _blossom(w, x, y, d, ('white_terracotta', 'pink_terracotta', 'white_concrete')[v])
        for i in span(3, d-1):
            w.put(x, 0, i, GOLD if i % 3 else CAP)
    if v != 0:
        _drift(_Bay(m, 2), 6, 6, 2)
    if v == 2:
        _drift(_Bay(m, 0), 5, 5, 3)


def _spent_vein(m, v):
    # 空脉沿墙下垂，几处剥离的干蜡片相互错开，背后有连续窄道。
    for side, x, length in (
        ((0, 4, 5), (2, 4, 5)),
        ((0, 6, 3), (1, 5, 4), (3, 7, 3)),
        ((1, 4, 6), (2, 6, 4)),
    )[v]:
        w = _Bay(m, side)
        _cell(w, 7, 5, 10, None)
        for i in range(length):
            u = x + i
            d = 5 + i // 2
            bottom = (5, 4, 3, 5, 6, 4)[i]
            w.box(u, bottom, d, u, 8, d, HUSK)
            w.box(u, 8, d, u, 8, 10, BRICK)
            w.put(u, bottom, d, 'dripstone_block')
            w.put(u, bottom-1, d, 'mud_brick_slab', type='top')
            w.box(u, 1, d-1, u, 1 + i % 3, d-1, 'packed_mud')
            w.put(u, 0, d, PATINA)
            if i % 2 == 0:
                w.put(u, 0, d+1, LIT)
        w.box(x, 8, 10, x, 8, 11, BARK)
        w.box(x, 1, 8, x, 7, 8, BARK)
        w.put(x, 3, 8, COMB)


def _high_comb_bridge(m, v):
    # 两端的楼梯都从主路旁起步。最高处跨过主路时，桥底仍在 y=6。
    w = _Bay(m, v)
    top = (6, 7, 6)[v]
    end = top + 2
    left, right = ((-7, 7), (-6, 6), (-5, 8))[v]
    for x in (left, right):
        for i in span(1, top):
            for u in (x, x + 1):
                if i > 1:
                    w.put(u, i-1, i+2, BRICK)
                w.step(u, i, i+2, 'south')
        for d in (5, end):
            w.box(x, 1, d, x+1, d-3, d, BARK)
            w.put(x, 2, d, LIT)
    w.box(left, top, end+1, right+1, top, 10, TRIM)
    w.beam(left+2, right-1, top, 9)
    for x in span(left, right+1):
        if left+2 <= x < right:
            w.put(x, top+1, 8, 'mud_brick_slab', type='bottom')
            w.put(x, top, 8, BRICK if x % 4 else LIT)
        w.put(x, top, 10, WAX, carving='grate')
    for x in (left, right):
        w.put(x, top-1, 10, COPPER, type='top')
    # 低处留出一个从桥下斜穿的侧口，另一岸的蜂巢从观景层平视可见。
    _cell(_Bay(m, v + 2), 6, 5, 10, AMBER)
    _cell(_Bay(m, v + 2), -6, 4, 10, CAP)
    _drift(_Bay(m, v + 2), 6 if v == 0 else -6, 4, v + 1)


def _nectar_wash(m, v):
    # 挖原版蜂蜜块会触发本维度蜂怒。用略低的深色沉沙减速，两边保留干岸。
    for side, x, d in (
        ((0, 7, 6), (2, 7, 6)),
        ((1, 8, 7), (2, 7, 5), (3, 7, 7)),
        ((0, 7, 5), (1, 7, 5), (2, 7, 5), (3, 7, 5)),
    )[v]:
        w = _Bay(m, side)
        _cell(w, x, 6, 10, AMBER)
        for z in span(d, 9):
            width = 1 if z in (d, 9) else 2
            for dx in span(-width, width):
                w.put(x+dx, 0, z, 'soul_sand' if abs(dx) < width else CAP)
        for dx in (-2, 2):
            w.box(x+dx, 1, 8, x+dx, 2 + (dx > 0), 9, BRICK)
            w.step(x+dx, 1, 7, 'south', 'mud_brick')
            w.put(x+dx, 2, 8, GOLD)
        w.box(x-1, 1, 10, x+1, 2, 10, OCHRE)
        w.put(x, 2, 9, LIT)
        w.put(x, 1, 9, AMBER)
        if x == 8:
            w.box(10, 1, 10, 10, 2, 10, COMB)
        if v == 1:
            w.beam(x-2, x+2, 4, 8)
            w.put(x-2, 3, 8, COMB)


def _root_court(m, v):
    # 埋土、盛放、破土三种大型陶钵。只有破口下有根须越过钵沿。
    for form, (side, x, z) in enumerate((
        ((0, 7, 8), (2, 8, 7), (1, 7, 8)),
        ((1, 7, 7), (3, 7, 8), (0, 8, 8)),
        ((3, 8, 7), (0, 8, 8), (2, 7, 8)),
    )[v]):
        w = _Bay(m, side)
        w.box(x-1, 1, z-1, x+1, 1, z+1, HUSK)
        if x == z == 8:
            w.box(10, 1, 10, 10, 2, 10, BRICK)
        for dz, width in enumerate((1, 2, 2, 2, 1), -2):
            for dx in span(-width, width):
                lip = abs(dz) == 2 or abs(dx) == 2
                if form == 2 and dx == 0 and dz == -2:
                    continue
                if lip:
                    w.put(x+dx, 2, z+dz, OCHRE)
                    w.put(x+dx, 3, z+dz, 'cut_sandstone_slab', type='bottom')
                else:
                    w.put(x+dx, 2, z+dz, 'rooted_dirt' if form == 2 else 'moss_block')
        if form == 0:
            w.put(x, 3, z, 'azalea_leaves', persistent='true', distance='7')
        if form == 1:
            _blossom(w, x, 5, z-1, 'white_terracotta')
        if form == 2:
            w.box(x, 1, z-2, x, 2, z-2, 'mangrove_roots')
            w.put(x, 3, z-1, 'mangrove_roots')
            w.put(x, 1, z-3, 'packed_mud')
            w.put(x+1, 0, z-3, 'rooted_dirt')
            w.put(x-1, 1, z-3, 'cut_sandstone_slab', type='bottom')
    # 剩余角完全敞开，能透过高窗观察。
    _cell(_Bay(m, (3, 2, 1)[v]), 7, 6, 10, CLEAR)


def _throne_undercroft(m, v):
    for x in span(-8, 8):
        for z in span(-7, 7):
            h = _hex(x, z)
            if h <= 7:
                m.put(x, 9, z, BRICK if h > 3 else COMB)
            if h in (3, 6, 7):
                m.put(x, 8, z, HUSK if h == 7 else TRIM)
            if h == 1:
                m.put(x, 8, z, LIT)
    # 内圈平接穹顶，外沿用分叉的撑脚托起；横梁下不占战斗净宽。
    m.box(-1, 10, -1, 1, 12, 1, BRICK)
    for side, u, d in (
        ((0, 6, 6), (1, 7, 7), (2, 6, 6), (3, 7, 7)),
        ((0, 8, 6), (2, 8, 6)),
        ((0, 6, 8), (1, 6, 6), (3, 8, 8)),
    )[v]:
        w = _Bay(m, side)
        w.box(u-1, 1, d-1, u+1, 1, d+1, BRICK)
        w.box(u, 2, d, u, 8, d, BARK)
        w.box(u, 2, d+1, u, 8, d+1, PATINA)
        w.put(u, 3, d, LIT)
        for y in (2, 6):
            for i in (-1, 1):
                w.step(u+i, y, d, 'west' if i == 1 else 'east',
                       'mud_brick', 'top' if y == 6 else 'bottom')
        w.beam(u-1, u+1, 7, d)
        w.box(4, 8, d, u+1, 8, d, HUSK)
        w.box(4, 8, 4, 4, 8, d, HUSK)
        w.put(u, 7, d-1, COPPER, type='top')


def _mould(w, x, d, height):
    # 两片合拢的蜡瓣抱着未着色的矿样母模，留给实例按资格分配蜂系。
    w.box(x-2, 1, d-1, x+2, 1, d+1, BRICK)
    w.box(x-1, 2, d, x+1, height+1, d+1, COMB)
    for sign in (-1, 1):
        for y in span(2, height+2):
            dx = 2 if y < height+2 else 1
            w.put(x+sign*dx, y, d, IVORY)
            w.put(x+sign*dx, y, d-1, GOLD if y != 3 else PATINA)
        w.step(x+sign, 2, d-1, 'east' if sign == 1 else 'west')
    w.put(x, height+2, d, PEARL)
    w.put(x, height+2, d-1, WAX, carving='flower')
    # 迎向通道的凹槽，中央留出一格深的展示位。
    w.put(x, 2, d-1, COPPER, type='bottom')
    for y in span(3, height+1):
        w.put(x, y, d, WAX, carving='diamond')
        for dx in (-1, 1):
            w.put(x+dx, y, d, LIT if y == height+1 else CLEAR)


def _wax_cradle(m, v):
    for side, x, d in (
        ((0, 6, 7), (2, 6, 7)),
        ((0, 6, 5), (0, -6, 5)),
        ((1, 7, 6), (2, 7, 5), (3, 5, 7)),
    )[v]:
        w = _Bay(m, side)
        _mould(w, x, d, 3)
        _cell(w, x, 6, 10, AMBER)
        for i in (-1, 1):
            w.box(x+i*2, 5, d+1, x+i*2, 5, 10, OCHRE)
            w.put(x+i*2, 4, d+1, BRICK)
        for z in span(3, d-2):
            w.put(x, 0, z, WAX, carving='wavy', facing=DIRECTIONS[w.side])
            w.put(x-1, 0, z, PATINA)
            w.put(x+1, 0, z, PATINA)


def _forked_nursery(m, v):
    # 主槽贴墙进入，平分成一对高低不同的琥珀支槽。第二处样本架可由背后绕到。
    for side, x, d in (
        ((0, 6, 5), (2, 7, 6)),
        ((0, 7, 7), (1, 6, 5), (2, 7, 5)),
        ((1, 6, 6), (3, 8, 5)),
    )[v]:
        w = _Bay(m, side)
        _mould(w, x, d, 4)
        w.box(x, 1, 10, x, 2, 10, BRICK)
        if x != 8:
            w.box(x, 1, d+2, x, 2, 9, BRICK)
        w.box(x, 3, d+1, x, 3, 10, CAP)
        w.put(x, 3, 9, LIT)
        for sign in (-1, 1):
            u = x + sign*2
            top = 6 + sign
            w.box(x+sign, 3, 9, u, 3, 9, OCHRE)
            w.box(u, 4, 9, u, top, 9, AMBER)
            w.box(u-1, top, 10, u+1, top+1, 10, COMB)
            w.put(u, top, 9, LIT)
            w.put(u, top+1, 9, WAX, carving='flower')
            w.put(u, top-1, 8, COPPER, type='top')
            w.box(x+sign, 0, 3, x+sign, 0, d-2, PATINA)
        w.put(x, 0, 3, WAX, carving='grate')


def _sun_curing(m, v):
    # 晒场也亮金色，靠成片的浅盘、斜撑和窄天窗与抱矿蜡模区分。
    for side, d, rows in (
        ((0, 4, 3), (2, 5, 2)),
        ((0, 6, 2), (1, 4, 2), (2, 6, 2), (3, 4, 2)),
        ((1, 4, 3), (2, 6, 2), (3, 4, 1)),
    )[v]:
        w = _Bay(m, side)
        for i in range(rows):
            z = d + 2*i
            y = i+1
            for u in (4, 9):
                w.box(u, 1, z, u, y, z+1, BARK)
                w.step(u, y+1, z, 'south', 'dark_oak')
            w.beam(5, 8, y, z)
            w.box(5, y, z+1, 8, y, z+1, CAP)
            w.box(5, y+1, z, 8, y+1, z, 'smooth_red_sandstone_slab', type='bottom')
            w.put(5+i, y+1, z+1, CAP)
            w.put(7, y, z, LIT)
            if i == 0 and side == v:
                w.put(8, y+1, z+1, 'hay_block', axis='xz'[side % 2])
        for u in span(4, 9):
            x, z = _turn(u, d+1, side)
            w.put(u, _vault_height(x, z, 1), d+1, CLEAR)
        w.box(4, 8, d, 9, 8, d, 'smooth_sandstone_slab', type='top')
        for u in (4, 9):
            w.box(u, 8, d, u, 8, 11, HUSK)
        w.put(6, 8, d, PEARL)


def _cage_loft(m, v):
    # 解绑的空笼由上下两个木框、四根细索和一片蜡封底组成。
    for side, x, d, base in (
        ((0, 6, 7, 1), (2, 6, 6, 4)),
        ((0, 7, 7, 3), (1, 5, 6, 1), (2, 7, 5, 2)),
        ((1, 6, 5, 4), (3, 6, 5, 4)),
    )[v]:
        w = _Bay(m, side)
        for y in (base, base+3):
            for sign in (-1, 1):
                w.beam(x-2, x+2, y, d + sign*2)
                w.box(x+sign*2, y, d-1, x+sign*2, y, d+1, BRICK)
            w.put(x, y, d-2, COPPER, type='top' if y == base+3 else 'bottom')
        for dx in (-2, 2):
            for dz in (-2, 2):
                w.box(x+dx, base+1, d+dz, x+dx, base+2, d+dz, 'chain', axis='y')
            w.box(x+dx, base+4, d, x+dx, 8, d, BARK)
            w.box(x+dx, 8, d, x+dx, 8, 11, BRICK)
        w.box(x-1, base, d-1, x+1, base, d+1, WAX, carving='grate')
        w.put(x, base, d, LIT)
        w.beam(x-2, x+2, base+3, d)
        for dz in (-1, 1):
            w.put(x-2, base+1, d+dz, 'dark_oak_slab', type='bottom')
        if base > 1:
            w.box(x-2, 1, d+3, x+2, 1, d+3, 'dark_oak_slab', type='bottom')
            w.put(x-1, 1, d+3, CAP)
            w.put(x, 1, d+3, WAX, carving='chains', facing=DIRECTIONS[side])
            w.put(x+1, 1, d+3, 'waxed_copper_block')


def _royal_floor(m, v):
    # 王台的内圈沉积断带只占两格，外部 h=7..8 留出连续六边形双车道。
    for x in span(-8, 8):
        for z in span(-8, 8):
            h = _hex(x, z)
            if h == 6 and min(abs(x), abs(z)) >= 3:
                slow = (x*z > 0, abs(z) == 4 or x*z < 0, abs(z) != 3)[v]
                m.put(x, 0, z, 'soul_sand' if slow else CAP)
            elif h == 5 and min(abs(x), abs(z)) >= 3:
                m.put(x, 0, z, CAP)
            elif h in (7, 8) and min(abs(x), abs(z)) >= 2:
                m.put(x, 0, z, TRIM if h == 8 else IVORY)
    for x, z in ((7, 0), (-7, 0), (4, 7), (-4, 7), (4, -7), (-4, -7)):
        m.put(x, 0, z, PEARL)


def _lateral_brood(m, v):
    # 交替封蜡与空格，育床脚下有两格深的低看台。
    for index, (side, sign) in enumerate((
        ((0, -1), (0, 1), (2, -1), (2, 1)),
        ((0, -1), (1, -1), (2, -1), (3, -1), (2, 1)),
        ((1, -1), (1, 1), (2, 1)),
    )[v]):
        w = _Bay(m, side)
        x = sign * 7
        _cell(w, x, 6, 10, (AMBER, CAP, None)[(v + index) % 3])
        w.box(x-2, 1, 9, x+2, 1, 10, TRIM)
        w.box(sign*10, 1, 9, sign*10, 1, 10, TRIM)
        w.box(x-1, 2, 10, x+1, 2, 10, GOLD)
        for u in (x-2, x+2):
            w.box(u, 2, 10, u, 4, 10, BARK)
            w.put(u, 3, 9, COPPER, type='top')
        w.put(x, 2, 10, LIT)
        w.step(x, 2, 9, 'south')
        w.box(x, 8, 6, x, 8, 10, COMB)
        w.put(x, 8, 6, PEARL)


def _hatching_crown(m, v):
    # 孵囊自六瓣穹顶垂下，窄端朝地面；低处的半囊都在外沿以外。
    for x, z in ((6, 0), (-6, 0), (3, 6), (-3, 6), (3, -6), (-3, -6)):
        for y, r in ((8, 0), (9, 1), (10, 1), (11, 0)):
            for dx in span(-r, r):
                for dz in span(-r, r):
                    if abs(dx) + abs(dz) <= r:
                        if r == 0:
                            b = PEARL if y == 8 else HUSK
                        elif dx == dz == 0:
                            b = LIT
                        else:
                            b = (AMBER, CAP, GOLD)[(v + (x > 0) + (z < 0)) % 3]
                        m.put(x+dx, y, z+dz, b)
    for side in ((0, 2), (0, 1, 3), (0, 1, 2, 3))[v]:
        w = _Bay(m, side)
        x = 7 if v != 1 else -7
        w.box(x-2, 1, 9, x+2, 1, 10, OCHRE)
        for j in (-2, 2):
            w.box(x+j, 2, 10, x+j, 5, 10, COMB)
            w.step(x+j, 2, 9, 'south')
            w.put(x+j, 6, 10, 'smooth_sandstone_slab', type='bottom')
        w.box(x-1, 2, 9, x+1, 2, 10, CAP)
        w.put(x, 2, 9, PEARL)
        w.put(x-1, 3, 10, WAX, carving='chiseled', facing=DIRECTIONS[side])


def _vacant_throne(m, v):
    # 从任一入口可见悬空王冠的内沿。上圈嵌入顶板，下圈中空。
    for x in span(-6, 6):
        for z in span(-6, 6):
            h = _hex(x, z)
            if h in (4, 5):
                m.box(x, 10, z, x, 11, z, BRICK if h == 5 else COMB)
                m.put(x, 9, z, TRIM if h == 5 else GOLD)
            if h == 5 and (z == 0 or abs(z) == 5 and abs(x) == 3):
                m.put(x, 8, z, LIT)
                m.put(x, 9, z, PATINA)
    # 高背王座与分离的侍座。座面空着，靠背用压花蜡和折翼榫相接。
    for side, sign, height in (
        ((0, 1, 8), (0, -1, 5)),
        ((1, -1, 8), (2, -1, 4), (0, -1, 4)),
        ((2, 1, 8), (3, 1, 6), (0, 1, 5), (1, 1, 4)),
    )[v]:
        w = _Bay(m, side)
        x = 7 * sign
        w.box(x-2, 1, 9, x+2, 1, 10, HUSK)
        w.box(x-1, 2, 9, x+1, 2, 10, TRIM)
        w.box(x-1, 3, 10, x+1, height-1, 10, GOLD)
        for j in (-1, 1):
            w.box(x+2*j, 2, 10, x+2*j, height, 10, PATINA)
            w.box(x+2*j, 2, 9, x+2*j, 3, 9, BRICK)
            w.put(x+2*j, 4, 9, COPPER, type='bottom')
            w.put(x+2*j, height, 10, LIT)
        w.put(x, height, 10, WAX, carving='flower')
        w.put(x, height-1, 10, PEARL)
        if height == 8:
            w.box(x-1, 8, 7, x+1, 8, 9, COMB)
            w.put(x, 8, 7, LIT)


def build(kind, variant):
    if variant not in (0, 1, 2):
        raise ValueError(variant)
    furnish = {
        'pollen_inlet': _pollen_inlet, 'split_comb': _split_comb,
        'pollen_sieve': _pollen_sieve, 'pollination_gallery': _pollination_gallery,
        'spent_vein': _spent_vein, 'high_comb_bridge': _high_comb_bridge,
        'nectar_wash': _nectar_wash, 'root_court': _root_court,
        'throne_undercroft': _throne_undercroft, 'wax_cradle': _wax_cradle,
        'forked_nursery': _forked_nursery, 'sun_curing': _sun_curing,
        'cage_loft': _cage_loft, 'lateral_brood': _lateral_brood,
        'hatching_crown': _hatching_crown, 'vacant_throne': _vacant_throne,
    }[kind]
    m = Model()
    _shell(m, kind, variant)
    if kind in ROOMS['core']:
        _royal_floor(m, variant)
    furnish(m, variant)
    return m


def _royal_pavement(m):
    _deck(m, 24, 17, 'queen_bee')
    # 六条从铜肋向王台收拢的脉络。两圈干燥跑道之间嵌入六瓣浅色翼斑。
    for x in span(-23, 23):
        for z in span(-23, 23):
            a, b = abs(x), abs(z)
            h = _hex(x, z)
            vein = abs(2*a-b) <= 1 or b == 0
            if h > 19 and min(a, b) > 2:
                m.put(x, 0, z, BRICK if h < 23 else HUSK)
            if 5 <= h <= 23 and vein:
                m.put(x, 0, z, PEARL if h in (8, 15, 22) else OCHRE)
            elif 5 <= h <= 14 and min(a, b) > 2:
                m.put(x, 0, z, BRICK if h >= 12 else GOLD)
                # 一对长前翅、短后翅。玩家可从高台辨认王台朝向。
                long_wing = 4 <= a <= 11 and abs(a+b-13) <= 2 and z < 0
                short_wing = 4 <= a <= 8 and abs(a-b-1) <= 1 and z > 0
                if long_wing or short_wing:
                    m.put(x, 0, z, TRIM if (a+b) % 3 else IVORY)
            if h == 10 and (a == 10 or b == 10 and a in (0, 5)):
                m.put(x, 0, z, LIT)
            if h == 18 and (b in (6, 12) or b == 18 and a == 4):
                m.put(x, 0, z, PEARL)
            if h == 4:
                m.put(x, 0, z, HUSK)
            if h == 3 and (a == 3 or b == 3 and a == 2):
                m.put(x, 0, z, LIT)


def _comb_wall(w):
    # 交错的六角薄壁。只在格眼开小窗，保留面积较大的实墙与实心窗框。
    w.box(-24, 1, 24, 24, 29, 24, BRICK)
    w.box(-24, 1, 24, 24, 2, 24, HUSK)
    for row, y in enumerate((5, 12, 19, 26)):
        for u in range(-18 if row % 2 == 0 else -22, 23, 9):
            for dx in span(-4, 4):
                x = u+dx
                if abs(x) > 22:
                    continue
                for dy in span(-4, 4):
                    j = y+dy
                    h = _hex(dy, dx)
                    if not 3 <= j <= 29 or h > 4:
                        continue
                    if h == 4:
                        b = HUSK
                    elif h == 3:
                        b = OCHRE
                    elif h == 2:
                        b = GOLD
                    else:
                        b = CLEAR if (u + row) % 3 else COMB
                    w.put(x, j, 24, b)
    for sign in (-1, 1):
        w.box(sign*23, 1, 24, sign*24, 29, 24, BARK)
        w.box(sign*3, 1, 24, sign*3, 6, 24, PATINA)
        w.put(sign*3, 3, 24, LIT)
    _seal(w, 24, 'queen_bee')
    w.beam(-3, 3, 6, 24)
    w.put(0, 6, 24, WAX, carving='flower')


def _terraces(w):
    # 每个角是一条完整折梯。先沿本墙到低台，在 3×3 角台转弯上邻墙的高台。
    # 高台端头和对面的起步之间断开，朝内三格以外全是蜂王的俯冲区。
    low = 5 if w.side % 2 == 0 else 4
    high = 9 if w.side % 2 == 0 else 10
    previous = 9 - low
    for i in span(1, low):
        x = i+4
        if i > 1:
            w.box(x, 1, 21, x, i-1, 23, BRICK)
        for d in span(21, 23):
            w.step(x, i, d, 'east')
    for x in span(5+low, 23):
        w.box(x, low, 21, x, low, 23, TRIM)
        w.put(x, low, 21, GOLD if x % 5 else LIT)
        w.put(x, low-1, 21, 'mud_brick_slab', type='top')
        if x in (12, 19, 22):
            w.box(x, 1, 22, x, low-1, 23, BARK)
            w.put(x, low-1, 21, PATINA)
            w.put(x, 2, 22, LIT)
        if x in (11, 12, 18, 19):
            w.put(x, low+1, 21, 'cut_sandstone_slab', type='bottom')
    for i in span(1, high-previous):
        x = i-21
        y = i+previous
        w.box(x, y-1, 21, x, y-1, 23, BRICK)
        for d in span(21, 23):
            w.step(x, y, d, 'east')
    end = -5 if w.side in (0, 3) else -8
    for x in span(-20+high-previous, end):
        w.box(x, high, 21, x, high, 23, IVORY)
        w.put(x, high, 21, LIT if x in (-14, end) else COMB)
        w.put(x, high-1, 21, 'smooth_red_sandstone_slab', type='top')
        if x in (-14, -9):
            for d in span(21, 23):
                w.box(x, high-1-(d-21), d, x, high-1, d, HUSK)
            w.put(x, high+1, 21, COPPER, type='bottom')
            w.put(x+1, high+1, 21, 'cut_sandstone_slab', type='bottom')
    w.put(end, high, 22, WAX, carving='flower')


def _queen_relief(w):
    # 正对南北入口：薄翅压在厚实的腹节后。只在翼膜处透光，翼根和翅脉为实物。
    for s in (-1, 1):
        for i, (lo, hi) in enumerate(((16, 18), (16, 19), (16, 20), (16, 21),
                                       (17, 22), (17, 23), (18, 24), (19, 25),
                                       (19, 25), (20, 25), (21, 24), (22, 23)), 3):
            for y in span(lo, hi):
                rim = y in (lo, hi)
                vein = y == 16 + i//2
                if rim or vein:
                    w.box(s*i, y, 22, s*i, y, 23, PATINA if rim else TRIM)
                else:
                    w.put(s*i, y, 23, CLEAR)
                    w.put(s*i, y, 24, LIT if y == hi-1 and i % 4 == 0 else AMBER)
        for i, y in enumerate((16, 15, 15, 14, 14, 14, 15, 15), 3):
            w.box(s*i, y, 22, s*i, y, 23, TRIM)
            w.box(s*i, y+1, 23, s*i, y+2, 23, AMBER)
            w.put(s*i, y+2, 22, HUSK)
        for i in span(0, 3):
            w.box(s*(2+i), 22+i, 22, s*(2+i), 23+i, 23, BARK)
        w.put(s*5, 26, 22, PEARL)
    for y, radius in enumerate((0, 0, 1, 1, 2, 2, 3, 3, 3, 2, 2, 3, 3, 3, 2, 1), 8):
        stripe = y in (10, 13, 16, 17) or y >= 21
        w.box(-radius, y, 22, radius, y, 23, HUSK)
        for i in span(-radius, radius):
            rim = abs(i) == radius
            block = HUSK if stripe or rim else GOLD
            if y in (19, 20) and abs(i) == 2:
                block = PEARL
            if y in (11, 14, 18) and i == 0:
                block = LIT
            w.put(i, y, 22 if rim else 21, block)
    for i in span(-2, 2):
        w.box(i, 23, 22, i, 24 + (i % 2 == 0), 23, OCHRE)
        if i % 2 == 0:
            w.put(i, 25, 22, WAX, carving='diamond')
    w.put(0, 26, 22, LIT)


def _high_nursery(w):
    # 东西墙育幼格为前后两层的剖面，底部与高蜡台之间留出三格多净高。
    for x, y in ((-16, 20), (-8, 24), (0, 19), (8, 24), (16, 20)):
        for dy, width in enumerate((1, 2, 3, 3, 3, 3, 3, 2, 1), -4):
            for dx in span(-width, width):
                rim = abs(dx) == width or abs(dy) == 4
                if rim:
                    w.box(x+dx, y+dy, 22, x+dx, y+dy, 23, TRIM if dy > 0 else COMB)
                elif abs(dx) <= 1 and abs(dy) <= 2:
                    w.put(x+dx, y+dy, 23, CLEAR if dy == 2 else AMBER)
                    w.put(x+dx, y+dy, 24, LIT if (dy == 0 and dx == 0) else CAP)
                else:
                    w.put(x+dx, y+dy, 23, GOLD)
        w.put(x, y-4, 21, WAX, carving='flower')
        w.put(x, y-5, 22, 'smooth_red_sandstone_slab', type='top')
    for x in (-8, 8):
        _cell(w, x, 16, 22, None)


def _royal_vault(m):
    # 大穹顶的最低收口在 |x| 或 |z|=21。正中 41×41 范围只有 y=30 的顶面。
    for x in span(-24, 24):
        for z in span(-24, 24):
            a, b = abs(x), abs(z)
            h = _hex(x, z)
            spoke = b == 0 or abs(2*a-b) <= 1
            if h < 3:
                tile = PEARL if h == 0 else CLEAR
            elif h in (3, 11, 19, 21):
                tile = HUSK
            elif spoke:
                tile = PEARL if h in (6, 12, 18) else PATINA
            elif h == 4 or h == 20:
                tile = COMB
            else:
                tile = GOLD if h < 11 else OCHRE if h < 19 else BRICK
            m.put(x, 30, z, tile)
    for side in range(4):
        w = _Bay(m, side)
        for u in span(-23, 23):
            drop = max(0, abs(u)-17)
            w.box(u, 28-drop, 23, u, 29, 23, HUSK)
            w.box(u, 29-drop, 22, u, 29, 22, GOLD)
            w.put(u, 29-drop, 21, LIT if abs(u) in (4, 15, 20) else TRIM)
        for u in ((0,) if side % 2 else (-12, 12)):
            w.box(u, 7, 24, u, 29, 24, PATINA)
            for d in span(21, 23):
                w.box(u, 25 + (23-d)*2, d, u, 29, d, BARK)
                w.put(u, 24 + (23-d)*2, d, COPPER, type='top')
            w.put(u, 26, 23, LIT)


def arena(boss):
    if boss != 'confluence:queen_bee':
        raise ValueError(boss)
    m = Model()
    _royal_pavement(m)
    for side in range(4):
        w = _Bay(m, side)
        _comb_wall(w)
        _terraces(w)
        if side % 2:
            _high_nursery(w)
        else:
            _queen_relief(w)
    _royal_vault(m)
    return m
