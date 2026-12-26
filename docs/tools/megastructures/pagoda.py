"""潮生院外景。以水上石拱托五重楼，剑庭沿用头两重和整副下架。"""

from math import hypot

from blocks import BEAM, WOOD, Model, span


STRIP = 'integrateddynamics:menril_log_stripped'
BOARD = 'integrateddynamics:menril_slab'
KNEE = 'integrateddynamics:menril_planks_stairs'
RAIL = 'integrateddynamics:menril_fence'
LEAF = 'integrateddynamics:menril_leaves'
INK = 'deepslate_tiles'
TILE = 'deepslate_tile_slab'
JADE = 'dark_prismarine'
LIP = 'dark_prismarine_slab'
STONE = 'stone_bricks'
FRET = 'chiseled_stone_bricks'
PALE = 'polished_diorite'
PLASTER = 'white_concrete'
PAPER = 'white_stained_glass'
GOLD = 'yellow_terracotta'
RUSSET = 'orange_terracotta'
PIN = 'waxed_cut_copper_slab'
LIGHT = 'shroomlight'
SIGNS = (-1, 1)
DIRS = ('south', 'west', 'north', 'east')


class _Face:
    """从南立面作图，正 z 为出檐方向。横材、挑梁和楼梯随立面转动。"""

    def __init__(self, model, x=0, z=0, turn=0):
        self.m, self.x, self.z, self.turn = model, x, z, turn % 4

    def point(self, x, z):
        if self.turn % 2:
            x, z = -z, x
        if self.turn >= 2:
            x, z = -x, -z
        return self.x + x, self.z + z

    def side(self, turn, x=0, z=0):
        return _Face(self.m, *self.point(x, z), self.turn + turn)

    def state(self, props):
        if self.turn % 2 and props.get('axis') in ('x', 'z'):
            props['axis'] = 'z' if props['axis'] == 'x' else 'x'
        if 'facing' in props:
            props['facing'] = DIRS[(DIRS.index(props['facing']) + self.turn) % 4]
        return props

    def put(self, x, y, z, block, **props):
        x, z = self.point(x, z)
        self.m.put(x, y, z, block, **self.state(props))

    def box(self, x, y, z, X, Y, Z, block, **props):
        x, z = self.point(x, z)
        X, Z = self.point(X, Z)
        self.m.box(x, y, z, X, Y, Z, block, **self.state(props))

    def foot(self, x, z):
        x, z = self.point(x, z)
        self.m.foot(x, -1, z, 'polished_deepslate')


def _pendant(b, x, y, z, length=1, lit=True):
    """从实梁底挂下的小灯或风铎，木柄、铎身和铎口分开。"""
    if length:
        b.box(x, y - length, z, x, y - 1, z, RAIL)
    b.put(x, y - length - 1, z, LIGHT if lit else RUSSET)
    b.put(x, y - length - 2, z, TILE if lit else BOARD, type='top')


def _bracket(q, x, z, y, reach):
    """柱头铺作。栌斗托横栱，两次出跳，外挑部分从下方也能见到榫头。"""
    q.put(x, y - 3, z, STRIP, axis='z')
    q.put(x, y - 3, z + 1, KNEE, half='top', facing='north')
    q.box(x - 1, y - 2, z, x + 1, y - 2, z, BEAM, axis='x')
    q.box(x, y - 2, z, x, y - 2, z + 2, STRIP, axis='z')
    q.put(x, y - 2, z + 2, RUSSET)
    q.box(x - 1, y - 1, z + 2, x + 1, y - 1, z + 2, WOOD)
    q.box(x, y - 1, z, x, y - 1, z + reach, BEAM, axis='z')
    for s in SIGNS:
        q.put(x + s, y - 2, z + 1, BOARD, type='top')
        q.put(x + s, y - 1, z + reach - 1, STRIP, axis='x')
    q.put(x, y - 1, z + reach, GOLD)


# 曲线以半格计，第一项为滴水口。由平缓的檐口过渡到陡峭的脊根。
LOW = (1, 2, 2, 3, 4, 5, 7)
MID = (1, 2, 3, 4, 5, 7)
PEAK = (1, 2, 2, 3, 4, 5, 6, 7, 9, 11, 13, 15, 17)


