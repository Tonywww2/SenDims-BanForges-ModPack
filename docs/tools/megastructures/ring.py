"""土星环 · 双环停堆站。只造密封舱段，端口、事件和外部桁架归拼图装配器。"""

from functools import lru_cache
from math import hypot

from blocks import Model, span, STEEL, RUST, PIPE, SEA, LAMP


ROOMS = {
    'entry': ('return_intake', 'radiator_root'),
    'hall': ('ice_vault', 'sling_store', 'axis_elbow', 'catch_bridge', 'watch_bay'),
    'fight': ('turbine_crown', 'turbine_belly', 'hot_truss'),
    'switch': ('cold_bleed', 'hot_bleed'),
    'side': ('soul_recovery', 'pattern_loft'),
    'core': ('axis_span', 'wing_hoist', 'cold_lock'),
}

LABELS = {
    'return_intake': '冷凝回水口', 'radiator_root': '散热翅根部',
    'ice_vault': '停供冰库', 'sling_store': '吊具库', 'axis_elbow': '穿轴转角舱',
    'catch_bridge': '冷端接人桥', 'watch_bay': '环背值守台',
    'turbine_crown': '涡轮顶检修坪', 'turbine_belly': '横置涡轮腹舱', 'hot_truss': '热端双层环梁',
    'cold_bleed': '冷端卸压支路', 'hot_bleed': '热端卸压支路',
    'soul_recovery': '耀魂副产物工艺间', 'pattern_loft': '外环工艺图样间',
    'axis_span': '环心栈桥', 'wing_hoist': '外翼吊装台', 'cold_lock': '冷端船闸',
}

# 冷侧用白色保温层与两道水蓝箍，热侧用锈壳、橙箍和露出的黑衬。
WHITE = 'white_concrete'
SKIN = 'light_gray_concrete'
DECK = 'smooth_stone'
GREY = 'cyan_terracotta'
RIB = 'polished_deepslate'
DARK = 'gray_concrete'
VOID = 'black_concrete'
BOLT = 'chiseled_deepslate'
YELLOW = 'yellow_concrete'
HEAT = 'orange_concrete'
BLUE = 'light_blue_concrete'
TEAL = 'cyan_concrete'
PANE = 'light_blue_stained_glass'
SMOKE = 'gray_stained_glass'
FROST = 'packed_ice'
MARKED = 'ad_astra:marked_iron_pillar'
SLAB = 'smooth_stone_slab'
LIP = 'polished_deepslate_slab'
COPPER = 'waxed_cut_copper'
SIGNS = (-1, 1)
COLD = {'return_intake', 'ice_vault', 'catch_bridge', 'cold_bleed', 'cold_lock'}
HOT = {'radiator_root', 'hot_truss', 'hot_bleed', 'wing_hoist', 'sling_store'}


class _Bay:
    """局部 x 沿墙，z 向舷外。把成套构件装到不同象限，连同柱轴和梯面一起变换。"""

    def __init__(self, model, sx=1, sz=1, swap=False):
        self.m, self.sx, self.sz, self.swap = model, sx, sz, swap

    def pos(self, x, y, z):
        x, z = x * self.sx, z * self.sz
        return (z, y, x) if self.swap else (x, y, z)

    def put(self, x, y, z, b, **state):
        self.m.put(*self.pos(x, y, z), b, **state)

    def box(self, x, y, z, X, Y, Z, b, **state):
        self.m.box(*self.pos(x, y, z), *self.pos(X, Y, Z), b, **state)

    def rod(self, x, y, z, X, Y, Z, b=PIPE):
        a, c = self.pos(x, y, z), self.pos(X, Y, Z)
        axis = 'x' if a[0] != c[0] else 'z' if a[2] != c[2] else 'y'
        self.m.box(*a, *c, b, axis=axis)

    def steps(self, x, X, z, height, base=0):
        """沿 +z 登上一侧的检修台。首级贴地，末级与台面齐平。"""
        facing = ('east' if self.sz > 0 else 'west') if self.swap else (
            'south' if self.sz > 0 else 'north')
        for k in range(height):
            if k:
                self.box(x, base+1, z+k, X, base+k, z+k, RIB)
            self.box(x, base+k+1, z+k, X, base+k+1, z+k,
                     'polished_andesite_stairs', facing=facing, half='bottom')

    def ladder(self, x, z, h):
        facing = ('west' if self.sz > 0 else 'east') if self.swap else (
            'north' if self.sz > 0 else 'south')
        self.box(x, 1, z+1, x, h, z+1, STEEL)
        self.box(x, 1, z, x, h, z, 'ladder', facing=facing)


def _bays(m, swap=False):
    # 顺着圆周，0、2 和 1、3 各自相对。
    return [_Bay(m, a, b, swap) for a, b in ((1, 1), (-1, 1), (-1, -1), (1, -1))]


@lru_cache(None)
def _rim(radius):
    """栅格圆周。收集圆穿过的格子，补齐 45 度斜接处的共面支撑。"""
    return tuple((x, z) for x in span(-radius, radius) for z in span(-radius, radius)
                 if hypot(max(abs(x)-.5, 0), max(abs(z)-.5, 0)) <= radius
                 <= hypot(abs(x)+.5, abs(z)+.5))


def _hoop(m, r, y, block):
    for x, z in _rim(r):
        m.put(x, y, z, block)


def _cold(kind, x, z):
    return kind in COLD or (kind not in HOT and (x < 0 or (x == 0 and z < 0)))


def _shutter(kind, a, y, paint):
    """未连通的端口是一层齐墙的封板。所有压痕都在这 25 个实心格内。"""
    if kind in ROOMS['core'] or kind == 'axis_elbow':
        # 拆芯区的圆形密封垫。
        d = a + abs(y-3)
        return (BOLT, STEEL, RIB, paint, DARK)[d]
    if kind in HOT or kind == 'turbine_belly':
        # 垂直落闸，热侧下缘可见烧黑的密封条。
        return (DARK, RUST if a == 2 else STEEL, GREY, STEEL, RIB)[y-1]
    if kind in COLD:
        return RIB if not a else BLUE if y == 3 else WHITE if a == 1 else STEEL
    if not a:
        return BOLT if y == 3 else DARK
    return STEEL if y in (2, 4) else SKIN


def _shoulder(q, kind, paint, lamp):
    """窗框后的承压肋。战区两侧从八格高处起拱，不挤占战斗通道。"""
    combat = kind in ROOMS['fight'] or kind in ROOMS['core']
    if kind in ('axis_elbow', 'axis_span', 'turbine_crown'):
        for x, dy in _rim(2):
            if combat and dy < 0:
                continue
            q.put(x, 8+dy, 10, STEEL if x*dy else paint)
        for x in (-3, 3):
            q.box(x, 8 if combat else 5, 10, x, 10, 10, RIB)
            q.put(x, 8, 10, lamp)
    elif kind in ('watch_bay', 'pattern_loft', 'soul_recovery'):
        # 内衬做成浅斗篷状，两侧灯座都包进拱肩。
        trim = {'watch_bay': 'red_terracotta', 'pattern_loft': 'blue_terracotta',
                'soul_recovery': 'purple_terracotta'}[kind]
        q.box(-3, 7, 10, 3, 7, 10, trim)
        q.box(-2, 7, 9, 2, 7, 9, SLAB, type='top')
        for x in (-3, 3):
            q.box(x, 1, 10, x, 6, 10, trim)
            q.put(x, 4, 10, LAMP)
            q.put(x, 6, 9, STEEL)
            q.put(x, 7, 9, trim)
    elif kind == 'catch_bridge':
        q.rod(-2, 7, 9, 2, 7, 9, MARKED)
        q.box(-2, 7, 10, 2, 7, 10, TEAL)
    else:
        low = 8 if combat else 6
        q.box(-3, low, 10, 3, low, 10, STEEL if paint == BLUE else RIB)
        q.put(0, low, 10, lamp)
        for s in SIGNS:
            q.put(2*s, low, 10, paint)
            q.put(3*s, low, 9, BOLT)
            if not combat:
                q.rod(3*s, 1, 10, 3*s, 5, 10)
                q.put(3*s, 4, 10, STEEL)
                q.put(3*s, 2, 10, paint)


