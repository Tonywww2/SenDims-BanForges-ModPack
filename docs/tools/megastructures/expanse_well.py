"""深一 · 回声晶井的六条采线。只提供格点和静态几何。"""
from blocks import Model, span, TILE, FLOOR, LAMP, RUST as PLATE


ZONES = {
    1: '垂日天车井', 2: '折辙斜巷', 3: '百齿碎岩场',
    4: '雪笋母床', 5: '千弦听矿台', 6: '归砂沉井',
}


_PREFIX = ('', 'hoist', 'rail', 'jaw', 'bud', 'tone', 'sink')
_MODE = dict(o='hub', h='hall', c='cache', s='skirmish', x='crossfire',
             d='hold', a='ambush', e='elite', v='vault')
# r 沿用各区原有的追加遭遇类型。
_RETURN = ('', 'crossfire', 'ambush', 'hold', 'skirmish', 'crossfire', 'ambush')


# 井场局部坐标，北为 -Z。主运平巷和内侧换班道共用 0 标高。
# 四元组新建房间，坐标对接回已有门位。相邻但未连线的房间保留封墙。
def _plan_headframe(line, rng):
    # 人笼一直下到回填口，矿斗在西面独立提升，出井就能向西装车。
    line(1, (-2, 4, 0, 'h'), (-1, 4, 0, 'c'), (0, 4, 0, 'o'),
         (1, 4, 0, 'h'), (2, 4, 0, 'c'), (3, 4, 0, 'h'))
    landing = rng.choice(((0, 7), (-1, 6)))
    line(1, (0, 4), (0, 5, 0, 'h'), (0, 6, -4, 'c'), (*landing, -8, 'h'),
         (-1, 7, -12, 'c'), (-2, 7, -12, 'h'))
    line(1, (-2, 4), (-2, 5, 0, 's'), (-2, 6, -6, 'a'), (-2, 7))
    if landing == (-1, 6):
        line(1, landing, (-2, 6))

    # 横移天车跑在换班道上方。绞盘房依围岩沿南帮或东帮架设。
    line(1, (0, 5), (1, 5, 4, 'x'), (2, 5, 4, 'd'), (3, 5, 4, 'c'), (3, 4))
    line(1, *rng.choice((
        ((1, 5), (1, 6, 9, 'r'), (1, 7, 9, 'c'), (2, 7, 9, 'v'),
         (3, 7, 9, 'e'), (3, 6, 9, 'h'), (3, 5)),
        ((2, 5), (2, 6, 9, 'e'), (3, 6, 9, 'v'), (4, 6, 9, 'c'),
         (4, 5, 4, 'r'), (3, 5)),
        ((1, 5), (1, 6, 9, 'e'), (1, 7, 9, 'v'), (2, 7, 9, 'r'),
         (2, 6, 9, 'c'), (2, 5)),
    )))


def _plan_sidings(line, rng):
    # 靠井壁的是换班道，重车从装车台西行，在 (-6, 5) 转向北，直抵碎岩场矿仓。
    line(2, (-2, 4), (-3, 4, 0, 'h'), (-4, 4, 0, 'c'), (-4, 3, 0, 'h'),
         (-4, 2, 0, 'c'), (-4, 1, 0, 'h'), (-4, 0, 0, 'h'),
         (-4, -1, 0, 'c'), (-4, -2, 0, 'h'))
    line(2, (-2, 5), (-3, 5, 0, 'h'), (-4, 5, 0, 'c'), (-5, 5, 0, 'h'),
         (-6, 5, 0, 's'))
    gate = rng.choice((-3, -4))
    line(2, (gate, 4), (gate, 5))

    # 两端渡线与道岔同步换位。转盘占用折返坡尽头，重车与回空车均可绕过。
    first, step, length = rng.choice((
        (4, -1, 3), (4, -1, 4), (3, -1, 4), (2, -1, 3),
        (-2, 1, 3), (-2, 1, 4), (-1, 1, 4), (0, 1, 3),
    ))
    last = first + step * (length - 1)
    points = {first: 'd', first + step: 'x', last: 'r'}
    line(2, (-6, 5), *((-6, z, 0, points.get(z, 'c' if z in (-2, 1, 4) else 'h'))
                       for z in range(4, -3, -1)))
    line(2, (-6, first), *((-5, first + i * step, 0, code)
                           for i, code in enumerate('hacc'[:length])), (-6, last))
    for z in (first, last):
        line(2, (-4, z), (-5, z))
    end = last + 2 * step
    line(2, (-5, last), (-5, last + step, 4, 'e'), (-5, end, 4, 'v'), (-6, end))
    return last


def _plan_mill(line, rng):
    # 西北矿仓横接换班道和泄砂巡检道。卸矿后初碎、下筛，粗料由西侧返料台
    # 送回初碎口。筛上方另设对碾机，停机时不影响筛下精料从东仓出场。
    line(3, (-4, -2), (-4, -3, 0, 'h'), (-4, -4, 0, 'h'),
         (-3, -4, 0, 'c'), (-2, -4, 0, 'h'))
    line(3, (-4, -3), (-5, -3, 0, 'c'), (-6, -3, 0, 'c'), (-7, -3, -4, 'h'))
    line(3, (-6, -2), (-6, -3), (-6, -4, 0, 's'), (-6, -5, -4, 'x'),
         (-5, -5, -4, 'c'), (-4, -5, 0, 'c'), (-4, -4))
    line(3, (-6, -5), (-7, -5, -4, 'a'), (-7, -4, -4, 'r'), (-6, -4))
    line(3, (-6, -5), (-6, -6, 0, 'd'))
    line(3, *rng.choice((
        ((-6, -6), (-6, -7, 0, 'e'), (-5, -7, 0, 'v'), (-4, -7, 0, 'a2'),
         (-4, -6, 0, 'c'), (-4, -5)),
        ((-6, -6), (-5, -6, 0, 'c'), (-5, -7, 0, 'e'), (-4, -7, 0, 'v'),
         (-4, -6, 0, 'a2'), (-4, -5)),
        ((-6, -6), (-5, -6, 0, 'a2'), (-4, -6, 0, 'c'), (-4, -7, 0, 'e'),
         (-3, -7, 0, 'v'), (-3, -6, 0, 'h'), (-3, -5, 0, 'c'), (-3, -4)),
    )))


def _plan_nursery(line, rng):
    # 精料只从北侧的窄颈转入母床。横向种床两端分别进料、送样，
    # 中间留出采光槽。较高一排育种台随母晶的露头向东西错移。
    line(4, (-2, -4), (-1, -4, 0, 'c'), (0, -4, 4, 'h'),
         (1, -4, 4, 'h'), (2, -4, 4, 'c'), (3, -4, 4, 'h'))
    line(4, (0, -4), (0, -5, 4, 'c'), (0, -6, 4, 's'), (1, -6, 4, 'h'),
         (2, -6, 4, 'd'), (3, -6, 4, 'x2'), (3, -5, 4, 'x'), (3, -4))
    line(4, (3, -5), (4, -5, 4, 'c'), (4, -4))
    line(4, *rng.choice((
        ((0, -6), (-1, -6, 4, 'a'), (-1, -7, 8, 'r'), (0, -7, 8, 'c'),
         (0, -8, 8, 'v'), (1, -8, 8, 'e'), (1, -7, 8, 'h'), (1, -6)),
        ((0, -6), (0, -7, 4, 'a'), (0, -8, 8, 'r'), (1, -8, 8, 'c'),
         (1, -9, 8, 'v'), (2, -9, 8, 'e'), (2, -8, 8, 'c'),
         (2, -7, 8, 'h'), (2, -6)),
        ((1, -6), (1, -7, 4, 'a'), (1, -8, 8, 'r'), (2, -8, 8, 'c'),
         (3, -8, 8, 'v'), (4, -8, 8, 'e'), (4, -7, 8, 'h'),
         (4, -6, 4, 'c'), (4, -5)),
    )))


def _plan_listening(line, rng):
    # 样匣经东侧换班道交接。只在两端跨过隔振槽，进门先过消音谷，
    # 石管和定音叉在远离轨道、破碎机的一侧。选取不同位置的听矿岩壁。
    line(5, (3, -4), (4, -4, 4, 'h'), (4, -3, 4, 'c'), (4, -2, 4, 'h'),
         (4, -1, 4, 'h'), (4, 0, 4, 'c'), (4, 1, 4, 'h'),
         (4, 2, 0, 'c'), (4, 3, 0, 'h'), (4, 4, 0, 'c'), (3, 4))
    z = rng.choice((-4, -3, -2, -1))
    line(5, (4, z), (5, z, 4, 'c'), (6, z, 4, 's2'), (6, z + 1, 8, 's'),
         (6, z + 2, 8, 'd'), (6, z + 3, 8, 'a'), (5, z + 3, 4, 'h'), (4, z + 3))
    # 岩壁够宽时定音巨叉独占东廊，内收时直接向驻波盘开门。
    if rng.choice((False, True)):
        line(5, (6, z + 1), (7, z + 1, 8, 'x'), (8, z + 1, 8, 'e'),
             (8, z + 2, 8, 'v'), (8, z + 3, 8, 'r'), (7, z + 3, 8, 'c'), (6, z + 3))
    else:
        line(5, (6, z), (7, z, 8, 'h'), (7, z + 1, 8, 'r'), (8, z + 1, 8, 'x'),
             (8, z + 2, 8, 'e'), (7, z + 2, 8, 'v'), (6, z + 2))
        line(5, (7, z + 1), (7, z + 2))


def _plan_backfill(line, rng, turnout):
    # 矿仓下方是巡检口，西侧返料台另接泄砂道。尾砂绕过外侧沉槽，
    # 在西南回填口前再降一级。轨道与沉砂槽之间只凿一处检修坡，
    # 随回空线的四向断栈移动，保证两端标高分别为 0 和 -12。
    line(6, (-7, -4), (-8, -4, -8, 'h'), (-8, -3, -8, 'c'), (-7, -3))
    line(6, (-8, -3), (-8, -2, -8, 's'), (-8, -1, -8, 'd2'), (-8, 0, -12, 'h'),
         (-8, 1, -12, 'x'), (-8, 2, -12, 'c'), (-8, 3, -12, 'h'))
    line(6, (-6, turnout), (-7, turnout, -6, 'e'), (-8, turnout))
    z = rng.choice((-2, -1, 0))
    line(6, (-8, z), (-9, z, -12, 'h'), (-9, z + 1, -12, 'd'),
         (-9, z + 2, -12, 'c'), (-8, z + 2))

    elbow = rng.choice(((-8, 4), (-7, 3)))
    line(6, (-8, 3), (*elbow, -12, 'c'), (-7, 4, -12, 'h'), (-7, 5, -12, 'a'),
         (-7, 6, -12, 'c'), (-6, 6, -12, 'r'))
    line(6, (-4, 7, -16, 'h'), (-3, 7, -16, 'c'), (-2, 7))
    if rng.choice((False, True)):
        line(6, (-6, 6), (-6, 7, -16, 'h'), (-5, 7, -16, 'c'), (-4, 7))
        line(6, (-6, 6), (-5, 6, -16, 'v'), (-5, 7))
    else:
        line(6, (-6, 6), (-5, 6, -12, 'c'), (-4, 6, -12, 'h'), (-4, 7))
        line(6, (-5, 6), (-5, 7, -16, 'v'), (-4, 7))


def layout(rng):
    nodes, edges = [], []

    def line(zone, *points):
        for p in points:
            if len(p) == 4:
                x, z, h, code = p
                mode = _RETURN[zone] if code == 'r' else _MODE[code[0]]
                nodes.append((x, z, h, zone, mode, _PREFIX[zone] + '_' + code))
        edges.extend((p[:2], q[:2]) for p, q in zip(points, points[1:]))

    _plan_headframe(line, rng)
    turnout = _plan_sidings(line, rng)
    _plan_mill(line, rng)
    _plan_nursery(line, rng)
    _plan_listening(line, rng)
    _plan_backfill(line, rng, turnout)
    return nodes, edges


# All stonework, timber and glass. Rails are two inlaid running surfaces on
# exposed sleepers. Nothing has neighbours to update when a room rotates.
BRICK = 'deepslate_bricks'
BLACK = 'deepslate_tiles'
SHALE = 'tuff'
STONE = 'andesite'
RIB = 'polished_basalt'
RUST = 'orange_terracotta'
RED = 'red_terracotta'
GOLD = 'yellow_terracotta'
WOOD = 'spruce_planks'
BEAM = 'dark_oak_log'
WHITE = 'calcite'
FROST = 'light_blue_stained_glass'
BLUE = 'light_blue_concrete'
GLASS = 'cyan_stained_glass'
TEAL = 'cyan_terracotta'
MOSS = 'green_terracotta'
COLD = 'verdant_froglight'
SIGNS = (-1, 1)
# (pier, seam, window, deck, lamp, corner cut)
_STYLE = {
    1: (RIB, RUST, 'orange_stained_glass', FLOOR, LAMP, 33),
    2: (BEAM, GOLD, 'gray_stained_glass', WOOD, LAMP, 35),
    3: (SHALE, RED, 'red_stained_glass', STONE, LAMP, 32),
    4: (WHITE, BLUE, FROST, 'diorite', COLD, 34),
    5: (TEAL, WHITE, GLASS, FLOOR, COLD, 31),
    6: (BRICK, MOSS, 'lime_stained_glass', SHALE, LAMP, 33),
}

# 外侧的铆板与中枢、廊内两条旧车轨同材。木肋、岩齿和晶面只在各自的工段露出。
_RIBS = {1: RIB, 2: BEAM, 3: SHALE, 4: TEAL, 5: TEAL, 6: BRICK}


def _turn(x, z, side):
    return ((x, z), (-z, x), (-x, -z), (z, -x))[side % 4]


class _Side:
    """South elevation in (across, height, outward)."""
    def __init__(self, m, side):
        self.m = m
        self.side = side

    def put(self, x, y, z, block):
        u, v = _turn(x, z, self.side)
        self.m.put(u, y, v, block)

    def box(self, x, y, z, X, Y, Z, block):
        u, v = _turn(x, z, self.side)
        U, V = _turn(X, Z, self.side)
        self.m.box(u, y, v, U, Y, V, block)


# 同一工序共用截面。换乘廊和整备间分别取样，低棚留出看向下一座井架的视线。
_FORMS = {
    'sun_gate': ('two_suns',),
    'headgear': ('block_tackle', 'pawl'),
    'ropeways': ('braid', 'split_lift'),
    'plumb_shafts': ('plumb', 'hook_yard'),
    'loft': ('rope_shop',),
    'bobbins': ('rope_reel',),
    'skip_towers': ('empty_cages', 'swing'),
    'traveller': ('weighbridge', 'carriage'),
    'elbow': ('jib', 'pendulum'),
    'drum': ('brake',),
    'sun_pit': ('dead_sun',),

    'grades': ('step_line', 'slipway'),
    'points': ('forked_track', 'shunt'),
    'lookout': ('signal_box', 'overshoot'),
    'sheds': ('sleeper_rack',),
    'cutting': ('buried_train',),
    'buffers': ('blind_buffer',),
    'wreck': ('derailed',),
    'flyover': ('overpass', 'island'),
    'junction': ('radial', 'splinter'),
    'hairpin': ('switchback',),
    'rotunda': ('turntable',),

    'battery': ('stamp_mill', 'hammer_run'),
    'fault': ('white_fault',),
    'cleft': ('split_seam',),
    'screen': ('sieve', 'shear_face'),
    'rubble': ('grit', 'shale_fan'),
    'comb': ('jaw_spares', 'camshaft'),
    'jaw_pair': ('crusher_throat', 'deadfall'),
    'quarry': ('scree', 'fallout'),
    'stamps': ('anvil',),
    'eccentric': ('flywheel',),
    'rollers': ('hundred_teeth',),

    'hotbeds': ('seed_library', 'crystal_court'),
    'mirror': ('false_sky',),
    'terraces': ('nursery', 'sky_reef'),
    'fan': ('cuttings', 'root_run'),
    'cold_frames': ('grafting', 'pruned'),
    'spines': ('new_growth', 'milky_veil'),
    'geode': ('germ', 'buried_seed'),
    'light_wells': ('high_light', 'glasshouse'),
    'twins': ('twinning',),
    'rosette': ('mother_lode',),

    'reeds': ('reed_hall', 'reed_steps'),
    'forks': ('phase', 'antiphon'),
    'ear': ('shell_ear',),
    'beats': ('mallet', 'echo_bridge'),
    'cases': ('shard_cases', 'hush'),
    'strings': ('strings', 'canticle'),
    'mute': ('muted', 'false_note'),
    'resonance': ('standing_wave', 'balcony'),
    'choir': ('organ',),
    'fork_bridge': ('diapason',),

    'scroll': ('winding', 'stairhead'),
    'outfalls': ('drains', 'tailings'),
    'cascade': ('spillway', 'washout'),
    'plug': ('sealed_drain', 'sandbag'),
    'staff': ('gauge',),
    'sumps': ('sump',),
    'sluices': ('causeway', 'breakwater'),
    'catchment': ('hollow',),
    'aqueduct': ('underflow',),
    'breach': ('broken_rim',),
    'bins': ('four_throats',),
    'maw': ('last_funnel',),
}
_FORM = {name: form for form, names in _FORMS.items() for name in names}


def silhouette(name):
    """同一截面与外露构架共用一个家族，不区分房间朝向和室内陈设。"""
    return _FORM[name]


