"""土星环 · 双环停堆站外站。X 向东，Z 向南。图只描述实舱及船闸之间的连接。"""

from functools import lru_cache
from math import hypot

from blocks import Model, SEA, span


ZONES = {
    1: '岁差换乘港', 2: '白箍装料线', 3: '永夜散热帆',
    4: '琥珀备用线', 5: '落星卸芯井', 6: '零转速机列',
}
_PREFIX = {1: 'axis', 2: 'quiver', 3: 'sail', 4: 'flask', 5: 'well', 6: 'rotor'}
# 同区长弧反复经过的第一种遭遇留两种空间供拼图抽取。
_ENCOUNTERS = {
    1: ('skirmish', 'crossfire', 'hold'),
    2: ('ambush', 'skirmish', 'hold'),
    3: ('crossfire', 'ambush', 'skirmish'),
    4: ('hold', 'crossfire', 'ambush'),
    5: ('skirmish', 'hold', 'crossfire'),
    6: ('ambush', 'crossfire', 'skirmish'),
}
POOLS = {}
LABELS = {}
ORIENTED = set()
_PLANS = {}
SIGNS = (-1, 1)


def _pool(zone, kind):
    return f'{_PREFIX[zone]}_{kind}'


def _room(zone, kind, label, profile=0, fixed=False):
    """绘制函数、中文名、转向和模板池在同一处登记，不在导入时创建模型。"""
    def register(draw):
        name = draw.__name__
        key = _pool(zone, kind)
        POOLS[key] = (*POOLS.get(key, ()), name)
        if fixed:
            ORIENTED.add(key)
        LABELS[name] = label
        _PLANS[name] = (zone, kind, profile, draw)
        return draw
    return register


def _platform(x, z, zone):
    # 进港和机列在基准层，两侧输送线各自平接。只在交接、折帆和起吊处换层。
    if zone == 2:
        return -5
    if zone == 4:
        return 5
    if zone == 6 and z == -6:
        return -5
    if zone == 3:
        if z <= -9:
            return -20 if z <= -10 else -15
        return -5 if (x, z) == (0, -7) else -10
    if zone == 5:
        if z == -7:
            return min(20, (x-1)*5)
        if z <= -6:
            return 5 if x <= 3 else 20
        if z == -5:
            return 15
        return 10 if z == -4 and x >= 7 else 5
    return 0


def layout(rng):
    """内环通勤、供料，外环回送空载具并供检修。封闭六座压轴舱后两环仍各自闭合。"""
    zones, edges, roles = {}, [], {}

    def run(zone, *turns):
        # 端点接回既有舱，保留原归区。仅沿指定折线开门，贴靠处仍是封窗。
        x, z = turns[0]
        zones.setdefault((x, z), zone)
        for u, v in turns[1:]:
            assert x == u or z == v
            dx, dz = (u > x) - (u < x), (v > z) - (v < z)
            for _ in range(abs(u-x) + abs(v-z)):
                prev = x, z
                x, z = x+dx, z+dz
                edges.append((prev, (x, z)))
                zones.setdefault((x, z), zone)

    def mark(mode, *points):
        for p in points:
            assert p in zones and p not in roles, p
            roles[p] = mode

    # 南港。门厅北面独留给引桥。内环横穿换乘厅，沿紫轨向南抵达外环泊位。
    # 两边短栈桥可接在泊位的内端或外端，卸货不用穿过门厅或万向环。
    run(1, (-4, 4), (4, 4))
    left, right = -rng.randint(3, 4), rng.randint(3, 4)
    run(1, (-4, 5), (left, 5), (left, 6), (right, 6), (right, 5), (4, 5))
    run(1, (0, 4), (0, 7))
    for lock in (rng.randint(-4, left), rng.randint(right, 4)):
        run(1, (lock, 4), (lock, 5))
        mark('junction', (lock, 4))
    mark('hub', (0, 4))
    mark('vault', (0, 7))
    mark('cache', (0, 5), (-4, 5), (4, 5))
    mark('hall', (0, 6), (-1, 4), (1, 4))
    mark('elite', (rng.choice(SIGNS)*2, 6))

    # 北弦。两道换轴闸之间是停运的整列机匣，西接低温回水，东接卸芯高轨。
    # 末级星轮在两闸之间的短联络线上，解列后仍可分别从两闸走外环。
    cold_x, hot_x = -rng.randint(2, 3), rng.randint(2, 3)
    rod_z, hook_z = -rng.randint(2, 3), -rng.randint(2, 3)
    run(6, (-4, rod_z), (-4, -4), (cold_x, -4), (cold_x, -5),
        (hot_x, -5), (hot_x, -4), (3, -4))
    mark('junction', (cold_x, -5), (hot_x, -5))
    mark('cache', (-4, -4))
    mark('hall', (0, -5))
    mark('elite', (rng.choice(SIGNS), -5))

    # 帆根横贯西北弦。三条南北脊错开收头，东西两侧给固定朝向的翅片留空。
    # 两组帆共用中脊，各有独立回路。开伞台在中脊尽头，长排在折返前设补给。
    run(3, (-6, -5), (-6, -6), (-4, -6), (-4, -7), (0, -7))
    run(6, (cold_x, -5), (cold_x, -7))
    run(6, (0, -5), (0, -7))
    mark('vault', (0, -6))
    west, spine, east = rng.choice(((-6, -3, 0), (-6, -3, -1), (-5, -3, -1),
                                    (-5, -3, 0), (-5, -2, 0)))
    # 只有中脊收进 x=-2 时才伸至 z=-14，最远外角保持在原来的 702 格内。
    tip = -13 if spine == -2 and rng.randrange(2) else -12
    short = -9 if tip == -13 else -rng.randint(9, 10)
    west_z, east_z = rng.choice(((tip, short), (short, tip)))
    run(3, (spine, -7), (spine, tip-1))
    run(3, (west, -6), (west, west_z), (spine, west_z))
    run(3, (east, -7), (east, east_z), (spine, east_z))
    mark('vault', (spine, tip-1))
    mark('hall', (west, -6), (spine, -7), (spine, short), (east, -7))
    mark('cache', (west, min(-8, west_z+2)), (east, min(-8, east_z+2)), (spine, tip), (-4, -7))
    mark('elite', (spine, -8), (west, west_z), (east, east_z))

    # 东北热端。内环接井内侧，外环沿高轨从帆根爬升，到井外侧再降回备用线。
    # 北面回空钩，东面转运余灰，封井后两道横桥仍能单独检修。
    shoulder = rng.randint(5, 6)
    run(5, (3, -4), (4, -4), (4, hook_z-1), (5, hook_z-1), (5, hook_z))
    run(5, (0, -7), (shoulder, -7), (shoulder, -6), (6, -6),
        (6, -5), (7, -5), (7, -4), (8, -4), (8, hook_z))
    run(5, (hot_x, -5), (hot_x, -7))
    run(5, (5, hook_z), (8, hook_z))
    run(5, (shoulder, -7), (shoulder, -8))
    mark('vault', (shoulder, -8))
    mark('hall', (hot_x, -6), (shoulder, -7), (5, hook_z))
    mark('cache', (1, -7), (7, -5), (8, hook_z))
    mark('elite', (4, -7), (6, hook_z))

    # 白箍从西港入线，先计量再向北拔杆。备料间所在的横移桥常开，空芯冠
    # 另接机列前的第二道横移口，回程可就近转去帆根。
    intake = rng.randint(2, 3)
    cross_z = rng.randint(0, 1)
    bend = rng.randint(3, 4)
    run(2, (-4, 4), (-4, intake), (-5, intake), (-5, rod_z), (-4, rod_z))
    run(2, (-4, 5), (-6, 5), (-6, bend), (-7, bend), (-7, 2),
        (-8, 2), (-8, -2), (-7, -2), (-7, -4), (-6, -4), (-6, -5))
    run(2, (-5, cross_z), (-8, cross_z))
    run(2, (-5, rod_z), (-7, rod_z))
    mark('vault', (-6, rod_z))
    mark('hall', (-5, cross_z), (-7, rod_z), (-7, bend))
    mark('cache', (-7, cross_z), (-8, 1-cross_z), (-5, rod_z))
    mark('elite', (-5, intake), (-7, -4))

    # 琥珀从东港入线，横罐可先走隔离仓，也可经北侧辊床试压后进翻罐器。
    # 隔离仓只开东西门，北面的盲盖不作通路。
    iris_z = rng.randint(2, 3)
    roller_z = rng.randint(hook_z+2, 0)
    turn = rng.randint(1, 2)
    run(4, (4, 4), (4, 3), (5, 3), (5, hook_z))
    run(4, (4, 5), (6, 5), (6, 4), (7, 4), (7, turn),
        (8, turn), (8, hook_z))
    run(4, (5, roller_z), (8, roller_z))
    run(4, (5, iris_z), (7, iris_z))
    mark('vault', (6, iris_z))
    mark('hall', (5, iris_z), (6, roller_z), (8, roller_z))
    mark('cache', (6, 5), (7, iris_z), (5, hook_z+1))
    mark('elite', (5, roller_z), (7, 4))

    # 休整、补给和精英跟随工位移动。其余遭遇按本区三种战法轮换。
    orders = {}
    for zone, kinds in _ENCOUNTERS.items():
        order = list(kinds)
        rng.shuffle(order)
        orders[zone] = order
    nodes = []
    for (x, z), zone in zones.items():
        mode = roles.get((x, z))
        if mode is None:
            order = orders[zone]
            mode = order.pop(0)
            order.append(mode)
        pool = _pool(zone, mode)
        nodes.append((x, z, _platform(x, z, zone), zone, 'hall' if mode == 'junction' else mode, pool))
    return nodes, edges


# 压力壳只用原版整方块。蓝白保温层、橙色干式护套与中心站用色相同。
PALE = 'white_concrete'
ASH = 'light_gray_concrete'
DECK = 'smooth_stone'
ALLOY = 'polished_andesite'
WELD = 'cyan_terracotta'
IRON = 'polished_deepslate'
SEAM = 'deepslate_tiles'
PIN = 'chiseled_deepslate'
COAL = 'black_concrete'
CHAR = 'gray_concrete'
FIRE = 'orange_concrete'
SUN = 'yellow_concrete'
ICE = 'light_blue_concrete'
AQUA = 'cyan_concrete'
PLUM = 'purple_terracotta'
ROSE = 'pink_concrete'
RUST = 'terracotta'
LIGHT = 'shroomlight'
CLEAR = 'glass'
SMOKE = 'gray_stained_glass'
# 腹板、外壳、远距识别带、舷窗。
_LIVERY = {
    1: (ALLOY, ASH, SUN, CLEAR),
    2: (ASH, PALE, ICE, 'light_blue_stained_glass'),
    3: (WELD, CHAR, AQUA, 'cyan_stained_glass'),
    4: (ALLOY, RUST, FIRE, 'orange_stained_glass'),
    5: (CHAR, WELD, ROSE, 'purple_stained_glass'),
    6: (WELD, IRON, 'lime_terracotta', 'lime_stained_glass'),
}
_DIRS = ((1, 0), (0, 1), (-1, 0), (0, -1))


# 前项是气密壳的剖面，后项是跨过壳体的装配件。两者都决定体量，
# 不把涂装、旋转或同一舱型的窗距算作新造型。
_FORMS = {
    'armillary':     ('observatory', 'meridians'),
    'lower_dial':    ('race', 'bridge'),
    'transit_clock': ('lens', 'dial'),
    'folded_tube':   ('tunnel', 'fork'),
    'berth':         ('bays', 'rack'),
    'docking_net':   ('race', 'jibs'),
    'clutch':        ('lobes', 'dial'),
    'scissors':      ('bays', 'scissor'),
    'overpass':      ('tunnel', 'bridge'),
    'yaw_deck':      ('lobes', 'jibs'),
    'calipers':      ('race', 'shoes'),
    'arrestors':     ('bays', 'fork'),
    'helm':          ('lens', 'fork'),
    'precession':    ('observatory', 'crown'),

    'drawbench':       ('sockets', 'hoist'),
    'rinse_arch':      ('tunnel', 'collars'),
    'sleeves':         ('bottle', 'rack'),
    'truing_jig':      ('guides', 'bridge'),
    'comb':            ('guides', 'rack'),
    'blind_wells':     ('pair', 'shoes'),
    'staggered_rails': ('sockets', 'scissor'),
    'loose_sleeves':   ('bottle', 'jibs'),
    'baffle':          ('sockets', 'shoes'),
    'safety_pins':     ('pair', 'hoist'),
    'balance':         ('pair', 'beam'),
    'collet':          ('socket_ring', 'crown'),

    'heatpipe':      ('spine', 'return'),
    'darkside':      ('shade', 'screen'),
    'root_hinge':    ('gutter', 'fold'),
    'dry_trough':    ('trough', 'rack'),
    'split_spar':    ('valley', 'broken'),
    'shadow_spar':   ('shade', 'bridge'),
    'gills':         ('gutter', 'gills'),
    'blackout':      ('spine', 'torn'),
    'safety_net':    ('valley', 'scissor'),
    'folded_panels': ('shade', 'fold'),
    'eclipsed':      ('valley', 'screen'),
    'night_sail':    ('canopy', 'fan'),

    'roller_bed': ('stubs', 'rack'),
    'proof_tube': ('barrel', 'shoes'),
    'ferrules':   ('skids', 'hoops'),
    'tiles':      ('mantle', 'scissor'),
    'cradle':     ('twin', 'bridge'),
    'indexer':    ('race', 'dial'),
    'points':     ('offset', 'fork'),
    'bow_bridge': ('offset', 'hoops'),
    'blast_gate': ('stubs', 'shoes'),
    'dead_curve': ('skids', 'jibs'),
    'tipper':     ('tip', 'bridge'),
    'iris':       ('blind', 'crown'),

    'hook_return':  ('skids', 'hoist'),
    'sounding':     ('bowl', 'dial'),
    'filter_press': ('bays', 'rack'),
    'baskets':      ('sockets', 'bridge'),
    'pendulum':     ('bays', 'jibs'),
    'split_handle': ('dish', 'collars'),
    'cross_tackle': ('shaft', 'cross'),
    'release_jaws': ('valve', 'lifter'),
    'relay_pans':   ('sockets', 'scissor'),
    'traveller':    ('shaft', 'bridge'),
    'winding':      ('offset', 'hoist'),
    'extraction':   ('pit', 'crown'),

    'upper_dial':   ('exchange', 'cross'),
    'coupling':     ('axles', 'bridge'),
    'vane_gallery': ('scroll', 'jibs'),
    'shoes':        ('skids', 'collars'),
    'trim_weights': ('pair', 'dial'),
    'volute':       ('scroll', 'shoes'),
    'stator':       ('mantle', 'fold'),
    'counterspin':  ('wheel', 'jibs'),
    'diverter':     ('bays', 'fan'),
    'broken_shaft': ('axles', 'fork'),
    'blade_roots':  ('roots', 'lifter'),
    'seized':       ('tunnel', 'hoist'),
    'last_stage':   ('impeller', 'crown'),
}


def silhouette(name):
    return _FORMS[name]


def _footprint(zone, profile, x, z):
    """原甲板轮廓。帆梢的实心薄墙退至封边，外侧改为分层的翅片。"""
    u, v = abs(x), abs(z)
    a, b = sorted((u, v))
    if a <= 4 and b >= 17:
        return True
    if zone == 1:
        return hypot(u, v) <= 18.8 + profile*.55
    if zone == 2:
        return (b <= 17+profile and u+v <= 28) or hypot(u-10, v-10) <= 7
    if zone == 3:
        return u <= (18 if v % 4 == 0 else 17) and v <= 18 and u+v <= 30+profile
    if zone == 4:
        return u <= 19-min(v, abs(v-11))//3 and v <= 17+profile and u+v <= 30
    if zone == 5:
        return (u <= 16+profile and v <= 19 and u+v <= 29) or (u <= 20 and v <= 7)
    blade = ((u+2*v if x*z > 0 else 2*u+v)+profile) % 7
    return hypot(u, v) < (20.1 if blade < 4 else 18.8) or (b <= 15 and a+b <= 27)