def _shell(m, kind, v):
    """四扇可切去的盲板。檐下为舷窗，盲板上方另有圆形轴窗。"""
    core = kind in ROOMS['core']
    fight = kind in ROOMS['fight']
    walking = {
        'hot_truss': RIB, 'turbine_belly': GREY, 'wing_hoist': GREY,
        'ice_vault': WHITE, 'cold_lock': WHITE, 'radiator_root': GREY,
        'watch_bay': 'white_terracotta', 'axis_span': STEEL, 'soul_recovery': RIB,
        'sling_store': STEEL, 'hot_bleed': DARK,
    }.get(kind, DECK)
    for x in span(-11, 11):
        for z in span(-11, 11):
            a, b = sorted((abs(x), abs(z)))
            if a+b > 20:
                continue
            wall = b == 11 or a+b == 20
            cold = _cold(kind, x, z)
            paint, lamp = (BLUE, SEA) if cold else (HEAT, LAMP)
            # 龙骨、压条与焊缝。走道用浅色板和暗槽勾边，交会处不画方向。
            if wall or a in (3, 8) or b in (3, 8):
                m.put(x, -1, z, RIB if a != 3 else STEEL)
            floor = DARK if wall else walking if a <= 1 else GREY if a == 2 else SKIN
            if a >= 3:
                floor = STEEL if a == 3 or b == 8 else GREY if b >= 9 else SKIN
            if a == 2 and b in (4, 5, 9):
                floor = lamp if b == 9 else paint
            if a == 3 and b in (3, 8, 10):
                floor = BOLT
            if a < 3 and b == 11:
                floor = RIB
            m.put(x, 0, z, floor)

            # 检修天窗向上起一格，内圈通透，外圈是连续法兰。
            d = hypot(x, z)
            crown = d if core else (abs(x) if fight else (abs(z), d, abs(x))[v])
            aperture = 6 if core else 4
            rise = crown < aperture
            if rise:
                roof = PANE if cold else SMOKE
                if a == 0 or (not core and b % 5 == 0):
                    roof = STEEL
                elif (not core and a > 1) or d > 4:
                    roof = SKIN
                m.put(x, 12, z, roof)
                if crown >= aperture-1:
                    m.put(x, 11, z, STEEL)
            else:
                roof = STEEL if crown < aperture+1 or a in (3, 8) else GREY
                if b >= 10 or a+b >= 18:
                    roof = RIB if b == 11 or a+b == 20 else STEEL
                m.put(x, 11, z, roof)

            if not wall:
                continue
            # 倒角装甲和窗框，顶部压入天窗端部。整块盲板无立柱、拉杆或装饰。
            for y in span(1, 10):
                block = SKIN if cold else GREY
                if y in (1, 6, 10):
                    block = RIB
                if a <= 2 and y <= 5:
                    block = _shutter(kind, a, y, paint)
                elif a == 3 or a >= 8:
                    block = STEEL if a == 3 else RIB
                    if y in (2, 7):
                        block = paint if a != 3 else YELLOW
                    if y == 4 and a == 3:
                        block = lamp
                    if a >= 9 and y in (3, 4, 5, 8, 9):
                        block = DARK if a == 10 else STEEL
                elif a < 3:
                    r = hypot(a, y-8)
                    block = ('glass' if r < 1.8 else paint if r < 2.5 else DARK)
                elif kind == 'watch_bay' and 2 <= y <= 8:
                    block = 'glass' if y < 6 else SMOKE
                elif kind in ('hot_truss', 'radiator_root', 'turbine_belly') and y >= 6:
                    block = RUST if y == 6 else SMOKE if y % 2 else DARK
                elif kind == 'soul_recovery' and 7 <= y <= 9:
                    block = 'purple_stained_glass' if a in (5, 6) else RIB
                elif (3 <= y <= (5 if v != 1 else 4)) or (7 <= y <= 9 and a != 6):
                    block = PANE if cold else SMOKE
                elif y == 2 or y == 6:
                    block = STEEL
                elif y == 10:
                    block = paint
                m.put(x, y, z, block)
            if rise:
                m.put(x, 11, z, STEEL)

    # 拱肩在窗外缘，两个端面互相咬合。高处的短梁托住不同形状的顶盖。
    for q in _bays(m):
        if kind != 'catch_bridge':
            q.box(9, 1, 9, 9, 10, 9, STEEL)
            q.put(9, 5, 9, BOLT)
        for k in range(2 if kind == 'catch_bridge' else 0, 3):
            q.box(9-k, 8+k, 9-k, 9, 8+k, 9, RIB)
            q.put(9-k, 8+k, 9-k, STEEL if k != 2 else SEA)
    for flip in (False, True):
        for s in SIGNS:
            q = _Bay(m, 1, s, flip)
            cold = _cold(kind, s if flip else 0, 0 if flip else s)
            _shoulder(q, kind, BLUE if cold else HEAT, SEA if cold else LAMP)
            q.rod(-3, 10, 9, 3, 10, 9)
            for end in SIGNS:
                x = (2 if kind == 'catch_bridge' else 3)*end
                q.box(x, 9, 9, x, 10, 10, STEEL)
                q.put(x, 8, 9, BOLT)
                q.put(x, 9, 10, YELLOW)


def _sled(q, x, z, length, load):
    """拆下的材料锁在拖板上。龙骨可见，取走中间材料后仍有两只鞍座。"""
    q.box(x, 1, z, x+length-1, 1, z+1, RIB)
    q.rod(x, 2, z, x+length-1, 2, z)
    for dx in (x, x+length-1):
        q.put(dx, 2, z, YELLOW)
        q.put(dx, 2, z+1, STEEL)
        q.put(dx, 3, z, LIP, type='bottom')
    q.put(x+1, 2, z+1, load)


def _mouth(q, x, y, front, back, cold, radius=2):
    """开口朝舱内的废管，从盲端到切口依次是衬层、保温层、法兰和残余箍圈。"""
    paint, skin = (BLUE, WHITE) if cold else (HEAT, RUST)
    for i in span(-radius, radius):
        for j in span(-radius, radius):
            if hypot(i, j) > radius+.35:
                continue
            q.put(x+i, y+j, back, VOID)
            if hypot(i, j) < radius-.65:
                continue
            q.box(x+i, y+j, front, x+i, y+j, back, skin)
            q.put(x+i, y+j, back-1, paint)
            q.put(x+i, y+j, front, BOLT if not i or not j else STEEL)
    q.put(x, y-radius+1, back, PANE if cold else RUST)
    q.put(x, y+radius, front+1, SEA if cold else LAMP)


