"""霜原星 · 冰封船坞。局部 +Z 朝入口，房间本身不决定接通哪段船体。"""

from itertools import product

from blocks import Model, span, SEA, LAMP


ROOMS = {
    'entry': ('dock_gate', 'ice_fissure'),
    'hall': ('frozen_station', 'sample_train', 'spine_skylight', 'bilge_walk',
             'lifeboat_davits', 'crew_mess', 'high_gangway'),
    'fight': ('rib_hold', 'three_keels', 'listed_cargo', 'cold_trap'),
    'switch': ('inner_fracture', 'outer_fracture'),
    'side': ('sample_recovery', 'frozen_works', 'sail_loft'),
    'core': ('stern_dock', 'bow_gantry', 'twin_keel'),
}

LABELS = {
    'dock_gate': '坞门·空吊具', 'ice_fissure': '冰裂口·埋骨坡',
    'frozen_station': '冻结车站', 'sample_train': '样本列车',
    'spine_skylight': '船脊天窗', 'bilge_walk': '船底通廊',
    'lifeboat_davits': '外舷救生艇架', 'crew_mess': '留守船员餐舱',
    'high_gangway': '顶层栈桥', 'rib_hold': '舱壁肋板间',
    'three_keels': '三重龙骨船台', 'listed_cargo': '倾斜货舱',
    'cold_trap': '船底冷阱', 'inner_fracture': '船腹断面·内舷',
    'outer_fracture': '船腹断面·冰坡', 'sample_recovery': '第二断面·样本架',
    'frozen_works': '封冻结晶车间', 'sail_loft': '旧帆缝补间',
    'stern_dock': '艉坞·双桨座', 'bow_gantry': '艏吊架·悬艏',
    'twin_keel': '双船龙骨架',
}

SIDES = (-1, 1)
CORNERS = tuple(product(SIDES, repeat=2))

# 冰的断口分叉且透光。人造断口露出平直的暗红木端面、黑箍与金属管。
IRON = 'polished_andesite'
PLATE = 'smooth_stone'
RIM = 'polished_deepslate'
BLACK = 'deepslate_tiles'
STUD = 'chiseled_deepslate'
SHAFT = 'polished_basalt'
RED = 'red_terracotta'
OXIDE = 'red_nether_bricks'
KEEL = 'stripped_mangrove_log'
TEAL = 'cyan_terracotta'
GUIDE = 'light_blue_terracotta'
DECK = 'spruce_planks'
OAK = 'dark_oak_planks'
TIMBER = 'stripped_spruce_log'
PALE = 'stripped_birch_log'
IVORY = 'white_concrete'
SNOW = 'snow_block'
ICE = 'packed_ice'
RIME = 'light_blue_concrete'
LENS = 'light_blue_stained_glass'
DEEP = 'blue_stained_glass'
GLASS = 'cyan_stained_glass'
BRASS = 'yellow_terracotta'
LIP = 'polished_deepslate_slab'
CAP = 'smooth_stone_slab'


class _Frame:
    """一个船肋的局部坐标。镜像时保持梁轴、踏步和上下半砖方向。"""

    def __init__(self, model, sx=1, sz=1, across=False):
        self.m = model
        self.sx, self.sz, self.across = sx, sz, across

    def pos(self, x, y, z):
        x, z = x * self.sx, z * self.sz
        return (z, y, x) if self.across else (x, y, z)

    def put(self, x, y, z, block, **props):
        if block in (LAMP, 'pearlescent_froglight'):
            props['axis'] = 'y'
        self.m.put(*self.pos(x, y, z), block, **props)

    def box(self, x, y, z, X, Y, Z, block, **props):
        self.m.box(*self.pos(x, y, z), *self.pos(X, Y, Z), block, **props)

    def spar(self, x, y, z, X, Y, Z, block=KEEL):
        a, b = self.pos(x, y, z), self.pos(X, Y, Z)
        axis = 'x' if a[0] != b[0] else 'z' if a[2] != b[2] else 'y'
        self.m.box(*a, *b, block, axis=axis)

    def stair(self, x, X, z, h, material='spruce_stairs'):
        toward = ('east' if self.sz > 0 else 'west') if self.across else (
            'south' if self.sz > 0 else 'north')
        for step in range(h):
            if step:
                self.box(x, 1, z+step, X, step, z+step, RIM)
            self.box(x, 1+step, z+step, X, 1+step, z+step, material,
                     facing=toward, half='bottom', shape='straight')