def _roof(b, y, radius, slope, *, small=False, ridge=0):
    """四坡攒尖或带正脊的庑殿。只铺瓦皮和坡度变化处的衬瓦。

    ridge 为东西向正脊的半长。斜脊两侧抬升逐行收窄，翼角不靠堆实方锥。
    """
    lift = (4, 2, 1, 0) if small else (7, 5, 3, 2, 1, 1, 0)
    inner = radius - len(slope) + 1

    def height(a, c):
        d = radius - max(a, c)
        bend = radius - min(a, c)
        h = slope[d] + lift[min(bend, len(lift) - 1)]
        return y + (h - 1) // 2, h % 2

    for x in span(-radius - ridge, radius + ridge):
        for z in span(-radius, radius):
            a, c = max(0, abs(x) - ridge), abs(z)
            r, t = max(a, c), min(a, c)
            if r < inner:
                continue
            top, half = height(r, t)
            # 临近低一格的瓦垄时补衬，避免半砖接成仅角点相触的悬片。
            bottom = top
            if r < radius:
                bottom = min(bottom, height(r + 1, t)[0])
            if t:
                bottom = min(bottom, height(r, t - 1)[0])
            if bottom < top:
                b.box(x, bottom, z, x, top - 1, z, INK)
            hip = r == t
            rib = (abs(x) if c > a else c) % (4 if small else 5) == 0
            if hip:
                b.put(x, top, z, JADE)
                if r == radius - 1 and not small:
                    b.put(x, top + 1, z, JADE)
                else:
                    b.put(x, top + 1, z, LIP if r % 3 else TILE, type='bottom')
            elif r == radius:
                b.put(x, top, z, LIP if half else JADE, **({'type': 'bottom'} if half else {}))
            elif half:
                b.put(x, top, z, 'deepslate_brick_slab' if rib else TILE, type='bottom')
            elif r < radius - 2 and r > t + 1:
                direction = ('north' if z > 0 else 'south') if c > a else (
                    'west' if x > 0 else 'east')
                b.put(x, top, z, 'deepslate_brick_stairs' if rib else 'deepslate_tile_stairs',
                      facing=direction, half='bottom')
            else:
                b.put(x, top, z, 'deepslate_bricks' if rib else INK)
            if rib and r == radius - 1:
                b.put(x, top - 1, z, BOARD, type='top')

    # 仔角梁沿两条折线托住斜脊末端。檐尖反挑一格，铎挂在梁上而非瓦尖上。
    for i, u in enumerate((1, -1, -1, 1)):
        q = b.side(i, u * ridge)
        for r in range(max(inner, radius - len(lift) + 1), radius + 1):
            h = height(r, r)[0] - 1
            k = height(r, r - 1)[0] - 1
            q.box(r, k, r, r, h, r, BEAM, axis='z')
            q.put(r - 1, k, r, STRIP, axis='x')
            q.put(r, k, r - 1, STRIP, axis='z')
        r = radius
        h = height(r, r)[0]
        q.put(r, h, r, JADE)
        q.put(r, h + 1, r, JADE)
        q.put(r + 1, h + 1, r, LIP, type='bottom')
        q.put(r, h + 1, r + 1, JADE)
        q.put(r + 1, h + 1, r + 1, JADE)
        q.put(r + 1, h + 2, r + 1, PIN if not small else TILE, type='bottom')
        _pendant(q, r, h - 1, r, 0 if small else 1, lit=False)


def _bridge_arch(q, a, end, z, y):
    """券脚落在两端桩心，拱下留水面。"""
    for x in span(a, end):
        d = min(x - a, end - x)
        rise = (0, 1, 2, 3, 3, 4)[min(d, 5)]
        h = y - 4 + rise
        q.box(x, h, z, x, y, z, STONE if d % 3 else 'andesite')
        q.put(x, h, z, FRET if x * 2 == end + a else PALE)
        if d and rise < 4:
            q.put(x, h - 1, z, 'stone_brick_stairs', half='top',
                  facing='west' if x * 2 < end + a else 'east')


def _piers(b):
    # 十六根桩分八排成井字。面向四条水巷各开一大两小三道券。
    for i in range(4):
        q = b.side(i)
        for x, z in ((6, 6), (6, 16), (16, 6), (16, 16)):
            q.box(x - 1, 0, z - 1, x + 1, 0, z + 1, 'polished_deepslate')
            q.foot(x, z)
            q.box(x, 1, z, x, 5, z, STONE)
            for j in range(4):
                k = q.side(j, x, z)
                k.put(0, 1, 1, 'mossy_stone_bricks' if j == i else STONE)
                k.put(0, 2, 1, FRET)
                k.put(0, 3, 1, 'stone_brick_slab', type='bottom')
                k.put(0, 5, 1, 'polished_andesite_stairs', half='top', facing='north')
        for a, end in ((-16, -6), (-6, 6), (6, 16)):
            _bridge_arch(q, a, end, 16, 5)
        q.box(-16, 5, 6, 16, 5, 6, BEAM, axis='x')
        q.box(-17, 5, 16, 17, 5, 16, BEAM, axis='x')
        for x in (-16, -6, 6, 16):
            q.box(x, 5, 13, x, 5, 18, STRIP, axis='z')
            q.put(x, 5, 18, FRET)
        q.box(-6, 5, 0, 6, 5, 0, BEAM, axis='x')
    # 中央莲花倒悬在交梁下，从任一拱洞都能看到暖色莲心。
    b.put(0, 4, 0, GOLD)
    b.put(0, 3, 0, LIGHT)
    b.put(0, 2, 0, RUSSET)
    b.put(0, 1, 0, PIN, type='top')
    for i in range(4):
        q = b.side(i)
        q.box(-1, 4, 1, 1, 4, 1, JADE)
        q.put(0, 3, 1, 'pink_stained_glass')
        q.put(0, 4, 2, PAPER)
        q.put(0, 5, 2, STRIP, axis='z')


