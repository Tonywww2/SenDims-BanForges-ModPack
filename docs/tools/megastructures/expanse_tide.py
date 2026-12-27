"""潮生院八景。只提供拼图图纸和静态方块，门、遭遇与补给交给装配器。"""
from math import atan2, cos, hypot, pi, sin

from blocks import BEAM, WOOD, Model, span


ZONES = {
    1: '候潮丹墀', 2: '折虹桥津', 3: '穿云根院', 4: '隔扇迷汀',
    5: '分影玄坛', 6: '悬钟风岫', 7: '回澜曲水', 8: '栖霞莲浦',
}
_PREFIX = ('surge', 'span', 'bough', 'silk', 'mirror', 'chime', 'mill', 'lotus')
_MODES = ('walk', 'lodge', 'cache', 'skirmish', 'ambush', 'crossfire', 'hold',
          'elite', 'vault')
ORIENTED = {'tide_gate'}  # 从北门望向南渡，三道朱阙逐次抬高。


def layout(rng):
    """古寺以南拜潮，北岸隔池设坛。两岸的生产院、渡头和游廊分期接入。"""
    nodes, edges = [], []

    def terrace(zone, h, *rooms):
        for x, z, role in rooms:
            mode = 'hall' if role in ('walk', 'lodge') else role
            pool = 'tide_gate' if role == 'hub' else _PREFIX[zone - 1] + '_' + role
            nodes.append((x, z, h, zone, mode, pool))

    def path(*corners):
        """拐点间逐间开门。相邻但不相通的屋子仍有封窗。"""
        for (x, z), (u, v) in zip(corners, corners[1:]):
            assert (x == u) != (z == v)
            dx, dz = (u > x) - (u < x), (v > z) - (v < z)
            while (x, z) != (u, v):
                edges.append(((x, z), (x + dx, z + dz)))
                x, z = x + dx, z + dz

    # 旧寺引桥只占山门北口。两侧平廊分流，直行越夹池的甬道上拜台，
    # 再经潮阶登南阙。左右庑一侧可随岸线退一间，偏殿另有侧阶。
    terrace(1, 0, (-2, 4, 'walk'), (-1, 4, 'lodge'), (0, 4, 'hub'),
            (1, 4, 'lodge'), (2, 4, 'walk'), (0, 5, 'walk'), (0, 6, 'lodge'))
    terrace(1, 4, (0, 7, 'hold'))
    terrace(1, 8, (0, 8, 'elite'))
    terrace(1, 12, (0, 9, 'vault'))
    path((-2, 4), (2, 4))
    path((0, 4), (0, 9))
    setback = rng.choice((-1, 0, 1))
    stair = rng.choice((-1, 1))
    for s in (-1, 1):
        x = 2 * s
        terrace(1, 0, (x, 5, 'skirmish' if s < 0 else 'ambush'))
        path((x, 4), (x, 5))
        if s == setback:
            terrace(1, 0, (3*s, 5, 'walk'))
            terrace(1, 4, (x, 7, 'walk'))
            path((x, 5), (3*s, 5), (3*s, 4))
            x = 3 * s
        terrace(1, 0, (x, 6, 'cache'))
        terrace(1, 4, (x, 7, 'crossfire' if s == stair else 'lodge'), (s, 7, 'walk'))
        path((x, 5), (x, 7), (0, 7))
    terrace(1, 4, (stair, 8, 'cache'))
    path((stair, 7), (stair, 8), (0, 8))

    # 驳岸从前庭东口折向北。下层两栈之间向南敞口行船，
    # 修桩短栈在里，渡桥在外。根院的木料从北面侧门下到存料处。
    wharf = rng.choice((7, 8))
    landing = rng.choice((7, 8))
    terrace(2, 0, (3, 4, 'walk'), (4, 4, 'lodge'), (5, 3, 'walk'),
            (6, 3, 'lodge'), (6, 4, 'hold'), (7, 4, 'walk'), (8, 4, 'crossfire'),
            (landing, 3, 'cache'))
    path((2, 4), (4, 4))
    if rng.randrange(2):
        terrace(2, 0, (4, 3, 'walk'))
        path((4, 4), (4, 3), (5, 3))
    else:
        terrace(2, 0, (5, 4, 'walk'))
        path((4, 4), (5, 4), (5, 3))
        path((5, 4), (5, 5))
    path((5, 3), (6, 3), (6, 2))
    path((landing, 4), (landing, 2))
    terrace(2, -4, (5, 5, 'cache'), (5, 6, 'lodge'), (6, 5, 'skirmish'),
            (7, 5, 'ambush'), (8, 5, 'walk'), (wharf, 6, 'elite'))
    path((6, 3), (6, 5))
    path((6, 4), (8, 4), (8, 5))
    path((5, 6), (5, 5), (8, 5))
    terrace(2, -4, (wharf, 7, 'vault'))
    path((wharf, 5), (wharf, 7))
    if wharf == 8:
        path((7, 4), (7, 5))

    # 东堤向外绕开内湾。低处育籽、卸木，高圃转入堤外。
    # 沿倒木上东偏殿，南北两道根拱都能进院。
    root = rng.choice((-1, 0))
    bend = rng.choice((-1, 0, 1))
    terrace(3, 4, (6, 2, 'walk'), (7, 2, 'cache'), (8, 2, 'lodge'),
            (6, 1, 'lodge'), (5, -1, 'cache'))
    for z in range(bend, 1):
        terrace(3, 4, (6, z, 'walk'))
    for z in range(bend, -1, -1):
        terrace(3, 4, (5, z, 'walk'))
    terrace(3, 8, (5, -2, 'walk'), (6, -2, 'ambush'), (7, -2, 'walk'),
            (8, -2, 'crossfire'), (8, 1, 'skirmish'))
    terrace(3, 11, (8, 0, 'hold'), (8, -1, 'lodge'), (9, root, 'elite'), (9, root + 1, 'cache'))
    terrace(3, 16, (9, root - 1, 'vault'))
    path((6, 2), (6, bend), (5, bend), (5, -3))
    path((6, 2), (8, 2), (8, -2), (5, -2))
    path((8, root + 1), (9, root + 1), (9, root - 1))
    path((8, root), (9, root))

    # 东北折屏藏一进小院。晾绢台在树荫尽头，两路绕过水汀，
    # 在扇轩前相会。外廊收进时，最北的院子向西借后苑的水景。
    screen = rng.choice((6, 7))
    terrace(4, 8, (5, -3, 'walk'), (5, -4, 'lodge'), (4, -4, 'walk'),
            (4, -5, 'cache'), (4, -6, 'ambush'), (5, -6, 'skirmish'),
            (6, -4, 'walk'), (screen, -5, 'crossfire'))
    terrace(4, 10, (6, -6, 'hold'), (5, -7, 'cache' if screen == 7 else 'elite'),
            (6, -7, 'elite' if screen == 7 else 'cache'))
    path((5, -3), (5, -4))
    path((6, -4), (3, -4))
    path((4, -4), (4, -6), (6, -6), (6, -7), (5, -7), (5, -6))
    if screen == 7:
        terrace(4, 8, (7, -4, 'lodge'), (7, -6, 'walk'))
        terrace(4, 15, (6, -8, 'vault'))
        path((6, -4), (7, -4), (7, -6), (6, -6))
        path((6, -7), (6, -8))
    else:
        terrace(4, 15, (4, -7, 'vault'))
        path((6, -4), (6, -6))
        path((5, -7), (4, -7))

    # 玄坛后筑在大池对岸。空出水面，不从中间架桥。
    # 绕水分东西两列，经两座偏殿回到中轴。前庭未扩的两间用来加深后苑。
    back = -7 if setback else -8
    tower = rng.choice((-1, 1))
    terrace(5, 8, (0, -4, 'lodge'))
    for s in (-1, 1):
        x = 3 * s
        terrace(5, 8, (s, -4, 'walk'), (2*s, -4, 'cache'), (x, -4, 'walk'),
                (x, -5, 'lodge'), (x, -6, 'walk'))
        if back == -8:
            terrace(5, 8, (x, -7, 'walk'))
        terrace(5, 8, (x, back, 'cache' if s == tower else 'lodge'),
                (2*s, back, 'skirmish' if s == tower else 'ambush'),
                (s, back, 'elite' if s == tower else 'crossfire'))
        path((0, -4), (x, -4), (x, back), (0, back))
    terrace(5, 11, (0, back, 'hold'))
    terrace(5, 16, (0, back - 1, 'vault'))
    path((0, back), (0, back - 1))
    cross = rng.choice((-5, -6))
    path((3, cross), (4, cross))

    # 钟坞在渠头接料，短坡登架梁台。钟楼单踞西北，隔着风廊望见玄坛。
    bell, well = rng.choice(((-6, -7), (-7, -6)))
    terrace(6, 4, (-4, -3, 'walk'), (-5, -3, 'cache'), (-6, -3, 'lodge'))
    terrace(6, 8, (-4, -4, 'lodge'), (-6, -4, 'skirmish'), (-6, -5, 'cache'),
            (-4, -5, 'walk'), (-4, -6, 'crossfire'), (-7, -5, 'ambush'),
            (-5, -6, 'walk'), (well, -6, 'hold'))
    terrace(6, 11, (bell, -6, 'elite'))
    terrace(6, 15, (bell, -7, 'vault'))
    path((-3, -4), (-4, -4), (-4, -2))
    path((-4, -3), (-6, -3), (-6, -5), (-7, -5), (-7, -6), (-4, -6), (-4, -4))
    path((-3, -6), (-4, -6))
    path((bell, -6), (bell, -7))
    if bell == -6:
        path((-6, -5), (-6, -6))
    else:
        path((-3, -5), (-4, -5))

    # 曲水上堤兼作钟坞运料路，水碓和石仓沿低岸排开。
    # 过堰后沿外岸下到轮架。内堤缓降一层，直通莲浦。
    mill = rng.choice((-8, -9))
    terrace(7, 4, (-4, -2, 'walk'), (-5, -2, 'cache'), (-6, -2, 'lodge'),
            (-7, -2, 'crossfire'), (-4, -1, 'lodge'))
    terrace(7, 0, (-4, 0, 'walk'), (-4, 1, 'cache'), (-5, 0, 'cache'),
            (-6, 0, 'skirmish'), (-7, 0, 'walk'), (-8, -2, 'cache'),
            (mill, -1, 'hold'))
    terrace(7, -4, (mill, 0, 'elite'), (mill - 1, 0, 'vault'))
    if mill == -9:
        terrace(7, 0, (-9, -2, 'walk'), (-8, 0, 'ambush'))
    else:
        terrace(7, 0, (-6, -1, 'ambush'))
        path((-6, -2), (-6, 0))
    path((-4, -2), (-4, 1))
    path((-4, -2), (mill, -2), (mill, 0), (-4, 0))
    path((mill, 0), (mill - 1, 0))
    path((-6, -2), (-6, -3))

    # 莲浦在碓坊下游。采莲栈随浅滩伸缩，沿北岸向西，再转向南。
    # 留出整片向南敞开的水湾，让莲台和候潮丹墀隔水相望。
    inlet = rng.choice((2, 3))
    bank = rng.choice((-6, -7))
    lotus = bank - rng.randrange(2)
    terrace(8, 0, (-3, 4, 'walk'), (-4, 4, 'lodge'), (-4, 3, 'walk'),
            (-4, 2, 'cache'), (-5, inlet, 'lodge'), (bank, 1, 'cache'),
            (bank, 2, 'walk'), (bank, 3, 'skirmish'), (bank, 4, 'hold'),
            (bank - 1, 3, 'ambush'), (bank - 1, 4, 'crossfire'))
    if bank == -7:
        terrace(8, 0, (-6, inlet, 'walk'))
    path((-2, 4), (-4, 4), (-4, 1))
    path((-4, inlet), (bank, inlet))
    path((bank, 0), (bank, 4), (bank - 1, 4), (bank - 1, 3), (bank, 3))
    terrace(8, 4, (lotus, 5, 'elite'))
    terrace(8, 8, (lotus, 6, 'vault'))
    path((lotus, 4), (lotus, 6))
    return nodes, edges


# 一间院用同一套局部坐标造梁、枋、桥和落点。+z 朝外，右转一次到西墙。
_S = (-1, 1)
INK, TILE, STEP = 'deepslate_tiles', 'polished_deepslate', 'polished_andesite'
WHITE, PALE, FRET = 'white_concrete', 'polished_diorite', 'chiseled_stone_bricks'
CLEAR, CYAN, FOAM = 'glass', 'cyan_stained_glass', 'light_blue_stained_glass'
MIST, GOLD, RED = 'white_stained_glass', 'yellow_terracotta', 'red_terracotta'
RIM, DARK, MOSS = 'cyan_terracotta', 'dark_oak_planks', 'moss_block'
LIGHT, LEAF = 'shroomlight', 'integrateddynamics:menril_leaves'
ROD = 'integrateddynamics:menril_log_stripped'
BOARD, KNEE = 'integrateddynamics:menril_slab', 'integrateddynamics:menril_planks_stairs'
JADE = 'dark_prismarine'
PINK, PEARL = 'pink_terracotta', 'pink_stained_glass'
ACCENT = (RED, 'warped_planks', 'green_terracotta', 'purple_terracotta',
          'black_concrete', 'orange_terracotta', 'blue_terracotta', PINK)