def _return_intake(m, v):
    # 交错伸出的四段回水喇叭口，部分保温壳已剥掉，留下通到窗根的副道。
    for s in SIGNS:
        m.box(-6, 9, s*9, 6, 9, s*9, WHITE)
        m.box(3*s, 8, -9, 3*s, 9, 9, WHITE)
        for z in (-8, -4, 0, 4, 8):
            m.box(3*s, 8, z, 3*s, 9, z, BLUE)
            m.put(3*s, 7, z, SEA if z == 0 else BOLT)
    for i, q in enumerate(_bays(m)):
        reach = ((3, 7, 5, 7), (6, 4, 7, 4), (7, 7, 3, 4))[v][i]
        y = 4 if i in ((2,), (0, 1), (1, 3))[v] else 3
        _mouth(q, 6, y, reach, 10, True)
        for z in {reach+1, 9}:
            q.box(4, 1, z, 8, y-2, z, RIB)
            for x in (4, 8):
                q.put(x, y-1, z, TEAL)
                q.put(x, 1, z, BOLT)
        q.rod(6, y+3, 9, 6, 10, 9)
        q.box(6, y+4, 9, 6, y+5, 9, BLUE)
        q.put(6, 0, 10, SEA)
        q.box(5, 0, 2, 7, 0, reach, TEAL)
        for z in span(2, reach):
            q.put(6, 0, z, SEA if z == 2 else PANE)
            q.put(6, -1, z, WHITE)
        if i == v:
            q.put(6, y-1, reach, FROST)
            q.put(7, y-1, reach, WHITE)
        if reach == 7:
            _sled(q, 4, 3, 4, FROST)
        else:
            q.box(9, 1, 4, 9, 1, 8, SLAB, type='bottom')


def _radiator_root(m, v):
    # 梳齿用上下两根母管夹持。短缺的片组从下缘裂开，残片留在下方托架。
    for x in range(-6, 7, 2):
        m.box(x, 10, -9, x, 10, 9, RIB)
        for z in (-7, 0, 7):
            m.put(x, 9, z, HEAT if z else RUST)
    m.box(0, 9, -10, 0, 9, 10, DARK)
    for z in (-8, -4, 0, 4, 8):
        m.put(0, 9, z, LAMP)
    for i, q in enumerate(_bays(m)):
        length = ((6, 4, 6, 3), (5, 6, 3, 5), (3, 4, 5, 6))[v][i]
        q.rod(4, 1, 9, 8, 1, 9)
        q.rod(4, 9, 9, 8, 9, 9)
        q.rod(8, 1, 9, 8, 9, 9, MARKED)
        q.box(8, 8, 9, 8, 8, 11, RUST)
        for k, x in enumerate((4, 6, 8)):
            start = 10 - length + k
            tear = (i+k+v) % 4 == 0
            q.box(x, 8, start, x, 8, 9, STEEL)
            q.put(x, 8, start, HEAT)
            for z in span(start, 9):
                lo = 2 + max(0, start+3-z) if tear else 2
                q.box(x, lo, z, x, 7, z, DARK if z % 2 else GREY)
                q.put(x, lo, z, RUST if tear else RIB)
                if z == start:
                    q.box(x, lo+1, z, x, 7, z, STEEL)
                    q.put(x, lo, z, LAMP if not tear else BOLT)
            q.box(x, 1, start, x, 1, 8, LIP, type='bottom')
        if length <= 4:
            _sled(q, 4, 3, 5, COPPER)
        else:
            q.box(3, 0, 4, 3, 0, 8, VOID)
            for z in (4, 6, 8):
                q.put(3, 0, z, YELLOW)


def _ice_vault(m, v):
    # 冷藏位有空框、封冻的一排和刚起吊的一排。小块残冰放在托盘边沿。
    for z in (-7, 0, 7):
        for x in span(-9, 9):
            base = 10 if abs(x) < 3 else 9
            m.box(x, base, z, x, 11, z, WHITE)
            if (x+v+z) % 3 == 0:
                m.box(x, base-1-(x+v) % 2, z, x, base-1, z, PANE)
            elif x in (-2, 2):
                m.put(x, base, z, SEA)
    for i, q in enumerate(_bays(m)):
        lift = ((0, 4, None, 0), (None, 0, 3, 4), (5, None, 0, None))[v][i]
        z = (5, 6, 4)[(i+v) % 3]
        q.put(2, 0, 4, SEA)
        for x in (4, 8):
            q.rod(x, 1, z, x, 9, z)
            q.rod(x, 9, z, x, 9, 10)
            q.put(x, 2, z, TEAL)
            q.put(x, 8, z, SEA)
            q.box(x, 1, z, x, 1, 9, RIB)
        q.box(4, 10, z, 8, 10, z, STEEL)
        q.box(5, 1, 9, 7, 6, 9, WHITE)
        q.box(5, 3, 9, 7, 4, 9, TEAL)
        q.put(6, 3, 9, SEA)
        if lift is None:
            q.box(5, 1, 8, 7, 1, 8, SLAB, type='bottom')
            q.put(5, 2, 9, FROST)
            continue
        base = 1+lift
        q.box(5, base, z, 7, base, z+1, STEEL)
        q.box(5, base+1, z, 7, base+2, z+1, 'snow_block')
        q.box(5, base+2, z, 7, base+2, z, PANE)
        q.put(6, base+1, z, FROST)
        q.put(5, base+2, z+1, FROST)
        q.box(5, base+3, z, 7, base+3, z, BLUE)
        for x in (5, 7):
            if base+4 < 10:
                q.rod(x, base+4, z, x, 9, z, 'chain')
            q.put(x, base, z, BOLT)
        if z == 6 and not lift:
            _sled(q, 4, 3, 4, FROST)


def _claw(q, x, z, low, high, width=2):
    """双颚张开，最低处为向内折回的吊齿。上方横梁由调用处提供。"""
    for s in SIGNS:
        hook = x+s*width
        if high > low+3:
            q.rod(hook, low+3, z, hook, high-1, z, 'chain')
        q.box(hook, low, z, hook, low+2, z, STEEL)
        q.put(hook, low+2, z, YELLOW)
        q.put(hook, low+1, z, BOLT)
        q.put(hook-s, low, z, LIP, type='top')
    q.rod(x-width+1, low+2, z, x+width-1, low+2, z)
    q.put(x, low+2, z, LAMP)


def _sling_store(m, v):
    # 正在收库的一副空吊具停在横移梁上，最低齿高于门洞。
    z_stop = (-2, 3, 0)[v]
    m.box(-9, 9, z_stop, 9, 9, z_stop, RIB)
    for x in (-8, -4, 4, 8):
        m.put(x, 9, z_stop, YELLOW)
        m.put(x, 10, z_stop, STEEL)
    _claw(_Bay(m), 0, z_stop, 6, 9, 3)
    for i, q in enumerate(_bays(m)):
        low = ((2, 5, 1, 6), (6, 3, 4, 2), (4, 1, 5, 3))[v][i]
        z = (4, 7, 5)[(i+v) % 3]
        for x in (4, 8):
            q.rod(x, 10, 2, x, 10, 10)
            q.box(x, 1, 9, x, 9, 9, RIB)
            for h in (2, 5, 8):
                q.rod(x, h, 9, x, h, 10)
                q.put(x, h, 8, YELLOW)
        q.box(4, 10, z, 8, 10, z, RUST)
        _claw(q, 6, z, low, 10)
        if low >= 4:
            _sled(q, 4, z, 5, COPPER)
        else:
            q.box(5, 0, z-1, 7, 0, z+1, VOID)
            q.box(6, 0, z-1, 6, 0, z+1, RUST)
        if z < 7:
            q.rod(5, 5, 8, 7, 5, 8, MARKED)
            q.rod(5, 2, 8, 7, 2, 8)