def _balcony(q, end, z, y, view=False):
    """望柱之间用倒挂的栏板露出一道细缝，端部包角。"""
    for x in range(-end, end):
        if view and abs(x) <= 1:
            q.put(x, y + 1, z, BOARD, type='bottom')
        elif x == -end or x % 5 == 0:
            q.put(x, y + 1, z, WOOD)
            q.put(x, y + 2, z, LIP, type='bottom')
        else:
            q.put(x, y + 1, z, BOARD, type='top')


def _drum(q, r, y, high, moon):
    """内槽白墙。圆牖为双层窗套，另两面是竖棂落地窗。"""
    q.box(-r, y + 1, r, r - 1, high - 1, r, PLASTER)
    q.box(-r, y + 1, r, r - 1, y + 1, r, WOOD)
    q.box(-r, high, r, r - 1, high, r, BEAM, axis='x')
    q.box(-r, y + 1, r, -r, high - 1, r, BEAM, axis='y')
    for s in SIGNS:
        for i in range(4, r, 4):
            q.box(i*s, y + 1, r, i*s, high - 1, r, STRIP, axis='y')
        for i in range(5, r - 1):
            if i % 4 in (1, 2):
                q.box(i*s, y + 3, r, i*s, high - 2, r, PAPER)
                q.put(i*s, y + 2, r, RUSSET if i % 2 else WOOD)
    if moon:
        cy = (high + y + 1) // 2
        for x in span(-3, 3):
            for dy in span(-3, 3):
                d = x*x + dy*dy
                if d <= 6:
                    q.put(x, cy + dy, r, 'light_blue_stained_glass' if dy < 0 else PAPER)
                elif d <= 12:
                    q.put(x, cy + dy, r, JADE)
                    q.put(x, cy + dy, r + 1, STRIP, axis='x' if abs(dy) > abs(x) else 'y')
        for x in span(-2, 2):
            q.put(x, cy - (x in (0, 1)), r + 1, BOARD, type='bottom')
        q.put(-1, cy + 1, r, LIGHT)
    else:
        for x in span(-3, 3):
            if x % 2 == 0:
                q.box(x, y + 1, r, x, high - 1, r, STRIP, axis='y')
                q.put(x, high - 1, r, GOLD)
            else:
                q.box(x, y + 2, r, x, high - 1, r, PAPER)
                q.put(x, y + 2, r, 'orange_stained_glass')
                q.put(x, high - 2, r, 'yellow_stained_glass')
        q.box(-3, y + 1, r + 1, 3, y + 1, r + 1, BOARD, type='bottom')


def _storey(b, level, floor, y, wall, col, radius, slope):
    """由内到外依次为井口、内槽、走马廊、外檐柱、斗栱、瓦当。"""
    deck = col + 2
    bay = (6, 5, 4, 4, 3)[level]
    for i in range(4):
        q = b.side(i)
        for z in span(wall - 2, deck):
            q.box(-z, floor, z, z - 1, floor, z, WOOD)
        q.box(-deck, floor, deck, deck - 1, floor, deck, PALE if not level else STRIP,
              **({'axis': 'x'} if level else {}))
        q.box(-wall, floor, wall, wall - 1, floor, wall, JADE)
        q.box(-deck, floor - 1, deck, deck - 1, floor - 1, deck, BEAM, axis='x')
        q.box(-col, floor - 1, col, col - 1, floor - 1, col, STRIP, axis='x')
        _balcony(q, deck, deck, floor)
        _drum(q, wall, floor, y, (i + level) % 2 == 0)
        for x in (-col, -bay, bay, col):
            q.box(x, floor - 1, col - 4, x, floor - 1, deck, BEAM, axis='z')
            q.put(x, floor + 1, col, FRET)
            q.box(x, floor + 2, col, x, y - 1, col, BEAM, axis='y')
            q.put(x, floor + 2, col, STRIP, axis='y')
            q.put(x, floor + 3, col, RUSSET)
            _bracket(q, x, col, y, radius - col - 1)
        q.box(-col, y - 2, col, col, y - 2, col, BEAM, axis='x')
        q.box(-col - 2, y - 1, col + 2, col + 2, y - 1, col + 2, STRIP, axis='x')
        q.box(-col - 2, y - 1, radius - 1, col + 2, y - 1, radius - 1, WOOD)
        for x in range(-col + 2, col, 2):
            q.box(x, y - 1, wall, x, y - 1, radius - 1, BEAM, axis='z')
        for s in SIGNS:
            _pendant(q, s * (col - 2), y - 1, col + 1, level % 2)
        # 井字抬梁横过中空塔心，承托上一层的退柱。高处能从琉璃牖望见。
        q.box(-col, y, bay, col, y, bay, STRIP, axis='x')
        if level < 4:
            above = (14, 12, 10, 7)[level]
            next_floor = (18, 29, 39, 49)[level]
            q.box(-above, y, above, above, y, above, BEAM, axis='x')
            for x in (-bay, bay, above):
                q.box(x, y + 1, above, x, next_floor - 2, above, BEAM, axis='y')
            q.box(-wall, y + 1, wall, wall, next_floor - 2, wall, WOOD)
    _roof(b, y, radius, slope)


