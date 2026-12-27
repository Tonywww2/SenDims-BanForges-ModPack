"""深园 · 雨幕隔离院扩建「雨的八种去处」。封闭吊舱、承雨槽和跨舱接管。"""

from math import atan2, hypot, pi

from blocks import Model, span


ZONES = {
    1: '承雨伞庭', 2: '赤泥旋池', 3: '荒原切片库', 4: '断脐病苑',
    5: '逆生林圃', 6: '白鳃风肺', 7: '分光蒸馏所', 8: '晴籽放归港',
}

_ROOT = ('', 'storm', 'silt', 'strata', 'ward', 'root', 'gill', 'prism', 'wing')
ORIENTED = {'watershed'}  # 从旧院进门时，正前方是倾空的承雨伞。


def _rotate(x, z, turns):
    for _ in range(turns % 4):
        x, z = -z, x
    return x, z


def layout(rng):
    """中央以北留出贯通院外的隔离带。西臂收污，东臂供风育苗，低位水线绕南端。"""
    rooms = {}
    edges = []

    def run(zone, height, roles, *corners):
        # 只沿画出的折线开门。+ 表示接上已经铺好的平台，沿用它的标高和房型。
        path = [corners[0]]
        for (x, z), (u, v) in zip(corners, corners[1:]):
            if (x == u) == (z == v):
                raise ValueError(('invalid rain run', (x, z), (u, v)))
            dx, dz = (u > x) - (u < x), (v > z) - (v < z)
            for i in range(1, abs(u-x) + abs(v-z) + 1):
                path.append((x + i*dx, z + i*dz))
        for p, role in zip(path, roles.split(), strict=True):
            if role == '+' and p in rooms:
                continue
            if p in rooms or role == '+':
                raise ValueError(('invalid rain landing', zone, p, role))
            pool = 'watershed' if role == 'hub' else _ROOT[zone] + '_' + role
            mode = 'skirmish' if role == 'rush' else role
            rooms[p] = (*p, height, zone, mode, pool)
        edges.extend(zip(path, path[1:]))

    # 各区都有五场基础战斗。泥水入口、病床走廊和育苗架中抽一至三处增设近战。
    rush = rng.sample((2, 4, 5), rng.choice((1, 2, 2, 3)))

    # 引桥独占分水庭北门，外区只开东西两门。两道雨槽沿中缝下沉，溢流口可随侧廊移到任一边。
    run(1, 0, 'hall cache hub hall hall', (-2, 4), (2, 4))
    run(1, -2, '+ hall skirmish', (-2, 4), (-2, 6))
    run(1, -2, '+ hall crossfire', (2, 4), (2, 6))
    side = rng.choice((-1, 1))
    if rng.randrange(2):
        run(1, -2, '+ rush cache +', (side, 4), (side, 6), (2*side, 6))
    else:
        run(1, -2, '+ rush +', (side, 4), (side, 5), (2*side, 5))
    basin = rng.choice(('+ ambush cache vault hold elite +', '+ ambush vault cache elite hold +'))
    run(1, -4, basin, (-2, 6), (-2, 7), (2, 7), (2, 6))

    # 西侧有两条平行的路。x=-4 是换班廊，x=-6 把病苑、切片台和排泥口串在一起。
    run(2, 0, '+ hall cache', (-2, 4), (-4, 4))
    run(3, 0, '+ hall hall cache hall hall cache', (-4, 4), (-4, -2))
    run(4, 0, '+ hall cache', (-4, -2), (-4, -4))
    benches = rng.choice(('rush hall crossfire cache hall skirmish',
                          'skirmish cache hall hall crossfire rush'))
    run(3, -3, benches, (-6, 3), (-6, -2))
    for z in (rng.choice((-2, -1)), rng.choice((1, 2))):
        run(3, 0, '+ hall +', (-4, z), (-6, z))

    # 岩芯沿横向切台送到外挑的封片库。推车在切台一侧折返，尽端不作过道。
    side = rng.choice((-1, 1))
    tip = rng.choice(((-9, 0), (-8, -side)))
    run(3, -1, '+ hold elite vault', (-6, 0), (-8, 0), tip)
    run(3, -1, '+ ambush +', (-6, side), (-7, side), (-7, 0))

    # 病苑前只接两座栈桥。交接在南端，床列绕空井向北伸长或向西错开。
    run(4, -3, '+ hall skirmish cache +', (-6, -2), (-6, -4), (-4, -4))
    if rng.randrange(2):
        beds = ((-6, -5), (-7, -5), (-7, -7), (-4, -7))
    else:
        beds = ((-6, -8), (-4, -8))
    ward = 'rush' if 4 in rush else 'hall'
    run(4, -4, f'+ hall {ward} crossfire cache vault elite hold hall ambush +',
        (-6, -4), *beds, (-4, -4))

    # 北面的排泥口和东面的雨槽汇入低池。离心鼓可向外伸出一跨，或内收让开西南角。
    run(2, -3, '+ cache', (-4, 4), (-4, 5))
    run(2, -6, '+ skirmish cache ambush hall hall +', (-6, 3), (-6, 6), (-4, 6), (-4, 5))
    drum = rng.choice(((-6, 8), (-5, 7)))
    run(2, -6, '+ elite vault hold crossfire cache +',
        (-6, 6), (-6, 7), drum, (-5, 8), (-4, 8), (-4, 6))
    inlet = 'rush' if 2 in rush else 'hall'
    run(2, -6, f'+ {inlet} +', (-2, 6), (-4, 6))
    outlet = rng.choice(((-4, 9), (-3, 8)))
    run(2, -6, '+ hall hall cache hall', (-4, 8), outlet, (-3, 9), (-1, 9))

    # 南端低位水廊到东南蒸馏所才抬升。低槽在不同的跨间转弯，塔肩另有检修回路。
    run(7, 0, '+ hall hall cache', (2, 4), (4, 4), (4, 5))
    elbow = rng.randint(1, 3)
    run(7, -6, '+ hall cache skirmish hall hall crossfire',
        (-1, 9), (elbow, 9), (elbow, 8), (4, 8))
    run(7, -3, '+ hall rush +', (4, 8), (4, 5))
    run(7, 2, '+ hall cache hall', (4, 5), (6, 5), (6, 4))
    lens = rng.choice(((6, 8), (5, 7)))
    run(7, -2, '+ hold vault elite ambush +', (4, 8), (5, 8), lens, (6, 7), (6, 5))

    # 换班廊在 z=0 转向东，给旧院留出侧庭。净水沿 x=6 入圃，出圃后再升到配平仓。
    run(5, 4, '+ hall cache hall hall cache hall', (4, 4), (4, 0), (6, 0))
    run(5, 6, '+ hall cache', (6, 0), (6, -2))
    nursery = 'rush' if 5 in rush else 'hall'
    run(5, 4, f'+ hall {nursery} cache +', (6, 4), (6, 0))
    bed = rng.choice(((9, 3), (8, 2)))
    canopy = rng.choice(('+ skirmish hall ambush elite vault hold crossfire +',
                         '+ skirmish cache ambush vault elite crossfire hold +'))
    run(5, 4, canopy, (6, 3), (8, 3), bed, (9, 2), (9, 1), (6, 1))

    # 北端风肺向外取风。送风廊可在两道不同的横梁上落位，同时服务苗床与放归港。
    duct = rng.choice(((5, -4), (6, -5)))
    run(6, 8, '+ hall cache hall hall', (6, -2), (6, -4), duct, (5, -5))
    run(6, 8, '+ hall cache skirmish', (5, -5), (3, -5), (3, -6))
    if rng.randrange(2):
        intake = ((2, -6), (2, -8), (5, -8))
        fan = (4, -8)
    else:
        intake = ((1, -6), (1, -7), (4, -7), (4, -6), (5, -6))
        fan = (3, -7)
    run(6, 11, '+ hall hold cache crossfire elite hall ambush rush +', (3, -6), *intake, (5, -5))
    run(6, 11, '+ vault', fan, (fan[0], fan[1]-1))

    # 放归线向东挑出一跨，沿北侧走配平回路，沿南侧走试飞道。
    run(8, 6, '+ hall cache hall', (6, -2), (7, -2), (7, -4))
    edges.append(((6, -4), (7, -4)))  # 风肺与港口之间的检修门。
    scales = rng.choice(((9, -4), (8, -3)))
    run(8, 6, '+ crossfire hold elite cache', (7, -4), (8, -4), scales, (9, -3), (9, -2))
    run(8, 6, '+ skirmish hall ambush +', (7, -2), (7, -1), (9, -1), (9, -2))
    feed = rng.choice(((7, -2), (8, -1)))
    run(8, 6, '+ rush +', feed, (8, -2), (9, -2))
    run(8, 9, '+ vault', (9, -1), (10, -1))

    hub = rooms.pop((0, 4))
    return [hub, *rooms.values()], edges


# 旧院的瓷釉、石芯和双轮槽。深色是隔离侧，亮瓷通干道，黄箍是承重点。
BRICK = 'undergarden:depthrock_tiles'
STONE = 'undergarden:depthrock'
IRON = 'polished_deepslate'
RIB = 'polished_basalt'
TILE = 'polished_andesite'
TAR = 'gray_concrete'
SEAL = 'black_concrete'
WHITE = 'white_concrete'
MILK = 'smooth_stone'
DAMP = 'cyan_terracotta'
CLIP = 'yellow_terracotta'
RUST = 'terracotta'
SCAR = 'red_terracotta'
TEAL = 'cyan_concrete'
PEAT = 'brown_terracotta'
MOSS = 'moss_block'
LEAF = 'green_terracotta'
STEM = 'stripped_warped_stem'
ROT = 'stripped_crimson_stem'
WET = 'cyan_stained_glass'
MIST = 'white_stained_glass'
ICE = 'light_blue_stained_glass'
DUST = 'gray_stained_glass'
SAP = 'lime_stained_glass'
AMBER = 'orange_stained_glass'
LAMP = 'shroomlight'
SIGNS = (-1, 1)
SIDES = ((1, 0), (0, 1), (-1, 0), (0, -1))
_TRIM = ('', TEAL, RUST, CLIP, SCAR, LEAF, WHITE, 'light_blue_concrete', 'orange_terracotta')


class _Side:
    """面向局部南壁。右手半间可随所在面一起转到四角。"""

    def __init__(self, m, turn, cap):
        self.m = m
        self.turn = turn
        self.cap = cap

    def ceiling(self, u, d):
        return self.cap[_rotate(u, d, self.turn)][0]

    def wall(self, u):
        return next(d for d in range(20, 0, -1) if _rotate(u, d, self.turn) in self.cap)

    def hang(self, u, y, d, material=RIB):
        # 吊杆终止于新顶板内侧，短柱不会因 box 自动交换两端而向外穿顶。
        end = self.ceiling(u, d)-1
        if y <= end:
            self.box(u, y, d, u, end, d, material)

    def at(self, u, y, d):
        x, z = _rotate(u, d, self.turn)
        return x, y, z

    def put(self, u, y, d, material):
        self.m.put(*self.at(u, y, d), material)

    def box(self, u, y, d, U, Y, D, material):
        self.m.box(*self.at(u, y, d), *self.at(U, Y, D), material)