class _Bay:
    def __init__(self, m, x=0, z=0, rot=0):
        self.m, self.x, self.z, self.rot = m, x, z, rot % 4

    def point(self, x, z):
        if self.rot % 2:
            x, z = -z, x
        if self.rot >= 2:
            x, z = -x, -z
        return x + self.x, z + self.z

    def at(self, x=0, z=0, rot=0):
        return _Bay(self.m, *self.point(x, z), self.rot + rot)

    def put(self, x, y, z, block, **props):
        x, z = self.point(x, z)
        if self.rot % 2 and props.get('axis') in ('x', 'z'):
            props['axis'] = 'x' if props['axis'] == 'z' else 'z'
        self.m.put(x, y, z, block, **props)

    def box(self, x, y, z, X, Y, Z, block, axis=None):
        x, z = self.point(x, z)
        X, Z = self.point(X, Z)
        if axis and axis != 'y' and self.rot % 2:
            axis = 'x' if axis == 'z' else 'z'
        props = {'axis': axis} if axis else {}
        self.m.box(x, y, z, X, Y, Z, block, **props)

    def post(self, x, z, height, base=0, shaft=BEAM):
        self.put(x, base + 1, z, FRET)
        self.box(x, base + 2, z, x, height, z, shaft)
        self.put(x, height - 1, z, GOLD)

    def stroke(self, block, *points):
        """连续折线。阶形笔画在每次换向时留一格榫接。"""
        for (x, y, z), (X, Y, Z) in zip(points, points[1:]):
            n = max(abs(X-x), abs(Y-y), abs(Z-z), 1)
            old = (x, y, z)
            for i in range(1, n + 1):
                new = tuple(round(a + (b-a)*i/n) for a, b in zip((x,y,z), (X,Y,Z)))
                self.box(*old, *new, block)
                old = new

    def lamp(self, x, y, z, top):
        if top > y + 1:
            self.box(x, y + 1, z, x, top, z, DARK)
        self.put(x, y, z, LIGHT)
        self.put(x, y - 1, z, RED)

    def suspend(self, x, y, z):
        """从悬件连到此列的实际屋面，不穿出脊瓦。"""
        u, v = self.point(x, z)
        while y < 20 and (u, y+1, v) not in self.m.blocks:
            y += 1
            self.put(x, y, z, DARK)