def _upper(b):
    _storey(b, 2, 29, 35, 9, 12, 18, MID)
    _storey(b, 3, 39, 45, 7, 10, 16, LOW)
    _storey(b, 4, 49, 55, 5, 7, 12, PEAK)
    # 顶层藻井向内套合，刹柱穿过攒尖，莲瓣和相轮逐级变小。
    for i in range(4):
        q = b.side(i)
        for j, r in enumerate((5, 4, 3, 2, 1)):
            q.box(-r, 55 + j, r, r, 55 + j, r, BEAM, axis='x')
            q.put(0, 56 + j, r, STRIP, axis='z')
        q.put(0, 63, 2, RUSSET)
        q.put(0, 64, 2, PIN, type='bottom')
        q.box(-1, 63, 1, 1, 63, 1, JADE)
        q.put(0, 64, 1, GOLD)
        q.put(0, 66, 1, LIP, type='bottom')
    b.box(0, 59, 0, 0, 62, 0, BEAM, axis='y')
    _pendant(b, 0, 59, 0, 3)
    for j, tile in enumerate((JADE, RUSSET, GOLD, JADE, RUSSET, GOLD)):
        b.put(0, 63 + j, 0, tile)
    b.put(0, 69, 0, PIN, type='bottom')


def _sword_court(b):
    """听潮剑庭外接件。下挂横梁落在副柱上，翼檐接外墙，顶圈坐在原有藻井上。"""
    for i in range(4):
        q = b.side(i)
        # 四组角桩在头重翼角外侧。两排穿枋承剑庭地板下的石边和井字梁。
        q.foot(22, 22)
        q.box(21, 0, 21, 23, 0, 23, 'polished_deepslate')
        q.box(21, 1, 21, 23, 1, 23, STONE)
        # 15…18 已是通用角梁和实心脊座。
        q.box(22, 2, 22, 22, 14, 22, BEAM, axis='y')
        q.box(22, 19, 22, 22, 29, 22, BEAM, axis='y')
        for j in range(4):
            k = q.side(j, 22, 22)
            k.put(0, 2, 1, FRET)
            k.box(0, 3, 1, 0, 12, 1, STRIP, axis='y')
            k.put(0, 4, 1, RUSSET)
            k.box(0, 19, 1, 0, 27, 1, STRIP, axis='y')
            k.put(0, 26, 1, JADE)
            k.box(0, 28, 1, 0, 28, 2, BEAM, axis='z')
            if j in (0, 3):
                k.box(-1, 29, 2, 1, 29, 2, STRIP, axis='x')
        for r, h in ((22, 29), (24, 30), (14, 29)):
            q.box(-r, h, r, r - 1, h, r, BEAM, axis='x')
        for x in (-22, -14, -5, 5, 14, 22):
            q.box(x, 30, 12, x, 30, 24, STRIP, axis='z')
            q.put(x, 29, 23, WOOD)
        q.box(-24, 30, 3, 24, 30, 3, BEAM, axis='x')
        for x in (-5, 5):
            q.box(x, 26, 5, x, 29, 5, BEAM, axis='y')
        # 伸出剑庭外墙的宽檐。檐下所有构件都在普通房顶之上。
        q.box(-24, 46, 26, 24, 46, 26, STRIP, axis='x')
        q.box(-24, 47, 25, 24, 48, 25, WOOD)
        q.box(-24, 46, 29, 24, 46, 29, BEAM, axis='x')
        for x in range(-24, 25, 4):
            q.box(x, 45, 25, x, 45, 26, BEAM, axis='z')
            q.box(x - 1, 46, 27, x + 1, 46, 27, WOOD)
            q.box(x, 46, 25, x, 46, 29, STRIP, axis='z')
            q.put(x, 46, 29, RUSSET)
            q.put(x, 45, 27, KNEE, half='top', facing='north')
        # 剑庭原顶 y=62、z=5、x=-2…2 是实脊；不遮中心采光井。
        for x in (-2, 2):
            q.put(x, 63, 5, STRIP, axis='y')
            q.box(x, 64, 3, x, 64, 7, BEAM, axis='z')
        q.box(-5, 64, 5, 5, 64, 5, WOOD)
        q.box(-3, 65, 3, 3, 65, 3, STRIP, axis='x')
        q.box(-2, 65, 2, 2, 67, 2, JADE)
        q.put(0, 68, 2, GOLD)
        q.put(0, 69, 2, PIN, type='bottom')
    _roof(b, 47, 30, MID)
    _roof(b, 65, 7, (1, 2, 3, 4, 5, 6), small=True)