def _axis_elbow(m, v):
    # 由下至上，护圈从竖直转至水平。上下轴窗都能透过空心轴看到。
    upright = _Bay(m, swap=v == 1)
    for x, dy in _rim(5):
        for z in ((-5, 5), (-4, 6), (-7, 3))[v]:
            # 下沿埋入甲板；过道上方只留上半拱。
            if abs(x) >= 3 or dy > 0:
                upright.put(x, 5+dy, z, WHITE if z < 0 else RUST)
                if abs(x) == 5 and dy == 0:
                    upright.put(x, 5, z, SEA if z < 0 else LAMP)
            if dy < 0 and abs(x) < 4:
                upright.put(x, 0, z, BOLT if abs(x) == 3 else STEEL)
    for x, z in _rim(6):
        m.put(x, 9, z, TEAL if x <= 0 else HEAT)
        if abs(x) == abs(z) or abs(x*z) == 0:
            m.box(x, 9, z, x, 11, z, STEEL)
            m.put(x, 8, z, BOLT)
    for i, q in enumerate(_bays(m, v == 1)):
        q.put(3, 0, 3, SEA if q.sz < 0 else LAMP)
        if i in ((0, 2), (1,), (1, 2, 3))[v]:
            q.steps(7, 8, 3, 3)
            q.box(7, 3, 6, 9, 3, 8, STEEL)
            q.box(9, 1, 6, 9, 4, 8, DARK)
            q.put(9, 4, 6, SEA)
            q.box(6, 3, 7, 6, 3, 8, YELLOW)
        else:
            q.rod(8, 1, 8, 8, 8, 8)
            q.rod(8, 8, 5, 8, 8, 8)
            q.rod(5, 8, 5, 7, 8, 5)
            q.put(5, 9, 5, STEEL)
            q.put(8, 2, 8, MARKED, axis='y')
            q.box(7, 1, 7, 8, 1, 8, RIB)


def _catch_bridge(m, v):
    # 每片台面实占 7×7，斜向飞越；两台间整张止坠网与主路同高。
    for x in span(-9, 9):
        for z in span(-9, 9):
            if min(abs(x), abs(z)) > 2 and x*z > 0:
                continue
            net = (x+z) % 4 == 0 or (x-z) % 4 == 0
            m.put(x, 0, z, STEEL if net else DARK)
            if (x+z) % 8 == 0 and (x-z) % 8 == 0:
                m.put(x, 0, z, SEA)
    for i, q in enumerate(_bays(m, v == 1)):
        if i % 2:
            _mouth(q, 6, 4, (5, 4, 7)[v], 10, True)
            q.box(5, 1, 8, 7, 2, 9, RIB)
            if v == 2:
                _sled(q, 5, 3, 4, FROST)
            continue
        h = (3, 4, 2)[(v+i) % 3]
        q.box(3, h, 3, 9, h, 9, DECK)
        for n in span(3, 9):
            q.put(n, h, 3, BLUE if n % 2 else WHITE)
            q.put(3, h, n, BLUE if n % 2 else WHITE)
            q.put(n, h, 9, STEEL)
            q.put(9, h, n, STEEL)
        q.box(5, h, 5, 7, h, 7, GREY)
        for x in (3, 9):
            for z in (3, 9):
                q.box(x, 1, z, x, h-1, z, RIB)
                q.put(x, h, z, SEA)
        for side in (q, _Bay(m, q.sx, q.sz, not q.swap)):
            side.ladder(5, 10, h)
            side.box(6, 1, 10, 6, h, 10, TEAL)
            side.put(6, h+1, 10, WHITE)


def _watch_bay(m, v):
    # 值班员的高台和偏开的靠椅。下窗看翼根，上窗看主轴。
    for i, q in enumerate(_bays(m)):
        level = ((1, 0, 2, 0), (0, 2, 0, 2), (2, 2, 1, 0))[v][i]
        q.put(2, 0, 3, LAMP)
        if level:
            q.box(4, 1, 6, 8, level, 9, GREY)
            q.steps(4, 5, 6-level, level)
            q.box(6, level, 6, 8, level, 6, STEEL)
            q.put(8, level, 6, SEA)
        q.box(4, level+1, 9, 8, level+1, 9, STEEL)
        q.box(4, level+2, 9, 8, level+2, 9, SLAB, type='bottom')
        q.put(4, level+2, 9, LAMP)
        for seat in ((5, 7), (6,), (4, 7, 8))[(v+i) % 3]:
            # 高台前两列是梯顶，座椅连同靠背挪到侧窗下。
            x = 6 if level and seat <= 5 else seat
            z = 6 if x == 7 and level == 0 else 7
            q.put(x, level+1, z, 'blue_terracotta' if i < 2 else 'red_terracotta')
            q.box(x, level+1, z-1, x, level+2, z-1, DARK)
            q.put(x, level+3, z-1, LIP, type='bottom')
        q.rod(4, 8, 8, 8, 8, 8)
        q.box(4, 8, 9, 8, 8, 10, RIB)
        for x in (4, 8):
            q.box(x, 8, 10, x, 8, 11, STEEL)
            q.rod(x, 6, 8, x, 7, 8, 'chain')
            q.put(x, 5, 8, LAMP if level < 2 else SEA)
        if not level:
            _sled(q, 3, 3, 4, 'white_terracotta')


def _rotor(q, position, y, r, missing, flat=False):
    """四叶的后掠转子。平放时轴穿天顶，立放时轴穿舱壁，缺叶留短根。"""
    def cell(u, w, depth, block):
        if flat:
            q.put(u, y+depth, w, block)
        else:
            q.put(position+u, y+w, 9+depth, block)

    for x, z in _rim(r):
        cell(x, z, 0, STEEL)
        if abs(x*z) == 0:
            cell(x, z, -1, YELLOW)
    for arm in range(4):
        for k in range(1, 2 if arm in missing else r):
            sweep = (2*k)//r
            for j in (sweep, sweep+1):
                a, b = ((k, j), (-j, k), (-k, -j), (j, -k))[arm]
                cell(a, b, 0, RIB if j == sweep else GREY)
                if k > 1 and j == sweep:
                    cell(a, b, -1, WHITE if arm % 2 else RUST)
    for a, b in _rim(1):
        cell(a, b, 0, DARK)
        cell(a, b, -1, STEEL)
    cell(0, 0, -1, BOLT)
    cell(0, 0, 0, VOID)
    cell(0, 0, 1, PIPE if flat else DARK)