def _footprint(k, x, z):
    a, b = sorted((abs(x), abs(z)))
    if a <= 4:
        return b <= 20
    if b > 19:
        return False
    if k == 1:  # 八瓣伞缘，滴水处内收
        return a+b <= 28 and (b <= 18 or 7 <= a <= 9)
    if k == 2:
        return x*x+z*z <= 380
    if k == 3:
        return a+b <= 29 and abs(x) <= 18 and abs(z) <= 17+(abs(x)//3 % 2)*2
    if k == 4:
        return a+b <= 31 and b <= (19 if 6 <= a <= 12 else 17)
    if k == 5:
        return x*x+z*z <= 400 and a+b <= 27
    if k == 6:
        return a+b <= 28 and b <= 17+(a % 3)
    if k == 7:
        return a+b <= 27 and b <= (19 if a <= 9 else 17)
    return a+b <= 30 and abs(z) <= 18 and abs(x) <= (19 if a >= 8 else 17)


# 同一副骨架会在不同用途间复用。每翼前四项分别是两间观察厅和两间补给室。
_FORMS = {
    1: {'pendant': 'eaves', 'gauge': 'plumb',
        'filters': 'sponge', 'channels': 'gutter',
        'cascade': 'flyover spill', 'basins': 'catcher low_tide', 'sluice': 'cloudburst squall',
        'oculus': 'eye', 'corolla': 'parasol', 'watershed': 'hub'},
    2: {'scroll': 'screw', 'weir': 'level',
        'kilns': 'brick', 'needles': 'pipette rake',
        'race': 'wake eddy', 'dam': 'plug ford sluice', 'bowls': 'bowl', 'drum': 'centrifuge'},
    3: {'teeth': 'ruler', 'cleft': 'cut',
        'tablet': 'cure', 'tracks': 'cart',
        'broken': 'teeth split', 'press': 'hammer shelf',
        'scree': 'shale slide', 'outcrop': 'fault archive'},
    4: {'ducts': 'line', 'stair': 'lift',
        'cross': 'triage', 'beds': 'clean',
        'aisles': 'aisle switchback', 'jaws': 'shear curtain seal',
        'offset': 'mirror boxes', 'cord': 'umbilical'},
    5: {'fern': 'frond', 'buds': 'dew',
        'graft': 'graft', 'beds': 'nursery fork', 'vaults': 'canopy tangle',
        'whorl': 'heart shoot', 'shelves': 'bloom', 'gall': 'gall', 'crown': 'mother'},
    6: {'vanes': 'draft', 'pipes': 'reed',
        'fans': 'lint', 'screens': 'screen',
        'intakes': 'jet throat', 'grille': 'blind clamp', 'chevron': 'splitter wingtip loft',
        'lungs': 'lung'},
    7: {'halo': 'arc', 'splitter': 'beam',
        'facets': 'flask', 'stills': 'meter',
        'prisms': 'shard ghost', 'wedge': 'ray glint', 'tower': 'focus',
        'coils': 'still twin', 'lens': 'drop'},
    8: {'sweep': 'sail', 'hammock': 'basket',
        'balance': 'weigh', 'pods': 'husk', 'yoke': 'fork cradle', 'egg': 'nest',
        'rails': 'runner', 'ramp': 'flare loft', 'rudder': 'tail', 'pinions': 'samara'},
}


_SHAPES = {(k, kind): (k, form) for k, forms in _FORMS.items()
           for form, members in forms.items() for kind in members.split()}


def silhouette(name):
    return _SHAPES[_PLANS[name]]


# 剖面依次给出封板标高、面材和明肋。负一至负三层反用同一肋线做承雨槽、
# 托盘或配重，从水面向上看也能沿着受力线读出上面的器形。
def _parasol(f, x, z):
    a, b = sorted((abs(x), abs(z)))
    r = max(b, (5*(a+b)+6)//7)
    spoke = min(a, b-a)
    if f == 'oculus':
        h = 18 if r <= 8 else 15 if r <= 13 else 11
        return h, MIST if r < 5 else WET, MILK if r in (4, 8, 12) else TEAL if a == 0 else None
    if f == 'gauge':
        # 中部高耸的量筒，四把标尺跨过低一层的外檐。
        h = 18 if r <= 6 else 15 if r <= 10 else 12
        rib = MILK if a == 2 else TEAL if r in (6, 10) else None
        return h, ICE if a < 2 or r < 5 else BRICK, rib
    if f == 'filters':
        d = round(hypot(abs(x)-8, abs(z)-8))
        h = 18 if d <= 4 else 15 if d <= 6 else 11
        rib = TEAL if d in (4, 6) else RIB if a == 8 else None
        return h, WET if d <= 3 else DAMP if d <= 6 else BRICK, rib
    if f == 'channels':
        q = abs(abs(x)-9)
        h = 12+max(0, 6-q) - (abs(z) > 13)
        rib = MILK if q == 1 else TEAL if q == 6 else None
        return h, ICE if not q else WET if q <= 3 else BRICK, rib
    if f == 'cascade':
        h = 18 if z < -10 else 16 if z <= 10 else 13
        rib = TEAL if z in (-10, 0, 10) else MILK if abs(x) in (5, 12) else None
        return h, ICE if 5 < abs(x) < 8 else BRICK, rib
    if f == 'sluice':
        q = abs(x-z//3)
        h = 18 if 5 <= q <= 10 else 15 if b <= 14 else 11
        return h, DAMP if q > 10 else WET, MILK if q in (5, 10) else TEAL if not q else None
    if f == 'basins':
        d = max(abs(abs(x)-9), (abs(z)+1)//2)
        h = 13+min(d, 7)*2//3 if d < 9 else 11
        line = min(abs(abs(x)-9), abs(z), abs(2*abs(abs(x)-9)-abs(z)))
        return h, WET if d < 8 else BRICK, MILK if not line else TEAL if d == 8 else None
    if f == 'pendant':
        h = 14+max(0, 5-r//2) - max(0, b-13)//2 + (b > 14 and spoke < 2)
    elif f == 'watershed':
        h = 15+min(3, r//5) - (spoke >= 3)
    else:  # 伞尖低，伞缘翻高。每瓣中线下凹，白骨在高处收住玻璃。
        h = 13+min(5, (r*r)//46) - (spoke >= 3)
    rib = MILK if spoke == 0 else TEAL if r in (5, 16) else None
    if f == 'watershed' and spoke == 1:
        rib = _TRIM[1+2*((x < 0)*2+(z < 0))+(abs(x) < abs(z))]
    return h, ICE if spoke <= 1 else WET if r < 15 else DAMP, rib


def _settler(f, x, z):
    u, v = abs(x), abs(z)
    r = round(hypot(x, z))
    if f == 'scroll':
        # 两道相隔半周的螺旋泥脊，各在近心端跌落一级。
        q = (r+round(atan2(z, x)*10/pi)) % 10
        h = 17-q//2-(r > 13)-(r > 16)
        if hypot(u-8, v-8) <= 2:
            h = 17
        return h, PEAT if q < 6 else BRICK, RUST if q == 0 else IRON if q == 6 else None
    if f == 'weir':
        h = 12 if r < 6 else 16 if r <= 12 else 13 if r <= 16 else 11
        rib = RUST if r in (6, 12, 16) else RIB if min(u, v) == 1 else None
        return h, DUST if r < 6 else STONE, rib
    if f == 'kilns':
        q = abs(u-7)
        h = 12+max(0, 4-q*q//7) - (v > 13)
        if 7 <= u <= 12 and 7 <= v <= 12:
            h = 16
        rib = SCAR if v in (5, 11) and q < 6 else IRON if q == 5 else None
        return h, PEAT if q < 5 else BRICK, rib
    if f == 'needles':
        d = round(hypot(min(u, abs(u-11)), z-8))
        h = (18 if u < 6 else 16) if d <= 4 else 15 if abs(v-7) <= 2 else 11
        rib = RUST if d == 4 else RIB if min(u, abs(u-11)) == 1 else None
        return h, AMBER if d <= 2 else PEAT if d <= 4 else BRICK, rib
    if f == 'race':
        d = abs(z-x//3)
        h = 12+max(0, 5-abs(d-9)) - (r > 14)
        return h, DUST if d < 6 else STONE, RUST if d in (3, 9) else IRON if d == 13 else None
    if f == 'dam':
        q = z+(4 if x < -4 else -4 if x > 4 else 0)
        h = 18 if 0 <= q <= 5 else 15 if -5 <= q < 0 else 11
        return h, STONE if q > 5 else PEAT, RUST if q in (0, 5) else IRON if u == 4 else None
    if f == 'bowls':
        d = round(hypot(u-9, v-10))
        h = 17 if x*z < 0 and d <= 6 else 15 if d <= 6 else 12
        return h, PEAT if d <= 6 else STONE, RUST if d in (3, 6) else None
    # 离心鼓把屋顶拉成高圈，四把切向刮臂从外环插入。
    h = 18 if 7 <= r <= 12 else 16 if r < 15 or min(u, v) <= 2 else 12
    arm = (u if x*z >= 0 else v) in (3, 4)
    return h, DUST if r < 7 else STONE, IRON if arm else RUST if r in (7, 12) else None


def _stratum(f, x, z):
    u, v = abs(x), abs(z)
    if f == 'broken':
        # 两列岩齿咬合，一侧露出错开的短齿根。
        t = x+(4 if z < 0 else 0)
        tooth = abs(t % 10-5)
        h = 12 if tooth > 3 or v > 13 or v < 2 else 18-(t//10+int(z < 0)) % 3
        return h, STONE if h > 12 else TAR, CLIP if h > 12 and v == 2 else IRON if tooth == 3 else None
    if f == 'press':
        # 落锤架下有两块对角的岩样，另一对角只剩横梁。
        q = max(abs(u-8), abs(v-8))
        h = 18 if x*z > 0 and q < 6 else 15 if v <= 3 else 11
        return h, TILE if h == 18 else BRICK, CLIP if h == 18 and q == 5 else IRON if v == 3 else None
    if f == 'tablet':
        d = max(u, v-4, (u+v-1)//2)
        h = 18 if d <= 7 else 15 if d <= 10 else 13
        return h, AMBER if d < 7 else STONE, IRON if d in (7, 10) else CLIP if v == 7 else None
    if f == 'tracks':
        q = abs(u-8)
        load = abs(z-(6 if x > 0 else -6)) <= 6 and q <= 4
        h = 17 if load else 13 if q <= 3 else 11
        if load:
            return h, STONE, CLIP if q == 4 or v in (0, 12) else None
        return h, TILE if q <= 3 else BRICK, IRON if q == 3 else CLIP if q == 1 else None
    if f == 'cleft':
        q = abs(x+z//2)
        h = 11 if q < 3 else max(13, 18-(q-3)//3-2*(x < -z//2))
        return h, AMBER if q < 3 else TILE if q < 6 else BRICK, CLIP if q == 3 else IRON if q == 8 else None
    if f == 'outcrop':
        q = abs(z-(2 if x > 3 else -2))
        h = 12 if q < 4 else 18-min(6, (q-4)//3)
        return h, STONE if q >= 4 else DUST, CLIP if q == 4 else RIB if u in (5, 12) else None
    # 锯齿切口比顺层滑移更陡。高边露出封胶，低边嵌进渊邃石。
    if f == 'teeth':
        j, q = divmod(x+18, 9)
        if v > 6+3*j:
            return 11, BRICK, CLIP if u % 3 == 0 and v < 16 else None
        h = max(11, 13+j-q//3)
    else:
        q = (z+x//2+6) % 13
        h = 16-q//3
    return h, AMBER if q < 2 else STONE if q < 6 else BRICK, IRON if not q else CLIP if q == 2 else None


def _isolation(f, x, z):
    u, v = abs(x), abs(z)
    if f == 'ducts':
        # 两条错头管廊沿输液床列折返，留出中部通长的低槽。
        q = abs(u-9)
        t = z if x > 0 else -z
        h = 17 if q <= 3 and -5 <= t <= 15 else 14 if q <= 4 else 11
        rib = SCAR if q == 0 else WHITE if q == 3 and h == 17 else None
        return h, DUST if q < 3 else TAR, rib
    if f == 'aisles':
        d = max(u, v-7, u+v-10)
        h = 18 if d <= 4 else 15 if d <= 7 else 11
        rib = MILK if d == 7 else SCAR if d == 4 and z > 0 else None
        return h, DUST if d <= 4 else DAMP if d <= 7 else TAR, rib
    if f == 'offset':
        q = max(abs(x-(6 if z > 0 else -6))-3, abs(v-8))
        h = (18 if z > 0 else 16) if q <= 5 else 13
        rib = WHITE if q == 5 else SCAR if q < 5 and v in (5, 11) else None
        return h, DUST if q < 5 else TAR, rib
    if f == 'stair':
        h = 11 if v > 11 else (13, 15, 17, 18)[min(3, (x+20)//10)]
        rib = MILK if v in (4, 11) else SCAR if x in (-10, 0, 10) else None
        return h, DUST if v < 4 else DAMP, rib
    if f == 'cross':
        q, b = sorted((u, v))
        h = 17 if b <= 5 else 15 if q <= 4 else 11
        return h, MIST if q < 4 else BRICK, WHITE if q == 4 else SCAR if q == 0 else None
    if f == 'jaws':
        q = abs(x+z//3)
        h = 17 if 4 <= q <= 9 else 15 if q < 4 else 12
        return h, DUST if q < 4 else TILE, SCAR if q == 4 else IRON if q == 9 else None
    # 床列上方是六只平置短匣。重症舱改为不等高四瓣，红管只通向一瓣。
    if f == 'beds':
        a, b = abs(u-8), min(v, abs(v-11))
        top = 15
    else:
        a, b = abs(u-8), abs(v-8)
        top = (15, 18, 17, 16)[(x < 0)*2+(z < 0)]
        b = max(0, b-2)
    d = max(a-1, b, (a+b-1)//2)
    h = top if d <= 4 else 15 if f == 'cord' and max(u, v) <= 11 else 12
    rib = WHITE if d == 4 else SCAR if (a == 3 and d < 4) else None
    if f == 'cord' and x == 0 and -8 <= z <= 0:
        rib = SCAR
    return h, DUST if d < 4 else TAR, rib


def _glasshouse(f, x, z):
    u, v = abs(x), abs(z)
    if f == 'fern':
        d = u+abs(z+u//2)//2
        h = max(11, 18-d//2)
        vein = (z+u*2//3) % 8
        return h, SAP if d < 12 else WET, STEM if u == 0 or not vein else LEAF if vein == 1 else None
    if f == 'buds':
        d = round(hypot(u-8, v-8))
        h = 12+max(0, 6-d*d//8)
        return h, SAP if d < 5 else WET, STEM if d == 6 else LEAF if d == 3 else None
    if f == 'shelves':
        # 菌盘由低向高攀在一条斜枝上。
        h = 11
        for i in (-10, 0, 10):
            d = round(hypot(x-i, z-i//2))
            if d <= 7:
                h = 16+i//5
                return h, SAP, STEM if d == 7 else LEAF if d == 5 else None
        return h, WET, STEM if abs(z-x//2) <= 1 else None
    if f == 'graft':
        q = abs(u-v)
        h = 12+max(0, 5-q*q//9)
        return h, SAP if q < 5 else BRICK, STEM if q in (0, 6) else LEAF if q == 2 else None
    if f == 'beds':
        q = abs(u-8)
        h = 12+max(0, 5-q*q//9)-(v > 13)
        return h, WET if q > 5 else SAP, STEM if q == 7 or v in (0, 6, 12) else None
    if f == 'vaults':
        q = abs(u-7)+max(0, v-10)
        h = 15+max(0, 3-q*q//18) if v <= 14 else 12
        return h, SAP if q < 7 else WET, STEM if q in (2, 6) or v == 8 else None
    if f == 'whorl':
        d = round(hypot(min(u, v), max(u, v)-9))
        h = 14+max(0, 4-d*d//10) - (max(u, v) > 14)*3
        return h, SAP if d < 7 else TAR, STEM if d == 7 else LEAF if d == 4 else None
    if f == 'gall':
        d = min(round(hypot(x-6, z+4)), round(hypot(x+6, z-5)*1.5))
        h = max(11, 18-d*d//22)
        return h, DUST if d < 8 else WET, ROT if d in (4, 9) else LEAF if d == 12 else None
    d = round(hypot(x, z))
    h = 19-min(7, d*d//68)
    branch = abs(u-v) == max(0, d-9)//2 or min(u, v) == max(0, d-7)//3
    return h, SAP if d <= 12 else WET, STEM if branch else LEAF if d == 12 else None


def _extractor(f, x, z):
    u, v = abs(x), abs(z)
    if f == 'pipes':
        # 风簧高低相间，音管只占背风半幅，管口在斜线上齐头。
        j, q = divmod(x+15, 6)
        lip = z-x//3
        if 0 <= j < 5 and -12 <= lip <= 6 and q < 5:
            h = (13, 16, 18, 17, 14)[j]
            return h, DUST if lip > 2 else TILE, WHITE if q in (0, 4) else TEAL if lip == 6 else None
        return 11, DAMP, IRON if lip == 9 else None
    if f == 'fans':
        d = round(hypot(u-9, z))
        h = 17 if 4 <= d <= 8 else 12
        blade = z if (u-9)*z > 0 else u-9
        rib = WHITE if 0 < abs(blade) <= 2 and d <= 8 else IRON if d in (4, 8) else None
        return h, DUST if d < 8 else DAMP, rib
    if f == 'screens':
        q = max(u, v-3)
        h = 18 if 7 <= q <= 10 and z < 6 else 15 if 7 <= q <= 10 else 11
        return h, DUST if q < 7 else TILE, WHITE if q in (7, 10) else TEAL if q == 4 else None
    if f == 'intakes':
        d = max(abs(u-12), (v+u//2)//2)
        h = 18 if d <= 6 else 15 if d <= 8 else 11
        return h, DUST if d <= 6 else DAMP, WHITE if d in (5, 8) else TEAL if u == 3 else None
    if f == 'grille':
        q = z+(3 if x < 0 else -3)
        if abs(q) <= 6 and u <= 13:
            return 14+u//3, DUST, MILK if u % 4 < 2 else None
        return 15 if v <= 12 else 11, DAMP, WHITE if abs(q) == 7 else None
    if f == 'lungs':
        # 两叶肺囊之间留一条低风道，横向白肋一直包到腹面。
        d = abs(u-9)
        h = max(12, 18-d*d//10-v*v//60, 16 if u <= 4 and v <= 14 else 12)
        return h, WET if d <= 6 else TAR, WHITE if v in (0, 5, 10, 15) else TEAL if not u else None
    if f == 'vanes':
        if u > 13 or v > 13:
            return 11, DAMP, IRON if u == 14 else None
        q = (z+4) % 9
        h = 13+q//2-(u//10 if q > 2 else 0)
    else:
        q = (z-u+4) % 12
        h = 17-q//2
    return h, DUST if q <= 2 else TILE, WHITE if q in (0, 1) else TEAL if q == 5 else None


def _condenser(f, x, z):
    u, v = abs(x), abs(z)
    if f == 'halo':
        d = round(hypot(x, z))
        h = 18 if 7 <= d <= 13 else 14 if d <= 15 else 11
        if x > 0 and v <= 4:
            h = 16 if d < 13 else 12
        return h, ICE if d < 11 else WET, MILK if d in (7, 13) else None
    if f == 'tower':
        d = max(u, v, (u+v)*2//3)
        h = 18 if d <= 5 else 15 if d <= 9 else 11
        return h, MIST if d < 9 else DAMP, WHITE if d == 5 else TEAL if d == 9 else None
    if f == 'splitter':
        q = abs(z-x) if x < 0 else abs(v-x)
        h = max(12, 18-q//2)
        return h, MIST if q < 4 else WET, WHITE if q == 0 else _TRIM[7] if q == 6 else None
    if f == 'facets':
        d = abs(u-8)+abs(v-8)
        h = 12+max(0, 6-d*2//3)
        return h, ICE if d < 8 else DAMP, MILK if d in (3, 8) else None
    if f == 'stills':
        d = min(abs(x-7)+abs(z-7), abs(x+7)+abs(z+7))
        h = 18 if d <= 5 else 15 if d <= 10 else 12
        pane = (AMBER if x+z > 0 else ICE) if d < 10 else BRICK
        return h, pane, WHITE if d in (5, 10) else None
    if f == 'prisms':
        q = abs((x+z+7) % 15-7)
        return 17-q*2//3, ICE if q <= 4 else WET, MILK if q in (0, 5) else None
    if f == 'wedge':
        q = abs(x-6)
        return max(11, 18-q//3-v//6), ICE if q <= 6 else DAMP, MILK if q in (0, 6, 13) else None
    if f == 'coils':
        d = round(hypot(x-9, v-9))
        h = 18 if d <= 5 else 14 if x > 2 else 12
        return h, ICE if z > 0 else DUST, WHITE if d in (3, 6) else TEAL if x == 2 else None
    d = max(u+v, 2*max(u, v)-6)
    h = 19-min(7, d//3)
    return h, MIST if d <= 8 else ICE if d <= 16 else WET, WHITE if d in (8, 16) or u == v else None


def _flight(f, x, z):
    u, v = abs(x), abs(z)
    if f == 'sweep':
        q = abs(z-x//2)
        h = max(11, 18-q//2)
        return h, MIST if q < 6 else DAMP, CLIP if q == 6 else MILK if q == 0 else None
    if f == 'hammock':
        h = 12+min(5, u*u//24) if v < 12 else 11
        return h, WET if u < 9 else TAR, CLIP if v == 11 else RIB if u in (6, 12) else None
    if f == 'balance':
        d = max(abs(u-12), v-4)
        h = 18 if d <= 4 else 14 if 8 <= u <= 14 and v <= 11 else 15 if v <= 3 else 11
        return h, TILE if d <= 4 else BRICK, CLIP if d == 4 else RIB if v == 3 else None
    if f == 'yoke':
        d = abs(u-9+min(5, max(0, z-5)))
        h = 17 if d <= 3 else 14 if d <= 6 else 11
        return h, TILE if d < 3 else BRICK, CLIP if d == 3 else RIB if v == 12 else None
    if f == 'egg':
        d = round(hypot(x*1.4, z+2))
        h = 12+max(0, 6-d*d//24)
        return h, LEAF if d < 9 else DAMP, CLIP if d in (9, 13) else MILK if not u else None
    if f == 'pods':
        d = abs(u-6)*2+v
        h = 12+max(0, 6-d//3)
        return h, MIST if d <= 12 else DAMP, CLIP if d in (7, 14) else None
    if f == 'rails':
        q = abs(u-7)
        h = 13+(z+10)//6 if q <= 3 else 11
        return h, TILE if q <= 3 else BRICK, CLIP if q == 3 else MILK if not q else None
    if f == 'ramp':
        h = 12+(z+18)//6 if 4 <= u <= 13 else 11
        return h, MIST if 4 < u < 13 else TAR, CLIP if u in (4, 13) else MILK if u == 8 else None
    if f == 'rudder':
        q = abs(u-5-(z+15)//5)
        h = 12+max(0, (z+19)//6-q)
        return h, DAMP if q <= 4 else BRICK, CLIP if q == 0 else MILK if q == 3 else None
    # 种核与两片反翘的薄翼分开起拱，翼尖在吊座之外收拢。
    q = abs(z+3-u//3)
    if u <= 4:
        return max(12, 18-(u+v)//2), LEAF, CLIP if u == 4 else None
    h = 13+u*u//60 if q <= 12-u//3 else 11
    return h, MIST if q <= 12-u//3 else TAR, CLIP if q == 12-u//3 else MILK if q == 0 else None


_SECTIONS = {1: _parasol, 2: _settler, 3: _stratum, 4: _isolation,
             5: _glasshouse, 6: _extractor, 7: _condenser, 8: _flight}


def _enamel(k, f, x, z):
    """保留各翼的折面和明肋，瓷釉分区跟着原有器形走。下腹的反肋也用这副面材。"""
    h, plate, rib = _SECTIONS[k](f, x, z)
    a, b = sorted((abs(x), abs(z)))
    if b <= 1:
        return h, plate, rib
    if k == 2:
        # 泥渍留在内胆和高处的窑脊，外鼓改为湿灰钢板。
        if plate == PEAT and b > 6:
            plate = DAMP if h >= 15 else TAR
        # 分置的旋池按各自的圆心留内圈，避免被舱体中心的分色线截成几段。
        inner = b <= 9
        if f == 'bowls':
            inner = hypot(abs(x)-9, abs(z)-10) < 4
        elif f == 'needles':
            inner = True
        if rib in (RUST, SCAR) and not inner:
            rib = MILK if h >= 14 else TILE
    elif k in (3, 8):
        # 切片的标尺、翼轨的端头留黄夹，长直段露出灰白护套。
        if rib == CLIP and a > 1 and b < 15:
            rib = MILK
        if plate == AMBER and b > 7:
            plate = DUST
        if plate == LEAF and b > 4:
            plate = WET
    elif k == 4 and rib == SCAR and f not in ('cross', 'cord'):
        rib = SCAR if a <= 1 else TEAL if b <= 9 else IRON
    elif k == 5:
        # 枝脉夹在瓷肋里，仅在顶芽和移植接口露出树皮、绿玻璃。
        if plate == SAP and h < 16:
            plate = WET
        if rib == STEM:
            rib = MILK if b >= 6 else STEM
        elif rib == LEAF and h < 16:
            rib = DAMP
    elif k == 6:
        if plate == TILE and h < 15:
            plate = DAMP
        if rib == WHITE and b > 8:
            rib = MILK
    elif k == 7:
        if plate == ICE and h < 16:
            plate = WET
        if rib == _TRIM[7]:
            rib = TEAL
    if rib == TEAL and b > 10 and f != 'watershed':
        rib = DAMP
    return h, plate, rib


def _skin(k, u, y, h):
    # 同一窗既是室内雨景，也是对面吊舱看到的立面。纵缝交替露出暗玻璃与实肋。
    if y == 1 or y >= h-1:
        return IRON if y < h else BRICK
    if u in (4, 12):
        return CLIP if y in (3, h-3) else RIB
    # 窗台与窗楣从门厅折向两侧。外层的鳃片、悬根、量尺会遮掉其中一部分。
    if y == 2:
        return DAMP if u < 12 else BRICK
    if y == h-2 and u < 12:
        return MILK
    if k == 1:
        if y == 3:
            return DAMP
        return (WET, DAMP, ICE, DUST, WET)[u % 5] if y >= 2+u*7 % 6 else TAR
    if k == 2:
        if y in (4, 5, h-3):
            return (RUST if y == 4 else DAMP) if u % 6 else IRON
        return WET if 6 <= y <= 8 and u % 4 else TAR if y < 4 else STONE
    if k == 3:
        if (u+y//3) % 5 < 2:
            return CLIP if y == 5 else IRON
        return AMBER if y == 3 else WET if 3 < y < 9 else TILE
    if k == 4:
        if y in (6, 7, 11):
            return WHITE if y % 2 == 0 else DAMP
        if y in (3, 4, 5, 8, 9, 10) and u % 4:
            return DUST if u % 3 else WET
        return TAR if u % 4 else IRON
    if k == 5:
        if u % 5 == 0 or y == h-2-abs(u % 5-2):
            return DAMP
        if y < 3+u % 3:
            return BRICK
        return SAP if y == h-3 or 6 <= u <= 11 and y < h-3 else WET
    if k == 6:
        return (MILK, TILE, DUST, WET, DAMP)[(u+y) % 5]
    if k == 7:
        if (u+y) % 8 == 0 or (u-y) % 8 == 0:
            return MILK
        return (DAMP, WET, ICE, MIST, DUST)[(u//3+y//4) % 5]
    if y == 3+u//2:
        return CLIP if u % 4 else IRON
    if y == 4+u//2:
        return IRON
    return DAMP if y < 4 else MIST if y < 8 else TAR if u % 3 == 0 else TILE


def _floor(k, x, z):
    a, b = sorted((abs(x), abs(z)))
    if a <= 2:
        if a == 2 and b >= 4:
            return CLIP if b in (4, 17) else IRON
        return MILK if b < 15 else TILE
    if a == 3 and b in (6, 13):
        return LAMP
    if a == 3:
        return _TRIM[k] if b % 4 else MILK
    curve = (x*x + z*z)**0.5
    line = (0, int(curve), int(curve)+(x*z < 0), abs(x)*2+z, b,
            a+b, x+z, a+b+abs(a-b)//3, abs(x))[k]
    if line % 7 == 0:
        return _TRIM[k]
    if line % 7 == 1 or b > 15:
        return DAMP if k not in (2, 3, 8) else STONE
    return TILE if (x//4+z//4) % 2 else 'light_gray_concrete'


def _belly(m, k, x, z, edge, h, plate, rib):
    a, b = sorted((abs(x), abs(z)))
    m.put(x, 0, z, _floor(k, x, z))
    if b == 15 and 7 <= a <= 10 and not edge:
        m.put(x, 0, z, WET if k in (1, 2, 4) else ICE)
        return
    # 双槽在门下交给接管。两向主梁在吊耳正下方相交，次梁随屋面折线变深。
    if b == 13:
        m.put(x, -1, z, BRICK)
        m.put(x, -2, z, MILK if a < 10 else IRON)
        if a in (2, 9):
            m.put(x, -2, z, TEAL if a == 2 else SEAL)
    elif a == 2 and b > 13:
        m.box(x, -2, z, x, -1, z, IRON)
        if b != 17:
            m.put(x, -2, z, STEM, axis='x' if abs(x) == b else 'z')
    elif rib:
        depth = 3 if h >= 15 else 2
        m.box(x, -depth, z, x, -1, z, IRON)
        # 从水面能看见瓷壳里面的泥位环和绿色内胆，外圈仍由灰白吊梁承托。
        if k == 5 and 1 < b < 13 and rib in (MILK, DAMP):
            rib = LEAF
        elif b > 1 and rib in (CLIP, SCAR):
            rib = DAMP
        m.put(x, -depth, z, rib)
    elif edge or b <= 3:
        m.put(x, -1, z, IRON)
    elif h >= 16:
        m.put(x, -1, z, SAP if k == 5 and 1 < b < 13 and plate == WET else plate)


def _outrigger(w, k, f):
    # 角舱不借岩壁受力。短臂从原墙最后一列伸出，只在舱外转向。
    wall = w.wall(14)

    def arm(y, block=IRON):
        w.box(14, y, wall, 14, y, 17, block)
        w.box(14, y, 17, 17, y, 17, block)

    if f in ('filters', 'weir', 'stair', 'offset', 'cord', 'buds', 'coils'):
        # 大小罐错层，进水在肩，出水在腹；病舱改用平直的双层密封圈。
        if f in ('weir', 'offset', 'coils') and w.turn % 2:
            return
        lo, hi, glass, hoop = {
            'filters': (-2, 13, WET, DAMP), 'weir': (1, 16, DUST, MILK),
            'stair': (1+2*w.turn, 9+2*w.turn, DUST, MILK),
            'offset': (3, 12, WET, WHITE), 'cord': (1, 13 if w.turn == 2 else 9, DUST, MILK),
            'buds': (-3, 8, SAP, MILK), 'coils': (0, 14, WET, MILK),
        }[f]
        arm(hi)
        if k != 5:
            arm(lo)
        for i in range(-2, 3):
            for j in range(-2, 3):
                q = abs(i)+abs(j)
                if q == 4:
                    continue
                a, d = 17+i, 17+j
                for y in (lo, hi):
                    w.put(a, y, d, IRON if q < 3 else hoop)
                if max(abs(i), abs(j)) == 2:
                    w.box(a, lo+1, d, a, hi-1, d, glass if q == 3 else RIB)
                    for y in (lo+2, hi-2):
                        w.put(a, y, d, hoop)
                    if k == 4:
                        w.put(a, (hi+lo)//2, d, SCAR if q == 2 else DAMP)
        if k == 5:
            w.box(17, hi+1, 17, 17, 13, 17, STEM)
            arm(13, STEM)
        elif k == 2:
            for y in range(lo+1, hi, 3):
                w.put(19, y, 17, CLIP)
    elif f in ('teeth', 'outcrop', 'scree', 'broken'):
        # 露头逐页错落，页尾沿两层夹板伸回吊座。刻度尺只在长边有页签。
        if f == 'teeth' and w.turn % 2:
            return
        for layer in range(3):
            y = 2+layer*4
            arm(y)
            for t in range(5):
                a = 15+t
                d = 15+layer//2+t//3
                w.box(a, y, d, a, y, d+2, STONE)
                w.box(a, y+1, d, a, y+1, d+2, DAMP if layer == 1 else BRICK)
                w.put(a, y+1, d+2, CLIP if not t else AMBER)
    elif f in ('sweep', 'pinions', 'balance', 'ramp', 'yoke', 'rails'):
        # 连续折翼，配重包在翼尖下，顺轨的两片窄翼只在一端展开。
        if f in ('rails', 'ramp', 'yoke') and w.turn % 2:
            return
        up = f in ('sweep', 'pinions', 'ramp')
        for t in range(7):
            a = 14+t
            y = 9+(t if up else -t)//2
            d = max(wall, 17) if not t else 18+t//3
            start = wall if not t else 16
            w.box(a, y-1, start, a, y, d, IRON if t < 2 else DAMP)
            w.box(a, y, start, a, y, d, MILK if up else TILE)
            w.put(a, y, d, CLIP)
            if t >= 4 and not up:
                w.box(a, y-5, 16, a, y-2, 18, IRON)
                w.box(a, y-4, 16, a, y-4, 18, CLIP)
    elif f in ('pendant', 'corolla', 'watershed', 'fern', 'graft', 'crown'):
        # 从斜撑分出的枝杈和伞尖，下缘折返成悬滴。
        y = min(16, w.ceiling(14, wall))
        arm(y, DAMP if k == 5 else IRON)
        for t in range(5):
            a = 15+t
            h = y-t//2 if k == 5 else y+t//2
            for u, d in ((a, 17), (17, a)):
                w.box(u, h-1, d, u, h, d, DAMP if k == 5 else MILK)
                w.box(u, h-4, d, u, h-2, d, SAP if k == 5 else WET)
        w.box(17, 3, 17, 17, y-2, 17, STEM if k == 5 else WET)
        w.put(17, 2, 17, SAP if k == 5 else ICE)


def _drains(out, f, a, h, sign, turn):
    # 先压一道连续槽唇，槽下的水帘在立管旁收窄。
    pipe = {'gauge': 6, 'filters': 8, 'channels': 9, 'cascade': 12,
            'basins': 11, 'pendant': 7}.get(f, 10)
    out(h-1, DAMP, 1+abs(a-pipe)//2)
    out(h, MILK if abs(a-pipe) <= 3 else IRON)
    if f == 'gauge' and 7 <= a <= 12:
        out(1, ICE, 1, h-2)
        for y in range(2, h-1, 2):
            if a <= (11 if y % 4 else 9):
                out(y, MILK)
    elif f in ('channels', 'cascade', 'sluice') and a != pipe:
        y = 4+abs(a-pipe)//2
        out(y, IRON, 3)
        out(y+1, WET, 2)
        out(y+2, MILK, 3)
    elif a == pipe:
        out(-3, DAMP, 1, h+2)
        out(5, TEAL, 1, 3)
        for y in (-2, 4, h-3):
            out(y, CLIP)
    elif abs(a-pipe) <= 2:
        foot = 2*abs(a-pipe)+sign-1
        out(foot, ICE if a < pipe else WET, 1, h-1-foot)
        out(foot-1, DAMP)


def _mud_bands(out, f, a, h, sign, turn):
    if f == 'kilns':
        # 低矮窑口，沉槽和上方的平拱错开半跨。
        y = 9-abs(a-9)//2
        out(y, DAMP, 3)
        out(y+1, MILK, 2)
        out(1, RUST if a in (6, 7, 11, 12) else IRON, 2)
        if a in (5, 9, 13):
            out(-2, BRICK, 2, y+2)
        return
    if f == 'needles':
        q = (a-5) % 4
        foot = -2+(a-5)//4*2
        if q < 3:
            out(foot, RUST, 2)
            out(foot+1, WET if q == 1 else IRON, 2, h-foot-2)
            out(h-1, MILK, 2)
        return
    level = 4+(a-5)//3 if f in ('scroll', 'race') else 4
    bulge = 1+max(0, a-9)//2
    out(level-1, IRON)
    out(level, RUST if 6 <= a <= 11 else TILE, bulge)
    out(h-3, MILK, bulge if f in ('weir', 'drum') else 1)
    if a == 9:
        out(-2, IRON, 1, h+3)
        for y in range(1, h, 3):
            out(y, CLIP if y == 4 else TILE, 2)


def _strata_edges(out, f, a, h, sign, turn):
    if f == 'teeth':
        if a % 3 != 1:
            height = 5+(a-5)//3*2
            out(-2, IRON if a % 3 == 2 else STONE, 2, height+2)
            out(height, CLIP, 2)
            for y in range(2, height, 3):
                out(y, TILE, 2)
        return
    if f in ('tracks', 'press', 'tablet'):
        y = 3 if f == 'tracks' else 5
        out(y-1, IRON, 3)
        out(y+4, IRON, 3)
        if a in (5, 13):
            out(-2, RIB, 2, h+2)
            out(y, CLIP, 2)
        elif 6 <= a <= 12:
            out(y, DUST if f == 'tablet' else STONE, 2, 4)
            out(y+1, AMBER if f == 'tablet' else WET, 2)
            out(y+3, MILK, 2)
        return
    lean = (a-5)//2 if f in ('scree', 'outcrop') else (14-a)//2
    for y in (2+lean, 7+lean):
        out(y-1, IRON, 2)
        out(y, CLIP if a in (5, 14) else AMBER if y < 7 else WET, 3)
    if a == 13:
        out(-2, RIB, 1, h+3)


def _isolation_bays(out, f, a, h, sign, turn):
    # 错开上下两排夹舱，长侧面每组有自己的暗窗、封头和红夹。
    upper = (turn+int(sign > 0)) % 2
    y = 7 if upper and f not in ('beds', 'cross') else 2
    if f in ('beds', 'stair'):
        y += (a >= 10)*3
    if f == 'ducts':
        y = 8 if turn % 2 else 3
        if a in (8, 10):
            out(-3, DAMP, 1, h+3)
            out(y+1, SCAR, 1, 2)
        else:
            out(y, IRON, 2)
            out(y+1, MILK, 2)
        return
    if f == 'aisles' and a in (8, 9, 10):
        out(-2, DAMP if a == 9 else MILK, 1, h+2)
        if a == 9:
            out(y, SCAR, 1, 3)
        return
    if 6 <= a <= 13:
        out(y, MILK, 2)
        out(y+4, MILK, 2)
        out(y+1, SCAR if a in (6, 13) else WET if a in (9, 10) else DUST, 2, 3)
    if a in (6, 13):
        out(-2, IRON, 1, y+2)
        out(y+5, RIB, 1, max(1, h-y-4))


def _hanging_roots(out, f, a, h, sign, turn):
    # 倒长枝肋托住下缘的玻璃芽。两侧枝向中心收拢，再向下分叉。
    heart = 8 if f in ('beds', 'buds') else 11
    q = abs(a-heart)
    if f in ('fern', 'vaults', 'gall'):
        y = 3+abs(a-(5 if sign > 0 else 14))
        wood = ROT if f == 'gall' and turn % 2 else STEM
        out(y, DAMP, 3, 2)
        out(y+2, MILK, 2)
        if a in (6, 10, 14):
            out(y-3, wood, 2, 3)
            out(y-4, SAP, 2)
        return
    y = h-2-q
    out(y, DAMP, 1)
    out(y+1, MILK)
    if q <= 2:
        foot = -3+q*q
        out(foot, LEAF, 1+q)
        out(foot+1, SAP if q <= 1 else WET, 1, y-foot-1)
    if q == 3:
        out(0, RIB, 1, y+1)
        out(1, STEM, 1, 2)


def _vents(out, f, a, h, sign, turn):
    # 百叶在转角处越伸越远。横向抽风、竖管和两列对开的鳃片各有倾向。
    if f in ('fans', 'intakes'):
        for y in range(2, 12):
            q = round(hypot(a-9, y-7))
            if q in (4, 5):
                out(y, WHITE if q == 4 else DAMP, 2)
            elif q <= 1:
                out(y, TEAL, 3)
            elif q < 4 and (a == 9 or y == 7):
                out(y, TILE, 2)
        return
    for y in range(2, h):
        if f == 'vanes':
            gap = (y+a//4) % 4
        elif f == 'screens':
            gap = (a+y//4) % 5
        elif f == 'lungs':
            gap = (a+abs(y-7)//2) % 4
        else:
            gap = (a+(y//3 if f == 'chevron' else 0)) % 4
        if gap < 2:
            lip = WHITE if 5 <= y <= 8 else MILK
            out(y, lip if not gap else DAMP, 1+(a-5)//3 if not gap else 1)
    out(1, DAMP)


def _lens_frames(out, f, a, h, sign, turn):
    if f in ('halo', 'tower'):
        y = 9-(a-9)**2//5
        out(y, MILK, 2, 2)
        out(y-2, ICE, 2, 2)
        if a in (5, 13):
            out(-2, DAMP, 2, y+2)
        return
    if f in ('splitter', 'wedge', 'prisms'):
        y = 2+(a-5 if sign > 0 else 14-a)
        out(y-1, TEAL if a in (8, 9, 10) else DAMP, 3)
        out(y, MILK, 3)
        out(y+1, ICE, 2)
        if a in (6, 12):
            out(-2, TILE, 1, y+1)
        return
    if f in ('facets', 'coils'):
        q = (a-5) % 5
        y = 2+abs(q-2)
        out(y, MILK, 2)
        out(y+1, WET if q in (1, 2, 3) else DAMP, 2, 11-y-abs(q-2))
        out(12-abs(q-2), WHITE, 2)
        return
    q = abs(a-9)
    mid = 6 if f == 'lens' else 7
    out(mid-q, MILK, 2)
    out(mid+q, MILK, 2)
    if q > 1:
        out(mid-q+1, ICE if sign > 0 or f != 'stills' else AMBER, 1, 2*q-1)
    if a == 13:
        out(-3, TEAL, 1, mid-q+3)


def _weights(out, f, a, h, sign, turn):
    # 外伸的静配重在翼梁下方，翘翼有长短两层蒙皮，平衡仓用厚端块。
    t = a-5
    if f in ('pods', 'egg', 'hammock'):
        y = (a-9)**2//4
        if f == 'egg':
            y = 7-y
        out(y-1, IRON, 2)
        out(y, CLIP if a in (5, 9, 13) else MILK, 3)
        out(y+1, WET, 2, 3)
        # 护巢垒上拱的翼盖把门楣引向高槽；悬篮与剥壳台只在低端兜住玻璃。
        if f == 'egg' and 6 <= a <= 12:
            out(y+4, DAMP, 3)
            out(y+5, MILK, 3)
        elif f != 'egg' and 7 <= a <= 11:
            out(y-2, DAMP, 2)
        if a in (5, 13):
            out(y+1, RIB, 1, h-y)
        return
    y = 5+t//2 if f in ('sweep', 'pinions', 'rudder') else 9-t//3
    span_out = 1+t//2 if turn % 2 else 1+t//4
    out(y-1, IRON, span_out)
    out(y, CLIP if a in (6, 7, 12, 13) else MILK, span_out)
    if a >= 11 and (turn % 2 or f == 'balance'):
        foot = -3 if f == 'balance' else -1
        out(foot, IRON, 3, 2)
        out(foot+2, DAMP, 2, 2)
        if a in (11, 14):
            out(foot+4, RIB, 1, y-foot-4)

_FACADES = {1: _drains, 2: _mud_bands, 3: _strata_edges, 4: _isolation_bays,
            5: _hanging_roots, 6: _vents, 7: _lens_frames, 8: _weights}


def _facade(w, k, f, sign):
    # 从这一面的实际外皮向外挑。即便锯齿窗和相邻窗不齐，每一层也都咬入实墙。
    for a in range(5, 15):
        u = sign*a
        d = w.wall(u)
        h = w.ceiling(u, d)

        def out(y, block, reach=1, height=1):
            w.box(u, y, d+1, u, y+height-1, min(20, d+reach), block)

        _FACADES[k](out, f, a, h, sign, w.turn)


# 纵向双槽贯通主屋面，另一对檐口的支槽在吊肩内侧并入。按设备长轴选走向，
# 不沿外轮廓包边。四个方向最终都在相同的位置接管。
_EAST_WEST = {'cascade', 'scroll', 'kilns', 'race', 'dam', 'press', 'outcrop',
              'offset', 'stair', 'jaws', 'fern', 'shelves', 'vanes', 'grille',
              'chevron', 'halo', 'wedge', 'sweep', 'hammock', 'balance', 'pinions'}


def _return_lines(m, f):
    # 两道主管悬在双梁之间，保留楼板下的检修缝。横向的支管在两根横梁处分流。
    east = f in _EAST_WEST
    for s in SIGNS:
        for d in range(-12, 13):
            x, z = (d, 2*s) if east else (2*s, d)
            if abs(d) in (4, 10):
                m.put(x, -2, z, SEAL)
            elif abs(d) <= 3:
                m.put(x, -2, z, DAMP)
            else:
                m.put(x, -2, z, STEM, axis='x' if east else 'z')


def _gutter(w, f, s):
    # 顺着已有的高差封板走，不抬高低檐。突出面材的屋脊照常跨过凹槽。
    along = w.turn in (1, 3) if f in _EAST_WEST else w.turn in (0, 2)
    start = 0 if along else 11
    for a in (11, 12):
        u = s*a
        end = w.wall(u)
        for d in range(start, end+1):
            h = w.ceiling(u, d)
            bed = min(h, w.ceiling(u, d-1), w.ceiling(u, d+1) if d < end else 11)
            w.box(u, bed, d, u, h, d, DAMP if a == 11 else MILK)
        w.box(u, 11, end, u, 11, 20, DAMP if a == 11 else MILK)
    w.box(12*s, 10, w.wall(12*s), 12*s, 10, 20, IRON)
    w.put(12*s, 11, 19, SEAL)
    w.put(12*s, 10, 19, CLIP)
    w.put(11*s, 11, 19, TEAL)


def _collector(w, f, s):
    # 托盘交叉梁从吊耳下的深岩垫片伸出。外侧短箍和封头在无邻舱时也完整。
    _gutter(w, f, s)
    w.box(13*s, -1, 15, 13*s, -1, 20, BRICK)
    w.box(13*s, -2, 15, 13*s, -2, 20, MILK)
    w.put(14*s, -1, 17, SEAL)
    w.put(14*s, -1, 18, CLIP)
    w.put(13*s, -2, 18, SEAL)
    w.put(13*s, -1, 20, IRON)

    # 每面对置一支落水弯管和一只短泄水嘴。折回处让出中段的罐壁、鳃窗和悬根。
    if s == 1:
        d = max(17, w.wall(12)+1)
        w.box(12, 6, d, 12, 9, d, DAMP)
        w.box(13, -1, d, 13, 6, d, RIB)
        w.box(13, 2, d, 13, 4, d, WET)
        w.put(13, 5, d, CLIP)
        w.put(13, 0, d, IRON)
    else:
        w.put(-11, 10, 19, IRON)
        w.put(-11, 9, 19, WET)
        w.put(-11, 8, 19, ICE)
        w.box(-12, -1, 19, -11, -1, 19, IRON)
        w.put(-11, -2, 19, DAMP)


def _transom(w):
    # 五格活门以上的负压观察带。密封边与廊肩对齐，封窗也保留整条横楣。
    w.box(-4, 6, 20, 4, 6, 20, IRON)
    w.box(-4, 7, 20, 4, 8, 20, WET)
    w.box(-4, 9, 20, 4, 9, 20, MILK)
    for s in SIGNS:
        w.box(s*6, 6, w.wall(s*6), s*6, 6, 20, IRON)
        w.box(s*5, 6, 20, s*6, 6, 20, MILK)
        w.put(s*6, 7, 20, TEAL)
        w.box(s*4, 7, 20, s*4, 8, 20, RIB)
        w.put(s*4, 6, 20, MILK)
        w.put(s*3, 7, 20, DAMP)
        w.put(s*3, 8, 20, STEM)
        w.put(s*3, 5, 20, SEAL)
        w.put(s*3, 4, 20, CLIP)
        w.put(s*2, 8, 20, ICE)


def _shell(m, k, f):
    cap = {(x, z): _enamel(k, f, x, z) for x in span(-20, 20) for z in span(-20, 20)
           if _footprint(k, x, z)}
    # 顶灯也留在十格净空以上，低檐就在灯背局部起一格。
    for x in (-6, 6):
        for z in (-6, 6):
            h, plate, rib = cap[x, z]
            cap[x, z] = max(12, h), plate, rib
    for (x, z), (h, plate, rib) in cap.items():
        a, b = sorted((abs(x), abs(z)))
        low = min(cap.get((x+dx, z+dz), (0,))[0] for dx, dz in SIDES)
        _belly(m, k, x, z, not low, h, plate, rib)
        if not low:
            for y in span(1, h-1):
                m.put(x, y, z, _skin(k, a, y, h))
        elif low < h:
            # 高侧从低板同层开始封口，迎岩的边也有连续压条。
            m.box(x, low, z, x, h-1, z, IRON)
            if h-low >= 3:
                m.box(x, low+1, z, x, h-2, z, DUST if k in (4, 6) else DAMP)
        m.put(x, h, z, IRON if rib else BRICK if not low else plate)
        if rib:
            m.put(x, min(19, h+1), z, rib)
        if a == b == 6:
            m.put(x, h-1, z, LAMP)

    _return_lines(m, f)
    for i in range(4):
        w = _Side(m, i, cap)
        for s in SIGNS:
            _facade(w, k, f, s)
        _outrigger(w, k, f)
    for i in range(4):
        w = _Side(m, i, cap)
        # 气密闸完全封口。开门时只需切掉 d=19、20 这两层的五格见方。
        w.box(-3, 1, 19, 3, 6, 20, IRON)
        for s in SIGNS:
            w.box(3*s, 1, 18, 3*s, 7, 20, RIB)
            w.box(3*s, 3, 18, 3*s, 5, 18, _TRIM[k])
            w.put(3*s, 6, 18, CLIP)
            w.box(s, 1, 19, s*2, 5, 19, DAMP)
            w.box(s, 3, 19, s*2, 4, 20, DUST)
            h = w.ceiling(s*6, 16)
            w.box(s*6, 1, 16, s*6, h, 16, RIB)
            w.box(s*6, h, 15, s*6, h, 17, IRON)
            w.put(s*6, h+1, 16, CLIP)
            w.put(s*6, 4, 16, CLIP)
        w.box(-2, 6, 18, 2, 6, 18, MILK)
        w.put(0, 6, 18, LAMP)
        w.box(-2, 7, 18, 2, 7, 19, _TRIM[k])
        _transom(w)
        for s in SIGNS:
            _collector(w, f, s)
        _saddle(w, k)
    return cap


def _saddle(w, k):
    """四角承拉。吊索从 (±13,21,±13) 起由公共接地逻辑向上续。"""
    # 两条底梁交于深岩托片，腹部只向下露三格。斜撑绕过舱壁，内侧保留跑道。
    w.box(11, -2, 11, 14, -1, 14, BRICK)
    w.box(12, -3, 12, 13, -3, 13, STONE)
    w.box(13, -3, 13, 13, -1, 13, IRON)
    for a, b in ((14, 13), (13, 14)):
        w.box(a, -2, b, a, 17, b, RIB)
        for y in (0, 5, 10, 15):
            w.put(a, y, b, DAMP if y else CLIP)
    # 双叉夹住屋面，两条力线从肩部爬向吊耳。
    for t in range(7):
        u = 7+t
        d = 16-t//2
        for a, b in ((u, d), (d, u)):
            h = w.ceiling(a, b)
            y = min(19, max(h+1, 13+t))
            w.box(a, h, b, a, y, b, IRON)
            w.put(a, y, b, _TRIM[k] if t == 3 else RIB)
    w.box(12, 17, 12, 14, 18, 14, IRON)
    w.box(13, 14, 13, 13, 20, 13, RIB)
    for x, z in SIDES:
        w.put(13+x, 19, 13+z, CLIP)
        w.put(13+x, 20, 13+z, IRON)
    w.put(13, 20, 13, BRICK)


# 建筑部件。通行面用整砖，梯道一级一格，防止模板旋转改变台阶朝向。
def _ring(m, x, y, z, radius, block, width=1):
    for i in span(-radius, radius):
        for j in span(-radius, radius):
            if (radius-width+0.5)**2 <= i*i+j*j < (radius+0.5)**2:
                m.put(x+i, y, z+j, block)


def _bench(w, u, d, height=3, width=2, depth=2, colour=MILK, side=False):
    """五格见方射台，正面或内侧有三格宽踏步。"""
    w.box(u-width, 1, d-depth, u+width, height, d+depth, IRON)
    w.box(u-width, height, d-depth, u+width, height, d+depth, colour)
    for y in range(1, height):
        if side:
            a = u-(1 if u > 0 else -1)*(width+height-y)
            w.box(a, 1, d-1, a, y, d+1, TILE)
        else:
            a = d-depth-height+y
            w.box(u-1, 1, a, u+1, y, a, TILE)
    for s in SIGNS:
        w.put(u+s*width, height, d-depth, CLIP)
        w.put(u+s*width, 1, d+depth, DAMP)


def _bridge(w, d=11, colour=MILK, height=6):
    """两端同向登桥，底层穿桥；廊面两侧敞开，可从高处切入内场。"""
    w.box(-12, height, d-2, 12, height, d+2, TILE)
    for t in (-2, 2):
        w.box(-12, height, d+t, 12, height, d+t, colour)
    for s in SIGNS:
        u = s*10
        w.box(u-2, 1, d, u+2, height-1, d+2, IRON)
        w.box(u-1, 1, d, u+1, height-2, d, DAMP)
        w.put(u, height-2, d, LAMP)
        for y in range(1, height):
            a = d-2-height+y
            w.box(u-1, 1, a, u+1, y, a, TILE)
            w.put(u, y, a, colour)
        for a in (6, 12):
            w.hang(s*a, height+1, d+2)
            w.put(s*a, height+1, d+2, CLIP)
        w.put(s*4, height, d, LAMP)


def _pane(w, a, b, d, h, colour, rim=IRON, y=0):
    w.box(a, y+1, d, b, y+h, d, colour)
    for u in (a, b):
        w.box(u, y+1, d, u, y+h, d, rim)
        w.put(u, y+h-1, d, CLIP)
    w.box(a, y+h, d, b, y+h, d, rim)


def _vessel(w, u, d, h, colour, band, r=2, base=0):
    """削角的封装罐；让样品轮廓隔着两层玻璃仍能辨认。"""
    for a in span(-r, r):
        for b in span(-r, r):
            if a*a+b*b > (r+0.4)**2:
                continue
            w.put(u+a, base+1, d+b, IRON)
            w.put(u+a, base+h, d+b, band)
            if a*a+b*b > (r-0.6)**2:
                w.box(u+a, base+2, d+b, u+a, base+h-1, d+b, colour)
                w.put(u+a, base+2, d+b, band)
    w.box(u, base+2, d, u, base+h-1, d, band)
    w.put(u, base+h-1, d, LAMP)
    w.hang(u, base+h+1, d)


def _sample(w, u, d, glass, contents):
    w.box(u-2, 1, d-1, u+2, 1, d+1, IRON)
    w.box(u-2, 2, d, u+2, 2, d+1, MILK)
    for j in (-1, 1):
        w.put(u+j, 3, d, glass)
        w.put(u+j, 2, d, contents)
    w.put(u, 1, d-1, CLIP)


def _points(*points):
    return [(p[0], 0, p[1]) if len(p) == 2 else p for p in points]


class _Pod:
    def __init__(self, m, cap):
        self.m = m
        self.w = [_Side(m, i, cap) for i in range(4)]
        self.spawns = []
        self.loot = []

    def guard(self, *points):
        self.spawns.extend(_points(*points))

    def stash(self, *points):
        # 黄夹脚座嵌在地面，盖上方全空。高处坐标也指支撑面。
        for p in _points(*points):
            self.m.put(*p, CLIP)
            self.loot.append(p)


# 每列对应一类房间。两种射界与两种非战斗厅、补给室分别参与抽签。
_ROLES = ('hall', 'hall', 'cache', 'cache', 'skirmish', 'rush', 'crossfire',
          'crossfire', 'hold', 'ambush', 'elite', 'vault')
_CATALOG = {
    1: ('eaves 滴檐步道', 'plumb 垂雨尺', 'sponge 吸雨芯', 'gutter 接露槽',
        'squall 折线阵雨', 'low_tide 浅滩踏浪', 'flyover 截雨高架', 'catcher 双斗对倾',
        'eye 雨眼', 'spill 错缝溢流', 'cloudburst 撕云闸', 'parasol 倒扣天河'),
    2: ('screw 绞泥螺', 'level 比色沉标', 'brick 泥饼窑', 'pipette 三联取泥器',
        'wake 红尾涡', 'ford 锈脊浅渡', 'sluice 排砂堰', 'rake 扫泥臂',
        'plug 塞流坝', 'eddy 旋泥死角', 'bowl 破瓮双台', 'centrifuge 赤色离心鼓'),
    3: ('ruler 岩芯标尺', 'cut 裂层橱窗', 'cure 树脂封片', 'cart 矿芯推车',
        'teeth 断齿阵', 'shale 崩页', 'shelf 双层切台', 'split 锯缝',
        'fault 地垒', 'slide 交叠岩页', 'hammer 落锤架', 'archive 倾倒的荒原'),
    4: ('line 悬输管廊', 'lift 失速床梯', 'triage 分诊岛', 'clean 未拆封床列',
        'aisle 空床急道', 'switchback 折返推床道', 'boxes 无声观众席', 'shear 解离隔窗',
        'seal 双向负压封口', 'curtain 褶帘背面', 'mirror 倒置重症室', 'umbilical 最后一根脐带'),
    5: ('frond 侧芽坡', 'dew 露珠苗架', 'graft 接穗台', 'nursery 暖孢护床',
        'shoot 根际突围', 'bloom 孢盘连跳', 'canopy 树冠栈道', 'fork 分杈顶',
        'heart 树心年轮', 'tangle 缠根窟', 'gall 黑瘿林门', 'mother 倒生母树'),
    6: ('draft 风向薄片', 'reed 风簧廊', 'lint 絮团回收架', 'screen 备用滤墙',
        'splitter 分风刃', 'jet 侧向喷口', 'wingtip 双悬叶尖', 'loft 越风梁',
        'throat 束风喉', 'blind 盲鳃', 'clamp 咬合风门', 'lung 鲸肺风轮'),
    7: ('arc 弧光游廊', 'beam 折光束', 'flask 凝水瓶阵', 'meter 污清比照台',
        'glint 碎光靶', 'shard 棱脊', 'ray 反射看台', 'still 蒸馏肩台',
        'focus 焦点', 'ghost 重影', 'twin 两相冷凝井', 'drop 第一滴晴水'),
    8: ('sail 悬帆席', 'basket 空种篮', 'weigh 配平仓', 'husk 剥壳台',
        'runner 双橇道', 'flare 离轨跳板', 'loft 投放台', 'tail 尾舵架',
        'nest 护巢垒', 'cradle 摇篮腹下', 'fork 试飞叉', 'samara 展翼的种子'),
}

POOLS = {'watershed': ('rain_divide',)}
LABELS = {'rain_divide': '八雨分水庭'}
_PLANS = {'rain_divide': (1, 'hub')}
for _zone, _entries in _CATALOG.items():
    for _role, _entry in zip(_ROLES, _entries, strict=True):
        _kind, _label = _entry.split()
        _prefix = _ROOT[_zone] + '_'
        _key = _prefix + _role
        _name = _prefix + _kind
        POOLS[_key] = POOLS.get(_key, ()) + (_name,)
        LABELS[_name] = _label
        _PLANS[_name] = (_zone, _kind)


# 一 · 玻璃雨丝接到地面的暗槽。雨一旦绕过伞缘，暴露的就是侧后方。
def _umbrella(w, radius, bottom):
    """八根向外扬起的伞骨，伞面由暗到亮，在最低处收束为一滴。"""
    m = w.m
    for x in span(-radius, radius):
        for z in span(-radius, radius):
            a, b = sorted((abs(x), abs(z)))
            r = max(b, (5*(a+b)+6)//7)
            if r > radius:
                continue
            y = bottom + (r*r*5)//(radius*radius)
            prev = bottom + (max(0, r-1)**2*5)//(radius*radius)
            if a == 0 or a == b:
                m.box(x, prev, z, x, y+1, z, MILK if r < radius else CLIP)
                if r == radius or (a == b and r >= radius-1):
                    w.hang(x, y+2, z)
            elif r % 4 or b % 3:
                m.box(x, prev, z, x, y, z, WET if r < radius-2 else ICE)
    m.disk(0, bottom, 0, 3, TEAL)
    m.disk(0, bottom-1, 0, 2, MIST)
    m.put(0, bottom-1, 0, LAMP)
    m.put(0, bottom-2, 0, ICE)


def _rain(w, a, b, d, top, low=1):
    w.box(a, top, d, b, top, d, IRON)
    for u in (a, b):
        w.hang(u, top+1, d)
    w.box(a, 0, d, b, 0, d, DAMP)
    for u in span(a, b):
        fall = (u*7+d+2*w.turn) % 5
        if fall != 4:
            w.box(u, low+fall, d, u, top-1, d, ICE if fall == 2 else WET)
        w.put(u, top, d, TEAL if u % 3 else MILK)
        if not fall:
            w.put(u, 0, d, LAMP)


def _storm(p, kind):
    m, w = p.m, p.w
    if kind == 'hub':
        _umbrella(w[0], 10, 10)
        _ring(m, 0, 0, 0, 7, TEAL)
        _ring(m, 0, 0, 0, 12, DAMP)
        for i, s in enumerate(w):
            # 四对收水沟，每道以一翼的釉色结束。北面入口直望南面的白伞柄。
            for j, u in enumerate((-9, 9)):
                tile = _TRIM[1+2*i+j]
                s.box(u, 0, 5, u, 0, 15, tile)
                s.box(u-1, 1, 14, u+1, 2, 15, tile)
                s.box(u, 3, 14, u, 15, 14, WET)
                s.put(u, 2, 14, LAMP)
                s.box(u-1, 12, 14, u+1, 12, 14, tile)
        _bridge(w[0], 11, TEAL)
        p.stash((4, 6, 11), (-14, -6))
        return
    if kind == 'eaves':
        for s in w:
            _rain(s, 5, 12, 13, 13)
            s.box(5, 1, 12, 12, 1, 12, MILK)
            s.box(5, 1, 14, 12, 1, 14, TILE)
    elif kind == 'plumb':
        for i, s in enumerate(w):
            _bench(s, 9, 10, i+1, colour=TEAL)
            s.hang(9, i+2, 12, ICE)
            for y in range(i+3, s.ceiling(10, 12), 2):
                s.put(10, y, 12, MILK)
    elif kind == 'sponge':
        for s in (w[1], w[3]):
            for j in range(3):
                _vessel(s, 6+3*j, 9, 6+j*2, WET, MOSS, 1)
            _sample(s, -9, 10, ICE, MOSS)
    elif kind == 'gutter':
        _bridge(w[2], 12, TEAL)
        for s in (w[1], w[3]):
            _rain(s, -6, 6, 12, 14, 9)
            s.box(-6, 8, 12, 6, 8, 12, MILK)
            _sample(s, 8, 9, WET, DAMP)
        p.stash((-4, 6, -12))
        return
    elif kind == 'squall':
        for i, s in enumerate(w):
            _rain(s, 5, 11, 7+i*2, 13)
        p.guard((7, -4), (-6, 4), (3, 11), (-3, -13), (12, 1), (-12, -2))
    elif kind == 'low_tide':
        # 低阶石滩从西南向东北降低，追兵可从两道连续浅滩跟进。
        for s in (w[1], w[3]):
            for j in range(3):
                _bench(s, 6+3*j, 12-3*j, 3-j, 1, 1, TEAL)
        p.guard((-12, 3, 6), (12, 3, -6), (-9, 2, 9), (9, 2, -9), (8, 7), (-7, -8))
    elif kind == 'flyover':
        _bridge(w[0], colour=TEAL)
        _rain(w[2], -12, -5, 9, 14)
        _rain(w[2], 6, 11, 12, 14)
        p.guard((-8, 6, 11), (8, 6, 11), (0, -12), (5, -5), (-9, -6), (0, 8))
    elif kind == 'catcher':
        for s in (w[1], w[3]):
            _bench(s, 9, 10, 4, 3, 2, TEAL, True)
            _rain(s, 6, 12, 13, 14)
            _pane(s, -11, -7, 7, 3, MIST)
        p.guard((-10, 4, 9), (10, 4, -9), (-5, -5), (5, 5), (0, -13), (0, 13))
    elif kind == 'eye':
        _umbrella(w[0], 7, 12)
        for s in w:
            _rain(s, 7, 11, 6, 12)
            _rain(s, 6, 7, 11, 12)
        _ring(m, 0, 0, 0, 7, TEAL)
        p.guard((9, 3), (-9, -3), (3, -9), (-3, 9), (10, 10), (-10, -10))
    elif kind == 'spill':
        for s in (w[0], w[2]):
            _rain(s, -12, -5, 6, 15)
            _rain(s, 5, 9, 10, 14)
            _rain(s, 12, 13, 7, 11)
        p.guard((-8, 10), (8, -10), (-6, -13), (6, 13), (10, 3), (-10, -3))
    elif kind == 'cloudburst':
        _bridge(w[1], 12, TEAL)
        for s in (w[0], w[2]):
            _rain(s, 5, 12, 13, 13)
            _rain(s, -7, -5, 8, 14)
        p.guard((0, -10), (-12, 6, 6), (-12, 6, -6), (9, -5), (5, 5), (0, 12))
        p.stash((-12, 6, 1))
    elif kind == 'parasol':
        _umbrella(w[0], 14, 10)
        for s in w:
            _rain(s, 6, 12, 14, 14)
            s.box(5, 1, 13, 11, 1, 13, MILK)
            s.box(5, 2, 13, 5, 5, 13, IRON)
        _ring(m, 0, 0, 0, 10, TEAL, 2)
        p.guard((0, 10), (-10, -4), (10, -4), (5, -10), (-5, -10), (-7, 8), (7, 8), (0, -13))
        p.stash((-15, -5))
    p.stash({'eaves': (9, 10), 'plumb': (10, 4, -9), 'sponge': (-7, -9),
             'squall': (5, -12), 'flyover': (4, 6, 11), 'eye': (10, -12),
             'parasol': (8, -11)}.get(kind, (15, 5)))


# 二 · 红泥逐圈压实。高堰分段出缺口，玩家可以沿弧追击，也可以切弦截击。
def _berm(w, start, end, d, height):
    for u in span(start, end):
        a = d - (abs(u)-start)//3
        w.box(u, 1, a, u, height, a+1, PEAT)
        w.put(u, height, a, RUST if u % 3 else SCAR)
        w.put(u, 0, a-1, AMBER)
        w.put(u, -1, a-1, RUST)
    w.box(start, 1, d, start, height+1, d+1, IRON)


def _auger(w, u, d, h):
    w.box(u, 1, d, u, h, d, IRON)
    for i in range(h-1):
        dx, dz = SIDES[i % 4]
        w.box(u+dx, i+1, d+dz, u+dx*2, i+2, d+dz*2, RUST if i % 3 else PEAT)
    w.box(u-1, h, d-1, u+1, h, d+1, IRON)
    w.put(u, h-1, d-1, LAMP)


def _silt(p, kind):
    m, w = p.m, p.w
    if kind == 'screw':
        for s in (w[0], w[2]):
            _auger(s, 8, 8, 16)
            _berm(s, 5, 12, 13, 2)
            _sample(s, -10, 7, AMBER, PEAT)
    elif kind == 'level':
        for i, s in enumerate(w):
            _vessel(s, 9, 9, 12, DUST, RUST, 3)
            s.box(8, 3, 6, 10, 4+2*i, 6, AMBER)
            for y in range(3, 12, 2):
                s.put(11, y, 6, MILK)
    elif kind == 'brick':
        for s in w:
            for u in (6, 9, 12):
                h = 2+(u+s.turn) % 4
                s.box(u-1, 1, 10, u, h, 12, PEAT)
                for y in range(1, h+1, 2):
                    s.box(u-1, y, 10, u, y, 12, RUST)
            s.box(5, 7, 9, 12, 8, 13, IRON)
            s.box(8, 8, 11, 9, 15, 12, STONE)
    elif kind == 'pipette':
        for u in (-10, 0, 10):
            bottom = 8 if u == 0 else 4
            m.box(u-1, bottom+1, 7, u+1, 14, 9, DUST)
            w[0].hang(u, bottom, 8, RUST)
            m.put(u, bottom, 8, AMBER)
        for s in (w[1], w[3]):
            _sample(s, -8, 11, DUST, RUST)
            _bench(s, 8, 9, 2, colour=RUST)
        p.stash((-9, 2, 6))
        return
    elif kind == 'wake':
        for s in w:
            _berm(s, 5, 12, 9, 2)
        p.guard((10, 4), (-4, 10), (4, -10), (-10, -4), (8, 13), (-8, -13))
    elif kind == 'ford':
        for s in (w[0], w[2]):
            _berm(s, 5, 12, 12, 1)
            _bench(s, -8, 7, 2, 3, 1, RUST)
        p.guard((8, 2, -7), (-8, 2, 7), (10, 6), (-10, -6), (2, 11), (-2, -11))
    elif kind == 'sluice':
        _bridge(w[2], 11, RUST)
        for s in (w[1], w[3]):
            _berm(s, 5, 11, 12, 3)
        p.guard((7, 6, -11), (-7, 6, -11), (6, 6), (-6, 6), (0, -6), (0, 12))
    elif kind == 'rake':
        for s in (w[0], w[2]):
            _bench(s, 8, 10, 3, 3, 2, RUST)
            for u in range(-12, 0, 2):
                s.box(u, 8+abs(u)//4, 7, u, 13, 7, PEAT)
            s.box(-12, 13, 7, 9, 14, 7, IRON)
            _auger(s, -10, 7, 14)
        p.guard((8, 3, 10), (-8, 3, -10), (-6, 5), (6, -5), (-10, 12), (10, -12))
    elif kind == 'plug':
        for i, s in enumerate(w):
            _berm(s, 5, 8, 6, 2 if i % 2 else 4)
            _berm(s, 8, 12, 13, 2)
        p.guard((2, -8), (-2, 8), (8, 2), (-8, -2), (7, 10), (-7, -10))
    elif kind == 'eddy':
        for s in (w[1], w[3]):
            _berm(s, 5, 12, 10, 5)
            _berm(s, 6, 10, 5, 2)
        p.guard((-13, 7), (13, -7), (7, 6), (-7, -6), (-4, -11), (4, 11))
    elif kind == 'bowl':
        for s in (w[0], w[2]):
            _bench(s, 9, 9, 4, 2, 3, RUST, True)
            _auger(s, -8, 11, 16)
            _berm(s, 6, 11, 14, 2)
        p.guard((-9, 4, -9), (9, 4, 9), (-8, 6), (8, -6), (3, 12), (-3, -12))
        p.stash((-15, -5))
    elif kind == 'centrifuge':
        # 一座逐层扩径的空心旋鼓。低处缺一段红泥，露出回收刮刀和内壁。
        for y, r in enumerate((6, 7, 8, 9, 10, 11, 12, 12, 12), 8):
            band = (IRON, RUST, SCAR, PEAT)[y % 4]
            for x in span(-r, r):
                for z in span(-r, r):
                    if x > 0 and 0 <= z < 5 and y < 15:
                        continue
                    if (r-1.5)**2 <= x*x+z*z < (r+0.5)**2:
                        m.put(x, y, z, CLIP if (x+z-y) % 7 == 0 else band)
        for s in w:
            s.box(0, 15, 12, 0, 16, 16, RIB)
            s.box(0, 9, 6, 0, 14, 6, RUST)
            s.put(0, 8, 6, LAMP)
            _berm(s, 9, 12, 12, 3)
        _ring(m, 0, 0, 0, 8, SCAR)
        p.guard((8, 0), (0, -11), (0, 11), (-7, -7), (-7, 7), (-12, 2), (7, -7), (7, 7))
        p.stash((-15, -5))
    p.stash({'screw': (5, 10), 'level': (-5, 10), 'brick': (8, 8),
             'wake': (11, 11), 'bowl': (-11, 3), 'rake': (5, 3, 10),
             'sluice': (3, 6, -11)}.get(kind, (5, -15)))


# 三 · 把荒原地层封在斜置薄片内。碎断面不齐，底部琥珀色封胶勾出可绕行的一端。
def _slab(w, a, b, d, h, lean=0, base=0):
    for u in span(a, b):
        crest = h-((u-a)*7 % 3)
        for j in range(1, crest+1):
            z = d + lean*(j//4)
            layer = (j+(u-a)//3) % 7
            block = (STONE, BRICK, STONE, DAMP, STONE, RUST, TILE)[layer]
            if j in (1, crest):
                block = IRON if j == 1 else CLIP
            w.put(u, base+j, z, block)
            if j % 4 == 0 and lean:
                w.put(u, base+j-1, z, block)
            if (u in (a, b) or layer == 3) and j > 1:
                w.put(u, base+j, z-1, AMBER if layer == 3 else DUST)


def _strata(p, kind):
    m, w = p.m, p.w
    if kind == 'ruler':
        for s in w:
            for j in range(4):
                s.box(6+2*j, 1, 11, 6+2*j, 5+2*j, 12, STONE)
                for y in range(3, 6+2*j, 2):
                    s.put(6+2*j, y, 10, CLIP if y % 4 == 1 else MILK)
    elif kind == 'cut':
        for s in (w[0], w[2]):
            _slab(s, 5, 13, 10, 13, 1)
            _slab(s, -12, -6, 12, 11, -1)
            _pane(s, 5, 13, 8, 6, DUST)
    elif kind == 'cure':
        for s in (w[1], w[3]):
            _vessel(s, 9, 10, 12, AMBER, STONE, 3)
            _sample(s, -10, 8, AMBER, BRICK)
            _sample(s, -10, 13, DUST, STONE)
    elif kind == 'cart':
        for s in (w[0], w[2]):
            for u in (6, 10):
                s.box(u, 0, -14, u, 0, 14, IRON)
                for d in (5, 11):
                    s.box(u, 1, d, u, 2, d+1, TAR)
                    s.put(u, 1, d, CLIP)
            s.box(5, 3, 5, 11, 3, 12, TILE)
            _slab(s, 5, 11, 10, 5, -1, 3)
            for i in (1, 2):
                s.box(7, 1, 2+i, 9, i, 2+i, MILK)
        p.stash((8, 3, 7))
        return
    elif kind == 'teeth':
        for s in w:
            for u in (5, 11):
                _slab(s, u, u+2, 7 if u == 5 else 10, 7, 1)
        p.guard((-9, -5), (9, 5), (5, -9), (-5, 9), (-12, 2), (12, -2))
    elif kind == 'shale':
        for s in (w[1], w[3]):
            for u in range(4, 13):
                h = 1+(u-4)//3
                s.box(u, 1, 6, u, h, 10, STONE)
                s.box(u, h, 6, u, h, 10, TILE if h % 2 else DAMP)
            _slab(s, 5, 10, 13, 7)
        p.guard((-8, 3, 11), (8, 3, -11), (5, 8), (-5, -8), (0, -12), (0, 12))
    elif kind == 'shelf':
        _bridge(w[3], 11, CLIP)
        _slab(w[1], 5, 11, 7, 10, 1)
        _slab(w[1], -12, -6, 11, 7, -1)
        p.guard((11, 6, 8), (11, 6, -8), (-3, 11), (-7, -5), (-13, 0), (4, 3))
    elif kind == 'split':
        for s in (w[1], w[3]):
            _bench(s, 8, 12, 3, 3, 2, CLIP, True)
            _slab(s, 7, 12, 6, 10, 1)
            _slab(s, -8, -5, 9, 6, -1)
        p.guard((-12, 3, 8), (12, 3, -8), (4, 11), (-4, -11), (-10, -2), (10, 2))
    elif kind == 'fault':
        for s in (w[0], w[2]):
            _bench(s, 8, 7, 2, 3, 2, DAMP)
            _slab(s, -11, -6, 5, 7)
            _slab(s, 5, 10, 13, 8, -1)
        p.guard((8, 2, 7), (-8, 2, -7), (3, -9), (-3, 9), (12, 0), (-12, 0))
    elif kind == 'slide':
        for s in (w[1], w[3]):
            for u, d in ((5, 6), (8, 11), (-10, 8)):
                _slab(s, u, u+4, d, 9, 1)
        p.guard((-11, 5), (11, -5), (-5, -9), (5, 9), (8, 2), (-8, -2))
    elif kind == 'hammer':
        for s in (w[0], w[2]):
            _bench(s, -9, 10, 3, 2, 3, CLIP, True)
            s.box(6, 6, 6, 12, 9, 12, IRON)
            s.box(7, 5, 7, 11, 5, 11, STONE)
            s.box(8, 10, 8, 10, s.ceiling(9, 9)-1, 10, RIB)
            for u in (7, 11):
                s.box(u, 6, 6, u, 8, 12, CLIP)
        p.guard((8, 8), (-8, -8), (-9, 3, 10), (9, 3, -10), (-3, -12), (3, 12))
        p.stash((-15, -5))
    elif kind == 'archive':
        # 两片 25 格长的荒原剖面仿佛被从地表整块切下，地层越过通道在头顶合拢。
        for s in (w[0], w[2]):
            for u in span(-12, 12):
                for y in span(1, 13):
                    d = 14-y//3
                    if abs(u) < 5 and y < 8:
                        continue
                    block = (STONE, BRICK, PEAT, STONE, RUST, DAMP)[(y+u//4) % 6]
                    s.box(u, y, d, u, y, d+1, block)
                    if y == 13:
                        s.put(u, y+1, d, RUST if u < 4 else MOSS)
                    if u in (-12, -5, 5, 12):
                        s.put(u, y, d-1, CLIP if y % 5 == 0 else IRON)
            for u in (-9, 9):
                s.box(u, 10, 6, u, 14, 7, AMBER)
                s.box(u, 14, 6, u, 15, 11, IRON)
                s.put(u, 9, 6, LAMP)
        p.guard((0, -12), (11, 4), (-11, 4), (6, -7), (-6, -7), (0, 13), (13, -5), (-13, -5))
        p.stash((-15, -5))
    p.stash({'ruler': (10, -9), 'cut': (8, 6), 'cure': (-8, -6),
             'shelf': (11, 6, 2), 'fault': (5, 2, 7), 'slide': (-4, 10),
             'hammer': (6, -12), 'archive': (15, 5)}.get(kind, (-5, 15)))


# 四 · 病床本身没有交互。白枕、红夹和断开的供养管在两层之间留下空位。
def _bed(w, u, d, y=0, enclosed=False):
    for x in (-2, 2):
        w.box(u+x, y+1, d-1, u+x, y+1, d+1, TAR)
    w.box(u-2, y+2, d-1, u+2, y+2, d+1, DAMP)
    w.box(u-1, y+2, d, u+2, y+2, d, TEAL)
    w.put(u-2, y+2, d, WHITE)
    w.put(u+2, y+2, d-1, SCAR)
    if enclosed:
        w.box(u-3, y+1, d-2, u+3, y+1, d+2, IRON)
        for s in SIGNS:
            w.box(u-3, y+2, d+s*2, u+3, y+4, d+s*2, DUST)
            w.box(u+s*3, y+2, d-2, u+s*3, y+4, d+2, MIST)
            w.hang(u+s*2, y+5, d)
        w.box(u-3, y+5, d-2, u+3, y+5, d+2, MILK)
        w.put(u, y+4, d, LAMP)


def _line(w, u, d, bottom):
    w.hang(u, bottom, d, DAMP)
    w.box(u, bottom+2, d, u+1, bottom+2, d, MILK)
    w.put(u, bottom, d, SCAR)
    w.put(u+1, bottom+1, d, MIST)


def _ward(p, kind):
    m, w = p.m, p.w
    if kind == 'line':
        for s in (w[0], w[2]):
            for u in (-9, 9):
                s.box(u, 12, -2, u, 13, 14, IRON)
                for d in range(4, 14, 3):
                    _line(s, u, d, 3+(d+u) % 6)
            _bed(s, -9, 8)
    elif kind == 'lift':
        for i, s in enumerate(w):
            _bed(s, 9, 10, 2*i, True)
            s.hang(5, 1, 10, IRON)
            s.hang(13, 1, 10, IRON)
    elif kind == 'triage':
        for s in w:
            _sample(s, 9, 7, MIST, SCAR)
            _pane(s, 6, 12, 10, 5, MIST, MILK)
            s.box(6, 1, 11, 6, 4, 14, DAMP)
    elif kind == 'clean':
        for s in (w[1], w[3]):
            for u in (-8, 8):
                _bed(s, u, 12, 0, True)
                _bed(s, u, 6)
    elif kind == 'aisle':
        for s in (w[0], w[2]):
            for d in (5, 10):
                _bed(s, 7, d)
                _line(s, 10, d, 4)
        p.guard((4, -7), (-4, 7), (12, 7), (-12, -7), (6, 13), (-6, -13))
    elif kind == 'switchback':
        for s in (w[1], w[3]):
            _bed(s, 7, 6)
            _bed(s, -9, 11)
            _pane(s, 7, 12, 11, 4, WET, MILK)
            _line(s, -6, 6, 5)
        p.guard((-9, 5), (9, -5), (6, 10), (-6, -10), (12, 2), (-12, -2))
    elif kind == 'boxes':
        _bridge(w[0], 11, WHITE)
        for u in (-8, 8):
            _bed(w[2], u, 9, 7, True)
            _pane(w[2], u-3, u+3, 9, 3, MIST)
        p.guard((-8, 6, 11), (8, 6, 11), (-8, -13), (8, -13), (-5, -5), (5, -5))
    elif kind == 'shear':
        for s in (w[0], w[2]):
            _pane(s, -12, -6, 6, 6, MIST, WHITE)
            _bench(s, 9, 8, 3, 3, 2, MILK, True)
            _bed(s, 9, 13)
        p.guard((9, 3, 8), (-9, 3, -8), (-9, 10), (9, -10), (-4, -4), (4, 4))
    elif kind == 'seal':
        for i, s in enumerate(w):
            _pane(s, 5, 8, 5, 4, DUST, MILK)
            _bed(s, 8, 12, 6, True)
            s.box(5, 0, 5, 5, 0, 13, SCAR)
        p.guard((0, -8), (0, 8), (8, 0), (-8, 0), (9, -9), (-9, 9))
    elif kind == 'curtain':
        for s in (w[1], w[3]):
            for u in (5, 8, 11):
                d = 6 if u == 8 else 7
                _pane(s, u, u+2, d, 6, WET if u != 8 else DUST, TEAL)
            _bed(s, -9, 8, 0, True)
        p.guard((-11, 8), (11, -8), (4, 6), (-4, -6), (-2, 12), (2, -12))
    elif kind == 'mirror':
        for s in (w[0], w[2]):
            _bed(s, -9, 10, 0, True)
            _bed(s, 9, 10, 7, True)
            _bench(s, 9, 10, 2, 3, 2, WHITE)
            _line(s, 5, 8, 6)
        p.guard((9, 2, 10), (-9, 2, -10), (4, -8), (-4, 8), (10, 3), (-10, -3))
        p.stash((-15, -5))
    elif kind == 'umbilical':
        # 四节离开楼板的负压病舱。一根红管仍接着北床，另外三根断在不同高度。
        for i, s in enumerate(w):
            _bed(s, 9, 11 if i == 2 else 10, 7 if i != 2 else 5, True)
            s.box(0, 13, 10, 9, 14, 10, DAMP)
            s.box(0, 13, 0, 0, 14, 10, IRON)
            _line(s, 5, 10, (7, 9, 4, 8)[i])
            if i == 2:
                s.box(5, 4, 10, 9, 4, 10, SCAR)
                s.box(9, 4, 10, 9, 6, 10, SCAR)
            else:
                s.box(10, 1, 9, 12, 3, 10, DAMP)
                s.put(10, 3, 9, SCAR)
        for y, r in ((10, 4), (11, 5), (12, 4)):
            _ring(m, 0, y, 0, r, WHITE if y != 11 else SCAR, 2)
        for s in w:
            s.box(0, 10, 4, 0, 13, 4, IRON)
            s.put(0, 10, 4, LAMP)
        p.guard((0, -11), (6, 9), (-6, 9), (9, -5), (-9, -5), (0, 12), (-13, 3), (13, 3))
        p.stash((-15, -5))
    p.stash({'line': (-7, 6), 'lift': (9, 6), 'triage': (9, 12), 'clean': (-8, 5),
             'boxes': (3, 6, 11), 'shear': (12, 3, 9), 'umbilical': (4, -12),
             'mirror': (12, 2, 10)}.get(kind, (15, -5)))


# 五 · 反向温室，植物从有温度的顶板向下追光。不放会生长、腐坏的作物。
def _cap(w, u, y, d, r, colour=MOSS):
    for a in span(-r, r):
        for b in span(-r, r):
            if a*a+b*b <= r*r+1:
                w.put(u+a, y, d+b, LEAF if abs(a)+abs(b) >= r else colour)
                if a*a+b*b < r*r//2:
                    w.put(u+a, y+1, d+b, colour)
    w.put(u, y-1, d, LAMP)


def _fungus(w, u, d, h, r=2, sick=False):
    w.box(u, 1, d, u, h, d, ROT if sick else STEM)
    _cap(w, u, h, d, r, SCAR if sick else MOSS)
    for j in SIGNS:
        w.put(u+j, 1, d, PEAT if sick else LEAF)
        w.put(u, 1, d+j, PEAT if sick else LEAF)


def _root_arch(w, u, d, dead=False):
    block = ROT if dead else STEM
    for y in range(1, 17):
        a = u-(y//4 if y < 13 else 3)
        b = d-(max(0, y-7)//3)
        w.box(a, y, b, a+1, y, b+1, block)
        if y in (3, 9, 12):
            w.box(a-1, y, b-1, a, y, b, PEAT if dead else LEAF)
    _cap(w, u-3, 14, d-3, 3, SCAR if dead else MOSS)


def _mother(m, w):
    # 中央树根从舱顶垂下，四根大侧枝贴到吊座，再折向外缘落地。
    for y, r in enumerate((1, 2, 2, 3, 3, 4, 4, 5, 6, 7, 8), 9):
        m.disk(0, y, 0, r, STEM)
        _ring(m, 0, y, 0, r, LEAF if y % 3 else MOSS)
    m.put(0, 8, 0, LAMP)
    for i, s in enumerate(w):
        _root_arch(s, 11, 11, i == 2)
        for t in range(12):
            h = 16-max(0, t-3)//2
            d = 3+t//2
            s.box(t, h, d, t+1, h+1, d+1, ROT if i == 2 else STEM)
            if t in (4, 8):
                _cap(s, t, h+1, d, 3, SCAR if i == 2 else MOSS)
        for u, d, low in ((3, 6, 9), (7, 9, 8), (10, 6, 6)):
            s.hang(u, low, d, LEAF if i != 2 else PEAT)
            s.put(u, low, d, SAP if i != 2 else AMBER)
        s.box(10, 1, 12, 12, 2, 12, PEAT)
        s.box(10, 1, 9, 10, 2, 11, LEAF)


def _root(p, kind):
    m, w = p.m, p.w
    if kind == 'frond':
        for i, s in enumerate(w):
            _bench(s, 9, 8, 2+i % 3, colour=MOSS)
            _fungus(s, 8, 12, 5+i, 3, i == 2)
    elif kind == 'dew':
        for s in (w[0], w[2]):
            for u in (-10, -6, 6, 10):
                s.box(u, 7, 9, u, 17, 9, STEM)
                _cap(s, u, 8, 9, 2)
                s.put(u, 6, 9, ICE)
                _fungus(s, u, 9, 3, 1)
    elif kind == 'graft':
        for s in w:
            _sample(s, 9, 6, SAP, STEM)
            _root_arch(s, 11, 11, s.turn % 2)
    elif kind == 'nursery':
        for s in (w[1], w[3]):
            _bridge(s, 11, LEAF)
            for u in (-10, 10):
                _cap(s, u, 12, 11, 3)
                s.box(u, 12, 11, u, 16, 11, STEM)
        p.stash((-11, 6, 3), (11, 6, -3))
        return
    elif kind == 'shoot':
        for i, s in enumerate(w):
            _fungus(s, 6, 8, 5+i, 2)
            _fungus(s, 11, 6, 3+i, 2, i == 1)
        p.guard((8, 3), (-8, -3), (-3, 8), (3, -8), (7, 12), (-7, -12))
    elif kind == 'bloom':
        for s in (w[0], w[2]):
            # 不规则菌盘阶梯，下层留空，外端以树干承力。
            for i in range(4):
                u, d, h = 6+2*i, 5+2*i, i+1
                _cap(s, u, h-1, d, 2)
                s.box(u-1, h, d-1, u+1, h, d+1, MOSS)
                s.box(u, 0, d, u, h-1, d, STEM)
            # 盘间的斜跳之外，外圈的木质根肋也可直接步行登顶。
            for h in range(1, 5):
                s.box(6+h, h-1, 10, 6+h, h-1, 12, STEM)
                s.box(6+h, h, 10, 6+h, h, 12, LEAF)
        p.guard((12, 4, 11), (-12, 4, -11), (-5, 8), (5, -8), (0, 12), (0, -12))
    elif kind == 'canopy':
        _bridge(w[1], 11, LEAF)
        _root_arch(w[0], 9, 10)
        _root_arch(w[3], 10, 11)
        p.guard((-11, 6, -7), (-11, 6, 7), (4, 7), (4, -7), (13, 0), (-6, 0))
    elif kind == 'fork':
        for s in (w[1], w[3]):
            _bench(s, 8, 9, 4, 2, 3, MOSS, True)
            _root_arch(s, 12, 10)
            _fungus(s, -8, 11, 8, 3)
        p.guard((-9, 4, 8), (9, 4, -8), (-6, -6), (6, 6), (0, 10), (0, -10))
    elif kind == 'heart':
        for r in (5, 8, 11):
            _ring(m, 0, 0, 0, r, LEAF if r == 8 else PEAT)
        for i, s in enumerate(w):
            _fungus(s, 6, 6, 7, 3, i == 2)
            _cap(s, 12, 12, 9, 2)
            s.hang(12, 12, 9, STEM)
        p.guard((-9, 3), (9, -3), (3, 9), (-3, -9), (-10, -10), (10, 10))
    elif kind == 'tangle':
        for s in (w[0], w[2]):
            for u, d in ((7, 7), (12, 9), (-10, 11)):
                _root_arch(s, u, d, u < 0)
        p.guard((7, 12), (-7, -12), (12, -6), (-12, 6), (0, 9), (0, -9))
    elif kind == 'gall':
        for s in (w[1], w[3]):
            _root_arch(s, 9, 8, True)
            _fungus(s, 9, 11, 7, 3, True)
            _bench(s, -8, 10, 3, colour=LEAF)
        p.guard((0, -9), (10, 3, 8), (-10, 3, -8), (5, -5), (-5, 5), (0, 12))
        p.stash((-15, -5))
    elif kind == 'mother':
        _mother(m, w)
        p.guard((0, -10), (8, 4), (-8, 4), (5, -10), (-5, -10), (0, 12), (-12, 1), (12, 1))
        p.stash((-15, -5))
    p.stash({'frond': (-9, 4, -8), 'dew': (-9, -6), 'graft': (6, 9),
             'canopy': (-11, 6, 2), 'heart': (8, -11),
             'mother': (5, 12)}.get(kind, (5, -15)))


# 六 · 斜百叶交替打开和遮断视线。风轮立在墙前，从其下缘可以看见另一侧门。
def _louvre(w, u, d, h, direction=1, base=0):
    for j in range(h):
        a = u + direction*(j//3)
        w.box(a, base+j+1, d, a, base+j+1, d+3, WHITE if j % 3 else TILE)
        if j % 3 == 2:
            w.box(a, base+j+1, d, a+direction, base+j+1, d+3, MILK)
        if not j:
            w.put(u, base+1, d, TEAL)


def _rotor(w, u, y, d, r, reverse):
    # 每个叶尖比根部偏转一个象限的半角，两片风轮互为反向。
    for x in span(-r, r):
        for z in span(-r, r):
            radius = (x*x+z*z)**0.5
            if radius <= 1.5:
                w.box(u+x, y+z, d-2, u+x, y+z, d+1, IRON)
            elif r-1.35 <= radius <= r+0.45:
                w.box(u+x, y+z, d, u+x, y+z, d+1, DAMP)
            elif radius < r-0.6:
                for i in range(4):
                    a, b = _rotate(x, z, i)
                    if a > 0 and -1 <= reverse*b-(a*a)//r <= 0:
                        w.put(u+x, y+z, d, WHITE if i else TEAL)
                        w.put(u+x, y+z, d+1, TILE)
    w.put(u, y, d-2, LAMP)


def _gill(p, kind):
    w = p.w
    if kind == 'draft':
        for s in (w[0], w[2]):
            for u in range(-12, 13, 3):
                _louvre(s, u, 9, 5, -1 if u > 0 else 1, 8)
            s.box(-12, 13, 9, 12, 13, 12, IRON)
            s.box(-12, 8, 9, 12, 8, 9, TEAL)
    elif kind == 'reed':
        for i, s in enumerate(w):
            for j in range(5):
                u = 5+2*j
                h = 4+(j*2+i) % 8
                s.box(u, 1, 11, u, h, 12, MILK)
                s.put(u, h-1, 11, TAR)
                s.put(u, h, 11, TEAL)
    elif kind == 'lint':
        for s in (w[1], w[3]):
            _rotor(s, 9, 7, 12, 4, -1)
            s.box(9, 1, 13, 9, 7, 14, IRON)
            _sample(s, 9, 7, MIST, WHITE)
            _sample(s, -8, 12, DUST, DAMP)
    elif kind == 'screen':
        for s in w:
            _pane(s, 6, 12, 12, 8, MIST)
            for u in range(6, 13, 2):
                s.box(u, 1, 11, u, 6, 11, DAMP)
            s.box(6, 1, 9, 12, 1, 10, TILE)
    elif kind == 'splitter':
        for s in w:
            _louvre(s, 5, 7, 10)
            _louvre(s, 11, 5, 6)
        p.guard((7, 3), (-7, -3), (-3, 7), (3, -7), (9, 12), (-9, -12))
    elif kind == 'jet':
        # 门侧伸入的两组导流片中间是长直跑道。
        for s in (w[1], w[3]):
            for u in (-12, -8, 6, 10):
                _louvre(s, u, 10, 6, -1 if u < 0 else 1)
            s.box(-12, 8, 8, 12, 8, 9, TILE)
            s.box(-12, 8, 9, 12, 8, 12, IRON)
            for u in (-10, 10):
                s.hang(u, 8, 11)
        p.guard((-7, 8), (7, -8), (7, 8), (-7, -8), (0, 13), (0, -13))
    elif kind == 'wingtip':
        for s in (w[0], w[2]):
            _bench(s, 10, 8, 4, 2, 3, WHITE, True)
            for j in range(3):
                _louvre(s, 6+3*j, 12, 7)
            _louvre(s, -8, 6, 10, -1)
        p.guard((10, 4, 8), (-10, 4, -8), (-4, 10), (4, -10), (9, -3), (-9, 3))
    elif kind == 'loft':
        _bridge(w[2], 11, WHITE)
        for u in (-11, -6, 6, 11):
            _louvre(w[0], u, 7, 10, -1 if u > 0 else 1)
        p.guard((-6, 6, -11), (6, 6, -11), (8, 5), (-8, 5), (0, 13), (0, -7))
    elif kind == 'throat':
        for s in (w[0], w[2]):
            for j in range(3):
                _louvre(s, 5+3*j, 5+3*j, 8, -1)
                _louvre(s, -5-3*j, 5+3*j, 8, 1)
        p.guard((0, -9), (0, 9), (9, 0), (-9, 0), (-12, 5), (12, -5))
    elif kind == 'blind':
        for s in (w[1], w[3]):
            for u in (-12, -9, -6, 5, 8, 11):
                _louvre(s, u, 6 if u > 0 else 10, 8)
        p.guard((-12, 7), (12, -7), (-6, -9), (6, 9), (3, -12), (-3, 12))
    elif kind == 'clamp':
        for s in (w[0], w[2]):
            _bench(s, -8, 11, 3, colour=WHITE)
            for u in (6, 9, 12):
                _louvre(s, u, 8, 5, -1)
                _louvre(s, u-1, 8, 6, 1, 7)
            s.box(5, 13, 8, 13, 14, 11, IRON)
        p.guard((0, -11), (8, 3, -11), (-8, 3, 11), (6, 4), (-6, -4), (0, 9))
        p.stash((-15, -5))
    elif kind == 'lung':
        # 两排直径十三格的鳃轮咬住左右舱壁；悬空肋骨从两肺弯向胸骨。
        for s in (w[1], w[3]):
            for j in SIGNS:
                _rotor(s, j*8, 8, 12, 6, j)
                s.box(j*8, 7, 13, j*8, 9, 17, IRON)
            for u in (-9, -5, 0, 5, 9):
                for d in span(0, 11):
                    y = 14-(d*d)//22
                    s.box(u, y, d, u, y+1, d, MILK)
                    if d == 7:
                        s.put(u, y-1, d, LAMP)
        p.m.box(0, 13, -14, 0, 14, 14, TEAL)
        p.guard((0, 10), (-8, -7), (8, -7), (-7, 6), (7, 6), (0, -12), (-9, 0), (9, 0))
        p.stash((-15, -5))
    p.stash({'draft': (-10, 8), 'reed': (9, 9), 'lint': (-9, -10), 'screen': (8, 8),
             'loft': (3, 6, -11), 'clamp': (6, 3, -11),
             'lung': (5, 12)}.get(kind, (15, 5)))


# 七 · 沿光路找缺口。西侧浑浊的馏出物在冷端变蓝，玻璃棱面有不透明收边。
def _facet(w, u, d, size, h, colour, direction=1):
    for j in range(size):
        a = u+j*direction
        z = d+j
        y = h-abs(j-size//2)
        w.box(a, 1, z, a+direction, y, z, colour)
        w.box(a, y, z, a+direction, y, z, MILK)
        w.box(a, 1, z, a+direction, 1, z, DAMP)
        if j in (0, size-1):
            b = a if j == 0 else a+direction
            w.box(b, 1, z, b, y, z, IRON)
            w.put(b, y-1, z, CLIP)


def _coil(w, u, d, colour):
    _vessel(w, u, d, 12, colour, DAMP, 2)
    for j in range(10):
        x, z = SIDES[j % 4]
        X, Z = SIDES[(j+1) % 4]
        w.box(u+3*x, 3+j, d+3*z, u+3*(x+X), 3+j, d+3*(z+Z), MILK)
        w.box(u+3*(x+X), 3+j, d+3*(z+Z), u+3*X, 3+j, d+3*Z, MILK)


def _prism(p, kind):
    m, w = p.m, p.w
    if kind == 'arc':
        for i, s in enumerate(w):
            for u in range(-11, 12):
                y = 14-(u*u)//17
                s.box(u, y, 10, u, y+1, 11, (AMBER, DUST, WET, ICE)[i])
                s.put(u, y+1, 10, MILK)
                if abs(u) in (0, 10):
                    s.hang(u, y+2, 10)
                    s.put(u, y, 10, LAMP)
    elif kind == 'beam':
        for s in (w[1], w[3]):
            _facet(s, 6, 7, 7, 12, ICE)
            _facet(s, -6, 7, 7, 12, AMBER, -1)
            s.box(-10, 8, 8, 10, 8, 8, MIST)
        m.box(-8, 8, -10, 8, 8, -10, ICE)
        m.box(-8, 8, 10, 8, 8, 10, AMBER)
    elif kind == 'flask':
        for s in (w[0], w[2]):
            for j, u in enumerate((6, 10, 14)):
                _vessel(s, u, 8, 6+j*2, (WET, ICE, MIST)[j], TILE, 1)
            _sample(s, -9, 11, ICE, TEAL)
    elif kind == 'meter':
        _coil(w[0], 9, 9, ICE)
        _coil(w[2], 9, 9, AMBER)
        for s in (w[1], w[3]):
            _bench(s, 9, 9, 3, colour=MILK)
            _sample(s, 9, 13, ICE, DAMP)
        p.stash((-9, 3, 9))
        return
    elif kind == 'glint':
        for i, s in enumerate(w):
            _facet(s, 6, 5, 4, 8, MIST if i % 2 else WET)
        p.guard((5, 10), (-5, -10), (10, -5), (-10, 5), (12, 1), (-12, -1))
    elif kind == 'shard':
        for s in (w[0], w[2]):
            _facet(s, 12, 5, 7, 6, ICE, -1)
            _bench(s, -10, 7, 2, 3, 1, MILK)
        p.guard((5, 6), (-5, -6), (10, 2, -7), (-10, 2, 7), (0, 12), (0, -12))
    elif kind == 'ray':
        for s in (w[0], w[2]):
            _facet(s, 5, 7, 6, 10, MIST)
            _bench(s, -9, 10, 4, colour=TEAL)
        p.guard((9, 4, -10), (-9, 4, 10), (11, 5), (-11, -5), (-3, 11), (3, -11))
    elif kind == 'still':
        _bridge(w[1], 11, TEAL)
        for u in (-9, 9):
            _coil(w[3], u, 10, AMBER if u < 0 else ICE)
        p.guard((-11, 6, 7), (-11, 6, -7), (4, 9), (4, -9), (11, 0), (-6, 0))
    elif kind == 'focus':
        for i, s in enumerate(w):
            _facet(s, 5, 8, 4, 9, (AMBER, DUST, WET, ICE)[i], 1)
            s.box(0, 10, 8, 5, 10, 8, MILK)
            s.box(0, 10, 1, 0, 10, 8, ICE)
        _ring(m, 0, 10, 0, 3, TEAL, 2)
        m.box(0, 10, 0, 0, 17, 0, MILK)
        m.put(0, 9, 0, LAMP)
        p.guard((6, 5), (-6, -5), (-5, 6), (5, -6), (0, 12), (0, -12))
    elif kind == 'ghost':
        for s in (w[1], w[3]):
            _facet(s, 5, 5, 6, 8, ICE)
            _facet(s, 5, 10, 5, 7, WET)
            _facet(s, -6, 7, 5, 6, MIST, -1)
        p.guard((-13, 4), (13, -4), (6, 11), (-6, -11), (3, -9), (-3, 9))
    elif kind == 'twin':
        for s in (w[0], w[2]):
            _coil(s, 9, 9, ICE if s.turn else AMBER)
            _bench(s, -9, 10, 3, 3, 2, MILK, True)
        p.guard((-9, 3, 10), (9, 3, -10), (4, 8), (-4, -8), (9, 3), (-9, -3))
        p.stash((-15, -5))
    elif kind == 'drop':
        # 水滴上尖下圆，弧形透镜在下方地板里映出反像，光带由暖转冷。
        for y, r in enumerate((2, 4, 5, 6, 6, 5, 4, 3, 2, 1), 8):
            _ring(m, 0, y, 0, r, ICE if y < 13 else WET, 2)
            for s in w:
                s.put(0, y, r, MIST)
                if y == 11:
                    s.put(1, y, r, LAMP)
        m.disk(0, 8, 0, 2, MIST)
        m.disk(0, 9, 0, 3, ICE)
        m.box(0, 9, 0, 0, 17, 0, WET)
        for i, s in enumerate(w):
            _facet(s, 9, 9, 5, 11, (AMBER, DUST, WET, ICE)[i])
            s.box(9, 11, 9, 9, 13, 9, MILK)
            s.box(0, 13, 9, 9, 13, 9, WET)
            s.box(0, 13, 5, 0, 13, 9, ICE)
        for r in (5, 8, 12):
            _ring(m, 0, 0, 0, r, TEAL if r != 8 else MILK)
        p.guard((0, 11), (-9, -4), (9, -4), (7, 6), (-7, 6), (0, -11), (13, 0), (-13, 0))
        p.stash((-15, -5))
    p.stash({'arc': (8, 8), 'beam': (10, 5), 'flask': (-9, 9),
             'still': (-11, 6, -2), 'twin': (12, 3, -10),
             'drop': (-6, 10)}.get(kind, (-5, 15)))


# 八 · 观察回收的翅果。轨道在侧翼断开，留下起跑、跃上和从下穿过的三条路线。
def _skid(w, u, d, length, colour):
    for x in (u-1, u+1):
        w.box(x, 1, d, x, 1, d+length, IRON)
        w.put(x, 2, d, CLIP)
        w.put(x, 2, d+length, CLIP)
    w.box(u-1, 2, d+1, u+1, 2, d+length-1, colour)
    w.box(u, 3, d+2, u, 3, d+length-2, MOSS)


def _sail(w, u, d, y, size, side):
    for i in range(size):
        a = u+i*side
        h = y+(i*i)//(size*2)
        start = d+i//3
        end = d+size-1-i//2
        w.box(a, h, start, a, h, end, MIST if i % 4 else MILK)
        w.box(a, h-1, start, a, h, start, CLIP)
        if i and i % 3 == 0:
            w.box(a, h-1, start-1, a, h, start-1, DAMP)
        w.put(a, h, end, DAMP)
        if i % 4 == 0:
            w.hang(a, h, start)


def _wing(p, kind):
    m, w = p.m, p.w
    if kind == 'sail':
        for s in w:
            _sail(s, 5, 5, 8, 9, 1)
            _bench(s, 9, 10, 2, 3, 1, CLIP)
    elif kind == 'basket':
        for i, s in enumerate(w):
            y = i+2
            s.box(6, y, 7, 11, y, 11, DAMP)
            for t in (6, 11):
                s.box(t, y+1, 7, t, y+2, 11, MILK)
                for d in (7, 11):
                    s.hang(t, y+2, d)
                    s.put(t, y+2, d, CLIP)
            s.box(6, y+1, 11, 11, y+2, 11, MIST)
    elif kind == 'weigh':
        for s in (w[1], w[3]):
            s.box(-10, 12, 9, 10, 13, 10, IRON)
            s.box(0, 13, 9, 0, 16, 10, RIB)
            for u in (-9, 9):
                h = 3 if u == 9 else 6
                s.box(u-2, h, 7, u+2, h, 12, CLIP)
                s.box(u, h+1, 9, u, 12, 9, RIB)
                if u == 9:
                    s.box(u-1, h+1, 8, u+1, h+2, 11, PEAT)
    elif kind == 'husk':
        for s in w:
            _skid(s, 7, 5, 7, LEAF)
            _sample(s, 12, 9, SAP, MOSS)
    elif kind == 'runner':
        for s in (w[0], w[2]):
            _skid(s, 6, 5, 8, LEAF)
            _skid(s, -11, 6, 6, CLIP)
        p.guard((-6, 8), (6, -8), (11, 8), (-11, -8), (3, 13), (-3, -13))
    elif kind == 'flare':
        for s in (w[1], w[3]):
            for d in range(4, 14):
                h = min(4, (d-4)//2+1)
                s.box(6, 1, d, 11, h, d, TILE)
                s.box(6, h, d, 6, h, d, CLIP)
                s.box(11, h, d, 11, h, d, CLIP)
            _sail(s, 5, 5, 10, 8, 1)
        p.guard((-12, 4, 8), (12, 4, -8), (-6, -6), (6, 6), (-11, 0), (11, 0))
    elif kind == 'loft':
        _bridge(w[0], 11, CLIP)
        for u in (-10, 10):
            _skid(w[2], u, 5, 7, LEAF)
            _sail(w[0], 5 if u > 0 else -5, 6, 11, 8, 1 if u > 0 else -1)
        p.guard((-8, 6, 11), (8, 6, 11), (-6, -8), (6, -8), (-12, -2), (12, -2))
    elif kind == 'tail':
        for s in (w[1], w[3]):
            _bench(s, -10, 9, 4, 2, 3, CLIP, True)
            _sail(s, 4, 5, 7, 9, 1)
            _skid(s, 7, 6, 6, CLIP)
        p.guard((-9, 4, -10), (9, 4, 10), (-11, 4), (11, -4), (0, -12), (0, 12))
    elif kind == 'nest':
        for s in w:
            _skid(s, 6, 5, 5, LEAF)
            _sail(s, 5, 6, 8, 8, 1)
        _ring(m, 0, 0, 0, 6, CLIP)
        p.guard((0, 9), (0, -9), (9, 0), (-9, 0), (-11, -11), (11, 11))
    elif kind == 'cradle':
        for s in (w[1], w[3]):
            s.box(-12, 6, 7, 12, 6, 11, DAMP)
            s.box(-12, 7, 7, 12, 7, 7, CLIP)
            for u in (-10, -5, 5, 10):
                s.box(u, 1, 7, u, 14, 7, IRON)
                s.box(u-1, 7, 8, u+1, 8, 10, MOSS)
        p.guard((-11, 7), (11, -7), (-11, -7), (11, 7), (0, 12), (0, -12))
    elif kind == 'fork':
        _bridge(w[1], 12, CLIP)
        for u in (-8, 8):
            _bench(w[3], u, 10, 3, 2, 3, LEAF)
            _sail(w[3], u, 6, 10, 7, -1 if u < 0 else 1)
        p.guard((10, 3, 8), (-12, 6, 7), (-12, 6, -7), (10, 3, -8), (0, 12), (0, -12))
        p.stash((-12, 6, 0))
    elif kind == 'samara':
        # 一对不对称的膜翅夹着种核。远端卷起，翼根露出下面的发射双轨。
        for s in SIGNS:
            for i in range(2, 17):
                y = 9+(i-2)**2//43
                start = -4+i//3
                end = 4+i//2-max(0, i-11)*2
                for d in span(start, end):
                    h = y+(d-start)//5
                    colour = (CLIP if d in (start, end) else
                              MILK if (i+2*d) % 5 == 0 else MIST if s < 0 else SAP)
                    m.box(s*i, h-1, d, s*i, h, d, colour)
                m.put(s*i, y-1, start, LEAF)
                if i in (5, 12, 16):
                    w[0].hang(s*i, y, start)
            m.box(s*3, 8, -13, s*3, 8, 13, IRON)
            m.box(s*3, 9, -12, s*3, 9, 12, CLIP)
            for d in (-13, 13):
                w[0].hang(s*3, 7, d)
                m.put(s*3, 7, d, LAMP)
        for z, r in enumerate((1, 2, 3, 3, 3, 2, 2, 1), -4):
            for x in span(-r, r):
                h = 1+(r-abs(x))//2
                m.box(x, 10-h, z, x, 10+h, z, LEAF if x else MOSS)
                if abs(x) == r:
                    m.put(x, 10, z, CLIP)
        for s in w:
            _skid(s, 11, 9, 5, LEAF)
        p.guard((0, 12), (-8, -5), (8, -5), (-6, 8), (6, 8), (0, -12), (-13, 0), (13, 0))
        p.stash((-15, -5))
    p.stash({'sail': (-9, 2, -10), 'basket': (8, 5), 'weigh': (6, 9), 'husk': (10, 6),
             'loft': (4, 6, 11), 'runner': (9, 13), 'samara': (7, 12)}.get(kind, (15, -5)))


_DRAW = {1: _storm, 2: _silt, 3: _strata, 4: _ward, 5: _root, 6: _gill, 7: _prism, 8: _wing}


def build(m: Model, name):
    zone, kind = _PLANS[name]
    cap = _shell(m, *silhouette(name))
    pod = _Pod(m, cap)
    _DRAW[zone](pod, kind)
    return {'spawns': pod.spawns, 'loot': pod.loot}


def _grade(z, rise):
    return ((z+3)*rise+3)//6


def _gantry(m, s, z, rise):
    """从门楣向上托槽，底梁在同一剖面咬入托盘。夹管两旁都可透视。"""
    y = _grade(z, rise)
    m.box(4*s, y-1, z, 8*s, y-1, z, RIB, axis='x')
    m.box(8*s, y-2, z, 13*s, y-2, z, IRON)
    m.box(10*s, y-1, z, 13*s, y-1, z, RIB, axis='x')
    m.box(4*s, y+7, z, 7*s, y+7, z, IRON)
    m.box(7*s, y+8, z, 9*s, y+8, z, MILK)
    m.box(9*s, y+9, z, 11*s, y+9, z, MILK)
    m.box(11*s, y+10, z, 12*s, y+10, z, IRON)
    m.put(12*s, y+9, z, CLIP)
    m.put(12*s, y+8, z, SEAL)
    if z == 0:
        # 单梁的液位镜挂在支架外侧。窄管背衬、玻璃、压圈从内向外逐级挑出。
        m.box(12*s, y, z, 12*s, y+6, z, STEM)
        m.box(13*s, y+2, z, 13*s, y+6, z, WET)
        m.put(12*s, y+7, z, IRON)
        for h in (1, 7):
            m.box(13*s, y+h, -1, 13*s, y+h, 1, MILK)
            m.put(14*s, y+h, z, IRON)
        m.put(13*s, y, z, SEAL)
    else:
        # 双夹向跨中合拢。先在同一标高前移一格再折向外侧，脚座按新站的坡高落位。
        toe = z//2
        foot = _grade(toe, rise)
        m.box(12*s, y+4, z, 12*s, y+7, z, RIB)
        m.box(12*s, y+4, toe, 13*s, y+4, toe, DAMP)
        m.box(13*s, foot, toe, 13*s, y+3, toe, RIB)
        m.put(13*s, foot, toe, SEAL)
        m.put(13*s, foot+1, toe, CLIP)
        m.put(12*s, y+5, z, TEAL)


def tie(m: Model, rise, variant):
    """接续 span 的气密廊。北低南高，单道中央吊架或前后双夹，端头可互换。"""
    frames = (-2, 2) if variant else (0,)
    hand = 1 if rise % 2 == 0 else -1
    for z in range(-3, 4):
        y = _grade(z, rise)
        step = z < 3 and _grade(z+1, rise) > y
        frame = z in frames
        # 原九宽廊的侧窗与高窗。中央单梁用偏置风道，双夹之间保留纵向天窗。
        for x in range(-2, 3):
            if m.blocks[x, y+6, z][0] == SAP:
                m.put(x, y+6, z, WET)
        if step:
            # 补在低侧顶板以上；坡下的五格净高和双层地板原样保留。
            m.box(-4, y+7, z, 4, y+7, z, DAMP)
        if frame:
            m.box(-4, y+9, z, 4, y+9, z, IRON)
            m.put(0, y+9, z, DUST)
        elif not variant:
            m.box(-2*hand, y+7, z, -2*hand, y+8, z, DAMP)
            m.put(-2*hand, y+9, z, WET)
        else:
            m.put(0, y+7, z, ICE)
        for s in SIGNS:
            m.put(2*s, y-2, z, STEM, axis='z')
            if step:
                m.put(2*s, y-1, z, TEAL)
            m.put(4*s, y+1, z, IRON)
            if not frame:
                m.box(4*s, y+2, z, 4*s, y+4, z, WET)
            m.put(4*s, y+5, z, SEAL)
            m.put(4*s, y+6, z, MILK)
            m.put(3*s, y+7, z, DAMP)
            m.put(3*s, y+8, z, STEM, axis='z')
            if not frame:
                m.put(3*s, y+9, z, MILK)

            # 两格高的截面在每级都共面；单格宽的内雨槽在落差处单独补弯头。
            m.put(13*s, y-2, z, MILK)
            m.put(13*s, y-1, z, BRICK)
            m.put(6*s, y+6, z, MILK)
            m.put(6*s, y+7, z, TEAL if abs(z) == 3 else WET)
            m.put(12*s, y+10, z, IRON)
            m.put(12*s, y+11, z, MILK)
            m.put(11*s, y+11, z, DAMP)
            if step:
                m.put(11*s, y+12, z, DAMP)
            if variant == 0 and abs(z) == 1:
                m.box(12*s, y-1, z, 13*s, y, z, IRON)
                m.box(11*s, y+9, z, 11*s, y+10, z, DAMP)
                m.box(12*s, y+7, z, 12*s, y+9, z, IRON)
                m.put(13*s, y-1, z, CLIP)

    # 跨截面的夹脚和压圈最后安装，坡上一格的管皮不会覆盖它们。
    for z in frames:
        for s in SIGNS:
            _gantry(m, s, z, rise)