def _terrace(b, y, r):
    """方亭四桩。石础、横枋和露台错开一格，留出水隙。"""
    b.box(-r, y, -r, r, y, r, WOOD)
    for i in range(4):
        q = b.side(i)
        c = r - 1
        q.foot(c, c)
        q.box(c, 0, c, c, y - 1, c, STONE)
        q.box(-r, y - 1, c, r, y - 1, c, BEAM, axis='x')
        q.box(-r, y, r, r, y, r, PALE)
        q.put(c, y, c, FRET)
        for z in (c - 1, c + 1):
            q.put(c, 0, z, 'mossy_stone_brick_slab', type='bottom')


def _mirror_spire(b):
    """南汀的小塔，一线开窗贯穿三层，在月门内保留完整轮廓。"""
    _terrace(b, 2, 5)
    for j, (c, floor, y, r) in enumerate(((4, 2, 7, 7), (3, 10, 14, 6), (2, 17, 21, 4))):
        if j:
            b.box(-c, floor, -c, c, floor, c, WOOD)
        for i in range(4):
            q = b.side(i)
            q.box(-c, floor, c, c, floor, c, STRIP, axis='x')
            q.box(c, floor + 1, c, c, y - 1, c, BEAM, axis='y')
            q.put(c, floor + 1, c, FRET if not j else RUSSET)
            q.box(-c - 1, y - 1, c, c + 1, y - 1, c, STRIP, axis='x')
            q.box(c, y - 1, c - 1, c, y - 1, r - 1, BEAM, axis='z')
            q.put(c, y - 2, c + 1, KNEE, half='top', facing='north')
            q.box(1 - c, floor + 1, c - 1, c - 1, y - 1, c - 1, PLASTER)
            q.box(0, floor + 1, c - 1, 0, y - 1, c - 1, PAPER)
            q.put(0, floor + 1, c - 1, JADE)
            for x in SIGNS:
                q.box(x, floor + 1, c - 1, x, y - 1, c - 1, BEAM, axis='y')
            if j < 2:
                q.box(1 - c, floor + 1, c, c - 1, floor + 1, c, BOARD, type='top')
                q.box(c - 1, y, c - 1, c - 1, y + 2, c - 1, STRIP, axis='y')
                q.box(1 - c, y + 2, c - 1, c - 1, y + 2, c - 1, BEAM, axis='x')
        b.put(0, floor + 2, 0, LIGHT)
        b.box(0, floor + 3, 0, 0, y, 0, STRIP, axis='y')
        b.box(-c, y, 0, c, y, 0, BEAM, axis='x')
        _roof(b, y, r, (1, 2, 3, 5) if j < 2 else (1, 2, 3, 5, 7), small=True)
    b.put(0, 25, 0, GOLD)
    b.put(0, 26, 0, RUSSET)
    b.put(0, 27, 0, PIN, type='bottom')


def _water_moon(b):
    """双面月门，门槛与水面之间通透。内细铜线、外粉墙，瓦顶压在两侧抱鼓石上。"""
    for s in SIGNS:
        x = 7*s
        b.foot(x, 0)
        b.box(x - 1, 0, -2, x + 1, 0, 2, 'polished_deepslate')
        b.box(x - 1, 1, -1, x + 1, 3, 1, STONE)
        b.box(x, 4, -1, x, 12, 1, BEAM, axis='y')
        for z in (-2, 2):
            b.put(x, 1, z, FRET)
            b.put(x, 2, z, PALE)
            b.put(x, 3, z, 'polished_diorite_slab', type='bottom')
    for x in span(-8, 8):
        for dy in span(-8, 8):
            r = hypot(x, dy)
            if not 6.45 <= r < 8.95:
                continue
            y = 8 + dy
            b.put(x, y, 0, PLASTER if r < 8 else JADE)
            for s in SIGNS:
                if r <= 7.48:
                    b.put(x, y, s, GOLD if abs(x) == abs(dy) else STRIP,
                          **({} if abs(x) == abs(dy) else {'axis': 'x' if abs(x) < abs(dy) else 'y'}))
                elif abs(dy) < 4 or abs(x) < 4:
                    b.put(x, y, s, PALE)
    # 两朵云托住分叉的滴水檐，圆洞中央无遮挡。
    for s in SIGNS:
        for x, h in enumerate((15, 15, 15, 14, 13, 12, 11, 11, 12)):
            b.box(x*s, h, 0, x*s, 16, 0, PLASTER)
            b.put(x*s, 16, 0, BEAM, axis='x')
            b.box(x*s, 17, -1, x*s, 17, 1, INK)
            b.put(x*s, 18, 0, JADE)
            for z in (-2, 2):
                b.put(x*s, 17, z, TILE, type='bottom')
                if x in (4, 7):
                    b.box(x*s, 16, 0, x*s, 16, z, STRIP, axis='z')
        b.box(7*s, 18, -1, 8*s, 18, 1, JADE)
        b.put(8*s, 19, 0, PIN, type='bottom')
        b.put(9*s, 18, 0, LIP, type='bottom')
        b.put(7*s, 15, 1, FRET)
        b.put(7*s, 15, -1, FRET)
        _pendant(b, 7*s, 16, 2)