def _roof_height(style, x, z, v):
    """折板、倒扣船底、温室与天然冰盖各有不同横剖面。"""
    a = abs(x)
    if style == 'ice':
        fault = (z+11)//5 - 2 + (v-1)*2
        return 12 - min(3, abs(x-fault)//3 + (abs(z) > 8))
    if style == 'station':
        return 12 - min(3, max(0, (abs(z)-2)//3))
    if style == 'lean':
        return 9 + (x+11)//6
    if style == 'cabin':
        return 12 if a < 2 else 10 if a <= 6 else 9
    if style in ('yard', 'bridge'):
        return 12 - (0 if a <= 2 else 1 if a <= 8 else 2)
    if style == 'split':
        return 12 - min(3, abs(x-(3-v*3))//3)
    return 12 - (0 if a <= 3 else 1 if a <= 6 else 2 if a <= 8 else 3)


def _roof(m, style, v):
    # 连同每一级落差的端板一起做，斜面下面仍留空。顶脊沿 Z，站台雨棚横向。
    height = {(x, z): _roof_height(style, x, z, v)
              for x, z in product(span(-11, 11), repeat=2)}
    for (x, z), y in height.items():
        low = min(height.get(p, y) for p in ((x+1, z), (x-1, z), (x, z+1), (x, z-1)))
        a, t = (abs(z), x) if style == 'station' else (abs(x), z)
        if style == 'ice':
            mat = LENS if y == 12 and x == (z+11)//5 - 2 + (v-1)*2 else (
                ICE if y == 12 else SNOW if y == 9 else GUIDE if y == 10 else RIME)
        elif t in (-10, -5, 0, 5, 10):
            mat = RED if a <= 8 else OXIDE
        elif style in ('yard', 'bridge'):
            mat = GLASS if a in (2, 3, 7, 8) else IRON if a == 1 else TEAL
        elif style == 'station':
            mat = LENS if a in (1, 2, 4, 5) else OAK if a == 0 else IVORY
        elif style == 'split':
            mat = LENS if y == 12 else RIME if x > 3 else OAK if a == 7 else IRON
        elif style == 'lean':
            mat = GLASS if x in (-6, -5, 5, 6) else TEAL if x < 0 else IRON
        elif style == 'cabin':
            mat = LENS if a == 1 else DECK if a >= 6 else OAK
        else:
            mat = GLASS if a in (2, 3) else OXIDE if a == 0 else TEAL if a <= 6 else IRON
        m.box(x, low, z, x, y, z, mat)
    return height


def _shutter(d, y, style):
    """封口仍为同一平面。拼图未接通时保留整扇，接通后连同铆钉全部切除。"""
    if style == 'ice':
        return SNOW if y == 1 or y == 2 and d == 2 else (
            GUIDE if y == 5 or d == 0 else RIME if y+d == 4 else IVORY)
    if style in ('station', 'cabin'):
        return OAK if y in (1, 5) or not d else STUD if y == 3 and d == 1 else DECK
    if style in ('yard', 'bridge'):
        return RIM if y in (1, 5) else IRON if y == 3 else RED if d == 2 else TEAL
    if style == 'basin':
        return RIM if y == 1 or not d else GUIDE if y == 4 else TEAL
    return STUD if y == 3 and d == 1 else OXIDE if y in (1, 5) else RIM if not d else TEAL


def _side(f, heights, style, v):
    # 两片弧角窗、舱底漆线、肘板和舷边护木。五格堵板整片留给开门器。
    for u in span(-11, 11):
        x, _, z = f.pos(u, 0, 11)
        top = heights[x, z]
        d, p = abs(u), abs(abs(u)-7)
        for y in range(1, top):
            if d <= 2:
                mat = _shutter(d, y, style) if y <= 5 else RIM if y == 6 else IRON
            elif d in (3, 10, 11):
                mat = RIM if y in (1, 6) or d == 11 else OXIDE if y < 6 else RED
            elif style == 'ice':
                seam = (y + v + (2 if u < 0 else 0))//3
                mat = LENS if d == 5+seam else ICE if p == 1 else (
                    RIME if y <= 3 or d == 4 else SNOW if y > 7 else GUIDE)
            else:
                high = style in ('yard', 'bridge', 'split')
                window = p <= 2 and abs(y-(5 if high else 4)) <= (2 if high else 1)
                if window and p+abs(y-(5 if high else 4)) <= (3 if high else 2):
                    mat = IRON if high and p == 0 else GLASS if y <= 4 else LENS
                elif y == 1:
                    mat = BLACK
                elif y == 2 or y == 7:
                    mat = OXIDE if y == 2 else RED
                elif style in ('station', 'cabin'):
                    mat = DECK if y < 4 else IVORY
                else:
                    mat = TEAL if y < 5 else IRON if y < 8 else PLATE
            f.put(u, y, 11, mat)
    for s in SIDES:
        f.put(3*s, 3, 11, SEA)
        f.put(3*s, 4, 11, GUIDE)
        f.box(5*s, 7, 10, 9*s, 7, 10, LIP, type='top')
        f.spar(5*s, 7, 10, 5*s, 8, 10, SHAFT)
        if style in ('hull', 'lean', 'split'):
            for i in (5, 9):
                f.box(i*s, 5, 10, i*s, 6, 10, OXIDE)
                f.put(i*s, 4, 10, LIP, type='top')
            f.box(6*s, 6, 10, 8*s, 6, 10, RIM)
        elif style == 'ice':
            f.box(7*s, 6, 10, 9*s, 7, 10, SNOW)
            f.put((7+v)*s, 5, 10, ICE)
        elif style in ('station', 'cabin'):
            f.box(5*s, 6, 10, 9*s, 6, 10, 'dark_oak_slab', type='top')
        f.put(10*s, 7, 10, STUD)
        f.box(10*s, 1, 10, 10*s, 6, 10, RIM)
    f.spar(-4, 8, 10, 4, 8, 10)
    f.put(0, 8, 10, SEA)


def _shell(m, style, v):
    # 尖角压舱，接缝处保留两层实底。内嵌冷色路缘和温色工作灯。
    m.box(-11, -1, -11, 11, -1, 11, RIM)
    for x, z in product(span(-11, 11), repeat=2):
        d, r = sorted((abs(x), abs(z)))
        if r == 11:
            b = DECK if d <= 2 else RIM
        elif d == 3:
            b = SEA if r in (4, 9) else GUIDE
        elif d <= 2:
            b = OAK if r in (3, 10) else DECK
        elif style == 'ice':
            b = SNOW if (x-z//2+v) % 8 < 4 else GUIDE
        elif style in ('cabin', 'station'):
            b = OAK if (x+v) % 5 == 0 else DECK
        else:
            b = TEAL if d == 4 else IRON if (z+v) % 5 else RIM
        m.put(x, 0, z, b)
    heights = _roof(m, style, v)
    for s in SIDES:
        _side(_Frame(m, 1, s), heights, style, v)
        _side(_Frame(m, 1, s, True), heights, style, v)
    for z in ((-7, 4), (-5, 6), (-8, 0, 8))[v]:
        h = min(heights[x, z] for x in span(-10, 10)) - 1
        m.box(-10, h, z, 10, h, z, RIM if style != 'ice' else GUIDE)
        for x in (-8, -3, 3, 8):
            m.box(x, h, z, x, heights[x, z]-1, z, RED if style != 'ice' else ICE)
            if x*z <= 0 or style == 'ice':
                m.put(x, h, z, SEA)
            else:
                m.put(x, h, z, LAMP, axis='y')


def _drift(f, x, z, h, reach=3):
    """嵌在地面的碎冰棱，短边向甲板内劈开。以雪、陶和染色玻璃收边。"""
    for i in range(reach):
        for j in span(-1, 1):
            y = h - i*2 - abs(j)*(1 + i % 2) - (j < 0)
            if y < 1:
                continue
            f.box(x-i, 1, z+j, x-i, y, z+j, RIME if i+j else GUIDE)
            if y > 2 and not j:
                f.put(x-i, y-1, z+j, ICE)
                if i == 0:
                    f.put(x, 1, z, SEA)
            f.put(x-i, y, z+j, LENS if not j and i else SNOW)


def _hoist(f, x, z, y, top=8, closed=True):
    """双索吊钳，从顶部承轨一直垂到钳口。y 是最下端。"""
    f.spar(x-1, top, z, x+1, top, z, SHAFT)
    for s in SIDES:
        f.put(x+s, top-1, z, STUD)
        if y+3 <= top-2:
            f.spar(x+s, y+3, z, x+s, top-2, z, 'chain')
        f.put(x+s, y+2, z, BRASS)
        f.put(x+s, y+1, z, RIM)
        f.put(x+s, y, z, LIP, type='top')
    f.spar(x-1, y+2, z, x+1, y+2, z, SHAFT)
    f.put(x, y+2, z, LAMP)
    if closed:
        f.put(x, y, z, STUD)


def _bale(f, x, z, h=2, cloth=DECK, base=0):
    """一道横箍束起的三层材料包。木料切端和布卷端向着过道。"""
    f.box(x, base+1, z, x+2, base+h, z+1, cloth)
    f.box(x+1, base+1, z, x+1, base+h, z+1, TEAL)
    for i in (0, 2):
        f.spar(x+i, base+h, z, x+i, base+h, z+1, PALE if cloth == IVORY else TIMBER)
    f.put(x+1, base+h, z, STUD)


def _dock_gate(m, v):
    # 坞门下的脚印停在最后一架空钳前。闸扇的下段各自缩回侧袋。
    z = (-5, -7, -4)[v]
    for s in SIDES:
        f = _Frame(m, s)
        f.box(4, 1, z-1, 5, 8, z+1, OXIDE)
        f.box(6, 1, z, 10, 6, z, RIM)
        for i in (6, 9):
            f.spar(i, 1, z+1, i, 6, z+1, SHAFT)
        for y in (1, 4, 6):
            f.spar(4, y, z+1, 9, y, z+1)
            f.put(4, y, z+1, STUD if y != 4 else LAMP)
        f.box(4, 7, z-1, 10, 8, z+1, IRON)
        f.spar(3, 8, z+1, 10, 8, z+1)
        f.put(4, 7, z+1, BRASS)
        f.spar(6, 8, -10, 6, 8, 10, SHAFT)
        for i, t in enumerate(((3, 7), (4, 8), (3, 6, 9))[v]):
            _hoist(f, 6, t, 1+(i+v+(s > 0)) % 3)
        # 旧缆墩与落雪，空出一侧让人能走到闸扇背后。
        if (s < 0) != (v == 1):
            _drift(f, 10, 6, 4+v)
        else:
            for t in (4, 8):
                f.put(9, 1, t, RIM)
                f.put(9, 2, t, SHAFT, axis='y')
                f.box(8, 3, t, 10, 3, t, LIP, type='bottom')
            f.spar(9, 2, 5, 9, 2, 7, 'chain')
    m.box(-4, 7, z, 4, 8, z, RIM)
    m.box(-3, 7, z+1, 3, 7, z+1, RED)
    for i, offset in enumerate((0, 1, 1, 2, 3, 4, 5)):
        x = (1 if v == 1 else -1) * offset
        m.box(x-1, 0, 10-i, x+1, 0, 10-i, SNOW)
        m.put(x+i%2, 0, 10-i, 'light_gray_concrete')


def _ice_fissure(m, v):
    # 被冷蓝冰壳掩住的半条龙骨，向上折入顶盖，在冰脊间再次露出。
    s = (-1, 1, -1)[v]
    f = _Frame(m, s)
    for i, t in enumerate(((-8, -4, 5, 9), (-9, -5, 4, 8), (-7, -4, 4, 8))[v]):
        g = _Frame(m, -s)
        _drift(g, 9-(i+v) % 3, t, (6, 8, 7, 4)[(i+v) % 4], 4)
        _drift(f, 10, t, (8, 4, 6, 7)[(i+v) % 4])
    for z in span(-10, 10):
        h = min(7, 2+(10-z+2*v)//4)
        h = max(h, min(6, 8-abs(z)))
        x = 5+(z+10)//7
        f.box(x, h, z, x+1, h+1, z, OXIDE)
        f.put(x, h, z, KEEL, axis='z')
        if z in (-9, -4, 3, 8):
            f.box(x, 1, z, x+1, h, z, RIM)
            f.put(x, h, z, STUD)
            f.spar(x-1, h+1, z, x+2, h+1, z)
        if z % 4 == v:
            f.put(x+1, h+2, z, SNOW)
    g = _Frame(m, -s, -1 if v == 2 else 1)
    g.stair(4, 5, 3, 3, 'polished_andesite_stairs')
    g.box(4, 3, 6, 6, 3, 9, IRON)
    g.spar(4, 1, 9, 4, 3, 9, SHAFT)
    g.put(5, 3, 8, LAMP)
    for z in span(-9, 9):
        x = -3 + (z+9)//4
        f.put(x, 0, z, GUIDE if z % 3 else IVORY)


def _station_seat(f, x, z, length):
    for i in range(length):
        f.put(x+i, 1, z, 'spruce_stairs', facing='south' if f.sz > 0 else 'north',
              half='bottom', shape='straight')
    for dx in (-1, length):
        f.put(x+dx, 1, z, LIP, type='bottom')


def _track(f, x, start, end):
    # 钢轨及枕木均齐平嵌在甲板内，无轨道更新或车实体。
    for z in span(start, end):
        if z % 2 == 0:
            f.spar(x-2, 0, z, x+2, 0, z, TIMBER)
        for i in (-1, 1):
            f.put(x+i, 0, z, SHAFT, axis='x' if f.across else 'z')


def _frozen_station(m, v):
    s = (-1, 1, 1)[v]
    _track(_Frame(m, 1, s, True), 6, -10, 10)
    for a in SIDES:
        f = _Frame(m, a, s)
        f.spar(3, 0, 4, 10, 0, 4, PALE)
        f.box(3, 7, -7, 10, 7, -5, OAK)
        for i in (4, 9):
            f.spar(i, 1, -7, i, 8, -7, SHAFT)
            f.spar(i, 6, -8, i, 6, -5)
            f.put(i, 6, -5, LAMP)
            f.put(i, 1, -7, STUD)
        if a == 1 and v != 2:
            _station_seat(_Frame(m, a, -s), 5, 7, 3)
            _bale(f, 6, -4, 1, OAK)
        else:
            # 半落的售票窗和移位的柜台。
            f.box(4, 1, -8, 9, 2, -7, DECK)
            f.box(5, 3, -7, 8, 3+v, -7, GLASS)
            f.box(5, 5, -7, 8, 6, -7, RED)
            f.box(5, 2, -6, 8, 2, -6, 'spruce_slab', type='top')
            f.put(8, 4, -7, LAMP)
        if (a == 1) == (v == 1):
            _drift(f, 9, 7, 6, 5)
            _drift(f, 7, 9, 4)
        else:
            # 两根尽头的止轮桩与横木
            f.box(8, 1, 5, 9, 1, 7, RIM)
            f.spar(8, 2, 5, 8, 2, 7)
            f.put(8, 2, 6, SEA)
            if v == 2:
                _bale(f, 4, 5, 2, TEAL)


def _car(f, tank, sealed):
    """半截车厢的轮对、底盘、侧舷滑门和内置托架。靠近中路一头露出断口。"""
    for z in (4, 8):
        f.spar(4, 1, z, 8, 1, z, SHAFT)
        for x in (4, 8):
            f.put(x, 1, z, STUD)
    f.box(4, 2, 3, 8, 2, 9, RIM)
    f.spar(4, 2, 3, 8, 2, 3)
    f.put(6, 2, 3, LAMP)
    for x in (4, 8):
        f.spar(x, 3, 6 if x == 4 and not sealed else 3, x, 3, 9)
        f.put(x, 3, 3, RED)
        f.box(x, 4, 6, x, 5, 8, GLASS)
        f.box(x, 3, 9, x, 5, 9, IRON)
        f.box(x, 4, 3, x, 5, 3, IVORY)
        f.box(x, 6, 3, x, 6, 9, CAP, type='bottom')
    f.box(5, 6, 3, 7, 6, 9, IVORY)
    f.box(5, 3, 9, 7, 5, 9, TEAL)
    f.put(6, 6, 6, SEA)
    if sealed:
        f.box(4, 3, 4, 4, 5, 6, TEAL)
        f.spar(4, 4, 5, 4, 5, 5, SHAFT)
        f.box(5, 3, 3, 7, 4, 3, RED)
        f.box(5, 5, 3, 7, 5, 3, LENS)
    else:
        f.box(3, 1, 4, 3, 1, 5, 'polished_andesite_stairs',
              facing='east' if f.sx > 0 else 'west', half='bottom', shape='straight')
        f.box(4, 2, 4, 4, 2, 5, 'polished_andesite_stairs',
              facing='east' if f.sx > 0 else 'west', half='bottom', shape='straight')
    for z in (6, 8):
        if tank:
            f.put(6, 3, z, SEA)
            f.put(6, 4, z, ICE)
            f.put(6, 5, z, STUD)
            for x in (5, 7):
                f.put(x, 4, z, LENS)
                f.put(x, 3, z, IRON)
        else:
            f.spar(6, 3, z, 7, 3, z, TIMBER)
            f.put(7, 4, z, 'spruce_slab', type='bottom')


def _sample_train(m, v):
    s = 1 if v == 1 else -1
    _track(_Frame(m, s), 6, -10, 10)
    for t in SIDES:
        f, g = _Frame(m, s, t), _Frame(m, -s, t)
        _car(f, t < 0 or v == 2, (v == 0 and t > 0) or (v == 1 and t < 0))
        if (t == 1) != (v == 1):
            _bale(g, 5, 7, 2 if v else 3, IVORY)
            _bale(g, 7, 5, 1, TEAL)
        else:
            _drift(g, 9, 6, 5+v)
            g.spar(5, 8, 3, 5, 8, 10, SHAFT)
            g.spar(5, 8, 9, 10, 8, 9)
            _hoist(g, 5, 4+v, 2, closed=False)


def _spine_skylight(m, v):
    # 深窗井两侧向下翻出的叶片，玻璃下面能看见切开的木端和一层管线。
    for s in SIDES:
        f = _Frame(m, s)
        f.spar(1, 11, -10, 1, 11, 10)
        f.spar(4, 10, -10, 4, 10, 10, SHAFT)
        for z in (-9, -4, 4, 9):
            h = 7 + (v+s+z) % 3
            f.spar(4, h, z, 4, 10, z, SHAFT)
            f.put(4, h, z, SEA)
            f.box(5, h, z, 6, h, z, RED)
            f.put(7, h, z, RIM)
        for t in SIDES:
            g = _Frame(m, s, t)
            if (s*t, v) in ((1, 0), (-1, 1)) or v == 2 and t > 0:
                g.stair(5, 7, 3, 3)
                g.box(4, 3, 6, 8, 3, 9, OAK)
                g.box(5, 3, 6, 7, 3, 8, LENS)
                for x in (4, 8):
                    g.spar(x, 1, 9, x, 4, 9, SHAFT)
                    g.spar(x, 1, 6, x, 4, 6, SHAFT)
                    g.spar(x, 4, 7, x, 4, 8, 'chain')
                g.spar(5, 1, 7, 7, 1, 7)
                g.put(6, 1, 7, SEA)
            else:
                _drift(g, 9, 8, 5 if v != 2 else 7)
                g.box(4, 0, 4, 7, 0, 7, GLASS)
                g.spar(5, -1, 4, 5, -1, 7, SHAFT)
                g.spar(7, -1, 4, 7, -1, 7)
                g.put(6, -1, 6, SEA)


def _bilge_walk(m, v):
    # 船底肋拱从底座向舷侧外翻，夹层里的两条管线在门楣上方越过通道。
    for s in SIDES:
        f = _Frame(m, s)
        for z in ((-9, -4, 5, 8), (-8, -5, 3, 9), (-9, -6, 4, 7))[v]:
            f.box(5, 1, z, 7, 1, z, OXIDE)
            f.box(6, 2, z, 7, 3, z, RED)
            f.box(7, 3, z, 8, 5, z, RED)
            f.box(8, 5, z, 9, 8, z, OXIDE)
            f.spar(5, 8, z, 10, 8, z)
            for x, y in ((5, 1), (6, 3), (7, 5), (8, 7)):
                f.put(x, y, z, STUD if y != 3 else LAMP)
        for x in (4, 9):
            y = 6 if x == 4 else 7
            f.spar(x, y, -10, x, y, 10, SHAFT if x == 4 else TIMBER)
            for t in SIDES:
                g = _Frame(m, s, t)
                z = 4 + (v+s*t) % 3
                g.spar(x, y, z, x, 8, z, 'chain')
                g.spar(x, 8, z, 10, 8, z)
                g.put(x, y, z, STUD)
                g.spar(x, 1, 9, x, y, 9, SHAFT)
                g.put(x, 1, 9, BRASS)
        if s == (1 if v == 1 else -1):
            _bale(_Frame(m, s, -1), 3, 6, 1, OAK)
        if v != 0 or s > 0:
            _drift(f, 10, 6, 4+v, 2)


def _boat(f, x, y, z, length=7):
    """尖底、两端上翘的救生艇，内舷空出脚舱，横座两道。"""
    for i in range(length):
        end = min(i, length-1-i)
        f.put(x, y+(end == 0), z+i, OXIDE if end == 0 else OAK)
        if end == 0:
            f.put(x, y+2, z+i, BRASS)
            f.put(x, y+3, z+i, CAP, type='bottom')
            continue
        for s in SIDES:
            f.put(x+s, y, z+i, 'dark_oak_slab', type='top')
            f.put(x+s, y+1, z+i, RED if end > 1 else BRASS)
            f.put(x+s, y+2, z+i, CAP, type='bottom')
        if end == 1:
            f.put(x, y+1, z+i, 'spruce_slab', type='top')


def _lifeboat_davits(m, v):
    for s, t in CORNERS:
        f = _Frame(m, s, t)
        full = (s*t == -1 if v == 0 else t == 1 if v == 1 else s > 0 or t < 0)
        h = 1+(s*2+t+v) % 3
        for z in (4, 8):
            f.box(9, 1, z, 10, 2, z, RIM)
            f.spar(9, 2, z, 9, 8, z, SHAFT)
            f.box(8, 6, z, 9, 7, z, OXIDE)
            f.spar(5, 8, z, 9, 8, z)
            f.put(6, 8, z, STUD)
            f.spar(6, h+2 if full else 5, z, 6, 7, z, 'chain')
            if not full:
                f.put(6, 4, z, LAMP)
                f.box(5, 3, z, 7, 3, z, LIP, type='top')
        if full:
            _boat(f, 6, h, 3)
        elif t < 0:
            _drift(f, 10, 6, 4, 4)
        else:
            f.spar(8, 1, 5, 8, 1, 8, TIMBER)
            f.spar(7, 1, 6, 7, 1, 9, PALE)


def _crew_mess(m, v):
    for s, t in CORNERS:
        f = _Frame(m, s, t)
        if (s, t) == ((-1, -1), (1, 1), (1, -1))[v]:
            # 灶边制冰留下的一列空架；一处破窗把冰脊一直带进舱里。
            _drift(f, 10, 7, 6+v, 5)
            f.box(4, 1, 9, 9, 2, 10, DECK)
            f.spar(4, 3, 10, 4, 5, 10, TIMBER)
            f.box(4, 5, 9, 8, 5, 10, 'spruce_slab', type='top')
            f.put(5, 3, 9, CAP, type='bottom')
            continue
        g = _Frame(m, s, t, across=(s == t and v != 0))
        x = 4 if t < 0 or v == 0 else 5
        for dx in (0, 3):
            g.put(x+dx, 1, 6, OAK)
            g.put(x+dx, 2, 6, 'spruce_slab', type='bottom')
        g.box(x+1, 2, 6, x+2, 2, 6, 'spruce_slab', type='bottom')
        g.put(x+1, 3, 6, 'white_wool')
        g.put(x+1, 2, 6, IVORY)
        g.spar(x+2, 5, 6, x+2, 9, 6, 'chain')
        g.put(x+2, 4, 6, LAMP)
        g.spar(x+2, 9, 6, 10, 9, 6, TIMBER)
        g.box(x, 1, 8, x+3, 1, 8, 'spruce_slab', type='bottom')
        g.box(x, 1, 9, x+3, 1, 9, OAK)
        g.box(x, 2, 9, x+3, 2, 9, 'red_wool')
        if v != 2 or t < 0:
            off = (v+s+t) % 2
            g.box(x+off, 1, 4, x+2+off, 1, 4, 'spruce_slab', type='bottom')
        if s != t:
            g.box(4, 4, 10, 7, 4, 10, 'dark_oak_slab', type='top')
            g.spar(5, 5, 10, 6, 5, 10, PALE)


def _high_gangway(m, v):
    # 侧梯爬六级，越过中轴。中段吊在上甲板，底层也能一直走通。
    for s in SIDES:
        f = _Frame(m, s, 1, across=(v == 1))
        span_x = (8, 7, 9)[v]
        f.stair(span_x-1, span_x, 3, 6)
        x = span_x-3
        f.box(x, 6, 9, span_x, 6, 9, DECK)
        f.box(x, 6, -9, x+1, 6, 8, OAK)
        for z in (-9, -5, 5, 9):
            f.spar(x, 1, z, x, 5, z, SHAFT)
            f.put(x, 4, z, LAMP)
            f.spar(x, 5, z, x+1, 5, z)
        f.box(x-1, 6, -7, x-1, 6, 7, RED)
        f.spar(x-1, 7, -7, x-1, 7, 7, 'chain')
        for z in (-7, 7):
            f.spar(x-1, 7, z, x-1, 9, z, SHAFT)
            f.spar(x-1, 9, z, 10, 9, z)
        f.box(0, 6, -9, x+1, 6, -8, DECK)
        if v == 2:
            f.box(0, 6, 8, x+1, 6, 9, DECK)
        if s > 0 or v != 2:
            _bale(f, 7, -7, 2+v, TEAL)
        else:
            _drift(f, 10, -5, 7)


def _rib_hold(m, v):
    # 三种射界分别为交错肘板、中部双闸、向外翻的两段破口。
    ribs = (
        ((-9, 5), (-5, 3), (4, 6), (8, 4)),
        ((-8, 2), (-4, 6), (4, 6), (9, 2)),
        ((-8, 6), (-3, 2), (6, 3)),
    )[v]
    for s in SIDES:
        f = _Frame(m, s, -1 if s < 0 and v != 1 else 1)
        for i, (z, h) in enumerate(ribs):
            x = 5+(i+v) % 2
            f.spar(x, 1, z, 9, 1, z)
            f.box(x, 2, z, x+1, h, z, RED)
            f.box(x+1, h, z, x+2, h+1, z, OXIDE)
            f.put(x, 2, z, STUD)
            f.put(x+2, h, z, LAMP if i % 2 == 0 else STUD)
            if h >= 4:
                f.spar(x+2, h+1, z, x+2, 8, z, SHAFT)
                f.spar(x+2, 8, z, 10, 8, z)
            else:
                f.box(x+2, 2, z, 9, 2, z, LIP, type='bottom')
        if v == 2:
            _drift(f, 10, 8, 6, 4)


def _three_keels(m, v):
    # 中梁埋平，左右纵梁相差一级至两级。门前下到甲板，对面有相同高度的接段。
    for x in (-1, 0, 1):
        m.box(x, 0, -10, x, 0, 10, KEEL if x else TIMBER, axis='z')
    for z in (-8, -4, 4, 8):
        m.box(-2, 0, z, 2, 0, z, RIM)
        m.put(0, 0, z, LAMP, axis='y')
    for s in SIDES:
        h = ((1, 3), (3, 2), (2, 1))[v][s > 0]
        x = 5 if v == 0 or s < 0 else 6
        for t in SIDES:
            f = _Frame(m, s, t)
            f.stair(x, x+2, 3, h, 'polished_deepslate_stairs')
            f.box(x, h, 3+h, x+2, h, 10, RED)
            f.spar(x+1, h, 3+h, x+1, h, 10)
            for z in (3+h, 9):
                if h > 1:
                    f.box(x, 1, z, x+2, h-1, z, RIM)
                f.put(x, h, z, STUD)
                f.put(x+2, h, z, SEA)
            if (s*t == 1) != (v == 1):
                f.spar(x+3, 1, 7, x+3, 6, 7, SHAFT)
                f.box(x+3, 6, 7, 10, 6, 7, OXIDE)
                f.put(x+3, 4, 7, BRASS)
            elif v == 2:
                f.box(x+2, h+1, 7, x+2, h+2, 8, OAK)


def _listed_cargo(m, v):
    # 一舷的货物还在斜甲板上，另一舷已脱离系索、滑落堆积。
    for t in SIDES:
        s = (-1, 1, t)[v]
        f = _Frame(m, s, t)
        g = _Frame(m, -s, t)
        h = 2 + (v+t) % 3
        f.stair(5, 7, 3, h)
        f.box(5, h, 3+h, 9, h, 10, DECK)
        for x in (5, 9):
            f.spar(x, 1, 9, x, h, 9, SHAFT)
            f.spar(x, h, 3+h, x, h, 10)
        _bale(f, 7, 8, 2, IVORY, h)
        f.spar(9, h+1, 7, 9, 8, 7, 'chain')
        f.spar(9, 8, 7, 10, 8, 7)
        _bale(g, 5, 3+v, 3 if t > 0 else 2, TEAL)
        _bale(g, 7 if v < 2 else 5, 8, 2+v, OAK)
        if t == 1 and v == 1:
            _bale(g, 5, 6, 1, IVORY)
        g.spar(8, 8, 3, 8, 8, 10, SHAFT)
        _hoist(g, 8, 4, 4, closed=False)


def _cold_trap(m, v):
    for s, t in CORNERS:
        f = _Frame(m, s, t)
        if s*t == 1 and v == 0 or t < 0 and v == 1 or s > 0 and v == 2:
            # 厚霜裹住回流管，三片短冷鳍仍能从积雪中辨认。
            f.spar(8, 1, 3, 8, 1, 10, SHAFT)
            f.spar(8, 6, 3, 8, 6, 10, SHAFT)
            for z in (4, 6, 8):
                f.box(7, 2, z, 9, 5, z, TEAL)
                f.box(6, 2, z, 6, 5, z, IRON)
                f.put(6, 3, z, LENS)
                f.put(7, 3, z, SEA)
                f.put(8, 6, z, STUD)
            _drift(f, 8, 4+2*v, 4+v, 4)
        else:
            _drift(f, 9, 6-v, 7, 5)
            _drift(f, 8, 9, 4+v)
        for i in range(4):
            f.put(5+i, 0, 4+i//2, LENS)
            f.put(5+i, -1, 4+i//2, SEA if not i else RIME)


def _cut(m, v, outside):
    """同一断面的两面。左舷方肩长榫、右舷叉形短榫，中间两孔的黄铜套彼此错开。"""
    t = 1 if outside else -1
    for s in SIDES:
        f = _Frame(m, s, t)
        f.spar(4, 1, 5, 4, 6, 5)
        f.box(4, 1, 6, 5, 7, 6, OXIDE)
        f.box(5, 1, 5, 7, 2, 5, RED)
        f.spar(4, 7, 5, 7, 7, 5)
        f.spar(7, 7, 5, 7, 9, 5)
        f.box(7, 8, 5, 10, 8, 6, OXIDE)
        f.box(4, 3, 5, 6, 5, 5, TEAL)
        f.spar(5, 4, 4, 5, 4, 9, SHAFT)
        f.box(4, 3, 4, 6, 5, 4, BRASS)
        f.put(5, 4, 4, SEA)
        f.put(5, 4, 3, GLASS)
        f.put(4, 7, 5, STUD)
        if s < 0:
            f.spar(4, 6, 3, 4, 6, 9)
            f.spar(5, 6, 3, 5, 6, 9)
            f.put(4, 6, 3, PALE, axis='z')
        else:
            for x in (4, 6):
                f.spar(x, 6, 4, x, 6, 10)
                f.put(x, 6, 4, PALE, axis='z')
        if outside:
            _drift(f, 10, 7, 8 if s < 0 else 6, 4)
            _drift(f, 8, 9, 4+v)
            f.spar(7, 1, 5, 7, 6, 5, SHAFT)
        else:
            f.box(4, 1, 7, 4, 5, 10, IRON)
            f.box(4, 3, 7, 4, 4, 9, GLASS)
            f.spar(8, 1, 6, 8, 7, 6, SHAFT)
            f.spar(5, 4, 9, 10, 4, 9, SHAFT)
        # 同一切口的观察点轮流从低侧、舷侧和靠近断面的踏台接近。
        g = _Frame(m, s, -t)
        if (s == 1) == (v == 0) or v == 2:
            h = 4 if outside else 3
            g.stair(4, 6, 3, h, 'polished_andesite_stairs' if outside else 'spruce_stairs')
            g.box(4, h, 3+h, 9, h, 9, IRON if outside else DECK)
            for x in (4, 9):
                g.spar(x, 1, 9, x, h+1, 9, SHAFT)
                g.put(x, h, 9, LAMP)
            g.spar(5, h+1, 9, 8, h+1, 9, 'chain')
            if outside:
                _drift(g, 10, 5, 6)
            else:
                g.box(7, h+1, 8, 9, h+2, 8, TEAL)
        elif outside:
            _drift(g, 9, 6, 7, 5)
            _drift(g, 9, 9, 5, 3)
        else:
            _bale(g, 6, 7, 2, IVORY)
            g.spar(6, 8, 3, 6, 8, 10, SHAFT)
            _hoist(g, 6, 4, 2)
    _Frame(m, 1, t).spar(-4, 7, 5, 4, 7, 5)


def _inner_fracture(m, v):
    _cut(m, v, False)


def _outer_fracture(m, v):
    _cut(m, v, True)


def _sample_recovery(m, v):
    # 同样的铜口套圈在这里已破裂。最后一支样本仍在衬着白毡的托座里。
    for s, t in CORNERS:
        f = _Frame(m, s, t)
        if (s, t) == ((1, -1), (-1, -1), (-1, 1))[v]:
            _drift(f, 9, 6, 7, 4)
            f.spar(4, 1, 4, 8, 1, 4)
            f.spar(5, 2, 4, 6, 2, 4, SHAFT)
            f.put(5, 3, 4, 'waxed_cut_copper')
            f.put(6, 2, 5, BRASS)
            f.put(6, 1, 5, IRON)
        elif (s, t) == ((-1, -1), (1, 1), (1, -1))[v]:
            f.box(5, 1, 4, 8, 1, 8, OAK)
            f.box(5, 2, 4, 7, 2, 8, IVORY)
            f.box(6, 2, 5, 6, 2, 7, SEA)
            f.box(6, 3, 5, 6, 3, 7, ICE)
            for z in (4, 8):
                f.put(6, 3, z, STUD)
                f.put(6, 4, z, BRASS)
            for x in (5, 7):
                f.box(x, 3, 5, x, 3, 7, LENS)
            f.box(6, 4, 5, 6, 4, 7, LENS)
            f.spar(6, 5, 4, 6, 8, 4, 'chain')
            f.spar(6, 8, 4, 10, 8, 4, SHAFT)
        else:
            for z in (4, 7):
                f.spar(8, 1, z, 8, 5, z, SHAFT)
                f.spar(6, 2, z, 8, 2, z, TIMBER)
                f.spar(6, 5, z, 8, 5, z, TIMBER)
                f.put(6, 3, z, BRASS)
            f.box(7, 1, 4, 8, 1, 7, RIM)
            f.spar(8, 4, 4, 8, 4, 7)
            f.put(8, 4, 6, LAMP)


def _frozen_works(m, v):
    # 拆走内胆后的静态结晶釜。一个保留观察窗，另一个能从缺边走进釜底。
    for s, t in CORNERS:
        f = _Frame(m, s, t)
        if (s*t == 1, s*t < 0, t > 0)[v]:
            for dx, dz in product(span(-2, 2), repeat=2):
                d = abs(dx)+abs(dz)
                x, z = 6+dx, 6+dz
                if d >= 4:
                    continue
                if max(abs(dx), abs(dz)) == 2:
                    f.put(x, 5, z, TEAL)
                    f.put(x, 6, z, IRON)
                    if s < 0 and dx == -2:
                        f.put(x, 0, z, RIM)
                        continue
                    f.put(x, 1, z, RIM)
                    f.box(x, 2, z, x, 4, z, IRON if d == 3 else GLASS)
                    f.put(x, 5, z, BRASS if d == 2 else TEAL)
                else:
                    f.put(x, 0, z, SEA if d == 0 else BLACK)
                    f.put(x, 6, z, IRON)
            f.spar(6, 6, 6, 6, 8, 6, SHAFT)
            f.spar(6, 8, 6, 10, 8, 6, SHAFT)
            f.put(6, 7, 6, STUD)
            if s > 0:
                f.box(6, 1, 6, 6, 3, 6, ICE)
                f.put(6, 4, 6, LENS)
        elif t == -1 or v == 0:
            _drift(f, 10, 7, 7, 4)
            _drift(f, 7, 5, 5, 3)
        else:
            _bale(f, 4, 8, 2, TEAL)
            for x in (6, 8):
                f.spar(x, 1, 5, x, 4, 5, SHAFT)
                f.put(x, 5, 5, 'waxed_cut_copper')
            f.spar(6, 4, 5, 8, 4, 5, TIMBER)


def _sail_loft(m, v):
    # 残帆在两排横木之间鼓起，帆脚缺针，下面是折叠的帆布和改短的桁杆。
    for s in SIDES:
        f = _Frame(m, s, -1 if s < 0 else 1, across=v == 1)
        for z in (3, 9):
            f.spar(7, 1, z, 7, 8, z, TIMBER)
            f.put(7, 1, z, STUD)
            f.put(7, 7, z, LAMP)
        f.spar(7, 8, 3, 7, 8, 9, TIMBER)
        if v == 2 and s < 0:
            # 帆角已脱落。上面只剩缠在桁杆上的帆头，帆身摊在地上。
            f.box(6, 6, 4, 7, 7, 8, 'white_wool')
            for z in (5, 8):
                f.spar(6, 6, z, 7, 6, z, TIMBER)
                f.spar(6, 7, z, 7, 7, z, TIMBER)
            for x in span(4, 7):
                f.box(x, 1, 4, x, 1, x+2, 'white_wool' if x != 5 else 'red_wool')
            f.spar(4, 2, 4, 7, 2, 4, PALE)
        else:
            for z in span(4, 8):
                low = (4, 3, 2, 3, 4)[z-4] if s > 0 else (2, 3, 4, 6, 5)[z-4]
                last_x = 7
                for y in range(7, low-1, -1):
                    x = 7 - (4 <= y <= 6 and z != 8) - (y == 5 and z in (5, 6))
                    f.box(x, y, z, last_x, y, z, 'red_wool' if z == 5 else 'white_wool')
                    last_x = x
        if s > 0 or v == 2:
            _bale(f, 4, -8, 2+v % 2, IVORY)
            f.spar(8, 1, -9, 8, 1, -4, PALE)
            f.spar(9, 1, -8, 9, 1, -3, TIMBER)
        else:
            f.box(5, 1, -9, 8, 1, -5, DECK)
            f.spar(6, 2, -9, 6, 2, -6, PALE)
            f.box(7, 2, -8, 8, 2, -6, 'white_wool')


def _core_deck(m, v):
    # 17×17 均可站人。横梁的两个残段留在这块实底外，在侧边挡住交叉射线。
    for s, t in CORNERS:
        f = _Frame(m, s, t)
        f.spar(8, 0, 3, 8, 0, 8)
        f.spar(3, 0, 8, 8, 0, 8)
        f.put(8, 0, 8, STUD)
        f.put(7, 0, 7, SEA)
        for z in range(4, 8):
            f.spar(4, 0, z, 7, 0, z, TIMBER if z % 3 else PALE)
        a = 3 + (v+s*t) % 3
        f.box(9, 1, a, 10, 2, a+1, OXIDE)
        f.spar(9, 2, a, 10, 2, a, KEEL)
        f.put(9, 1, a, STUD)
        if v == 1 and t > 0 or v == 2 and s > 0:
            f.box(9, 3, a, 10, 3, a+1, IRON)


def _screw(f, x, y, z, r):
    """从艉部露出的弯叶桨，桨叶绕毂盘向同一旋向弯折，背后有独立轴座。"""
    f.box(x-1, y-1, z+1, x+1, y+1, z+2, RIM)
    f.spar(x, y, z, x, y, z+2, SHAFT)
    for dx, dy in ((1, 0), (0, 1), (-1, 0), (0, -1)):
        for i in range(1, r+1):
            a, b = x+dx*i, y+dy*i
            f.put(a, b, z, BRASS if i < r else IRON)
            if i > 1:
                f.put(a-dy, b+dx, z, BRASS)
                if i == r:
                    f.put(a-2*dy, b+2*dx, z, RED)
    f.put(x, y, z, LAMP)


def _stern_dock(m, v):
    t = 1 if v == 1 else -1
    for s in SIDES:
        f = _Frame(m, s, t)
        _screw(f, 8, 4, 9, 2 if v == 2 and s > 0 else 3)
        f.spar(3, 8, 9, 10, 8, 9)
        f.spar(10, 1, 7, 10, 8, 7, SHAFT)
        f.box(9, 4, -8, 10, 5, -5, RIM)
        f.box(9, 1, -8, 10, 3, -8, TEAL)
        f.spar(9, 1, -6, 9, 7, -6, SHAFT)
        f.put(9, 5, -6, LAMP)
        _drift(f, 10, -9, 5+v, 2)
        if v == 2:
            f.box(5, 1, -10, 8, 1, -9, RIM)
            f.spar(5, 2, -9, 8, 2, -9, SHAFT)
            f.box(6, 3, -10, 7, 5, -10, BRASS)
            f.box(5, 5, -9, 6, 6, -9, IRON)
            f.spar(6, 6, -9, 6, 8, -9, 'chain')
            f.spar(6, 8, -9, 10, 8, -9)
            f.put(6, 3, -9, STUD)
        for z in (3, 6):
            f.spar(0, 8, z, 9, 8, z)
            f.put(5, 8, z, STUD)
        f.spar(1, 9, 3, 1, 9, 10)
        f.spar(2, 9, 3, 2, 9, 10, TIMBER)


def _bow_gantry(m, v):
    # 船首在头顶由窄到宽展开，露出的横断面内能看到双层甲板。
    t = (1, -1, 1)[v]
    for s in SIDES:
        f = _Frame(m, s, t)
        for z in ((-8, 4), (-6, 8), (-9, -4, 7))[v]:
            f.box(9, 1, z, 10, 8, z+1, OXIDE)
            f.spar(9, 2, z, 9, 7, z, SHAFT)
            f.spar(0, 8, z, 10, 8, z, SHAFT)
            f.put(9, 4, z, LAMP)
            f.put(8, 8, z, BRASS)
            f.box(9, 7, z-1, 10, 7, z+1, IRON)
        for z in span(-7, 9):
            w = 1 + (z+7)//3
            f.put(w, 9, z, RED)
            f.put(w+1, 10, z, IVORY)
            f.put(w+1, 9, z, OXIDE)
            f.box(0, 10, z, w, 10, z, OAK if z % 5 else IRON)
            if z % 4 == 0:
                f.box(0, 9, z, w, 9, z, IRON)
                f.put(w, 9, z, SEA)
        f.spar(0, 9, -8, 0, 9, 9)
        f.spar(0, 8, -8, 0, 8, -5)
        f.spar(4, 8, -9, 10, 8, -9, SHAFT)
        _hoist(f, 6, -9, 2 if s < 0 else 3+v, closed=v != 2)
        f.box(5, 1, 9, 8, 1, 10, RIM)
        f.spar(6, 2, 9, 6, 4+v, 9, SHAFT)
        f.spar(5, 4+v, 9, 7, 4+v, 9)
        f.put(6, 3, 9, SEA)


def _twin_keel(m, v):
    # 从两条船之间往上看。方肩和叉榫与断面对应，双船的肋弓错位咬合。
    for s in SIDES:
        f = _Frame(m, s, -s)
        f.spar(5, 8, -10, 5, 8, 10)
        f.spar(6, 8, -10, 6, 8, 10)
        f.spar(6, 9, -10, 6, 9, 10, TIMBER)
        if s < 0:
            f.spar(4, 9, -10, 4, 9, 10, TIMBER)
        else:
            f.spar(7, 8, -10, 7, 8, 10, SHAFT)
        for z in ((-8, -3, 6), (-9, 4, 8), (-7, -4, 3, 9))[v]:
            f.spar(9, 1, z, 9, 7, z, SHAFT)
            f.box(9, 4, z, 10, 6, z, RED)
            f.spar(5, 8, z, 10, 8, z)
            f.spar(2, 9, z, 5, 9, z)
            f.spar(0, 10, z, 2, 10, z, TIMBER)
            f.put(5, 8, z, LAMP)
            f.put(9, 4, z, STUD)
        # 暗红色船底的水线从右舷映到左舷。露出冰面的短榫与内舷缺口同形。
        f.box(9, 1, 4, 10, 1, 8, BLACK)
        f.box(10, 2, 4, 10, 4, 8, RED)
        f.spar(9, 5, 4, 9, 5, 8)
        f.spar(10, 5, 4, 10, 5, 8, TIMBER)
        f.spar(9, 6, 4, 9, 7, 4, SHAFT)
        f.spar(9, 6, 8, 9, 7, 8, SHAFT)
        for x in ((5, 6) if s < 0 else (5, 7)):
            f.spar(x, 5, 9, x, 8, 9)
            f.put(x, 5, 9, PALE, axis='y')
        f.spar(5, 7, 9, 9, 7, 9, SHAFT)
        f.put(6, 7, 9, SEA)
        _drift(f, 8, -10, 6+v, 4)
        if v != 2:
            f.box(5, 1, 9, 7, 2, 10, RIM)
            f.spar(5, 3, 9, 7, 3, 9)
            f.put(6, 2, 9, SEA)


_ROOMS = {
    'dock_gate': ('yard', _dock_gate), 'ice_fissure': ('ice', _ice_fissure),
    'frozen_station': ('station', _frozen_station), 'sample_train': ('station', _sample_train),
    'spine_skylight': ('hull', _spine_skylight), 'bilge_walk': ('hull', _bilge_walk),
    'lifeboat_davits': ('yard', _lifeboat_davits), 'crew_mess': ('cabin', _crew_mess),
    'high_gangway': ('bridge', _high_gangway), 'rib_hold': ('hull', _rib_hold),
    'three_keels': ('yard', _three_keels), 'listed_cargo': ('lean', _listed_cargo),
    'cold_trap': ('ice', _cold_trap), 'inner_fracture': ('split', _inner_fracture),
    'outer_fracture': ('ice', _outer_fracture), 'sample_recovery': ('split', _sample_recovery),
    'frozen_works': ('hull', _frozen_works), 'sail_loft': ('cabin', _sail_loft),
    'stern_dock': ('hull', _stern_dock), 'bow_gantry': ('yard', _bow_gantry),
    'twin_keel': ('split', _twin_keel),
}


def build(kind, variant):
    if variant not in (0, 1, 2):
        raise ValueError(variant)
    style, furnish = _ROOMS[kind]
    m = Model()
    _shell(m, style, variant)
    if kind in ROOMS['core']:
        _core_deck(m, variant)
    furnish(m, variant)
    return m


def _basin_wall(f, dry):
    """坞门两侧是嵌进挡冰墙的长拱窗，门上方留出起吊轨。"""
    for i in span(-24, 24):
        a = abs(i)
        rib = a in (0, 4, 11, 18, 23, 24)
        for y in span(1, 23):
            if a <= 2 and y <= 5:
                b = _shutter(a, y, 'basin' if dry else 'cabin')
            elif rib:
                b = RED if y >= 7 else OXIDE
                if y in (1, 6, 18, 22):
                    b = STUD
            elif y in (1, 6, 7, 18, 22, 23):
                b = OXIDE if y == 6 else RIM if y != 18 else RED
            elif y <= 5:
                b = TEAL if y <= 2 or dry else IRON
            elif y < 18:
                inset = min(abs(a-i0) for i0 in (7, 14, 21))
                if abs(y-13) <= 3 and inset <= 2 and abs(y-13)+inset <= 4:
                    b = DEEP if y < 12 else GLASS if dry else LENS
                else:
                    b = IRON if y < 12 else PLATE
            else:
                b = TEAL if dry else IVORY
            f.put(i, y, 24, b)
        if rib:
            f.spar(i, 7, 23, i, 23, 23, SHAFT)
            for y in (8, 16, 21):
                f.put(i, y, 23, STUD)
                f.put(i, y+1, 23, SEA)
        if a in (3, 11, 19):
            f.put(i, 3, 24, LAMP if not dry else SEA)
            f.put(i, 4, 24, GUIDE)
    f.spar(-23, 6, 23, 23, 6, 23)
    f.spar(-23, 19, 23, 23, 19, 23)
    f.spar(-4, 7, 22, 4, 7, 22, SHAFT)
    for i in (-4, 0, 4):
        f.put(i, 7, 22, LAMP if not dry else SEA)
    for s in SIDES:
        f.box(4*s, 8, 22, 4*s, 9, 23, RIM)


def _octagon(a, b):
    return max(a, b, (a+b+1)*5//7)


def _basin(m, dry):
    # 干坞中部面层下另有连续衬板。甲板下是沿船长铺设的护木。
    m.box(-24, -1, -24, 24, -1, 24, RIM)
    for s in SIDES:
        _basin_wall(_Frame(m, 1, s), dry)
        _basin_wall(_Frame(m, 1, s, True), dry)
    for x, z in product(span(-24, 24), repeat=2):
        a, b = abs(x), abs(z)
        d, r = min(a, b), max(a, b)
        o = _octagon(a, b)
        if dry:
            # 从外向内是绕行面、铆接挡边、可牺牲的八角坞底和空置的圆台轴座。
            if r > 21:
                floor = IRON if r == 23 else DECK
            elif o in (21, 20, 15, 7):
                floor = OXIDE if o in (20, 7) else RIM
            elif o > 21:
                floor = RIM if d == 17 else TEAL
            elif d == 3 or d == 11 and r <= 16:
                floor = GUIDE
            elif o <= 5:
                floor = BLACK if d == 1 or o == 5 else IRON
            else:
                floor = 'stone_bricks' if (x+3) % 7 == 0 or (z+3) % 7 == 0 else 'stone'
            if o in (8, 16, 21) and (d in (3, 10) or a == b):
                floor = SEA
            elif d == 3 and r in (6, 13, 22):
                floor = SEA
            if o <= 19 and (a == 6 or b == 6):
                m.put(x, -1, z, OXIDE)
            # 整圈棱镜天窗；立面从 24 格收至 30 格高的中心顶。
            y = max(24, 30-max(0, o-5)//3)
            if o in (4, 5, 11, 17, 22) or d == 0:
                roof = RED if o in (5, 17) else RIM
            elif o in (3, 9, 10, 20):
                roof = GLASS if o != 3 else LENS
            else:
                roof = TEAL if o <= 5 or o > 17 else IRON
        else:
            if a <= 11 and b <= 19:
                floor = DECK if a % 5 else OAK
                if b in (6, 14, 19):
                    floor = OAK
                if a == 10 or b == 18:
                    floor = RED
                if a in (3, 10) and b in (6, 14, 18):
                    floor = LAMP
            elif a == 12 or b == 20:
                floor = OXIDE
            elif d <= 2:
                floor = DECK
            else:
                floor = GUIDE if a == 17 or b == 22 else IRON if a < 18 else TEAL
            if a in (1, 10, 13):
                m.put(x, -1, z, TIMBER, axis='z')
            y = 30 - a//4
            roof = RED if b in (0, 8, 16, 23) else (
                LENS if a in (2, 3, 9, 10, 17, 18) else IVORY if a < 16 else TEAL)
        if r == 24:
            floor = DECK if d <= 2 else RIM
            m.box(x, 24, z, x, y, z, RIM if d % 7 == 4 else TEAL)
        if floor == LAMP:
            m.put(x, 0, z, LAMP, axis='y')
        else:
            m.put(x, 0, z, floor)
        m.put(x, y, z, roof)
        if y > 24:
            m.put(x, y-1, z, roof if roof in (GLASS, LENS, RED) else IRON)


def _gantry(f, z, y, spread):
    """双弦行车桁架。斜腹杆咬入两道弦材，端部嵌入墙柱。"""
    f.spar(-23, y, z, 23, y, z, SHAFT)
    f.spar(-23, y+spread, z, 23, y+spread, z)
    for x in span(-22, 22):
        up = abs(x) % (spread*2)
        up = min(up, 2*spread-up)
        f.box(x, y+max(1, up-1), z, x, y+max(1, up), z, RED)
        if abs(x) % (2*spread) == 0:
            f.put(x, y, z, SEA)
            f.put(x, y+1, z, STUD)
            f.spar(x, y+2, z, x, y+spread-1, z, 'chain')
    for s in SIDES:
        f.box(22*s, y, z, 23*s, y+spread, z, OXIDE)
        f.put(22*s, y+1, z, BRASS)


def _restraint(f, x, y):
    """干坞侧壁巨大的八角锁座。向战场凸出两格，中央方孔可透见高窗。"""
    for dx, dy in product(span(-6, 6), repeat=2):
        a, b = abs(dx), abs(dy)
        r = _octagon(a, b)
        if 3 <= r <= 6:
            f.put(x+dx, y+dy, 23, TEAL if r == 6 else BLACK)
            if r in (3, 5):
                f.put(x+dx, y+dy, 22, 'polished_blackstone_bricks' if r == 5 else STUD)
            if a == b == 3 or r == 4 and min(a, b) == 0:
                f.put(x+dx, y+dy, 22, 'pearlescent_froglight')
            if r == 4 and (a == 1 or b == 1):
                f.put(x+dx, y+dy, 22, 'purple_stained_glass')
    for s in SIDES:
        f.spar(x+3*s, y+5, 22, x+3*s, 23, 22, 'chain')
        f.spar(x+3*s, 23, 22, x+3*s, 23, 24, SHAFT)
        f.spar(x+2*s, y-5, 22, x+2*s, 7, 22, SHAFT)
        f.spar(x+2*s, 7, 22, x+2*s, 7, 24)
        f.put(x+2*s, 8, 22, BRASS)


def _dry_dock(m):
    _basin(m, True)
    # 在 43×43×23 净空之上合拢的双吊车。坞内所有横梁均在 Y24 以上。
    for t in SIDES:
        f = _Frame(m, 1, t)
        _gantry(f, 7, 24, 3)
        for s in SIDES:
            _restraint(f, 11*s, 14)
            g = _Frame(m, s, t, True)
            for x in (6, 16):
                g.spar(x, 7, 22, x, 23, 22, SHAFT)
                g.box(x-1, 8, 22, x+1, 9, 23, OXIDE)
                for y in (10, 15, 20):
                    g.put(x, y, 22, SEA)
                    g.put(x, y+1, 22, STUD)
                    g.spar(x, y, 23, x, y, 24)
            # 嵌在坞壁的管排。青色断流窗在夜间仍可辨出完整的外圈。
            for x in (9, 11, 13):
                g.spar(x, 7, 23, x, 18, 23, SHAFT)
                g.box(x, 10, 22, x, 14+(x == 11)*2, 22, GLASS)
                g.put(x, 10, 23, SEA)
                g.put(x, 16, 23, SEA)
                g.put(x, 9, 22, BRASS)
            g.spar(6, 18, 22, 16, 18, 22)
            g.spar(6, 7, 22, 16, 7, 22)
            g.box(20, 6, 22, 23, 22, 23, RIM)
            for y in (7, 13, 19):
                g.spar(20, y, 22, 23, y, 22)
                g.put(20, y+1, 22, LAMP)
    for s in SIDES:
        f = _Frame(m, s)
        f.spar(7, 24, -8, 7, 24, 8)
        f.spar(6, 25, -7, 6, 25, 7, SHAFT)
        for z in (-7, 0, 7):
            f.box(5, 24, z-1, 7, 25, z+1, OXIDE)
            f.put(6, 24, z, SEA)
            f.spar(6, 26, z, 6, 29, z, 'chain')


def _broken_mast(f, h):
    # 折面向内，高桅仍挑着半副帆，低桅在水线以上折断。缠索桩可用作短掩体。
    f.box(12, 1, 6, 16, 1, 10, OAK)
    for x, z in ((12, 8), (14, 6), (16, 8), (14, 10)):
        f.spar(x, 1, z, x, 3, z, TIMBER)
        f.put(x, 2, z, STUD)
    for x in span(13, 15):
        for z in span(7, 9):
            top = h + (x-13) - (z == 9) + (x == 14 and z == 8)
            f.spar(x, 2, z, x, top, z, TIMBER)
            f.put(x, top, z, PALE, axis='y')
    for y in (2, 4, 11, 16):
        if y < h:
            f.box(13, y, 7, 15, y, 9, RED if y == 4 else OXIDE)
            f.put(13, y, 8, LAMP if y == 4 else STUD)
    if h < 11:
        f.spar(17, 1, 6, 17, 1, 15, TIMBER)
        f.spar(18, 1, 8, 18, 1, 14, TIMBER)
        f.spar(17, 2, 7, 17, 2, 13, TIMBER)
        for z in (9, 13):
            f.spar(17, 2, z, 18, 2, z, SHAFT)
        return
    f.spar(14, 15, 3, 14, 15, 18, TIMBER)
    f.box(14, 14, 3, 14, 14, 18, OAK)
    for z in span(10, 17):
        # 帆布被风吹向舷外，卷边缝在桁上，帆脚撕成不等长的布条。
        low = (8, 9, 7, 6, 8, 10, 11, 12)[z-10]
        for y in span(low, 13):
            swell = min(2, (14-y)//2, (z-9)//2, (18-z)//2)
            x = 14+swell
            f.box(x-(swell > 0), y, z, x, y, z, RED if z == 13 else IVORY)
    for z in (3, 18):
        f.spar(14, 15, z, 14, 18, z, 'chain')
        f.spar(14, 18, z, 14, 18, 8, 'chain')
        f.put(14, 15, z, BRASS)


def _blade_mount(f):
    """艏门上方，长刀横架在两只叉形座内。护手、缠柄、刀背与翘起的刀尖分层。"""
    for s in SIDES:
        x = 9*s
        f.spar(x, 8, 21, x, 18, 21, SHAFT)
        f.spar(x, 8, 21, x, 8, 24)
        f.spar(x, 18, 21, x, 18, 24)
        f.box(x-1, 10, 20, x+1, 11, 21, RED)
        f.put(x, 11, 20, LAMP)
    f.spar(-15, 12, 20, -6, 12, 20, TIMBER)
    for x in (-15, -13, -11, -9):
        f.put(x, 12, 20, RIM if x != -15 else BRASS)
    f.box(-6, 10, 20, -5, 15, 20, BRASS)
    f.box(-4, 12, 20, 10, 12, 20, IVORY)
    f.box(-4, 13, 20, 13, 13, 20, IRON)
    f.box(8, 14, 20, 15, 14, 20, IVORY)
    f.box(13, 15, 20, 16, 15, 20, IVORY)
    f.put(14, 13, 20, SEA)
    f.put(17, 15, 20, CAP, type='top')


def _duel_deck(m):
    _basin(m, False)
    # Z 向 39 × X 向 23。断桅与舷墙从 |X|=12 起，三条支路在甲板外重合。
    for s in SIDES:
        _gantry(_Frame(m, 1, s), 16, 20, 4)
        f = _Frame(m, s)
        f.spar(12, 22, -23, 12, 22, 23, SHAFT)
        for z in (-16, -8, 0, 8, 16):
            f.spar(12, 22, z, 12, 26, z, 'chain')
            f.put(12, 22, z, LAMP)
        _broken_mast(_Frame(m, s, s), 18 if s < 0 else 6)
        for t in SIDES:
            g = _Frame(m, s, t)
            for z in (4, 12, 18):
                # 列肋自冰堆穿出，背面留一条可步行的内舷检修路。
                g.box(20, 1, z, 22, 3, z+1, RIM)
                g.spar(20, 3, z, 20, 9, z)
                g.box(20, 9, z, 21, 10, z, RED)
                g.box(21, 10, z, 22, 14, z, OXIDE)
                g.box(22, 14, z, 23, 17, z, RED)
                g.put(20, 5, z, SEA)
                g.put(21, 10, z, STUD)
                g.spar(17, 2, z, 20, 2, z, TIMBER)
                g.put(17, 1, z, OAK)
            _drift(g, 23, 8, 9 if s == t else 7, 5)
            _drift(g, 22, 16, 6 if s == t else 10, 5)
            _drift(g, 18, 22, 6, 4)
            for z in (4, 15, 19):
                g.put(12, 1, z, STUD)
                g.put(12, 2, z, LAMP)
            g.spar(12, 1, 16, 12, 1, 18)
            g.spar(6, 1, 20, 12, 1, 20, TIMBER)
            g.put(5, 1, 20, STUD)
            g.put(5, 2, 20, LAMP)
            if s != t:
                _boat(g, 16, 2, 5)
                for z in (6, 10):
                    g.spar(15, 1, z, 17, 1, z, SHAFT)
                    g.put(17, 2, z, STUD)
                    g.spar(17, 3, z, 17, 7, z, 'chain')
                    g.spar(17, 8, z, 20, 8, z, SHAFT)
                    g.spar(20, 8, z, 20, 8, 12 if z == 10 else 4)
    _blade_mount(_Frame(m, 1, -1))
    for s in SIDES:
        _screw(_Frame(m, s), 10, 13, 22, 5)


def arena(boss):
    """每次构建一座独立终场；候选互斥和概率由上游处理。"""
    m = Model()
    if boss == 'final_samurai:samurai':
        _duel_deck(m)
    elif boss == 'cataclysm:ender_guardian':
        _dry_dock(m)
    else:
        raise ValueError(boss)
    return m