def _water(x, z, zone, style):
    """浅池下的暗纹。玻璃只作水面，行走的木石和水面等高。"""
    a, c = abs(x), abs(z)
    r, t = hypot(x, z), atan2(z, x)
    if zone == 1:
        v = c + 2*cos(x/4)
    elif zone == 2:
        v = a + (c//4 % 2)*2
    elif zone == 3:
        v = hypot(a - 10, c - 9)
    elif zone == 4:
        v = t*13 + r/4
    elif zone == 5:
        v = hypot(x - (8 if z >= 0 else -8), z)
    elif zone == 6:
        v = r
    elif zone == 7:
        v = r - 3*t
    else:
        v = r - 3*cos(8*t)
    line = round(v + style) % 9
    if min(a, c) < 2:
        return STEP if max(a, c) < 5 or max(a, c) >= 17 else WOOD
    if min(a, c) == 2:
        return FRET if max(a, c) in (2, 8, 16) else TILE
    if max(a, c) >= 17 or a + c >= 29:
        return STEP if max(a, c) != 17 else ROD
    if 5 <= r < 6 or line in (0, 1):
        return PALE if line != 1 else ACCENT[zone - 1]
    if line in (2, 8):
        return WOOD
    return FOAM if line == 3 else CYAN


def _paired(kind, x, z, rx, rz, peak, run):
    return tuple((kind, s*x, s*z, rx, rz, peak, run) for s in _S)


def _court(kind, x, z, peak, run):
    return tuple((kind, s*x, t*z, 0, 0, peak, run) for s in _S for t in _S)


# 每组为房名、下檐、开间、各座屋盖。屋盖用脊心 x/z、脊的半长 x/z、脊高、出坡宽度。
# 同一屋盖既决定远处的剪影，也决定哪段立面升为山墙、哪段退成檐廊。
_HOUSES = {
    '三进阙': ('first_tide', 10, '殿', ('殿', 0,-11, 6,0,16,5),
             ('殿', 0,-2, 8,0,18,5), ('殿', 0,9, 10,0,20,6)),
    '通脊朱廊': ('red_ingress', 9, '廊', ('廊', 0,0, 0,17,20,9)),
    '低堤水榭': ('foam_bank sandbars', 8, '榭', ('殿', -8,0, 0,12,15,7),
              ('廊', 7,0, 0,16,13,5)),
    '横楼双阙': ('tide_rule nine_rises', 10, '楼', ('殿', 0,-9, 12,0,17,7),
              ('阁', -10,9, 1,1,20,8), ('阁', 10,9, 1,1,20,8)),
    '对角飞亭': ('painted_piers', 9, '榭', ('亭', 9,9, 1,0,20,8),
              ('殿', -10,-9, 2,0,17,8)),
    '潮台重楼': ('high_mark tall_banks', 10, '楼', ('阁', 6,8, 5,1,20,9),
              ('殿', -9,-7, 0,4,18,9), ('廊', -3,10, 7,0,16,5)),
    '泊舟穿堂': ('ebb_dock', 9, '廊', ('殿', 0,8, 14,0,17,7),
              ('棚', 9,-8, 0,7,14,5)),
    '并阙': ('split_stand', 9, '殿', *_paired('殿', 0,8, 10,0,18,7)),
    '四面拜殿': ('square_dais', 10, '殿', ('殿', 0,0, 10,0,18,6),
              ('殿', 0,0, 0,10,18,6)),
    '潮头歇山': ('white_breaker', 11, '殿', ('殿', 0,7, 11,1,20,10),
              ('廊', 0,-10, 10,0,16,6)),

    '帆影侧桥': ('sail_quay', 9, '廊', ('虹', 9,0, 0,17,18,6),
              ('亭', -10,0, 0,7,20,8)),
    '半虹楼': ('first_arch', 9, '榭', ('虹', 0,5, 18,0,20,10),
             ('翘', 0,-10, 10,0,15,5)),
    '驳岸小庐': ('stilt_repair', 8, '廊', ('亭', -9,-7, 0,0,18,8),
              ('亭', 9,7, 0,0,20,8)),
    '连舫': ('twin_berth', 10, '榭', *_paired('棚', 9,0, 0,14,17,7)),
    '浅滩三舟': ('mudflat', 8, '榭', ('翘', 0,-8, 15,0,14,5),
              *_paired('翘', 10,0, 0,10,13,5)),
    '伏桥石堡': ('blind_piers', 10, '楼', ('阁', -9,0, 0,9,19,8),
              ('廊', 7,0, 0,17,16,6)),
    '翻舟': ('keel_house', 8, '殿', ('翘', 0,0, 0,17,16,9)),
    '栈桥候楼': ('ferry_loft', 9, '楼', ('亭', -8,0, 0,10,20,8), ('翘', 9,-9, 6,0,15,6)),
    '双虹': ('split_spans', 10, '廊', *_paired('虹', 9,0, 0,17,19,7)),
    '桥心高阁': ('keystone', 10, '楼', ('虹', 0,8, 18,0,18,7),
              ('阁', 0,8, 1,0,20,7), ('廊', 0,-8, 16,0,15,6)),
    '剪水': ('scissor', 9, '榭', ('虹', -8,0, 0,18,19,7),
           ('翘', 0,8, 16,0,16,7)),
    '虹穿双楼': ('lost_rainbow', 10, '殿', ('虹', 0,4, 19,0,20,9),
              *_paired('阁', 10,0, 0,3,18,7)),

    '穿根明廊': ('root_tunnel', 11, '廊', ('井', 0,0, 0,12,19,8)),
    '横木悬檐': ('felled', 11, '楼', ('殿', -9,8, 4,2,19,8), ('廊', 6,0, 0,15,16,6)),
    '四树连井': ('tree_isles saplings', 10, '榭', *_court('井', 9,8,16,7)),
    '荫下别馆': ('seed_lodge', 9, '廊', ('阁', -9,-8, 1,1,18,8),
              ('廊', 9,0, 0,15,14,6)),
    '倚枝走阁': ('shade_deck', 11, '楼', ('井', -11,5, 2,6,18,8),
              ('廊', -8,0, 0,17,16,6), ('殿', 8,-7, 0,4,16,7)),
    '年轮': ('stump root_knot', 11, '月', ('井', 0,0, 0,0,18,17)),
    '接木高亭': ('graft birdwalk', 11, '楼', *_paired('井', 9,9, 1,1,19,9)),
    '板根连甍': ('buttress', 12, '榭', *_paired('殿', -10,10, 2,1,18,8)),
    '连理八角井': ('confluence', 12, '月', ('井', 0,0, 0,0,20,18),
               *_paired('殿', -9,5, 0,3,18,7)),

    '芦席折廊': ('reed_screen', 8, '廊', ('扇', 0,0, 9,14,16,4)),
    '双月': ('waning', 10, '月', *_paired('井', 3,9, 3,0,18,7)),
    '折屏': ('zigzag', 9, '榭', *_paired('廊', 6,8, 10,0,16,5)),
    '偏月长门': ('parallax', 9, '殿', ('井', -3,-8, 1,0,18,7),
              ('廊', 2,0, 0,17,16,6)),
    '穿窗对榭': ('peeking', 10, '榭', *_paired('殿', 9,7, 1,3,18,8)),
    '晾绢排楼': ('dye_room', 9, '楼', *_paired('扇', 9,8, 6,7,17,4)),
    '展扇双亭': ('paper_fan', 10, '榭', ('扇', 0,7, 12,10,19,6),
              *_paired('阁', 10,0, 0,1,16,6)),
    '屏背折榭': ('blind_bay', 8, '榭', *_paired('廊', 9,9, 0,6,15,6)),
    '穿针': ('needle_eye keyhole', 9, '廊', ('阁', 0,0, 0,14,20,5),
           *_paired('廊', 10,0, 0,13,14,4)),
    '回风': ('pinwheel', 9, '廊', *_paired('翘', 4,10, 9,0,15,5),
           *_paired('翘', -10,4, 0,9,15,5)),
    '七骨大扇': ('seven_ribs', 11, '殿', ('扇', 0,1, 13,16,20,7)),

    '砚池浮亭': ('ink_stones split_pool', 9, '月', *_paired('殿', 9,0, 0,4,16,7)),
    '明镜夹脊': ('mirror_path hidden_pair', 10, '廊', *_paired('廊', 7,0, 0,16,17,6)),
    '玄白双塔': ('tower_pair hollow_twin', 10, '楼', ('阁', -9,8, 1,1,20,8),
              ('阁', 9,8, 1,1,20,8), ('殿', 0,-10, 10,0,16,6)),
    '照壁': ('shadow_study', 9, '榭', ('亭', 0,-10, 5,0,19,8),
           *_paired('井', 9,0, 0,0,14,6)),
    '缺玉环': ('missing_tile twin_eyes', 9, '月', *_paired('井', 9,0, 0,3,18,8)),
    '半边悬阁': ('dark_ledge unequal', 11, '楼', ('阁', -8,0, 0,8,20,8),
              ('殿', 9,0, 0,11,17,7)),
    '双鲤转脊': ('two_carp', 11, '月', *_paired('翘', 7,0, 0,12,18,7),
              ('井', 0,0, 0,0,17,10)),

    '一线风铃': ('wind_bells', 9, '廊', ('铎', 0,0, 0,10,20,8)),
    '四隅小铎': ('bronze_rail', 10, '榭', *_court('钟', 9,9,19,7)),
    '叩钟回廊': ('clapper_row', 11, '殿', *_paired('殿', 3,7, 10,1,17,6)),
    '四响钟井': ('sound_well', 12, '月', ('井', 0,0, 0,0,19,12),
              *_court('殿', 10,10,16,6)),
    '悬木重檐': ('striker', 10, '殿', ('钟', 0,7, 7,0,20,9)),
    '听风望楼': ('echo_lodge', 10, '楼', ('亭', 8,-7, 0,0,20,8),
              ('殿', 10,10, 2,2,18,8),
              ('翘', -8,0, 0,13,15,6)),
    '铸钟坞': ('casting bronze_shade', 8, '月', ('鸣', 0,9, 4,0,20,8),
             ('殿', 0,-10, 9,0,13,6)),
    '穿枋双楼': ('beam_loft', 10, '楼', *_paired('钟', -9,9, 2,0,20,8)),
    '高架钟廊': ('counterweight', 11, '殿', ('钟', -8,0, 1,8,20,9),
              ('廊', 10,0, 0,17,16,6)),
    '隔阁': ('bell_towers', 11, '殿', *_paired('阁', 9,10, 2,1,20,7)),
    '晨钟三檐': ('daybreak', 11, '楼', ('钟', 0,0, 6,6,20,10)),

    '苔渠低廊': ('rill shoal', 8, '廊', ('棚', 0,7, 17,0,13,6),
              ('廊', 0,-9, 11,0,15,6)),
    '轮侧卷棚': ('wheel_path', 9, '榭', ('棚', -9,4, 0,9,18,8),
              ('廊', 8,0, 0,16,15,5)),
    '水碓排坊': ('mill_house', 9, '殿', *_paired('棚', 0,9, 13,0,16,7)),
    '飞渠穿阁': ('flume_hut', 9, '楼', ('棚', -8,0, 0,17,17,6),
              ('阁', -8,-9, 3,0,20,7)),
    '跌水仓': ('spillway falls', 10, '楼', ('棚', -9,0, 0,11,15,6),
             ('棚', 7,0, 0,14,19,8)),
    '船闸': ('lock_pier blind_weir', 8, '榭', ('翘', 0,0, 15,0,15,6),
           *_paired('廊', 12,0, 0,14,14,4)),
    '高轮飞架': ('race', 11, '楼', ('棚', -9,7, 7,0,19,8),
              ('廊', 8,0, 0,16,17,6), ('廊', -6,-10, 7,0,16,5)),
    '涡眼': ('vortex', 9, '月', ('井', 0,0, 0,0,16,12)),
    '云轮高棚': ('great_wheel', 10, '殿', ('棚', 0,6, 0,6,20,12),
              ('廊', 0,-11, 14,0,16,6)),

    '浮叶短亭': ('lotus_lane', 8, '榭', *_paired('莲', 8,8, 0,0,15,8)),
    '流灯': ('lamp_pool', 9, '月', ('莲', 0,0, 0,0,17,15)),
    '浮叶连廊': ('leaf_hop', 9, '廊', ('廊', 0,0, 0,16,16,5),
              *_paired('莲', -10,8, 0,0,16,8)),
    '环浦灯阁': ('eight_lights', 11, '楼', *_court('阁', 9,9,18,7),
              ('莲', 0,0, 0,0,16,10)),
    '映霞亭榭': ('pink_lodge', 10, '楼', ('阁', -9,9, 1,1,19,8),
              ('莲', 8,-7, 0,0,17,9)),
    '四蓬': ('seed_bed', 8, '廊', *_court('莲', 9,9,15,7)),
    '含苞': ('hidden_bud petal_blind', 11, '月', ('钟', 0,0, 1,1,20,8),
           ('莲', 0,0, 0,0,16,14)),
    '采莲舟': ('petal_ledge lotus_boat', 9, '榭', ('翘', 0,8, 16,0,16,6),
            ('莲', 0,-8, 2,0,16,8)),
    '两岸莲灯': ('two_banks', 10, '楼', *_paired('莲', 9,0, 0,4,18,9)),
    '八瓣莲台': ('open_lotus', 11, '殿', ('莲', 0,0, 0,0,20,19)),
}
_FORMS = {name: form for form, (names, *_) in _HOUSES.items() for name in names.split()}


def silhouette(name):
    """拼装时只认整座院的屋盖组合，同形房共用一个名字。"""
    return _FORMS[name]


def _slope(x, z, zone, wing):
    kind, cx, cz, rx, rz, peak, run = wing
    u, v = abs(x-cx), abs(z-cz)
    a, c = u-rx, v-rz
    if max(a, c) > run:
        return 0, INK
    field = PALE if zone == 5 and x > 0 else INK
    # 朱阙只漆殿上横脊、长廊顺脊的中段。玄坛和钟楼留金脊，折扇用白边。
    edge = RIM
    ridge = GOLD if zone in (5, 6) else PALE if zone == 4 else RIM
    if zone == 1 and ((rx >= 5 and not v and u <= rx//2) or
                      (kind == '廊' and rz >= 5 and not u and v <= rz//2)):
        ridge = RED
    d = max(0, a, c)
    if kind in ('虹', '翘', '棚'):
        # 反弓的舟脊、上拱的桥背和横向卷曲的水棚。端头都落到封山板上。
        length, along, across = (rx, u, v) if rx else (rz, v, u)
        end = along - length
        if end > 2:
            return 0, field
        if kind == '虹':
            drop = 5*along**2//length**2 + (across+1)//2 - 2*max(0, end)
        elif kind == '翘':
            drop = (across+1)//2 - (along >= length-2) - (along >= length)
        else:
            drop = 4*across**2//run**2 + max(0, end+1)
        if end >= 1 or across >= run-1:
            tile = edge if end == 1 or across == run-1 else field
        elif kind == '虹' and along in (length//3, length-3):
            tile = CLEAR
        elif kind == '棚' and across in (3, 4):
            tile = CYAN if zone == 7 else MIST
        else:
            tile = ridge if across == 0 else field
        return peak-drop, tile
    if kind == '扇':
        # 脊线汇向后墙，扇口的一道白边随折面张开。
        width = rx + (z-cz)//3
        if v > rz or u > width:
            return 0, field
        fold = round(u*run/width)
        y = peak - u//4 - v//5 - (fold % 2)
        tile = PALE if u == width or v == rz else MIST if fold % 2 else field
        return y, tile
    if kind in ('井', '莲', '钟'):
        p, q = max(0, a), max(0, c)
        d = max(d, (p+q)*5//7)
        if d > run:
            return 0, field
        spoke = min(u, v, abs(u-v))
        if kind == '井':
            glass = d <= run*2//3
            tile = BEAM if not spoke else CLEAR if glass else field
            if d in (run*2//3+1, run-1):
                tile = edge
            return peak - max(0, (d-run//3+1)//2), tile
        if kind == '莲':
            # 八瓣在根部相连，向外逐瓣分离，瓣端比两侧挑高。
            gap = max(0, 2*spoke - max(2, d//3))
            if d+gap > run:
                return 0, field
            tile = PINK if not spoke or d+gap == run else PEARL if d < run*2//3 else field
            return peak - d//4 - min(1 if run > 15 else 2, gap) + (d >= run-1 and not spoke), tile
        # 钟身两次收腰。立面在退台处留整圈透光的暗层。
        drop = (d+1)//2 + 2*(d >= run//2) + (d >= run-1)
        if d == 0:
            if rx and rz:
                drop = int(max(u, v) >= 4)
            tile = ridge if min(u, v) == 0 else MIST if u+v < 6 else field
        else:
            tile = GOLD if d == run//2-1 else edge if not spoke else field
        return peak-drop, tile

    drop = (d+1)//2 + (d >= 4)
    if kind == '阁':
        drop += 2*(d >= run-2)
    if kind == '廊':
        drop += d//4
    curl = max(0, min(a,c)-run+3) if kind != '廊' else 0
    if not d and rx and rz:
        tile = ridge if not min(u,v) else field
    else:
        tile = ridge if not d else edge if a == c or d == run-1 else field
    return peak - drop + curl, tile


def _roof(x, z, d, zone, bevel, eave, style, wings):
    # 廊、榭、楼、月院和大殿的裙檐分别顺脊、扬角、抬层、环抱和出抱厦。
    a, c = sorted((abs(x), abs(z)))
    reach = 20-c + abs(a-bevel)
    rise = min(3, (21-d)//2) + max(0, (12-d)//4)
    curl = max(0, 3-reach)
    if style == '廊':
        _, _, _, rx, rz, _, _ = wings[0]
        cross = abs(x) if rx < rz else abs(z)
        rise = max(rise, 4 - cross//3)
    elif style == '榭':
        curl = max(0, 4-(reach+1)//2)
    elif style == '楼':
        rise = 4 if d <= 12 else 3 if d <= 16 else int(d <= 19)
    elif style == '月':
        radius = round(hypot(a,c))
        rise = max(rise, min(5, (22-radius)//2))
        curl = max(0, 3-reach//2)
    else:
        rise = max(rise, 4-a//2)
        curl = max(0, 4-(reach+1)//2)
    h = eave + rise + curl
    tile = INK
    if curl:
        tile = RIM if a == bevel else INK
    elif d == 18 or (style == '殿' and a == 0) or (a == c and d >= 13):
        tile = RIM
    elif d <= 12:
        # 明瓦只留在脊间，沿中轴或两道水槽布置。斜角以实瓦收边。
        if style == '月' and a+c < 13:
            tile = BEAM if a == 0 or a == c else MIST
        elif style in ('廊', '榭') and 5 <= a <= 7:
            tile = ROD if c in (8, 12) else FOAM if zone == 7 else MIST
        elif style in ('楼', '殿') and a <= 2:
            tile = ROD if c % 5 == 0 else CLEAR
        elif a == c:
            tile = RIM
    for wing in wings:
        if wing[0] in _OPEN:
            _, cx, cz, rx, rz, _, run = wing
            if abs(x-cx) <= rx+run and abs(z-cz) <= rz+run:
                h = min(h, 9 if wing[0] == '鸣' else 11)
                tile = RIM if abs(x-cx) == rx+run-3 or abs(z-cz) == rz+run-3 else INK
            continue
        y, material = _slope(x, z, zone, wing)
        if y > h:
            h, tile = y, material
    return h, tile


_NEIGHBORS = ((1,0), (-1,0), (0,1), (0,-1))


def _tiles(b, levels):
    # 折坡由高的一边向下补足，接到低瓦那一层。高差足够处挑一格上檐，
    # 檐下做实木窗棂和透光夹层。即使脊顶紧贴洞顶，仍有完整的檐底和封檐板。
    for (x,z), (h, tile) in levels.items():
        low = h
        axis = 'x'
        for dx, dz in _NEIGHBORS:
            p = x+dx, z+dz
            y = levels.get(p, (h,))[0]
            if y < low:
                low = y
                axis = 'z' if dx else 'x'
            if h-y >= 3:
                b.put(p[0], h-1, p[1], INK)
        if h > low:
            b.put(x, low, z, BEAM, axis=axis)
            if h-low >= 2:
                upright = (x+z) % 4 == 0
                b.box(x, low+1, z, x, h-1, z, BEAM if upright else MIST)
                b.put(x, h-1, z, ROD)
        b.put(x, h, z, tile)


_OPEN = ('亭', '铎', '鸣')


def _hanging_bell(q, x, z, beam, large):
    """铎顶接枋，钟肩收分，钟唇下露出一格锤头。"""
    r = 2 if large else 1
    lip = beam-r-2
    q.box(x, lip, z, x, beam-1, z, DARK)
    for u in span(-r,r):
        for v in span(-r,r):
            if abs(u)+abs(v) == r*2:
                continue
            q.put(x+u, lip, z+v, GOLD)
            if u*u+v*v <= r*r:
                q.put(x+u, lip+1, z+v, ACCENT[5])
            if large and max(abs(u), abs(v)) <= 1:
                q.put(x+u, lip+2, z+v, GOLD)
    q.put(x, lip-1, z, LIGHT)


def _high_pavilion(b, levels, zone, wing):
    # 下层屋面已经封严。上亭在屋面实梁上起柱，柱外再挑三格，留出可望穿的钟口。
    kind, cx, cz, rx, rz, peak, run = wing
    q = b.at(cx, cz, int(rz > 0))
    ridge = max(rx,rz)
    half = ridge + run
    cap = GOLD if zone in (5, 6) else RIM
    tiles = {}
    for x in span(-half,half):
        for z in span(-run,run):
            u, v = abs(x)-ridge, abs(z)
            d = max(u,v)
            # 四道戗脊从正脊两头落到翼角，后三步转向上挑。
            tip = max(0, min(u,v)-run+3)
            h = peak - min(4, (d+1)//2) + tip
            if not d or tip == 3:
                block = cap
            elif u == v or d == run-1:
                block = RIM
            else:
                block = PALE if zone == 5 and x > 0 else INK
            tiles[x,z] = h, block
    _tiles(q, tiles)
    tie = peak-4
    w, v = half-3, run-3
    posts = (-w, 0, w) if w < 10 else (-w, -(w//3), w//3, w)
    if kind == '鸣':
        posts = (-w, -4, 4, w)
    for s in _S:
        q.box(-w-1, tie, s*v, w+1, tie, s*v, ROD, 'x')
        q.box(s*w, tie, -v-1, s*w, tie, v+1, ROD, 'z')
        for x in posts:
            seat = levels[q.point(x,s*v)][0]
            if seat < tie:
                q.box(x, seat, s*v, x, tie-1, s*v, BEAM)
                q.put(x, seat, s*v, FRET)
            q.box(x-1, tie-1, s*v, x+1, tie-1, s*v, WOOD)
            q.put(x, tie-1, s*v, GOLD)
            q.box(x, tie, s*v, x, tie, s*(v+2), BEAM, 'z')
        if kind == '铎':
            for a, c in zip(posts, posts[1:]):
                _hanging_bell(q, (a+c)//2, s*v, tie, False)
            _hanging_bell(q, s*w, 0, tie, False)
        elif kind == '鸣':
            q.box(0, tie, s*v, 0, tie, s*(v+2), ROD, 'z')
            _hanging_bell(q, 0, s*(v+1), tie, True)
            q.box(s*w, tie, 0, s*(w+2), tie, 0, ROD, 'x')
            _hanging_bell(q, s*(w+1), 0, tie, True)
        for t in _S:
            q.box(t*w, tie, s*v, t*(w+2), tie, s*v, WOOD)
            q.put(t*half, peak, s*run, RIM)


def _bank(q, zone, bevel, phase):
    """墙根的水蚀线绕过削角。断续的护岸留出露水的梁底，只有墩脚向下接地。"""
    wet = zone in (2, 7, 8)
    for i in range(4, bevel+1):
        for s in _S:
            k = (i*5 + phase*3 + 2*s) % 11
            if k >= (8 if wet else 5):
                continue
            stone = 'mossy_stone_bricks' if k in (1, 2, 6) else 'stone_bricks'
            q.box(s*i, -1-(k < 3), 20, s*i, 0, 20, stone)
            if k in (2, 4) and i not in (5, 9, 13):
                q.put(s*i, 1, 20, MOSS if wet else 'mossy_cobblestone')
    # 沿外檐折角回收至柱脚。每列均在原有屋檐投影内，不跨出空列。
    for x in range(bevel+1, 20):
        z = 20+bevel-x
        k = (phase+x*3) % 7
        if k in (2, 5) and zone in (1, 5, 6):
            continue
        q.box(x, -1, z, x, 0, z, TILE if k < 3 else 'mossy_stone_bricks')
        if zone in (3, 8):
            q.box(x, 1, z, x, 1+k%3, z, MOSS)
            if k % 2:
                q.put(x, 2+k%3, z, LEAF, persistent='true')
        elif wet and k % 2:
            q.box(x, -2, z, x, 2, z, BEAM)
            q.put(x, 3, z, ROD)
    if zone == 3:
        # 根脉抱住转角柱。水平段沿梁从石墩探出，再落到地梁下沿。
        q.stroke(BEAM, (13,-2,13), (15,-2,15), (15,2,16),
                 (14,2,16), (14,4,17), (13,4,17), (13,5,18))
        q.stroke(ROD, (13,-2,13), (16,-2,14), (17,0,14), (17,4,13))
        for x, z in ((14,16), (15,15), (17,13)):
            q.put(x, 3, z, LEAF, persistent='true')
        # 斜墙外沿分成两股抱柱根，转折处借里侧窗柱搭接，不向树干方向多伸一格。
        for x in range(bevel+1, 20):
            z = 20+bevel-x
            k = abs(x-z)//2
            y = 4+k
            q.box(x, y, z, x, y+1, z, BEAM)
            q.put(x, y+1, z-1, ROD, axis='z')
            if k == 2:
                q.put(x, y-1, z, LEAF, persistent='true')


def _screen_wall(q, x, height, eave, trim):
    """封山板在门楣和低廊上方，屋脊抬高的开间透出第二排窗。"""
    if height <= eave:
        return
    q.box(x, eave, 19, x, height-1, 19, WHITE)
    if height-eave >= 3:
        q.box(x, eave+1, 19, x, height-2, 19, BEAM if x % 4 == 0 else MIST)
        q.put(x, eave, 19, trim if x % 4 == 0 else DARK)
    q.put(x, height-1, 19, ROD, axis='z')


def _window(q, s, left, right, zone, style, eave):
    # 木窗与外层挑枋隔开一格。月窗收四角，水榭放低窗台，楼上另做横披。
    for i in range(left+1, right):
        x = s*i
        k = min(i-left, right-i)
        cut = max(0, 3-k) if style == '月' else int(k == 1 and style == '殿')
        low = (2 if style in ('榭', '廊') else 3) + cut
        high = max(low, eave-2-cut)
        pane = PEARL if zone == 8 and k == 1 else MIST if k == 1 and right-left > 3 else CLEAR
        q.box(x, 1, 19, x, eave-1, 19, WHITE)
        q.box(x, low, 19, x, high, 19, pane)
        q.put(x, low-1, 19, RIM if style == '榭' else INK if zone == 5 else PALE)
        q.put(x, high+1, 19, WOOD)
        if style == '楼':
            q.put(x, 5, 19, ROD, axis='z')
            q.put(x, 6, 19, FOAM if i % 2 else MIST)
            q.put(x, 5, 20, DARK)
        elif style == '月' or zone == 5:
            for y in (low-1, high+1):
                q.put(x, y, 20, GOLD if k == 1 else DARK)
        elif style == '榭':
            q.put(x, 1, 20, WOOD)
        if zone == 8 and k == 1:
            q.box(x, eave-4, 20, x, eave-2, 20, PEARL)
            q.put(x, eave-5, 20, PINK)


def _bracket(q, s, i, zone, eave):
    """外挑的一跳承檐，架空的一面从柱头下挂，临水的一面从桩脚分叉。"""
    x = s*i
    trim = ACCENT[zone-1]
    q.box(x, eave-3, 20, x, eave-1, 20, BEAM)
    q.box(x-s, eave-2, 20, x, eave-2, 20, ROD, 'x')
    q.put(x, eave-3, 20, GOLD)
    if zone == 1:
        q.box(x, -2, 20, x, eave-4, 20, BEAM)
        q.box(x-2*s, eave-1, 20, x, eave-1, 20, RED)
        q.put(x, 1, 20, FRET)
    elif zone in (2, 7):
        q.box(x, -3, 20, x, eave-4, 20, BEAM if zone == 2 else ROD)
        q.put(x, 1, 20, TILE)
        if zone == 2:
            q.stroke(ROD, (x,eave-5,20), (x-2*s,eave-3,20), (x-2*s,eave-2,20))
        else:
            q.box(x-2*s, 2, 20, x, 2, 20, WOOD)
            q.box(x-s, 3, 20, x-s, eave-3, 20, FOAM)
    elif zone == 3:
        q.stroke(BEAM, (x,-3,20), (x-s,2,20), (x-s,5,20),
                 (x,eave-3,20), (x-2*s,eave-1,20))
        for j in range(2):
            q.put(x-s*(j+1), eave-4+j, 20, LEAF, persistent='true')
    elif zone == 4:
        y = 2 + i//4
        q.box(x, y+1, 20, x, eave-2, 20, ROD)
        q.put(x, eave-3, 20, trim)
        q.put(x, y, 20, GOLD)
        q.box(x-s, y+2, 20, x-s, eave-2, 20, MIST)
    elif zone == 5:
        q.box(x, 2, 20, x, eave-2, 20, PALE if s > 0 else INK)
        q.put(x, 2, 20, GOLD)
    elif zone == 6:
        y = eave-3-(i//7 % 2)
        q.box(x, y+1, 20, x, eave-3, 20, DARK)
        q.put(x, y, 20, GOLD)
        q.box(x-s, y-1, 20, x, y-1, 20, trim)
        q.put(x, y-2, 20, LIGHT)
    else:
        q.stroke(WOOD, (x,eave-2,20), (x,5,20), (x-2*s,3,20))
        q.put(x-s, 4, 20, PINK)


def _front(q, zone, bevel, style, eave, levels):
    trim = ACCENT[zone-1]
    # 青釉只嵌完整的平檐。门楼上方有错台、交脊或天窗时，仍以灰瓦收边。
    lip = levels[q.point(0, 18)][0]
    if zone != 5 and lip > 9 and all(levels[q.point(x, 18)] == (lip, RIM) for x in span(-5, 5)):
        q.box(-5, lip, 18, 5, lip, 18, JADE)
    # 三开间长廊、大小间相套的楼、单跨圆窗与水榭各用自己的柱距。
    if style == '廊':
        posts = (3, 3+(bevel-3)//3, bevel-(bevel-3)//3, bevel)
    elif style == '月':
        posts = (3, bevel)
    elif style == '殿':
        posts = (3, bevel-4, bevel)
    elif style == '楼':
        posts = (3, 7, bevel)
    else:
        posts = (3, (3+bevel)//2, bevel)
    for x in span(-bevel, bevel):
        h = levels[q.point(x, 19)][0]
        _screen_wall(q, x, h, eave, trim)
        if abs(x) <= 3:
            q.box(x, 1, 19, x, eave-1, 19, BEAM if abs(x) == 3 else WHITE)
    for s in _S:
        for left, right in zip(posts, posts[1:]):
            x = s*right
            q.box(x, 1, 19, x, eave-1, 19, BEAM)
            q.put(x, 1, 19, FRET)
            q.put(x, eave-2, 19, trim)
            _window(q, s, left, right, zone, style, eave)
            _bracket(q, s, right, zone, eave)
        q.box(3*s, eave-1, 19, s*bevel, eave-1, 19, ROD, 'x')
        q.box(3*s, 7, 17, 3*s, 7, 20, BEAM, 'z')
        q.put(3*s, 6, 17, LIGHT)
        q.box(3*s, 8, 17, 5*s, 8, 20, INK)
        q.box(4*s, 8, 17, 4*s, 8, 20, RIM)
        q.put(5*s, 9, 20, RIM)
        q.lamp(8*s, 7, 18, eave-1)
        q.put(2*s, 0, 11, LIGHT)
    # 无连边时保留两层门扇。抬高的封山下也能读出小一进的门檐。
    q.box(-3, -2, 19, 3, 0, 20, STEP)
    q.box(-2, 1, 19, 2, 5, 20, WOOD)
    q.box(-3, 6, 19, 3, 6, 20, ROD, 'x')
    for s in _S:
        for z in (19, 20):
            q.put(s, 3, z, FRET)
            q.post(3*s, z, 8)
            q.put(3*s, 6, z, trim)
    q.put(0, 7, 19, FRET)
    q.box(-3, 8, 17, 3, 8, 20, INK)
    q.box(-2, 9, 17, 2, 9, 20, INK)
    q.box(0, 9, 17, 0, 9, 20, RIM)
    if zone == 1:
        q.box(-3, 6, 20, 3, 6, 20, RED)
        q.box(-2, 7, 20, 2, 7, 20, DARK)
    else:
        q.box(-1, 7, 20, 1, 7, 20, trim)


def _porch(q, style, eave, bevel):
    """门檐两边借窗枋出挑。廊接在挑头，未接廊时是自带封头的临水窗台。"""
    # 最窄的削角也留到第十一格。外挑的地栿在第九格折回原有墩帽。
    shoulder = 8 if style == '殿' else 7 if eave >= 10 else 6
    for s in _S:
        q.box(9*s, -2, 13, 9*s, -2, 20, BEAM, 'z')
        q.box(9*s, -2, 20, 10*s, -2, 20, TILE)
        q.box(9*s, -1, 20, 11*s, -1, 20, BEAM, 'x')
        q.box(4*s, 0, 20, 11*s, 0, 20, BEAM, 'x')
        q.put(10*s, 0, 20, ROD, axis='z')
        q.put(10*s, 1, 20, FRET)

        # 内侧顺门楼放坡，外侧的仔角梁回挑一格。留出铎口、斜撑和上层窗。
        for i in range(6, 12):
            x = s*i
            y = 8 if i <= shoulder or i == 11 else 7
            q.put(x, y, 20, RIM if i == 11 else INK)
            if y == 8 and i in (shoulder, 11):
                q.put(x, 7, 20, INK)
            u, v = q.point(x, 20)
            if (u, y-1, v) not in q.m.blocks:
                q.put(x, y-1, 20, BEAM, axis='x')
        q.box(9*s, 6, 20, 10*s, 6, 20, BEAM, 'x')
        q.put(10*s, 5, 20, ROD, axis='z')
        if bevel > 11:
            q.put(12*s, 8, 20, INK)


# 主殿所在的屋盖序号、彩脊半长、临水檐面。虹脊止在两道明瓦之间。
_MAIN_RIDGES = {
    'first_tide':   (2, 7, 0),
    'white_breaker': (0, 8, 0),
    'sail_quay':    (1, 5, 1),
    'first_arch':   (0, 5, 0),
    'keystone':     (2, 8, 2),
    'lost_rainbow': (0, 5, 0),
}


def _main_ridge(b, design, wings, levels, bevel, trim):
    index, half, face = design
    _, cx, cz, rx, rz, peak, _ = wings[index]
    dx, dz = (half, 0) if rx > rz else (0, half)
    b.box(cx-dx, peak, cz-dz, cx+dx, peak, cz+dz, trim)

    # 只提亮正面两只翼角，沿现有衬瓦收折，留出下层木枋的暗线。
    q = b.at(rot=face)
    for s in _S:
        last = levels[q.point(s*(bevel-3), 20)][0]
        for i in range(bevel-3, bevel+1):
            x = s*i
            h = levels[q.point(x, 20)][0]
            q.box(x, min(last, h), 20, x, h, 20, RIM)
            last = h


def _shell(b, zone, variant, name):
    trim = ACCENT[zone-1]
    bevel = (14, 15, 11, 13, 12, 11, 16, 12)[zone-1] + variant % 2
    _, eave, style, *wings = _HOUSES[silhouette(name)]
    levels = {}
    for x in span(-20, 20):
        for z in span(-20, 20):
            a, c = abs(x), abs(z)
            d = max(a, c, a + c - bevel)
            if d > 20:
                continue
            levels[x,z] = _roof(x, z, d, zone, bevel, eave, style, wings)
            if d == 20:
                continue
            floor = _water(x, z, zone, variant)
            b.put(x, -1, z, (RIM if (2*x-z) % 5 else TILE) if floor in (FOAM, CYAN) else INK)
            b.put(x, 0, z, floor)
            if d >= 18:
                b.box(x, -2, z, x, -1, z, 'stone_bricks')
            if d == 19 and max(a, c) < 19:
                # 转角处玻璃也落到实台上，封至这一列自己的檐底。
                h = levels[x,z][0]
                b.box(x, 1, z, x, h-1, z, BEAM)
                if min(a,c) % 3:
                    b.put(x, 1, z, WHITE)
                    b.put(x, 2, z, trim if zone == 5 else RIM)
                    b.box(x, 3, z, x, h-2, z, PEARL if zone == 8 else MIST)
    _tiles(b, levels)
    for wing in wings:
        if wing[0] in _OPEN:
            _high_pavilion(b, levels, zone, wing)
    if name in _MAIN_RIDGES:
        _main_ridge(b, _MAIN_RIDGES[name], wings, levels, bevel, trim)

    for rot in range(4):
        q = b.at(rot=rot)
        _front(q, zone, bevel, style, eave, levels)
        # 水榭只在四个交点接地。看得到石墩、收分的墩帽和两层搭接的地梁。
        q.box(12, -3, 12, 14, -1, 14, 'stone_bricks')
        q.box(11, -2, 11, 15, -2, 15, TILE)
        q.box(-11, -2, 13, 11, -2, 13, BEAM, 'x')
        q.box(-12, -1, 12, 12, -1, 12, ROD, 'x')
        q.box(3, -2, 13, 3, -2, 18, BEAM, 'z')
        q.box(12, 0, 12, 14, 0, 14, STEP)
        q.put(13, 0, 13, FRET)
        # 内挑臂沿用原堂架的净高，不能随外檐下降侵入高台边缘。
        arm = (8, 9, 10, 8, 10, 9, 8, 9)[zone-1] + (variant % 3 == 1)
        corner = (19+bevel)//2
        top = levels[q.point(corner, corner)][0]
        q.stroke(TILE, (13,-2,13), (corner,-1,corner))
        q.box(corner, 0, corner, corner, top-1, corner, BEAM)
        q.box(corner-2, arm, corner, corner, arm, corner, ROD, 'x')
        q.box(corner, arm, corner-2, corner, arm, corner, ROD, 'z')
        q.put(corner, arm-1, corner, trim)
        _bank(q, zone, bevel, variant + 3*rot)
        _porch(q, style, eave, bevel)
    b.put(0, 0, 0, FRET)


def _gallery_roof(m, tiles, wing):
    """脊廊和两边披水分别搭瓦。坡与坡交接以低瓦为准，陡坡也逐格咬合。"""
    for (x, z), (h, tile) in tiles.items():
        low = min(tiles.get((x+dx, z+dz), (h,))[0] for dx, dz in _NEIGHBORS)
        if wing and low < h:
            m.put(x, low, z, BEAM, axis='z')
            low += 1
        for y in range(low, h):
            m.put(x, y, z, JADE if tile == JADE else INK)
        m.put(x, h, z, tile)


def _water_gallery(m, s, z, y, variant):
    """望栏下留水巷。两根栈梁托住券脚，额枋从斗口贯到对岸。"""
    end = abs(z) == 3
    x = s*10
    m.put(x, y-1, z, BEAM, axis='z')
    m.put(x, y, z, ROD, axis='z')
    m.put(x+s, y, z, WOOD)
    if end or not z:
        m.put(x+s, y+1, z, BEAM)
    else:
        m.put(x+s, y+1, z, BOARD, type='bottom')
    if not variant:
        m.put(x-s, y, z, WOOD)
    if end or (not variant and not z):
        m.box(s*4, y-1, z, x+s, y-1, z, BEAM, axis='x')
        m.box(s*4, y+6, z, x+s, y+6, z, ROD, axis='x')
        m.put(s*5, y+5, z, WOOD)
    if end:
        m.box(x, y-3, z, x, y-2, z, TILE)
        m.put(x, y+1, z, FRET)
        m.box(x, y+2, z, x, y+3, z, BEAM)
        m.put(x, y+4, z, GOLD)
        m.box(x-s, y+5, z, x+s, y+5, z, ROD, axis='x')
        m.put(x+s, y+2, z, PALE)
    elif abs(z) == 2:
        facing = 'south' if z > 0 else 'north'
        m.put(x, y-2, z, FRET)
        m.put(x+s, y-1, z, KNEE, half='top', facing=facing)
        m.put(x, y+4, z, WOOD)
        m.put(x+s, y+4, z, KNEE, half='top', facing=facing)
        m.put(x+s, y+5, z, BEAM, axis='x')
    elif not z:
        # 两盏灯一收一放，宽廊从横梁下吊灯，窄廊挂在券心。
        u = x if variant else s*7
        if not variant:
            m.put(u, y+5, z, DARK)
        m.put(u, y+4, z, LIGHT)
        m.put(u, y+3, z, BOARD, type='top')
    # 额枋和檐底搭两层，逐格上升时相邻的梁仍共面。
    m.box(x, y+5, z, x, y+6, z, BEAM, axis='z')


def tie(m, rise, variant):
    """七格过水廊。正中沿用原通道的双层地板，外廊接四面门楼的挑头。"""
    ridge, skirts = {}, {}
    for z in span(-3, 3):
        y = ((z+3)*rise+3)//6
        d = abs(z)
        frame = d == 3 or d == (1 if variant else 0)
        lift = max(0, 2-d) if variant else 0
        # 拆下窄廊的旧脊。白灰顶板、两侧落地窗与门柱各自连续，净空内不落梁。
        for x in span(-4, 4):
            for dy in (7, 8):
                m.blocks.pop((x, y+dy, z), None)
            if frame or abs(x) >= 3:
                m.put(x, y+6, z, ROD, axis='x')
            else:
                m.put(x, y+6, z, LIGHT if not x and not z else WHITE)
        for s in _S:
            x = s*4
            m.put(x, y, z, BEAM, axis='z')
            m.box(x, y+2, z, x, y+4, z, BEAM if frame else CLEAR)
            m.put(x, y+1, z, FRET if frame else PALE)
            m.put(x, y+5, z, BEAM, axis='z')
            m.box(x, y+7, z, x, y+7+lift, z, BEAM if frame else MIST)
            if d == 3:
                m.box(s*3, y+1, z, s*3, y+4, z, BEAM)
                m.put(s*3, y+5, z, GOLD)
            else:
                m.put(s*3, y+1, z, WOOD)
                if frame:
                    m.put(s*3, y+5, z, LIGHT)
            _water_gallery(m, s, z, y, variant)

        # 长脊低伏或廊心升成灯亭。门楼正脊与两坡在端面分别落到九格、八格。
        for x in span(-5, 5):
            a = abs(x)
            h = y + (9 if a <= 2 else 8) + lift + (not a and d < 3)
            ridge[x,z] = h, JADE if not a else RIM if a == 4 else INK
        # 披水顺水巷两端扬起，最高的翼角留在檐柱外。小廊回收一格滴水。
        edge = 13-variant
        for s in _S:
            for i in span(5, edge):
                curl = max(0, d+i-edge-1)
                h = y + 6 + (i <= 8 or d >= 2) + curl
                skirts[s*i,z] = h, RIM if i == edge-1 or curl == 2 else INK
    _gallery_roof(m, skirts, True)
    _gallery_roof(m, ridge, False)


# 以下尺寸均为实格。台用半宽、半深，登台方向是本地 +z，宽三的坡从前沿外开始。
def _flight(b, x, z, h, w=1):
    facing = ('south', 'west', 'north', 'east')[b.rot]
    for i in range(1, h+1):
        k = z-h+i-1
        if i > 1:
            b.box(x-w, 1, k, x+w, i-1, k, TILE)
        for u in span(x-w, x+w):
            b.put(u, i, k, 'polished_andesite_stairs', facing=facing)


def _terrace(b, x, z, w, d, h, cap=WOOD, *, stairs=(0,), hollow=False):
    if hollow:
        for s in _S:
            for t in _S:
                b.post(x+s*w, z+t*d, h-1)
            b.box(x+s*w, h-1, z-d, x+s*w, h-1, z+d, ROD, 'z')
    elif h > 1:
        b.box(x-w, 1, z-d, x+w, h-1, z+d, TILE)
    b.box(x-w, h, z-d, x+w, h, z+d, cap)
    for s in _S:
        b.box(x-w, h, z+s*d, x+w, h, z+s*d, STEP)
        b.put(x+s*w, h, z-d, LIGHT)
    for u in stairs:
        _flight(b, x+u, z-d, h)


def _bridge(b, x, start, end, h=6, broken=False):
    """两坡都能上。断桥的低处留给穿堂，檐钉的白色断茬提示起跳位置。"""
    for s in _S:
        a, c = (start, -3) if s < 0 else (3, end)
        if not broken:
            a, c = (start, 0) if s < 0 else (1, end)
        b.box(x-2, h, a, x+2, h, c, WOOD)
        u = start if s < 0 else end
        if s < 0:
            _flight(b, x, start, h)
        else:
            _flight(b.at(x, end, 2), 0, 0, h)
        for dx in (-2, 2):
            b.box(x+dx, h, a, x+dx, h, c, ROD, 'z')
            b.post(x+dx, u, h-1)
            b.put(x+dx, h+1, u, FRET)
            b.put(x+dx, h+2, u, LIGHT)
            if broken:
                b.box(x+dx, h, 2*s, x+dx, h, 3*s, PALE)
                b.box(x+dx, h-1, 3*s, x+dx, h-1, 5*s, DARK)
                b.stroke(BEAM, (x+dx, 2, u), (x+dx, h-1, 5*s))


def _pavilion(b, x, z, w=3, base=0, color=RIM):
    for i in _S:
        for j in _S:
            b.post(x+i*(w-1), z+j*(w-1), base+5, base)
            b.put(x+i*w, base+7, z+j*w, color)
        b.box(x-w, base+5, z+i*(w-1), x+w, base+5, z+i*(w-1), ROD, 'x')
    for k, tile in enumerate((INK, color, INK)):
        d = w-k
        b.box(x-d, base+6+k, z-d, x+d, base+6+k, z+d, tile)
    b.put(x, base+5, z, LIGHT)
    b.put(x, base+9, z, GOLD)


def _screen(b, x, z, w=3, h=5, color=RIM):
    for i in span(-w, w):
        b.box(x+i, 1, z, x+i, h, z, WHITE)
        b.put(x+i, 1, z, WOOD)
        b.put(x+i, 2 + (i+7) % 3, z, color)
        b.put(x+i, h, z, DARK)
    for s in _S:
        b.post(x+s*w, z, h+1)
        b.put(x+s*w, h+2, z, color)


def _portal(b, x, z, r=4, color=RIM):
    """圆月门，最窄处五格。"""
    for y in span(1, 2*r+1):
        mid = y-r
        width = max(3 if y <= 5 and r > 3 else 2 if y <= 5 else 0,
                    round((max(0, r*r-mid*mid))**.5))
        for s in _S:
            b.box(x+s*(width+1), y, z, x+s*(r+1), y, z, WHITE)
            b.put(x+s*(width+1), y, z, color)
    b.box(x-r-2, 2*r+2, z, x+r+2, 2*r+2, z, INK)
    b.box(x-1, 2*r, z, x+1, 2*r+1, z, color)
    b.put(x, 2*r+1, z, LIGHT)


def _steps(b, x, z, w, h):
    """层层收边的潮阶，从正面和两侧都能登顶。"""
    for i in range(h):
        edge = w-i
        b.box(x-edge, i+1, z+i, x+edge, i+1, z+h+3, STEP if i % 2 else PALE)
        for s in _S:
            b.box(x+s*edge, i+1, z+i, x+s*edge, i+1, z+h+3, RED)
            b.put(x+s*edge, i+1, z+i, LIGHT)


def _tree(b, x, z, h=9, spread=3):
    """干身偏折，分枝探过水面，叶冠用持久叶。"""
    b.box(x, 1, z, x, h-3, z, BEAM)
    for i, (u, v) in enumerate(((1, 0), (0, -1), (-1, 0), (0, 1), (0, 0))):
        y = h-3 + i//2
        X, Z = x+u*(spread-1), z+v*(spread-1)
        b.stroke(BEAM, (x, y-2, z), (X, y, Z))
        for a in span(-2, 2):
            for c in span(-2, 2):
                if a*a+c*c <= 5 and max(abs(X+a-x), abs(Z+c-z)) <= spread:
                    b.put(X+a, y+1, Z+c, LEAF, persistent='true')
                    if abs(a)+abs(c) <= 1:
                        b.put(X+a, y+2, Z+c, LEAF, persistent='true')
        if i % 2:
            b.put(X, y-1, Z, LIGHT)
        if u or v:
            b.stroke(BEAM, (x, 3, z), (x+u, 1, z+v), (x+u*(spread-1), 1, z+v*(spread-1)))


def _mooring(b, x, z, sail=False):
    """两头翘起的舢板。"""
    b.box(x-1, 1, z-3, x+1, 1, z+3, DARK)
    for s in _S:
        b.box(x+s, 2, z-3, x+s, 2, z+3, WOOD)
        b.box(x, 2, z+s*3, x, 2, z+s*4, ROD, 'z')
        b.put(x, 3, z+s*4, GOLD)
    if sail:
        b.box(x, 2, z, x, 10, z, BEAM)
        b.box(x-2, 9, z, x+2, 9, z, ROD, 'x')
        for y in range(4, 9):
            b.box(x-2, y, z+(y in (5,6,7)), x+2, y, z+(y in (5,6,7)), MIST if y == 4 else WHITE)
    else:
        b.box(x-1, 2, z-1, x+1, 2, z-1, STEP)
        b.put(x, 3, z-1, LIGHT)


# 房间索引按用途分配，前六种成对抽取，其余六场各有独立构图。
POOLS = {'tide_gate': ('first_tide',)}
LABELS = {'first_tide': '初潮三阙'}
_RECIPES = {}


def _district(zone, *entries):
    def register(draw):
        for i, entry in enumerate(entries):
            name, label = entry.split()
            role = _MODES[i//2 if i < 6 else i-3]
            pool = _PREFIX[zone-1] + '_' + role
            POOLS[pool] = POOLS.get(pool, ()) + (name,)
            LABELS[name] = label
            _RECIPES[name] = (zone, i, draw)
        return draw
    return register


# 南 · 从三道逐次抬升的朱阙，走到一整面越过丹墀的浪。
def _arch(b, z, w, h):
    for s in _S:
        b.post(s*w, z, h, shaft=RED)
        b.box(s*w-1, h-1, z, s*w+1, h-1, z, GOLD)
        b.box(s*w, h+2, z, s*(w+2), h+2, z, RIM)
        b.put(s*(w+2), h+3, z, INK)
    b.box(-w-1, h, z, w+1, h, z, ROD, 'x')
    b.box(-w-2, h+1, z-1, w+2, h+1, z+1, INK)
    b.box(-w+1, h+2, z, w-1, h+2, z, RED)
    b.put(0, h-1, z, LIGHT)


def _breaker(b, z):
    # 浪背三层蓝，浪尖向庭心反卷，白沫与缺口投影在池床。
    for x in span(-14, 14):
        crest = 10 + round(3*cos((x+3)/4)) + (abs(x) >= 12)
        for k in range(3):
            y = crest + k
            b.box(x, 6, z-k, x, y, z-k, (RIM, CYAN, FOAM)[k])
            b.put(x, y+1, z-k, WHITE if k == 2 else MIST)
            b.put(x, 0, z-k, FOAM if abs(x) > 2 else STEP)
        b.box(x, crest+2, z-4, x, crest+2, z-3, MIST)
        b.box(x, crest+1-(x%3 == 0), z-4, x, crest+1, z-4, WHITE)
        if x % 4 == 0:
            b.put(x, 6, z-2, LIGHT)
    for s in _S:
        b.box(14*s, 1, z-2, 14*s, 6, z, CYAN)
        b.stroke(WHITE, (14*s, 5, z-3), (12*s, 2, z-2), (11*s, 1, z-1))


def _gate(b):
    for i, z in enumerate((-11, -2, 8)):
        _arch(b, z, 4+2*i, 7+2*i)
    for s in _S:
        _steps(b, s*11, 4, 5, 3)
        _tree(b, s*12, -10, 11, 4)
        _pavilion(b, s*11, 9, 3, 3, RED)
        b.box(s*5, 0, -13, s*6, 0, -3, CYAN)
    return [], [(-11, 3, 9), (11, 3, 9)]


@_district(1, 'red_ingress 绛柱迎潮道', 'foam_bank 沫白长堤',
           'tide_rule 量潮楼', 'painted_piers 丹槛水榭', 'high_mark 满潮石台', 'ebb_dock 退水埠',
           'sandbars 逐沙三洲', 'split_stand 遮潮双阙', 'tall_banks 错岸高堤',
           'square_dais 四方拜台', 'nine_rises 九级潮阶', 'white_breaker 一线潮生阙')
def _surge(b, i):
    if i < 6:
        if i == 0:
            for z in (-12, -6, 5, 11):
                _arch(b, z, 5, 7+abs(z)//5)
            for s in _S:
                _tree(b, s*12, 9*s)
        elif i == 1:
            for s in _S:
                _steps(b.at(rot=1), s*9, 4, 6, 4)
                _mooring(b, 10, s*8)
        elif i == 2:
            for s in _S:
                _terrace(b, s*10, 10, 4, 3, 4, PALE)
                _pavilion(b, s*10, 10, base=4, color=RED)
                for j in range(3):
                    x = s*(6+j*4)
                    b.post(x, -9, 7+j*2, shaft=RED)
                    for y in range(2, 7+j*2, 2):
                        b.put(x, y, -8, PALE if y < 6 else CYAN)
            return [], [(10, 4, 10)]
        elif i == 3:
            for q in (b, b.at(rot=2)):
                _pavilion(q, 11, 10, 4, color=RED)
                _screen(q, -10, 9, 5, color=RED)
        elif i == 4:
            _steps(b, 10, 4, 7, 5)
            _arch(b, 11, 5, 10)
            _tree(b, -10, -8, 12, 5)
            return [], [(11, 5, 11), (-13, -12)]
        else:
            for s in _S:
                _mooring(b, s*9, -10, s == 1)
                _steps(b, s*11, 5, 4, 2)
            return [], [(11, 2, 9), (-11, 2, 9)]
        return [], [(14, -14)]
    if i == 6:
        for x, z, h in ((-9, 5, 2), (11, 6, 3), (8, -13, 1)):
            _steps(b, x, z, 4, h)
        return [(-5,-6), (9,-4), (-9,2,9), (11,3,11), (-13,-9), (8,1,-10)], [(-15,13)]
    if i == 7:
        for q in (b, b.at(rot=2)):
            _arch(q, 7, 5, 8)
            _screen(q, -10, 6, 5, 5, RED)
            _screen(q, 8, 12, 4, 6, RED)
        return [(-9,10), (9,-10), (8,7), (-8,-7), (-14,-11), (14,11)], [(-12,15)]
    if i == 8:
        _steps(b, -10, 4, 6, 5)
        _steps(b.at(rot=2), -9, 5, 6, 3)
        _arch(b.at(rot=1), 6, 4, 8)
        return [(-10,5,11), (9,3,-10), (-6,-8), (11,5), (-12,-3), (6,12)], [(14,13)]
    if i == 9:
        for rot in range(4):
            q = b.at(rot=rot)
            _steps(q, 9, 6, 5, 3)
            q.box(3, 1, 6, 3, 5, 7, RED)
            q.box(3, 6, 6, 3, 6, 7, LIGHT)
        return [(0,10), (-10,0), (0,-10), (10,0), (9,3,11), (-9,3,-11)], [(-14,13)]
    if i == 10:
        _steps(b, -10, 4, 7, 5)
        _steps(b, 10, 4, 7, 4)
        _arch(b, -8, 8, 11)
        _arch(b, -13, 5, 8)
        return [(0,-10), (-10,5,11), (10,4,10), (-11,-5), (11,-5), (0,9)], [(-14,-12), (14,-12)]
    _breaker(b, 10)
    for s in _S:
        _steps(b.at(rot=2), s*10, 4, 6, 4)
    return [(0,11), (10,4,-10), (-10,4,-10), (-8,5), (8,5), (0,-12), (12,-1), (-12,-1)], [(-10,14), (10,14)]


# 东南 · 桥上的直线在桥下消失。断口均可从两端的台阶重新登桥。
def _bow(b, z, broken):
    for x in span(-15, 15):
        if broken and -2 <= x <= 1:
            continue
        y = 14 - round(10*(x/15)**2)
        b.box(x, y-2, z-1, x, y, z+1, TILE)
        b.put(x, y, z, PALE)
        for s in _S:
            b.put(x, y-2, z+s, RIM)
            if x % 3 == 0:
                b.put(x, y+1, z+s, WOOD)
                b.put(x, y+2, z+s, LIGHT)
    for s in _S:
        b.box(s*15, 1, z-1, s*16, 4, z+1, 'stone_bricks')
        if broken:
            b.stroke(ROD, (5*s, 11, z), (5*s, 9, z), (2*s, 8, z))
            b.put(2*s, 7, z, LIGHT)


@_district(2, 'sail_quay 迎帆泊岸', 'first_arch 半虹渡',
           'stilt_repair 补桩庐', 'twin_berth 双舟接舷', 'keel_house 旧龙骨', 'ferry_loft 候渡桥屋',
           'mudflat 搁浅船阵', 'blind_piers 侧伏桥墩', 'split_spans 缺口对射',
           'keystone 桥心望柱', 'scissor 两桥剪水', 'lost_rainbow 长虹坠涧')
def _span(b, i):
    if i < 6:
        if i == 0:
            _mooring(b, -11, -8, True)
            _mooring(b, -8, 9)
            _bridge(b, 9, -9, 9)
        elif i == 1:
            _bow(b, 5, True)
            _mooring(b.at(rot=1), -9, 8)
        elif i == 2:
            for q in (b, b.at(rot=2)):
                _pavilion(q, 11, 10, 4)
                for j in range(4):
                    q.box(5+j*2, 1, -13, 5+j*2, 2+j, -12, BEAM)
                    q.box(6, 1, -9+j, 13-j, 1, -9+j, ROD, 'x')
        elif i == 3:
            for s in _S:
                _mooring(b, s*7, 9, s < 0)
                _mooring(b, s*12, 9, s > 0)
            _pavilion(b, -10, -10)
        elif i == 4:
            for s in _S:
                b.box(s*10, 1, -15, s*10, 1, -3, DARK)
                for k in range(4):
                    z = -13 + 3*k
                    b.stroke(ROD, (s*6, 4, z), (s*8, 1, z), (s*12, 1, z), (s*14, 4, z))
                _mooring(b, s*10, 9)
            return [], [(-6,6), (6,6)]
        else:
            _bridge(b, -9, -9, 9, broken=True)
            _pavilion(b, 9, -9, 4)
            return [], [(-9,6,5), (9,-9)]
        return [], [(11,10) if i == 2 else (14,13)]
    if i == 6:
        for x, z, turn in ((8,9,0), (-10,-7,0), (9,10,1), (-8,10,2)):
            _mooring(b.at(rot=turn), x, z, x == 8)
        return [(-5,-8), (5,7), (12,-4), (-11,5), (13,11), (-5,-13)], [(14,-14)]
    if i == 7:
        _bridge(b, 7, -10, 10)
        for z in (-11, -5, 6, 12):
            b.box(-11, 1, z-1, -8, 6, z+1, 'stone_bricks')
            b.box(-12, 7, z-1, -7, 7, z+1, WOOD)
        return [(-14,-8), (-14,9), (11,6), (11,-7), (-5,8), (7,6,-5)], [(14,13)]
    if i == 8:
        for s in _S:
            _bridge(b, s*9, -9, 9, broken=True)
        return [(9,6,-5), (-9,6,5), (-9,6,-6), (9,6,6), (-5,-10), (5,10)], [(14,8)]
    if i == 9:
        _bridge(b.at(rot=1), -8, -8, 8)
        _bow(b, 8, False)
        for s in _S:
            b.post(s*5, 5, 9)
        return [(0,-8), (-9,0), (9,0), (0,11), (-5,6,-8), (5,6,-8)], [(13,13)]
    if i == 10:
        _bridge(b, -8, -9, 9)
        # 断面止在第一座桥外，第二座从东边单坡上来。
        _terrace(b.at(rot=1), 8, -9, 2, 2, 6, hollow=True)
        b.box(-5, 6, 6, 7, 6, 10, WOOD)
        _mooring(b, 10, -10, True)
        return [(-8,6,0), (9,6,8), (-8,6,7), (8,4), (-4,-9), (11,-4)], [(-13,-11), (14,13)]
    _bow(b, 4, True)
    _bridge(b, -9, -9, 9, broken=True)
    _bridge(b, 9, -9, 9, 7, True)
    return [(0,-11), (9,7,7), (-9,6,-6), (9,7,-6), (-9,6,7), (-5,1), (5,-1)], [(-14,-11), (14,-11)]


# 东 · 盘根组成可绕过的墩和抬起的门。大树连理在庭心上空。
def _root(b, x, z, h=7):
    b.box(x-1, 1, z-1, x+1, h, z+1, BEAM)
    for s in _S:
        b.stroke(ROD, (x, h, z+s), (x+s*2, 3, z+s), (x+s*3, 1, z+s*3))
        b.box(x+s, 1, z-s*2, x+s, 1, z-s*3, MOSS)
        b.put(x+s, h-2, z-s, LIGHT)
    b.box(x-1, h+1, z-1, x+1, h+1, z+1, ROD)


def _crown(b, x, y, z, r):
    for u in span(-r, r):
        for v in span(-r, r):
            d = hypot(u, v)
            if d > r+.35*sin(u*3+v):
                continue
            for k in range(1 + (d < r-1) + (d < r-2)):
                b.put(x+u, y+k, z+v, LEAF, persistent='true')
            if d > r-1 and (u+2*v) % 7 == 0:
                b.put(x+u, y-1, z+v, LEAF, persistent='true')
                b.put(x+u, y-2, z+v, LIGHT)


def _joined(b):
    for q in (b, b.at(rot=2)):
        _root(q, -10, 7, 10)
        for dx in (-1, 0, 1):
            for dz in (0, 1):
                q.stroke(BEAM, (-10+dx, 8, 7+dz), (-8+dx, 11, 6+dz),
                         (-4+dx, 13, 3+dz), (dx, 15, dz))
        q.stroke(ROD, (-9,9,7), (-7,12,10), (1,13,10), (7,11,9))
        q.stroke(BEAM, (-10,8,7), (-12,10,2), (-11,12,-5))
        _crown(q, -10, 13, -4, 5)
        _crown(q, 5, 13, 9, 5)
        _crown(q, -5, 14, 6, 5)
        _terrace(q, 9, 11, 3, 2, 6, hollow=True)
    _crown(b, 0, 16, 0, 6)


@_district(3, 'root_tunnel 根拱幽径', 'tree_isles 四株浅洲',
           'seed_lodge 育籽水庐', 'shade_deck 绿荫走阁', 'stump 旧桩年轮', 'graft 嫁枝高圃',
           'saplings 新林试步', 'buttress 板根暗径', 'birdwalk 双栖枝廊',
           'root_knot 四根盘石', 'felled 倒木为梁', 'confluence 连理通天木')
def _bough(b, i):
    if i < 6:
        if i == 0:
            for z in (-9, 9):
                for s in _S:
                    _tree(b, s*8, z, 11, 4)
                    b.stroke(BEAM, (s*8, 6, z), (s*5, 8, z), (0, 10, z))
                _crown(b, 0, 11, z, 4)
        elif i == 1:
            for j in range(4):
                q = b.at(rot=j)
                _tree(q, 7+j*2, 8, 8+j, 4)
                q.box(4, 0, 4, 13, 0, 11, MOSS)
        elif i == 2:
            _pavilion(b, -10, -9, 4, color=MOSS)
            for x in (6, 12):
                for z in (-11, -5, 6, 12):
                    _tree(b, x, z, 6+(x+z)%3, 2)
            return [], [(-10,-9)]
        elif i == 3:
            _bridge(b, -7, -9, 9)
            _tree(b, -13, 7, 13, 4)
            _tree(b, 8, -7, 10, 5)
        elif i == 4:
            for x, z, h in ((-8,-10,3), (-11,7,5), (10,7,2)):
                _root(b, x, z, h)
            _tree(b, 10, -9, 12, 5)
            return [], [(-12,-6), (6,11)]
        else:
            _terrace(b, 10, 10, 5, 3, 5, MOSS)
            for x in (6, 14):
                b.post(x, 12, 12, 5)
            b.box(6, 12, 12, 14, 12, 12, BEAM, 'x')
            _crown(b, 10, 13, 11, 4)
            _tree(b, -9, -7, 12, 5)
            return [], [(10,5,11), (-13,8)]
        return [], [(-14,-13)]
    if i == 6:
        for x, z in ((6,5), (13,10), (9,-10), (-8,-6), (-12,8)):
            _tree(b, x, z, 8, 2)
        return [(-5,5), (6,-5), (12,4), (-13,-8), (5,11), (-7,12)], [(-14,13)]
    if i == 7:
        for q in (b, b.at(rot=2)):
            _root(q, 7, 6)
            _tree(q, -11, 11, 12, 4)
            q.stroke(BEAM, (7,6,6), (10,6,6), (14,2,6), (15,1,5))
        return [(10,11), (-10,-11), (-5,10), (5,-10), (12,-5), (-12,5)], [(14,12)]
    if i == 8:
        for q in (b, b.at(rot=2)):
            _terrace(q, 9, 12, 5, 3, 6, hollow=True)
            _tree(q, 14, 5, 13, 4)
            _root(q, -8, 8, 4)
        return [(9,6,12), (-9,6,-12), (5,-6), (-5,6), (11,-13), (-11,13)], [(14,-8)]
    if i == 9:
        for j in range(4):
            q = b.at(rot=j)
            _root(q, 8, 7, 6+j)
            q.stroke(BEAM, (8,6,7), (8,9,3), (8,8,-5), (8,6,-7))
        return [(0,11), (11,0), (-11,0), (0,-11), (-13,8), (13,-8)], [(12,14)]
    if i == 10:
        _bridge(b, 6, -9, 9)
        b.box(4, 6, -9, 8, 6, 9, BEAM, 'z')
        b.stroke(ROD, (4,5,6), (5,4,7), (8,4,7), (11,1,8))
        _root(b, -9, -9, 5)
        _tree(b, -9, 9, 12, 5)
        return [(6,6,0), (-8,3), (-5,-4), (12,-8), (6,6,-6), (6,6,6)], [(-14,-10), (13,12)]
    _joined(b)
    return [(0,12), (9,6,11), (-9,6,-11), (-5,10), (5,-10), (0,-12), (13,4), (-13,-4)], [(14,11), (-14,-11)]


# 东北 · 透过圆门看似正对，第二扇入口已偏出半个开间。
def _fan(b, z, w=12):
    # 扇钉、七根扇骨与折纸分层。伞缘向两侧逐次降低。
    for x in span(-w, w):
        top = 15 - round(6*(x/w)**2)
        bottom = 6 + abs(x)//4
        k = z - (abs(x)//2 % 2)
        b.box(x, bottom, z-1, x, bottom, z, DARK)
        b.box(x, bottom, z, x, top, z, MIST)
        b.box(x, bottom, k, x, top, k, WHITE if k == z else MIST)
        b.put(x, top, k, RED)
        b.put(x, bottom, k, ACCENT[3])
    for j in range(-3, 4):
        b.stroke(DARK, (0, 6, z-2), (j*w//3, 15-round(6*(j/3)**2), z-2))
    b.put(0, 6, z-3, LIGHT)
    for s in _S:
        b.post(s*w, z, 10, shaft=RED)


@_district(4, 'reed_screen 芦影屏', 'waning 双缺月',
           'dye_room 晾绢台', 'paper_fan 展扇轩', 'blind_bay 隐榻', 'needle_eye 穿针阁',
           'zigzag 之字短屏', 'parallax 月移三门', 'peeking 隔岸穿窗',
           'pinwheel 回风折扇', 'keyhole 叠景窄镜', 'seven_ribs 七骨开天扇')
def _silk(b, i):
    if i < 6:
        if i == 0:
            for j in range(4):
                _screen(b.at(rot=j), 9, 5+2*j, 5, 5, MOSS)
            _tree(b, 12, -5)
        elif i == 1:
            _portal(b, -2, -9, 5)
            _portal(b, 2, 9, 5)
            _tree(b, 11, -9)
            _tree(b, -11, 9)
        elif i == 2:
            for q in (b, b.at(rot=2)):
                for z in (5, 12):
                    for x in (4, 15):
                        q.post(x, z, 8)
                    q.box(4, 8, z, 15, 8, z, ROD, 'x')
                    for x in (5, 9, 13):
                        q.box(x, x%4+2, z, x+1, 7, z, MIST if z == 5 else PEARL)
                        q.put(x, x%4+1, z, RED)
        elif i == 3:
            _fan(b, 8)
            for s in _S:
                _pavilion(b, s*10, -9, color=ACCENT[3])
        elif i == 4:
            for q in (b, b.at(rot=2)):
                _screen(q, 9, 8, 5, 6, PINK)
                _screen(q.at(6, 12, 1), 0, 0, 4, 5, RED)
                q.box(9, 1, 14, 13, 1, 15, WOOD)
            return [], [(11,1,14), (-11,1,-14)]
        else:
            for z, x in ((-11, 7), (-5, 9), (6,-7), (12,-9)):
                _portal(b, x, z, 3)
            return [], [(11,-14), (-11,15)]
        return [], [(-14,13)]
    if i == 6:
        for x, z in ((7,5), (10,11), (-8,-5), (-11,-11), (-8,9)):
            _screen(b, x, z, 3, 4, ACCENT[3])
        return [(7,8), (-8,-8), (-6,5), (9,-4), (14,7), (-10,13)], [(14,-12)]
    if i == 7:
        for x, z in ((-2,-11), (2,-5), (-2,8)):
            _portal(b, x, z)
            _screen(b, -10 if x > 0 else 10, z, 4, 6, RED)
        return [(10,-7), (-10,-9), (8,12), (-9,4), (0,-8), (0,12)], [(-12,14)]
    if i == 8:
        for q in (b, b.at(rot=2)):
            _terrace(q, 9, 12, 5, 3, 3, stairs=(3,))
            _portal(q, 8, 7, 4, RED)
            _screen(q, -10, 9, 4, 5, PINK)
        return [(8,3,12), (-8,3,-12), (6,-5), (-6,5), (-12,13), (12,-13)], [(13,3,14)]
    if i == 9:
        for rot in range(4):
            q = b.at(rot=rot)
            _screen(q, 7, 5, 4, 5, RED)
            _screen(q.at(11,9,1), 0, 0, 4, 6, PINK)
        return [(0,10), (10,0), (0,-10), (-10,0), (7,10), (-7,-10)], [(14,12)]
    if i == 10:
        for q in (b, b.at(rot=2)):
            _portal(q, 1, 6, 5)
            _portal(q, -2, 13, 4)
            _screen(q.at(10,8,1), 0, 0, 5, 7, ACCENT[3])
        return [(0,10), (0,-10), (14,6), (-14,-6), (6,-8), (-6,8)], [(14,-12), (-14,12)]
    _fan(b, 10)
    for q in (b, b.at(rot=2)):
        _portal(q.at(7, 0, 1), 0, 0, 4, RED)
        _screen(q, -10, 6, 4, 5, ACCENT[3])
    return [(0,-12), (11,0), (-11,0), (9,7), (-9,-7), (-8,11), (8,-11)], [(-14,-12), (14,12)]


# 北 · 对称轮廓，虚实相反。白岸的高点在黑岸往往是一条能钻过去的空廊。
def _twin_tower(b, x, z, dark):
    shell, light = (INK, PALE) if dark else (PALE, INK)
    for n in range(3):
        y, w = 1 + n*4, 3-n
        b.box(x-w+1, y, z-w+1, x+w-1, y+2, z+w-1, shell)
        for s in _S:
            b.put(x, y+1, z+s*(w-1), LIGHT)
            b.put(x+s*(w-1), y+1, z, MIST)
            for t in _S:
                b.put(x+s*w, y+4, z+t*w, light)
        b.box(x-w, y+3, z-w, x+w, y+3, z+w, light)
    b.put(x, 13, z, GOLD)


def _carp(b, dark):
    """一尾占半周。脊背、双鳍、金眼和分开的尾叶，池中反色。"""
    body, fin = (INK, PALE) if dark else (PALE, INK)
    for j in range(23):
        t = (j-11)*.116
        x, z = round(10*sin(t)), round(10*cos(t))
        w = (1,2,2,3,3,3,3,3,3,2,2,2,2,2,1,1,1,1,1,1,0,0,0)[j]
        y = 10 + round(1.5*sin(2*t))
        for u in span(-w, w):
            for v in span(-w, w):
                if u*u+v*v > w*w+1:
                    continue
                b.box(x+u, y-(w >= 2), z+v, x+u, y+1, z+v, body)
                if min(abs(x+u), abs(z+v)) > 2:
                    b.put(x+u, 0, z+v, fin)
        if j in (4, 12, 17):
            b.suspend(x, y+1, z)
    for s in _S:
        b.stroke(fin, (9,11,5), (10+2*s,12,3), (10+3*s,12,0))
        b.stroke(fin, (-4,9,9), (-2,9,9+s*3), (1,9,9+s*4))
    b.put(-10, 8, 6, GOLD)
    b.put(-10, 7, 6, LIGHT)
    b.put(-10, 0, 6, LIGHT)


@_district(5, 'ink_stones 分墨砚池', 'mirror_path 水镜夹道',
           'tower_pair 阴阳塔院', 'shadow_study 照壁轩', 'missing_tile 缺玉堂', 'dark_ledge 玄台侧库',
           'split_pool 玄白两滩', 'hidden_pair 背镜伏廊', 'unequal 高下相倾',
           'twin_eyes 双眼守中', 'hollow_twin 双塔虚实阵', 'two_carp 双鲤抱一坛')
def _mirror(b, i):
    for s in _S:
        for x in range(4, 16):
            z = round(8+2*sin(x/3))
            b.box(s*x, 0, -z, s*x, 0, z, INK if s < 0 else PALE)
            for k in (-3, 0, 3):
                b.put(s*x, 0, k, MIST if s < 0 else CYAN)
    if i < 6:
        for s in _S:
            tile = INK if s < 0 else PALE
            if i == 0:
                for x, z, h in ((6,7,2), (9,8,6), (12,6,4), (12,-9,8)):
                    b.box(s*x, 1, z, s*x+s, h, z+1, tile)
                    b.put(s*x, h+1, z, GOLD)
            elif i == 1:
                _portal(b.at(8*s,0,1), 0, 0, 5, tile)
                b.box(12*s, 1, -12, 12*s, 8, -4, MIST)
                b.box(12*s, 9, -12, 12*s, 9, -4, tile)
            elif i == 2:
                _twin_tower(b, 9*s, 8, s < 0)
                _tree(b, 11*s, -10)
            elif i == 3:
                _pavilion(b, s*10, -9, 4, color=tile)
                _screen(b, s*10, 8, 5, 6, tile)
                b.box(s*6, 2, 9, s*14, 5, 9, MIST)
            elif i == 4:
                _portal(b, 9*s, 7, 4, tile)
                b.box(7*s, 0, 12, 11*s, 0, 14, tile)
                if s > 0:
                    b.put(9, 0, 13, GOLD)
            else:
                _terrace(b, 10*s, 11, 4, 3, 5, tile)
                _tree(b, s*12, -9, 11)
        if i == 5:
            return [], [(10,5,11), (-10,5,11)]
        return [], [(-9,13), (9,13)]
    if i == 6:
        for s in _S:
            for z in (-9, 9):
                b.box(7*s, 1, z-2, 11*s, 1, z+2, PALE if s < 0 else INK)
                b.post(s*12, z, 7, shaft=INK if s < 0 else WHITE)
        return [(-9,1,9), (9,1,9), (9,1,-9), (-9,1,-9), (8,0), (-8,0)], [(14,12)]
    if i == 7:
        for s in _S:
            x = 8*s
            for z in (-9, 9):
                b.box(x, 1, z-4, x, 6, z+4, MIST if z*s > 0 else TILE)
                b.box(x, 7, z-5, x, 7, z+5, GOLD)
                b.post(x, z-4, 7)
                b.post(x, z+4, 7)
        return [(12,-8), (-12,8), (12,8), (-12,-8), (5,-7), (-5,7)], [(12,14)]
    if i == 8:
        _terrace(b, -9, 12, 5, 3, 6, INK, hollow=True)
        _terrace(b, 9, 10, 5, 3, 2, PALE)
        for s in _S:
            _twin_tower(b, s*10, -9, s > 0)
        return [(-9,6,12), (9,2,10), (-11,12), (5,-7), (-5,-7), (11,-3)], [(-13,-14)]
    if i == 9:
        for s in _S:
            _portal(b.at(9*s,0,1), 0, 0, 5, INK if s < 0 else WHITE)
            for z in (-10, 10):
                _screen(b, 8*s, z, 4, 5, WHITE if s < 0 else INK)
        return [(13,0), (-13,0), (0,10), (0,-10), (6,6), (-6,-6)], [(12,14)]
    if i == 10:
        for s in _S:
            _twin_tower(b, 10*s, 9, s < 0)
            _terrace(b.at(rot=2), 10*s, 12, 4, 3, 6, INK if s > 0 else PALE,
                     stairs=(-2,2), hollow=s > 0)
        return [(0,11), (-10,6,-12), (10,6,-12), (-8,-12), (-5,5), (5,5)], [(-13,14), (13,14)]
    for s in _S:
        _carp(b.at(rot=0 if s == 1 else 2), s == 1)
        _screen(b, s*10, -8, 5, 5, INK if s < 0 else PALE)
        _terrace(b, 10*s, 10, 4, 3, 3, PALE if s < 0 else INK)
    return [(0,-12), (10,3,10), (-10,3,10), (-10,-12), (10,-12), (0,12), (8,-3), (-8,-3)], [(13,3,12), (-13,3,12)]


# 西北 · 风岫。外檐悬小铎，大钟口的亮圈在地面重现。
def _bell(b, x, z, base, r):
    for k in range(r+2):
        w = max(1, r-(k+1)//3)
        for u in span(-w, w):
            for v in span(-w, w):
                d = hypot(u, v)
                if w-1 <= d <= w+.55 or k == r+1 and d <= w:
                    band = k in (0, 2, r+1)
                    b.put(x+u, base+k, z+v, RIM if k == 0 else GOLD if band else ACCENT[5])
                if k == 0 and round(d) == r:
                    b.put(x+u, 0, z+v, GOLD)
                if k == 3 and round(d) == w and (u*v == 0 or abs(u) == abs(v)):
                    b.put(x+u, base+k, z+v, LIGHT)
    b.box(x, base-1, z, x, base+r+2, z, DARK)
    b.put(x, base-1, z, LIGHT)


def _clapper(b, x, z, y):
    b.box(x-4, y, z, x+4, y+1, z+1, ROD, 'x')
    for s in _S:
        b.box(x+s*3, y, z, x+s*3, y+1, z+1, GOLD)
        b.box(x+s*3, y+2, z, x+s*3, 12, z, DARK)
    b.box(x-5, 12, z, x+5, 12, z, BEAM, 'x')
    for s in _S:
        b.suspend(x+s*3, 12, z)


def _rack(b, x, z, level):
    for s in _S:
        b.post(x+4*s, z, level+5)
    b.box(x-5, level+5, z, x+5, level+5, z, ROD, 'x')
    _bell(b, x, z, level, 2)


@_district(6, 'wind_bells 风铎长廊', 'bronze_rail 悬磬曲槛',
           'striker 悬木堂', 'echo_lodge 听风阁', 'casting 铸钟坞', 'beam_loft 穿枋台',
           'clapper_row 叩钟短兵', 'bronze_shade 铜影伏兵', 'bell_towers 隔阁鸣铎',
           'sound_well 四响钟井', 'counterweight 错槌高架', 'daybreak 破晓洪钟')
def _chime(b, i):
    if i < 6:
        if i == 0:
            for z in (-12, -6, 6, 12):
                b.box(-12, 10, z, 12, 10, z, ROD, 'x')
                for x in (-12, 12):
                    b.post(x, z, 10)
                for x in (-8, -4, 4, 8):
                    _bell(b, x, z, 6, 1)
        elif i == 1:
            for j in range(4):
                _rack(b.at(rot=j), 9, 7+j, 3+j)
        elif i == 2:
            _rack(b, -8, 8, 5)
            _clapper(b, 5, 8, 5)
            _pavilion(b, 10, -10, 4, color=GOLD)
        elif i == 3:
            _bridge(b.at(rot=1), 9, -10, 10)
            _rack(b, 10, -9, 4)
            _tree(b, 11, 10)
        elif i == 4:
            for x, z, r in ((-9,8,4), (-8,-8,3), (10,6,3)):
                _bell(b, x, z, 1, r)
            return [], [(11,-9), (-14,-9)]
        else:
            _terrace(b, -10, 11, 5, 3, 6, hollow=True)
            _rack(b, 9, 10, 5)
            _clapper(b, 9, -9, 4)
            return [], [(-10,6,11), (14,-13)]
        return [], [(-13,14)]
    if i == 6:
        for s in _S:
            _clapper(b, 9*s, 6*s, 2)
            _rack(b, -9*s, 10*s, 5)
        return [(-7,4), (7,-4), (-10,-10), (10,10), (13,2), (-13,-2)], [(13,-14)]
    if i == 7:
        for x, z in ((-9,7), (7,-9), (11,8)):
            _bell(b, x, z, 2, 3)
            b.suspend(x, 7, z)
        return [(11,-6), (-13,11), (14,3), (5,11), (-6,-8), (-12,-3)], [(-12,-13)]
    if i == 8:
        for q in (b, b.at(rot=2)):
            _terrace(q, 9, 10, 4, 3, 5, stairs=(-2,2))
            _rack(q, -9, 8, 3)
            _bell(q, 9, 10, 11, 2)
            q.suspend(9, 15, 10)
        return [(9,5,10), (-9,5,-10), (-8,4), (8,-4), (-10,13), (10,-13)], [(14,13)]
    if i == 9:
        for j in range(4):
            q = b.at(rot=j)
            _rack(q, 0, 11, 7)
            _clapper(q, 10, 10, 5)
        return [(0,8), (8,0), (0,-8), (-8,0), (9,6), (-9,-6)], [(-13,13)]
    if i == 10:
        _bridge(b, 10, -10, 10)
        _clapper(b, -8, -8, 3)
        _clapper(b, -8, 9, 7)
        _bell(b, -9, 0, 7, 4)
        b.suspend(-9, 13, 0)
        return [(-9,0), (10,6,-7), (10,6,7), (-8,-12), (-8,6), (5,0)], [(-13,12), (14,-11)]
    _bell(b, 0, 0, 8, 6)
    for s in _S:
        b.box(8*s, 1, -7, 8*s, 16, -7, BEAM)
        b.box(8*s, 1, 7, 8*s, 16, 7, BEAM)
        b.box(8*s, 16, -7, 8*s, 16, 7, ROD, 'z')
        _clapper(b, 9*s, 0, 7)
        _terrace(b, 12*s, 10, 3, 3, 4)
    b.box(-8, 16, -1, 8, 16, 1, BEAM, 'x')
    return [(0,-12), (-12,4,10), (12,4,10), (11,-7), (-11,-7), (0,12), (5,-4), (-5,4)], [(-13,-12), (13,-12)]


# 西 · 轮槽和高架曲渠。跌水用两种玻璃，落差处仍可从两翼走回。
def _wheel(b, x, y, z, r):
    for u in span(-r, r):
        for v in span(-r, r):
            d = hypot(u, v)
            if r-.7 <= d <= r+.5:
                b.box(x+u, y+v, z-1, x+u, y+v, z+1, WOOD)
                b.put(x+u, y+v, z-1, RIM)
            if d < r and (u*v == 0 or 0 <= abs(u)-abs(v) <= 1):
                b.put(x+u, y+v, z, DARK)
    for j in range(12):
        a = j*pi/6
        X, Y = x+round(r*cos(a)), y+round(r*sin(a))
        b.box(X, Y, z-2, X, Y, z+2, ROD, 'z')
        b.put(X, Y, z-2, LIGHT if j%3 == 0 else FRET)
    b.box(x-1, y-1, z-1, x+1, y+1, z+1, GOLD)
    b.box(x, y, z-3, x, y, z+3, BEAM, 'z')
    for s in _S:
        b.box(x-r-1, y, z+s*3, x+r+1, y, z+s*3, ROD, 'x')
        for t in _S:
            b.post(x+t*(r+1), z+s*3, y)


def _sluice(b, x, z, length, h):
    for s in _S:
        b.box(x+s*2, h, z, x+s*2, h+1, z+length, ROD, 'z')
        b.post(x+s*2, z, h)
        b.post(x+s*2, z+length, h)
    b.box(x-1, h, z, x+1, h, z+length, CYAN)
    b.box(x-1, 1, z+length, x+1, h, z+length, FOAM)
    b.box(x-1, 0, z+length, x+1, 0, z+length+2, MIST)
    b.put(x, 1, z+length, LIGHT)


def _weir(b, x, z, h):
    """小弯堰有外侧的石背和内弯回水。"""
    for j in range(8):
        u = x + (j-3)**2//6
        b.box(u, 1, z+j, u+1, h, z+j, TILE)
        b.box(u, h, z+j, u+1, h, z+j, PALE)
        b.put(u-1, 0, z+j, FOAM)
    _flight(b, x+1, z, h)


@_district(7, 'rill 苔岸小渠', 'wheel_path 木轮侧径',
           'mill_house 水碓坊', 'flume_hut 飞渠水屋', 'spillway 溢流石仓', 'lock_pier 船闸背堤',
           'shoal 九曲浅湾', 'blind_weir 背堰暗流', 'falls 悬流夹岸',
           'vortex 抱涡四堰', 'race 澜槽争渡', 'great_wheel 云轮卷潮')
def _mill(b, i):
    if i < 6:
        if i == 0:
            for s in _S:
                _weir(b, 9*s, 6, 2)
                _tree(b, 10*s, -9)
        elif i == 1:
            _wheel(b.at(rot=1), 8, 6, 10, 4)
            _bridge(b, 8, -9, 9)
        elif i == 2:
            _wheel(b, -10, 6, 9, 4)
            _pavilion(b, 10, 10, 4)
            for x in (-12, -7, 7, 12):
                b.post(x, -9, 6)
                b.box(x, 6, -13, x, 6, -5, ROD, 'z')
                b.box(x, 2, -5, x, 5, -5, BEAM)
                b.box(x-1, 1, -6, x+1, 1, -4, STEP)
        elif i == 3:
            _sluice(b, -8, -13, 24, 9)
            _pavilion(b, -8, -9)
            _mooring(b, 8, 9, True)
        elif i == 4:
            _sluice(b, 7, -12, 18, 7)
            _terrace(b, -9, 9, 5, 3, 3)
            _tree(b, -11, -7)
            return [], [(-12,3,9), (11,10)]
        else:
            for s in _S:
                _weir(b, s*10, 6, 3)
                _screen(b, s*9, -8, 5, 6, WOOD)
            return [], [(-11,-12), (11,-12)]
        return [], [(14,13)]
    if i == 6:
        _weir(b, -11, 4, 1)
        _weir(b.at(rot=2), -9, 5, 2)
        _mooring(b.at(rot=1), 9, -9)
        return [(6,5), (-5,-6), (-6,10), (4,-11), (-14,9), (14,-8)], [(13,13)]
    if i == 7:
        for q in (b, b.at(rot=2)):
            _weir(q, 6, 7, 4)
            _sluice(q, -10, 3, 7, 5)
        return [(11,8), (-11,-8), (6,-9), (-6,9), (11,-14), (-11,14)], [(14,13)]
    if i == 8:
        for q in (b, b.at(rot=2)):
            _terrace(q, 10, 11, 4, 3, 5, stairs=(2,))
            _sluice(q, -7, -5, 11, 7)
        return [(10,5,11), (-10,5,-11), (-5,9), (5,-9), (-14,5), (14,-5)], [(13,5,13)]
    if i == 9:
        for j in range(4):
            q = b.at(rot=j)
            _weir(q, 7, 6, 2+j%2)
            q.post(12, 12, 8)
        return [(-10,0), (0,-10), (10,0), (0,10), (13,7), (-13,-7)], [(-14,11)]
    if i == 10:
        _wheel(b, -10, 7, 7, 5)
        _bridge(b, 8, -10, 10)
        _sluice(b, -9, -14, 9, 5)
        return [(8,6,0), (8,6,-7), (8,6,7), (-5,-7), (-10,13), (-13,-9)], [(14,-12), (14,12)]
    _wheel(b, 0, 12, 6, 7)
    for s in _S:
        _terrace(b.at(rot=2), 10*s, 10, 4, 3, 4, PALE)
        _sluice(b, 13*s, -3, 13, 8)
    return [(0,-12), (10,4,-10), (-10,4,-10), (-5,7), (5,7), (0,12), (11,2), (-11,2)], [(10,14), (-10,14)]


# 西南 · 浮叶有缺口，叶脉向岸。花心上翻，玩家从下方读到八片大瓣。
def _pad(b, x, z, r, h):
    for u in span(-r, r):
        for v in span(-r, r):
            d = hypot(u, v)
            if d > r+.25 or v < -1 and abs(u) < -v//2:
                continue
            b.box(x+u, 1, z+v, x+u, h, z+v, MOSS if d < r-.6 else 'green_terracotta')
            if u == v or u == -v:
                b.put(x+u, h, z+v, RIM)
    if h > 1:
        _flight(b.at(x, z, 2), 0, -r, h)


def _bloom(b, x, y, z, big=False):
    # 成对错开半瓣。大花的主筋是木梁，小花有直立的茎。
    if not big:
        b.box(x, 1, z, x, y, z, MOSS)
    for j in range(8):
        angle = pi*j/4
        u, v = cos(angle), sin(angle)
        old = (x, y, z)
        for k, w in enumerate((1,1,2,2,3,3,3,2,1,0) if big else (0,1,1,0)):
            X, Z = x+round(k*u), z+round(k*v)
            Y = y+(k*k//14 if big else k//2)+(j%2 if k > 1 else 0)
            b.stroke(ROD if big else PINK, old, (X,Y,Z))
            old = X,Y,Z
            for n in span(-w, w):
                a, c = X-round(n*v), Z+round(n*u)
                b.put(a, Y+1, c, PINK if abs(n) == w else PEARL)
                if big and abs(n) == w:
                    b.put(a, Y+2, c, MIST)
        b.put(*old, LIGHT)
    b.box(x-1, y, z-1, x+1, y+1, z+1, GOLD)
    b.put(x, y, z, LIGHT)


@_district(8, 'lotus_lane 踏叶津', 'lamp_pool 流灯浅池',
           'pink_lodge 映霞小筑', 'seed_bed 莲子圃', 'hidden_bud 含苞岸', 'petal_ledge 采莲栈',
           'leaf_hop 浮叶连步', 'petal_blind 花背藏锋', 'two_banks 两岸高莲',
           'eight_lights 八灯合浦', 'lotus_boat 争渡莲舟', 'open_lotus 八瓣凌空莲')
def _lotus(b, i):
    if i < 6:
        if i == 0:
            for j in range(4):
                q = b.at(rot=j)
                _pad(q, 9, 8, 5, 1+j%2)
                _bloom(q, 12, 5, 10)
        elif i == 1:
            for j in range(4):
                q = b.at(rot=j)
                for k in range(3):
                    _bloom(q, 5+4*k, 2+k, 6+k*3)
        elif i == 2:
            _pavilion(b, -10, 10, 4, color=PINK)
            _tree(b, 10, -9, 11, 5)
            for s in _S:
                _bloom(b, 10*s, 4, 9*s)
        elif i == 3:
            for q in (b, b.at(rot=2)):
                _pad(q, -10, 9, 5, 1)
                for x in (6, 13):
                    for z in (5, 12):
                        _bloom(q, x, 3, z)
            return [], [(-10,1,9)]
        elif i == 4:
            _screen(b, 10, 6, 5, 5, PINK)
            _bloom(b, 7, 8, 11)
            _mooring(b, -10, -10)
            return [], [(13,12), (-14,-8)]
        else:
            _bridge(b.at(rot=1), 8, -10, 10, broken=True)
            for s in _S:
                _bloom(b, 8*s, 6, -9)
            return [], [(-8,6,6), (12,-12)]
        return [], [(-14,8) if i == 1 else (-14,13)]
    if i == 6:
        for j in range(4):
            _pad(b.at(rot=j), 8, 9, 4, 1+j%2)
        return [(8,1,9), (-9,2,8), (-8,1,-9), (9,2,-8), (0,-10), (0,10)], [(13,13)]
    if i == 7:
        for q in (b, b.at(rot=2)):
            _bloom(q, -9, 4, 7)
            _bloom(q, 10, 6, 10)
            _screen(q, 9, 5, 4, 5, PINK)
        return [(13,8), (-13,-8), (6,-10), (-6,10), (7,13), (-7,-13)], [(13,-13)]
    if i == 8:
        for q in (b, b.at(rot=2)):
            _pad(q, 9, 8, 5, 4)
            _bloom(q, -10, 4, 6)
            _bloom(q, -6, 6, 12)
        return [(9,4,8), (-9,4,-8), (-14,6), (14,-6), (-10,11), (10,-11)], [(14,12)]
    if i == 9:
        for j in range(4):
            q = b.at(rot=j)
            _bloom(q, 5, 3, 7)
            _bloom(q, 12, 5, 11)
        return [(0,10), (-10,0), (0,-10), (10,0), (7,12), (-7,-12)], [(14,7)]
    if i == 10:
        for q in (b, b.at(rot=2)):
            _mooring(q, 7, 9, True)
            _pad(q, -10, 8, 5, 3)
            _bloom(q, 13, 5, 8)
        return [(0,11), (-10,3,8), (10,3,-8), (11,13), (-11,-13), (0,-11)], [(-14,13), (14,-13)]
    _bloom(b, 0, 9, 0, True)
    b.box(0, 11, 0, 0, 19, 0, BEAM)
    for j in range(4):
        q = b.at(rot=j)
        _pad(q, 9, 9, 5, 2+j%2)
        q.box(12, 1, 12, 12, 8, 12, MOSS)
        q.stroke(ROD, (12,8,12), (10,11,10), (7,14,7))
    return [(0,12), (9,2,9), (-9,3,9), (9,3,-9), (-9,2,-9), (0,-12), (12,0), (-12,0)], [(-14,-12), (14,12)]


def _support(b, p):
    x, y, z = p if len(p) == 3 else (p[0], 0, p[1])
    # 池中的落点嵌入实体汀步，中心与门槛另由院壳保留。
    if y == 0:
        for u in span(x-1, x+1):
            for v in span(z-1, z+1):
                if b.m.blocks[u,0,v][0] in (CYAN, FOAM, MIST):
                    b.put(u, 0, v, STEP)
        b.put(x, 0, z, FRET)
    return x, y, z


def build(m: Model, name):
    b = _Bay(m)
    if name == 'first_tide':
        _shell(b, 1, 11, name)
        spawns, loot = _gate(b)
    else:
        zone, i, draw = _RECIPES[name]
        _shell(b, zone, i, name)
        spawns, loot = draw(b, i)
    return {'spawns': [_support(b, p) for p in spawns],
            'loot': [_support(b, p) for p in loot]}