def _viewing_hall(b):
    _terrace(b, 3, 5)
    for i in range(4):
        q = b.side(i)
        _balcony(q, 5, 5, 3, view=i == 0)
        q.box(4, 4, 4, 4, 9, 4, BEAM, axis='y')
        q.put(4, 4, 4, FRET)
        q.box(-4, 9, 4, 4, 9, 4, STRIP, axis='x')
        _bracket(q, 4, 4, 10, 2)
        q.box(-4, 10, 2, 4, 10, 2, BEAM, axis='x')
        q.box(-2, 11, 2, 2, 11, 2, WOOD)
        q.put(2, 12, 2, STRIP, axis='y')
        q.put(2, 13, 2, JADE)
        if i:
            q.box(-2, 4, 4, 2, 4, 4, KNEE, facing='south')
            q.box(-3, 8, 4, 3, 8, 4, BOARD, type='top')
    for x in SIGNS:
        b.box(2*x, 9, -4, 2*x, 9, 4, BEAM, axis='z')
        _pendant(b, 2*x, 9, -2)
    for x in span(-2, 2):
        for z in span(-2, 2):
            d = x*x + z*z
            b.put(x, 3, z, JADE if d in (4, 5) else PALE)
    b.put(0, 3, 0, FRET)
    _roof(b, 10, 7, (1, 2, 3, 4, 5, 6, 8, 10), small=True)
    b.put(0, 15, 0, RUSSET)
    b.put(0, 16, 0, PIN, type='bottom')


def _south(b):
    # 观景台中心 (40, 5, 73) 向西看，门面处塔尖投影约 y=12，近水石座约 y=4。
    _mirror_spire(b.side(0, -30, 73))
    _water_moon(b.side(3, 19, 73))
    _viewing_hall(b.side(1, 40, 73))


def _bough(b, points, thick=False):
    """枝干逐段走轴向，树皮顺枝转折，避免斜对角断枝。"""
    for (x, y, z), (X, Y, Z) in zip(points, points[1:]):
        if x != X:
            b.box(x, y, z, X, y, z, BEAM, axis='x')
        if z != Z:
            b.box(X, y, z, X, y, Z, BEAM, axis='z')
        if y != Y:
            b.box(X, y, Z, X, Y, Z, BEAM, axis='y')
        if thick:
            b.box(x - 1, y, z, X - 1, Y, Z, BEAM, axis='y')
            b.box(x, y, z + 1, X, Y, Z + 1, BEAM, axis='y')


def _crown(b, x, y, z, a, c):
    # 风从东来，叶团在枝末铺开，边缘露出低垂小枝，避开完全规则的椭球。
    for dx in span(-a, a):
        for dz in span(-c, c):
            d = (dx / a)**2 + (dz / c)**2
            k = (13*dx + 31*dz + dx*dz + x) % 11
            if d > .88 + k*.028:
                continue
            top = y + int(2.6 - 2*d + k*.08)
            base = y - (d > .5 and k < 3) - (d > .7 and k == 1)
            for h in span(base, top):
                p = b.point(x + dx, z + dz)
                if (p[0], h, p[1]) in b.m.blocks:
                    continue
                leaf = 'azalea_leaves' if h == top and (dx + dz < -2 or k == 0) else LEAF
                b.put(x + dx, h, z + dz, leaf, persistent='true')