def _turbine_crown(m, v):
    # 顶盖从检修圈卸开，缺叶对应地面拆出的叶片与空轴承座。
    missing = ((2,), (0, 1), (1, 3))[v]
    for s in SIGNS:
        m.box(6*s, 10, -10, 6*s, 10, 10, RIB)
        m.box(-10, 10, 6*s, 10, 10, 6*s, STEEL)
        for t in SIGNS:
            m.put(6*s, 9, 6*t, LAMP)
    m.box(0, 10, 0, 0, 12, 0, PIPE, axis='y')
    _rotor(_Bay(m), 0, 9, 6, missing, flat=True)
    _hoop(m, 6, 0, RIB)
    _hoop(m, 3, 0, STEEL)
    for i, q in enumerate(_bays(m)):
        if i in missing:
            for k in range(4):
                q.box(5+k, 1, 6, 5+k, 2+k//2, 7, GREY)
                q.put(5+k, 2+k//2, 6, WHITE)
                q.put(5+k, 1, 7, YELLOW)
            q.rod(5, 1, 5, 8, 1, 5)
        else:
            x = 6 if i != v else 8
            q.rod(x, 1, 7, x, 9, 7)
            q.box(x-1, 1, 6, x+1, 2, 8, RIB)
            q.box(x-1, 3, 6, x+1, 3, 8, STEEL)
            q.put(x, 3, 6, SEA)
            q.put(x, 8, 7, HEAT)
        q.put(5, 0, 3, SEA)


def _turbine_belly(m, v):
    # 同一套吊耳装到侧壁；对侧保留拆空轴孔或低位的检修车。
    for i, q in enumerate(_bays(m, v == 2)):
        if i in ((0, 1, 2), (1, 3), (0, 2, 3))[v]:
            q.box(5, 1, 8, 8, 2, 10, RIB)
            q.box(8, 3, 10, 8, 7, 10, STEEL)
            _rotor(q, 8, 5, 3, ((i+v) % 4,))
            q.rod(8, 5, 5+(i+v) % 3, 8, 5, 8)
            q.put(8, 5, 5+(i+v) % 3, BOLT)
            q.box(6, 1, 6, 8, 1, 6, STEEL)
            q.put(7, 1, 6, YELLOW)
        else:
            _mouth(q, 7, 5, 8, 10, False)
            _sled(q, 5, 5, 4, COPPER)
        q.box(3, 0, 3, 7, 0, 3, RIB)
        q.put(4, 0, 3, LAMP)
        q.put(7, 0, 3, YELLOW)
        q.box(8, 8, 9, 8, 10, 9, RUST)


def _hot_truss(m, v):
    # 一道高悬的贯通梁与下方错开的维修挑台。梁底净高七格。
    for s in SIGNS:
        q = _Bay(m, 1, s, v == 1)
        z = (6, 8, 7)[(v+s) % 3]
        q.box(-10, 8, z, 10, 8, z+1, RUST)
        q.box(-10, 10, z, 10, 10, z, RIB)
        for x in span(-10, 10):
            if x % 3 == 0:
                q.put(x, 9, z, STEEL)
            if x % 6 == 0:
                q.put(x, 8, z, LAMP)
            q.put(x, 8, z+1, DARK if x % 4 else HEAT)
    for i, q in enumerate(_bays(m, v == 1)):
        h = ((3, 1, 4, 2), (2, 4, 2, 4), (4, 3, 1, 3))[v][i]
        q.box(2, 0, 3, 2, 0, 7, VOID)
        q.put(2, 0, 3, LAMP)
        q.put(2, 0, 6, HEAT)
        q.box(5, h, 5, 7, h, 9, STEEL)
        q.box(5, h, 5, 5, h, 9, RUST)
        q.box(7, 1, 9, 7, 8, 9, DARK)
        q.box(5, 1, 5, 5, h, 5, RIB)
        q.put(5, h, 5, YELLOW)
        q.put(5, h, 8, LAMP)
        if h >= 3:
            # 梯子从背面进入挑台，轴线方向仍可从低处穿过。
            q.ladder(6, 9, h)
            q.put(6, h, 8, HEAT)
        else:
            q.box(7, h+1, 5, 7, h+2, 7, RIB)
            q.put(7, h+2, 5, BOLT)


def _bleed(m, v, cold):
    # 两侧主管止于中心正上方，留可见的断开间距。地面的成对盲法兰供统一事件定位。
    paint, skin, lamp = (BLUE, WHITE, SEA) if cold else (HEAT, RUST, LAMP)
    _hoop(m, 3, 0, STEEL)
    _hoop(m, 2, 0, DARK)
    for s in SIGNS:
        q = _Bay(m, 1, s, not cold)
        q.box(0, 0, 1, 0, 0, 8, paint)
        q.put(0, 0, 2, lamp)
        q.box(-1, 0, 3, 1, 0, 3, BOLT)
        q.box(-6, 9, 7, 6, 9, 7, skin)
        q.rod(-7, 10, 7, 7, 10, 7)
        q.box(0, 8, 7, 0, 9, 7, STEEL)
        _mouth(q, 0, 8, 2, 7, cold, 1)
        for z in (2, 5):
            for x, dy in _rim(2):
                q.put(x, 8+dy, z, STEEL if x*dy else paint)
            q.put(0, 6, z, lamp)
        # 回水线上的两个封帽互不相连，正下方十字仍然可走。
        q.put(0, 8, 4, VOID)
    for i, q in enumerate(_bays(m, not cold)):
        state = ((0, 1, 2, 0), (2, 0, 1, 2), (1, 2, 0, 1))[v][i]
        q.box(1, 0, 7, 6, 0, 7, paint)
        q.put(4, 0, 7, lamp)
        q.box(6, 8, 7, 6, 9, 7, STEEL)
        q.put(6, 9, 7, paint)
        if cold:
            # 白瓷保温桶有整套、剥掉前半的筒身、只剩背管三种状态。
            q.rod(6, 1, 7, 6, 8, 7)
            q.box(5, 1, 6, 7, 1, 8, RIB)
            for h in (2, 6):
                q.box(5, h, 6, 7, h, 8, TEAL)
                q.put(6, h, 6, SEA)
            for x, z in _rim(2):
                if state == 2 or (state == 1 and z < 0):
                    continue
                q.box(6+x, 2, 7+z, 6+x, 6, 7+z, WHITE)
                q.put(6+x, 2, 7+z, STEEL)
                q.put(6+x, 5, 7+z, BLUE)
            if not state:
                q.box(6, 3, 5, 6, 5, 5, PANE)
                q.put(6, 4, 6, FROST)
        else:
            # 排热管的波纹膨胀节，外部开有不同高度的散热缝。
            q.box(5, 1, 6, 7, 7, 8, VOID)
            for h in (1, 3, 5, 7):
                q.box(4, h, 5+state, 8, h, 8, RUST if h == 5 else RIB)
                q.box(5, h, 5+state, 7, h, 5+state, STEEL)
            for h in (2, 4, 6):
                q.put(6, h, 6, 'orange_stained_glass')
                q.put(6, h, 7, LAMP)
            q.rod(7, 2, 9, 7, 8, 9, MARKED)
            q.rod(6, 8, 9, 6, 8, 8)
        if state == 2:
            _sled(q, 4, 3, 5, COPPER)
        elif state == 1:
            q.box(3, 1, 5, 3, 2, 8, GREY)
            q.put(3, 2, 5, BOLT)


def _soul_recovery(m, v):
    # 玻璃内壁的沉积物逐级变浅。已经拆空的槽露出滤板和一截可回收的铜衬。
    for i, q in enumerate(_bays(m)):
        z = (6, 7, 5)[(i+v) % 3]
        residue = ((3, 2, 1, 0), (2, 0, 0, 3), (0, 3, 2, 1))[v][i]
        q.box(2, 0, 3, 5, 0, 3, 'purple_terracotta')
        q.put(2, 0, 3, 'pearlescent_froglight')
        q.rod(6, 9, z, 6, 9, 10)
        q.rod(6, 7, z, 6, 9, z)
        q.put(6, 9, 10, BOLT)
        q.box(5, 7, z-1, 7, 7, z+1, STEEL)
        q.put(6, 7, z-1, 'magenta_terracotta')
        for x in (4, 8):
            q.rod(x, 1, z, x, 7, z)
            q.rod(x, 7, z, 6, 7, z)
            q.put(x, 5, z, MARKED, axis='y')
        if residue:
            for h in (3, 6):
                q.box(5, h, z-1, 7, h, z+1, RUST)
                q.put(6, h, z-1, STEEL)
            for x, dz in _rim(1):
                q.box(6+x, 4, z+dz, 6+x, 5, z+dz, 'purple_stained_glass')
            q.box(6, 4, z, 6, 5, z, 'pearlescent_froglight')
            q.box(6, 3, z-1, 6, 2+residue, z-1, 'purple_terracotta')
            q.put(6, 2, z, BOLT)
        else:
            q.box(4, 4, z, 5, 4, z, STEEL)
            q.put(5, 3, z, COPPER)
        q.box(5, 1, 3, 7, 1, z+1, RIB)
        for x in (5, 7):
            q.box(x, 2, 3, x, 2, z, LIP, type='bottom')
        if residue:
            q.box(6, 1, 3, 6, 1, z, 'magenta_terracotta')
            q.put(6, 1, 3, 'amethyst_block' if residue == 3 else 'purple_stained_glass')
        else:
            q.rod(6, 1, 4, 6, 1, z, MARKED)


def _pattern_loft(m, v):
    # 用正负模的厚度与缺齿对照工艺图样。前后错开的是实物样板，无文本。
    for i, q in enumerate(_bays(m)):
        high = i in ((0, 2), (1, 2, 3), (3,))[v]
        h = 3 if high else 1
        q.put(3, 0, 3, SEA if high else LAMP)
        if high:
            q.steps(4, 5, 3, h)
            q.box(4, 3, 6, 8, 3, 9, STEEL)
            q.box(8, 1, 6, 8, 4, 9, RIB)
            q.put(8, 4, 6, YELLOW)
            q.rod(4, 1, 9, 4, 3, 9)
        else:
            _sled(q, 4, 3, 5, COPPER)
            q.box(4, 1, 8, 8, 1, 9, GREY)
        q.box(4, h+1, 9, 8, h+5, 9, 'blue_terracotta')
        for x, dy in _rim(2):
            # 每一对样板的开口互补，留下半条蓝底的透光缝。
            if (x > 0) == (i > 1) or not x:
                q.put(6+x, h+3+dy, 8, STEEL)
                q.put(6+x, h+3+dy, 9, TEAL)
            else:
                q.put(6+x, h+3+dy, 9, SEA if dy == 0 else WHITE)
        q.put(6, h+3, 9, BOLT)
        q.put(6, h+3, 8, COPPER)
        q.box(4, h+1, 8, 8, h+1, 8, RIB)
        q.put(6, h+1, 7, SLAB, type='top')
        for x in (4, 8):
            q.rod(x, h+6, 9, x, 10, 9, 'chain')


def _axis_span(m, v):
    # 堆芯搬走后只剩天窗、悬空的安装圈与甲板上的螺栓孔。热、冷管在两侧收口。
    for r, y, shell in ((5, 0, STEEL), (7, 0, DARK), (5, 8, RIB), (6, 9, STEEL)):
        _hoop(m, r, y, shell)
    for x, z in _rim(5):
        if abs(x) in (0, 3) or abs(z) == 0:
            m.put(x, 0, z, BOLT)
            m.put(x, 8, z, YELLOW)
            m.box(x, 9, z, x, 11, z, PIPE, axis='y')
        elif abs(x) == 2:
            m.put(x, 8, z, SEA if x < 0 else LAMP)
            m.put(x, 0, z, SEA if x < 0 else LAMP)
    for i, q in enumerate(_bays(m)):
        cold = q.sx < 0
        paint, housing = (BLUE, WHITE) if cold else (HEAT, RUST)
        z = (5, 7, 6)[(v+i) % 3]
        q.box(4, 9, z, 10, 9, z, housing)
        q.rod(4, 10, z, 10, 10, z)
        q.box(9, 1, z, 10, 9, z, RIB)
        q.box(9, 2, z, 9, 7, z, housing)
        for y in (2, 6):
            q.put(9, y, z, paint)
        q.put(9, 4, z, BOLT)
        q.put(4, 9, z, paint)
        q.box(5, 0, z, 8, 0, z, paint)
        q.put(8, 0, z, SEA if cold else LAMP)
        length = ((3, 1, 3, 1), (2, 2, 1, 3), (1, 3, 3, 3))[v][i]
        q.box(5, 1, 9, 4+length, 2, 9, DARK)
        q.box(5, 3, 9, 4+length, 3, 9, LIP, type='bottom')
        q.put(5, 2, 9, YELLOW)


def _wing_hoist(m, v):
    # 天车沿两道轨枕移位；吊架下方到地板留出完整终场。外侧是防撞托和拆剩的散热片。
    rail = _Bay(m, swap=v == 1)
    centre = (-3, 1, 4)[v]
    for z in (-5, 5):
        rail.box(-10, 11, z, 10, 11, z, RIB)
        rail.rod(-10, 10, z, 10, 10, z, MARKED)
        rail.box(centre-3, 11, z, centre+3, 11, z, YELLOW)
        rail.box(-8, 0, z, 8, 0, z, DARK)
        for x in (-8, -4, 0, 4, 8):
            rail.put(x, 0, z, YELLOW)
        _claw(rail, centre, z, 8, 11, 3)
    for x in (centre-3, centre+3):
        rail.box(x, 10, -4, x, 10, 4, RUST)
        rail.box(x, 11, -4, x, 11, 4, STEEL)
        rail.put(x, 9, 0, LAMP)
        for z in (-5, 5):
            rail.put(x, 0, z, BOLT)
    for i, q in enumerate(_bays(m, v == 1)):
        for z in (5, 7):
            h = (4, 7, 5)[(i+v+z) % 3]
            q.box(9, 1, z, 10, h, z, RIB)
            q.box(9, h-1, z, 9, h, z, RUST)
            q.put(9, 2, z, HEAT)
        q.rod(9, 1, 5, 9, 1, 8)
        q.box(5, 1, 9, 8, 1, 9, STEEL)
        width = (5, 7, 6)[(i+v) % 3]
        q.box(width, 2, 9, 8, 3, 9, DARK)
        q.put(width, 3, 9, LAMP)
        q.put(width, 2, 9, YELLOW)


def _cold_lock(m, v):
    # 两排闸叶缩回拱顶，冰白的闸唇对着地面两道嵌槽，最下缘在 y=8。
    for s in SIGNS:
        q = _Bay(m, 1, s, v == 2)
        z = (6, 7, 5)[(v+s) % 3]
        q.box(-10, 0, z, 10, 0, z+1, GREY)
        q.box(-8, 0, z, 8, 0, z, TEAL)
        q.rod(-10, 10, z+1, 10, 10, z+1)
        for x in span(-9, 9):
            bottom = 10 if abs(x) < 3 else 9 if abs(x) < 7 else 8
            q.box(x, bottom, z, x, 11, z, WHITE if x % 3 else STEEL)
            q.put(x, bottom, z, BLUE if x % 3 else SEA)
            q.put(x, 0, z, SEA if x % 4 == 0 else TEAL)
            if abs(x) >= 4:
                q.put(x, bottom, z+1, SLAB, type='top')
        for x in (-9, 9):
            q.box(x, 1, z, x, 9, z+1, TEAL)
            q.rod(x, 1, z, x, 8, z)
            q.put(x, 3, z, FROST)
            q.put(x, 7, z, YELLOW)
    for i, q in enumerate(_bays(m, v == 2)):
        # 船闸两侧的防撞墩有收起、伸出、半拆三种轮廓。
        h = (2, 5, 3)[(v+i) % 3]
        q.box(5, 1, 9, 8, h, 10, WHITE)
        q.box(5, 2, 9, 8, 2, 9, TEAL)
        for x in (5, 8):
            q.put(x, h, 9, SEA)
            q.box(x, h+1, 9, x, h+1, 10, SLAB, type='bottom')
        if h >= 3:
            q.box(6, 3, 9, 7, h, 9, PANE)
    _hoop(m, 3, 0, STEEL)


_BUILDERS = {
    'return_intake': _return_intake, 'radiator_root': _radiator_root,
    'ice_vault': _ice_vault, 'sling_store': _sling_store, 'axis_elbow': _axis_elbow,
    'catch_bridge': _catch_bridge, 'watch_bay': _watch_bay,
    'turbine_crown': _turbine_crown, 'turbine_belly': _turbine_belly, 'hot_truss': _hot_truss,
    'cold_bleed': lambda m, v: _bleed(m, v, True),
    'hot_bleed': lambda m, v: _bleed(m, v, False),
    'soul_recovery': _soul_recovery, 'pattern_loft': _pattern_loft,
    'axis_span': _axis_span, 'wing_hoist': _wing_hoist, 'cold_lock': _cold_lock,
}


def build(kind, variant):
    if variant not in (0, 1, 2):
        raise ValueError(f'Unknown ring variant: {variant}')
    builder = _BUILDERS[kind]
    m = Model()
    _shell(m, kind, variant)
    builder(m, variant)
    return m


# 配重舱。护框的内边界比设计净宽两侧各多留两格，横竖接入均可用。
STONE = 'undergarden:polished_depthrock'
SEAL = 'undergarden:chiseled_depthrock_bricks'
SCALE = 'dark_prismarine'
JADE = 'prismarine_bricks'


def _hold_hull(m):
    """折角舱壁、两层观察窗、架空的阶梯形穹顶和铆接腹板。"""
    for x in span(-24, 24):
        for z in span(-24, 24):
            a, b = sorted((abs(x), abs(z)))
            if a+b > 41:
                continue
            r = hypot(x, z)
            edge = b == 24 or a+b == 41
            if edge or a in (3, 10, 17) or b in (3, 10, 17) or 14 < r < 16:
                m.put(x, -1, z, RIB)
            tile = DECK if b <= 16 else GREY
            if a == 0 or (b % 6 == 0 and a > 2):
                tile = SKIN
            if a == 3 and b >= 16:
                tile = STEEL
            if a == 2 and b >= 17:
                tile = SEA if b in (18, 22) else TEAL
            m.put(x, 0, z, tile)

            height = 27 + (r < 22) + (r < 16) + (r < 9)
            block = DARK if edge else GREY
            if r < 8:
                block = 'glass' if a and a != b else STEEL
            elif a in (3, 10, 17) or b in (10, 17):
                block = STEEL
            for radius in (9, 16, 22):
                if radius-1 <= r < radius+.5:
                    block = TEAL if radius == 9 else RIB
                    if r < radius:
                        m.put(x, height-1, z, STEEL)
            m.put(x, height, z, block)
            if not edge:
                continue
            cold = x+z < 0
            for y in span(1, 26):
                body = SKIN if cold else GREY
                if a < 3 and y <= 5:
                    body = STEEL
                elif a in (3, 9, 16) or a >= 17:
                    body = RIB if a % 2 else STEEL
                    if y in (3, 12, 21):
                        body = BLUE if cold else HEAT
                elif y in (1, 6, 14, 15, 23, 26):
                    body = RIB if y != 15 else STEEL
                elif 8 <= y <= 12 or 18 <= y <= 21:
                    if a in (4, 8, 10, 15) or a <= 2:
                        body = DARK
                    else:
                        body = PANE if cold else SMOKE
                elif y in (5, 16):
                    body = TEAL if cold else RUST
                m.put(x, y, z, body)

    # 三道弧形抢位线，错开的断口由两枚接地螺栓收尾。地面没有高差。
    for r, surface, gap in ((5, TEAL, 0), (10, GREY, 1), (15, RUST, 2)):
        for x, z in _rim(r+1):
            m.put(x, 0, z, STEEL)
        for x, z in _rim(r):
            cut = (abs(x), abs(z), abs(x+z))[gap]
            if cut < 2:
                continue
            lamp = abs(x) == abs(z) or (x*z == 0) or (r == 15 and abs(z) == 6)
            m.put(x, 0, z, BOLT if cut == 2 else (SEA if lamp else surface))
    for x, z in _rim(2):
        m.put(x, 0, z, GREY if x*z else STEEL)
    m.put(0, 0, 0, BOLT)


def _guard_frame(m):
    # 双层缓冲板顺着弧线绕过拐角，下面是回到平地的实心踏步，上面是吊架横向止挡。
    for swap in (False, True):
        for q in _bays(m, swap):
            for x in span(5, 16):
                z = 19 - max(0, x-10)//3
                q.box(x, 1, z, x, 1, 23, RIB)
                q.box(x, 2, z, x, 2, z+1, DARK)
                q.put(x, 2, z, YELLOW if x in (5, 10, 15) else STEEL)
                if x not in (8, 9, 13):
                    q.put(x, 3, z, LIP, type='bottom')
                else:
                    q.put(x, 2, z, LAMP)
            q.box(4, 1, 20, 4, 1, 23, DECK)
            q.box(5, 1, 19, 5, 3, 19, TEAL)
            q.put(5, 3, 19, SEA)
            q.box(3, 1, 23, 3, 6, 23, STEEL)
            q.put(3, 3, 23, SEA)
            q.put(3, 5, 23, YELLOW)
            q.box(9, 1, 21, 10, 24, 22, RIB)
            q.rod(9, 2, 20, 9, 24, 20)
            for y in (4, 13, 22):
                q.box(9, y, 20, 10, y+1, 22, STEEL)
                q.put(9, y, 20, YELLOW)
                q.put(10, y, 20, BOLT)
            for y in (6, 15, 24):
                q.box(11, y, 21, 16, y, 22, STEEL)
                q.box(11, y, 22, 16, y, 23, RIB)
                q.put(14, y, 21, SEA)
            # 层叠式翼根。短翼的止口和长翼共用外侧两根背梁。
            for x in (12, 15):
                q.rod(x, 1, 22, x, 26, 22)
            for y in (8, 10, 12, 17, 19, 21):
                reach = 19 if y in (10, 19) else 20
                q.box(12, y, reach, 15, y, 22, LIP, type='top')
                q.box(12, y, reach, 15, y, reach, GREY)
                q.put(12, y, reach, RUST if q.sx > 0 else BLUE)
    for q in _bays(m):
        q.box(17, 1, 17, 19, 25, 19, DARK)
        q.rod(17, 2, 17, 17, 25, 17, MARKED)
        for y in (3, 7, 14, 21, 25):
            q.box(17, y, 17, 19, y, 19, STEEL)
            q.put(17, y, 17, SEA)
        q.box(17, 1, 20, 19, 1, 21, RIB)
        q.box(20, 1, 17, 21, 1, 19, RIB)
    # 每个方向都能从门楣上认出青色眼缝，身后的配重箱不落到人行高度。
    for swap in (False, True):
        for s in SIGNS:
            q = _Bay(m, 1, s, swap)
            q.box(-4, 6, 22, 4, 7, 23, RIB)
            q.box(-2, 6, 22, 2, 7, 22, SCALE)
            for x in (-1, 1):
                q.put(x, 7, 22, SEA)
                q.put(3*x, 7, 22, SEAL)
            q.put(0, 6, 22, STONE)
            q.box(-10, 23, 20, 10, 25, 21, STEEL)
            q.box(-8, 24, 20, 8, 24, 20, DARK)
            for x in (-7, 7):
                q.rod(x, 23, 19, x, 25, 19, MARKED)
                q.box(x-1, 23, 19, x+1, 23, 20, RIB)
                q.put(x, 22, 20, LAMP)


def _hold_crane(m):
    """双圈起重轨。上圈挂在交叉主梁上，下圈以八个吊点与上圈相接。"""
    for swap in (False, True):
        for s in SIGNS:
            q = _Bay(m, 1, s, swap)
            q.box(-22, 25, 9, 22, 26, 10, RIB)
            q.rod(-22, 25, 9, 22, 25, 9)
            for x in (-17, -9, 0, 9, 17):
                q.box(x-1, 25, 8, x+1, 27, 10, STEEL)
                q.put(x, 25, 8, YELLOW)
                q.put(x, 24, 9, LAMP)
            for x in (-15, 15):
                q.rod(x, 24, 10, x, 24, 18)
                q.box(x, 24, 18, x, 25, 21, RIB)
            q.box(-1, 22, 12, 1, 23, 20, GREY)
            q.rod(0, 22, 13, 0, 22, 18, MARKED)
    for r, y, material in ((13, 24, STEEL), (12, 23, RIB),
                           (12, 20, STEEL), (11, 20, DARK)):
        _hoop(m, r, y, material)
    for x, z in _rim(12):
        a = min(abs(x), abs(z))
        if a in (0, 8) or (a == 4 and abs(x)+abs(z) == 15):
            m.box(x, 21, z, x, 24, z, PIPE, axis='y')
            m.put(x, 20, z, SEA if a else LAMP)
        elif a in (1, 7):
            m.put(x, 20, z, YELLOW)
    # 环顶采光孔的内衬、向心的四道短撑。
    _hoop(m, 8, 28, STEEL)
    for s in SIGNS:
        m.box(8*s, 26, -1, 10*s, 28, 1, RIB)
        m.box(-1, 26, 8*s, 1, 28, 10*s, RIB)


def _balance(q, low, half):
    # 悬在导槽里的配重块。角部切掉一格，钢带向下包过箱底。
    for x in (-half+1, half-1):
        q.rod(x, low+6, 20, x, 22, 20, 'chain')
        q.rod(x, low+6, 21, x, 22, 21, 'chain')
        q.box(x-1, 22, 20, x+1, 22, 21, STEEL)
    q.box(-half, low+1, 19, half, low+4, 21, STONE)
    q.box(1-half, low, 19, half-1, low+5, 21, RIB)
    for x in (-half+1, half-1):
        q.box(x, low, 18, x, low+5, 22, STEEL)
        q.put(x, low+1, 18, YELLOW)
        q.put(x, low+4, 18, BOLT)
    q.box(2-half, low+2, 19, half-2, low+3, 19, SCALE)
    q.put(0, low+2, 18, SEAL)
    q.put(0, low+3, 19, SEA)


def _guardian_cradle(q):
    """北侧吊笼封存的石质轮廓。脚托、肩锁和悬索均在战场之外。"""
    for s in SIGNS:
        q.box(7*s, 8, 19, 7*s, 20, 21, RIB)
        q.box(7*s, 9, 18, 7*s, 18, 18, STEEL)
        for y in (9, 15, 18):
            q.put(7*s, y, 18, YELLOW)
        q.rod(6*s, 21, 20, 6*s, 22, 20, 'chain')
        q.box(5*s, 22, 20, 7*s, 22, 21, STEEL)
        # 短腿、脚甲、向外垂落的大臂及被锁在横梁上的石拳。
        q.box(s, 9, 19, 3*s, 11, 21, STONE)
        q.box(s, 9, 18, 3*s, 9, 19, SCALE)
        q.put(2*s, 10, 18, SEAL)
        q.box(4*s, 11, 19, 5*s, 15, 21, STONE)
        q.box(4*s, 14, 18, 6*s, 15, 21, SCALE)
        q.box(4*s, 16, 19, 5*s, 16, 20, JADE)
        q.put(5*s, 15, 18, SEAL)
        q.box(4*s, 10, 18, 6*s, 12, 21, STONE)
        q.box(4*s, 11, 17, 6*s, 12, 17, SCALE)
        q.box(4*s, 10, 17, 6*s, 10, 17, SEAL)
        q.box(4*s, 12, 17, 7*s, 12, 18, STEEL)
        q.put(5*s, 12, 17, BOLT)
    q.box(-7, 8, 18, 7, 8, 22, STEEL)
    q.box(-7, 20, 19, 7, 20, 21, STEEL)
    q.box(-3, 12, 19, 3, 15, 21, STONE)
    q.box(-2, 13, 18, 2, 15, 18, SCALE)
    q.box(-1, 13, 17, 1, 14, 17, JADE)
    q.put(0, 14, 17, SEAL)
    q.box(-2, 16, 18, 2, 18, 21, SCALE)
    q.box(-1, 16, 17, 1, 17, 17, STONE)
    q.box(-2, 18, 17, 2, 18, 17, JADE)
    for s in SIGNS:
        q.put(s, 17, 17, SEA)
        q.put(2*s, 17, 17, STONE)
        q.put(2*s, 19, 19, SEAL)
        q.put(4*s, 20, 19, YELLOW)
        q.put(4*s, 8, 18, YELLOW)


def arena(boss):
    if boss != 'undergarden:forgotten_guardian':
        raise ValueError(f'Unknown ring boss: {boss}')
    m = Model()
    _hold_hull(m)
    _guard_frame(m)
    _hold_crane(m)
    _guardian_cradle(_Bay(m, sz=-1))
    _balance(_Bay(m), 14, 6)
    _balance(_Bay(m, sz=-1, swap=True), 10, 4)
    _balance(_Bay(m, swap=True), 12, 5)
    return m