def _hull(zone, form, rig, x, z):
    """从门颈向上放样。高差只发生在压力壳上半部，外部装配件另算。"""
    u, v = abs(x), abs(z)
    a, b = sorted((u, v))
    _, skin, band, pane = _LIVERY[zone]
    if a <= 4 and b >= 17:
        return 10 + (20-b), (IRON, CHAR, ASH, PALE, IRON)[a]
    r = int(hypot(x, z))
    seam = a in (3, 13) or b == 13
    flat = IRON if seam else WELD if a < 3 else skin
    if form in ('lens', 'observatory', 'race', 'dish', 'bowl', 'valve', 'pit', 'socket_ring'):
        # 表镜、凹碟、空芯环的最高处分别在轴心、外唇和中段。
        if form in ('lens', 'observatory'):
            h = max(13, 18-r//2) if form == 'lens' else max(14, min(19, 23-r//2))
            if rig == 'fork' and 6 <= u <= 8 and v <= 13:
                h = max(h, 16 if v <= 9 else 15)
        elif form in ('dish', 'pit'):
            h = 13 + max(0, 4-abs(13-r)) if form == 'dish' else (
                16 if r < 8 else 17 if r == 8 else 18 if r <= 17 else 15)
        elif form == 'bowl':
            h = 14 + max(0, min(5, (r-4)//2, 18-r))
        else:
            h = 12 + max(0, min(5, r-5, 17-r))
            if form == 'socket_ring':
                h = max(17 if r <= 5 else 16, h+2)
            if form == 'valve' and (a < 4 or x*z < 0):
                h = 13
            if form == 'valve' and a >= 8 and b <= 12:
                h = max(h, 15)
            if rig == 'bridge' and b <= 9:
                h = max(h, 18 if u <= 5 and v >= 6 else 14)
        glass = 8 if form in ('pit', 'dish', 'bowl', 'socket_ring') else 5
        cap = (pane if r < glass else band if r in (glass, 13) else
               IRON if a == 0 or a == b or r in (glass+1, 12, 15) else
               ASH if r == 14 and a % 4 < 2 else skin)
        return h, cap
    if form in ('lobes', 'bays', 'sockets'):
        d = int(hypot(u-9, v-9))
        if form == 'sockets':
            h = 15 + max(0, 2-abs(4-d)) if d < 6 else 13 if d < 7 else 12
            return h, pane if d < 3 else band if d == 4 else IRON if d in (3, 5) else flat
        if form == 'lobes':
            h = 13 + (max(0, min(r-5, 17-r, a-1)) if x*z > 0 else 0)
            return h, band if r in (9, 15) else pane if a < 3 else flat
        d = max(abs(x-9), abs(v-9)-2)
        h = 13 + max(0, min(5, 7-d))
        if rig == 'jibs' and 7 <= u <= 12 and 4 <= v <= 10:
            h = max(16, h)
        return h, (pane if d <= 1 or x < -4 and abs(v-9) < 2 else
                   band if d == 3 or x == -6 else IRON if d in (2, 6) else flat)
    if form in ('tunnel', 'guides', 'shaft', 'skids'):
        if form == 'tunnel':
            h = 12 + (7, 7, 7, 6, 6, 5, 4, 2, 1)[u] if u <= 8 else 12
            if rig == 'hoist' and 6 <= v <= 8:
                h = max(h, min(18, 24-u))
            return h, (IRON if v in (6, 13) or u == 7 else pane if u <= 1 else
                       band if u == 3 else skin if u < 8 else flat)
        d = abs(u - (7 if form == 'guides' else 10))
        step = {'guides': 5, 'shaft': 2, 'skids': 3}[form]
        h = (13 if zone == 5 or form == 'guides' else 12) + max(0, step-max(0, d-1))
        if form == 'shaft' and 8 <= u <= 12:
            h = 16 if rig == 'bridge' else 15
        return h, (pane if u < 5 else band if d == 0 else
                   ASH if d == 1 and v in (6, 13) else IRON if d in (1, 3) else skin)
    if form in ('bottle', 'pair'):
        # 单筒偏置，留出半舱供移装。双筒分占对角，岛间可看见下沉的十字脊。
        d = int(hypot(x+6, z) if form == 'bottle' else min(hypot(x-8, z-8), hypot(x+8, z+8)))
        radius = 9 if form == 'bottle' else 6
        if d > radius:
            h = 15 if rig == 'beam' else 14 if rig == 'jibs' and x*z < 0 else 13
            return h, pane if b < 14 and a <= 1 else flat
        shoulder = radius-d
        return 12+min(7, 3+2*shoulder), (pane if d < 2 else PIN if d == 2 else
                                        band if shoulder == 1 else IRON if not shoulder else skin)
    if form == 'trough':
        d = abs(v-9)
        return 13+max(0, 6-abs(d-3)*2) if u <= 14 else 13, (
            pane if d < 2 else band if d == 3 else WELD if u in (7, 14) else COAL)
    if form in ('spine', 'shade', 'gutter', 'valley', 'canopy'):
        # 东西向热管沿坡面铺开。隆起的根铰和凹进去的回收槽用相反的截面。
        if form == 'spine':
            h = 13 + max(0, 4-u//2)
        elif form == 'shade':
            h = 12 + max(0, min(6, (3-x)//2, x+19))
        elif form == 'gutter':
            h = 12 + max(0, 5-abs(v-9))
        elif form == 'valley':
            h = 15 + max(0, min(3, (u-4)//3))
        else:
            h = max(15, 18-max(u, v)//6) if r <= 16 or u <= 9 else 14
            if v <= 2 and u <= 9:
                h = 18
        return h, (band if u in (2, 15) or v == 9 and form == 'gutter' else
                   IRON if v % 6 == 3 else pane if v % 6 < 2 and 3 < u < 15 else
                   WELD if u in (3, 4, 10) else COAL)
    if form in ('barrel', 'twin', 'offset', 'stubs', 'tip', 'blind'):
        # 筒壳有完整肩线与封头。翻罐器只升起东端，两只短罐则相背退让。
        if form == 'blind':
            d, end = u, max(0, z+5)
        elif form == 'barrel':
            d, end = v, max(0, u-14)
        elif form == 'offset':
            d, end = abs(z+8), max(0, u-13)
        else:
            d = abs(v-9)
            end = max(0, u-13, (3-x if z > 0 else 3+x) if form == 'stubs' else 0)
        w = 8 if form in ('barrel', 'blind') else 6
        if d >= w or end > 3:
            return 13 if form == 'blind' else 12, pane if a < 2 else flat
        rise = 7 if form != 'tip' else 2+(x+17)//6
        height = min(rise - (d*6//w)**2//6, (w-d)*2, rise-end*2+1)
        hoop = (z in (-14, -7) if form == 'blind' else u in (5, 12))
        return 12+max(0, height), (IRON if hoop or end == 2 else band if d == w-2 or end == 1
                                   else pane if not d else WELD if d == w-1 else skin)
    if form == 'mantle':
        d = abs(v-10)
        return 12 + (max(0, 6-d) if z > 0 else max(0, 3-d)), (
            IRON if u % 6 == 3 else band if d == 4 else skin if d < 4 else WELD)
    if form == 'axles':
        d = abs(z - (4 if x < 0 else -4))
        h = 13 + (max(0, 6-d) if u > 3 else 0)
        if rig == 'bridge' and u <= 13 and v <= 4:
            h = max(15, h)
        return h, (
            IRON if u in (4, 14) else band if d == 3 else skin if d < 4 else flat)
    if form == 'exchange':
        h = 18 if u <= 9 and v <= 5 else 16 if b <= 9 else 13
        return h, (pane if b < 3 else FIRE if v in (3, 4) else ICE if u in (3, 4)
                   else ASH if b == 9 else flat)
    if form == 'roots':
        # 一排扇根已经吊空，另一排还在斜床上。
        step = max(abs(x+7)-4, abs(v-8)-2)
        return 12+max(0, 5-step), (band if step == 1 else ASH if step <= 0 else
                                  pane if 4 < x < 10 and v <= 13 else flat)
    # 以同一旋向分成四瓣。停转末级留整片透光的拆叶口。
    assert form in ('wheel', 'scroll', 'impeller')
    i, j = (u, v) if x*z > 0 else (v, u)
    sweep = j-i*i//32
    gap = (form == 'impeller' and z > u) or (form == 'scroll' and x*z < 0)
    if r <= 5:
        return (18 if form != 'scroll' else 14), pane if r <= 3 else band
    root = (16 if r <= 12 else 14) if form == 'impeller' else 13 if form == 'scroll' else 12
    h = 0 if gap else max(0, min(20-root, 18-r, 6-abs(sweep-2)))
    return root+h, (pane if gap and r < 14 else band if sweep == 0 else
                    ASH if sweep == 1 else skin if h else IRON if r == 15 else WELD)


def _plating(zone, form, x, z, top, cap):
    """上弦在壳内的部分用原屋面压筋表示。主筋随筒、帆、井的长轴，另一向收在角柱。"""
    u, v = abs(x), abs(z)
    a, b = sorted((u, v))
    if cap.endswith('glass') or (a <= 4 and b >= 17):
        return cap
    _, skin, band, _ = _LIVERY[zone]
    # 琥珀涂层只包住燃料罐，空滚床、鞍座和肩板露出冷灰色基材。
    tank = zone == 4 and form in ('barrel', 'twin', 'offset', 'stubs', 'tip', 'blind')
    across = form in ('axles', 'exchange', 'mantle', 'barrel', 'twin', 'offset', 'stubs', 'tip')
    rib, station = (v, u) if across else (u, v)
    if rib == 12 or (station == 12 and rib >= 13):
        return PALE
    if rib == 11 and 8 <= station <= 11:
        return ICE
    if rib == 13 and station < 12:
        return IRON
    if cap == band:
        # 井口只留贴着透光面的整圈识别漆，外唇退回金属色。
        if zone == 5 and form in ('dish', 'bowl', 'pit', 'valve'):
            return band if b <= 8 else ALLOY
        if tank or b <= 6 or a in (0, 1, 7, 8):
            return band
        return PALE if b < 15 else ASH
    if cap == RUST and (not tank or top < 15):
        return WELD if a < 4 else ALLOY
    if cap == skin and zone in (2, 6) and (a < 5 or b >= 15):
        return ASH
    return cap


def _wall(zone, x, z, y, top, profile, rig):
    deck, skin, band, pane = _LIVERY[zone]
    u, v = abs(x), abs(z)
    a, b = sorted((u, v))
    if a <= 4 and b == 20 and y >= 8 and top == 10:
        # 气闸上方是深色导管的封头，两侧的白叉向内翻过门楣。
        if not a:
            return ICE
        return (IRON, CHAR, ASH, PALE, PIN)[a]
    if y == 1 or y == top-1:
        return IRON
    if a >= 5 and rig in ('bridge', 'cross', 'hoist', 'scissor'):
        # 斜腹杆在舷窗间落到下弦，留出成片透光面。
        pitch = abs((a-5) % 12 - 6)
        if y in (2, 10):
            return PALE if y == 10 else (band if a in (7, 8) else WELD)
        if 2 < y < 10:
            return ALLOY if y == 3+pitch else IRON if abs(y-3-pitch) == 1 else pane
    if a >= 5 and rig in ('fork', 'jibs', 'rack', 'shoes'):
        if a in (6, 12, 13):
            return PIN if y in (3, 9) else IRON
        if 3 <= y <= 9:
            if y == 3:
                return band if a in (7, 8) else ASH
            return pane if y in (6, 7, 8) else PALE if y == 9 else WELD
    if y == 10 and 5 <= a <= 12 and zone not in (5, 6):
        return ASH if a in (5, 12) else PALE
    if y == 2 or y == top-2:
        if a in (5, 6, 12, 13):
            return PIN
        if y == 2:
            return band if a in (7, 8) else ASH
        return PALE if a < 12 else ALLOY
    if zone == 1:
        if (a+profile) % 5 == 0:
            return PIN if y == 7 else CHAR
        return CLEAR if 4 <= y < 9 else (PALE if y == 9 else skin)
    if zone == 2:
        if y in (5, 6, 10):
            return ICE if y == 5 else WELD if y == 6 else ASH
        return pane if 7 <= y <= 9 and a % 5 in (1, 2) else skin
    if zone == 3:
        if v % 4 == 0 and u >= 10:
            return AQUA if y == 8 else PALE if y > 8 else IRON
        if (a+y) % 8 in (0, 1):
            return deck
        return SMOKE if 4 <= y <= 8 else ASH if y > 8 else COAL
    if zone == 4:
        d = hypot(min(v, abs(v-11)), y-7)
        if u >= 16:
            return SMOKE if d < 3 else FIRE if d < 4 else IRON if d < 5 else ALLOY
        return CHAR if (u+profile) % 7 < 2 else pane if y in (5, 6, 7) else ASH
    if zone == 5:
        brace = (a + (y if x*z > 0 else -y)) % 8
        if brace in (0, 1):
            return IRON if brace else ALLOY
        return pane if y > 7 else CLEAR if y > 3 else skin
    if y == 7 or a % 7 == 0:
        return deck
    vane = (a + y//2 + profile) % 5
    return (band if y < 6 else PALE, CHAR, SMOKE, SMOKE, SEAM)[vane]


def _floor(zone, x, z, profile):
    """五格主径及其两侧的断续肩灯；相邻舱未必接通，不在封板前画单向箭头。"""
    deck, _, band, pane = _LIVERY[zone]
    u, v = abs(x), abs(z)
    a, b = sorted((u, v))
    if b <= 1:
        return DECK
    if a <= 1:
        return ASH if b % 6 == 0 else DECK
    if a == 2:
        return LIGHT if b in (5, 14) else band if b % 6 in (0, 1, 2) else IRON
    if a == 3:
        return ALLOY if b % 4 else PIN
    if zone == 1:
        k = int(hypot(x, z))
        return IRON if k in (8, 15) else band if k == 9 and a % 3 else deck
    if zone == 2:
        return WELD if u % 6 == 0 else AQUA if v in (6, 13) else deck
    if zone == 3:
        return CHAR if (v+profile) % 4 == 0 else pane if (u+v) % 6 else ASH
    if zone == 4:
        return IRON if v in (5, 14) else RUST if u % 6 == 2 else deck
    if zone == 5:
        return IRON if (x-z) % 4 == 0 or (x+z) % 4 == 0 else SMOKE
    return SEAM if int(hypot(u, v)) % 5 == 0 else ASH if b == a else deck


def _shell(m, zone, profile, form, rig):
    _, skin, band, _ = _LIVERY[zone]
    roof = {}
    for x in span(-20, 20):
        for z in span(-20, 20):
            if _footprint(zone, profile, x, z):
                top, cap = _hull(zone, form, rig, x, z)
                # 罐端托座给角柱旁的上平台、翻罐架和盲盖留出原有净空。
                if zone == 4 or form == 'offset':
                    u, v = abs(x), abs(z)
                    if 11 <= u <= 15 and 11 <= v <= 14:
                        top = max(15, top)
                    if form == 'blind' and 7 <= u <= 11 and 11 <= v <= 14:
                        top = max(16, top)
                    if form == 'tip' or zone == 5:
                        top = max(13, top)
                roof[x, z] = top, _plating(zone, form, x, z, top, cap)
    for (x, z), (top, cap) in roof.items():
        a, b = sorted((abs(x), abs(z)))
        sill = min(roof.get((x+dx, z+dz), (0,))[0] for dx, dz in _DIRS)
        hatch = b >= 19 and a <= 2
        m.put(x, 0, z, IRON if not sill else _floor(zone, x, z, profile))
        # 舰腹下凸的井字龙骨和舷缘，透明止坠面下保留星空。
        if not sill or a in (2, 10) or b == 10:
            m.put(x, -1, z, ASH if 10 in (a, b) else CHAR if sill else IRON)
        if a == 2 or (a == 10 and b <= 13):
            m.put(x, -2, z, (ICE if b % 7 in (0, 1) else IRON) if a == 2 else PALE)
            if b in (5, 10, 15):
                m.put(x, -3, z, SEA if a == 2 and b == 10 else PIN)
        # 相邻屋面高差由高侧补竖板。壁顶和窗沿连续，不靠清空区之外的方块封口。
        m.put(x, top, z, cap if sill or (a <= 4 and b == 20) else IRON)
        if not sill:
            for y in range(1, top):
                m.put(x, y, z, _wall(zone, x, z, y, top, profile, rig))
        elif sill < top:
            metal = ASH if zone in (2, 4) and top <= 15 else skin
            m.box(x, sill, z, x, top-1, z, metal)
            if top-sill >= 3:
                m.put(x, sill, z, IRON)
                m.put(x, top-1, z, PALE if cap != IRON else CHAR)
        if hatch:
            for y in span(1, 5):
                m.put(x, y, z, band if y == 3 and a != 1 else PIN if a == 1 else CHAR)
            m.put(x, 6, z, LIGHT if a == 0 else IRON)
        elif a == 3 and b in (18, 19, 20):
            m.box(x, 1, z, x, 6, z, IRON)
            m.put(x, 4, z, band)
            m.put(x, 2, z, LIGHT if b == 18 else PIN)
    return roof


class _View:
    """从一个舷角施工。x,z 仍是局部站位，台阶朝向与舷角同步变换。"""

    def __init__(self, model, sx=1, sz=1, swap=False):
        self.m, self.sx, self.sz, self.swap = model, sx, sz, swap

    def pos(self, x, y, z):
        x, z = self.sx*x, self.sz*z
        return (z, y, x) if self.swap else (x, y, z)

    def put(self, x, y, z, block):
        self.m.put(*self.pos(x, y, z), block)

    def box(self, x, y, z, X, Y, Z, block):
        self.m.box(*self.pos(x, y, z), *self.pos(X, Y, Z), block)

    def steps(self, x, z, h, band, width=3):
        """顶端止于 (x,h,z-1)，由 +z 方向接平台，底下用实心踏基收口。"""
        face = ('east' if self.swap else 'south') if self.sz > 0 else (
            'west' if self.swap else 'north')
        w = width//2
        for y in range(1, h+1):
            row = z-h-1+y
            if y > 1:
                self.box(x-w, 1, row, x+w, y-1, row, IRON)
            self.m.box(*self.pos(x-w, y, row), *self.pos(x+w, y, row),
                       'polished_andesite_stairs', facing=face, half='bottom')
            self.put(x-w, y-1, row, band)
            self.put(x+w, y-1, row, band)

    def across(self):
        return _View(self.m, self.sz, self.sx, not self.swap)


def _corners(m):
    return (_View(m, 1, 1), _View(m, -1, 1), _View(m, -1, -1), _View(m, 1, -1))


def _pad(q, x, z, h, band, access='z'):
    """七格见方的捕获台。宽梯可从两个方向登台，高台之间可直接横越。"""
    q.box(x-3, h, z-3, x+3, h, z+3, ALLOY)
    for s in SIGNS:
        q.box(x+s*3, h, z-3, x+s*3, h, z+3, band)
        q.box(x-3, h, z+s*3, x+3, h, z+s*3, band)
        for t in SIGNS:
            a, b = x+3*s, z+3*t
            q.box(a, 1, b, a, h, b, IRON)
            q.put(a, h, b, LIGHT if s != t else PIN)
    if 'z' in access:
        q.steps(x, z-3, h, band)
    if 'x' in access:
        q.across().steps(z, x-3, h, band)


def _gantry(q, band):
    """两头带折返梯的过街桥，桥底留六格，桥面宽五格，内侧无栏可追落。"""
    q.box(10, 7, -11, 14, 7, 11, ALLOY)
    q.box(14, 7, -11, 14, 8, 11, IRON)
    q.box(10, 7, -11, 10, 7, 11, band)
    for z in (-11, -6, 0, 6, 11):
        q.put(14, 8, z, LIGHT)
        if z:
            q.box(14, 1, z, 14, 6, z, WELD)
            q.put(14, 4, z, band)
    for s in SIGNS:
        q.across().steps(9*s, 10, 7, band)


@lru_cache(None)
def _rim(r):
    # 取圆与格子方框相交的全集，45°处有共面连接。
    return tuple((u, v) for u in span(-r, r) for v in span(-r, r)
                 if hypot(max(abs(u)-.5, 0), max(abs(v)-.5, 0)) <= r
                 <= hypot(abs(u)+.5, abs(v)+.5))


def _halo(q, x, y, z, r, metal, band=None):
    for i, j in _rim(r):
        q.put(x+i, y, z+j, band if band and not i*j else metal)


def _eye(q, x, y, z, r, metal, band):
    """垂直法兰。跨甲板的下缘埋入地板，留出中间的步行带。"""
    for i, j in _rim(r):
        if y+j <= 0 or (abs(x+i) < 5 and y+j < 6):
            continue
        q.put(x+i, y+j, z, band if not i*j else metal)


def _drum(q, x, z, r, h, skin, band, base=1):
    """封闭的立式压力筒。仅两个端面实心，带束腰及中心盲盖。"""
    for y in (base, h):
        q.m.disk(*q.pos(x, y, z), r, IRON)
        q.put(x, y, z, PIN)
    for dx, dz in _rim(r):
        q.box(x+dx, base+1, z+dz, x+dx, h-1, z+dz, skin)
        for y in (base+1, h-1):
            q.put(x+dx, y, z+dz, band if dx*dz else PIN)


def _saddle(q, x, y, start, end, r, skin, band):
    """沿 z 的空筒，朝内的端盖是盲法兰，末端有封板。"""
    for u, v in _rim(r):
        q.box(x+u, y+v, start, x+u, y+v, end, skin)
        for z in (start, end):
            q.put(x+u, y+v, z, PIN if not u*v else IRON)
        q.put(x+u, y+v, start+1, band)
    for i in span(-r, r):
        for j in span(-r, r):
            if hypot(i, j) < r-.45:
                q.put(x+i, y+j, start, CHAR if i*j else band)
                q.put(x+i, y+j, end, CHAR)
    q.put(x, y, start, PIN)


def _girder(q, left, right, z, base, depth, band, chord=PALE):
    """灰色腹杆在上弦下收头，识别漆落在下弦节点，留出连续的纵梁。"""
    top = base+depth
    q.box(left, base, z, right, base, z, IRON)
    q.box(left, top, z, right, top, z, chord)
    for x in (left, right):
        q.box(x, base, z, x, top, z, WELD)
        q.put(x, top, z, PIN)
    for x in range(left+1, right):
        d = abs((x-left) % (depth*2)-depth)
        if d < depth:
            q.box(x, base+d, z, x, min(base+d+1, top-1), z, ALLOY if d else WELD)
            if d == 0:
                q.put(x, base+1, z, band)


def _leg(q, x, z, top, band):
    """舷外桥脚向内一直搭回角柱。短滑靴包到舱底。"""
    for y in (1, 12):
        q.box(13, y, 13, x, y, 13, IRON)
        q.box(x, y, 13, x, y, z, IRON)
    q.box(x, -2, z, x, top, z, WELD)
    q.box(x, -2, 11, x, -2, z, IRON)
    q.box(x, -2, 11, x, -1, 11, PIN)
    for y in (1, 10, top-1):
        q.box(x-1, y, z, x+1, y+1, z, IRON)
        q.put(x, y, z, band)
    q.box(x, 3, z+1, x, 8, z+1, ALLOY)
    q.box(x, 4, z+1, x, 5, z+1, band)


def _crane(m, rig, band):
    if rig == 'lifter':
        # 偏置吊梁以西舷两柱为支点。长悬臂越过东舷后翻爪，短臂收在配重边。
        q = _View(m, swap=band == ROSE)
        for z, reach in ((-12, 20), (8, 6)):
            _girder(q, -19, reach, z, 14, 6, band)
            q.box(-13, 12, z, -13, 20, z, IRON)
            q.box(-19, 14, z-1, -15, 19, z+1, WELD)
            q.box(-19, 16, z-1, -15, 17, z+1, ASH)
            q.box(-17, 20, z-1, reach, 20, z-1, PALE)
        _girder(q.across(), -12, 8, -12, 14, 5, band)
        for x in range(-12, 9):
            q.box(x, 18, -x-5, x+1, 18, -x-4, IRON)
            q.put(x, 19, -x-5, band)
        q.box(19, 5, -13, 20, 17, -12, IRON)
        q.box(19, 5, -15, 20, 7, -9, WELD)
        q.box(20, 6, -15, 20, 6, -9, band)
        q.box(14, 5, -15, 20, 6, -15, ASH)
        q.box(13, 5, -15, 14, 5, -13, IRON)
        for z in (-12, 8):
            q.box(-19, -2, z, -18, 14, z, WELD)
            q.box(-19, -2, z, -10, -2, z, band)
        return
    if rig == 'beam':
        # 秤梁左低右高。平衡叉上的两条压杆跨过中央刀口。
        for z in (-4, 4):
            for x in span(-20, 20):
                y = 14+(x+20)//6
                m.box(x, y-1, z-1, x, y, z+1, WELD)
                m.put(x, y, z, band if abs(x) in (9, 10, 11) else PALE)
            m.box(-1, 12, z, 1, 17, z, IRON)
            m.put(0, 16, z+1, PIN)
            m.put(0, 16, z-1, PIN)
        for s in SIGNS:
            y = 14 if s < 0 else 20
            q = _View(m, s, s)
            q.box(19, y-1, -10, 19, y, 10, ASH)
            for z in (-10, 10):
                q.box(19, y-1, z, 20, y, z, band)
                q.box(20, y-10, z, 20, y-2, z, IRON)
                q.box(15, y-10, z, 20, y-9, z, WELD)
                q.put(20, y-10, z, PIN)
        return
    if rig == 'scissor':
        for s in SIGNS:
            q = _View(m, 1, s)
            for x in span(-18, 18):
                rise = (x+18)//5
                for h, block in ((13+rise, PALE), (20-rise, ASH)):
                    q.box(x, h-1, 10, x, h, 10, block)
                    if x in (-17, 0, 17):
                        q.put(x, h, 11, PIN)
            for x in (-17, 17):
                q.box(x, 12, 10, x, 19, 10, IRON)
            q.box(-1, 16, 10, 1, 17, 11, WELD)
            q.box(0, 16, 0, 0, 16, 10, band)
        for q in _corners(m):
            q = q.across()
            _leg(q, 10, 17, 13, band)
            for i in range(9):
                q.box(6+i, 2+i, 19, 7+i, 2+i, 19, ASH)
                q.box(6+i, 10-i, 19, 7+i, 10-i, 19, IRON)
            for y in (2, 10):
                q.box(6, y, 17, 6, y, 19, band)
                q.box(15, y, 17, 15, y, 19, band)
                q.box(6, y, 17, 15, y, 17, IRON)
        return
    # 横移车在西侧停死，纵向回送带则把吊架留在北端。
    for swap in ((True, False) if rig == 'cross' else (rig == 'bridge',)):
        q = _View(m, swap=swap)
        span_z = 12 if rig == 'bridge' else 9 if rig == 'hoist' else 6
        low = 14 if rig == 'bridge' or rig == 'cross' and swap else 15
        for s in SIGNS:
            z = s*span_z
            _girder(q, -19, 19, z, low, 5, band, ALLOY if rig == 'cross' and not swap else PALE)
            for t in SIGNS:
                side = _View(m, s, t, not swap)
                _leg(side, span_z, 19, low, band)
                side.box(span_z, low, 12, span_z, low, 18, IRON)
                side.box(span_z, 12, 13, span_z, low, 13, WELD)
        if rig != 'cross':
            for x in (-9, -4):
                q.box(x, low+4, -span_z, x, low+4, span_z, IRON)
                q.box(x, low+5, -span_z, x, low+5, span_z, ALLOY)
                q.box(x, low+5, -2, x, low+5, 2, band)
            for z in (-span_z, -4, 4, span_z):
                q.box(-9, low+4, z, -4, low+4, z, WELD)


def _arms(m, rig, band):
    if rig == 'fork':
        # 长臂的折钩翻到舱外，短臂停在第二节。门顶与两臂之间不封板。
        for x, end, lo in ((-12, 20, 4), (8, 16, 9)):
            _girder(_View(m, swap=True), -13, end, x, 14, 5, band)
            m.box(x, 12, -13, x, 19, -13, IRON)
            m.box(x-1, 19, -13, x+1, 19, end, WELD)
            m.box(x, 19, -13, x, 19, end-2, PALE)
            m.box(x, 19, end-5, x, 19, end-3, band)
            m.box(x, lo, end-1, x, 17, end, IRON)
            m.box(x-1, 15, end, x+1, 18, end, ASH)
            m.box(x-1, lo, end, x+1, lo+1, end, band)
            m.box(x, lo, end, x, lo+1, end-4, WELD)
            m.put(x, 16, end, PIN)
        m.box(-10, 4, 19, -7, 6, 20, ASH)
        m.box(-11, 5, 20, -7, 5, 20, band)
        m.box(-12, 4, 19, -10, 6, 19, WELD)
        m.box(-8, 7, 19, -7, 8, 20, IRON)
        m.box(-12, 14, -13, 8, 14, -12, WELD)
        m.box(-12, 18, -13, 8, 18, -13, band)
        for x in (-8, 4):
            m.box(x, 13, -13, x, 18, -13, ASH)
        for s in SIGNS:
            _leg(_View(m, s, -1), 10, 19, 13, band)
    else:
        for s in SIGNS:
            q = _View(m, s, s)
            _leg(q, 13, 19, 16, band)
            _girder(q.across(), -6, 19, 13, 13, 4, band)
            for i in range(14):
                h = 19-i//3
                q.box(i, h-1, -6, i, h, -5, ASH)
                q.put(i, h, -5, band if i < 4 else PALE)
            q.box(0, 12, -6, 0, 19, -6, IRON)
            q.box(10, 9, 19, 16, 10, 19, ASH)
            for x in (10, 16):
                q.box(x, 6, 19, x, 10, 19, IRON)
                q.put(x, 6, 19, band)
            # 下层退回的吊臂与上层错开九十度。
            _girder(q.across(), -14, -5, 19, 2, 6, band, ALLOY)
            for z in (-14, -5):
                q.box(13, 2, z, 19, 2, z, IRON)


def _racks(m, rig, band, skin):
    for q in _corners(m):
        if rig == 'shoes':
            # 边角的承力颚沿对角柱滑动，外侧两瓣夹板只在上下铰点闭合。
            for h in (1, 12, 17):
                for i in range(5):
                    q.box(13+i, h, 13+i, 14+i, h, 14+i, IRON)
            for face in (q, q.across()):
                face.box(14, 2, 17, 17, 16, 17, WELD)
                for y in (2, 10, 15):
                    face.box(14, y, 17, 17, y+1, 18, PALE if y == 10 else ASH)
                face.box(16, 3, 18, 16, 9, 18, ALLOY)
                face.box(16, 3, 18, 16, 4, 18, band)
                face.box(15, 12, 18, 15, 14, 18, IRON)
            q.put(17, 11, 17, PIN)
        else:
            for h in (2, 11):
                q.box(5, h, 19, 15, h, 19, IRON)
                q.box(13, h, 13, 13, h, 19, IRON)
            for x, high in ((6, 13), (9, 15), (12, 17), (15, 19)):
                q.box(x, -1, 19, x, 0, 19, skin)
                q.box(x, 1, 19, x, high, 19, WELD)
                q.box(x, high, 11, x, high, 19, IRON)
                q.box(x, 12, 11, x, high, 11, WELD)
                q.box(x, 3, 20, x, 7, 20, ALLOY)
                q.put(x, 4, 20, band)
                q.box(x, high-2, 19, x, high-1, 19, band)
                q.put(x, 11, 19, PIN)
                q.box(x, -1, 12, x, -1, 19, WELD)
            q.box(6, 12, 11, 15, 12, 11, IRON)
            q.box(6, -1, 12, 15, -1, 12, IRON)


def _bezels(m, rig, band):
    if rig in ('collars', 'hoops'):
        # 洗消隧道一套大跨肋拱，退下的筒箍则在两条滚床上各留半列。
        if rig == 'collars':
            axes, radius, pivot = ((0, (-12, -8, -4, 8, 12)),), 11, 9
            q = _View(m)
        else:
            axes, radius, pivot = ((-9, (-14, -10, -7, -4)), (9, (5, 10, 15))), 7, 13
            q = _View(m, swap=True)
        for cx, stations in axes:
            for z in stations:
                for a, b in _rim(radius):
                    if b >= 0:
                        q.put(cx+a, pivot+b, z, PALE if b else PIN)
                        if abs(a) in (0, 1, radius-1) or b < 3:
                            q.put(cx+a, pivot+b, z+1, band)
                for x in (cx-radius, cx+radius):
                    q.box(x, 10, z, x, pivot+1, z, IRON)
        for side in _corners(m):
            q = side.across() if rig == 'hoops' else side
            _leg(q, 11, 19, 12, band)
            q.box(11, 12, 10, 11, 12, 19, band)
            for h in (4, 8):
                q.box(7, h, 19, 15, h, 19, IRON)
        return
    if rig == 'crown':
        # 装配冠拆去朝东的一扇。缺口处只有下法兰，悬挂齿与护圈相连。
        for radius, y in ((11, 17), (12, 19), (13, 19)):
            for x, z in _rim(radius):
                if y == 17 or x < 6 or abs(z) > 8:
                    m.put(x, y, z, (band if min(abs(x), abs(z)) < 3 else PALE)
                          if radius == 12 else IRON)
                    if radius == 13 and min(abs(x), abs(z)) in (0, 1, 6, 7):
                        m.put(x, 20, z, ASH)
        for q in _corners(m):
            for face in (q, q.across()):
                face.box(9, 15, 8, 9, 19, 9, WELD)
                face.box(8, 15, 8, 9, 17, 8, ASH)
                face.box(9, 13, 9, 9, 16, 9, IRON)
                face.box(9, 17, 9, 13, 17, 9, band)
                face.box(13, 17, 9, 13, 17, 13, IRON)
            _leg(q, 12, 19, 15, band)
            q.box(12, 15, 13, 12, 15, 19, ASH)
            q.box(12, 15, 13, 12, 17, 13, WELD)
        return
    # 仪盘的舷缘有两条分离的弦弧。入口另有蓝橙立环穿过两翼。
    for x, z in _rim(20):
        a = min(abs(x), abs(z))
        if a >= 5:
            for h in (4, 10):
                m.put(x, h, z, band if a in (7, 13) else IRON)
            if a in (6, 11, 14):
                m.box(x, 5, z, x, 9, z, ASH)
                m.put(x, 7, z, PIN)
    for side in _corners(m):
        for q in (side, side.across()):
            for y in (4, 10):
                q.box(6, y, 16, 6, y, 19, WELD)
                q.box(11, y, 13, 11, y, 17, IRON)
    if rig == 'meridians':
        for q, paint in ((_View(m), ICE), (_View(m, swap=True), FIRE)):
            for x in span(-20, 20):
                y = 20 - x*x//40
                for z in (-6, 6):
                    q.box(x, y-1, z, x, y, z, IRON)
                    q.put(x, y, z, paint)
                    if abs(x) in (0, 12, 19):
                        q.box(x, y-1, z-1, x, y, z+1, ASH)


def _radiators(m, form, rig, band):
    # 帆面从脊上的集热管伸出，收折、展开与断损时各自留出不同的空隙。
    if rig == 'return':
        # 两条回弯管分别扣入端部的翅座，中央留出一整条天沟。
        for s in SIGNS:
            q = _View(m, s, s)
            for x in span(-11, 18):
                y = 20 - max(0, (abs(x)-4)//3)
                for z in (5, 12):
                    q.box(x, y-1, z-1, x, y, z, WELD)
                    q.put(x, y, z, PALE if z == 12 else band if x not in (-8, 1, 10) else ASH)
                if x in (-10, 2, 14):
                    q.box(x, 13, 5, x, y-2, 5, IRON)
                    q.box(x, y-2, 5, x, y-2, 12, ASH)
            q.box(-12, 17, 5, -11, 18, 11, IRON)
            q.box(-12, 18, 5, -12, 18, 11, band)
            for z in (5, 8, 11):
                q.box(18, -2, z, 19, 16, z, IRON)
                q.box(19, 4, z, 20, 13, z, COAL)
                q.box(20, 5, z, 20, 12, z, ALLOY)
                q.box(20, 6, z, 20, 7, z, band)
                q.box(14, -2, z, 18, -2, z, WELD)
            q.box(18, 14, 5, 18, 15, 11, band)
            q.box(18, -2, 5, 18, -2, 11, band)
        return
    if rig == 'gills':
        # 鳃片竖起，成对叠向两端。尖端顺着外壁折到腹面。
        for q in _corners(m):
            for z, length in ((5, 20), (9, 18), (13, 15)):
                for i in range(6):
                    a = z+i//2
                    q.box(3+i, 13+i, a, length, 14+i, a, COAL if i < 5 else PALE)
                    if i == 5:
                        q.box(length-3, 14+i, a, length-1, 14+i, a, band)
                    q.box(length, 13+i, a, length, 14+i, a, ASH)
                    q.box(3+i, 13+i, a, 4+i, 14+i, a, WELD)
                for x in (5, length):
                    q.box(x, 12, z, x, 14, z, IRON)
                q.box(length, -2, z, length, 13, z, IRON)
                q.box(length-4, -2, z, length, -2, z, band)
                q.box(length-2, 2, z, length, 10, z, WELD)
                q.box(length, 3, z, length, 9, z, band)
        return
    if rig == 'torn':
        # 仅余对角的两幅遮光布，断处露出三条长短不一的肋骨。
        for s in SIGNS:
            q = _View(m, s, s)
            for x in range(4, 21):
                y = 20-(x-4)//3
                end = min(16, 32-x)
                start = -3 if x < 9 else 2+(x-9)//3
                q.box(x, y, start, x, y, end, COAL)
                q.box(x, y-1, end, x, y, end, band)
                q.box(x, y-1, start, x, y, start, WELD)
                for z in (5, 10):
                    q.box(x, y-1, z, x, y, z, IRON)
            for x, start in ((6, -15), (12, -9), (18, -5)):
                y = 20-(x-4)//3
                q.box(x, y-1, start, x, y-1, 10, ASH)
                q.box(x, y-1, start, x, y, start+1, band)
                q.box(x, 12, 10, x, y-1, 10, WELD)
            _leg(q.across(), 11, 19, 15, band)
            q.box(4, 14, -3, 4, 19, -3, ASH)
        return
    if rig == 'screen':
        for x in range(-20, -4):
            y = 20-(x+20)//3
            for z in span(-15, 15):
                if abs(z)-x > 31 or -15 <= x <= -11 and -7 <= z <= -4:
                    continue
                edge = x in (-20, -5) or abs(z) == 15 or abs(z)-x == 31
                m.put(x, y, z, (band if x == -5 else PALE) if edge else WELD if x % 4 == 0 else COAL)
                if z % 6 == 0:
                    m.put(x, y-1, z, ASH)
        for s in SIGNS:
            q = _View(m, -1, s)
            for x in (6, 18):
                q.box(x, 12, 12, x, 19 if x == 18 else 15, 12, IRON)
            _leg(q.across(), 12, 19, 19, band)
            _girder(_View(m, 1, s), 4, 18, 10, 13, 4, band)
            m.box(18, 7, s*10, 18, 13, s*10, WELD)
            m.box(15, 7, s*10, 18, 7, s*10, IRON)
        return
    if rig == 'fold':
        for q in _corners(m):
            for i in range(7):
                x = 7+i
                y = 14+i if q.sx*q.sz > 0 else 18-i
                q.box(x, y, 3, x, y, 16, PALE if i == 6 else band if not i else CHAR)
                for z in (3, 9, 16):
                    q.box(x, y-1, z, x, y, z, ASH if z == 9 else IRON)
            q.box(7, 12, 9, 7, 17, 9, WELD)
            for z in (5, 9, 13):
                for i in range(5):
                    q.box(16+i, i*2, z, 16+i, i*2+2, z+1, IRON)
                    q.put(16+i, i*2+1, z, band)
                q.box(13, 10, z, 20, 10, z, WELD)
        return
    for s in SIGNS:
        q = _View(m, s, s)
        full = form == 'canopy'
        rows = ((-10, 16), (-5, 19), (0, 20), (5, 19), (10, 16))
        if rig == 'broken':
            rows = ((-11, 15), (-7, 20), (-3, 20), (8, 9))
        elif full:
            rows = tuple((z, 20-abs(z)//3) for z in range(-12, 13, 4))
        q.box(3, 13, -14, 3, 17, -14, WELD)
        q.box(3, 17, -14, 3, 17, 14, band)
        for z, end in rows:
            for x in range(3, end+1):
                y = (min(20, 16+x//4) if full else
                     17+(x-3)//5 if rig == 'broken' else 19-(x-3)//4)
                q.box(x, y, z-1, x, y, z+1, COAL if x % 4 else WELD)
                q.put(x, y-1, z, IRON)
                q.put(x, y, z-1, PALE if x > 8 else band)
                if x == end:
                    q.box(x, y-1, z-1, x, y, z+1, ASH)
                    q.put(x, y, z, band)
            q.box(3, 13, z, 3, 18, z, WELD)
            if end >= 18:
                q.box(end, 10, z, end, y-1, z, IRON)
                q.box(15, 10, z, end, 10, z, band)
        for z in ((-12, -8, -4) if rig == 'broken' else (-12, -7, 7, 12)):
            q.box(16, 2, z, 20, 2, z, WELD)
            q.box(16, 10, z, 20, 10, z, IRON)
            q.box(19, 3, z, 20, 9, z, CHAR)
            q.box(20, 4, z, 20, 8, z, ALLOY)
            q.put(20, 5, z, band)


def _rigging(m, zone, form, rig):
    _, skin, band, _ = _LIVERY[zone]
    if rig in ('bridge', 'hoist', 'cross', 'scissor', 'beam', 'lifter'):
        _crane(m, rig, band)
    elif rig in ('fork', 'jibs'):
        _arms(m, rig, band)
    elif rig in ('shoes', 'rack'):
        _racks(m, rig, band, skin)
    elif rig in ('screen', 'fan', 'fold', 'broken', 'torn', 'gills', 'return'):
        _radiators(m, form, rig, band)
    else:
        _bezels(m, rig, band)
    if form == 'pit':
        # 三只滑座停在井唇，拆掉的一侧只剩底圈。
        for q in (_View(m), _View(m, -1), _View(m, 1, 1, True)):
            for z in (-3, 3):
                q.box(7, 18, z, 17, 19, z, IRON)
                q.box(11, 20, z, 16, 20, z, ASH)
                q.box(16, 15, z, 17, 19, z, WELD)
            q.box(7, 18, -3, 8, 19, 3, WELD)
            q.box(8, 19, -2, 8, 19, 2, band)
    if zone == 6 and form in ('scroll', 'pair'):
        for s in SIGNS:
            q = _View(m, s, -s)
            for x in (5, 9, 13):
                top = 13+(x-3)//2
                q.box(x, 12, 5, x, top, 13, IRON)
                q.box(x, top, 5, x+1, top, 13, ASH)
                q.box(x+1, top-1, 5, x+1, top-1, 13, band)
            q.box(5, 13, 13, 13, 13, 13, WELD)


def _keel(m, zone, form, rig):
    """井字主梁不动。下方露出对应的筒裙、轨床、转台或翅根。"""
    _, skin, band, _ = _LIVERY[zone]
    if form in ('bottle', 'pair', 'sockets'):
        if form == 'bottle':
            skirts = ((-6, 0, 8),)
        elif form == 'pair':
            skirts = ((8, 8, 6), (-8, -8, 6))
        else:
            skirts = [(9*s, 9*t, 4) for s in SIGNS for t in SIGNS]
        for x, z, r in skirts:
            _halo(m, x, -1, z, r, skin, band)
            _halo(m, x, -1, z, r-1, WELD)
            _halo(m, x, -2, z, r-1, skin, band)
            if form == 'bottle':
                _halo(m, x, -3, z, r-2, band, PIN)
            else:
                _halo(m, x, -3, z, r-2, PALE, band)
            for i, j in _DIRS:
                m.box(x+i, -2, z+j, x+i*(r-1), -2, z+j*(r-1), IRON)
            m.box(x, -3, z, x, -1, z, PIN)
    elif form in ('barrel', 'stubs', 'twin', 'offset', 'tip', 'axles', 'blind'):
        q = _View(m, swap=form == 'blind')
        tracks = (0,) if form in ('barrel', 'blind') else (-8,) if form == 'offset' else (-9, 9)
        for z in tracks:
            lo, hi = -15, 15
            if form == 'stubs':
                lo, hi = (3, 15) if z > 0 else (-15, -3)
            for s in SIGNS:
                rail = z+s*(6 if z == 0 else 4)
                q.box(lo, -1, rail, hi, -1, rail, IRON)
                q.box(lo, -2, rail, hi, -2, rail, PALE)
                for x in range(lo+2, hi, 7):
                    q.box(x, -3, rail, x+2, -2, rail, WELD)
                    q.put(x+1, -3, rail, band)
                    q.box(x, -1, z, x, -1, rail, WELD)
    elif zone == 3:
        for s in SIGNS:
            q = _View(m, s, s)
            rows = {'fan': (-12, -8, -4, 4, 8, 12), 'broken': (-12, -8, -4),
                    'fold': (-13, -9, -5, 5, 9, 13), 'screen': (-12, 12),
                    'gills': (-13, -9, -5, 5, 9, 13), 'torn': (4, 8, 12),
                    'return': (5, 12), 'rack': (-6, 6, -12, 12), 'bridge': (-10, 10)}
            for z in rows.get(rig, (-8, -4, 4, 8)):
                root = 8 if rig == 'fold' else -12 if rig == 'return' else 3
                end = 16 if abs(z) > 10 else 18
                q.box(root, -1, z, end, -1, z, SEAM)
                q.box(root+1, -2, z, end-1, -2, z, PALE)
                q.box(end-3, -2, z, end-1, -2, z, band)
                q.box(root+1, -3, z, root+4, -3, z, WELD)
                if rig in ('fan', 'torn', 'gills'):
                    tip = end-abs(z)//3 if rig == 'fan' else end-1
                    q.box(root, -2, z-1, tip, -2, z-1, CHAR)
                    q.box(root+1, -3, z, tip, -3, z, ASH)
                if rig == 'rack':
                    q.box(5, -3, z, 14, -3, z, band)
            if rig == 'return':
                q.box(-12, -2, 5, -12, -2, 12, band)
                q.box(-12, -3, 5, 13, -3, 5, band)
                q.box(15, -2, 5, 18, -2, 12, IRON)
            if rig == 'bridge':
                for x in (6, 12):
                    q.box(x, -2, -14, x, -2, 14, ASH)
                    q.box(x, -3, -10, x, -3, 10, band)
            if rig == 'screen' and s == -1:
                for x in (6, 10, 14):
                    q.box(x, -2, -12, x, -2, 12, ASH)
    elif form in ('scroll', 'impeller', 'wheel'):
        _halo(m, 0, -1, 0, 7, WELD, band)
        for u, v in _DIRS:
            if (v == 1 and form == 'impeller') or (v and form == 'scroll'):
                continue
            for i in range(5, 16):
                for j in range(i*i//32, i*i//32+3):
                    x, z = u*i-v*j, v*i+u*j
                    m.put(x, -1, z, IRON)
                    m.put(x, -2, z, band if j == i*i//32 else ASH)
    elif form in ('dish', 'bowl', 'pit', 'race', 'valve', 'lens', 'observatory', 'socket_ring', 'lobes'):
        for r in ((7, 11, 15) if form in ('dish', 'pit', 'socket_ring') else (12, 14)):
            for x, z in _rim(r):
                if form == 'valve' and x*z < 0:
                    continue
                m.put(x, -1, z, WELD)
                m.put(x, -2, z, band if min(abs(x), abs(z)) % 5 == 0 else skin)
                if min(abs(x), abs(z)) == 6:
                    m.put(x, -3, z, PIN)
        if form in ('bowl', 'pit', 'socket_ring', 'observatory', 'dish'):
            r = 15 if form in ('pit', 'socket_ring') else 11 if form == 'dish' else 12
            _halo(m, 0, -3, 0, r, PALE, band)
            if form in ('pit', 'socket_ring'):
                _halo(m, 0, -3, 0, 7, ASH, band)
            if form == 'observatory':
                for s in SIGNS:
                    m.box(-15, -3, 5*s, 15, -3, 5*s, FIRE)
                    m.box(5*s, -3, -15, 5*s, -3, 15, ICE)
    if rig == 'lifter':
        q = _View(m, swap=zone == 5)
        for i in range(-12, 13):
            q.box(i, -2, -i-1, i+1, -1, -i, WELD)
            q.box(i, -3, -i-1, i+1, -3, -i, band)
        for z in (-12, 8):
            q.box(-15, -3, z, -5, -2, z, ASH)
    if form in ('exchange', 'shaft'):
        for q in (_View(m), _View(m, swap=True)):
            for s in SIGNS:
                q.box(-17, -2, 6*s, 17, -2, 6*s, IRON)
                q.box(-15, -3, 6*s, 15, -3, 6*s, (ICE if q.swap else FIRE) if zone == 6 else band)
    if form in ('guides', 'tunnel', 'bays', 'skids'):
        for s in SIGNS:
            q = _View(m, s)
            if form == 'bays' and s < 0:
                continue
            x = 6 if form == 'tunnel' else 12
            q.box(x, -1, -15, x, -2, 15, IRON)
            q.box(x, -3, -14, x, -3, 14, PALE)
            q.box(x, -3, -2, x, -3, 2, band)
            for z in (-11, -6, 6, 11):
                q.box(x-4, -2, z, x+1, -2, z, ASH)
                q.put(x, -3, z, PIN)
    if zone == 5 or rig in ('scissor', 'shoes'):
        # 井底只用斜拉撑，不在止坠网正下方铺实板。
        for q in _corners(m):
            for i in range(5, 14):
                q.box(i, -1, i, i+1, -1, i, PLUM if zone == 5 else WELD)
                q.put(i, -2, i, band if i % 3 == 0 else IRON)
    if rig in ('bridge', 'hoist', 'cross', 'fork', 'jibs', 'rack', 'collars', 'hoops'):
        for s in SIGNS:
            q = _View(m, s, s, rig in ('rack', 'hoist', 'hoops'))
            x = (8 if s > 0 else 12) if rig == 'fork' else 6 if rig == 'cross' else 9
            end = 18 if rig == 'fork' and s < 0 else 14
            q.box(x, -1, -end, x, -1, 14, IRON)
            q.box(x, -2, -end, x, -2, 14, PALE)
            q.box(x, -2, -3, x, -2, 3, band)
            for z in (-11, 5, 11):
                q.box(x-1, -3, z, x+1, -2, z, WELD)
                q.put(x, -3, z, PIN)


def _clevises(m, roof, form, rig):
    """双舷停靠座。滑架与折帆沿内轨回收，天车、吊臂从外侧绕回角柱。"""
    inset = rig in ('hoist', 'rack', 'fold', 'scissor', 'hoops', 'collars', 'cross', 'gills')
    if rig == 'fork':
        inset = form != 'bays'
    # 自角柱到端面各站的内缘。上弦先贴着原有的轨架走，最后两格并入同规格的插座。
    cheeks = (11, 10, 9, 9, 9, 10, 11) if inset else (12, 12, 12, 12, 12, 11, 11)
    for corner in _corners(m):
        for q in (corner, corner.across()):
            for z, left in enumerate(cheeks, 14):
                rib = left+1 if inset else left
                for x in range(left, left+(3 if z in (18, 19) else 2)):
                    # 没入压力壳的部分留空，避免挤进高罐内侧或遮住舷窗。
                    u, _, v = q.pos(x, 0, z)
                    top, cap = roof.get((u, v), (0, ''))
                    for y in range(11 if z >= 18 else 12, 13):
                        if top > y or (top == y and cap.endswith('glass')):
                            continue
                        if y == 11:
                            block = PIN if z == 20 else IRON
                        elif z == 20:
                            block = WELD if x == 11 else ASH
                        else:
                            block = PALE if x == rib or (z == 19 and x == 12) else WELD
                        q.put(x, y, z, block)
            # 下弦向内斜收，贴着舱腹并入气闸的托座。外挑的部分全留给实际接通的短廊。
            q.box(10, -1, 14, 10, -1, 17, IRON)
            q.box(8, -1, 17, 9, -1, 17, WELD)
            q.put(8, -1, 18, WELD)
            q.box(6, -1, 18, 7, -1, 20, IRON)
            q.box(4, -1, 19, 5, -1, 20, IRON)
            q.box(6, -2, 20, 7, -2, 20, CHAR)
            q.put(7, -1, 20, PIN)


def _lock(m, z, y, service):
    """保留原观察窗与维修闸的两种内截面。门楣的深脊、白叉、腹面双管同舱口对齐。"""
    end = abs(z) == 3
    collar = end or (service and not z)
    m.box(0, y+7, z, 0, y+8, z, IRON)
    m.put(0, y+9, z, SEA if not z else ICE if collar else CHAR)
    for s in SIGNS:
        q = _View(m, s)
        q.box(1, y+7, z, 1, y+8, z, CHAR)
        q.box(3, y+7, z, 3, y+8, z, PALE)
        q.put(4, y+7, z, IRON)
        q.put(2, y-2, z, ICE if z in (-1, 1) else IRON)
        if collar:
            q.box(2, y+7, z, 2, y+8, z, ASH)
            q.put(3, y+9, z, PALE)
            q.box(5, y, z, 5, y+6, z, ALLOY)
            q.box(5, y+2, z, 5, y+4, z, PALE)
            q.put(5, y+3, z, SEA if not end else PIN)
            q.box(3, y-1, z, 5, y-1, z, ASH)
            q.put(2, y-2, z, SEA if not z else IRON)
        elif service:
            q.put(4, y+1, z, WELD)
        else:
            q.put(2, y+7, z, 'blue_stained_glass')


def tie(m, rise, variant):
    """两条外桁跨过整道舱缝。观察段用端部撑叉，维修段把力收在中间的气密箍上。"""
    def floor(z):
        return ((z+3)*rise+3)//6

    slope = 2 if variant else -2
    braces = (0,) if variant else (-2, 2)
    for z in range(-3, 4):
        y = floor(z)
        _lock(m, z, y, variant)
        for s in SIGNS:
            q = _View(m, s)
            # 双层弦杆在最大坡度时仍重合一层。接头的外沿保留隔热白，灯路向内。
            q.box(11, y+11, z, 13, y+11, z, IRON)
            q.box(12, y+12, z, 13, y+12, z, PALE)
            q.put(11, y+12, z, SEA if not z else ICE)
            q.box(10, y-1, z, 11, y-1, z, IRON)
            q.put(10, y-2, z, PALE)
            q.put(11, y-2, z, ICE if abs(z) < 2 else WELD)
            if abs(z) == 3:
                q.put(13, y+11, z, ALLOY)
                q.box(6, y-1, z, 10, y-1, z, IRON)
                q.box(6, y-2, z, 9, y-2, z, ALLOY)
                q.put(7, y-1, z, PIN)

            # 斜腹杆跨过两层弦的高差，逐截面搭到上一站的绝对高度。
            h = y+5+slope*z
            if z > -3:
                prev = floor(z-1)+5+slope*(z-1)
                q.box(11, prev, z, 11, h, z, WELD if variant else ALLOY)
            if not z:
                q.box(11, y+4, z, 12, y+6, z, WELD)
                q.put(12, y+5, z, PIN)
                q.put(12, y+6, z, FIRE)

            if z in braces:
                # 从窗外上、下两侧引出分叉，舷窗与外桁之间可直接看到星空。
                for i in range(5):
                    q.box(4+i, y+7+i, z, 5+i, y+7+i, z, ASH)
                q.box(9, y+11, z, 10, y+11, z, ALLOY)
                q.box(5, y, z, 7, y, z, ASH)
                q.box(7, y-1, z, 9, y-1, z, ALLOY)
                q.put(7, y+10, z, PIN)
            if variant:
                # 维修闸外多一对护翼、两条绝缘管。护翼只包住上弦中段。
                if abs(z) < 3:
                    q.box(14, y+10, z, 14, y+11, z, ASH)
                    q.put(14, y+11, z, PALE if z else SEA)
                q.box(8, y+5, z, 8, y+6, z, WELD)
                if z in (-3, 0, 3):
                    q.box(5, y+5, z, 8, y+5, z, IRON)
                    q.put(8, y+6, z, FIRE if z else PIN)
                if not z:
                    q.box(9, y+5, z, 10, y+5, z, ALLOY)


def _hardpoints(m, zone):
    """与下方岩台或上方悬架交接。穿过四角的受力柱与底部十字爪共轴。"""
    _, skin, band, _ = _LIVERY[zone]
    for q in _corners(m):
        q.box(12, -1, 12, 14, 0, 14, IRON)
        for beam in (q, q.across()):
            beam.box(10, -1, 12, 13, -1, 13, WELD)
            beam.box(11, -2, 13, 14, -2, 13, IRON)
            beam.box(12, -3, 13, 14, -3, 13, CHAR)
        q.put(13, -3, 13, PIN)
        q.box(13, -2, 13, 13, 18, 13, IRON)
        q.box(13, 2, 13, 13, 10, 13, skin)
        for h in (2, 8, 15):
            q.put(13, h, 13, band)
        for h in (1, 12, 17):
            q.box(12, h, 13, 14, h, 13, IRON)
            q.box(13, h, 12, 13, h, 14, IRON)
            q.put(13, h, 13, PIN)
        q.put(13, 18, 13, PIN)


_HANGERS = {
    'collet': tuple((7*s, 14, 3*t) for s in SIGNS for t in SIGNS),
    'blackout': ((3, 13, -9), (-3, 13, 9)),
    'sounding': tuple((r*s, 13, r*t) for r in (6, 9) for s in SIGNS for t in SIGNS),
    'pendulum': ((6, 13, -7), (6, 13, 7)),
    'broken_shaft': ((8, 13, -4), (-8, 13, 4)),
    'seized': ((0, 12, 14), (0, 12, -14)),
}


def build(m: Model, name):
    zone, _, profile, draw = _PLANS[name]
    form, rig = silhouette(name)
    roof = _shell(m, zone, profile, form, rig)
    # 长梁可以穿进外壳的投影，只有壳外的段落实际落块，舷窗内侧始终留空。
    frame = Model()
    _rigging(frame, zone, form, rig)
    for (x, y, z), (block, _) in frame.blocks.items():
        if abs(x) == abs(z) == 13:
            continue
        if y < 0 or (x, z) not in roof or y >= roof[x, z][0]:
            m.put(x, y, z, block)
    _keel(m, zone, form, rig)
    _clevises(m, roof, form, rig)
    spawns, loot = draw(m)
    # 抬高顶板后沿原吊点续接到板底。
    for x, y, z in _HANGERS.get(name, ()):
        for h in range(y+1, roof[x, z][0]):
            m.put(x, h, z, WELD)
    _hardpoints(m, zone)
    # 止坠玻璃上嵌防滑垫，守卫脚下始终有不透明的整块支撑。
    for x, y, z in spawns:
        for i in span(x-1, x+1):
            for j in span(z-1, z+1):
                if m.blocks[i, y, j][0].endswith('glass'):
                    m.put(i, y, j, ALLOY if (i, j) == (x, z) else WELD)
    # 两道短嵌条标示物资座，余下的方块与容器朝向均由通用实现接管。
    for x, y, z in loot:
        m.put(x, y, z, PIN)
        for dx in SIGNS:
            if (x+dx, y, z) in m.blocks:
                m.put(x+dx, y, z, SUN)
    return {'spawns': list(spawns), 'loot': list(loot)}


# 一 · 换乘。橙色环向东西翻，蓝色环向南北翻。入口和换乘站锁定朝向。
def _bearing(q, z, r, paint):
    _eye(q, 0, 8, z, r, ASH, paint)
    _eye(q, 0, 8, z+1, r-1, IRON, paint)
    for s in SIGNS:
        q.box(r*s, 1, z, r*s, 8, z+1, WELD)
        q.put(r*s, 5, z, paint)
        q.put(r*s, 8, z, LIGHT)
        q.box((r-1)*s, 1, z-1, (r+1)*s, 2, z+2, IRON)


@_room(1, 'hub', '双环天球仪', 2, True)
def armillary(m):
    # 两对立环和一圈水平分度盘。南边的紫色吊轨从两立环之间穿出去。
    for s in SIGNS:
        _bearing(_View(m, 1, s), 6, 8, ICE)
        _bearing(_View(m, 1, s, True), 10, 6, FIRE)
        m.box(s*3, 9, 4, s*3, 9, 17, PLUM)
        m.box(s*3, 8, 14, s*3, 9, 14, ROSE)
        for b in span(5, 17):
            m.put(s*3, 0, b, ROSE)
            m.put(s*3, 0, -b, ICE)
            m.put(b*s, 0, 3, FIRE if s > 0 else PALE)
    for radius, y in ((12, 0), (12, 10), (13, 11)):
        _halo(m, 0, y, 0, radius, SUN if y == 10 else IRON, LIGHT)
    for q in _corners(m):
        q.box(9, 10, 9, 13, 10, 9, ALLOY)
        q.box(13, 10, 9, 13, 10, 13, WELD)
    return (), ((-6, 0, 14), (6, 0, -14))


@_room(1, 'junction', '下弦换轴闸', 1, True)
def lower_dial(m):
    for s in SIGNS:
        _bearing(_View(m, 1, s), 7, 7, ICE)
        _pad(_View(m, s, -s), 10, 10, 3, FIRE, 'x')
        m.box(-16, 11, s*4, 16, 11, s*4, FIRE)
        m.box(s*4, 9, -16, s*4, 9, 16, ICE)
        for t in SIGNS:
            m.box(s*4, 9, t*4, s*4, 18, t*4, WELD)
            m.put(s*4, 9, t*4, LIGHT)
    _halo(m, 0, 10, 0, 6, IRON, SUN)
    return (), ((-10, 3, 10),)


@_room(1, 'hall', '恒星时环廊')
def transit_clock(m):
    for r, y in ((7, 10), (10, 9), (14, 8)):
        _halo(m, 0, y, 0, r, ASH, SUN)
        _halo(m, 0, 0, 0, r, CHAR, SUN)
    for q in _corners(m):
        for i in range(5):
            q.box(5+i, 8, 13-i, 5+i, 10, 13-i, IRON if i else SUN)
        q.box(6, 1, 6, 6, 10, 6, CHAR)
        q.box(5, 10, 5, 6, 10, 6, WELD)
        q.box(6, 8, 6, 13, 8, 6, ASH)
        q.box(6, 8, 6, 6, 8, 14, ASH)
        q.put(6, 4, 6, LIGHT)
    return (), ((11, 0, -9),)


@_room(1, 'hall', '折叠登舱筒', 2)
def folded_tube(m):
    for z in (-12, -9, -6, 5, 6, 7, 8):
        _eye(m, 0, 5, z, 6, IRON if z % 2 else ASH, SUN)
    for s in SIGNS:
        m.box(6*s, 5, -15, 6*s, 5, -6, WELD)
        m.box(6*s, 5, 5, 6*s, 5, 15, WELD)
        _drum(_View(m), 11*s, 8*s, 2, 6, ASH, SUN)
    return (), ((-11, 0, 8),)


@_room(1, 'cache', '舷梯寄存架', 1)
def berth(m):
    for q in _corners(m):
        for x in (6, 9, 12):
            q.box(x, 1, 8, x, 7, 11, IRON)
            q.put(x, 3, 8, SUN)
            for y in (1, 4, 7):
                q.box(x-2, y, 9, x, y, 11, ALLOY)
                if y != 7:
                    q.box(x-2, y+1, 10, x-1, y+1, 11, AQUA if x == 6 else ASH)
        q.box(4, 8, 11, 13, 8, 11, WELD)
        q.put(9, 7, 8, LIGHT)
    return (), ((8, 0, 6), (-8, 0, -6))


@_room(1, 'skirmish', '错齿离合盘', 1)
def clutch(m):
    # 两排咬合齿之间可横切；两个高齿背后各有第二条绕行带。
    for q in _corners(m):
        for i in range(3):
            x, z = 6+3*i, 12-3*i
            h = (2, 6, 3)[i] if q.sx == q.sz else (5, 1, 2)[i]
            q.box(x-1, 1, z-1, x+1, h, z, WELD)
            q.box(x-1, h, z-1, x+1, h, z, SUN if i == 1 else ASH)
    _halo(m, 0, 0, 0, 10, IRON)
    return ((6, 0, 5), (-6, 0, -5), (5, 0, -7), (-5, 0, 7),
            (14, 0, -3), (-14, 0, 3), (3, 0, 14), (-3, 0, -14)), ((-10, 0, -12),)


@_room(1, 'skirmish', '剪式靠舷桥', 2)
def scissors(m):
    for s in SIGNS:
        q = _View(m, s, s)
        _pad(q, 9, 10, 4, SUN)
        for i in range(7):
            q.box(6+i, 1+i, -11, 7+i, 2+i, -10, ASH)
            q.box(6+i, 7-i, -11, 7+i, 8-i, -10, IRON)
        q.put(9, 4, -10, LIGHT)
        q.box(5, 9, -11, 13, 9, -10, SUN)
    return ((9, 4, 10), (-9, 4, -10), (-8, 0, 6), (8, 0, -6),
            (3, 0, 13), (-3, 0, -13), (14, 0, 4), (-14, 0, -4)), ((-6, 0, 13),)


@_room(1, 'crossfire', '双层对接栈道', 2)
def overpass(m):
    for s in SIGNS:
        _gantry(_View(m, s), ICE if s < 0 else FIRE)
        m.box(5*s, 1, -5, 6*s, 3, -6, CHAR)
        m.box(5*s, 1, 5, 6*s, 3, 6, ASH)
    _eye(m, 0, 6, 6, 6, IRON, SUN)
    return ((12, 7, -7), (-12, 7, 7), (-12, 7, -7), (12, 7, 7),
            (3, 0, -12), (-3, 0, 12), (-8, 0, 1), (8, 0, -1)), ((12, 7, 0),)


@_room(1, 'hold', '四向制动钳')
def calipers(m):
    for q in _corners(m):
        for k in range(6):
            q.box(5+k, 1, 10-k, 6+k, 2+min(k, 5-k), 11-k, IRON)
            q.put(5+k, 2+min(k, 5-k), 10-k, SUN)
        q.box(9, 1, 9, 10, 9, 10, WELD)
        q.box(9, 9, 9, 13, 9, 9, ASH)
    _halo(m, 0, 0, 0, 7, SUN)
    return ((-3, 0, 10), (10, 0, 3), (3, 0, -10), (-10, 0, -3),
            (6, 0, 13), (-6, 0, -13), (13, 0, -6), (-13, 0, 6)), ((-6, 0, 14),)


def _balcony(q, h, band):
    # 沿转角铺一条悬空弯道，两条登梯朝不同的舷门，弧内侧是可以直接跃下的缺口。
    for x in span(5, 14):
        for z in span(5, 14):
            if min(x, z) < 8 and max(x, z) < 12:
                continue
            d = hypot(x, z)
            if 11 < d <= 16:
                q.put(x, h, z, band if d < 12 or d > 15 else ALLOY)
    for a in (q, q.across()):
        a.box(9, h, 8, 12, h, 10, ASH)
        a.steps(10, 8, h, band)
        a.box(12, 1, 9, 12, h+1, 9, IRON)
        a.put(12, h+1, 9, LIGHT)


@_room(1, 'cache', '软对接捕网', 2)
def docking_net(m):
    for q in _corners(m):
        for i in range(7):
            for j in range(7):
                h = 3+(i+j)//4
                q.put(6+i, h, 6+j, SUN if i == j else SMOKE)
                if i in (0, 6) and i+j and (i+j) % 4 == 0:
                    q.put(6+i, h-1, 6+j, WELD)
        q.box(12, 6, 12, 13, 6, 13, IRON)
        q.box(6, 1, 6, 6, 3, 6, CHAR)
    return (), ((11, 0, -10), (-11, 0, 10))


@_room(1, 'crossfire', '偏航扇台', 2)
def yaw_deck(m):
    for s in SIGNS:
        _balcony(_View(m, s, s), 5, SUN)
        q = _View(m, s, -s)
        _eye(q, 9, 5, 8, 5, IRON, SUN)
        q.box(8, 1, 7, 10, 2, 9, WELD)
    return ((10, 5, 10), (-10, 5, -10), (9, 0, -12), (-9, 0, 12),
            (-7, 0, 4), (7, 0, -4), (3, 0, 13), (-3, 0, -13)), ((-5, 0, 13),)


@_room(1, 'hold', '减速锁舌', 1)
def arrestors(m):
    # 抱闸退到斜对角，长边守卫可绕轴，短边守卫沿直线切入。
    for s in SIGNS:
        q = _View(m, s, -s)
        q.box(6, 1, 5, 7, 6, 12, IRON)
        q.box(5, 1, 6, 12, 6, 7, CHAR)
        for y in (2, 5):
            q.box(6, y, 5, 7, y, 12, SUN)
            q.box(5, y, 6, 12, y, 7, ASH)
        q.box(6, 6, 6, 6, 12, 6, WELD)
        _halo(q, 9, 0, -9, 4, SUN, LIGHT)
    return ((-6, 0, -6), (6, 0, 6), (10, 0, -10), (-10, 0, 10),
            (3, 0, -11), (-3, 0, 11), (13, 0, 3), (-13, 0, -3)), ((-9, 0, -13),)


@_room(1, 'elite', '翻舵机座', 2)
def helm(m):
    _gantry(_View(m, -1, 1, True), FIRE)
    for x in (-7, 7):
        _eye(_View(m, swap=True), 7, 7, x, 6, ASH, SUN)
        m.box(x, 1, 7, x, 7, 8, WELD)
    m.box(-14, 8, 7, 14, 8, 7, IRON)
    _halo(m, 0, 8, 7, 4, SUN)
    return ((0, 7, -12), (-9, 7, -12), (9, 7, -12), (-4, 0, 9), (4, 0, 9),
            (11, 0, 4), (-11, 0, 4), (0, 0, 14)), ((12, 0, 9), (-12, 0, 9))


@_room(1, 'vault', '岁差万向环', 2, True)
def precession(m):
    # 两道直径 29/23 的斜环在不同方位上下翻转；北南视线从空心轴承穿过。
    for r, paint, flip in ((14, ICE, False), (11, FIRE, True)):
        q = _View(m, swap=flip)
        for x, z in _rim(r):
            y = 11 + round(x/4)
            q.box(x, y, z, x, y+1, z, IRON)
            q.put(x, y, z, LIGHT if not x*z else paint)
        _halo(q, 0, 0, 0, r, paint, PIN)
    for s in SIGNS:
        _bearing(_View(m, 1, s), 10, 8, ICE)
        _pad(_View(m, s, s), 12, 9, 3, FIRE, 'z')
    return ((0, 0, -12), (12, 3, 9), (-12, 3, -9), (6, 0, -6),
            (-6, 0, 6), (0, 0, 12), (10, 0, 0), (-10, 0, 0)), ((6, 0, 14), (-6, 0, -14))


# 二 · 白箍线。立式装料筒、可穿越的空栅和悬停在导套上方的拔杆架。
def _pencil(q, x, z, low, high):
    q.box(x, low, z, x, high, z, ASH)
    q.put(x, low, z, PIN)
    q.put(x, low+1, z, ICE)
    q.put(x, high-1, z, AQUA)
    q.put(x, high, z, IRON)


def _crown(q, x, z, low, high):
    # 中心杆已抽空，方形定位板内仍见四组吊在不同高度的空套管。
    q.box(x-3, high, z-3, x+3, high, z+3, WELD)
    q.box(x-1, high, z-1, x+1, high, z+1, SMOKE)
    for s in SIGNS:
        for t in SIGNS:
            a, b = x+s*2, z+t*2
            _pencil(q, a, b, low+int(s == t), high)
            q.box(a, high-2, b-t, a, high, b-t, PALE)
            q.put(a, high-2, b-t, LIGHT)


@_room(2, 'hall', '空束起拔台', 1)
def drawbench(m):
    for i, q in enumerate(_corners(m)):
        _crown(q, 9, 9, (3, 6, 4, 7)[i], 12)
        _halo(q, 9, 0, 9, 4, ICE, IRON)
        q.box(9, 12, 9, 9, 15, 9, WELD)
        q.box(9, 10, 5, 9, 10, 2, AQUA)
        q.box(9, 10, 5, 9, 12, 6, WELD)
    return (), ((-14, 0, 6),)


@_room(2, 'hall', '封帽洗消隧道', 2)
def rinse_arch(m):
    for s in SIGNS:
        for z in (5, 8, 11, 14):
            _eye(m, 0, 5, s*z, 5, PALE, ICE)
            m.box(5, 1, s*z, 5, 5, s*z, AQUA)
            m.box(-5, 1, s*z, -5, 5, s*z, AQUA)
        m.box(0, 10, s*4, 0, 10, s*16, ICE)
        m.put(0, 9, s*8, LIGHT)
        _drum(_View(m, s), 11, 8, 3, 6, PALE, ICE)
    return (), ((12, 0, -8),)


@_room(2, 'cache', '白瓷套袋库')
def sleeves(m):
    for q in _corners(m):
        for i in range(4):
            x = 5+i*2
            q.box(x, 1, 8, x+1, 1, 11, WELD)
            for z in (8, 11):
                _pencil(q, x, z, 2, 5+i)
        q.box(5, 9, 11, 12, 9, 11, PALE)
        q.box(5, 9, 11, 5, 9, 7, AQUA)
    return (), ((-9, 0, 5), (9, 0, -5))


@_room(2, 'ambush', '双排导棒梳')
def comb(m):
    # 一列齿落在甲板，另一列只剩顶夹。先在末齿背后接敌。
    for s in SIGNS:
        q = _View(m, s)
        for x in (6, 12):
            q.box(x, 10, -12, x, 10, 12, WELD)
            for z in (-11, -8, -5, 5, 8, 11):
                low = 1 if (x == 6) == (s*z < 0) else 7
                _pencil(q, x, z, low, 10)
                q.box(x-1, low, z, x+1, low, z, ICE)
    return ((9, 0, -10), (-9, 0, 10), (-9, 0, -7), (9, 0, 7),
            (14, 0, -4), (-14, 0, 4), (3, 0, 9), (-3, 0, -9)), ((6, 0, 13),)


@_room(2, 'ambush', '冷封盲井群', 1)
def blind_wells(m):
    for i, q in enumerate(_corners(m)):
        # 两座高筒遮住斜线，两座矮井的背后另有接近路径。
        _drum(q, 8, 8, 3, (10, 4, 10, 4)[i], PALE, ICE)
        if i % 2:
            _halo(q, 8, 5, 8, 3, AQUA, LIGHT)
        else:
            q.box(8, 10, 8, 8, 12, 8, WELD)
        q.box(8, 0, 12, 8, 0, 15, ICE)
    return ((12, 0, 4), (-12, 0, -4), (6, 0, -13), (-6, 0, 13),
            (4, 0, 12), (-4, 0, -12), (13, 0, -8), (-13, 0, 8)), ((-9, 0, 14),)


@_room(2, 'skirmish', '斜列吊鞍', 2)
def staggered_rails(m):
    # 两道平行错位的短轨。吊鞍两侧可以绕，跨轨需要越过两格高的压板。
    for s in SIGNS:
        q = _View(m, s, s)
        for i in range(9):
            x, z = 5+i, 13-i
            q.box(x, 0, z, x+1, 0, z, AQUA)
            q.box(x, 10, z, x+1, 10, z, PALE)
            if i in (0, 4, 8):
                _pencil(q, x, z, 1 if i != 4 else 5, 10)
                q.box(x-1, 1, z-1, x+1, 2, z+1, ASH)
        _pad(_View(m, s, -s), 9, 9, 2, ICE, 'xz')
    return ((6, 0, 6), (-6, 0, -6), (-9, 2, 9), (9, 2, -9),
            (-10, 0, -12), (10, 0, 12), (2, 0, -9), (-2, 0, 9)), ((15, 0, -5),)


@_room(2, 'hold', '四瓣慢化栅')
def baffle(m):
    _halo(m, 0, 0, 0, 7, AQUA, PIN)
    for q in _corners(m):
        # 内外两片挡栅留宽四的弯道，外栅拐回处挡住沿壁的直射。
        q.box(5, 1, 6, 7, 4, 6, WELD)
        q.box(7, 1, 5, 7, 4, 6, PALE)
        q.box(5, 4, 6, 7, 4, 6, ICE)
        q.box(7, 1, 11, 11, 6, 11, ASH)
        q.box(11, 1, 8, 11, 6, 11, PALE)
        q.box(7, 5, 11, 11, 5, 11, ICE)
        q.put(11, 4, 8, LIGHT)
    return ((7, 0, 9), (7, 0, -9), (-7, 0, -9), (-7, 0, 9),
            (11, 0, 3), (-11, 0, -3), (14, 0, -7), (-14, 0, 7)), ((-5, 0, -14),)


@_room(2, 'cache', '白箍校直架', 2)
def truing_jig(m):
    for s in SIGNS:
        q = _View(m, s)
        for y in (2, 5, 8):
            for t in SIGNS:
                q.box(8, y, 5*t, 10, y, 12*t, PALE)
            for z in (-12, -6, 6, 12):
                _pencil(q, 9, z, 1, 11)
                q.put(8, y, z, ICE)
        q.box(9, 11, -12, 9, 11, 12, WELD)
        _halo(q, 10, 0, 9, 4, AQUA)
    return (), ((13, 0, 7), (-13, 0, -7))


@_room(2, 'skirmish', '脱套散架场')
def loose_sleeves(m):
    for s in SIGNS:
        q = _View(m, s, s)
        _saddle(q, 8, 3, 5, 13, 2, PALE, AQUA)
        for x in (5, 8, 11):
            q.box(x, 1, -12, x+1, 1, -6, ICE)
            q.put(x, 1, -6, PIN)
        _crown(q, 8, -8, 6, 11)
        q.box(8, 11, -8, 8, 15, -8, WELD)
    return ((4, 0, 8), (-4, 0, -8), (8, 0, -3), (-8, 0, 3),
            (-13, 0, -9), (13, 0, 9), (14, 0, -8), (-14, 0, 8)), ((-8, 0, 14),)


@_room(2, 'hold', '插销闭锁栅', 1)
def safety_pins(m):
    for q in _corners(m):
        _crown(q, 8, 8, 3, 10)
        q.box(8, 10, 8, 8, 15, 8, IRON)
        for x, z in ((6, 6), (10, 10)):
            _drum(q, x, z, 1, 4, WELD, ICE)
        _halo(q, 8, 0, 8, 5, ICE)
    return ((7, 0, -13), (-7, 0, 13), (13, 0, 7), (-13, 0, -7),
            (-3, 0, -8), (3, 0, 8), (9, 0, -3), (-9, 0, 3)), ((5, 0, 14),)


@_room(2, 'elite', '空束计量天平', 2)
def balance(m):
    # 一端秤盘落地，另一端升至五格。空盘之间的杠杆穿过天平刀口。
    for s, h in ((1, 5), (-1, 2)):
        q = _View(m, s, s)
        _pad(q, 11, 11, h, ICE, 'xz')
        for x, z in ((8, 14), (14, 8)):
            q.box(x, h+1, z, x, 11, z, WELD)
            q.box(x, 11, z, 10, 11, z, IRON)
            q.box(10, 11, z, 10, 11, 11, IRON)
        _drum(q, 9, -9, 2, 8, AQUA, PALE)
        for i in range(11):
            y = 11 if i > 5 else 12
            q.box(i, y, i, i+1, 12, i+1, ICE)
    _halo(m, 0, 12, 0, 3, IRON, LIGHT)
    return ((10, 5, 11), (-10, 2, -11), (-6, 0, 5), (6, 0, -5),
            (-4, 0, 13), (4, 0, -13), (13, 0, -7), (-13, 0, 7)), ((-9, 0, 14), (9, 0, -14))


@_room(2, 'vault', '千针空芯冠', 2)
def collet(m):
    # 拔杆冠下是整块空坪，环形针床分三层退进，中心的贯穿孔对正顶窗。
    for r in (4, 7, 10):
        _halo(m, 0, 13, 0, r, PALE, ICE)
        _halo(m, 0, 0, 0, r, AQUA, PIN)
        for x, z in _rim(r):
            if (x-z) % 3 == 0:
                _pencil(m, x, z, 8+(10-r)//2, 13)
    for s in SIGNS:
        m.box(-13, 14, 3*s, 13, 14, 3*s, ICE)
        m.box(3*s, 14, -13, 3*s, 14, 13, WELD)
        _drum(_View(m, s, s), 11, 10, 2, 13, PALE, AQUA)
        _pad(_View(m, s, -s), 12, 10, 4, ICE)
    return ((0, 0, 11), (12, 4, -10), (-12, 4, 10), (6, 0, 6),
            (-6, 0, -6), (0, 0, -11), (12, 0, 3), (-12, 0, -3)), ((-5, 0, 14), (5, 0, -14))


# 三 · 散热帆。整片锁定东西向，热管沿两条脊线回到压板，翅片末端封黑边。
def _vanes(q, z, root, length, slope):
    for x in range(3, 3+length):
        y = root+(x-3)*slope//4
        q.box(x, y, z-1, x, y+1, z+1, SEAM)
        q.box(x, y+1, z-1, x, y+1, z+1, CHAR if x % 4 else WELD)
        q.put(x, y, z, AQUA if x % 4 else ASH)
    q.box(2, root, z-1, 3, root+1, z+1, WELD)
    q.put(3, root, z, LIGHT)


def _fin(q, x, z, h):
    # 斜装在隔热垫上的散热板；射线能穿过板与板之间的间隔。
    for i in range(h):
        a = x+i//3
        q.box(a, i+1, z, a, i+1, z+4, IRON if i % 3 else WELD)
        for b in (z, z+4):
            q.box(a, i+1, b, x+(i+1)//3, i+1, b, AQUA)
    q.box(x-1, 1, z, x+1, 1, z+4, COAL)


@_room(3, 'hall', '掠日热管廊', 0, True)
def heatpipe(m):
    for s in SIGNS:
        q = _View(m, s)
        q.box(2, 10, -16, 2, 11, 16, IRON)
        for z in range(-12, 13, 4):
            _vanes(q, z, 10, 14-abs(z)//3, -1)
        q.box(11, 1, -9, 11, 7, -9, ASH)
        q.box(11, 1, 9, 11, 7, 9, ASH)
    return (), ((-10, 0, 6),)


@_room(3, 'hall', '背光测温脊', 1, True)
def darkside(m):
    _gantry(_View(m), AQUA)
    for z in (-11, -6, 6, 11):
        _vanes(_View(m, -1), z, 7, 12, 1)
        m.box(-3, 7, z, -3, 14, z, WELD)
    for x in (-14, -8):
        m.box(x, 1, -11, x, 2, -5, CHAR)
        m.box(x, 3, -11, x, 3, -5, AQUA)
    return (), ((12, 7, 0),)


@_room(3, 'cache', '折帆根铰', 2, True)
def root_hinge(m):
    for q in _corners(m):
        _saddle(q, 9, 5, 8, 12, 3, IRON, AQUA)
        q.box(8, 1, 9, 10, 2, 11, WELD)
        for i in range(3):
            q.box(8+i*2, 8, 9, 8+i*2, 9+i, 12, CHAR)
        q.box(6, 0, 5, 12, 0, 5, AQUA)
    return (), ((9, 0, 5), (-9, 0, -5))


@_room(3, 'crossfire', '双翼断桥', 0, True)
def split_spar(m):
    # 两座实台在断口相望。中间没有落差惩罚，透光底板上另有一对横向守卫。
    for s in SIGNS:
        q = _View(m, s, s)
        _pad(q, 11, 11, 5, AQUA, 'x')
        q.box(7, 5, 5, 12, 5, 7, ALLOY)
        q.box(7, 5, 5, 8, 5, 7, AQUA)
        q.box(7, 5, 3, 8, 5, 4, IRON)
        q.box(7, 1, 7, 7, 4, 7, CHAR)
        _fin(q, 6, -11, 8)
        _fin(q, 12, -10, 5)
    return ((10, 5, 10), (-10, 5, -10), (-9, 0, 6), (9, 0, -6),
            (-1, 0, -12), (1, 0, 12), (-12, 0, 2), (12, 0, -2)), ((-5, 0, 14),)


@_room(3, 'crossfire', '阴面横梁', 1, True)
def shadow_spar(m):
    _gantry(_View(m, 1, 1, True), AQUA)
    for s in SIGNS:
        _pad(_View(m, s, -1), 10, 9, 3, ASH)
        _fin(_View(m, s), 5, -10, 5)
        m.box(6*s, 1, 5, 6*s, 3, 7, IRON)
        m.box(6*s, 4, 5, 6*s, 4, 7, AQUA)
    return ((-7, 7, 12), (10, 3, -9), (7, 7, 12), (-10, 3, -9),
            (-13, 0, 4), (13, 0, 4), (3, 0, -13), (-3, 0, -13)), ((0, 7, 12),)


@_room(3, 'ambush', '收拢鳃片', 0, True)
def gills(m):
    for q in _corners(m):
        _fin(q, 5, 6, 9)
        _fin(q, 11, 9, 5)
        q.box(5, 0, 5, 13, 0, 5, AQUA)
        q.box(5, 10, 9, 11, 10, 9, IRON)
    return ((8, 0, 10), (-8, 0, -10), (8, 0, -10), (-8, 0, 10),
            (13, 0, 5), (-13, 0, -5), (4, 0, -13), (-4, 0, 13)), ((-8, 0, 5),)


@_room(3, 'skirmish', '止坠格栅', 2, True)
def safety_net(m):
    for s in SIGNS:
        q = _View(m, s, -s)
        for i in range(8):
            q.box(5+i, 1, 12-i, 6+i, 1+(i % 3), 13-i, WELD)
            q.put(5+i, 1+i % 3, 12-i, AQUA)
        q.box(5, 1, -6, 12, 2, -6, IRON)
        q.box(10, 1, -7, 10, 3, -13, IRON)
        q.put(10, 3, -7, LIGHT)
    for u, v in _rim(11):
        m.put(u, 0, v, ASH)
    return ((-7, 0, -9), (7, 0, 9), (5, 0, -5), (-5, 0, 5),
            (12, 0, -10), (-12, 0, 10), (-3, 0, -13), (3, 0, 13)), ((-14, 0, -6),)


@_room(3, 'cache', '余热回收槽', 2, True)
def dry_trough(m):
    for q in _corners(m):
        for z in (7, 11):
            q.box(5, 1, z, 14, 3, z, IRON)
            q.box(5, 3, z, 14, 3, z, AQUA)
        for x in (5, 8, 11, 14):
            q.box(x, 1, 8, x, 1, 10, WELD)
        q.box(14, 1, 8, 14, 7, 10, CHAR)
        _vanes(q, 9, 9, 12, -1)
    return (), ((6, 0, 9), (-6, 0, -9))


@_room(3, 'ambush', '断帆遮光幕', 2, True)
def blackout(m):
    for s in SIGNS:
        q = _View(m, s, s)
        for i in range(10):
            h = 1+abs(5-i)
            q.box(5+i, h, 7, 5+i, 11, 7, COAL if i % 3 else WELD)
            q.put(5+i, h, 7, AQUA)
        q.box(5, 11, 7, 14, 12, 7, IRON)
        _vanes(q, -9, 8, 11, -2)
        q.box(3, 8, -9, 3, 13, -9, IRON)
    return ((10, 0, 11), (-10, 0, -11), (6, 0, -10), (-6, 0, 10),
            (13, 0, 3), (-13, 0, -3), (-3, 0, 14), (3, 0, -14)), ((-10, 0, 5),)


@_room(3, 'skirmish', '逆折板滩', 1, True)
def folded_panels(m):
    # 内折叶片成为两级矮坎，外折叶片高过人头。突进可以选正面翻越或绕过翅尖。
    for q in _corners(m):
        for i in range(9):
            h = 1+i//3
            q.box(i+5, 1, 6, i+5, h, 7, WELD)
            q.box(i+5, h, 6, i+5, h, 7, AQUA)
        q.box(11, 1, 8, 12, 3, 10, IRON)
        q.put(11, 3, 10, LIGHT)
    return ((7, 0, -10), (-7, 0, 10), (7, 0, 10), (-7, 0, -10),
            (12, 0, 3), (-12, 0, -3), (3, 0, -12), (-3, 0, 12)), ((14, 0, -9),)


@_room(3, 'elite', '日蚀追踪架', 1, True)
def eclipsed(m):
    # 立式遮阳屏只挡住一侧的中程视线。屏背有两条并行步梯，屏前空出长跑道。
    _gantry(_View(m, -1), AQUA)
    for z in (-5, 5):
        for y in range(2, 12):
            w = min(2, min(y-2, 11-y))
            m.box(-7, y, z-w, -7, y, z+w, COAL if y % 3 else WELD)
            m.put(-7, y, z, AQUA)
        m.box(-7, 1, z, -7, 12, z, IRON)
    _pad(_View(m), 10, 10, 4, AQUA, 'xz')
    _vanes(_View(m), -8, 11, 13, -1)
    m.box(2, 12, -8, 2, 19, -8, WELD)
    return ((-12, 7, 0), (10, 4, 10), (-12, 7, -7), (-12, 7, 7),
            (9, 0, -8), (4, 0, -12), (-4, 0, 12), (11, 0, 0)), ((-14, 0, -5), (13, 0, -10))


@_room(3, 'vault', '永夜开伞台', 0, True)
def night_sail(m):
    # 伞骨由低到高展开，最宽处跨 35 格。两面坡顶在脊线错半层，东西各有一条攀回路线。
    for s in SIGNS:
        q = _View(m, s)
        q.box(2, 11, -15, 2, 13, 15, WELD)
        for z in range(-12, 13, 4):
            _vanes(q, z, 11+int(s > 0), 15-abs(z)//2, 2)
        for z in (-12, 12):
            q.box(2, 13, z, 13, 13, z, IRON)
            q.box(13, 13, z, 13, 13, z+(1 if z > 0 else -1), IRON)
        _pad(_View(m, s, -s), 12, 10, 4, AQUA)
        _fin(_View(m, s, s), 10, 6, 7)
    _halo(m, 0, 0, 0, 9, ASH, LIGHT)
    return ((0, 0, -13), (-12, 4, 10), (12, 4, -10), (-7, 0, -6),
            (7, 0, 6), (0, 0, 12), (-13, 0, -3), (13, 0, 3)), ((6, 0, -14), (-6, 0, 14))


# 四 · 琥珀线。备用上料全程横移。封盖、滚轮、轨床和翻罐器在同一条轴线上。
def _flask(q, z, start, end, r=2):
    side = q.across()
    _saddle(side, z, 2+r, start, end, r, RUST, FIRE)
    for x in (start+1, end-1):
        q.box(x, 1, z-r, x, 1, z+r, IRON)
        q.put(x, 2, z-r, PIN)
        q.put(x, 2, z+r, PIN)
    for d in (-r, r):
        q.box(start-1, 0, z+d, end+1, 0, z+d, CHAR)


def _crescent(q, band, wide=False):
    """半圆形回马道。两端各一座宽梯，贴外弧有挡板，可向内切落。"""
    for x in span(-15, 15):
        for z in span(0, 15):
            r = hypot(x, z)
            if 10.5 < r < 15.6 and (not wide or max(abs(x), z) > 8):
                q.put(x, 7, z, band if r < 11.5 else ALLOY)
                if r >= 14.8:
                    q.put(x, 8, z, IRON)
                    if abs(x) == 10 and z == 11:
                        q.box(x, 1, z, x, 6, z, WELD)
                        q.put(x, 8, z, LIGHT)
    for s in SIGNS:
        q.box(11*s, 7, -2, 15*s, 7, 0, ALLOY)
        q.steps(13*s, -2, 7, band)


@_room(4, 'hall', '横移辊床', 2)
def roller_bed(m):
    for s in SIGNS:
        q = _View(m, s, s)
        _flask(q, 9, 5, 15, 3)
        for x in range(4, 16, 2):
            q.box(x, 1, -11, x, 1, -6, ALLOY)
            q.put(x, 1, -6, PIN)
        for z in (-12, -5):
            q.box(4, 1, z, 15, 1, z, FIRE)
    return (), ((-8, 0, -4),)


@_room(4, 'hall', '隔舱试压筒')
def proof_tube(m):
    for s in SIGNS:
        q = _View(m, s, 1, True)
        _eye(q, 0, 6, 10, 6, RUST, FIRE)
        _eye(q, 0, 6, 12, 6, WELD, FIRE)
        for x in (-6, 6):
            q.box(x, 1, 9, x, 5, 13, IRON)
        _saddle(q, 8, 5, -11, -6, 2, WELD, SUN)
        for z in (-10, -7):
            q.box(7, 1, z, 9, 3, z, IRON)
    return (), ((-5, 0, 13),)


@_room(4, 'cache', '废套箍栈', 1)
def ferrules(m):
    for i, q in enumerate(_corners(m)):
        for x in range(6, 12-i):
            _eye(q.across(), 9, 4, x, 3, RUST if x % 2 else IRON, FIRE)
        q.box(5, 1, 7, 12, 1, 11, WELD)
        q.box(5, 2, 7, 12, 2, 7, IRON)
    return (), ((9, 0, 5), (-9, 0, -5))


@_room(4, 'hold', '封罐十字鞍', 2)
def cradle(m):
    # 两组封罐彼此错转九十度，内端留一条直通中心的步行带。
    for q in _corners(m):
        line = q if q.sx == q.sz else q.across()
        _flask(line, 7, 6, 14)
        line.box(7, 1, 12, 11, 2, 12, CHAR)
        line.put(7, 2, 12, LIGHT)
    _halo(m, 0, 0, 0, 6, FIRE)
    return ((4, 0, 9), (-9, 0, 4), (-4, 0, -9), (9, 0, -4),
            (12, 0, 3), (-12, 0, -3), (3, 0, -12), (-3, 0, 12)), ((-5, 0, -14),)


@_room(4, 'hold', '环轨分度器')
def indexer(m):
    for r in (7, 12, 14):
        _halo(m, 0, 0, 0, r, IRON if r != 12 else FIRE)
    for q in _corners(m):
        for i in range(6):
            x, z = 5+i, 11-i
            q.box(x, 1, z, x+1, 2 if i < 3 else 4, z+1, RUST)
            q.put(x, 2 if i < 3 else 4, z, PIN if i % 2 else FIRE)
        q.box(9, 8, 9, 12, 8, 12, WELD)
        q.box(10, 4, 7, 10, 8, 10, IRON)
        q.put(9, 8, 9, LIGHT)
    return ((3, 0, 8), (-3, 0, -8), (8, 0, -3), (-8, 0, 3),
            (12, 0, 10), (-12, 0, -10), (9, 0, -12), (-9, 0, 12)), ((-14, 0, 4),)


@_room(4, 'crossfire', '三层转运辙', 1)
def points(m):
    # 北路高桥，南路两条分度不同的滚床。低侧能从罐头后方穿过。
    _gantry(_View(m, -1, 1, True), FIRE)
    _pad(_View(m), 10, 10, 4, FIRE, 'xz')
    _flask(_View(m, -1), 9, 5, 14)
    for z in (6, 12):
        m.box(-15, 0, z, 15, 0, z, RUST)
        m.box(-3, 0, z, 3, 0, z, SUN)
    return ((7, 7, -12), (10, 4, 10), (-7, 7, -12), (-5, 0, 5),
            (-10, 0, 13), (4, 0, 14), (0, 0, -8), (12, 0, -3)), ((0, 7, -12),)


@_room(4, 'ambush', '分离式防爆闸', 2)
def blast_gate(m):
    # 同轴的两道半闸一升一落。相背的两条敞开边能切到后场。
    for s in SIGNS:
        q = _View(m, s, s)
        for x, low in ((6, 1), (12, 7)):
            q.box(x, low, 4, x+1, 11, 12, CHAR)
            for z in (4, 8, 12):
                q.box(x, low, z, x+1, 11, z, WELD)
            q.box(x, low, 4, x+1, low, 12, FIRE)
            q.put(x, low, 4, LIGHT)
        _flask(q, -9, 7, 14)
    return ((10, 0, 7), (-10, 0, -7), (4, 0, -11), (-4, 0, 11),
            (12, 0, -4), (-12, 0, 4), (3, 0, 7), (-3, 0, -7)), ((8, 0, 14),)


@_room(4, 'cache', '隔热瓦样架')
def tiles(m):
    for q in _corners(m):
        q.box(6, 1, 9, 12, 2, 12, IRON)
        for x, skin in enumerate((WELD, RUST, FIRE, CHAR, SEAM, ASH), 6):
            q.box(x, 3, 10, x, 4+x % 3, 11, skin)
            q.put(x, 3, 9, skin)
        q.box(6, 8, 11, 12, 8, 11, WELD)
        q.box(12, 3, 11, 12, 8, 11, CHAR)
    return (), ((10, 0, -7), (-10, 0, 7))


@_room(4, 'crossfire', '卸料弓桥')
def bow_bridge(m):
    _crescent(_View(m, 1, -1), FIRE)
    for s in SIGNS:
        _flask(_View(m, s), 8, 6, 11, 3)
        m.box(s*11, 1, 6, s*12, 5, 10, ASH)
        m.put(s*12, 4, 8, FIRE)
    return ((9, 7, -9), (-9, 7, -9), (0, 7, -13), (4, 0, 11),
            (-4, 0, 11), (10, 0, -4), (-10, 0, -4), (0, 0, 7)), ((9, 0, 13),)


@_room(4, 'ambush', '残轨盲弯', 1)
def dead_curve(m):
    for s in SIGNS:
        q = _View(m, s, s)
        for i in range(7):
            n = 13-i
            q.box(6+i, 1, n, 7+i, 6, n+1, IRON)
            q.box(6+i, 4, n, 7+i, 4, n+1, FIRE)
            q.put(6+i, 0, n-2, FIRE)
        _saddle(q, 9, 4, -13, -6, 3, RUST, FIRE)
    return ((10, 0, 14), (-10, 0, -14), (-4, 0, 5), (4, 0, -5),
            (8, 0, 4), (-8, 0, -4), (-14, 0, 6), (14, 0, -6)), ((-4, 0, -14),)


@_room(4, 'elite', '断轨翻罐器', 2)
def tipper(m):
    # 抬起一头的翻罐架。断开的下轨可贴身切入，斜面外另设两座反向阶梯。
    for s in SIGNS:
        q = _View(m, 1, s)
        for i in range(12):
            h = 3+i//2
            q.box(i+4, h, 7, i+4, h+1, 11, RUST)
            q.put(i+4, h, 7, FIRE)
            q.put(i+4, h, 11, FIRE)
            if i in (1, 9):
                q.box(i+4, 1, 8, i+4, h-1, 10, IRON)
        _pad(_View(m, -1, s), 10, 10, 4 if s > 0 else 2, SUN, 'x')
        _eye(q.across(), 9, 8, 12, 5, IRON, FIRE)
    return ((-10, 4, 10), (10, 0, 9), (10, 0, -9), (-10, 2, -10),
            (6, 0, 4), (-6, 0, -4), (4, 0, -14), (-4, 0, 14)), ((8, 0, 14), (8, 0, -14))


@_room(4, 'vault', '琥珀虹膜隔离仓', 2, True)
def iris(m):
    # 完整盲盖被吊至北舷。两道棘轮各自缺半圈，未卸的导轨从下方穿过。
    _crescent(_View(m), FIRE, wide=True)
    for r, z in ((8, -13), (7, -12), (5, -11)):
        _eye(m, 0, 8, z, r, IRON if r != 7 else FIRE, SUN)
    for i in span(-7, 7):
        for j in span(-7, 7):
            d = hypot(i, j)
            if 3 < d <= 7 and (8+j >= 7 or abs(i) > 4):
                m.put(i, 8+j, -13, RUST if (i*j > 0) == (abs(i) > abs(j)) else WELD)
    for s in SIGNS:
        m.box(s*5, 8, -13, s*5, 8, -11, IRON)
        m.box(9*s, 1, -13, 9*s, 10, -12, CHAR)
        m.box(8*s, 9, -13, 9*s, 9, -12, FIRE)
        m.box(s*4, 0, -15, s*4, 0, 12, FIRE)
    return ((0, 7, 13), (-10, 7, 8), (10, 7, 8), (-6, 0, -5), (6, 0, -5),
            (0, 0, -10), (11, 0, 4), (-11, 0, 4)), ((-6, 0, 13), (6, 0, 13))


# 五 · 卸芯井。罩壳之下只有空夹头和一张承接网。紫色旁路接已经拆空的滤压工位。
def _grab(q, x, z, low, high, width):
    # 两瓣吊爪各有吊索、转轴和内扣的短指。
    q.box(x-width, high, z, x+width, high, z, IRON)
    for s in SIGNS:
        a = x+s*width
        q.box(a, low+2, z, a, high-1, z, WELD)
        q.box(a, low, z-1, a, low+3, z+1, PLUM)
        q.box(a, low, z, a-s, low, z, ROSE)
        q.put(a, low+2, z-1, PIN)
        q.put(a, low+2, z+1, PIN)
        q.put(a, high, z, LIGHT)
    q.put(x, high, z, ROSE)


@_room(5, 'hall', '空钩回送带', 1)
def hook_return(m):
    for x in (-9, 9):
        m.box(x, 11, -14, x, 12, 14, WELD)
        for z in (-10, -5, 0, 5, 10):
            _grab(m, x, z, 7 if not z else (2 if x*z > 0 else 5), 11, 2)
    for z in (-10, 10):
        m.box(-10, 12, z, 10, 12, z, PLUM)
    return (), ((-13, 0, -6),)


@_room(5, 'hall', '深井观测碟', 2)
def sounding(m):
    for r in (5, 9, 13):
        _halo(m, 0, 0, 0, r, ROSE, LIGHT)
        _halo(m, 0, 11, 0, r, ASH, PLUM)
        for x, z in _rim(r):
            if (abs(x)-abs(z)) % 5 == 0:
                m.box(x, 10, z, x, 13, z, WELD)
    for s in SIGNS:
        _pad(_View(m, s, s), 10, 10, 4, ROSE, 'xz')
        m.box(s*10, 5, s*13, s*12, 5, s*13, CHAR)
    return (), ((-10, 4, -10),)


@_room(5, 'cache', '耀魂余灰滤压室', 1)
def filter_press(m):
    # 用深浅不同的陶板表达滤饼剥离过程，空出来的那组露出透光滤网。
    for i, q in enumerate(_corners(m)):
        q.box(5, 1, 8, 12, 1, 12, IRON)
        for x in (5, 12):
            q.box(x, 1, 8, x, 8, 12, WELD)
            q.put(x, 5, 8, LIGHT)
        for k in range(3):
            x = 6+2*k
            q.box(x, 2, 9, x, 6, 11, 'purple_stained_glass')
            if k < i:
                q.box(x+1, 2, 9, x+1, 6, 11, PLUM if k == 0 else 'magenta_terracotta')
            q.box(x, 7, 8, x+1, 7, 12, ASH)
        q.box(6, 0, 7, 10, 0, 7, ROSE)
    return (), ((-8, 0, -6), (8, 0, 6))


@_room(5, 'skirmish', '摆锤死点')
def pendulum(m):
    # 相邻配重不等高，可从一只下方穿行、绕到另一只背后。
    for i, q in enumerate(_corners(m)):
        h = (1, 6, 1, 4)[i]
        q.box(6, h, 6, 10, h+4, 9, IRON)
        q.box(7, h+1, 5, 9, h+3, 10, WELD)
        for x in (6, 10):
            q.box(x, h, 7, x, 13, 7, CHAR)
            q.put(x, h+2, 6, ROSE)
        q.box(6, 12, 7, 10, 12, 7, PLUM)
        _halo(q, 8, 0, 8, 4, PLUM)
    return ((-8, 0, 8), (11, 0, -4), (5, 0, 12), (-5, 0, -12),
            (13, 0, 7), (-13, 0, -7), (4, 0, -9), (-4, 0, 9)), ((9, 0, -13),)


@_room(5, 'skirmish', '折柄套环', 1)
def split_handle(m):
    # 退到两侧的半环一立一卧，圆弧内外都能跑刀。
    for s in SIGNS:
        q = _View(m, s, s)
        _eye(q, 9, 5, 8, 5, IRON, ROSE)
        _eye(q, 9, 5, 9, 5, ASH, PLUM)
        q.box(9, 10, 8, 9, 13, 8, IRON)
        for x, z in _rim(5):
            if x+z < 3:
                q.box(9+x, 1, -9+z, 9+x, 2, -9+z, WELD)
                q.put(9+x, 2, -9+z, ROSE)
    return ((9, 0, 5), (-9, 0, -5), (-9, 0, 9), (9, 0, -9),
            (8, 0, 12), (-8, 0, -12), (14, 0, 3), (-14, 0, -3)), ((-5, 0, 14),)


@_room(5, 'hold', '十字吊索阵', 2)
def cross_tackle(m):
    # 四根偏心挂索围出小菱形。甲板外一圈承接网没有围栏，可以绕开爪尖。
    for s in SIGNS:
        m.box(6*s, 12, -15, 6*s, 12, 15, IRON)
        m.box(-15, 12, 6*s, 15, 12, 6*s, PLUM)
        _grab(m, 0, 6*s, 1, 12, 6)
        _grab(_View(m, swap=True), 0, 11*s, 5, 12, 6)
    _halo(m, 0, 0, 0, 6, ROSE, LIGHT)
    return ((8, 0, -10), (-8, 0, 10), (8, 0, 10), (-8, 0, -10),
            (11, 0, 1), (-11, 0, -1), (1, 0, 11), (-1, 0, -11)), ((5, 0, -14),)


@_room(5, 'crossfire', '悬盘接力井', 1)
def relay_pans(m):
    # 四块落脚面顺时针升高，低处能借阴影穿过高盘下方。
    spots = []
    for q, h in zip(_corners(m), (2, 4, 6, 3)):
        _pad(q, 10, 12, h, ROSE)
        for x in (7, 13):
            q.box(x, h, 9, x, 12, 9, IRON)
            q.put(x, h+1, 9, ROSE)
        q.box(7, 12, 9, 13, 12, 9, PLUM)
        spots.append(q.pos(10, h, 12))
    return (spots[2], spots[0], spots[1], spots[3], (-4, 0, -8),
            (4, 0, 8), (-14, 0, 4), (14, 0, -4)), ((-5, 0, 13),)


@_room(5, 'cache', '吊篮寄存层', 2)
def baskets(m):
    for q in _corners(m):
        h = 2 if q.sx == q.sz else 5
        _pad(q, 10, 11, h, ROSE)
        for x in (7, 13):
            q.box(x, h+1, 8, x, 13, 8, PLUM)
            q.box(x, h+1, 8, x, h+1, 13, WELD)
        q.box(7, 13, 8, 13, 13, 8, IRON)
        q.box(10, 13, 8, 10, 18, 8, WELD)
    return (), ((10, 2, 11), (-10, 5, 11))


@_room(5, 'hold', '分离阀座', 1)
def release_jaws(m):
    # 断开的承接环还剩三圈护唇，四处缺口各有不同长度的退让空间。
    for i, q in enumerate(_corners(m)):
        for r in (10, 11, 12):
            for x, z in _rim(r):
                if min(x, z) >= 4+i:
                    q.box(x, 1, z, x, r-9, z, PLUM if r < 12 else WELD)
                    q.put(x, r-9, z, ROSE if r == 11 else ASH)
        _grab(q, 8, 9, 6, 12, 3)
        q.box(10, 12, 9, 10, 18, 9, CHAR)
    return ((6, 0, 5), (-6, 0, -5), (-5, 0, 6), (5, 0, -6),
            (3, 0, 13), (-3, 0, -13), (13, 0, -4), (-13, 0, 4)), ((-10, 0, 12),)


@_room(5, 'crossfire', '龙门桁车', 2)
def traveller(m):
    _gantry(_View(m, -1), PLUM)
    for z in (-9, 9):
        m.box(-14, 13, z, 14, 13, z, IRON)
        m.box(13, 1, z, 14, 12, z, WELD)
        _grab(m, 7, z, 2, 13, 3)
        m.box(-14, 8, z, -14, 13, z, PLUM)
    return ((-12, 7, -8), (-12, 7, 8), (7, 0, 9), (7, 0, -9),
            (12, 0, 3), (12, 0, -3), (-4, 0, 12), (-4, 0, -12)), ((-12, 7, 0),)


@_room(5, 'elite', '逆卷扬机', 2)
def winding(m):
    _crescent(_View(m, swap=True), ROSE)
    for z in (-8, 8):
        q = _View(m, 1, -1, True)
        _saddle(q, z, 7, 5, 14, 3, PLUM, ROSE)
        for x in (-7, -12):
            m.box(x, 1, z-2, x, 4, z+2, IRON)
            m.box(x, 10, z, x, 14, z, WELD)
        m.box(-14, 1, z-3, -5, 1, z-3, CHAR)
    return ((13, 7, 0), (9, 7, -9), (9, 7, 9), (-11, 0, -3), (-11, 0, 3),
            (-3, 0, 10), (-3, 0, -10), (6, 0, 0)), ((6, 0, -9), (6, 0, 9))


@_room(5, 'vault', '落星空井', 2, True)
def extraction(m):
    # 撤芯留下的圆孔：上下刻度同轴，吊架脱离接收槽，正下方是透明接人网。
    for r in (6, 9, 12, 15):
        _halo(m, 0, 0, 0, r, PLUM if r % 2 else ASH, LIGHT)
        _halo(m, 0, 11 if r < 12 else 12, 0, r, ROSE if r % 2 else IRON, LIGHT)
    for x, z in _rim(9):
        if (x+z) % 4 == 0:
            m.box(x, 9, z, x, 14, z, IRON)
            m.put(x, 9, z, LIGHT)
    for s in SIGNS:
        for q in (_View(m, 1, s), _View(m, 1, s, True)):
            q.box(0, 11, 6, 0, 11, 15, WELD)
            q.box(0, 11, 10, 0, 14, 10, IRON)
            q.box(-12, 14, 10, 12, 15, 10, IRON)
            q.box(-10, 13, 10, 10, 13, 10, PLUM)
            _grab(q, 0, 10, 3, 13, 9)
            q.box(-9, 1, 10, -9, 2, 10, CHAR)
            q.box(9, 1, 10, 9, 2, 10, CHAR)
        _pad(_View(m, s, -s), 12, 8, 2, ROSE)
    return ((0, 0, 13), (13, 2, -7), (-13, 2, 7), (-6, 0, -6), (6, 0, 6),
            (0, 0, -12), (12, 0, 0), (-12, 0, 0)), ((-6, 0, 14), (6, 0, -14))


# 六 · 零转速机列。导叶均止转，成排的空机匣露出缺叶位置及锁住主轴的抱瓦。
MOSS = 'lime_terracotta'


def _impeller(q, x, y, z, r, missing, flat=False):
    """三段后掠叶，轴心封住。拆叶槽里只剩一截根部。"""
    def blade(i, j, depth, mat):
        if flat:
            q.put(x+i, y+depth, z+j, mat)
        else:
            q.put(x+i, y+j, z+depth, mat)

    for i, j in _rim(r):
        blade(i, j, 0, IRON if i*j else MOSS)
    for k, (u, v) in enumerate(_DIRS):
        for i in range(1, 2 if k in missing else r):
            sweep = (i*i)//(2*r)
            for j in range(sweep, sweep+1+(i < r-1)):
                a, b = u*i-v*j, v*i+u*j
                blade(a, b, 0, ASH if j == sweep else WELD)
                if i > 2 and j == sweep:
                    blade(a, b, -1, MOSS)
        blade(u, v, -1, PIN if k in missing else WELD)
    blade(0, 0, 0, CHAR)
    blade(0, 0, -1, LIGHT)


@_room(6, 'junction', '上弦换轴闸', 2, True)
def upper_dial(m):
    for s in SIGNS:
        _bearing(_View(m, 1, s, True), 7, 7, FIRE)
        m.box(s*4, 10, -17, s*4, 10, 17, ICE)
        m.box(-16, 8, s*4, 16, 8, s*4, FIRE)
        for t in SIGNS:
            m.box(4*t, 8, 4*s, 4*t, 18, 4*s, WELD)
            m.put(4*t, 8, 4*s, LIGHT)
        _pad(_View(m, s, s), 10, 10, 3, AQUA)
    _impeller(m, 0, 12, 0, 8, (1, 3), True)
    return (), ((-10, 3, -10),)


@_room(6, 'hall', '解列联轴器', 1)
def coupling(m):
    for s in SIGNS:
        q = _View(m, 1, s, True)
        _saddle(q, 0, 9, 4, 16, 2, WELD, MOSS)
        for z in (4, 13):
            _eye(q, 0, 9, z, 3, ASH, MOSS)
        _drum(q, 9, 8, 2, 5, CHAR, MOSS)
    return (), ((-5, 0, -11),)


@_room(6, 'hall', '拆叶对照间')
def vane_gallery(m):
    for q in _corners(m):
        _impeller(q, 8, 6, 12, 5, (0, 1) if q.sx == q.sz else (2,))
        q.box(7, 1, 11, 9, 2, 13, IRON)
        for i in range(5):
            q.box(6+i, 1, 6+i//2, 7+i, 2, 6+i//2, ASH)
            q.put(6+i, 2, 6+i//2, MOSS)
    return (), ((-10, 0, 4),)


@_room(6, 'cache', '轴瓦退火台', 2)
def shoes(m):
    for q in _corners(m):
        for x in range(6, 12):
            for i, j in _rim(4):
                if j <= 0:
                    q.put(x, 6+j, 9+i, WELD if x % 2 else IRON)
        q.box(5, 1, 6, 12, 1, 12, ALLOY)
        q.box(5, 2, 9, 12, 2, 9, MOSS)
    return (), ((7, 0, -4), (-7, 0, 4))


@_room(6, 'ambush', '背风蜗壳')
def volute(m):
    # 同旋向的四段蜗壳；每瓣短边是死角，长边在壳后接回另一条轴道。
    for sx, sz in ((1, 1), (-1, 1), (-1, -1), (1, -1)):
        q = _View(m, sx, sz, sx != sz)
        for i in range(7):
            x, z = 5+i, 6+i*i//10
            q.box(x, 1, z, x, i+2, z+1, WELD)
            q.box(x, i+2, z, x, i+2, z+1, MOSS)
        q.box(11, 1, 10, 11, 8, 12, IRON)
        q.put(11, 6, 12, LIGHT)
    return ((6, 0, 10), (-10, 0, 6), (-6, 0, -10), (10, 0, -6),
            (12, 0, 3), (-12, 0, -3), (3, 0, -12), (-3, 0, 12)), ((6, 0, 14),)


@_room(6, 'ambush', '停风导叶窗', 2)
def stator(m):
    for s in SIGNS:
        q = _View(m, 1, s)
        q.box(-14, 9, 8, 14, 9, 8, IRON)
        for x in (-13, -9, -5, 5, 9, 13):
            for i in range(4):
                q.box(x, 1+i*2, 6+i, x+1, 3+i*2, 6+i, MOSS if i == 2 else ASH)
    return ((7, 0, -11), (-7, 0, 11), (-7, 0, -11), (7, 0, 11),
            (10, 0, 3), (-10, 0, -3), (2, 0, -8), (-2, 0, 8)), ((11, 0, -12),)


@_room(6, 'crossfire', '逆相叶轮', 1)
def counterspin(m):
    for s in SIGNS:
        q = _View(m, s, s)
        _pad(q, 10, 10, 4, MOSS, 'xz')
        _impeller(q, 8, 6, -12, 5, (0, 2))
        q.box(7, 1, -12, 9, 3, -12, IRON)
        q.box(6, 9, -12, 6, 9, 9, CHAR)
        q.put(6, 9, 0, LIGHT)
    return ((10, 4, 10), (-10, 4, -10), (-7, 0, 7), (7, 0, -7),
            (13, 0, -4), (-13, 0, 4), (3, 0, 13), (-3, 0, -13)), ((-11, 0, 8),)


@_room(6, 'skirmish', '断轴追逐道', 2)
def broken_shaft(m):
    # 两截圆轴分别沉到甲板和吊到门楣上方。内外两条跑道在断口相通。
    for s in SIGNS:
        q = _View(m, s, s)
        _saddle(q, 8, 3, 5, 13, 2, CHAR, MOSS)
        _saddle(q, 8, 9, -13, -4, 2, ASH, MOSS)
        q.box(8, 9, -4, 8, 13, -4, WELD)
        q.box(8, 0, -13, 8, 0, 13, MOSS)
        q.box(12, 1, -11, 13, 3, -6, IRON)
    return ((8, 0, -8), (-8, 0, 8), (13, 0, 7), (-13, 0, -7),
            (4, 0, 10), (-4, 0, -10), (11, 0, -2), (-11, 0, 2)), ((7, 0, -14),)


@_room(6, 'cache', '残叶配平盘', 1)
def trim_weights(m):
    for s in SIGNS:
        q = _View(m, s, s)
        _drum(q, 9, 9, 4, 4, WELD, MOSS)
        _impeller(q, 9, 5, 9, 4, (2,), True)
        for i in range(3):
            q.box(5+3*i, 1, -12, 6+3*i, 1+i, -8, CHAR)
            q.put(5+3*i, 1+i, -8, MOSS)
    return (), ((8, 0, -6), (-8, 0, 6))


@_room(6, 'crossfire', '分流导风脊', 2)
def diverter(m):
    # 两个射手都在北端，转过隔墙可穿越两个扇台之间，南端悬轮留出回避面。
    for s in SIGNS:
        q = _View(m, s, -1)
        _balcony(q, 4, MOSS)
        q.box(5, 1, -11, 6, 5, -6, IRON)
        q.box(5, 4, -11, 6, 4, -6, MOSS)
        _impeller(q, 10, 7, -10, 4, (0,))
        q.box(10, 7, -11, 10, 7, -16, IRON)
    return ((-10, 4, -10), (10, 4, -10), (9, 0, 5), (-9, 0, 5),
            (3, 0, 12), (-3, 0, 12), (0, 0, -9), (0, 0, 7)), ((-13, 0, 6),)


@_room(6, 'skirmish', '飞轮扇根')
def blade_roots(m):
    for q in _corners(m):
        _drum(q, 7, 7, 2, 5, ASH, MOSS)
        for i in range(5):
            q.box(8+i, 1, 8+i//2, 9+i, 2, 9+i//2, WELD)
            q.put(9+i, 2, 9+i//2, MOSS)
        q.box(7, 5, 7, 7, 9, 7, IRON)
    _halo(m, 0, 9, 0, 10, WELD, LIGHT)
    return ((6, 0, 12), (-6, 0, -12), (6, 0, -12), (-6, 0, 12),
            (12, 0, -5), (-12, 0, 5), (3, 0, 7), (-3, 0, -7)), ((14, 0, 6),)


@_room(6, 'elite', '主轴抱死箍', 1)
def seized(m):
    for s in SIGNS:
        q = _View(m, 1, s)
        _bearing(q, 7, 8, MOSS)
        _saddle(q, 0, 10, 5, 15, 2, CHAR, MOSS)
        q.box(-6, 8, 6, 6, 9, 7, IRON)
        q.box(-6, 9, 6, 6, 9, 6, MOSS)
        _pad(_View(m, s, s), 12, 10, 4, MOSS)
    return ((0, 0, 12), (12, 4, 10), (-12, 4, -10), (12, 0, -6),
            (-12, 0, 6), (0, 0, -12), (-6, 0, -3), (6, 0, 3)), ((-5, 0, 14), (5, 0, -14))


@_room(6, 'vault', '末级静止星轮', 2)
def last_stage(m):
    # 直径 29 的平放末级叶轮，与两端立式小轮共用龙骨；拆走一叶，光从空槽投下。
    _impeller(m, 0, 12, 0, 14, (1,), True)
    for r in (4, 9, 14):
        _halo(m, 0, 0, 0, r, MOSS, PIN)
        _halo(m, 0, 13, 0, r, WELD, LIGHT)
    for s in SIGNS:
        q = _View(m, 1, s)
        _impeller(q, 0, 10, 14, 4, (2,))
        q.box(0, 10, 14, 0, 13, 14, IRON)
        q.box(-11, 13, 10, 11, 13, 10, IRON)
        q.box(10, 1, 9, 11, 10, 10, WELD)
        q.box(10, 10, 9, 11, 13, 10, MOSS)
        _pad(_View(m, -1, s), 12, 9, 3, MOSS)
    return ((12, 0, 0), (-12, 3, 9), (-12, 3, -9), (6, 0, -7),
            (6, 0, 7), (0, 0, -11), (0, 0, 11), (-9, 0, 0)), ((5, 0, 13), (5, 0, -13))