def _tree_islet(b):
    # 苔岸从柱础下穿过，低石滩向西伸出；只在主干与岸脊下续桩。
    for x in span(-10, 6):
        for z in span(-7, 7):
            d = min(hypot(x/6.6, z/6.1), hypot((x + 6)/4.4, (z - 2)/3.2))
            rough = (x*x + 7*z + 3*x*z) % 9
            if d > .94 + rough*.019:
                continue
            h = int(3.6 - 3.3*d + .09*rough)
            b.box(x, 0, z, x, h, z, 'andesite' if rough % 3 else 'tuff')
            b.put(x, h, z, 'moss_block' if d < .79 else 'mossy_cobblestone')
    for x, z in ((0, 0), (-7, 2), (3, -3)):
        b.foot(x, z)
    for x in (-6, -4, 4, 6):
        b.box(x, 3, -6, x, 3, 6, BEAM, axis='z')
    for z in (-5, 0, 5):
        b.box(-6, 3, z, 6, 3, z, BEAM, axis='x')
    for i in range(4):
        q = b.side(i)
        q.foot(5, 5)
        q.box(5, 0, 5, 5, 3, 5, STONE)
        q.box(-6, 4, 3, 6, 4, 6, WOOD)
        q.box(-6, 4, 6, 6, 4, 6, STRIP, axis='x')
        q.box(-3, 4, 3, 3, 4, 3, 'polished_andesite')
        if i != 3:
            _balcony(q, 6, 6, 4)
        q.box(5, 5, 5, 5, 9, 5, BEAM, axis='y')
        q.put(5, 5, 5, FRET)
        q.box(-5, 9, 5, 5, 9, 5, STRIP, axis='x')
        q.box(-4, 10, 4, 4, 11, 4, WOOD)
        q.box(-4, 13, 4, 4, 13, 4, LIP, type='bottom')
        for x in (-5, 5):
            _bracket(q, x, 5, 10, 2)
        if i % 2 == 0:
            _pendant(q, 0, 9, 5)
    _roof(b, 10, 7, (1, 2, 3, 5), small=True)
    # 老树穿出天井；离屋面两格才分杈，东长枝压低，西侧枝露骨。
    _bough(b, [(0, 2, 0), (0, 7, 0), (1, 10, -1), (1, 15, -1),
               (0, 18, -1), (-2, 21, 0), (-2, 24, 0)], True)
    for i in range(4):
        _bough(b.side(i), [(0, 6, 0), (1, 4, 1), (1, 3, 2), (2, 2, 2)])
    for path in (
        [(1, 15, -1), (4, 16, 0), (7, 17, 1), (10, 18, 1), (13, 20, 2)],
        [(4, 16, 0), (5, 17, -2), (7, 19, -4)],
        [(0, 17, -1), (-3, 18, 1), (-6, 17, 2), (-8, 19, 3)],
        [(-3, 18, 1), (-4, 20, 4), (-3, 21, 5)],
        [(-2, 20, 0), (-6, 21, -1), (-9, 23, -3)],
        [(-2, 21, 0), (2, 23, -2), (5, 24, -3)],
        [(-2, 23, 0), (0, 26, 1), (-2, 28, 1)],
        [(0, 26, 1), (4, 27, 2)],
    ):
        _bough(b, path)
    for clump in ((11, 19, 2, 6, 4), (7, 18, -4, 4, 3), (-8, 18, 3, 5, 4),
                  (-3, 21, 5, 5, 3), (-8, 22, -3, 6, 4), (4, 23, -3, 6, 4),
                  (-3, 27, 1, 6, 5), (4, 26, 2, 4, 3)):
        _crown(b, *clump)


def _humpback(b):
    # 中跨抬高三格。石券贴两边，水面中路和桥上中路均可通行。
    for s in SIGNS:
        z = 2*s
        _bridge_arch(b, -9, 9, z, 6)
        for x in (-9, 9):
            b.foot(x, z)
            b.box(x, 0, z, x, 4, z, 'polished_deepslate')
            b.put(x, 2, z, FRET)
        for x in span(-9, 9):
            h = min(7, 13 - abs(x))
            b.put(x, h, z, PALE)
            if x % 3 == 0:
                b.put(x, h + 1, z, FRET)
                b.put(x, h + 2, z, TILE, type='bottom')
            else:
                b.put(x, h + 1, z, 'polished_diorite_slab', type='top')
    for x in span(-9, 9):
        h = min(7, 13 - abs(x))
        b.box(x, h - 1, -1, x, h - 1, 1, STONE)
        if 6 <= abs(x) <= 8:
            b.box(x, h, -1, x, h, 1, 'polished_andesite_stairs',
                  facing='west' if x > 0 else 'east')
        else:
            b.box(x, h, -1, x, h, 1, 'polished_andesite' if x else FRET)
    for x in (-5, 5):
        for z in (-2, 2):
            b.put(x, 8, z, STONE)
            b.put(x, 9, z, LIGHT)
            b.put(x, 10, z, LIP, type='bottom')


