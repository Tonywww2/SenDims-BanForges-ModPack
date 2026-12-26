"""深园 · 雨幕隔离院。局部坐标以行走面为零，门、开关和奖励均由装配器处理。"""

from blocks import Model, span


ROOMS = {
    'entry': ('stretcher_landing', 'service_cradle'),
    'hall': ('rinse_booths', 'evacuation_rail', 'ward_mezzanine',
             'observation_well', 'seed_house'),
    'fight': ('isolation_ward', 'cross_airlock', 'ruptured_gallery'),
    'switch': ('return_valve', 'partition_gate'),
    'side': ('instrument_store', 'effluent_sump', 'sampling_bell'),
    'core': ('inpatient_wing', 'sunken_conservatory', 'assay_theatre'),
}

LABELS = {
    'stretcher_landing': '坠架接运台',
    'service_cradle': '雨幕维修吊篮',
    'rinse_booths': '双列消洗舱',
    'evacuation_rail': '撤离悬轨',
    'ward_mezzanine': '病房夹层',
    'observation_well': '下视观察井',
    'seed_house': '留灯育苗室',
    'isolation_ward': '隔离病房',
    'cross_airlock': '横向气闸',
    'ruptured_gallery': '内卷破窗回廊',
    'return_valve': '共用回风阀',
    'partition_gate': '分舱隔断闸',
    'instrument_store': '器械储备间',
    'effluent_sump': '废液沉降间',
    'sampling_bell': '悬钟采样井',
    'inpatient_wing': '高架病区',
    'sunken_conservatory': '下层温室',
    'assay_theatre': '环窗检验室',
}

_KNIGHT = 'block_factorys_bosses:underworld_knight'
_SIGNS = (-1, 1)
_DIRECTIONS = ('south', 'west', 'north', 'east')

# 瓷釉、湿水泥、沥青封条。暖黄留给吊点和旧院的隔离夹，锈红只出现在破口。
_WHITE = 'white_concrete'
_MILK = 'smooth_stone'
_FOG = 'light_gray_concrete'
_TILE = 'polished_andesite'
_DAMP = 'cyan_terracotta'
_EDGE = 'polished_deepslate'
_RIB = 'polished_basalt'
_TAR = 'gray_concrete'
_RUBBER = 'black_concrete'
_ROCK = 'undergarden:depthrock'
_BRICK = 'undergarden:depthrock_tiles'
_OCHRE = 'yellow_terracotta'
_RUST = 'terracotta'
_OXIDE = 'stripped_warped_stem'
_TEAL = 'cyan_concrete'
_SEA = 'sea_lantern'
_SUN = 'shroomlight'
_WET = 'cyan_stained_glass'
_SMOKE = 'gray_stained_glass'
_ICE = 'light_blue_stained_glass'
_PALE = 'white_stained_glass'
_RESIN = 'orange_stained_glass'
_SCAR = 'red_terracotta'
_ROT = 'nether_wart_block'
_THORN = 'stripped_crimson_stem'
_MOSS = 'moss_block'
_SILL = 'smooth_stone_slab'
_LIP = 'polished_deepslate_slab'
_SEAT = 'polished_andesite_stairs'


class _Face:
    """每面墙以横向 u、向外 d 作图。连同轴向与梯级一起绕房心转。"""

    def __init__(self, model, turn=0):
        self.m = model
        self.turn = turn % 4
        self.c, self.s = ((1, 0), (0, 1), (-1, 0), (0, -1))[self.turn]

    def p(self, u, y, d, block, **props):
        self.m.put(u*self.c - d*self.s, y, u*self.s + d*self.c, block, **props)

    def b(self, u, y, d, U, Y, D, block, **props):
        c, s = self.c, self.s
        self.m.box(u*c - d*s, y, u*s + d*c, U*c - D*s, Y, U*s + D*c, block, **props)

    def pipe(self, u, y, d, U, D, block=_RIB):
        self.b(u, y, d, U, y, D, block, axis='x' if (u != U) == (self.c != 0) else 'z')

    def facing(self, offset=0):
        return _DIRECTIONS[(self.turn + offset) % 4]