def _radius(x, z):
    return max(abs(x), abs(z), (2*(abs(x)+abs(z)) + 1)//3)


# 截面给出实顶标高、明肋和采光带。陡坎在高侧包边，所有天窗都用整块玻璃封住。
def _hoist_roof(form, x, z):
    i, j = abs(x), abs(z)
    if form in ('sun_gate', 'sun_pit'):
        # 天轮室在南，北面低跨留给露明的斜撑与配重。
        d = abs(z - (9 if form == 'sun_gate' else 12))
        h = 20 - max(0, i-3)*2//3 - max(0, d-2)//2
        if form == 'sun_pit':
            h = max(h if d < 11 else 10, 16 - max(0, abs(z+12)-3), 15 - abs(i-10))
        else:
            h = max(h, 16 - abs(z+10)*2 if i <= 11 else 0,
                    15 - abs(i-10) if -10 <= z <= 9 else 0)
        return max(10, h), i in (4, 10) or d == 3, d <= 1 or i == 9
    if form == 'headgear':
        return 10 + max(0, 6-abs(j-9)*2), j in (7, 11) or i in (5, 13), j == 9
    if form == 'ropeways':
        h = 17 - abs(i-10)//2 - max(0, j-11)//2
        return max(10, h if i >= 5 else 10), j in (4, 11, 16), i in (6, 9, 10)
    if form == 'plumb_shafts':
        d = _radius(i-10, j-10)
        return 17-d if d < 6 else 10, d in (3, 5), i == j or d == 2
    if form == 'loft':
        return 12 - abs(z+5)//6 + int(z > 6)*2, i in (5, 12) or z == 6, z in (-6, -5, 7)
    if form == 'bobbins':
        d = abs(i-9)
        return max(9, 15-d if j < 12 else 9), d == 4 or j == 11, d == 1
    if form == 'skip_towers':
        # 错位的斗仓，中间隔着一条通长的低槽。
        u, v = (x, z) if z > 0 else (-x, -z)
        d = _radius(u+9, v-9)
        h = 19 if d <= 4 else 16 if d <= 6 else 14 if abs(v-9) <= 2 and i <= 14 else 10
        return h, d in (4, 6) or v == 11, u == -9 or v == 9
    if form == 'traveller':
        h = max(10, 16 - abs(i-9), 15 - abs(z-10))
        return max(h, 13 if 10 <= z <= 16 else 10), i in (9, 12), i == 8 or z == 10
    if form == 'elbow':
        d = min(abs(x+8), abs(z-8))
        return max(10, 16-d//2 if d <= 5 else 10), d in (0, 4), d == 2
    if form == 'drum':
        r = _radius(i, j)
        return 10 + max(0, 6-abs(r-10)), r in (7, 11, 14), r == 9 or i == j
    raise KeyError(form)


def _rail_roof(form, x, z):
    i, j = abs(x), abs(z)
    if form == 'grades':
        run = z if x >= 0 else -z
        h = min(16, 13 + (run+6)//3)
        return max(9, h if 4 <= i <= 13 else 9), i in (5, 11) or run % 8 == 5, i == 9
    if form == 'points':
        d = abs(i - 6 - max(0, z)//3)
        return max(9, 15-d - max(0, -z)//6), d == 3 or z in (-10, 0, 12), d == 1
    if form == 'lookout':
        d = max(abs(x+9), abs(z-5))
        h = 20 if d <= 5 else 17 if d <= 7 else 15 if abs(j-6) <= 3 else 13
        return max(9, h-max(0, max(i, j)-16)), d in (5, 7) or j == 8, j == 6 or d == 4
    if form == 'sheds':
        t = (x+6) % 12
        return max(10, 12 - abs(t-5)//2 - j//9), t in (0, 6) or j in (5, 13), t == 4
    if form == 'cutting':
        # 北面的岩盖落到路堑上，只有南半段可见枕木。
        d = abs(x+4)
        h = 17 - max(0, z+8)//3 - d//4
        return max(9, h if d >= 4 or z <= -4 else 9), d == 4 or z == -5, z == -9
    if form == 'wreck':
        u = x - (z+6)//2
        h = 16 - abs(u)//2 if z < -2 else 14 - abs(u-4)//2
        return max(9, h if abs(z+2) > 2 else 9), u in (-4, 8), u == 0
    if form == 'buffers':
        u = z if x > 0 else -z
        h = 14 if 4 <= i <= 12 and u < -4 else 9
        if h > 9:
            h += max(0, 3-abs(u+10)//2)
        return h, i in (4, 12) or u == -5, u == -8
    if form == 'flyover':
        return (15 if 9 <= j <= 16 else 11) - max(0, i-14)//2, j in (10, 15), j in (12, 13)
    if form == 'junction':
        a, b = sorted((i, j))
        return max(9, 16-a - b//6), a in (3, 8) or b == 13, a == 1
    if form == 'hairpin':
        d = min(abs(i-9), abs(z+10) if i <= 9 else 30)
        return 11 + max(0, 6-d) if z >= -14 else 11, d == 3, d <= 1
    if form == 'rotunda':
        r = _radius(i, j)
        return (13 if r < 7 else 18 if r <= 11 else 15 if r <= 14 else 11), r in (7, 11, 14), r == 9
    raise KeyError(form)

def _jaw_roof(form, x, z):
    i, j = abs(x), abs(z)
    if form == 'battery':
        t = (z+16) % 9
        h = (18 if x > 0 else 16) - t//2
        return h if 5 <= i <= 13 else 10, t in (0, 8) or i == 13, t == 1
    if form == 'fault':
        v = x+z//2
        h = max(10, 18 - abs(v+3)//2 - j//7) if v <= 0 else 12
        return h, v in (-9, -1), v in (-3, -2)
    if form == 'cleft':
        u = z if x < 0 else -z
        d = abs(i-7)
        h = (19 if u < 5 else 14) - d//2 - abs(u+4)//6
        return max(10, h if d <= 4 and u >= -14 else 10), d == 4, u == -9 or d == 2
    if form == 'screen':
        h = 16 - (x+20)//6 if z < 0 else 16 - (20-x)//6
        return h if j > 4 else 11, j in (5, 11, 16), j in (7, 13)
    if form == 'rubble':
        d = _radius(x+7, z-4)
        return max(10, 14-d//3), d in (5, 10), d == 7
    if form == 'comb':
        t = (x+19) % 8
        return (15-t//2 if t < 5 else 10), t == 0 or j in (6, 13), t == 4
    if form == 'jaw_pair':
        u = x if z > 0 else -x
        d = max(abs(u+9), abs(j-10))
        h = (19 if z > 0 else 16) if d <= 5 else 14 if d <= 7 else 10
        return h, d == 5 or u == -9, d == 4
    if form == 'quarry':
        v = z-x//3
        return max(10, min(17, 13+v//3)), v in (-9, 0, 9, 15), v in (4, 5)
    if form == 'stamps':
        d = max(abs(i-10), abs(j-10))
        return (17 if d <= 4 else 13 if d <= 6 else 10), d == 4 or i == j, d == 3
    if form == 'eccentric':
        r = _radius(x-6, z+3)
        return max(11, 18-max(0, r-5)), r in (5, 9, 12), r == 7
    if form == 'rollers':
        h = 19 - abs(j-11)//2 - i//6
        return (h if 5 <= j <= 16 else 11), j in (5, 11, 16) or i == 13, j == 9
    raise KeyError(form)


def _bud_roof(form, x, z):
    i, j = abs(x), abs(z)
    if form == 'hotbeds':
        d = abs(i-10)
        return (16 - d//2 if d <= 6 else 10), d in (2, 6) or z in (-12, 0, 12), d <= 1 or d == 4
    if form == 'mirror':
        d = _radius(i-9, j-9)
        return max(9, 20 - max(0, d-2)*2), d in (3, 6), d < 3 or i == j
    if form == 'terraces':
        u = x if z > 0 else -x
        d = _radius(u-8, j-11)
        h = 19 if d <= 3 else 16 if d <= 6 else 13 if d <= 10 else 10
        return max(h, 13 if j >= 7 and i <= 13 else 10), d in (3, 6, 10), u == 8 or d == 5
    if form == 'fan':
        v = abs(z-x//3)
        return max(8, 11-v//4), v in (4, 10), v <= 1
    if form == 'cold_frames':
        t = (z+15) % 10
        return 12 - abs(t-5)//2 - i//10, t in (0, 5) or i in (5, 13), 2 <= t <= 4
    if form == 'spines':
        d = abs(x+z//3)
        return max(10, 17-d//2), d in (0, 5, 11), d in (2, 3, 8)
    if form == 'geode':
        d = _radius(x, z)
        return max(9, 19-max(0, d-4)), d in (5, 9), d <= 4 or i == j
    if form == 'light_wells':
        d = abs(i-8)
        h = 20 - d//2 - j//4 if d <= 6 else 15 if i > 14 and j <= 11 else 11
        return h, d == 5 or j in (4, 12), d <= 2
    if form == 'twins':
        d = _radius(i-8, z)
        return max(11, 18 - abs(i-9) - j//6), d in (6, 10), i in (7, 10)
    if form == 'rosette':
        d = min(_radius(x, z), _radius(i-7, j-7))
        return max(10, 20-max(0, d-3)*2), d in (4, 7), d <= 2 or i == j
    raise KeyError(form)


def _tone_roof(form, x, z):
    i, j = abs(x), abs(z)
    if form == 'reeds':
        return 11 + max(0, 4-abs(j-13)), i in (5, 13) or j == 11, j == 13
    if form == 'forks':
        d = abs(i-10)
        return (15 - d//3 if d <= 6 else 9), d in (2, 5), d == 0 or j == 12
    if form == 'ear':
        d = _radius(x, j-12)
        return max(9, 19-max(0, d-3)), d in (4, 8, 11), d in (2, 6)
    if form == 'beats':
        u = x if z > 0 else -x
        return (16 if u < -4 and j >= 8 else 13 if j >= 9 else 10), j == 9 or u == -5, j == 12
    if form == 'cases':
        d = abs(z-3)
        return max(9, 14-d//3), d in (0, 6, 12), d in (2, 3)
    if form == 'strings':
        d = abs(j-9)
        return max(10, 17-d), d == 4 or i in (5, 13), d == 1
    if form == 'mute':
        return 10 + max(0, 4-abs(x//3+2)), x in (-11, -4, 5, 13), x == -8
    if form == 'resonance':
        r = _radius(x, z)
        return max(10, 18-max(0, r-4)//2), r in (5, 9, 13), i == j or r == 10
    if form == 'choir':
        return (16 if z > 10 else 10 if z < -4 else 13), z in (-4, 10, 16), i in (6, 10)
    if form == 'fork_bridge':
        d = abs(i-7)
        return 11 + max(0, 5-d), d in (2, 4), d == 0 or z == -7
    raise KeyError(form)

def _sink_roof(form, x, z):
    i, j = abs(x), abs(z)
    if form == 'scroll':
        # 沿西、北、东三折逐段抬高，南侧留作落砂台。
        if x < -6 and z < 14:
            h = 14
        elif z < -6:
            h = 16
        elif x > 6 and z <= 8:
            h = 18
        else:
            h = 10
        return h, i in (7, 14) or z == -7, i == 10 or z == -10
    if form == 'outfalls':
        d = min(abs(i-9), abs(j-9))
        return 8 + min(4, d), d == 1, d == 0
    if form == 'cascade':
        u = x if z > 0 else -x
        h = 16 if u >= 4 and j >= 5 else 14 if j >= 9 else 10
        return h, j in (5, 10, 16) or u == 4, u == 9
    if form == 'plug':
        d = _radius(x, z)
        return (13 if d <= 5 else 11 if d <= 10 else 9), d in (5, 10), d == 7
    if form == 'staff':
        d = max(abs(x+7), abs(z-9))
        return max(10, 18-max(0, d-3)), d in (4, 8), d == 6
    if form == 'sumps':
        d = max(abs(i-9), j//2)
        return (11+d if d <= 5 else 10), d == 5, d == 2
    if form == 'aqueduct':
        return (15 if j >= 8 else 9), j in (8, 14), j == 11
    if form == 'sluices':
        return (14 if 8 <= i <= 16 else 9), i in (8, 16), i in (10, 14)
    if form == 'catchment':
        d = _radius(x+5, z-3)
        h = 10 + min(7, d//3*2) if d <= 13 else 13
        return h, d in (5, 8, 11, 13), d == 7
    if form == 'breach':
        d = _radius(x, z)
        h = 14 + max(0, 4-abs(d-13)) if z <= 5 or i >= 8 else 9
        return h, d in (9, 13, 16), d == 11
    if form == 'bins':
        d = _radius(i-9, j-9)
        return (12+d if d <= 5 else 10), d == 5, d == 1
    if form == 'maw':
        d = _radius(x-3, z+1)
        h = min(20, 12 + d//3*2) if d <= 14 else 16 if d <= 17 else 13
        return h, d in (5, 8, 11, 14, 17), d == 3 or d == 10
    raise KeyError(form)


def _portal(f, zone, form, high, roof):
    _, seam, pane, _, lamp, _ = _STYLE[zone]
    pier = _RIBS[zone]

    def eave(x, z):
        return roof[_turn(x, z, f.side)][0]

    # 岩顶贴近时主要看檐下。外廊、落斗垛和拉索都在封闭窗外两格内收口。
    gallery = form in ('skip_towers', 'traveller', 'lookout', 'buffers', 'jaw_pair',
                       'terraces', 'beats', 'scroll', 'staff')
    chute = form in ('plumb_shafts', 'cutting', 'battery', 'comb', 'rollers',
                     'reeds', 'choir', 'catchment', 'bins', 'maw')
    arched = form in ('drum', 'bobbins', 'rotunda', 'mirror', 'geode', 'rosette',
                      'ear', 'resonance', 'breach')
    truss = form in ('headgear', 'ropeways', 'grades', 'flyover', 'hairpin',
                     'screen', 'cleft', 'strings', 'aqueduct')

    # 门洞两层封墙，门内仍是原来的五格宽净道。
    f.box(-2, 1, 19, 2, 5, 20, BRICK)
    f.box(-2, 6, 18, 2, 6, 20, TILE)
    f.box(-1, 7, 18, 1, 7, 20, PLATE)
    f.box(-2, 6, 19, 2, 6, 19, seam)
    f.put(0, 6, 18, lamp)
    for x in span(-3, 3):
        h = eave(x, 20)
        if h >= 10:
            f.box(x, 8, 20, x, h-2, 20, GLASS if abs(x) < 2 else RIB)
            if not x:
                f.put(0, h-2, 20, COLD)
            if arched:
                f.put(x, 10-abs(x), 20, pier)
            elif gallery and h >= 12:
                f.box(x, 9, 19, x, 9, 20, seam)
            elif chute and abs(x) == 1:
                f.box(x, 8, 20, x, h-2, 20, seam)
        f.put(x, h-1, 20, seam if abs(x) <= 1 else TILE)
        if high and abs(x) == 2:
            f.box(x, 7, 19, x, h, 20, seam)
            f.put(x, h-1, 19, lamp)

    # 压低卸货面，抬高作业端。连续天窗退进两格，外挑的支架仅占窗外凹槽。
    for s in SIGNS:
        f.box(3*s, 1, 18, 3*s, 7, 20, RIB)
        f.box(3*s, 2, 18, 3*s, 2, 20, seam)
        f.box(3*s, 5, 18, 3*s, 5, 20, TILE)
        for u in (4, 11):
            x = s*u
            for z in (18, 19, 20):
                h = eave(x, z)
                f.box(x, 1, z, x, h, z, RIB)
                f.put(x, 1, z, PLATE)
                f.put(x, 6, z, RUST)
                f.put(x, h-1, z, TILE)
            f.put(x, 3, 20, 'chiseled_deepslate')
            for y in (1, 6, 12):
                if y <= eave(x, 18):
                    f.put(x, y, 17, seam)
        low = min(eave(u*s, 18) for u in range(5, 11))
        for u in range(5, 11):
            x = s*u
            h = eave(x, 18)
            arch = abs(15-2*u)//2
            cap = h-2 - (arch if zone in (1, 4) else (u-5) % 3 if zone == 3 else 0)
            f.box(x, 1, 18, x, 2, 18, TILE)
            f.box(x, 3, 18, x, cap, 18, FROST if zone == 4 else GLASS)
            f.put(x, 3, 18, pane)
            f.box(x, cap+1, 18, x, cap+1, 19, seam if not arch else pier)
            f.put(x, 2, 19, PLATE)
            if u == 6:
                f.put(x, cap, 18, COLD)
            elif u == 9:
                f.put(x, cap, 18, WHITE)
            if gallery:
                y = min(10, low-2)
                f.box(x, y, 19, x, y, 20, pier)
                f.put(x, y+1, 20, PLATE if arch else seam)
                if arch:
                    f.box(x, y-arch, 19, x, y-1, 20, TILE)
                if arch == 2:
                    f.box(x, 1, 19, x, y-2, 19, pier)
                    f.put(x, y+2, 20, RUST)
            elif chute:
                # 两翼厚、中央薄的进料口，后退半跨露出竖窗。
                y = 2+arch*2
                f.box(x, 1, 19, x, y, 20, pier)
                f.box(x, y, 19, x, y, 20, PLATE if arch else seam)
                if arch == 2:
                    f.box(x, y+1, 19, x, h, 19, pier)
                    f.put(x, h-1, 20, lamp)
            elif arched:
                y = low-1-arch*2
                f.box(x, y-1, 19, x, y, 20, pier)
                if arch == 2:
                    f.box(x, 1, 19, x, y-1, 20, pier)
                if not arch:
                    f.put(x, low-1, 20, seam)
            elif truss:
                rise = (u-5)*(low-5)//5
                y = 2 + rise
                f.box(x, y, 19, x, y+2, 19, pier)
                f.box(x, low-3-rise, 20, x, low-1-rise, 20, pier)
                if not arch:
                    f.put(x, low//2, 20, seam)
            elif low <= 10:
                # 单坡工棚的低挑檐和楔形托木。
                f.box(x, low-2, 19, x, low-2, 20, pier)
                if arch:
                    f.box(x, low-2-arch, 19, x, low-2, 19, pier)
            elif zone in (1, 2):
                y = 3 + (u-5)*(low-5)//6
                f.box(x, y, 19, x, y+2, 19, pier)
                if u in (5, 10):
                    f.box(x, 1, 20, x, low-2, 20, pier)
                f.put(x, low-2, 20, WOOD if zone == 2 else RUST)
            elif zone == 3:
                if u in (5, 8, 10):
                    y = 4 + (u % 3)*2
                    f.box(x, 1, 19, x, y, 20, SHALE)
                    f.box(x, y+1, 19, x, y+1, 20, RED)
            elif zone == 4:
                y = low-2-arch*2
                f.box(x, y-2, 19, x, y, 19, WHITE)
                if arch == 2:
                    f.box(x, 1, 19, x, y-2, 20, WHITE)
                    f.put(x, y-2, 20, BLUE)
            elif zone == 5:
                if u % 2:
                    y = min(h, low-5+u-5)
                    f.box(x, 1, 19, x, y, 19, TEAL)
                    f.put(x, y-1, 19, WHITE)
            else:
                f.box(x, 1, 19, x, 6-2*arch, 20, BRICK)
                f.box(x, 6-2*arch, 19, x, 6-2*arch, 20, TILE if arch else MOSS)
        if low >= 14 and not (gallery or arched):
            f.box(4*s, low-1, 20, 11*s, low-1, 20, pier)
            f.box(6*s, low-2, 19, 9*s, low-2, 20, PLATE)
            f.put(7*s, low-2, 20, seam)


def _abutments(m, zone, heights):
    """Battered rock footings and a clear transfer bay at each ±13 anchor.

    A stone knuckle takes the thrust just outboard of the walk and steps back
    over the post head. Leave the outer corners untouched for native rock.
    """
    pier, _, _, _, _, cut = _STYLE[zone]
    for side in range(4):
        f = _Side(m, side)
        for u in span(10, 16):
            for v in span(10, 16):
                d = max(abs(u-13), abs(v-13))
                f.box(u, -3 + d//2, v, u, -1, v, SHALE if d > 1 else BRICK)
        f.box(13, -3, 13, 13, -1, 13, RIB)
        for u in span(13, 16):
            x, z = _turn(u, u, side)
            roof = heights[x, z][0]
            cap = max(13-(u-13), roof)
            f.box(u, min(12, roof) if u == 13 else 1, u, u, cap, u, pier if u == 13 else RIB)
            if u > 13:
                f.box(u-1, min(11, cap), u, u, min(13, cap+1), u-1, pier)
                f.box(u-1, 1, u, u, 2, u, TILE)
                f.box(u, 1, u-1, u, 2, u, TILE)
                f.put(u, 6, u, PLATE)
        # The diagonal cut bites into three discontinuous, dipping rock bands.
        # Each tooth overlaps the foundation. No detached block in virgin columns.
        for u in span(12, 18):
            n = (u*7 + side*3 + zone) % 5
            start = cut-u
            for v in range(start, min(start+2+n//2, 20, 38-u)):
                if v < 12:
                    continue
                rise = 8 + n - (v-start)*3
                f.box(u, -2, v, u, rise, v, SHALE if n < 3 else STONE)
                f.box(u, -2, v, u, min(rise, 2), v, 'cobbled_deepslate')
                f.put(u, rise, v, 'granite' if zone in (2, 3) else 'andesite')


# 主索顺车间长跨布置。横向来的支线在靠近角墩的索鞍转入主线。
_EAST_WEST = {
    'sun_gate', 'headgear', 'traveller', 'drum', 'sun_pit',
    'lookout', 'sheds', 'flyover', 'rotunda',
    'screen', 'comb', 'quarry', 'rollers', 'eccentric',
    'cold_frames', 'fan', 'mirror', 'rosette',
    'reeds', 'ear', 'strings', 'cases', 'choir',
    'aqueduct', 'catchment', 'plug', 'breach', 'bins',
}


def _cable(f, x, z, height, low, dim=False):
    """高侧折回到相邻索段。主索每八格设灯，普通房回索用方解石反光。"""
    if low < height:
        f.box(x, low, z, x, height-1, z, GLASS)
    phase = z % 8
    core, trim, line = (WHITE, FROST, GLASS) if dim else (COLD, WHITE, FROST)
    f.put(x, height, z, core if phase == 0 else trim if phase in (1, 7) else line)


def _haulage(m, form, roof, cut, landmark):
    """两道矿索沿原屋脊嵌入，檐下另有托轨和底弦，三层分别在短廊续接。"""
    axis = 1 if form in _EAST_WEST else 0
    wall = min(20, cut-13)
    for side in range(4):
        f = _Side(m, side)
        start = 0 if side % 2 == axis else 11
        dim_return = start == 11 and not landmark
        for s in SIGNS:
            x = s*11
            # 底弦从两座角墩间穿过。沉槽最深处的槽底会直接坐到弦杆上。
            if start == 0:
                f.box(x, -3, 0, x, -3, 11, TILE)
            f.put(x, -3, 11, PLATE)
            # 从角墩伸出双层短牛腿。未接廊时，铆板、轴头和止挡留作收口。
            for u, foot in ((11, 11), (13, 14)):
                f.box(s*u, -2, foot, s*u, -2, 20, TILE)
                f.box(s*u, -1, 17, s*u, -1, 20, PLATE)
            f.box(11*s, -2, 19, 13*s, -1, 19, RIB)
            f.put(12*s, -2, 20, 'chiseled_deepslate')
            f.box(13*s, 7, wall, 13*s, 7, 20, TILE)
            f.box(11*s, 7, 20, 13*s, 7, 20, RIB)
            f.box(13*s, 8, wall, 13*s, 8, 20, PLATE)
            for z in range(wall, 21):
                f.box(13*s, z-15, z, 13*s, 6, z, RIB)
            f.put(13*s, 7, 20, RUST)
            f.put(12*s, 8, 20, 'chiseled_deepslate')
            f.box(12*s, 9, 20, 12*s, 11, 20, RIB)
            f.box(x, 8, 18, x, 10, 20, PLATE)
            f.put(x, 9, 20, RUST)
            f.put(x, 11, 20, TILE)

            # 陡坎在高侧折入原封墙，低檐穿过外露索座。先铺索再装天轮与晶床。
            line = [max(roof[_turn(x, z, side)][0], min(z-7, 12))
                    for z in range(start, 21)]
            for i, h in enumerate(line):
                z = i+start
                low = min(line[max(0, i-1):i+2])
                if z == 20:
                    low = min(low, 12)
                # 两端保留索鞍和短廊的原色，只有中段退为暗青。
                _cable(f, x, z, h, low, dim=dim_return and 11 < z < 20)
                # 外翼缘随坡收放，横索交汇处让出一道通槽。
                if z not in (11, 20):
                    edge = roof[_turn(12*s, z, side)][0]
                    metal = RUST if z == 18 else PLATE if z in (3, 8, 12, 16) else RIB
                    f.box(12*s, edge, z, 12*s, edge + int(h > edge+1), z, metal)


def _shell(m, zone, form, high):
    pier, seam, pane, deck, lamp, cut = _STYLE[zone]
    frame = _RIBS[zone]
    section, machinery = _WORKS[zone]
    roof = {(x, z): section(form, x, z) for x in span(-20, 20) for z in span(-20, 20)}
    for (x, z), (top, rib, light) in roof.items():
        a, b = sorted((abs(x), abs(z)))
        rim = 18 if 5 <= a <= 10 else 20
        d = min(rim-b, cut-a-b)
        if d < 0:
            continue
        material = deck
        if d == 0 or b in (4, 16) or a == 2:
            material = TILE
        elif a == 3:
            material = LAMP if b in (6, 13, 17) else seam
        elif not a and b % 4 == 0:
            material = pier
        elif a == b or (a > 4 and (x + z) % 9 == 0):
            material = BRICK
        m.put(x, 0, z, material)
        if d <= 1 or a == b or a in (0, 3):
            m.put(x, -1, z, BLACK)
        if not d or (a in (4, 11) and b >= 18):
            m.box(x, 1, z, x, top, z, BRICK)
            m.put(x, 1, z, TILE)
            m.put(x, top-1, z, TILE)
            if a >= 11:
                if (x-z) % 4 == 0:
                    m.box(x, 1, z, x, top, z, RIB)
                    m.put(x, 6, z, PLATE)
                else:
                    m.box(x, 4, z, x, top-2, z, GLASS)

        low = min(roof.get(p, (top,))[0] for p in
                  ((x+1,z), (x-1,z), (x,z+1), (x,z-1)))
        # 四根原承重列的材质和标高均保留。
        bearing = a == b == 13
        if low < top and d:
            # 退台处让侧窗和横梁直接承担高差，低跨不用再铺一层底板。
            post, glass = (pier, pane) if bearing else (frame, GLASS)
            m.box(x, low, z, x, top-1, z, post if rib or (x+z) % 5 == 0 else glass)
            if top-low >= 3:
                m.put(x, top-1, z, seam if rib or bearing else TILE)
        if bearing:
            cap = lamp if rib else pane if light else BLACK
        elif not d:
            cap = PLATE if rib else RIB
        elif rib and b in (6, 13):
            cap = PLATE
        else:
            cap = frame if rib else GLASS if light else BLACK
        m.put(x, top, z, cap)
    for side in range(4):
        _portal(_Side(m, side), zone, form, high, roof)
    _abutments(m, zone, roof)
    _haulage(m, form, roof, cut, landmark=high or form == 'sun_gate')
    machinery(_Exterior(m, roof), form)
    m.put(0, 0, 0, 'chiseled_deepslate')


def tie(m, rise, variant):
    """短廊夹在两组运矿桁架之间。下层双轨，上层分别为吊车梁和架空索。"""
    deck = [(i*rise+3)//6 for i in range(7)]
    heavy = variant == 0
    cable = [y + (11 if 2 <= i <= 4 else 12) for i, y in enumerate(deck)]
    brace = [y + 2*abs(i-3) for i, y in enumerate(deck)]
    for i, y in enumerate(deck):
        z = i-3
        # 斜廊顶板在低侧翻边。保留原本高低不同的通风脊和门内的两道旧轨。
        if i < 6 and deck[i+1] > y:
            for x in span(-4, 4):
                if (x, y+7, z) not in m.blocks:
                    m.put(x, y+7, z, TILE)
        for s in SIGNS:
            m.put(4*s, y+6, z, RUST if abs(z) == 3 else RIB)
            m.put(4*s, y, z, PLATE)
            m.put(3*s, y+6, z, GLASS if abs(z) < 3 else TILE)

            # 两格高的弦杆即使在最大坡度也搭接一整面。
            for x in (11*s, 13*s):
                m.put(x, y-2, z, TILE)
                m.put(x, y-1, z, PLATE)
            m.put(13*s, y+7, z, RUST if abs(z) == 3 else RIB)
            m.put(13*s, y+8, z, PLATE)
            m.put(11*s, y+8, z, PLATE)
            m.put(11*s, y+9, z, RUST if abs(z) == 3 else TILE)
            if abs(z) == 3:
                m.put(11*s, y+10, z, PLATE)
                m.put(11*s, y+11, z, TILE)
            # 悬索跨中下垂一格；坡上抬头处一次可以升两格。
            _cable(m, 11*s, z, cable[i], min(cable[max(0, i-1):i+2]))
            if z % 2 == 0:
                m.box(10*s, y-2, z, 13*s, y-2, z, BEAM)
            if abs(z) == 3 or z == 0:
                m.box(12*s, y+7, z, 12*s, y+9, z, RIB)
                m.put(12*s, y+8, z, 'chiseled_deepslate')

            # 重载线双横枕、V 形腹杆。轻载线中央吊架悬挂一只配重斗。
            if abs(z) == (2 if heavy else 0):
                m.box(4*s, y-2, z, 13*s, y-2, z, RIB)
                m.box(5*s, y-1, z, 6*s, y-1, z, TILE)
                m.box(5*s, y+6, z, 9*s, y+6, z, RIB)
                m.box(8*s, y+7, z, 13*s, y+7, z, TILE)
                m.box(10*s, y+8, z, 11*s, y+8, z, PLATE)
                m.put(5*s, y+5, z, PLATE)
                m.put(8*s, y+6, z, RUST)
                m.put(11*s, y-2, z, RUST)
            if heavy:
                # 相邻两段在格界共用一个标高，反坡不断开，平坡时 V 尖对准跨中。
                h = brace[i]
                joint = [(h+n+1)//2 for n in brace[max(0, i-1):i+2]]
                m.box(13*s, min(joint), z, 13*s, max(joint), z, RIB)
                if not z:
                    m.put(13*s, h, z, RUST)
                    m.box(11*s, y+7, z, 11*s, y+8, z, TILE)
            elif abs(z) == 2:
                m.box(13*s, y, z, 13*s, y+6, z, RIB)
                m.box(10*s, y-2, z, 12*s, y-2, z, TILE)
            elif abs(z) == 1:
                m.box(4*s, y-2, z, 6*s, y-2, z, TILE)
                m.box(10*s, y+4, z, 11*s, y+5, z, TILE)
                m.box(11*s, y+6, z, 11*s, y+8, z, PLATE)
            elif not z:
                m.box(11*s, y+4, z, 11*s, y+9, z, RIB)
                m.box(10*s, y+4, z, 12*s, y+5, z, BRICK)
                m.put(12*s, y+5, z, RUST)
                m.put(12*s, y+4, z, PLATE)


class _Exterior:
    """外露构件止于实顶，斜撑和索脚可以沿用同一局部坐标。"""
    def __init__(self, model, roof):
        self.model = model
        self.roof = roof

    def put(self, x, y, z, block):
        if y >= self.roof[x, z][0]:
            self.model.put(x, y, z, block)

    def box(self, x, y, z, X, Y, Z, block):
        for u in span(x, X):
            for v in span(z, Z):
                base = max(min(y, Y), self.roof[u, v][0])
                if base <= max(y, Y):
                    self.model.box(u, base, v, u, max(y, Y), v, block)


def _wheel(f, x, z, r, rim=GOLD):
    # 轮座分列在轴两侧，索从轮缘越过敞开的支架，落进矮跨。
    y = 20-r
    for s in SIGNS:
        v = z+2*s
        for t in range(5):
            u = x+s*(5-t)
            f.box(u, y-2*(5-t), v, u, y-2*(4-t), v, RIB)
            f.put(u-s, y-2*(4-t), v, RUST)
        f.box(x, 8, v, x, y, v, RIB)
        f.box(x-2, y-1, v, x+2, y-1, v, RUST)
        f.box(x+r*s, 8, z, x+r*s, y, z, BEAM)
    for u in span(-r, r):
        for v in span(-r, r):
            d = u*u+v*v
            if (r-1)**2 < d <= r*(r+1):
                f.put(x+u, y+v, z, rim)
                if abs(u) == r or abs(v) == r:
                    f.put(x+u, y+v, z+1, RUST)
            elif d <= (r-1)**2 and (not u*v or abs(u) == abs(v)):
                f.put(x+u, y+v, z, RIB)
                if u and v:
                    f.put(x+u-(1 if u > 0 else -1), y+v, z, RIB)
    f.box(x, y, z-3, x, y, z+3, RUST)
    for s in SIGNS:
        f.put(x, y, z+3*s, LAMP)


def _headworks(f, form):
    if form == 'sun_gate':
        _wheel(f, -5, -15, 5)
    elif form == 'headgear':
        _wheel(f, -6, 0, 5)
    elif form == 'sun_pit':
        _wheel(f, 2, -3, 6)
    elif form == 'ropeways':
        for s in SIGNS:
            for x in span(-10, 10):
                y = 17 + (x*s+10)//7
                f.box(x, y-1, 5*s, x, y, 5*s, RIB)
                f.put(x, y, 5*s, PLATE)
                f.put(x, y, 6*s, GOLD if abs(x) >= 7 else RUST)
            for x in (-10, 10):
                f.box(x, 12, 5*s, x, 20, 5*s, RIB)
                f.put(x, 20, 5*s, LAMP)
    elif form == 'plumb_shafts':
        for a in _pair(f, range(4)):
            for s in SIGNS:
                a.box(10+s*3, 10, 10, 10+s*3, 18, 10, RIB)
                a.box(10+s*3, 17, 10, 10+s*3, 17, 12, GOLD)
            a.box(7, 19, 10, 13, 19, 10, RUST)
            a.put(10, 20, 10, LAMP)
    elif form == 'bobbins':
        for a in _pair(f):
            # 绳筒的两片端盘由一根卧轴贯通，筒身缠绕的绳圈逐道露出。
            a.box(9, 14, -11, 9, 15, 11, RIB)
            for z in (-8, 8):
                _disc(a, 9, 15, z, 5, RUST, GOLD)
            for z in span(-7, 7):
                for x in span(6, 12):
                    h = 18 - abs(x-9)//2
                    a.box(x, 12, z, x, h, z, BEAM if z % 3 else GOLD)
    elif form == 'skip_towers':
        for t in span(-9, 9):
            f.box(t-1, 17, -t, t+1, 17, -t, BEAM)
            f.put(t, 18, -t, GOLD)
            if t % 4 == 0:
                f.box(t, 8, -t, t, 16, -t, RIB)
                f.put(t, 16, -t, LAMP)
    elif form in ('traveller', 'elbow'):
        for z in ((-5, 10) if form == 'traveller' else (8,)):
            for x in (-11, 9):
                f.box(x, 8, z-1, x, 18, z+1, RIB)
            f.box(-13, 18, z, 15, 18, z, RIB)
            f.box(-13, 19, z, 15, 19, z, PLATE)
            for x in (-11, 9):
                f.box(x-2, 18, z, x+2, 18, z, RUST)
                f.put(x, 19, z, GOLD)
            f.box(2, 17, z-1, 5, 19, z+1, BEAM)
            f.put(3, 17, z+1, LAMP)
    elif form == 'drum':
        for s in SIGNS:
            f.box(-11, 16, s*4, 11, 16, s*4, RUST)
            f.box(0, 10, s*4, 0, 16, s*4, RIB)
        _oct(f, 0, 16, 0, 5, GOLD, 2)


def _incline(f, x, y, start, length, pitch, bend=0):
    # 两条石轨架在外露枕木上。跨中空出，升坡处补满竖向的台阶。
    for t in range(length):
        u = x + bend*(max(0, t-8)//3)
        h, z = y + t//pitch, start+t
        f.box(u-2, h-1, z, u+2, h-1, z, BEAM if t % 2 else PLATE)
        for s in SIGNS:
            a = u+s*2
            f.put(u+s, h, z, FLOOR)
            if not t % pitch:
                f.put(u+s, h-1, z, RUST)
            if t % 6 == 0 or t == length-1:
                f.box(a, 8, z, a, h-1, z, RIB)
                f.put(a, h-1, z, GOLD)
                if 0 < t < length-1:
                    f.box(a, h-3, z-1, a, h-2, z+1, BEAM)
        if t == length-1:
            f.box(u-2, h, z, u+2, h, z, GOLD)
            f.put(u, h, z, LAMP)


def _yard(f, form):
    if form == 'grades':
        for a in _pair(f):
            _incline(a, 8, 11, -16, 32, 4)
    elif form == 'points':
        for s in SIGNS:
            _incline(f, 5*s, 14, -12, 29, 6, s)
    elif form == 'lookout':
        _incline(_Side(f, 1), 6, 13, -16, 25, 4)
        for s in SIGNS:
            f.box(-15, 18, 5+s*6, -3, 18, 5+s*6, PLATE)
            f.box(-9+s*6, 18, -1, -9+s*6, 18, 11, RIB)
            for x in (-15, -3):
                f.box(x, 12, 5+s*6, x, 19, 5+s*6, BEAM)
                f.put(x, 19, 5+s*6, LAMP)
    elif form == 'cutting':
        _incline(f, -4, 10, -9, 26, 7)
        for z in (-5, 2, 9):
            for x in span(-10, 2):
                h = 16-abs(x+4)//2 - (z+5)//7
                f.box(x, h-1, z, x, h, z, BEAM)
                if x in (-10, 2):
                    f.box(x, 8, z, x, h, z, GOLD)
                if x == -4:
                    f.put(x, h, z, LAMP)
    elif form == 'wreck':
        for z in span(-16, 15):
            if -4 <= z <= 0:
                continue
            u = (z+6)//2 + (4 if z > 0 else 0)
            h = 17 if z < 0 else 15
            f.box(u-3, h-1, z, u+3, h-1, z, BEAM)
            for s in SIGNS:
                f.put(u+s, h, z, TILE)
                if z % 5 == 0:
                    f.box(u+s*3, 8, z, u+s*3, h-1, z, GOLD)
        for t in range(8):
            u = 4+t//2
            f.box(u, 13, t, u+4, 17, t, WOOD if t in (0, 7) else BEAM)
            f.box(u+4, 13, t, u+4, 17, t, RUST)
            f.put(u+3, 17, t, GOLD)
    elif form == 'buffers':
        for a in _pair(f):
            _incline(a, -8, 11, -10, 23, 3)
    elif form == 'flyover':
        _incline(f, -3, 12, -16, 33, 5)
        _incline(_Side(f, 3), -7, 16, -14, 29, 8)
    elif form == 'junction':
        for a in _pair(f, range(4)):
            _incline(a, 0, 16, 6, 12, 6)
    elif form == 'hairpin':
        for a in _pair(f):
            _incline(a, 9, 15, -14, 29, 6)
        _incline(_Side(f, 1), -10, 18, -9, 19, 10)
    elif form == 'rotunda':
        _oct(f, 0, 18, 0, 11, GOLD)
        _oct(f, 0, 18, 0, 7, BEAM)
        for t in span(-13, 13):
            z = t//2
            f.box(t, 18, z-2, t, 18, z+2, BEAM)
            for s in SIGNS:
                f.put(t, 19, z+s, TILE)
        f.box(-1, 13, -1, 1, 18, 1, RUST)
        f.put(0, 19, 0, LAMP)


def _hammer(f, x, z, h):
    # 双导轨夹一根落杵，高低相邻的砧座共用一条岩槽。
    for s in SIGNS:
        u = x+3*s
        f.box(u, 8, z-1, u, h-1, z+1, RIB)
        f.box(u, h-3, z-1, u, h-3, z+1, RED)
    f.box(x-3, h-1, z-1, x+3, h-1, z+1, BRICK)
    f.box(x-1, h-4, z-1, x+1, h, z+1, SHALE)
    f.box(x-2, h-4, z-2, x+2, h-4, z+2, RED)
    f.put(x, h-2, z+1, LAMP)
    f.put(x, h, z, WHITE)


def _mill(f, form):
    if form == 'battery':
        for z, h in ((-11, 17), (-3, 20), (5, 18), (13, 15)):
            _hammer(f, 0, z, h)
    elif form == 'fault':
        for z in span(-16, 16):
            x = -z//2
            h = 19-abs(z)//6
            f.box(x-2, 12, z, x, h, z, SHALE)
            f.box(x-1, h, z, x, h, z, WHITE)
            f.box(x+1, 12, z, x+2, h-3, z, STONE)
            if z % 7 <= 1:
                f.box(x+3, 12, z, x+8, 12, z, WHITE)
    elif form == 'cleft':
        for a in _pair(f):
            for z in span(-10, 14):
                x = 2+z//8
                h = 16 + (z+10)//7
                a.box(x, 10, z, x+1, h, z, SHALE)
                a.box(x, h-2, z, x+1, h-2, z, WHITE)
                if z in (-8, 4, 11):
                    a.box(x, h, z, 11, h, z, RED)
    elif form == 'screen':
        for a in _pair(f):
            for t in range(27):
                x, h = t-13, 14+t//5
                for z in (5, 10, 15):
                    a.box(x, h-1, z, x, h, z, RIB)
                    if t % 6 == 1:
                        a.box(x, 8, z, x, h, z, RIB)
                        a.put(x, h-1, z, RED)
                if not t % 3:
                    a.box(x, h, 5, x, h, 15, SHALE)
    elif form == 'rubble':
        for x, z, n in ((-7, 4, 5), (-1, 7, 3), (5, 10, 2)):
            for t in range(n):
                _oct(f, x, 11+t, z, n-t, WHITE if t == 2 else SHALE, 2)
    elif form == 'comb':
        for x in (-13, -5, 3, 11):
            for z in (-11, -4, 3, 10):
                f.box(x, 10, z-1, x+1, 15, z+1, SHALE)
                f.box(x, 15, z-1, x+1, 15, z+1, WHITE)
    elif form == 'jaw_pair':
        for a in _pair(f):
            _hammer(a, -2, 9, 18)
            a.box(-10, 16, 9, -3, 16, 9, RED)
    elif form == 'quarry':
        for x in (-11, -5, 1):
            for k in range(6):
                f.box(x, 9, -15+k*4, x+2, 11+k, -12+k*4, SHALE)
                f.box(x, 11+k, -15+k*4, x+2, 11+k, -15+k*4, RED)
    elif form == 'stamps':
        _hammer(f, 0, 0, 20)
        for a in _pair(f, range(4)):
            a.box(0, 16, 0, 10, 16, 0, RED)
            a.box(10, 16, 0, 10, 16, 10, RIB)
            a.box(10, 8, 0, 10, 15, 0, SHALE)
    elif form == 'eccentric':
        _wheel(f, -8, 3, 5, RED)
        for z in (-6, 11):
            _hammer(f, -5, z, 17)
    elif form == 'rollers':
        for a in _pair(f):
            a.box(-14, 15, 4, 14, 16, 4, RIB)
            for x in (-13, 13):
                a.box(x-1, 9, 3, x+1, 18, 5, RIB)
                a.box(x-1, 16, 3, x+1, 16, 5, RED)
                a.put(x, 17, 2, LAMP)
            for x in range(-11, 12, 4):
                a.box(x-1, 14, 2, x+1, 17, 5, SHALE)
                a.box(x-1, 17, 2, x+1, 18, 3, WHITE)


def _bloom(f, x, z, y, h, lean):
    # 晶面随轴一起斜移，末两层收成棱尖。根部压入采光带，避免悬在玻璃上方。
    for t in range(h-y+1):
        u = x + round(lean*t/(h-y))
        r = min(2 if h-y >= 7 else 1, h-t-y)
        for dx in span(-r, r):
            for dz in span(-r, r):
                if abs(dx)+abs(dz) > r+1:
                    continue
                b = WHITE if dx < 0 else FROST if dz <= 0 else BLUE
                if dx == dz == 0:
                    b = COLD if t >= h-y-1 else FROST
                f.put(u+dx, y+t, z+dz, b)


def _beds(f, form):
    if form == 'hotbeds':
        for a in _pair(f):
            for z in (-11, -5, 1, 7, 13):
                for x in range(4, 17):
                    h = 19-abs(x-10)//2
                    a.box(x, h-1, z, x, h, z, WHITE)
                    if x in (4, 16):
                        a.box(x, 9, z, x, h, z, TEAL)
                    if x == 10:
                        a.put(x, h, z, COLD)
    elif form == 'mirror':
        for a in _pair(f, range(4)):
            a.box(-9, 12, 9, 9, 12, 9, TEAL)
            _bloom(a, 0, 9, 10, 16, 2)
    elif form == 'terraces':
        for a in _pair(f):
            _bloom(a, 3, 9, 12, 18, -4)
            _bloom(a, -4, 12, 11, 16, -3)
            _bloom(a, -10, 13, 11, 15, -2)
    elif form == 'fan':
        for x, z, h, lean in ((-8, -3, 16, -6), (-4, -2, 19, -4), (0, 0, 20, 0),
                             (4, 1, 18, 4), (8, 3, 15, 6)):
            _bloom(f, x, z, 9, h, lean)
        for a in _pair(f, (1, 3)):
            _bloom(a, 3, 0, 12, 17, 5)
    elif form == 'spines':
        for a in _pair(f):
            for k in range(3):
                _bloom(a, 6-k, 5*k-5, 10, 16+2*k, 6)
    elif form == 'geode':
        for a in _pair(f, range(4)):
            _bloom(a, 7, 2, 12, 18, 6)
    elif form == 'light_wells':
        for a in _pair(f):
            _bloom(a, 8, 12, 13, 19, 5)
            _bloom(a, 8, 12, 13, 18, -4)
    elif form == 'twins':
        for a in _pair(f):
            for z in (-6, 0, 6):
                _bloom(a, 9, z, 13, 20 if not z else 18, 5)
                _bloom(a, 9, z, 13, 19 if not z else 17, -5)
    elif form == 'rosette':
        for a in _pair(f):
            for z in (-9, 9):
                _bloom(a, 9, z, 13, 20, 7)
            _bloom(_Side(f, a.side+1), 9, 0, 12, 20, 7)
            a.box(0, 19, -8, 0, 20, 8, WHITE)


def _rank(f, x, z, heights):
    # 管口保留深色内膛，外圈白唇。隔一格布管，能从缝隙望见背后的第二排。
    for n, h in enumerate(heights):
        u = x+4*n
        for y in range(9, h+1):
            _oct(f, u, y, z, 1, WHITE if y == h else TILE if y == h-2 else TEAL)
        f.put(u, h-1, z, BLACK)
        f.put(u, h-1, z+1, COLD)
        if n:
            f.box(u-2, 10, z, u-2, min(h, heights[n-1])-3, z, RIB)


def _tuning(f, form):
    if form == 'reeds':
        _rank(f, -12, -5, (14, 16, 18, 20, 19, 17, 15))
        _rank(f, -6, 4, (13, 15, 17, 16))
    elif form == 'forks':
        for z, h in ((-10, 16), (0, 18), (10, 20)):
            f.box(-2, 9, z-1, 2, 13, z+1, TEAL)
            f.box(-5, 13, z-1, 5, 14, z+1, TEAL)
            for s in SIGNS:
                f.box(s*4, 14, z-1, s*5, h, z+1, WHITE)
                f.box(s*4, h-2, z-1, s*5, h-2, z+1, BLUE)
                f.put(s*4, h, z, COLD)
    elif form == 'ear':
        for a in _pair(f):
            for x in span(-8, 8):
                h = 19-abs(x)//2
                a.box(x, h-1, 6, x, h, 6, WHITE)
                if abs(x) == 8:
                    a.box(x, 9, 6, x, h, 6, TEAL)
            _rank(a, 9, 2, (18, 15))
    elif form == 'beats':
        for a in _pair(f):
            a.box(-9, 10, -11, -9, 17, -11, RIB)
            a.box(-9, 17, -12, -9, 17, 12, BEAM)
            a.box(-11, 15, 0, -7, 19, 3, TEAL)
            a.box(-11, 16, 1, -7, 18, 2, WHITE)
            a.put(-9, 19, 1, COLD)
    elif form == 'cases':
        for s in SIGNS:
            for t in range(4):
                z, h = -13+4*t, 13+t
                f.box(5*s, 8, z, 13*s, h, z+2, TEAL)
                f.box(5*s, h, z, 13*s, h, z+2, GLASS)
                for x in (5, 13):
                    f.box(x*s, h, z, x*s, h, z+2, WHITE)
    elif form == 'strings':
        for x in (-12, -6, 0, 6, 12):
            for z in span(-10, 10):
                h = 14 + abs(z)//2
                f.box(x, h-1, z, x, h, z, GLASS)
                if abs(z) == 10:
                    f.box(x, 12, z, x, h, z, WHITE)
                    f.put(x, h, z, COLD)
    elif form == 'mute':
        _rank(f, 3, -8, (16, 15, 13))
        _rank(f, 3, 8, (13, 14, 16))
    elif form == 'resonance':
        for d in (5, 10, 15):
            _oct(f, 0, 21-d//2, 0, d, WHITE)
        for a in _pair(f, range(4)):
            for r in range(4, 17):
                a.box(0, 10, r, 0, 21-r//2, r, TEAL)
                if r % 5 == 0:
                    a.put(0, 21-r//2, r, COLD)
    elif form == 'choir':
        _rank(f, -12, -12, (20, 19, 17, 15, 16, 18, 19))
        _rank(f, -10, -6, (16, 15, 14, 15, 17, 18))
        _rank(f, 0, 4, (16, 17, 19, 20))
    elif form == 'fork_bridge':
        f.box(-10, 17, -10, 10, 18, -7, TEAL)
        f.box(-1, 8, -16, 1, 18, -10, WHITE)
        for s in SIGNS:
            for z in (-9, 11):
                f.box(s*7, 9, z-1, s*9, 19, z+1, TEAL)
            f.box(s*7, 18, -8, s*9, 19, 14, WHITE)
            f.box(s*7, 18, 9, s*9, 20, 12, BLUE)
            f.put(s*8, 20, 10, COLD)


def _hopper(f, x, z, y, size):
    # 漏斗喉部为封闭的干槽，外锥搭接在四道斜肋上。
    for t in range(size):
        r = 2+t
        _oct(f, x, y+t, z, r, MOSS if t == size-1 else TILE, 2)
        for s in SIGNS:
            f.box(x+s*r, y+t-1, z, x+s*r, y+t, z, STONE)
            f.box(x, y+t-1, z+s*r, x, y+t, z+s*r, STONE)
    f.box(x-1, 8, z-1, x+1, y, z+1, BLACK)
    f.put(x, y, z, LAMP)
    for s in SIGNS:
        r = size+1
        f.box(x+r*s, 8, z, x+r*s, y+size-1, z, RIB)
        f.box(x, 8, z+r*s, x, y+size-1, z+r*s, RIB)


def _flume(f, x, z, length, h):
    pitch = max(4, (length-1)//(20-h) + 1)
    for t in range(length):
        y = h+t//pitch
        f.box(x-2, y-1, z+t, x+2, y, z+t, SHALE)
        for s in SIGNS:
            u = x+2*s
            f.put(u, y, z+t, TILE)
            f.put(u, y+1, z+t, MOSS if t % 6 < 2 else TEAL)
            if not t % 6:
                f.box(u, 8, z+t, u, y-1, z+t, RIB)
                f.put(u, y-1, z+t, LAMP)


def _settling(f, form):
    if form == 'scroll':
        _flume(f, -10, -13, 26, 13)
        _flume(_Side(f, 3), 10, -11, 23, 15)
        _flume(f, 10, -10, 23, 16)
        _hopper(f, 8, 10, 11, 5)
    elif form == 'outfalls':
        for a in _pair(f, range(4)):
            for z in range(4, 17):
                for s in SIGNS:
                    a.box(9+s*2, 8, z, 9+s*2, 11, z, RIB)
                    a.put(9+s*2, 11, z, MOSS)
                if z in (5, 12, 16):
                    a.box(6, 12, z, 12, 12, z, SHALE)
                    a.put(9, 12, z, LAMP)
    elif form == 'cascade':
        for a in _pair(f):
            _flume(a, 9, -15, 30, 12)
            _hopper(a, 9, 9, 15, 4)
    elif form == 'plug':
        _oct(f, 0, 13, 0, 5, STONE, 2)
        for s in SIGNS:
            f.box(-11, 12, 3*s, 11, 13, 3*s, MOSS)
            for x in (-11, 11):
                f.box(x, 9, 3*s, x, 13, 3*s, RIB)
                f.put(x, 13, 3*s, LAMP)
    elif form == 'staff':
        _hopper(f, 7, -4, 11, 6)
        for x in (-10, -4):
            f.box(x, 10, 4, x+1, 20, 5, RIB)
            for y in (12, 15, 18):
                f.box(x, y, 4, x+1, y, 5, WHITE)
        f.box(-11, 20, 4, 0, 20, 5, MOSS)
        f.box(0, 9, 4, 0, 20, 4, RIB)
        f.put(0, 19, 5, LAMP)
    elif form == 'sumps':
        for a in _pair(f):
            _flume(a, 9, -14, 28, 12)
            _hopper(a, 9, 5, 13, 6)
    elif form == 'aqueduct':
        _flume(_Side(f, 3), 0, -17, 34, 11)
        for x in (-12, 0, 12):
            f.box(x, 9, -6, x+1, 16, -5, RIB)
            f.box(x, 9, 5, x+1, 16, 6, RIB)
            f.box(x, 16, -11, x+1, 17, 11, RIB)
            f.box(x, 17, -6, x+1, 17, 6, MOSS)
    elif form == 'sluices':
        for a in _pair(f):
            _flume(a, 5, -16, 30, 10)
            a.box(-12, 16, 9, 12, 16, 10, RIB)
            a.box(-7, 16, 9, 7, 16, 9, MOSS)
            for x in (-12, 12):
                a.box(x, 9, 9, x, 17, 10, RIB)
    elif form == 'catchment':
        _hopper(f, -5, 3, 10, 9)
    elif form == 'breach':
        _flume(f, 2, -10, 27, 12)
        _hopper(f, -1, 10, 12, 5)
    elif form == 'bins':
        for a in _pair(f, range(4)):
            _hopper(a, 9, 9, 14, 5)
    elif form == 'maw':
        for r in (6, 9, 12, 14):
            _oct(f, 3, min(20, 12+r//3*2), -1, r, MOSS)
        for a in _pair(f):
            _flume(a, 11, -13, 22, 14)
            for z in (-9, 9):
                a.box(11, 9, z, 13, 20, z+1, RIB)
                a.box(11, 18, z, 13, 18, z+1, MOSS)
                a.put(12, 19, z, LAMP)


_WORKS = {
    1: (_hoist_roof, _headworks),
    2: (_rail_roof, _yard),
    3: (_jaw_roof, _mill),
    4: (_bud_roof, _beds),
    5: (_tone_roof, _tuning),
    6: (_sink_roof, _settling),
}


# --- Walkable sections. All elevations refer to the top solid block. ---

def _bank(f, left, right, front, back, height, trim, paving=FLOOR):
    """Full-width steps toward a firing ledge, with the return lane behind it."""
    for z in span(front-height, back):
        y = min(height, z-front+height+1)
        f.box(left, 1, z, right, y, z, BRICK)
        f.box(left, y, z, right, y, z, trim if z == front-1 else paving)
        for x in (left, right):
            f.put(x, y, z, LAMP if z in (front, back) else trim)


def _viaduct(f, trim, split=False):
    """Two eight-step climbs and a high lateral dash. A broken span has a catch floor."""
    for s in SIGNS:
        for z in span(5, 12):
            h = z-4
            f.box(9*s, 1, z, 12*s, h, z, BRICK)
            f.box(9*s, h, z, 12*s, h, z, WOOD)
            f.put(12*s, h, z, trim)
        x = 3*s if split else 0
        f.box(x, 8, 12, 12*s, 8, 15, WOOD)
        f.box(x, 8, 12, 12*s, 8, 12, trim)
        f.box(x, 8, 15, 12*s, 8, 15, trim)
        f.box(11*s, 1, 15, 12*s, 7, 15, RIB)
        f.put(11*s, 6, 15, LAMP)
        f.put(3*s, 8, 12, LAMP)


def _bowl(m, x, z, rx, rz, depth, lip, bed=BLACK):
    """Dry receiving net. Each inset is one block lower than the previous one."""
    for u in span(-rx, rx):
        for v in span(-rz, rz):
            d = min(rx-abs(u), rz-abs(v), rx+rz-2-abs(u)-abs(v))
            if d < 0:
                continue
            y = -min(d, depth)
            p, q = x+u, z+v
            for k in range(y+1, 1):
                m.blocks.pop((p, k, q), None)
            mat = lip if not d else TILE if d < depth else bed
            if d >= depth and not (u or v):
                mat = COLD
            if y > -3:
                m.put(p, y-1, q, BRICK)
            m.put(p, y, q, mat)


def _oct(f, x, y, z, radius, stone, width=1):
    cap = radius + (radius+1)//2
    for u in span(-radius, radius):
        for v in span(-radius, radius):
            d = min(radius-max(abs(u), abs(v)), cap-abs(u)-abs(v))
            if 0 <= d < width:
                f.put(x+u, y, z+v, stone)


def _disc(f, x, y, z, r, rim, hub, teeth=False):
    """Vertical sheave, with a solid axle, spokes and optional crusher teeth."""
    for u in span(-r, r):
        for v in span(-r, r):
            d = u*u + v*v
            if d > r*(r+1):
                continue
            if d >= (r-1)*(r-1):
                b = rim
            elif abs(u)+abs(v) <= 2:
                b = hub
            elif not u*v or abs(abs(u)-abs(v)) <= 1:
                b = RIB
            else:
                continue
            f.put(x+u, y+v, z, b)
            if teeth and d >= r*(r-1) and (u-v) % 3 == 0:
                f.put(x+u, y+v, z-1, WHITE)
    f.box(x, y, z-1, x, y, z+1, hub)
    f.put(x, y, z-1, LAMP)


def _prop(f, x, z, h, shaft, collar):
    f.box(x-1, 1, z-1, x+1, 2, z+1, TILE)
    f.box(x, 1, z, x, h, z, shaft)
    for y in (2, h-1):
        f.box(x-1, y, z, x+1, y, z, collar)
        f.box(x, y, z-1, x, y, z+1, collar)
    f.put(x, h-2, z, LAMP)


def _crystal(f, x, y, z, height, radius, lean=0):
    """Prismatic habit. The hexagonal cut travels sideways as the tip grows."""
    n = abs(height)
    for t in range(n):
        k = y + (t if height > 0 else -t)
        r = min(radius, n-1-t)
        cx = x + (t*abs(lean)//n) * (-1 if lean < 0 else 1)
        for u in span(-r, r):
            for v in span(-r, r):
                if abs(u)+abs(v) > r + r//2:
                    continue
                if u == v == 0:
                    b = COLD if t in (1, n-2) else FROST
                elif u == r or v == -r:
                    b = FROST
                elif u < 0 and v >= 0:
                    b = BLUE
                else:
                    b = WHITE
                f.put(cx+u, k, z+v, b)


def _sleepers(f, x, y, start, end, bend=0):
    """Run-out beyond a broken fishplate is bent one block every three ties."""
    for t, z in enumerate(span(start, end)):
        a = x + bend*(t//3)
        f.box(a-2, y, z, a+2, y, z, BEAM if t % 2 else WOOD)
        for i in SIGNS:
            f.put(a+i, y, z, RUST if t in (0, abs(end-start)) else TILE)


def _sling(f, x, z, bottom, top, load):
    """Counterweight or an open ore skip, slung beneath a transverse girder."""
    f.box(x-2, bottom, z-2, x+2, bottom, z+2, TILE)
    f.box(x-2, top, z, x+2, top, z, RUST)
    for s in SIGNS:
        f.box(x+2*s, bottom+1, z-2, x+2*s, bottom+2, z+2, RUST)
        f.box(x+2*s, bottom+2, z, x+2*s, top-1, z, RIB)
        f.box(x-1, bottom+1, z+2*s, x+1, bottom+1, z+2*s, WOOD)
        f.put(x+2*s, bottom, z-2, LAMP)
    if load:
        f.box(x-1, bottom+1, z-1, x+1, bottom+2, z+1, load)
        f.put(x, bottom+3, z, WHITE)


def _fork(f, x, z, h, gap=2):
    """Freestanding fork with contrasting resonators on its inner faces."""
    f.box(x-1, 1, z-1, x+1, 3, z+1, TILE)
    f.box(x-gap, 3, z, x+gap, 4, z, TEAL)
    for s in SIGNS:
        f.box(x+s*gap, 4, z, x+s*gap, h, z, WHITE)
        f.box(x+s*gap, h-2, z, x+s*gap, h-1, z, BLUE)
        f.put(x+s*gap, h, z, COLD)


def _pair(m, turns=(0, 2)):
    for side in turns:
        yield _Side(m, side)


# --- South. The two rope runs descend on different sides of the sun wheel. ---

def _sun(m, z, r):
    y = 13
    for s in SIGNS:
        x = (r+2)*s
        _prop(m, x, z, 15, RIB, RUST)
        m.box(x, 14, z, (r-2)*s, 14, z, RUST)
        m.box(r*s, 2, z, r*s, y, z, BLACK)
        m.box((r-1)*s, 1, z-1, (r+1)*s, 2, z+1, GOLD)
    m.box(-r-2, y, z+1, r+2, y, z+1, BEAM)
    _disc(m, 0, y, z, r, RUST, GOLD)
    _disc(m, 0, y, z-2, r-1, GOLD, RUST)
    for x in (-r+1, 0, r-1):
        m.box(x, y, z-2, x, y, z, RIB)
    m.put(0, y, z-3, LAMP)


def _hoist(m, name):
    if name == 'two_suns':
        # Seen from the north: a smaller second sun through the first one's spokes.
        _sun(m, 9, 7)
        for s in SIGNS:
            _bank(m, s*6, s*14, -11, -7, 4, RUST, WOOD)
            m.box(s*10, 5, -10, s*10, 16, -10, RIB)
            m.box(s*10, 15, -10, s*10, 15, 9, RUST)
        m.box(-10, 16, -10, 10, 16, -10, RIB)
        _sling(m, 0, -10, 9, 16, WHITE)
        _oct(m, 0, 0, 0, 9, GOLD)
        return [], [(-12, 4, -9), (12, 4, -9)]
    if name == 'block_tackle':
        for f in _pair(m):
            _bank(f, 5, 11, 10, 14, 4, RUST, WOOD)
            _prop(f, -10, 9, 15, RIB, RUST)
            f.box(-10, 15, 9, 10, 15, 9, BEAM)
            _sling(f, 7, 9, 9, 15, None)
            _disc(f, -7, 11, 9, 4, RUST, GOLD)
        return [], [(9, 4, 13)]
    if name == 'braid':
        for f in _pair(m, (1, 3)):
            _viaduct(f, RUST)
            for i in range(-10, 11):
                y = 12 + (0, 1, 2, 1)[abs(i)//2 % 4]
                f.box(i, y, 8, i, y+1, 8, BEAM)
                f.box(i, 26-y, 9, i, 27-y, 9, GOLD)
            for s in SIGNS:
                f.box(s*10, 12, 8, s*10, 15, 9, RIB)
                f.box(s*10, 13, 8, s*10, 13, 14, RIB)
                f.box(s*10, 9, 14, s*10, 13, 14, RIB)
        return [], [(-14, 8, -6)]
    if name == 'plumb':
        for f in _pair(m, range(4)):
            _bowl(f.m, *_turn(10, 10, f.side), 5, 5, 3, RUST)
            f.box(10, 6, 10, 10, 20, 10, RIB)
            _crystal(f, 10, 6, 10, -5, 2)
            f.box(8, 16, 10, 12, 16, 10, GOLD)
        return [], [(15, 0, 9)]
    if name == 'rope_shop':
        for f in _pair(m):
            for z, r in ((7, 2), (10, 3), (13, 4)):
                _disc(f, 10, r+1, z, r, BEAM, RUST)
            f.box(10, 4, 6, 10, 4, 14, GOLD)
            _bank(f, -13, -6, 8, 13, 2, RUST, WOOD)
            f.box(-12, 3, 12, -7, 3, 13, BEAM)
        return [], [(-11, 2, 10)]
    if name == 'empty_cages':
        for s in SIGNS:
            m.box(-13, 14, s*9, 13, 14, s*9, BEAM)
            _sling(m, 9*s, 9*s, 1, 14, None)
            _sling(m, -9*s, 9*s, 6, 14, SHALE)
            _prop(m, -13*s, 9*s, 14, RIB, RUST)
        return [], [(-9, 0, 9)]
    if name == 'swing':
        # Cover alternates across the long diagonal. Leave both outside lanes open.
        for f in _pair(m):
            _prop(f, 7, 6, 14, RIB, RUST)
            f.box(7, 14, 6, 7, 14, 15, RUST)
            _sling(f, 7, 12, 1, 14, STONE)
            _bowl(m, *_turn(-9, 10, f.side), 4, 5, 2, GOLD)
        return [(11, 8), (-11, -8), (3, -11), (-3, 11), (-7, 3), (7, -3)], [(13, -6)]
    if name == 'weighbridge':
        # Both grades run toward the empty weighing pan on the low side.
        for s in SIGNS:
            _bank(m, 6*s, 12*s, -10, -6, 3, GOLD, WOOD)
            _bowl(m, s*9, 9, 5, 5, 2, RUST, WOOD)
            _sling(m, s*9, 9, 6, 14, None)
            m.box(s*9, 14, 9, s*9, 14, 18, RIB)
        return [(-9, -2, 9), (9, -2, 9), (-9, 3, -8), (9, 3, -8), (-13, 3), (13, 3)], [(7, -15)]
    if name == 'jib':
        for f in _pair(m, (0, 3)):
            _bank(f, 6, 12, 11, 15, 5, RUST, WOOD)
            _prop(f, 14, 8, 15, RIB, GOLD)
            f.box(4, 14, 8, 14, 15, 8, BEAM)
            _sling(f, 6, 8, 9, 14, BLACK)
        return [(9, 5, 13), (13, 5, -9), (-9, -9), (-9, 9), (3, -11), (-12, 3)], [(-12, -6)]
    if name == 'hook_yard':
        for f in _pair(m, range(4)):
            _prop(f, 7, 7, 13, RIB, GOLD)
            f.box(7, 12, 7, 13, 12, 7, RUST)
            f.box(13, 4, 7, 13, 12, 7, BLACK)
            f.box(11, 4, 7, 13, 4, 7, RUST)
            f.put(11, 5, 7, RUST)
        _oct(m, 0, 0, 0, 10, GOLD)
        return [(9, 11), (-11, 9), (-9, -11), (11, -9), (0, 12), (0, -12)], [(6, 14)]
    if name == 'rope_reel':
        for f in _pair(m):
            for z in (6, 12):
                _disc(f, 9, 5, z, 4, RUST, WOOD)
                f.box(9, 1, z+1, 9, 5, z+1, RIB)
            f.box(9, 5, 6, 9, 5, 12, BEAM)
        return [(9, 9), (-9, -9), (14, -8), (-14, 8), (5, -11), (-5, 11)], [(10, 15)]
    if name == 'carriage':
        _viaduct(m, RUST)
        for s in SIGNS:
            _prop(m, s*9, -11, 15, RIB, GOLD)
            m.box(s*9, 15, -11, s*9, 15, 13, RUST)
            _sling(m, s*9, -5, 6, 15, SHALE)
        m.box(-9, 15, -5, 9, 15, -5, BLACK)
        return [(-7, 8, 14), (7, 8, 14), (6, -8), (-6, -8), (13, -6), (-13, -6)], [(13, -10)]
    if name == 'brake':
        # Defend the small central brake shoe from the four gaps in the drum.
        for f in _pair(m, range(4)):
            for t in range(5, 12):
                z = 14-t//2
                f.box(t, 1, z, t, 3, z+1, BRICK)
                f.box(t, 4, z, t, 4, z+1, RUST)
            _prop(f, 12, 6, 12, RIB, GOLD)
            f.box(12, 12, 6, 12, 12, 18, BEAM)
        _oct(m, 0, 0, 0, 7, GOLD, 2)
        return [(3, 13), (-13, 3), (-3, -13), (13, -3), (6, 5), (-6, -5)], [(13, 11)]
    if name == 'pendulum':
        for f in _pair(m, (0, 1)):
            _sling(f, 9, 8, 1, 15, BLACK)
            f.box(9, 15, 8, 9, 15, 17, RUST)
            _bank(f, 5, 12, 12, 15, 1, RUST, WOOD)
        for s in SIGNS:
            _prop(m, 8*s, -10, 13, BEAM, RUST)
        return [(-13, 1, 10), (9, 1, 13), (-9, 5), (13, 5), (0, -12), (11, -6)], [(13, -12)]
    if name == 'pawl':
        for f in _pair(m):
            _disc(f, -10, 6, 10, 5, RUST, GOLD, True)
            _bank(f, 6, 13, 9, 13, 3, GOLD, WOOD)
            f.box(-11, 1, 11, -9, 7, 11, BEAM)
            f.box(-10, 6, 10, -10, 6, 12, RIB)
        return [(0, -11), (9, 3, 11), (-9, 3, -11), (12, -6), (-12, 6), (0, 11)], [(-13, 13), (13, -13)]
    if name == 'split_lift':
        for f in _pair(m, (1, 3)):
            _viaduct(f, GOLD, True)
            _disc(f, 0, 11, 16, 3, RUST, GOLD)
            f.box(0, 11, 16, 0, 11, 20, RIB)
        return [(-14, 8, 6), (14, 8, -6), (14, 8, 6), (-14, 8, -6), (4, -7), (-4, 7)], [(6, 7)]
    if name == 'dead_sun':
        _sun(m, 12, 7)
        _viaduct(_Side(m, 2), GOLD)
        for s in SIGNS:
            m.box(10*s, 15, -13, 10*s, 15, 12, RUST)
            m.box(9*s, 15, 12, 10*s, 15, 12, RIB)
            m.box(10*s, 9, -13, 10*s, 15, -13, RIB)
            _sling(m, 10*s, 2, 8, 15, WHITE)
        _oct(m, 0, 0, 0, 8, RUST, 2)
        return [(0, 9), (-7, 8, -14), (7, 8, -14), (-13, 7), (13, 7), (0, -9)], [(-13, 11), (13, 11)]
    raise KeyError(name)


# --- Southwest. Exposed sleepers, divergent inclines and a torn turntable. ---

def _trestle(f, x, start, end, height, torn=False):
    for z in span(start, end):
        for s in SIGNS:
            f.put(x+2*s, height-1, z, BEAM)
            if z in (start+1, end-1) and abs(z) >= 6:
                f.box(x+2*s, 1, z, x+2*s, height-1, z, BEAM)
                f.put(x+2*s, 3, z, RUST)
    _sleepers(f, x, height, start, end)
    if torn:
        f.box(x-1, height, end, x-1, height, end+2, TILE)
        f.put(x+1, height-1, end, GOLD)


def _tram(m, name):
    if name == 'step_line':
        for f in _pair(m):
            for t in span(-14, 14):
                y = min(10, 1 + (t+14)//2)
                f.box(6, y-1, t, 10, y, t, WOOD)
                if t % 3 == 1 and abs(t) >= 5:
                    f.box(10, 1, t, 10, y, t, BEAM)
                    f.box(6, 1, t, 6, y, t, BEAM)
                    f.put(6, y, t, LAMP)
                _sleepers(f, 8, y, t, t)
            f.box(6, 10, 14, 10, 10, 16, GOLD)
        return [], [(8, 10, 15)]
    if name == 'forked_track':
        for s in SIGNS:
            _sleepers(m, s*5, 0, -15, -4)
            _sleepers(m, s*5, 0, -2, 14, s)
            _trestle(m, 12*s, -12, -3, 9, True)
            _sling(m, s*10, 9, 1, 12, SHALE)
            m.box(s*10, 12, -3, s*10, 12, 17, BEAM)
        return [], [(12, -8)]
    if name == 'signal_box':
        _viaduct(m, GOLD)
        for f in _pair(m, (1, 3)):
            _trestle(f, 6, -13, 12, 13)
            for z in (-10, -6, 5, 9):
                f.box(5, 1, z, 5, 12, z, BEAM)
                f.box(5, 12, z, 8, 12, z, BEAM)
                f.put(5, 6, z, LAMP)
        return [], [(7, 8, 14)]
    if name == 'sleeper_rack':
        for f in _pair(m, range(4)):
            _bank(f, 6, 12, 8, 13, 2, BEAM, WOOD)
            for j in range(3):
                f.box(6+j, 3+j, 11, 12-j, 3+j, 13, BEAM)
                f.box(9, 3+j, 11, 9, 3+j, 13, GOLD)
        return [], [(8, 2, 9)]
    if name == 'blind_buffer':
        for f in _pair(m):
            _sleepers(f, 8, 0, -14, 9)
            f.box(5, 1, 10, 11, 2, 11, BEAM)
            f.box(5, 3, 10, 11, 3, 11, GOLD)
            for u in (6, 10):
                f.box(u, 1, 12, u, 5, 12, BRICK)
                f.put(u, 4, 12, LAMP)
            _sling(f, 8, -7, 1, 13, None)
            f.box(8, 13, -7, 8, 13, -18, BEAM)
        return [], [(8, 13)]
    if name == 'shunt':
        for f in _pair(m):
            _sleepers(f, 8, 0, -14, 14)
            for t in range(8):
                x = 5 + t
                z = 6 + t//2
                f.box(x, 1, z, x, 2+t%2, z+1, BEAM)
                f.put(x, 3+t%2, z, GOLD)
        return [(9, 4), (-9, -4), (-7, -12), (7, 12), (-4, 10), (4, -10)], [(13, -8)]
    if name == 'slipway':
        for f in _pair(m):
            for i in range(4):
                x = 5+2*i
                f.box(x, 1, 6, x+1, i+1, 14, WOOD)
                f.box(x, i+1, 6, x, i+1, 14, TILE)
            _trestle(f, -8, 6, 14, 8, True)
        return [(3, 10), (-3, -10), (8, -10), (-8, 10), (13, 4), (-13, -4)], [(12, -8)]
    if name == 'overpass':
        for f in _pair(m):
            _viaduct(f, GOLD)
            _sleepers(f, 6, 8, 12, 15)
            _sleepers(f, -6, 8, 12, 15)
            _prop(f, 6, 9, 6, BEAM, GOLD)
        return [(6, 8, 14), (-6, 8, -14), (-6, 8, 14), (6, 8, -14), (11, 1), (-11, -1)], [(13, -5)]
    if name == 'radial':
        for f in _pair(m, range(4)):
            _sleepers(f, 4, 0, 5, 15, 1)
            _bank(f, 9, 13, 9, 13, 3, GOLD, WOOD)
            f.box(12, 4, 12, 13, 5, 13, BEAM)
        return [(6, 12), (-12, 6), (-6, -12), (12, -6), (10, 3, 10), (-10, 3, -10)], [(8, 15)]
    if name == 'buried_train':
        for f in _pair(m):
            _bowl(m, *_turn(9, 10, f.side), 5, 6, 2, GOLD, WOOD)
            _sleepers(f, 9, -2, 7, 13)
            f.box(6, -1, 5, 11, 3, 6, BEAM)
            _trestle(f, -9, 6, 14, 7)
            _fault(f, -12, 8, 7, 4)
        return [(9, -2, 10), (-9, -2, -10), (-13, 6), (13, -6), (3, 10), (-3, -10)], [(14, 11)]
    if name == 'overshoot':
        # One intact elevated line, one trestle ending in mid-air above the net.
        _viaduct(_Side(m, 1), GOLD)
        _trestle(m, 10, -14, -3, 10, True)
        _bowl(m, 10, 7, 5, 5, 3, BEAM)
        _bank(m, 6, 13, 13, 15, 2, GOLD)
        return [(-14, 8, -6), (9, 2, 14), (10, -3, 7), (-14, 8, 6), (6, -6), (0, -12)], [(-6, 14)]
    if name == 'island':
        for s in SIGNS:
            _bowl(m, s*9, -8, 4, 6, 2, GOLD, STONE)
            _bowl(m, s*9, 8, 4, 6, 2, GOLD, STONE)
            _sleepers(m, s*9, -2, -11, -4)
            _sleepers(m, s*9, -2, 5, 11)
            m.box(s*9, 11, -14, s*9, 11, 14, BEAM)
            for z in (-14, 14):
                m.box(s*9, 1, z, s*9, 11, z, BEAM)
        return [(-9, -2, -7), (9, -2, 8), (0, 13), (0, -13), (9, -2, -7), (-9, -2, 8)], [(-13, 11)]
    if name == 'derailed':
        for s in SIGNS:
            _sleepers(m, s*8, 0, -14, 14)
            for t in span(0, 6):
                x, z = s*(5+t), -8+t//2
                m.box(x, 1, z-1, x, 3, z+1, BEAM)
                m.put(x, 4, z, STONE if t % 3 else SHALE)
                m.put(x, 2, z+1, RUST)
            m.box(s*7, 1, 7, s*9, 2, 12, WOOD)
        return [(-9, -11), (9, -11), (12, 8), (-12, 8), (3, 10), (-3, 10)], [(12, -12)]
    if name == 'switchback':
        for f in _pair(m):
            _bank(f, 6, 12, 11, 15, 6, BEAM, WOOD)
            _trestle(f, 9, -13, -4, 7, True)
            _sleepers(f, 9, 6, 11, 15)
            _prop(f, 13, 6, 13, BEAM, GOLD)
        return [(0, 10), (9, 6, 13), (-9, 6, -13), (10, -8), (-10, 8), (0, -12)], [(6, -5), (-6, 5)]
    if name == 'splinter':
        for f in _pair(m, range(4)):
            _trestle(f, 7, 6, 12, 6, True)
            f.box(9, 1, 7, 11, 4, 9, SHALE)
            f.box(9, 5, 7, 10, 5, 8, STONE)
            f.box(6, 1, 10, 8, 1, 12, WOOD)
        return [(13, 10), (-10, 13), (-13, -10), (10, -13), (6, 4), (-6, -4)], [(13, -5)]
    if name == 'turntable':
        _oct(m, 0, 0, 0, 13, BEAM, 2)
        _oct(m, 0, 0, 0, 10, GOLD)
        for f in _pair(m):
            _sleepers(f, 0, 0, 5, 15, 1)
            _bank(f, -13, -7, 11, 14, 3, GOLD, WOOD)
            _trestle(f, 10, 6, 14, 10, True)
            _disc(f, 9, 4, 13, 3, GOLD, RUST)
            f.box(9, 1, 14, 9, 5, 14, BEAM)
        return [(0, -10), (-10, 3, 12), (10, 3, -12), (-13, -5), (13, 5), (0, 10)], [(6, 11), (-6, -11)]
    raise KeyError(name)


# --- Northwest. Sawtooth roof, opposing crusher faces and fallen strata. ---

def _fault(f, x, z, size, fall):
    for u in range(size):
        h = max(1, fall-u//2)
        offset = z + u//3
        f.box(x+u, 1, offset, x+u, h, offset+2, SHALE)
        f.box(x+u, h, offset, x+u, h, offset+2, STONE)
        f.put(x+u, max(h-2, 1), offset, WHITE)
        if u % 3 == 0:
            f.put(x+u, h+1, offset+1, 'granite')


def _press(f, x, z, y):
    for s in SIGNS:
        f.box(x+s*3, 1, z, x+s*3, 13, z, RIB)
        f.put(x+s*3, 4, z, RED)
    f.box(x-3, 13, z, x+3, 13, z, BRICK)
    f.box(x-1, y+2, z, x+1, 12, z, RIB)
    f.box(x-2, y, z-1, x+2, y+2, z+1, RED)
    for t in (-2, 0, 2):
        f.box(x+t, y-1, z-1, x+t, y-1, z+1, WHITE)
    f.box(x-2, 1, z-1, x+2, 1, z+1, TILE)


def _crusher(m, name):
    if name == 'stamp_mill':
        for s in SIGNS:
            for t, z in enumerate((-11, -5, 5, 11)):
                _press(m, 9*s, z, 2 + (t*2 + (s+1)*2) % 8)
            m.box(9*s, 13, -12, 9*s, 13, 12, RED)
        return [], [(-14, 7)]
    if name == 'white_fault':
        for f in _pair(m):
            _fault(f, 5, 8, 9, 9)
            _bank(f, -12, -5, 11, 15, 5, RED, STONE)
            _crystal(f, -11, 6, 13, 7, 1, 2)
        return [], [(-7, 5, 14)]
    if name == 'sieve':
        for f in _pair(m):
            for t in range(11):
                h = 1+t//2
                f.box(5, 1, 5+t, 12, h, 5+t, BLACK)
                for x in span(5, 12):
                    f.put(x, h, 5+t, RIB if x % 2 else SHALE)
                f.put(5, h, 5+t, LAMP if t%3 == 0 else RED)
            _sling(f, 8, 13, 11, 15, STONE)
            f.box(8, 15, 13, 8, 15, 18, RIB)
        return [], [(-8, 6, -15)]
    if name == 'grit':
        for f in _pair(m):
            _fault(f, 5, 5, 8, 4)
            _fault(f, 5, 12, 6, 2)
            _bowl(m, *_turn(-9, 9, f.side), 4, 5, 2, RED, STONE)
        return [], [(10, 10)]
    if name == 'jaw_spares':
        for f in _pair(m, (1, 3)):
            for x, r in ((7, 3), (-9, 5)):
                _disc(f, x, r+1, 10, r, RED, RIB, True)
                f.box(x-1, 1, 11, x+1, r+1, 11, BRICK)
                f.box(x, r+1, 11, x, r+1, 16, BEAM)
                f.box(x, 1, 16, x, r+1, 16, RIB)
        return [], [(7, 12)]
    if name == 'shale_fan':
        for f in _pair(m, range(4)):
            _fault(f, 5, 6, 7, 3)
            _oct(f, 7, 0, 10, 4, RED)
        return [(8, 12), (-12, 8), (-8, -12), (12, -8), (4, -7), (-4, 7)], [(13, 5)]
    if name == 'hammer_run':
        for s in SIGNS:
            _press(m, s*9, 7, 8)
            _press(m, s*9, -8, 3)
            m.box(s*9, 13, -8, s*9, 13, 7, RED)
        return [(-9, 11), (9, 11), (-7, -4), (7, -4), (-12, -12), (12, -12)], [(13, 13)]
    if name == 'shear_face':
        for s in SIGNS:
            _bank(m, 6*s, 13*s, 10, 14, 4, RED)
            _fault(m, 9*s-3, -10, 7, 10)
        _bowl(m, 0, -11, 5, 5, 3, RED)
        return [(10, 4, 12), (-10, 4, 12), (0, -3, -11), (11, -4), (-11, -4), (0, 10)], [(-6, -13)]
    if name == 'camshaft':
        for f in _pair(m):
            f.box(9, 8, -14, 9, 8, 14, RIB)
            for z in (-12, 6, 12):
                _disc(f, 9, 8, z, 4, RED, RIB, True)
                f.box(9, 1, z, 9, 8, z, RIB)
        return [(12, 9), (-12, -9), (9, -8), (-9, 8), (0, 11), (0, -11)], [(-6, 14)]
    if name == 'deadfall':
        for f in _pair(m):
            _bank(f, 7, 13, 9, 14, 3, RED, STONE)
            f.box(6, 1, 6, 6, 7, 13, SHALE)
            f.box(6, 6, 6, 6, 6, 13, WHITE)
            _press(f, -10, 10, 4)
        return [(10, 3, 11), (-10, 3, -11), (-10, 6), (10, -6), (-5, 10), (5, -10)], [(5, 14)]
    if name == 'scree':
        for f in _pair(m):
            _bank(f, -13, -6, 10, 14, 5, RED, STONE)
            _fault(f, 7, 7, 6, 6)
            f.box(5, 0, 6, 5, 0, 15, RED)
            _bowl(m, *_turn(8, 14, f.side), 4, 3, 1, BRICK, SHALE)
        return [(-9, 5, 12), (9, 5, -12), (12, 4), (-12, -4), (0, -13), (0, 13)], [(13, 11)]
    if name == 'anvil':
        for f in _pair(m, range(4)):
            _press(f, 9, 10, 3)
            f.box(8, 10, 10, 10, 10, 16, RED)
            f.box(8, 1, 16, 10, 11, 16, BRICK)
        _oct(m, 0, 0, 0, 6, RED, 2)
        return [(9, 6), (-6, 9), (-9, -6), (6, -9), (13, -3), (-13, 3)], [(5, 13)]
    if name == 'crusher_throat':
        for f in _pair(m):
            _press(f, -9, 7, 2)
            _press(f, -9, 13, 7)
            _fault(f, 6, 10, 6, 5)
        return [(-9, 10), (9, -10), (12, 7), (-12, -7), (4, 12), (-4, -12)], [(13, -5)]
    if name == 'split_seam':
        # Parallel rock faces channel an ambush from the back of the long cut.
        for s in SIGNS:
            _fault(m, s*8-3, -14, 7, 6)
            _fault(m, s*8-3, -7, 7, 4)
            _bank(m, 6*s, 12*s, 9, 14, 3, RED, SHALE)
        return [(8, -9), (-8, -9), (-9, 3, 12), (9, 3, 12), (-13, -8), (13, -8)], [(5, 12)]
    if name == 'flywheel':
        for s in SIGNS:
            _disc(m, 10*s, 7, 7, 6, RED, RIB, True)
            m.box(s*10, 1, 8, s*10, 7, 8, RIB)
            _bank(m, 6*s, 13*s, -10, -6, 3, RED)
        return [(0, 11), (-9, 3, -8), (9, 3, -8), (-11, 12), (11, 12), (0, -9)], [(6, 12), (-6, 12)]
    if name == 'fallout':
        for f in _pair(m):
            _bowl(m, *_turn(10, 9, f.side), 5, 6, 3, RED)
            _fault(f, -12, 6, 7, 7)
            _fault(f, -12, 13, 5, 3)
        _oct(m, 0, 0, 0, 5, WHITE)
        return [(10, -3, 9), (-10, -3, -9), (-10, 11), (10, -11), (3, 13), (-3, -13)], [(-5, 12)]
    if name == 'hundred_teeth':
        # Look through the two rows of milling heads to a narrow high service walk.
        for f in _pair(m, (1, 3)):
            for x, r in ((-8, 5), (0, 3), (8, 5)):
                _disc(f, x, 10, 11, r, RED, RIB, True)
                f.box(x, 10, 11, x, 10, 18, RIB)
            for x in (-9, 9):
                f.box(x, 1, 12, x, 10, 12, RIB)
                f.box(x-1, 1, 11, x+1, 2, 13, RED)
        _viaduct(m, RED)
        _oct(m, 0, 0, 0, 8, RED)
        return [(0, -10), (-7, 8, 14), (7, 8, 14), (-13, -6), (13, -6), (0, 10)], [(-6, -13), (6, -13)]
    raise KeyError(name)


# --- North. Dry seed racks, inverted growth, a breach in the mother geode. ---

def _bed(f, x, z, length, tall):
    f.box(x-2, 1, z, x+2, 1, z+length, TEAL)
    for t in range(length+1):
        for s in SIGNS:
            f.put(x+s*2, 2, z+t, GLASS)
            if t in (0, length):
                f.box(x+s*2, 2, z+t, x+s*2, 4, z+t, WHITE)
        if t % 3 == 1:
            _crystal(f, x, 2, z+t, (3 + t if tall else 3), 1, (t % 2)*2-1)


def _spray(f, x, z, h):
    _crystal(f, x, 1, z, h, 2, -2)
    _crystal(f, x+2, 1, z-1, h*2//3, 1, 3)
    _crystal(f, x-2, 1, z+2, h//2, 1, -2)


def _garden(m, name):
    if name == 'seed_library':
        for f in _pair(m):
            _bed(f, 7, 5, 9, False)
            _bed(f, 12, 5, 8, True)
            f.box(5, 12, 5, 14, 12, 5, WHITE)
            f.box(5, 12, 5, 5, 12, 16, TEAL)
            f.box(14, 12, 5, 14, 12, 16, TEAL)
            for x in (5, 14):
                f.box(x, 12, 5, x, 18, 5, GLASS)
        return [], [(-8, 11)]
    if name == 'false_sky':
        # Reflections form half of the specimen, seen through the glass apron.
        for f in _pair(m, range(4)):
            _oct(f, 9, 0, 9, 5, TEAL)
            f.box(6, 0, 6, 12, 0, 12, GLASS)
            _crystal(f, 9, -3, 9, 3, 2, -1)
            _crystal(f, 9, 18, 9, -14, 3, 2)
            f.box(9, 18, 9, 9, 19, 9, WHITE)
        return [], [(-12, 11)]
    if name == 'nursery':
        for f in _pair(m):
            _bank(f, 6, 12, 11, 14, 5, BLUE, WHITE)
            _bed(f, -11, 5, 8, True)
            _crystal(f, 11, 6, 13, 6, 1, 2)
            _crystal(f, 8, 18, 11, -7, 2)
        return [], [(7, 5, 13)]
    if name == 'cuttings':
        for f in _pair(m):
            for x in (6, 10, 14):
                _crystal(f, x, 1, 8, x-2, 1)
                f.box(x-1, 1, 8, x+1, 1, 8, TEAL)
                f.box(x, 1, 9, x, 2, 11, WHITE)
            _bowl(m, *_turn(-9, 9, f.side), 5, 5, 2, TEAL, 'diorite')
        return [], [(10, 13)]
    if name == 'grafting':
        for f in _pair(m, range(4)):
            _spray(f, 10, 9, 9)
            f.box(5, 1, 13, 11, 1, 14, TEAL)
            for x in (6, 8, 10):
                f.put(x, 2, 14, FROST)
        return [], [(5, 9)]
    if name == 'new_growth':
        for f in _pair(m):
            _bed(f, 8, 5, 9, True)
            _crystal(f, -11, 1, 11, 11, 2, 2)
        return [(12, 7), (-12, -7), (5, -10), (-5, 10), (9, -5), (-9, 5)], [(13, -6)]
    if name == 'pruned':
        for f in _pair(m):
            _bank(f, -13, -6, 8, 14, 2, TEAL, WHITE)
            for i in range(3):
                _crystal(f, 6+3*i, 1, 8+i, 4+2*i, 1)
        return [(-9, 2, 11), (9, 2, -11), (9, 5), (-9, -5), (8, 13), (-8, -13)], [(13, 6)]
    if name == 'sky_reef':
        _viaduct(m, BLUE)
        for f in _pair(m, (1, 3)):
            _crystal(f, 7, 1, 9, 14, 2, -2)
            _crystal(f, 12, 1, 11, 8, 1)
        _bank(m, -12, -6, -9, -5, 4, BLUE)
        return [(-7, 8, 14), (-9, 4, -7), (7, 8, 14), (6, -11), (13, -5), (-4, 8)], [(13, 11)]
    if name == 'crystal_court':
        for s in SIGNS:
            _bed(m, s*10, -14, 9, True)
            _bed(m, s*10, 5, 9, False)
            m.box(10*s, 13, -14, 10*s, 13, 14, TEAL)
            for z in (-14, 14):
                m.box(s*10, 1, z, s*10, 13, z, WHITE)
        for r in (5, 7):
            _oct(m, 0, 0, 0, r, BLUE)
        return [(6, -11), (-6, 11), (13, 0), (-13, 0), (6, 11), (-6, -11)], [(14, 8)]
    if name == 'buried_seed':
        for f in _pair(m):
            _bowl(m, *_turn(9, 9, f.side), 5, 6, 3, BLUE)
            _crystal(f, 9, -1, 5, 10, 1, -1)
            _bed(f, -11, 6, 7, True)
        return [(9, -3, 10), (-9, -3, -10), (7, -10), (-7, 10), (14, -4), (-14, 4)], [(12, 15)]
    if name == 'glasshouse':
        for f in _pair(m):
            _bank(f, 6, 13, 11, 15, 6, TEAL, WHITE)
            f.box(5, 1, 6, 5, 8, 12, GLASS)
            f.box(5, 9, 6, 5, 9, 15, WHITE)
            _bed(f, -9, 8, 6, False)
        return [(9, 6, 13), (-9, 6, -13), (13, -8), (-13, 8), (3, 12), (-3, -12)], [(6, -12)]
    if name == 'high_light':
        # Parallel galleries look down the open centre. Their back walls are prisms.
        for s in SIGNS:
            _bank(m, s*9, s*13, -8, -6, 8, BLUE, WHITE)
            m.box(s*9, 8, -5, s*13, 8, 8, WHITE)
            m.box(s*9, 8, -5, s*9, 8, 8, BLUE)
            for z in span(9, 16):
                m.box(s*9, 1, z, s*13, 17-z, z, WHITE)
                m.put(s*9, 17-z, z, BLUE)
            for z, n in ((-9, 6), (-5, 9), (6, 10), (10, 7)):
                _crystal(m, 15*s, 1, z, n, 1)
            _crystal(m, 7*s, 18, 0, -9, 2)
        return [(-11, 8, 7), (11, 8, -7), (-11, 8, -7), (11, 8, 7), (0, 12), (0, -12)], [(7, -8)]
    if name == 'germ':
        for f in _pair(m, range(4)):
            _spray(f, 10, 8, 7)
            f.box(8, 0, 5, 8, 0, 14, TEAL)
        _oct(m, 0, 0, 0, 5, BLUE)
        _crystal(m, 0, 18, 0, -10, 3)
        return [(4, 11), (-11, 4), (-4, -11), (11, -4), (0, 8), (0, -8)], [(-12, 12)]
    if name == 'milky_veil':
        for s in SIGNS:
            for u in span(5, 13):
                h = 6-abs(u-9)
                m.box(s*u, 1, s*7, s*u, h, s*7, FROST)
                m.put(s*u, h+1, s*7, WHITE)
            _spray(m, -10*s, 10*s, 12)
        return [(9, 11), (-9, -11), (-6, 6), (6, -5), (14, 4), (-14, -4)], [(5, 13)]
    if name == 'twinning':
        for f in _pair(m):
            _bank(f, 5, 13, 9, 14, 2, TEAL, WHITE)
            _crystal(f, 10, 3, 12, 13, 2, -4)
            _crystal(f, 10, 3, 12, 11, 2, 4)
            _bowl(m, *_turn(-9, 9, f.side), 5, 5, 3, BLUE)
        return [(0, 12), (-9, -3, 9), (9, -3, -9), (13, 5), (-13, -5), (0, -12)], [(6, 2, 12), (-6, 2, -12)]
    if name == 'root_run':
        for f in _pair(m):
            for t in range(5):
                _crystal(f, 6+t*2, 1, 12-t, 5+t*2, 1)
                f.box(6+t*2, 1, 12-t, 7+t*2, 1, 12-t, TEAL)
        return [(11, 5), (-11, -5), (11, 13), (-11, -13), (-8, 6), (8, -6)], [(6, -10)]
    if name == 'mother_lode':
        # A 23-block flower seen from beneath. Six inclined ribs land on two
        # calcite reefs. A low, cold tip hangs over the circular cutting floor.
        for s in SIGNS:
            for z, h in ((-10, 11), (-5, 14), (5, 14), (10, 11)):
                _crystal(m, s*13, 1, z, h, 2, -s*4)
            for z in (-6, 0, 6):
                _crystal(m, 7*s, 18, z, -10+abs(z)//2, 3, 4*s)
            m.box(s*7, 18, -9, s*7, 19, 9, WHITE)
        _crystal(m, 0, 18, 0, -11, 4)
        _oct(m, 0, 0, 0, 8, BLUE, 2)
        _oct(m, 0, 0, 0, 6, WHITE)
        return [(0, -11), (8, -7), (-8, -7), (7, 10), (-7, 10), (0, 12)], [(10, 14), (-10, 14)]
    raise KeyError(name)


# --- Northeast. Listening galleries and the stone tuning instruments. ---

def _pipes(f, start, z, lengths):
    for i, h in enumerate(lengths):
        x = start+2*i
        f.box(x, 1, z, x, h, z, TEAL)
        f.box(x, 1, z-1, x, 2, z, TILE)
        f.put(x, h-1, z, WHITE)
        f.put(x, h, z, COLD)
        f.put(x, 3, z, BLACK)
        if i:
            f.box(x-1, 2, z, x-1, 3, z, BRICK)


def _harp(f, x, z, length, reverse=False):
    for t in span(0, length):
        h = 7 + ((length-t) if reverse else t)
        f.box(x+t, h, z, x+t, h+1, z, WHITE)
        f.put(x+t, 1, z, TEAL)
        if t in (0, length):
            f.box(x+t, 1, z, x+t, h, z, TEAL)
        elif t % 2:
            f.box(x+t, 2, z, x+t, h-1, z, GLASS)
            f.put(x+t, h-1, z, COLD)


def _listen(m, name):
    if name == 'reed_hall':
        for f in _pair(m, range(4)):
            _pipes(f, 5, 13, (5, 7, 10, 14, 11))
            _oct(f, 9, 0, 9, 5, TEAL)
            _fork(f, 9, 7, 6)
        return [], [(6, 10)]
    if name == 'phase':
        for f in _pair(m):
            for i in range(4):
                _fork(f, 9, 5+3*i, 7+2*i, 1+i)
            _bank(f, -12, -5, 10, 15, 4, WHITE)
            _harp(f, -11, 14, 6)
        return [], [(-7, 4, 12)]
    if name == 'shell_ear':
        for s in SIGNS:
            for r in (5, 6, 7):
                z = (r+6)*s
                _disc(m, 0, 12, z, r-1, TEAL, WHITE)
                m.box(0, 12, z, 0, 12, 19*s, RIB)
                for t in SIGNS:
                    m.box(r*t, 1, z, r*t, 12, z, TEAL)
                    m.put((r-1)*t, 12, z, COLD)
        return [], [(-12, 6)]
    if name == 'mallet':
        for f in _pair(m):
            _fork(f, -9, 9, 14, 4)
            f.box(-9, 8, 8, -9, 8, 15, BEAM)
            f.box(-10, 7, 8, -8, 9, 10, WOOD)
            f.box(-9, 9, 14, -9, 15, 14, RIB)
            f.box(-9, 15, 14, -9, 15, 18, TEAL)
            _pipes(f, 6, 10, (3, 4, 6, 8))
        return [], [(7, 13)]
    if name == 'shard_cases':
        for f in _pair(m):
            for x, n in ((6, 5), (9, 8), (12, 10)):
                f.box(x-1, 1, 8, x+1, 1, 12, TEAL)
                _crystal(f, x, 2, 10, n, 1)
                f.box(x-1, 2, 8, x+1, n, 8, GLASS)
            _harp(f, -13, 12, 6, True)
        return [], [(6, 14)]
    if name == 'antiphon':
        for f in _pair(m):
            _fork(f, 8, 6, 13, 3)
            _fork(f, -9, 11, 9, 2)
            _oct(f, 8, 0, 6, 6, WHITE)
        return [(-6, 6), (6, -6), (-13, 9), (13, -9), (9, 11), (-9, -11)], [(-6, 14)]
    if name == 'canticle':
        for f in _pair(m):
            _harp(f, -13, 7, 7)
            _bowl(m, *_turn(9, 10, f.side), 5, 5, 2, WHITE)
        return [(9, -2, 10), (-9, -2, -10), (-10, 11), (10, -11), (-10, 4), (10, -4)], [(13, -13)]
    if name == 'reed_steps':
        for f in _pair(m):
            _bank(f, 6, 12, 9, 13, 3, TEAL)
            _pipes(f, 5, 15, (4, 7, 10, 13, 14))
            _fork(f, -10, 10, 12)
        return [(9, 3, 11), (-9, 3, -11), (-9, 6), (9, -6), (-4, 12), (4, -12)], [(14, 7)]
    if name == 'hush':
        for f in _pair(m):
            _harp(f, 5, 11, 6, True)
            _fork(f, 9, 6, 10)
            _pipes(f, -13, 9, (13, 9, 6))
        return [(-6, 10), (6, -10), (0, 13), (0, -13), (-13, -6), (13, 6)], [(-7, 14)]
    if name == 'false_note':
        for s in SIGNS:
            _pipes(m, s*9-4, -6, (11, 12, 3, 12, 11))
            _harp(m, s*9-3, -13, 6)
            _bowl(m, s*9, 8, 5, 5, 2, TEAL)
        return [(-9, -10), (9, -10), (9, -2, 8), (-9, -2, 8), (-13, 0), (13, 0)], [(7, 14)]
    if name == 'muted':
        for f in _pair(m):
            _pipes(f, -13, 8, (12, 9, 6, 4, 3))
            _bowl(m, *_turn(9, 10, f.side), 5, 5, 2, TEAL, WHITE)
        return [(9, -2, 10), (-9, -2, -10), (-8, 12), (8, -12), (-7, 4), (7, -4)], [(14, 11)]
    if name == 'echo_bridge':
        _viaduct(m, TEAL, True)
        for s in SIGNS:
            _bank(m, s*5, s*11, -10, -6, 3, TEAL)
            _pipes(m, s*9-4, -14, (5, 9, 13, 9, 5))
        return [(-6, 8, 14), (8, 3, -8), (6, 8, 14), (-8, 3, -8), (13, -7), (-13, -7)], [(13, 4)]
    if name == 'standing_wave':
        for f in _pair(m, range(4)):
            _fork(f, 9, 9, 12, 3)
            for i in span(-5, 5):
                z = 7+abs(i)//2
                f.put(i, 0, z, BLUE)
                f.put(i, 0, z+2, TEAL)
                f.put(i, 0, z+4, WHITE)
        _oct(m, 0, 0, 0, 4, TEAL)
        return [(0, 14), (14, 0), (0, -14), (-14, 0), (6, 6), (-6, -6)], [(6, 13)]
    if name == 'strings':
        for f in _pair(m):
            _harp(f, 5, 7, 8)
            _harp(f, -13, 12, 8, True)
            f.box(-12, 10, 12, 8, 10, 12, TEAL)
            f.box(8, 10, 7, 8, 10, 12, TEAL)
        return [(-9, 15), (9, -15), (9, 10), (-9, -10), (12, 4), (-12, -4)], [(6, 13)]
    if name == 'organ':
        for s in SIGNS:
            _pipes(m, s*9-4, 12, (6, 8, 10, 12, 14))
            _pipes(m, s*9-4, 15, (15, 13, 11, 9, 7))
            _bank(m, 6*s, 12*s, -10, -6, 5, WHITE)
            _fork(m, 10*s, 6, 12)
        return [(0, 11), (-9, 5, -8), (9, 5, -8), (-6, 9), (6, 9), (0, -12)], [(13, -12), (-13, -12)]
    if name == 'balcony':
        # Offset balconies give a square corner of safety behind each string bank.
        for f in _pair(m, (0, 1)):
            _bank(f, 5, 12, 11, 15, 5, TEAL)
            _harp(f, 6, -8, 6)
            _fork(f, 9, -12, 9)
        return [(10, 5, 13), (-13, 5, 9), (12, -5), (5, -12), (-12, -5), (-5, -8)], [(13, 6)]
    if name == 'diapason':
        # Four diapasons flank an enormous fifth. Its tines grasp the cornice.
        for f in _pair(m, range(4)):
            _fork(f, 11, 10, 13)
            f.box(9, 13, 10, 9, 13, 16, WHITE)
            f.box(9, 13, 16, 9, 14, 16, TEAL)
        for s in SIGNS:
            m.box(s*7, 9, -7, s*7, 10, 11, TEAL)
            m.box(s*7, 9, -7, s*7, 20, -7, WHITE)
            m.box(s*7, 9, 10, s*7, 19, 11, WHITE)
            m.put(s*7, 9, 9, COLD)
        m.box(-7, 9, -7, 7, 10, -7, WHITE)
        m.box(-1, 9, -15, 1, 10, -7, TEAL)
        m.box(-1, 10, -15, 1, 15, -15, WHITE)
        for r in (4, 7, 10):
            _oct(m, 0, 0, 0, r, TEAL if r == 7 else WHITE)
        return [(0, -12), (6, 11), (-6, 11), (-12, -6), (12, -6), (0, 13)], [(13, -12), (-13, 12)]
    raise KeyError(name)


# --- Southeast. A terraced return shaft, with dry settling pits and spillways. ---

def _rim_walk(m, broken):
    """Climb west, turn twice above the north doors, descend on the east."""
    for s in SIGNS:
        for t in span(0, 7):
            z = 12-t
            m.box(9*s, 1, z, 12*s, t+1, z, BRICK)
            m.box(9*s, t+1, z, 12*s, t+1, z, STONE)
            m.put(9*s, t+1, z, LAMP if t in (0, 7) else MOSS)
        m.box(9*s, 8, -12, 12*s, 8, 4, STONE)
        m.box(9*s, 8, -12, 9*s, 8, 4, MOSS)
        m.box(12*s, 1, -12, 12*s, 7, -11, RIB)
        m.box(12*s, 1, -6, 12*s, 7, -6, RIB)
        inner = 3*s if broken else 0
        m.box(inner, 8, -12, 9*s, 8, -9, STONE)
        m.box(inner, 8, -9, 9*s, 8, -9, MOSS)
        m.put(4*s, 8, -9, LAMP)


def _chute(f, x, z, bottom, height):
    """Inverted dry hopper. The discharge is visible through a narrow cut."""
    for j in range(4):
        r = 1+j
        y = bottom+j
        _oct(f, x, y, z, r, MOSS if j == 3 else TILE, 2)
    for s in SIGNS:
        f.box(x+4*s, bottom+3, z, x+4*s, height, z, RIB)
        f.box(x+4*s, height, z, x+4*s, height, 18, MOSS)
        f.put(x+4*s, bottom+4, z, LAMP)
    f.put(x, bottom, z, 'brown_terracotta')


def _sink(m, name):
    if name == 'winding':
        _rim_walk(m, False)
        for s in SIGNS:
            _bowl(m, 9*s, -9, 5, 5, 3, MOSS, 'brown_terracotta')
            _chute(m, 9*s, 9, 10, 16)
        return [], [(6, 8, -11)]
    if name == 'drains':
        for f in _pair(m, range(4)):
            _bowl(m, *_turn(9, 9, f.side), 5, 6, 3, MOSS, STONE)
            for t in range(3):
                f.box(8+t, -2, 8, 8+t, -2+t, 11, SHALE)
            f.box(8, 1, 15, 10, 7, 15, BLACK)
            f.box(8, 7, 15, 10, 7, 18, MOSS)
            f.put(9, 6, 15, LAMP)
        return [], [(5, -1, 12)]
    if name == 'spillway':
        for f in _pair(m):
            _chute(f, 9, 10, 6, 15)
            _bowl(m, *_turn(9, 10, f.side), 5, 5, 2, MOSS)
            for t in range(9):
                f.box(-12, 1, 5+t, -7, t+1, 5+t, SHALE)
                f.box(-12, t+1, 5+t, -7, t+1, 5+t, TILE)
                f.put(-10, t+1, 5+t, MOSS)
            f.box(-12, 9, 14, -7, 9, 15, TILE)
        return [], [(-9, 9, 14)]
    if name == 'sealed_drain':
        for f in _pair(m, range(4)):
            for r in range(5, 1, -1):
                _oct(f, 10, 5-r, 9, r, TILE if r%2 else MOSS, 2)
            f.box(9, 3, 8, 11, 3, 10, SHALE)
            f.put(10, 3, 9, LAMP)
        return [], [(6, 13)]
    if name == 'gauge':
        for f in _pair(m):
            _bowl(m, *_turn(9, 9, f.side), 5, 6, 3, MOSS)
            f.box(9, -2, 9, 9, 11, 9, WHITE)
            for y in (-1, 2, 5, 8, 11):
                f.box(8, y, 9, 10, y, 9, MOSS)
            _bank(f, -12, -6, 9, 14, 3, MOSS)
        return [], [(-9, 3, 13)]
    if name == 'tailings':
        for f in _pair(m, range(4)):
            _fault(f, 6, 8, 6, 5)
            f.box(6, 1, 7, 11, 1, 7, MOSS)
            f.box(6, 1, 6, 8, 1, 6, STONE)
            f.box(10, 1, 12, 12, 2, 13, SHALE)
        return [(7, 14), (-14, 7), (-7, -14), (14, -7), (4, -9), (-4, 9)], [(13, 5)]
    if name == 'washout':
        for f in _pair(m):
            _bowl(m, *_turn(-9, 9, f.side), 5, 6, 2, MOSS, SHALE)
            _bank(f, 5, 13, 10, 14, 4, MOSS, STONE)
            _chute(f, 9, 10, 10, 16)
        return [(8, 4, 12), (-8, 4, -12), (9, -2, -8), (-9, -2, 8), (12, 4), (-12, -4)], [(14, -10)]
    if name == 'causeway':
        _viaduct(_Side(m, 3), MOSS)
        _viaduct(_Side(m, 1), MOSS, True)
        for s in SIGNS:
            _bowl(m, s*6, -5, 3, 3, 1, MOSS)
        return [(14, 8, -6), (-14, 8, 6), (14, 8, 6), (-14, 8, -6), (-6, -1, -5), (6, -1, -5)], [(6, 14)]
    if name == 'sandbag':
        for f in _pair(m, range(4)):
            _bank(f, 6, 12, 10, 14, 3, MOSS, SHALE)
            f.box(6, 4, 13, 10, 5, 14, BRICK)
            f.box(6, 6, 13, 10, 6, 14, MOSS)
        return [(9, 3, 11), (-11, 3, 9), (-9, 3, -11), (11, 3, -9), (0, -10), (0, 10)], [(13, 6)]
    if name == 'hollow':
        for s in SIGNS:
            _chute(m, s*9, 10, 3, 15)
            _bowl(m, s*9, -10, 5, 6, 3, MOSS)
            m.box(s*6, 1, 7, s*6, 5, 13, BRICK)
        return [(11, 5), (-11, 5), (-9, -3, -10), (9, -3, -10), (-9, 15), (9, 15)], [(14, -6)]
    if name == 'broken_rim':
        _rim_walk(m, True)
        _bowl(m, 0, -11, 6, 5, 3, MOSS)
        return [(-6, 8, -11), (6, 8, -11), (-11, 8, 0), (11, 8, 0), (0, -3, -11), (0, 12)], [(-6, 10)]
    if name == 'four_throats':
        for f in _pair(m, range(4)):
            _bowl(m, *_turn(10, 10, f.side), 5, 5, 3, MOSS)
            _chute(f, 10, 10, 6, 15)
        _oct(m, 0, 0, 0, 7, MOSS)
        return [(10, -3, 10), (-10, -3, 10), (-10, -3, -10), (10, -3, -10), (2, -11), (-2, 11)], [(6, 14)]
    if name == 'breakwater':
        for f in _pair(m):
            _bank(f, 6, 13, 8, 14, 2, MOSS, SHALE)
            f.box(6, 3, 12, 13, 4, 13, BRICK)
            f.box(6, 5, 12, 13, 5, 13, MOSS)
            _bowl(m, *_turn(-9, 8, f.side), 5, 6, 2, MOSS)
        return [(9, 2, 10), (-9, 2, -10), (-9, -2, 8), (9, -2, -8), (3, 11), (-3, -11)], [(13, -13)]
    if name == 'underflow':
        _viaduct(m, MOSS)
        _bowl(m, 0, 11, 7, 6, 3, MOSS)
        for s in SIGNS:
            _chute(_Side(m, 2), s*9, 9, 6, 15)
        return [(3, -3, 11), (-3, -3, 11), (9, -9), (-9, -9), (6, 8, 14), (-6, 8, 14)], [(13, -6)]
    if name == 'stairhead':
        _rim_walk(m, False)
        for s in SIGNS:
            _prop(m, s*7, -6, 11, RIB, MOSS)
            m.box(s*7, 11, -6, s*7, 11, 5, BRICK)
            _prop(m, s*7, 6, 11, RIB, MOSS)
        return [(0, -10), (-10, 8, 0), (10, 8, 0), (-5, 12), (5, 12), (0, 11)], [(-13, -9), (13, -9)]
    if name == 'sump':
        # Entrances on the blind side of the baffles. The settlement beds have
        # opposing long axes and short step-outs to the central promenade.
        for f in _pair(m):
            _bowl(m, *_turn(10, 8, f.side), 5, 6, 2, MOSS, STONE)
            f.box(5, 1, 5, 5, 4, 13, BRICK)
            f.box(5, 5, 5, 5, 5, 13, MOSS)
            _chute(f, -9, 9, 2, 13)
        return [(10, -2, 8), (-10, -2, -8), (13, -5), (-13, 5), (-6, 14), (6, -14)], [(11, 14)]
    if name == 'last_funnel':
        # The shaft narrows to an off-centre discharge. Walk between the two
        # settling beds or cross the high rim and drop in behind its defenders.
        _rim_walk(m, False)
        for t in range(4):
            r = 5+t*2
            _oct(m, 0, 10+t, 1, r, MOSS if not t%2 else BRICK, 3)
        for s in SIGNS:
            _bowl(m, s*12, -10, 3, 5, 1, MOSS)
            m.box(s*10, 13, -8, s*10, 16, -8, RIB)
            m.box(s*10, 13, 8, s*10, 16, 8, RIB)
            _chute(m, s*10, 10, 10, 16)
        _oct(m, 0, 0, 0, 8, MOSS, 2)
        return [(0, 11), (-6, 8, -11), (6, 8, -11), (-11, 0), (11, 0), (0, -9)], [(-6, 12), (6, 12)]
    raise KeyError(name)


# Each combat design occupies just one slot in its line. Rest stops can recur.
_ROOMS = {
    1: (
        ('o', 'two_suns', '双日换乘台'),
        ('s', 'weighbridge', '落斗衡台'), ('x', 'jib', '直角吊臂'),
        ('d', 'hook_yard', '四钩坪'), ('a', 'rope_reel', '双轮夹仓'),
        ('h', 'block_tackle', '复滑车台'), ('h', 'braid', '捻绳高架'), ('h', 'plumb', '四垂尺'),
        ('c', 'rope_shop', '绳盘铺'), ('c', 'empty_cages', '回空矿斗'),
        ('s', 'swing', '甩斗坪'), ('x', 'carriage', '横移天车'), ('d', 'brake', '四缺闸盘'),
        ('a', 'pendulum', '错摆配重'), ('e', 'pawl', '止退棘轮'), ('r', 'split_lift', '断索双桥'),
        ('v', 'dead_sun', '落日大绞盘')),
    2: (
        ('h', 'step_line', '对爬坡'), ('h', 'forked_track', '外八字岔道'), ('h', 'signal_box', '高架瞭台'),
        ('s', 'slipway', '滑车侧坡'), ('x', 'overpass', '越顶复线'),
        ('d', 'radial', '四辙汇口'), ('a', 'buried_train', '半埋车列'),
        ('c', 'sleeper_rack', '旧枕木垛'), ('c', 'blind_buffer', '尽头止车器'),
        ('s', 'shunt', '斜推编组场'), ('x', 'overshoot', '冲出栈线'), ('d', 'island', '沉轨岛台'),
        ('a', 'derailed', '脱辙翻车处'), ('e', 'switchback', '折返坡顶'), ('r', 'splinter', '四向断栈'),
        ('v', 'turntable', '裂辙大转盘')),
    3: (
        ('h', 'stamp_mill', '连杵廊'), ('h', 'white_fault', '白色断层'), ('h', 'sieve', '粗筛坡'),
        ('s', 'hammer_run', '对杵长列'), ('x', 'shear_face', '切坡倒槽'),
        ('d', 'camshaft', '凸轮双轴'), ('a', 'deadfall', '崩裂台背'),
        ('c', 'grit', '碎屑窝'), ('c', 'jaw_spares', '旧齿库'),
        ('s', 'shale_fan', '页岩扇'), ('x', 'scree', '落砾崖'), ('d', 'anvil', '四方砧'),
        ('a', 'crusher_throat', '双槌夹道'), ('a2', 'split_seam', '夹层背巷'),
        ('e', 'flywheel', '偏心飞轮'), ('r', 'fallout', '返料台'), ('v', 'hundred_teeth', '百齿对碾台')),
    4: (
        ('h', 'seed_library', '赛特斯种床'), ('h', 'false_sky', '倒生镜池'), ('h', 'nursery', '移栽露台'),
        ('s', 'pruned', '截短晶林'), ('x', 'sky_reef', '桥下晶礁'),
        ('d', 'crystal_court', '四床内庭'), ('a', 'buried_seed', '深埋晶胚'),
        ('c', 'cuttings', '分枝架'), ('c', 'grafting', '截芽台'),
        ('s', 'new_growth', '初生晶垄'), ('x', 'glasshouse', '透明侧屏'), ('x2', 'high_light', '双脊光廊'),
        ('d', 'germ', '胚心'), ('a', 'milky_veil', '乳白晶幕'), ('e', 'twinning', '双生晶隙'),
        ('r', 'root_run', '外露晶根'), ('v', 'mother_lode', '六瓣倒生母晶')),
    5: (
        ('h', 'reed_hall', '列管听房'), ('h', 'phase', '层叠音叉'), ('h', 'shell_ear', '听矿耳'),
        ('s', 'canticle', '弦底低谷'), ('x', 'reed_steps', '管前层阶'),
        ('d', 'hush', '静音坪'), ('a', 'false_note', '断管后的弦列'),
        ('c', 'mallet', '停槌厅'), ('c', 'shard_cases', '比音匣'),
        ('s', 'antiphon', '对答台'), ('s2', 'muted', '消音谷'), ('x', 'echo_bridge', '回响断桥'),
        ('d', 'standing_wave', '驻波盘'), ('a', 'strings', '弦幕之后'), ('e', 'organ', '石管阵列'),
        ('r', 'balcony', '错位弦台'), ('v', 'diapason', '定音巨叉')),
    6: (
        ('h', 'winding', '回转悬道'), ('h', 'drains', '旧泄砂口'), ('h', 'spillway', '泄砂长坡'),
        ('s', 'washout', '冲塌边坡'), ('x', 'causeway', '砂上复道'),
        ('d', 'sandbag', '四面挡墙'), ('a', 'hollow', '空仓回口'),
        ('c', 'sealed_drain', '封井石'), ('c', 'gauge', '沉降标尺'),
        ('s', 'tailings', '尾砂洲'), ('x', 'broken_rim', '断唇回廊'), ('d', 'four_throats', '四喉沉槽'),
        ('d2', 'breakwater', '两道拦砂堤'), ('a', 'underflow', '桥下暗槽'), ('e', 'stairhead', '回梯顶台'),
        ('r', 'sump', '集砂夹壁'), ('v', 'last_funnel', '归砂天漏')),
}
_BUILDERS = {1: _hoist, 2: _tram, 3: _crusher, 4: _garden, 5: _listen, 6: _sink}
POOLS = {}
LABELS = {}
_ROOM_INFO = {}
ORIENTED = {'hoist_o'}
for _zone, _rows in _ROOMS.items():
    for _code, _name, _label in _rows:
        _key = _PREFIX[_zone] + '_' + _code
        POOLS[_key] = POOLS.get(_key, ()) + (_name,)
        LABELS[_name] = _label
        _ROOM_INFO[_name] = (_zone, _code)


def _supports(points):
    return [(p[0], 0, p[1]) if len(p) == 2 else p for p in points]


def _haul_track(m, zone, code, reserved):
    """与短廊同轨距的埋轨。按实际门位转向，运行时不放置活动铁轨。"""
    turn = zone == 2 and code == 's'
    end = (zone, code) in ((1, 's'), (3, 's'))
    if not (turn or end or zone == 2 and code in 'hcdxr' or (zone, code) == (3, 'c')):
        return

    def plate(x, z):
        pos = (x, 0, z)
        if pos in reserved or pos not in m.blocks or m.blocks[pos][0] == 'air':
            raise ValueError(('haul track', zone, code, pos))
        m.put(*pos, PLATE)

    # 装车口与卸料口只铺南半段。中段绕开控制十字，门内整排留给分区色带。
    for side in (-1, 1):
        for i in range(3, 21):
            if i == 19:
                continue
            if turn:
                plate(side, -i)
                plate(i, side)
            else:
                plate(side, i)
                if not end:
                    plate(side, -i)
        if turn:
            # 北进东出。外轨从控制十字西面绕过，内轨贴住东北角。
            plate(side, -2)
            plate(2, side)
        elif end:
            plate(side, 2)
        else:
            for z in (-2, 2):
                plate(side, z)
            for z in range(-2, 3):
                plate(2 * side, z)
    if turn:
        for x, z in ((-2, -2), (-2, -1), (-2, 0), (-2, 1), (-2, 2),
                     (-1, 2), (0, 2), (1, 2), (2, 2), (2, -2)):
            plate(x, z)


def build(m: Model, name):
    zone, code = _ROOM_INFO[name]
    _shell(m, zone, silhouette(name), code in ('e', 'v'))
    spawns, loot = _BUILDERS[zone](m, name)
    # 导槽和晶架可越过屋面。短柱从原折肋上端接到最高实块，柱下走道不变。
    for side in range(4):
        x, z = _turn(13, 13, side)
        top = next(y for y in range(20, 12, -1) if (x, y, z) in m.blocks)
        m.box(x, 13, z, x, top, z, _STYLE[zone][0])
    posts, cases = _supports(spawns), _supports(loot)
    _haul_track(m, zone, code, set(posts + cases))
    return {'spawns': posts, 'loot': cases}