def _covered_walk(b, start, end, posts):
    b.box(start, 4, -2, end, 4, 2, WOOD)
    for s in SIGNS:
        z = 2*s
        b.box(start, 3, z, end, 3, z, BEAM, axis='x')
        b.box(start, 5, z, end, 5, z, BOARD, type='top')
        b.box(start, 8, z, end, 8, z, STRIP, axis='x')
        b.box(start, 9, z, end, 9, z, INK)
        b.box(start, 9, 3*s, end, 9, 3*s, LIP, type='bottom')
        b.box(start, 9, s, end, 9, s, 'deepslate_tile_stairs',
              facing='north' if s > 0 else 'south')
        for x in posts:
            b.foot(x, z)
            b.box(x, 0, z, x, 2, z, STONE)
            b.box(x, 5, z, x, 7, z, BEAM, axis='y')
            b.put(x, 5, z, FRET)
            b.put(x, 8, 3*s, KNEE, facing='north' if s > 0 else 'south', half='top')
    b.box(start, 9, 0, end, 9, 0, INK)
    b.box(start, 10, 0, end, 10, 0, JADE)
    for x in posts:
        b.box(x, 3, -2, x, 3, 2, BEAM, axis='z')
        b.box(x, 8, -2, x, 8, 2, BEAM, axis='z')
    for s in SIGNS:
        _pendant(b, (start + end)//2, 8, s*2, 0)


def _long_hall(b):
    """北廊东端，长脊鸱吻与垂下的浪纹帷幕。西侧通向拱桥。"""
    b.box(-9, 4, -5, 9, 4, 5, WOOD)
    for s in SIGNS:
        q = b.side(0 if s > 0 else 2)
        q.box(-9, 3, 4, 9, 3, 4, BEAM, axis='x')
        q.box(-9, 4, 5, 9, 4, 5, PALE)
        _balcony(q, 9, 5, 4)
        q.box(-8, 9, 4, 8, 9, 4, STRIP, axis='x')
        q.box(-9, 10, 6, 9, 10, 6, BEAM, axis='x')
        q.box(-8, 11, 3, 8, 11, 3, BEAM, axis='x')
        for x in (-8, -3, 3, 8):
            q.foot(x, 4)
            q.box(x, 0, 4, x, 2, 4, STONE)
            q.put(x, 2, 4, FRET)
            q.box(x, 5, 4, x, 10, 4, BEAM, axis='y')
            q.put(x, 5, 4, FRET)
            _bracket(q, x, 4, 11, 2)
            q.box(x, 3, -5, x, 3, 5, STRIP, axis='z')
            q.box(x, 10, -4, x, 10, 4, STRIP, axis='z')
        for x in (-6, 6):
            _pendant(q, x, 9, 4)
        # 卷帘错开露出两头坐凳，南北两幅的浪峰方向相反。
        for x, length in enumerate((1, 2, 3, 3, 2, 1, 2, 2, 1, 1, 2, 3, 2), -6):
            q.box(x, 10 - length, 3, x, 9, 3, 'white_wool')
            q.put(x, 9 - length, 3, 'cyan_terracotta' if length == 3 else 'light_blue_wool')
            q.put(x, 8 - length, 3, BOARD, type='top')
        q.box(-6, 10, 3, 6, 10, 3, BEAM, axis='x')
        q.box(-6, 5, 2, 6, 5, 2, KNEE, facing='south')
        q.box(8, 9, -4, 8, 9, 4, STRIP, axis='z')
        q.box(6, 10, -3, 6, 10, 3, BEAM, axis='z')
        q.box(4, 11, -2, 4, 14, -2, STRIP, axis='y')
        q.box(-4, 14, -2, 4, 14, -2, BEAM, axis='x')
        q.box(4, 14, -2, 4, 14, 2, BEAM, axis='z')
        q.box(4, 15, -2, 4, 15, 2, WOOD)
    b.box(9, 5, -4, 9, 5, 4, BOARD, type='top')
    b.box(-4, 4, 0, 8, 4, 0, STRIP, axis='x')
    b.box(-1, 5, 0, 1, 5, 0, BOARD, type='top')
    b.box(6, 5, -2, 6, 8, 2, PLASTER)
    for z, y in enumerate((6, 7, 7, 6, 6), -2):
        b.put(6, y, z, JADE)
        b.put(6, y + 1, z, PAPER)
    _roof(b, 11, 7, (1, 2, 3, 4, 5, 6, 8, 10), small=True, ridge=4)
    b.box(-5, 16, 0, 5, 16, 0, JADE)
    for s in SIGNS:
        b.box(4*s, 17, 0, 5*s, 17, 0, INK)
        b.put(5*s, 18, 0, JADE)
        b.put(6*s, 18, 0, LIP, type='bottom')
        b.put(5*s, 19, 0, PIN, type='bottom')


def _north(b):
    _tree_islet(b.side(0, -28))
    _covered_walk(b, -21, -10, (-18, -12))
    _humpback(b)
    _covered_walk(b, 10, 19, (12, 17))
    _long_hall(b.side(0, 29))


def build():
    """只返回局部坐标的稀疏外景，拼图、落桩和切片均交给装配器。"""
    always, normal, challenge = Model(), Model(), Model()
    b = _Face(always)
    _piers(b)
    _storey(b, 0, 6, 14, 13, 16, 23, LOW)
    _storey(b, 1, 18, 25, 11, 14, 20, MID)
    _south(b)
    _north(b.side(0, 0, -73))
    _upper(_Face(normal))
    _sword_court(_Face(challenge))
    return {'always': always, 'normal': normal, 'challenge': challenge}