def _oct(x, z):
    """削角环的整格距离。"""
    return max(abs(x), abs(z), (2*(abs(x) + abs(z)) + 2)//3)


def _deck(m, kind, group, v):
    # 朝四个接口走的两道实心滚轮槽。玻璃只用在侧舱，门口及标记区永远是整砖。
    m.box(-11, -1, -11, 11, -1, 11, _BRICK)
    lip = {'entry': 5, 'hall': 4, 'switch': 5, 'side': 4, 'fight': 7, 'core': 8}[group]
    damp = kind in ('rinse_booths', 'effluent_sump', 'service_cradle')
    well = kind in ('observation_well', 'sampling_bell')
    green = kind in ('seed_house', 'sunken_conservatory')
    apron = _DAMP if damp or well else _MILK
    rim = _OXIDE if green else _TEAL if group == 'switch' or damp else _DAMP
    for x in span(-11, 11):
        for z in span(-11, 11):
            a, b = sorted((abs(x), abs(z)))
            r = _oct(x, z)
            if b == 11:
                block = _TILE if a < 2 else _EDGE
            elif a == 2 and b >= 3:
                block = _OCHRE if b in (3, 10) else _EDGE if damp or well else rim
            elif damp and b in (4, 6, 8):
                block = _TILE if a % 2 else _EDGE
            elif well and r in (3, 5):
                block = _TILE if r == 5 else _OCHRE
            elif green and a >= 3 and r in (6, 7, 9):
                block = _MOSS if (x-z+v) % 4 == 0 else _DAMP
            elif kind == 'assay_theatre' and r in (3, 5, 7):
                block = _TILE if r != 5 else _DAMP
            elif kind == 'inpatient_wing' and a == 5:
                block = _TEAL
            elif r == lip:
                block = rim
            elif a < 2 or r < lip:
                block = _TILE if r == 2 or (a == 1 and b in (6, 10)) else apron
            elif b == 10 or (b == 9 and a > 6):
                block = _EDGE
            else:
                block = _TILE if a != 3 else _FOG
            m.put(x, 0, z, block)
    for i in range(4):
        w = _Face(m, i)
        # 四道地脚灯各照顾一角，灯灭后仍可凭双槽找路。
        w.p((-2, 2, -2)[v], 0, (7, 8, 9)[v], _SEA)


def _windows(w, v, light, high, trim):
    # 下层是积水长窗，上层为病床大小的暗窗。窗内下垂的玻璃水线长短不一。
    w.b(-11, 1, 11, 11, 11, 11, _DAMP)
    w.b(-2, 1, 11, 2, 5, 11, _EDGE)
    w.b(-2, 2, 11, 2, 4, 11, _TILE)
    w.b(-1, 2, 11, 1, 4, 11, _FOG)
    w.b(-1, 4, 11, 1, 4, 11, trim)
    w.b(-1, 1, 11, 1, 1, 11, _DAMP)
    w.b(-3, 6, 11, 3, 6, 11, _EDGE)
    w.b(-2, 7, 11, 2, 9, 11, _SMOKE)
    w.b(0, 7, 11, 0, 9, 11, _EDGE)
    w.b(-10, 10, 11, 10, 10, 11, _EDGE)
    w.b(-10, 11, 11, 10, 11, 11, _BRICK)
    for s in _SIGNS:
        for u in (3, 9, 11):
            w.b(s*u, 1, 11, s*u, 10, 11, _RIB, axis='y')
        w.b(s*3, 2, 11, s*3, 4, 11, _WHITE)
        w.p(s*3, 5, 11, _OCHRE)
        w.b(s*4, 1, 11, s*8, 1, 11, _TILE)
        w.b(s*4, 6, 11, s*8, 6, 11, _MILK)
        w.b(s*4, 7, 11, s*8, 8, 11, _SMOKE)
        w.b(s*4, 9, 11, s*8, 9, 11, _TAR)
        w.b(s*6, 7, 11, s*6, 9, 11, _TAR)
        for k in range(5):
            u = s*(k+4)
            drop = (2, 4, 3, 0, 1)[(k + v + w.turn + s) % 5]
            w.b(u, 2, 11, u, 5, 11, _WET if k % 2 else _TAR)
            if drop:
                w.b(u, 6-drop, 11, u, 5, 11, _ICE if k == 2 else _WET)
        # 内凹骨架与滴水管，离门框足够远，不影响宽门内的冲刺。
        w.b(s*10, 1, 10, s*10, 10, 10, _RIB, axis='y')
        w.b(s*10, 1, 11, s*10, 10, 11, _EDGE)
        w.b(s*10, 5, 10, s*10, 6, 10, _DAMP)
        w.b(s*3, 8, 10, s*3, 11, 10, _TILE)
        if not high:
            w.b(s*3, 1, 10, s*3, 7, 10, _EDGE)
            w.p(s*3, 4, 10, _OCHRE)
    y = 8 if high else 6
    w.pipe(-3, y, 10, 3, 10)
    w.b(-1, y, 10, 1, y, 10, _MILK)
    w.p(0, y, 10, light)


def _shell(m, kind, group, v):
    _deck(m, kind, group, v)
    green = kind in ('seed_house', 'sunken_conservatory')
    trim = _OXIDE if green else _TEAL if group in ('switch', 'fight') else _MILK
    high = group in ('fight', 'core')
    m.box(-11, 12, -11, 11, 12, 11, _BRICK)
    for i in range(4):
        w = _Face(m, i)
        _windows(w, v, _SUN if green and i == 0 else _SEA, high, trim)
        # 由外向内收进的檐板。天花上两根回风管错位通过，转角用深色套筒。
        w.b(-10, 11, 9, 10, 11, 10, _EDGE)
        w.b(-9, 10, 9, 9, 10, 10, _TAR)
        w.b(-8, 10, 8, 8, 10, 8, _LIP, type='top')
        w.pipe(-8, 11, 8, 8, 8, _OXIDE)
        for a in (-8, -3, 3, 8):
            w.b(a, 11, 7, a, 11, 9, _TILE)
            w.p(a, 10, 9, _OCHRE if abs(a) == 8 else _MILK)
        for s in _SIGNS:
            w.b(s*8, 8, 10, s*9, 9, 10, _EDGE)
            w.b(s*7, 9, 10, s*7, 9, 10, _LIP, type='top')
    for d in (-3, 3):
        m.box(-10, 11, d, 10, 11, d, _RIB, axis='x')


def _oculus(m, radius, y, light, v):
    """吊装的无影灯，开孔能望见上方的消音片。"""
    for x in span(-radius, radius):
        for z in span(-radius, radius):
            r = _oct(x, z)
            if r == radius:
                m.put(x, y, z, _MILK if abs(x) != abs(z) else _DAMP)
                m.put(x, y+1, z, _TAR)
            elif r == radius-1:
                lamp = (x*z == 0, x*z > 0 and min(abs(x), abs(z)) == 1,
                        x*z < 0 and min(abs(x), abs(z)) == 1)[v]
                if lamp:
                    m.put(x, y, z, light)
                else:
                    m.put(x, y, z, _SILL, type='top')
            elif r <= radius-2 and (x*z < 0 or x == 0):
                m.put(x, 11, z, _DAMP)
    for w in (_Face(m, i) for i in range(4)):
        w.b(0, y+1, radius, 0, 11, radius, _EDGE)
        w.p(0, y, radius, _OCHRE)


def _strip(w, u, d, half, y, light):
    """偏置的窄条检修灯，两个短吊架独立固定在顶板上。"""
    for a in (u-half, u+half):
        w.b(a, y, d, a, 11, d, _EDGE)
    w.b(u-half+1, y, d, u+half-1, y, d, _SILL, type='top')
    w.p(u, y, d, light)


def _cot(w, u, y, d, cover='cyan_wool'):
    """带脚轮的空担架，头端有白枕与折起的床头靠板。"""
    for k in (-1, 1):
        w.p(u, y, d+k, _EDGE)
    w.p(u, y, d, _LIP, type='top')
    w.b(u, y+1, d-1, u, y+1, d, cover)
    w.p(u, y+1, d+1, 'white_wool')
    w.p(u, y+1, d+2, _SEAT, facing=w.facing(), half='top')
    w.p(u, y+1, d-2, _SILL, type='bottom')


def _bench(w, u, d, n, y=1):
    w.b(u, y, d, u+n-1, y, d, _SEAT, facing=w.facing(), half='bottom')
    w.p(u, y, d, _LIP, type='bottom')
    w.p(u+n-1, y, d, _LIP, type='bottom')


def _crack(w, u, d, h):
    """向内剥离的玻璃与风管，最远的碎片已经落在压弯的窗框上。"""
    for k, height in enumerate((h-2, h, h-1, h-3, 2)):
        w.b(u+k-2, 1, d, u+k-2, height, d, _WET if k % 2 else _SMOKE)
    w.b(u-2, 1, d, u+2, 1, d, _EDGE)
    w.b(u-1, 2, d-1, u+2, 2, d-1, _ICE)
    w.b(u, 1, d-2, u+1, 1, d-1, _TILE)
    w.p(u+2, 1, d-2, _SILL, type='bottom')
    w.b(u-2, h-1, d, u-2, h+1, d, _THORN, axis='y')
    w.pipe(u-2, h, d, u-2, d-1, _THORN)
    w.b(u-2, h-2, d-1, u-2, h-1, d-1, _ROT)
    w.p(u-1, h-2, d-1, _SCAR)
    w.p(u-2, h-3, d-1, _RESIN)


def _plant(w, u, y, d, height, flat=False):
    w.p(u, y, d, _MOSS)
    if height > 1:
        w.b(u, y+1, d, u, y+height-1, d, 'stripped_oak_log', axis='y')
    w.p(u, y+height, d, 'azalea_leaves', persistent='true', distance='1')
    if height >= 3:
        for s in _SIGNS:
            w.p(u+s, y+height-1, d, 'oak_leaves', persistent='true', distance='1')
        if not flat:
            w.p(u, y+height-1, d-1, 'azalea_leaves', persistent='true', distance='1')


def _seed_case(w, u, d, height=4):
    w.b(u-2, 1, d-1, u+2, 1, d+1, _TILE)
    for s in _SIGNS:
        w.b(u+s*2, 2, d, u+s*2, height+1, d, _OXIDE, axis='y')
        w.p(u+s*2, height+2, d, _SILL, type='bottom')
    w.b(u-1, 2, d-1, u+1, height, d-1, _PALE)
    w.b(u-1, height+1, d, u+1, height+1, d, _WHITE)
    w.p(u, height+1, d, _SUN)
    for k in (-1, 0, 1):
        _plant(w, u+k, 2, d, height-2 if k == 0 else 1)


def _specimens(w, u, d, y=1):
    # 普通母岩切片，无矿石、容器或可运转方块。
    w.b(u-2, y, d, u+2, y, d, _MILK)
    for k, block in zip((-2, 0, 2), (_ROCK, 'undergarden:shiverstone', 'calcite')):
        w.p(u+k, y+1, d, block)
        w.p(u+k, y+2, d, _SMOKE if k else _RESIN)
        w.p(u+k, y+3, d, _SILL, type='bottom')


# 接运层 ---------------------------------------------------------------------

def _track(w, u, start, end, trolley, bottom):
    """双轨、枕梁、两副吊叉。断头轨另有止挡。"""
    for k in _SIGNS:
        w.pipe(u+k, 9, start, u+k, end)
        w.b(u+k, 8, start, u+k, 8, end, _LIP, type='top')
        for d in (start, end):
            w.p(u+k, 8, d, _OCHRE)
    for d in range(start, end+1, 4):
        w.b(u-1, 10, d, u+1, 10, d, _TILE)
        w.b(u, 10, d, u, 11, d, _EDGE)
    for d in (trolley-1, trolley+1):
        w.b(u-1, 8, d, u+1, 8, d, _MILK)
        w.b(u, bottom+1, d, u, 7, d, 'chain', axis='y')
        w.p(u, bottom, d, _OCHRE)
    w.p(u, 8, trolley, _SEA)


def _landing(m, v):
    w = _Face(m)
    _track(w, -6, -10, (5, 7, 4)[v], (3, 5, 1)[v], (6, 4, 6)[v])
    _crack(w, -6, 10, 6+v)
    # 前轮卡进沟槽，靠背已经脱落。另两种停位让人能从床头或车尾绕行。
    u = (-5, -7, -4)[v]
    _cot(w, u, 1, 5, 'light_gray_wool')
    w.p(u, 2, 7, _SMOKE)
    w.b(u+1, 1, 4, u+1, 1, 6, _SILL, type='bottom')
    w.b(u, 0, 4, u, 0, 7, _TAR)
    for k in (4, 8):
        w.b(k, 1, 6, k, 7, 6, _RIB, axis='y')
        w.p(k, 2, 6, _OCHRE)
    w.pipe(4, 7, 6, 8, 6, _OXIDE)
    w.b(5, 6, 6, 7, 6, 6, _SILL, type='top')
    w.p(6, 6, 6, _SUN)
    _bench(w, 4, 9, 5)
    _seed_case(w, 6, -7, 4)
    _bench(_Face(m, 2), 4, 9-v, 5)
    for k, y in ((-8, 4), (8, 7)):
        w.b(k, y, -9, k, 10, -9, _OXIDE, axis='y')
        w.p(k, y-1, -9, _EDGE)
    # 转运梁抵住接运拱门，断端向下折落。
    for d in (4, 6):
        w.pipe(-5, 8, d, 5, d)
        w.b(5, 7, d, 5, 8, 6, _EDGE)
    _strip(w, 0, 5, 3, 8, _SEA)
    _strip(_Face(m, 1), -5, 1-v, 3, 9, _SEA)


def _basket(w, u, d, y, opening):
    w.b(u-2, y, d-1, u+2, y, d+1, _TILE)
    w.b(u-2, y, d-1, u+2, y, d-1, _OCHRE)
    w.b(u-2, y+1, d+1, u+2, y+1, d+1, _EDGE)
    for k in _SIGNS:
        a = u+2*k
        w.b(a, y+1, d-1, a, y+1, d+1, _EDGE)
        w.b(a, y+2, d, a, 9, d, 'chain', axis='y')
        w.b(a, 9, d, a, 11, d, _RIB, axis='y')
        w.p(a, 9, d, _OCHRE)
    w.pipe(u-2, 10, d, u+2, d)
    w.p(u, 9, d, _SEA)
    for k in (-1, 0, 1):
        if k != opening:
            w.p(u+k, y+1, d-1, _LIP, type='bottom')
    if y == 1:
        w.p(u+opening, 1, d-2, _SEAT, facing=w.facing())


def _cradle(m, v):
    w = _Face(m)
    _basket(w, -6, (6, 8, 7)[v], 1, v-1)
    _basket(w, (6, 7, 5)[v], -6, (5, 3, 4)[v], 0)
    # 维修人员沿墙拆下了一节雨管。两只抱箍中间露出雨帘。
    for j, side in enumerate((w, _Face(m, 2))):
        for u in (5, 8):
            h = 3 + (j+u+v) % 4
            side.b(u, 1, 9, u, 2, 9, _EDGE)
            side.b(u, h, 9, u, 10, 9, _OXIDE, axis='y')
            side.p(u, h, 9, _OCHRE)
            if h > 3:
                side.b(u, 3, 9, u, h-1, 9, _WET)
            side.pipe(u, 8, 9, u, 10)
        side.pipe(5, 7, 9, 8, 9)
        side.b(5, 1, 8, 8, 1, 8, _SILL, type='bottom')
        side.p(6+j, 0, 7, _SEA)
        side.b(6, 0, 8, 7, 0, 9, _WET)
    for u in (-2, 2):
        w.pipe(u, 9, -9, u, 9)
        for d in (-6, 6):
            w.b(u, 10, d, u, 11, d, _TILE)
            w.p(u, 8, d, _SUN)
    w.pipe(-8, 10, 6, 8, 6)


# 中间层与下层 ---------------------------------------------------------------

def _rinse(m, v):
    # 两侧是相通的消洗隔间，喷淋架下的积水以暗色夹层玻璃表现。
    for i in (0, 2):
        w = _Face(m, i)
        for s in _SIGNS:
            u = s*6
            d = 5 + (v + i + s) % 3
            for a in (u-2, u+2):
                w.b(a, 1, d, a, 5, d+2, _WET if s == 1 else _PALE)
                w.b(a, 1, d, a, 5, d, _TILE)
                w.p(a, 4, d, _TEAL)
            w.b(u-2, 6, d, u+2, 6, d+2, _MILK)
            w.pipe(u, 7, d+1, u, 10, _OXIDE)
            w.b(u, 6, 10, u, 9, 10, _EDGE)
            w.p(u, 6, d+1, _SEA if s == 1 else _SUN)
            w.b(u-1, 0, d, u+1, 0, d+2, _DAMP)
            w.b(u, 0, d, u, 0, d+2, _WET)
            if s == 1:
                w.b(u-1, 2+i, d+2, u-1, 5, d+2, _ICE)
                w.b(u+1, 3, d+1, u+1, 5, d+1, _WET)
            else:
                w.b(u-1, 1, d+2, u+1, 1, d+2, _SILL, type='bottom')
                w.b(u+1, 1, d+2, u+1, 2, d+2, 'white_wool')
        w.pipe(-6, 8, 5, 6, 5)
        for s in _SIGNS:
            w.b(s*6, 8, 5, s*6, 11, 5, _EDGE)
        # 玻璃条构成短短的断续雨幕。两道喷架只在门外沿留水痕。
        w.b(-4, 7, 5, 4, 7, 5, _TILE)
        for k in (-4, -2, 0, 2, 4):
            w.p(k, 6, 5, _SEA if k == 0 else _WET)
        for s in _SIGNS:
            d = (5, 6, 7)[(v+s+i) % 3]
            w.pipe(s*3, 7, 5, s*3, d, _OXIDE)
            w.b(s*3, 2+(s+i+v) % 3, d, s*3, 6, d, _WET)
            w.p(s*3, 0, d, _DAMP)


def _evacuate(m, v):
    w = _Face(m)
    _track(w, -5, -10, 10, -6+v, 6)
    _track(w, 5, -10, (0, 3, 6)[v], -6, 4+v)
    # 一张空床还锁在吊叉里，另一侧只余转运道岔的横梁。
    _cot(w, 5, 3+v, -6, 'gray_wool')
    _cot(w, -5, 1, (5, 6, 7)[v])
    for k in (-1, 1):
        w.pipe(-5, 9, k, 5, k)
        w.p(0, 8, k, _SUN)
    _bench(w, 4, 9, 5)
    _bench(_Face(m, 3), -8, 9, 5)
    _bench(_Face(m, 1), 4, 9, 5)
    w.b(7, 1, 4+v, 9, 3, 4+v, _PALE)
    w.b(7, 1, 4+v, 7, 4, 4+v, _TEAL)
    w.b(7, 4, 4+v, 9, 4, 4+v, _MILK)


def _loft(m, v):
    # 两座真正可登的半层，保留床下暗道，梯头空两格。
    for j, i in enumerate((0, 2)):
        w = _Face(m, i)
        u = -7 + ((j+v) % 3)
        w.b(-9, 4, 7, -3, 4, 10, _TILE)
        w.b(-9, 4, 7, -3, 4, 7, _MILK)
        for a in (-9, -3):
            w.b(a, 1, 7, a, 3, 7, _RIB, axis='y')
            w.b(a, 5, 7, a, 5, 9, _WET)
        for a in span(-9, -3):
            if a not in (u, u+1):
                w.p(a, 5, 7, _WET)
        for h in range(1, 5):
            w.b(u, h, h+2, u+1, h, h+2, _SEAT, facing=w.facing())
            if h > 1:
                w.b(u, h-1, h+2, u+1, h-1, h+2, _LIP, type='top')
        w.p(-6, 4, 8, _SEA)
        _bench(w, -8, 10, 5, 5)
        _cot(w, 5+j, 1, 7)
        w.b(8, 1, 5+v, 8, 5, 9, _PALE)
        w.b(8, 1, 5+v, 8, 5, 5+v, _EDGE)
        w.pipe(5+j, 6, 7, 8, 7)
        w.p(5+j, 5, 7, _SEA)
        # 上层横向观察窗，低处两侧夹层各有自己的楼梯。
        w.b(-5, 8, 5, 5, 8, 5, _EDGE)
        w.b(-5, 9, 5, 5, 10, 5, _SMOKE)
        w.b(-5, 11, 5, 5, 11, 5, _MILK)
        for a in (-4, 0, 4):
            w.b(a, 9, 5, a, 10, 5, _DAMP)
            w.p(a, 8, 5, _SEA if a else _OCHRE)


def _lens(w, u, d, broken):
    for a in span(-3, 3):
        for k in span(-3, 3):
            r = _oct(a, k)
            if r > 3:
                continue
            if r == 3:
                w.p(u+a, 0, d+k, _OCHRE if a*k == 0 else _RIB)
                continue
            w.p(u+a, 0, d+k, _SMOKE if r < 2 else _WET)
            w.p(u+a, -1, d+k, _ROCK if r == 2 else 'black_stained_glass')
    for k in _SIGNS:
        w.p(u+2*k, -1, d, _SUN if broken else _SEA)
        w.b(u+3*k, 1, d-1, u+3*k, 1, d+1, _LIP, type='bottom')
    if broken:
        w.b(u, 0, d, u, 3, d, _THORN, axis='y')
        w.b(u-1, 2, d, u-1, 4, d, _ROT)
        w.b(u, 1, d+1, u+1, 1, d+1, _SCAR)
        w.p(u-2, 4, d, _RESIN)


def _well(m, v):
    w = _Face(m)
    _lens(w, -6, 6, v != 1)
    _lens(w, 6, -6, v == 1)
    if v == 2:
        _crack(_Face(m, 2), 6, 9, 5)
    else:
        _specimens(w, -6, -8)
    w.b(4, 5, 7, 9, 5, 10, _TILE)
    w.b(5, 6, 7, 9, 6, 7, _WET)
    w.b(9, 1, 7, 9, 9, 7, _RIB, axis='y')
    w.b(4, 1, 7, 4, 5, 7, _EDGE)
    w.b(4, 1, 6, 4, 5, 6, 'ladder', facing=w.facing(2))
    w.p(6, 5, 8, _SEA)
    w.pipe(-6, 9, 6, 9, 6)
    for a in (-6, 6):
        w.b(a, 9, 6, a, 11, 6, _EDGE)
    w.b(-6, 5, 6, -6, 8, 6, 'chain', axis='y')
    w.p(-6, 5, 6, _OCHRE)
    w.pipe(-6, 9, -6, 9, -6)
    for a in (-6, 6):
        w.b(a, 9, -6, a, 11, -6, _EDGE)
    for a in (-1, 1):
        w.pipe(a, 9, -6, a, 6, _OXIDE)
        w.p(a, 8, 2*a, _SEA)


def _greenhouse(w, u, d, h, sick):
    # 斜顶玻璃花房。尽端的树冠从屋脊下垂到玻璃内面，前侧可进人。
    w.b(u-2, 1, d+1, u+2, 1, d+2, _TILE)
    for s in _SIGNS:
        a = u+3*s
        w.b(a, 1, d-2, a, h-1, d+2, _WET)
        for k in (-2, 2):
            w.b(a, 1, d+k, a, h, d+k, _OXIDE, axis='y')
            w.p(a, 2, d+k, _OCHRE)
            w.p(u+2*s, h, d+k, _MILK)
        w.b(u+2*s, h, d-1, u+2*s, h, d+1, _PALE)
        w.b(u+2*s, 1, d-2, u+2*s, h-1, d-2, _PALE)
        w.b(u+s, h, d-2, u+s, h, d+2, _OXIDE, axis='z' if w.c else 'x')
    w.b(u-1, h+1, d-2, u+1, h+1, d+2, _PALE)
    w.b(u-1, h-1, d-2, u+1, h-1, d-2, _WHITE)
    w.p(u, h-1, d-2, _SUN if not sick else _RUST)
    if sick:
        w.b(u-1, 2, d+1, u+1, 2, d+1, _SCAR)
        w.b(u, 2, d+1, u, h-1, d+1, _THORN, axis='y')
        w.b(u+1, 3, d+1, u+1, h-2, d+1, _ROT)
        w.p(u-1, 3, d+1, _RESIN)
    else:
        _plant(w, u, 2, d+1, h-3)
        for s in _SIGNS:
            _plant(w, u+s*2, 2, d+1, 1)
        w.p(u, h, d, _SUN)
        w.p(u, 1, d+1, 'rooted_dirt')


def _seeds(m, v):
    w = _Face(m)
    _greenhouse(w, 6, 7, 7+v, False)
    _greenhouse(_Face(m, 2), 6, 7, 6, True)
    _seed_case(w, -6, 6+v)
    _bench(w, -8, 10, 5)
    _specimens(_Face(m, 2), -6, 6+v)
    w.pipe(-6, 9, 7, 6, 7, _OXIDE)
    for u in (-6, 6):
        w.b(u, 9, 7, u, 11, 7, _TILE)
    # 屋梁下仍有一小段嫁接床，暖光只落在活苗这一侧。
    w.pipe(-7, 10, 2, 7, 2, _OXIDE)
    for a in (-7, -4, 4, 7):
        w.b(a, 10, 2, a, 11, 2, _TILE)
        w.b(a, 8, 2, a, 9, 2, 'oak_leaves', persistent='true', distance='1')
        w.p(a+1, 9, 2, 'azalea_leaves', persistent='true', distance='1')
    _strip(w, 1, 2, 3, 8, _SUN)


# 主战区。中轴两边各退四格，降低的遮挡只占四隅。-----------------------------

def _ward(m, v):
    for j, i in enumerate((0, 2)):
        w = _Face(m, i)
        for s in _SIGNS:
            bay = (v+j+s) % 3
            _cot(w, s*8, 1, 7, 'cyan_wool' if bay else 'white_wool')
            if bay == 1:
                _cot(w, s*5, 1, 7, 'gray_wool')
            elif bay == 0:
                w.b(s*5, 1, 6, s*5, 3, 9, _WET)
                w.b(s*5, 1, 6, s*5, 4, 6, _MILK)
                w.b(s*5, 4, 6, s*5, 4, 9, _EDGE)
            else:
                w.b(s*5, 1, 9, s*6, 1, 9, _TILE)
                w.p(s*5, 2, 9, 'white_wool')
            # 伸缩帘一端还挂在顶轨上，吊瓶靠墙，另一端敞开。
            w.pipe(s*6, 6, 5, s*6, 10)
            w.b(s*6, 6, 10, s*6, 10, 10, _TILE)
            w.b(s*6, 2+bay, 7-bay, s*6, 5, 9, _PALE)
            w.b(s*6, 5, 9, s*8, 5, 9, _MILK)
            w.p(s*8, 5, 9, _SEA)
            w.p(s*7, 4, 9, _ICE)
    _oculus(m, 4, 8, _SEA, v)


def _airlock(m, v):
    # 宽门展开的两片厚重闸叶，顶部留出全宽。两排错位让侧后方可穿行。
    for j, i in enumerate((0, 2)):
        w = _Face(m, i)
        d = (5, 8, 6)[(v+j) % 3]
        w.b(-9, 8, d, 9, 9, d, _EDGE)
        w.pipe(-8, 9, d, 8, d, _OXIDE)
        for k in (-3, 0, 3):
            w.p(k, 8, d, _SEA if k else _OCHRE)
        for s in _SIGNS:
            a = 5 if (v+j+s) % 3 else 7
            w.b(s*a, 1, d, s*9, 7, d, _FOG)
            w.b(s*a, 1, d, s*a, 7, d, _TAR)
            w.b(s*a, 3, d, s*a, 4, d, _OCHRE)
            w.b(s*(a+1), 3, d, s*8, 5, d, _WET)
            for y in (1, 6):
                w.b(s*(a+1), y, d, s*9, y, d, _TILE)
            w.b(s*9, 1, d+1, s*9, 10, d+1, _RIB, axis='y')
            w.b(s*9, 9, d, s*9, 11, d, _EDGE)
            w.p(s*9, 7, d+1, _OCHRE)
            w.b(s*8, 1, d+1, s*8, 5, d+1, _OXIDE, axis='y')
            w.p(s*8, 6, d+1, _MILK)
            w.p(s*9, 2, d+1, _SEA)
            w.b(s*5, 0, d, s*9, 0, d, _TAR)
            if d > 6:
                w.b(s*7, 1, 5, s*9, 1, 5, _SILL, type='bottom')
    for u in (-3, 3):
        _Face(m).pipe(u, 10, -9, u, 9)


def _gallery(m, v):
    # 折断的上层观察廊与落在下层的那一截。两断面露出的管束互相对应。
    w = _Face(m)
    cut = (3, -2, 0)[v]
    for s in _SIGNS:
        end = cut+2*s
        w.b(s*10, 8, 6, end, 8, 8, _TILE)
        w.b(s*10, 9, 6, end, 9, 6, _WET)
        w.pipe(s*10, 8, 6, end-s, 6, _OXIDE)
        w.b(s*9, 1, 7, s*9, 8, 7, _RIB, axis='y')
        w.b(s*8, 6, 7, s*8, 7, 7, _EDGE)
        w.p(end, 8, 7, _OCHRE)
        w.p(end, 8, 8, _SEA)
    w.b(-7, 1, 6, -5, 1, 8, _TILE)
    w.b(-7, 2, 6, -6, 3, 6, _WET)
    w.p(-5, 2, 6, _ICE)
    w.pipe(-7, 1, 6, -5, 6, _OXIDE)
    _crack(_Face(m, 2), -7, 9, 5+v)
    t = _Face(m, 1)
    _crack(t, -7, 9, 7-v)
    t.b(8, 1, 5+v, 9, 2, 5+v, _EDGE)
    t.b(9, 2, 5+v, 9, 3+v, 5+v, _THORN, axis='y')
    t.p(8, 3, 5+v, _ROT)
    for a in (5, 8):
        w.b(a, 4+v, 7, a, 7, 7, 'chain', axis='y')
        w.p(a, 3+v, 7, _OCHRE)
    # 倒垂的旧回风道夹着第二层碎窗。
    w.pipe(-9, 10, -4, 9, -4, _OXIDE)
    for x in (-8, -5, 2, 8):
        w.b(x, 10, -4, x, 11, -4, _EDGE)
    w.b(-5, 8, -4, -5, 9, -4, _THORN, axis='y')
    w.pipe(-5, 8, -4, -1, -4, _THORN)
    w.b(-3, 9, -4, -1, 9, -4, _ROT)
    w.p(-1, 8, -4, _RESIN)
    _strip(w, 4, -4, 3, 9, _SEA)


# 共用回风道。西面为植物样本，东面为病区；两个目标都从中线可见。-------------

def _branches(m, v):
    w = _Face(m)
    _seed_case(w, -6, 8)
    _cot(w, 6, 1, 7)
    _crack(_Face(m, 3), -7, 10, 5)
    for s in _SIGNS:
        u = s*6
        colour = _OCHRE if s < 0 else _TEAL
        d = 4 + ((s+v) % 2)
        w.b(u-2, 1, d, u+2, 4, d, _PALE if s < 0 else _WET)
        w.b(u-2, 5, d, u+2, 5, d, _MILK)
        for a in (u-2, u+2):
            w.b(a, 1, d, a, 5, d, _EDGE)
            w.p(a, 3, d, colour)
        w.p(u, 5, d, _SUN if s < 0 else _SEA)
        w.b(u, 6, d, u, 8, d, _TAR)
        w.pipe(u, 9, -8, u, d, _OXIDE)
        for k in (-6, 0, d):
            w.b(u, 9, k, u, 11, k, _EDGE)
            w.p(u, 8, k, colour)
        w.b(u, 0, d, u, 0, -6, _DAMP)
        w.b(u, 0, 3, 3*s, 0, 3, colour)
    w.pipe(-6, 9, 0, 6, 0)
    w.b(-1, 8, 0, 1, 9, 0, _MILK)
    w.p(0, 8, 0, _SUN)


def _wheel(w, u, d, y, radius, colour, v):
    """八瓣阀轮，背面有管颈，实心握圈，辐条随阀位变化。"""
    for x in span(-radius, radius):
        for z in span(-radius, radius):
            r = _oct(x, z)
            if r == radius:
                w.p(u+x, y+z, d, colour if x*z else _MILK)
                w.p(u+x, y+z, d+1, _EDGE)
            elif r < radius:
                spoke = (x*z == 0, abs(x) == abs(z), x == z or not z)[v]
                w.p(u+x, y+z, d+1, _TAR if spoke else _SMOKE)
                if spoke:
                    w.p(u+x, y+z, d, _TILE)
    w.p(u, y, d, _SEA)
    w.p(u, y, d-1, _RESIN)


def _valve(m, v):
    _branches(m, v)
    w = _Face(m, 2)
    for s in _SIGNS:
        d = (5, 7, 6)[(v+s) % 3]
        u = 6*s
        y = 5 + (v+s) % 2
        w.b(u-1, 1, d+1, u+1, 2, d+2, _EDGE)
        w.b(u, 1, d+1, u, 9, d+1, _RIB, axis='y')
        w.pipe(u, y, d+2, u, 10)
        _wheel(w, u, d, y, 3, _OCHRE if s > 0 else _TEAL, (v+s) % 3)
    w.pipe(-6, 8, 5, 6, 5, _OXIDE)
    w.b(-1, 8, 5, 1, 8, 5, _MILK)
    w.p(0, 8, 5, _SUN)


def _partition(m, v):
    _branches(m, v)
    w = _Face(m, 2)
    for s in _SIGNS:
        u = s*6
        d = (4, 6, 5)[(s+v) % 3]
        w.b(u-3, 1, d, u-3, 9, d, _RIB, axis='y')
        w.b(u+3, 1, d, u+3, 9, d, _RIB, axis='y')
        w.b(u-3, 8, d, u+3, 9, d, _TILE)
        w.b(u-2, 7, d, u+2, 7, d, _OCHRE if s > 0 else _TEAL)
        for x in range(-2, 3):
            y = (2, 3, 5, 5, 4)[(x*s+v) % 5]
            w.b(u+x, y, d, u+x, 6, d, _MILK if x % 2 else _FOG)
            w.p(u+x, y-1, d, _EDGE)
        w.b(u-2, 0, d, u+2, 0, d, _RUBBER)
        if s > 0:
            _specimens(w, u, 9)
        else:
            _bench(w, u-2, 9, 5)
    w.pipe(-6, 7, 0, 6, 0)
    for u in (-6, 6):
        w.b(u, 7, 0, u, 9, 0, _TILE)
    for u in (-2, 2):
        w.pipe(u, 8, 0, u, 7)
        w.b(u, 8, 7, u, 11, 7, _EDGE)
    _strip(w, 0, 4, 2, 7, _SEA)


# 可选的器材回收点。架上只留棉布、拆下的吊链和普通岩片。-------------------

def _rack(w, u, d, v):
    for a in (u-2, u+2):
        w.b(a, 1, d, a, 6, d, _EDGE)
        w.p(a, 4, d, _OCHRE)
    for y in (1, 3, 5):
        w.b(u-1, y, d, u+1, y, d, _SILL, type='top')
    w.b(u-2, 6, d, u+2, 6, d, _MILK)
    w.p(u, 6, d, _SEA)
    for a in (-1, 0, 1):
        if a != v-1:
            w.p(u+a, 2, d, ('white_wool', 'gray_wool', 'cyan_wool')[a+1])
    w.p(u+v-1, 4, d, _ICE)
    w.p(u+1-v, 4, d, 'chain', axis='x' if w.c else 'z')


def _store(m, v):
    for j, i in enumerate((0, 2)):
        w = _Face(m, i)
        _rack(w, -6, 9, j+1)
        _rack(w, -6, 4+v, (v+j) % 3)
        _specimens(w, 6, 9)
        # 拉出向走道的小车，顶上还缠着收起的软管。
        u = 5 + (j+v) % 3
        w.b(u-1, 1, 5, u+1, 1, 5, _EDGE)
        w.b(u-1, 2, 5, u+1, 2, 5, _SILL, type='bottom')
        w.p(u, 2, 5, _OXIDE, axis='z')
        w.p(u+1, 2, 5, _SEAT, facing=w.facing(3))
        _strip(w, -3, 3+v, 4, 8, _SEA)


def _column(w, u, d, h, level):
    """削角沉降筒。内层琥珀色沉积与外层深玻璃间隔一格。"""
    for a in span(-2, 2):
        for k in span(-2, 2):
            r = _oct(a, k)
            if r > 2:
                continue
            x, z = u+a, d+k
            w.p(x, 1, z, _EDGE)
            w.p(x, h, z, _TILE)
            if r == 2:
                w.b(x, 2, z, x, h-1, z, _SMOKE if k <= 0 else _WET)
                w.p(x, 2, z, _RUST)
                w.p(x, h-1, z, _OCHRE)
            elif r == 0:
                w.b(x, 2, z, x, level, z, _RESIN)
                w.p(x, 1, z, _SUN)
    w.b(u, h+1, d, u, 10, d, _RIB, axis='y')
    w.pipe(u, 10, d, u, 10, _OXIDE)
    w.b(u+2, 1, d, u+2, h, d, _EDGE)


def _sump(m, v):
    for j, i in enumerate((0, 2)):
        w = _Face(m, i)
        h = (7, 9, 8)[(v+j) % 3]
        _column(w, -6, 5+v, h, h-3)
        if j == 0:
            _column(w, 6, 8-v, 6, 3)
        else:
            _crack(w, 6, 9, 7)
            w.b(5, 0, 4, 7, 0, 8, _DAMP)
            w.b(6, 0, 4, 6, 0, 7, _RESIN)
            w.p(6, -1, 6, _SUN)
            w.b(5, 1, 4, 7, 1, 4, _LIP, type='bottom')
        w.pipe(-6, 9, 6, 6, 6, _OXIDE)
        for u in (-6, 6):
            w.b(u, 9, 6, u, 11, 6, _EDGE)
        w.p(0, 8, 6, _SUN)


def _bell(m, v):
    w = _Face(m)
    _lens(w, 6, 6, False)
    y = (2, 4, 3)[v]
    for a in span(-2, 2):
        for k in span(-2, 2):
            r = _oct(a, k)
            if r == 2:
                w.p(6+a, y, 6+k, _OCHRE)
                w.b(6+a, y+1, 6+k, 6+a, y+3, 6+k, _WET if a*k else _EDGE)
                w.p(6+a, y+4, 6+k, _TILE)
            elif r < 2:
                w.p(6+a, y+4, 6+k, _MILK)
                w.p(6+a, y+5, 6+k, _EDGE)
    w.p(6, y+4, 6, _SEA)
    w.b(6, y+6, 6, 6, 10, 6, 'chain', axis='y')
    w.pipe(-10, 11, 6, 10, 6)
    _specimens(w, -6, 6+v)
    _rack(_Face(m, 2), -6, 8-v, v)
    _lens(w, -6, -6, True)
    w.b(-6, 6, -6, -6, 11, -6, _RIB, axis='y')
    w.p(-6, 5, -6, _SUN)


# 终场。地面 17×17 的正方形内净高至少七格。沿角区折叠玻璃，错开侧袭窗口。

def _screens(m, v, axis, colour):
    for j in (0, 1):
        w = _Face(m, axis+2*j)
        for s in _SIGNS:
            mode = (v+j+s) % 3
            a = (5, 6, 5)[mode]
            b = (9, 9, 7)[mode]
            h = (5, 4, 6)[mode]
            w.b(s*a, 1, 9, s*b, h, 9, _WET if mode != 1 else _PALE)
            w.b(s*a, 1, 9, s*a, h, 9, _EDGE)
            w.b(s*a, h, 9, s*b, h, 9, _MILK)
            w.p(s*a, h-1, 9, colour)
            w.p(s*b, h, 9, _SEA)
            w.b(s*b, h+1, 9, s*b, 9, 9, _RIB, axis='y')
            w.b(s*a, 0, 8, s*b, 0, 8, colour)


def _inpatients(m, v):
    _screens(m, v, 0, _TEAL)
    for j in range(4):
        w = _Face(m, j)
        # 高处沿墙伸出的病床观察厢，床沿抵住玻璃，吊轨伸向对面。
        d = (6, 4, 5)[(j+v) % 3]
        w.b(-8, 8, d, -3, 8, 9, _TILE)
        w.b(-8, 8, d, -3, 8, d, _MILK)
        w.b(-8, 9, d, -3, 10, d, _SMOKE if j != v else _PALE)
        w.b(-3, 9, d+1, -3, 10, 9, _WET)
        w.b(-8, 11, d, -3, 11, 9, _EDGE)
        w.b(-8, 9, d, -8, 10, d, _RIB, axis='y')
        w.p(-4, 8, d, _OCHRE)
        w.b(-6, 9, 7, -6, 9, 9, 'cyan_wool')
        w.p(-6, 9, 9, 'white_wool')
        w.p(-6, 11, 7, _SUN if j == v else _DAMP)
        if j % 2:
            for s in _SIGNS:
                w.b(5*s, 1, 9, 8*s, 1, 9, _TILE)
                w.b(5*s, 2, 9, 7*s, 2, 9, 'cyan_wool')
                w.p(8*s, 2, 9, 'white_wool')
                w.b(5*s, 4, 9, 8*s, 6, 9, _PALE)
                w.b(5*s, 7, 9, 8*s, 7, 9, _EDGE)
                w.b(5*s, 7, 10, 8*s, 7, 10, _TILE)
    for a in (-2, 2):
        _Face(m).pipe(a, 9, -10, a, 10)
        for d in (-5, 5):
            m.box(a, 9, d, a, 11, d, _TILE)
            m.put(a, 8, d, _SEA)
    _oculus(m, 3, 8, _SEA, v)


def _conservatory(m, v):
    _screens(m, v, 1, _OCHRE)
    for j in range(4):
        w = _Face(m, j)
        # 大跨度折拱的最低一圈在七格战斗净空上方。
        for u in (-6, 0, 6):
            w.b(u, 8, 7, u, 8, 9, _OXIDE, axis='z' if w.c else 'x')
            w.b(u, 9, 5, u, 9, 7, _OXIDE, axis='z' if w.c else 'x')
            w.b(u, 10, 3, u, 10, 5, _OXIDE, axis='z' if w.c else 'x')
            w.b(u, 11, 3, u, 11, 3, _TILE)
        for s in _SIGNS:
            u = s*7
            h = 4 + (s+v+j) % 3
            d = 10 if j % 2 else 9
            if j == v and s == 1:
                w.b(u, 1, d, u, h, d, _THORN, axis='y')
                w.b(u-1, 2, d, u-1, h-1, d, _ROT)
                w.p(u-2, 3, d, _SCAR)
            else:
                w.b(s*5, 1, d, s*8, 1, d, _TILE)
                _plant(w, u, 2, d, h, flat=True)
            w.b(s*5, 8, 7, s*7, 8, 7, 'oak_leaves', persistent='true', distance='1')
            w.p(s*6, 8, 7, _SUN if j == (v+1) % 4 else _MOSS)
            if h > 4:
                w.b(s*4, 9, 6, s*6, 9, 7, 'azalea_leaves', persistent='true', distance='1')
                w.b(s*4, 8, 6, s*4, 8, 7, 'oak_leaves', persistent='true', distance='1')
                w.b(s*5, 9, 5, s*5, 10, 5, 'stripped_oak_log', axis='y')
                if h == 6:
                    w.b(s*3, 8, 5, s*4, 8, 6, 'azalea_leaves', persistent='true', distance='1')
                    w.p(s*5, 8, 5, _SUN)
        w.b(-4, 10, 6, 4, 10, 6, _WET)
        w.p(0, 9, 6, _SUN)
    _oculus(m, 4, 10, _SUN, v)


def _assay(m, v):
    _screens(m, v, 0, _DAMP)
    for j in range(4):
        w = _Face(m, j)
        for s in _SIGNS:
            if j % 2:
                _specimens(w, 7*s, 9)
                w.b(5*s, 5, 9, 9*s, 6, 9, _SMOKE)
                w.b(5*s, 7, 9, 9*s, 7, 9, _MILK)
                w.p(7*s, 7, 9, _SEA)
            else:
                w.b(6*s, 1, 10, 7*s, 6, 10, _RIB, axis='y')
                w.b(6*s, 2, 10, 6*s, 4+v, 10, _RESIN)
            # 浓淡不同的两排取样槽沿侧壁向地心收拢。
            w.b(4*s, 0, 6, 6*s, 0, 6, _EDGE)
            w.p(6*s, 0, 6, _SEA if v == j else _DAMP)
        # 检验臂从四面向灯盘伸出，退回的一面留下更高的侧向视野。
        u = (0, -3, 3)[(j+v) % 3]
        d = 8 if j == v else 6
        w.pipe(u, 9, d, u, 10)
        w.b(u, 9, 8, u, 11, 8, _EDGE)
        w.b(u-1, 8, d, u+1, 8, d, _TILE)
        w.p(u, 8, d, _SEA)
        w.p(u, 8, d-1, _ICE)
    _oculus(m, 5, 8, _SEA, v)
    _oculus(m, 3, 10, _SUN, v)


_BUILDERS = {
    'stretcher_landing': _landing, 'service_cradle': _cradle,
    'rinse_booths': _rinse, 'evacuation_rail': _evacuate,
    'ward_mezzanine': _loft, 'observation_well': _well, 'seed_house': _seeds,
    'isolation_ward': _ward, 'cross_airlock': _airlock, 'ruptured_gallery': _gallery,
    'return_valve': _valve, 'partition_gate': _partition,
    'instrument_store': _store, 'effluent_sump': _sump, 'sampling_bell': _bell,
    'inpatient_wing': _inpatients, 'sunken_conservatory': _conservatory,
    'assay_theatre': _assay,
}


def build(kind, variant):
    if variant not in (0, 1, 2) or kind not in _BUILDERS:
        raise ValueError((kind, variant))
    m = Model()
    group = next(name for name, kinds in ROOMS.items() if kind in kinds)
    _shell(m, kind, group, variant)
    _BUILDERS[kind](m, variant)
    return m


# 负压解剖厅 -----------------------------------------------------------------
# 北面为从消洗舱绕下来的旁听席。南面两副挂架分别固定破甲及断剑。
# 中央 x=-15..15、z=-12..12、y=1..15 无实体，整块手术台只有地面镶嵌。

def _theatre_deck(m):
    m.box(-24, -1, -24, 24, -1, 24, _BRICK)
    for x in span(-24, 24):
        for z in span(-24, 24):
            a, b = abs(x), abs(z)
            r = _oct(max(0, a-3), b)
            if min(a, b) == 2 and r >= 13:
                block = _OCHRE if r in (14, 19) else _TAR
            elif r > 14:
                block = _EDGE if max(a, b) >= 22 else _TILE
            elif r in (12, 14):
                block = _DAMP if r == 12 else _EDGE
            elif r == 13:
                block = _OCHRE if a in (5, 12) or b == 4 else _TILE
            elif r == 11 and (a == 6 or b == 3):
                block = _SEA
            elif a == b == 4:
                block = _SEA
            elif r in (4, 10):
                block = _DAMP if min(a, b) > 1 else _TILE
            elif r <= 3:
                block = _WHITE if a != 3 else _MILK
            elif a in (3, 9) or b == 6:
                block = _FOG
            else:
                block = _MILK
            m.put(x, 0, z, block)
    # 从破甲下滴落的铁锈，止于手术台的深色接液槽。
    for x, d in ((-13, 15), (-12, 14), (-12, 15), (-11, 15), (-11, 16),
                 (-10, 16), (-10, 17), (-9, 17), (-8, 17), (-8, 18)):
        m.put(x, 0, d, _SCAR if x % 3 else _RUST)


def _theatre_wall(w):
    w.b(-24, 1, 24, 24, 29, 24, _TAR)
    w.b(-2, 1, 24, 2, 5, 24, _FOG)
    w.b(-2, 4, 24, 2, 4, 24, _MILK)
    w.b(-3, 6, 23, 3, 6, 24, _EDGE)
    w.b(-1, 6, 23, 1, 6, 23, _WHITE)
    w.p(0, 6, 23, _SEA)
    w.b(-2, 7, 24, 2, 12, 24, _WET)
    w.b(-2, 15, 24, 2, 23, 24, _SMOKE)
    for s in _SIGNS:
        for a, b in ((4, 9), (11, 16), (18, 22)):
            w.b(s*a, 1, 24, s*b, 8, 24, _DAMP)
            w.b(s*a, 9, 24, s*b, 12, 24, _SMOKE)
            w.b(s*a, 14, 24, s*b, 15, 24, _FOG)
            w.b(s*a, 16, 24, s*b, 23, 24, _DAMP)
            w.b(s*a, 25, 24, s*b, 27, 24, _SMOKE)
            for k in span(a, b):
                u = s*k
                drop = (k*3 + w.turn + s) % 5
                w.b(u, 2, 24, u, 7, 24, _WET if k % 2 else _TAR)
                if k-a in (0, 3):
                    w.b(u, 16, 24, u, 23, 24, _WET)
                if drop:
                    w.b(u, 8-drop, 24, u, 7, 24, _ICE if k == b else _WET)
                    w.b(u, 24-drop, 24, u, 23, 24, _SMOKE)
                if k-a in (2, 5):
                    w.b(u, 9, 24, u, 12, 24, _TAR)
                    w.b(u, 16, 24, u, 23, 24, _DAMP)
            w.b(s*a, 8, 23, s*b, 8, 23, _LIP, type='top')
            w.b(s*a, 13, 23, s*b, 13, 23, _EDGE)
            w.b(s*a, 24, 23, s*b, 24, 23, _EDGE)
        for a in (3, 10, 17, 23):
            u = s*a
            w.b(u, 1, 23, u, 28, 24, _RIB, axis='y')
            for y in (1, 7, 14, 22):
                w.b(u, y, 23, u, y+1, 23, _TILE)
            w.p(u, 4, 23, _OCHRE)
            w.p(u, 15, 23, _SEA if a == 10 else _OCHRE)
            # 外肋转为屋架。支座下缘包住回风总管。
            w.b(u, 20, 22, u, 27, 22, _EDGE)
            w.b(u, 22, 21, u, 28, 21, _TILE)
            w.b(u, 24, 19, u, 27, 20, _EDGE)
            w.b(u, 26, 17, u, 28, 18, _RIB, axis='y')
        w.b(21*s, 1, 21, 22*s, 25, 22, _EDGE)
        w.p(21*s, 2, 21, _SEA)
        w.p(22*s, 2, 22, _SEA)
        w.b(21*s, 4, 21, 21*s, 21, 21, _OXIDE, axis='y')
        w.b(21*s, 7, 21, 21*s, 8, 21, _OCHRE)
    w.b(-23, 28, 20, 23, 29, 23, _BRICK)
    for d in (18, 21):
        w.pipe(-22, 26, d, 22, d, _OXIDE)
    for a in (-17, -10, -3, 3, 10, 17):
        w.b(a, 27, 8, a, 28, 22, _EDGE)
        w.b(a, 29, 9, a, 29, 22, _TILE)
        w.p(a, 26, 17, _SUN if abs(a) == 17 else _SEA)


def _extractor(m):
    """深井式负压罩。双层消音百叶收进暗顶，四只曲臂各吊一瓣手术灯。"""
    for x in span(-13, 13):
        for z in span(-13, 13):
            r = _oct(x, z)
            a = min(abs(x), abs(z))
            if r == 13:
                m.box(x, 26, z, x, 29, z, _EDGE)
                m.put(x, 26, z, _DAMP)
            elif r in (11, 12):
                m.put(x, 27, z, _TILE if r == 11 else _BRICK)
            elif r == 10:
                m.box(x, 22, z, x, 27, z, _TAR)
                m.put(x, 23, z, _TEAL)
            elif r == 9:
                m.box(x, 21, z, x, 22, z, _TILE)
            elif r == 8:
                m.box(x, 20, z, x, 21, z, _RIB, axis='y')
            elif r == 7:
                m.box(x, 19, z, x, 20, z, _EDGE)
                m.put(x, 19, z, _OCHRE if a in (1, 4) else _MILK)
            elif r <= 6:
                m.put(x, 24, z, _RUBBER if z % 2 else _EDGE)
                if z % 2 == 0:
                    m.put(x, 23, z, _LIP, type='top')
                if r == 6:
                    m.box(x, 20, z, x, 24, z, _DAMP)
                    m.put(x, 20, z, _SEA if a == 0 else _WET)
    for i in range(4):
        w = _Face(m, i)
        # 铰臂跨过中央负压罩，灯阵与光圈之间留一道暗缝。
        w.b(-1, 23, 14, 1, 27, 15, _TILE)
        w.b(-1, 27, 14, 1, 29, 14, _EDGE)
        w.b(-1, 21, 12, 1, 23, 14, _MILK)
        w.b(0, 18, 12, 0, 21, 12, _RIB, axis='y')
        w.b(-1, 18, 10, 1, 18, 12, _TILE)
        w.p(0, 18, 12, _OCHRE)
        for u in span(-4, 4):
            d = 10 - max(0, abs(u)-2)
            w.b(u, 17, d-1, u, 17, d+1, _TAR)
            w.b(u, 16, d-1, u, 16, d+1, _MILK)
            w.p(u, 16, d, _SEA if u in (-3, 0, 3) else _PALE)
            w.p(u, 16, d+1, _SILL, type='top')


def _viewing_gallery(m):
    w = _Face(m, 2)
    # 观察席从两边均能步行折返。桥下是另一条直通消洗门的路。
    w.b(-20, 7, 14, 20, 7, 21, _TILE)
    w.b(-20, 7, 14, 20, 7, 14, _MILK)
    w.b(-17, 8, 14, 17, 9, 14, _WET)
    w.b(-20, 8, 21, 20, 8, 21, _EDGE)
    w.b(-16, 13, 14, 16, 13, 20, _TAR)
    w.b(-16, 13, 14, 16, 13, 14, _MILK)
    w.pipe(-16, 14, 15, 16, 15, _OXIDE)
    for u in (-15, -8, -3, 3, 8, 15):
        w.b(u, 1, 15, u, 6, 15, _RIB, axis='y')
        w.b(u, 5, 15, u, 6, 20, _EDGE)
        w.b(u, 8, 14, u, 13, 14, _EDGE)
        w.b(u, 13, 16, u, 13, 23, _RIB, axis='z')
        w.p(u, 10, 14, _OCHRE)
        w.p(u, 6, 14, _SEA)
        w.p(u, 13, 16, _SEA)
    for s in _SIGNS:
        w.b(s*19, 1, 16, s*19, 6, 16, _RIB, axis='y')
        for h in range(1, 8):
            d = h+6
            w.b(s*18, h, d, s*20, h, d, _SEAT, facing=w.facing())
            if h > 1:
                w.b(s*18, h-1, d, s*20, h-1, d, _LIP, type='top')
            for u in (s*17, s*21):
                w.b(u, 1, d, u, h, d, _DAMP)
                w.p(u, h+1, d, _WET)
                if h in (1, 4, 7):
                    w.p(u, h, d, _SEA)
        # 梯顶开口；沿墙的消洗屏风将人引向望台前缘。
        w.b(s*21, 7, 14, s*21, 8, 20, _EDGE)
        w.b(s*17, 8, 14, s*17, 8, 15, _WET)
        for u in (s*12, s*15):
            w.b(u, 8, 18, u, 12, 20, _PALE)
            w.b(u, 8, 18, u, 12, 18, _TILE)
            w.p(u, 10, 18, _TEAL)
        w.b(s*12, 13, 19, s*15, 13, 19, _MILK)
        w.p(s*13, 13, 19, _SEA)
        _bench(w, 4 if s > 0 else -10, 18, 7, 8)
        # 靠墙低位回风管，玻璃仪器隔断位于桥下。
        w.b(s*6, 1, 19, s*11, 4, 19, _WET)
        w.b(s*6, 5, 19, s*11, 5, 19, _MILK)
        w.b(s*6, 1, 19, s*6, 5, 19, _TILE)
        w.p(s*6, 4, 19, _OCHRE)
        w.p(s*9, 5, 19, _SEA)


def _breastplate(w):
    """解下来的胸甲。空领、叠片护腹与塌向内侧的一只肩甲。"""
    u = -10
    for y, width in enumerate((3, 4, 4, 3, 4, 5, 5, 5, 5, 4, 3), start=4):
        for k in span(-width, width):
            a = abs(k)
            if y >= 13 and a < y-11:
                continue
            if k > 2 and y >= 11:
                continue
            d = 16 + (a >= 2) + (a >= 4) + (y < 8)
            edge = a == width or y == 4
            block = _RUST if edge else _EDGE
            if y in (6, 8) and not edge:
                block = _RIB
            if y >= 9 and a < 4:
                block = _TILE if y == 9+a else _DAMP
            w.b(u+k, y, d, u+k, y, 19, block)
            if a == 0 and y >= 7:
                w.p(u, y, d-1, _RIB)
            if y in (5, 7) and a <= 3:
                w.p(u+k, y, d-1, _LIP, type='top')
    for s in _SIGNS:
        # 吊具夹在领圈两侧。
        w.b(u+s*3, 13, 19, u+s*3, 15, 19, _OCHRE)
        w.b(u+s*3, 16, 19, u+s*3, 19, 19, 'chain', axis='y')
    for i in range(3):
        w.b(u-6+i, 12+i, 16, u-3, 12+i, 19, _EDGE)
        w.b(u-6+i, 12+i, 16, u-3, 12+i, 16, _TILE if i else _RUST)
    w.b(u-5, 15, 17, u-3, 15, 19, _RIB, axis='x')
    # 断面露出内衬，脱开的右肩已经掉进接液盘。
    for k, y, d in ((2, 12, 17), (2, 11, 17), (1, 11, 16), (1, 10, 16),
                    (0, 10, 15), (0, 9, 15), (-1, 9, 16), (-1, 8, 16)):
        w.p(u+k, y, d, _SCAR if k else _RESIN)
        w.p(u+k, y, d+1, _SUN if y == 10 else _RUBBER)
    w.b(u+4, 2, 16, u+6, 3, 19, _EDGE)
    w.b(u+4, 4, 17, u+5, 4, 19, _TILE)
    w.b(u+5, 2, 16, u+6, 2, 16, _RUST)


def _broken_sword(w):
    """宽刃断剑，斜断面相互咬合。剑尖和剑身分别夹持，断口之间透光。"""
    u = 10
    w.b(u, 2, 17, u, 6, 18, 'stripped_dark_oak_log', axis='y')
    w.b(u-1, 2, 17, u+1, 2, 18, _RUST)
    w.p(u, 2, 16, _RESIN)
    for y in (3, 5):
        w.p(u, y, 17, _EDGE)
    for k in span(-5, 5):
        a = abs(k)
        y = 6 + (a >= 4) + (a == 5)
        w.b(u+k, y, 16, u+k, y+1, 18, _EDGE)
        w.p(u+k, y, 16, _OCHRE if a != 3 else _RUST)
        if a == 5:
            w.p(u+k, y+2, 17, _RUST)
    w.b(9, 6, 15, 11, 7, 15, _RUST)
    w.p(10, 7, 15, _RESIN)
    w.p(10, 7, 16, _SUN)
    for k in span(-2, 2):
        split = (10, 11, 12, 11, 12)[k+2]
        top = (14, 16, 18, 16, 15)[k+2]
        for y in span(8, top):
            if split < y < split+3:
                continue
            a = abs(k)
            block = _WHITE if a == 2 or y >= top-1 else _TILE
            if k == 0 and y < 17:
                block = _DAMP
            w.p(u+k, y, 17, block)
            if a < 2 and y < 17:
                w.p(u+k, y, 18, _EDGE)
            if y in (split, split+3):
                w.p(u+k, y, 17, _RUST)
    for y in (9, 15):
        w.b(u-3, y, 19, u+3, y, 20, _RIB, axis='x')
        for s in _SIGNS:
            w.b(u+3*s, y, 17, u+3*s, y, 19, _OCHRE)
            w.p(u+2*s, y, 18, _TAR)
    w.b(u, 2, 20, u, 20, 20, _EDGE)


def _recovery_rigs(m):
    w = _Face(m)
    for s in _SIGNS:
        w.b(s*4, 1, 15, s*16, 1, 21, _TILE)
        w.b(s*4, 1, 15, s*16, 1, 15, _EDGE)
        w.b(s*5, 1, 16, s*15, 1, 19, _DAMP)
        for u in (s*3, s*17):
            w.b(u, 1, 18, u, 21, 19, _RIB, axis='y')
            w.b(u, 1, 17, u, 3, 17, _TILE)
            w.b(u, 16, 17, u, 17, 17, _OCHRE)
            w.p(u, 5, 17, _SEA)
            w.b(u, 21, 19, u, 21, 23, _RIB, axis='z')
        w.b(s*3, 20, 17, s*17, 21, 20, _EDGE)
        w.pipe(s*4, 20, 17, s*16, 17, _OXIDE)
        for u in (s*6, s*10, s*14):
            w.b(u, 19, 16, u, 20, 17, _TILE)
            w.p(u, 19, 16, _SEA)
            w.p(u, 1, 15, _SUN)
    _breastplate(w)
    _broken_sword(w)


def _pressure_banks(m):
    for i in (1, 3):
        w = _Face(m, i)
        for s in _SIGNS:
            u = s*9
            w.b(u-1, 14, 21, u+1, 16, 23, _EDGE)
            _wheel(w, u, 19, 16, 4, _DAMP, 1 if s < 0 else 0)
            w.b(u, 20, 20, u, 26, 20, _RIB, axis='y')
            w.pipe(u, 26, 18, u, 21)
        # 靠近回收台的两根竖管从消音罩垂到地面，留出与看台相对的缺口。
        sign = 1 if i == 1 else -1
        for k in (6, 12):
            u = sign*k
            w.b(u, 1, 19, u, 13, 19, _OXIDE, axis='y')
            for y in (1, 5, 10):
                w.b(u, y, 18, u, y, 20, _EDGE)
                w.p(u, y, 18, _OCHRE if y == 5 else _TILE)
        w.b(sign*7, 1, 19, sign*11, 2, 19, _EDGE)
        for k, low in ((7, 5), (8, 3), (9, 8), (10, 4), (11, 6)):
            w.b(sign*k, low, 19, sign*k, 11, 19, _WET if k % 2 else _ICE)
            w.p(sign*k, 12, 19, _EDGE)
            w.p(sign*k, 2, 19, _SEA if k in (8, 10) else _DAMP)
        w.pipe(sign*6, 12, 19, sign*12, 19)


def arena(boss):
    if boss != _KNIGHT:
        raise ValueError(boss)
    m = Model()
    _theatre_deck(m)
    m.box(-24, 30, -24, 24, 30, 24, _BRICK)
    for i in range(4):
        _theatre_wall(_Face(m, i))
    _extractor(m)
    _viewing_gallery(m)
    _recovery_rigs(m)
    _pressure_banks(m)
    return m
