"""霜原星 · 冰封船坞外景。艏向东，南舷陷在冰里，艉还在西边的船排上。

冰面 Y16。两舷只在 |Z| >= 64 立柱，艏艉在 |X| >= 87 收口。
跨过舱区的构件从 Y47 起，普通版翻出的半条龙骨单独放在中间。
"""

from itertools import product

from blocks import Model, span


SIDES = (-1, 1)
RIM = 'polished_deepslate'
BLACK = 'deepslate_tiles'
PIN = 'chiseled_deepslate'
SHAFT = 'polished_basalt'
IRON = 'polished_andesite'
PLATE = 'smooth_stone'
SALT = 'white_concrete'
TEAL = 'cyan_terracotta'
SLATE = 'light_blue_terracotta'
RUST = 'red_terracotta'
OXIDE = 'red_nether_bricks'
KEEL = 'stripped_mangrove_log'
PALE = 'stripped_birch_log'
BEAM = 'stripped_spruce_log'
OAK = 'dark_oak_planks'
DECK = 'spruce_planks'
GOLD = 'yellow_terracotta'
OCHRE = 'orange_terracotta'
GLASS = 'cyan_stained_glass'
LENS = 'light_blue_stained_glass'
SEA = 'sea_lantern'
SNOW = 'snow_block'
ICE = 'packed_ice'
FROST = 'light_blue_concrete'
CAP = 'smooth_stone_slab'
LIP = 'polished_deepslate_slab'


def _line(m, block, *points, **props):
    """折线的台阶要共面相接，斜拉索、肘板和切断的弯肋都不能只碰角。"""
    for start, end in zip(points, points[1:]):
        delta = [b-a for a, b in zip(start, end)]
        length = max(map(abs, delta))
        p = list(start)
        m.put(*p, block, **props)
        for i in range(1, length+1):
            for j, d in enumerate(delta):
                v = start[j] + (d*i + length//2)//length
                if p[j] != v:
                    p[j] = v
                    m.put(*p, block, **props)


def _shoe(m, x, z, h):
    """船排的硬木楔、压板和一根入冰桩。"""
    m.foot(x, 14, z, RIM)
    m.box(x-1, 15, z-1, x+1, 17, z+1, BLACK)
    m.box(x-2, 18, z-1, x+2, 18, z+1, IRON)
    m.box(x-1, 19, z, x+1, h, z, OAK)
    m.box(x, 19, z, x, h, z, SHAFT, axis='y')
    m.box(x-2, h, z, x+2, h, z, BEAM, axis='x')
    for s in SIDES:
        _line(m, RIM, (x+s, 18, z), (x+3*s, h-1, z))
        m.put(x+s, h, z, PIN)


def _floe(m, x, z, a, b, height, dx, dz):
    """一片沿裂隙挤起的斜冰。外坡阶地积雪，断崖内有倾斜的蓝夹层。

    每层只铺露出的台面和侧壁。贴着外壳收边，保留里面的天然冰。
    """
    old = set()
    for i in range(height):
        u, v = x + round(dx*i/height), z + round(dz*i/height)
        w = max(1, round(a*(height-i)/height))
        d = max(1, round(b*(height-i)/height))
        cells = {(u+j, v+k) for j in span(-w, w) for k in span(-d, d)
                 if abs(j)*d + abs(k)*w <= w*d*3//2}
        y = 16+i
        for p, q in sorted(old-cells):
            m.put(p, y-1, q, SNOW if (q-p+2*i) % 9 < 6 else ICE)
        for p, q in sorted(cells):
            if (i and (p, q) not in old) or any((p+j, q+k) not in cells
                                                for j, k in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                layer = (i+(p+2*q)//3) % 11
                mat = SLATE if i < 2 else FROST if layer in (0, 1) else ICE
                if i > 3 and p-u == (i//5) % 3 - 1 and (q-v)*dz <= 0:
                    mat = LENS
                # 收进一格的截面下也垫一格，否则上下两圈只会碰棱。
                if (p, q) in old and (p, y-1, q) not in m.blocks:
                    m.put(p, y-1, q, ICE)
                m.put(p, y, q, mat)
        old = cells
    for p, q in sorted(old):
        m.put(p, 16+height, q, SNOW)


def _icicle(m, x, y, z, length):
    m.put(x, y, z, SNOW)
    m.box(x, y-length, z, x, y-1, z, ICE)
    m.put(x, y-length, z, LENS)


def _sheer(x, side):
    # 同一条舷弧在断口两边错开。艏段的横倾量为十格。
    if x > 0:
        return 45 + (x*x)//930 - 5*side
    return 46 + (x*x)//1450 + side


def _wale(y, top):
    # 从船底向舷缘逐层外撇，最上方又向内收。
    return 64 + sum(y >= h for h in (19, 22, 27, 34, top-8)) - (y >= top-2)


def _side_plate(x, y, top):
    height = top-y
    panel = (x+2*(y//4))//7
    if height == 0:
        return BEAM
    if height == 1:
        return RUST
    if height in (2, 6):
        return PLATE
    if height < 6:
        # 白色舷带内嵌一排削角的圆舷窗。
        r = abs((x+4) % 9-4) + abs(height-4)
        return GLASS if r < 2 else IRON if r == 2 else SALT
    if height == 7:
        return SLATE
    if y <= 21:
        return OXIDE if y <= 17 or panel % 5 == 2 else RUST
    if y in (22, 23, 30, 31):
        return BLACK if y in (22, 30) else OAK
    if y == 24:
        return GOLD
    return TEAL if panel % 4 else SLATE


def _flank(m, end, side):
    """破损的舷板。每个可能的登陆平台向外都有一整道开口，上下错层。"""
    for u in span(5, 87):
        x = end*u
        top = _sheer(x, side)
        portal = abs(u % 30-15) <= 6
        for y in span(15, top):
            # 下舷的断茬深，上舷有几根保留到断口以外的护木。
            cut = 11 + 3*end + 2*side + (top-y)//4 + (y//3*7+side) % 5
            if u < cut and not (top-y <= 1 and u >= 10+end*4):
                continue
            if portal and (y <= 23 or 31 <= y <= 38):
                continue
            # 外板剥落的地方露出两层横梁，另一舷保留整段水线漆。
            if side == end and 22 < u < 69 and 25 < y < top-7:
                if y not in (29, 30, 31) and abs(u % 30) > 2:
                    continue
            z = _wale(y, top)
            mat = _side_plate(x, y, top)
            props = {'axis': 'x'} if mat == BEAM else {}
            m.box(x, y, side*_wale(max(15, y-1), top), x, y, side*z, mat, **props)
            if y in (29, top):
                m.box(x, y, side*64, x, y, side*z, DECK if y == top else OAK)
                m.put(x, y, side*64, KEEL, axis='x')
                m.put(x, y, side*z, BEAM, axis='x')
            if y == top-7 or y == 23:
                m.put(x, y, side*(z+1), BLACK)
            if y == top and (u+side*6) % 19 < 12:
                m.put(x, y+1, side*z, CAP, type='bottom')
                if u % 19 in (4, 5, 6, 7):
                    m.put(x, y+1, side*(z-1), SNOW)

    # 外翻弯肋从内面贴住纵梁。三道加厚肋落在船排接点上。
    for i, u in enumerate((24, 30, 36, 54, 60, 66, 84)):
        x = end*u
        top = _sheer(x, side)
        if u in (30, 60, 84):
            _shoe(m, x, 66*side, 22)
        for y in span(16, top+1):
            z = _wale(y, top)
            m.box(x, y, side*z, x, y, side*(z+1), OXIDE if y < 24 else RUST)
            if i % 3 == 1:
                m.put(x, y, side*(z+2), SHAFT, axis='y')
                m.box(x-1, y, side*z, x+1, y, side*z, OXIDE)
            if y in (22, 29, top-7, top):
                m.box(x, y, side*64, x, y, side*(z+2), KEEL, axis='z')
                m.put(x, y, side*(z+2), PIN if y != 29 else GOLD)
        if u in (24, 54, 66):
            _icicle(m, x, top, side*71, 2+i)
        # 垂直肋板托住每层残存的木甲板。
        for y in (29, top):
            _line(m, RIM, (x, y-4, side*66), (x, y, side*64))
            m.box(x, y-1, side*64, x, y-1, side*67, IRON)

    # 扯开的方肩长榫与叉形短榫，端面有两个不同高度的黄铜管套。
    root = end*24
    y = _sheer(root, side)
    tip = -3 if end < 0 else 9
    for z in ((64, 65, 66) if end < 0 else (64, 67)):
        m.box(root, y, side*z, tip, y+1, side*z, KEEL, axis='x')
        m.box(tip, y, side*z, tip, y+1, side*z, PALE, axis='x')
    for t in (13, 21):
        m.box(end*t, y+1, side*64, end*t, y+1, side*67, RIM)
        m.put(end*t, y+1, side*67, PIN)
    b = y-2
    outlet = 22 if y < 42 else tip+3*end
    m.box(root, b, side*65, outlet, b, side*65, SHAFT, axis='x')
    m.box(outlet, b-1, side*64, outlet, b+1, side*66, GOLD)
    m.put(outlet, b, side*65, SEA)
    m.put(outlet-end, b, side*65, GLASS)


def _stem(z, y):
    # 水线短，艏楼前倾。横剖面由两段折角收成破冰刃。
    u = abs(z)
    rake = min(19, 9+max(0, y-16)//3)
    return 87 + round(rake*(65-u)*(100-u//2)/6500)


def _bow_top(z):
    return 53 - round(z/13) + (65-abs(z))**2//990


def _anchor(m, side):
    """斜靠在锚唇上的无杆锚。锚爪两片向上卷，锚冠在最下端。"""
    z = 23*side
    top = _bow_top(z)-10
    x = _stem(z, top)+3
    m.box(x-5, top-2, z-2, x-1, top+2, z+2, RIM)
    m.box(x-1, top-1, z-1, x, top+1, z+1, IRON)
    m.put(x, top, z, BLACK)
    m.put(x+1, top, z, PIN)
    m.box(x+1, top-4, z, x+1, top-1, z, 'chain', axis='y')
    m.box(x, top-13, z-1, x, top-4, z+1, BLACK)
    m.box(x+1, top-13, z, x+1, top-4, z, SHAFT, axis='y')
    m.box(x-1, top-13, z-2, x+1, top-12, z+2, RIM)
    m.box(x+1, top-5, z-1, x+1, top-5, z+1, IRON)
    m.put(x+1, top-12, z, PIN)
    for s in SIDES:
        for h in (12, 13):
            _line(m, BLACK, (x, top-h, z+s), (x, top-h+1, z+4*s),
                  (x, top-h+4, z+6*s))
        m.box(x, top-9, z+5*s, x+1, top-8, z+7*s, RIM)
        m.box(x, top-7, z+5*s, x+1, top-7, z+6*s, IRON)


def _bow(m):
    for z in span(-65, 65):
        u = abs(z)
        top = _bow_top(z)
        x = _stem(z, top)
        for y in span(15, top):
            d = top-y
            a = _stem(z, y)
            low = min(_stem(z, y-1), _stem(min(u+1, 65), y))
            if d == 0:
                mat = RIM
            elif d in (1, 2):
                mat = RUST
            elif d < 8:
                r = abs((u+5) % 10-5) + abs(d-5)
                mat = GLASS if r < 2 else IRON if r == 2 else SALT
            elif d in (8, 9):
                mat = SLATE if d == 8 else BLACK
            elif y < 24+u//20:
                mat = RUST if (u//6 + y//3) % 4 else OXIDE
            elif y == 24+u//20:
                mat = GOLD
            else:
                mat = TEAL if (y//4+u//7) % 4 else SLATE
            if u <= 2:
                mat = OXIDE if u else BLACK
            elif u in (9, 33, 49, 62):
                mat = RIM if d >= 8 else PLATE
            m.box(low, y, z, a, y, z, mat)
            if d in (0, 9) or u <= 1 or y == 23+u//20:
                m.put(a+1, y, z, IRON if u <= 1 else BLACK)
            if u in (0, 13, 36, 51, 63) and y in (16, 32) and a > 87:
                m.box(87, y, z, a-1, y, z, OAK)
        # 破冰艏的弧形甲板，向内逐级收成中脊和两侧扇骨。
        tail = 87 if u >= 56 else x-9
        if u <= 10:
            tail = 69 + u
        if u in (13, 24, 36, 51):
            tail = 80
        for j in span(tail, x):
            mat = IRON if j == x-1 else RIM if j == tail else DECK
            if u % 7 == 0:
                mat = OAK
            m.put(j, top, z, mat)
            if u in (0, 10, 13, 24, 36, 51) or top != _bow_top(z+1):
                m.put(j, top-1, z, OXIDE)
        if u % 11 < 6:
            m.put(x, top+1, z, CAP, type='bottom')
        if u in (5, 15, 31, 43, 54, 60):
            _icicle(m, x+1, top, z, 1+u % 5)
    for side in SIDES:
        _anchor(m, side)
        for u in (13, 36, 51):
            z = u*side
            _line(m, RIM, (87, 17, z), (87, 34, z), (_stem(z, 46)-1, 46, z))
        # 嵌进冰面的切削刃、上翘的艏柱和两座收链绞盘。
        for y in span(15, 59):
            x = _stem(0, y)
            m.box(x, y, side, x+1, y, side, RUST if y > 47 else OXIDE)
            m.put(x+2, y, side, PIN if y % 7 == 0 else RIM)
        x, z = 91, side*6
        h = _bow_top(z)
        m.box(x-3, h+1, z-2, x+3, h+1, z+2, IRON)
        for t in SIDES:
            m.box(x+2*t, h+2, z-1, x+2*t, h+4, z+1, RIM)
            m.put(x+3*t, h+3, z, PIN)
        m.box(x-1, h+2, z-1, x+1, h+3, z+1, OAK)
        m.box(x-1, h+4, z, x+1, h+4, z, SHAFT, axis='x')
        m.box(x+3, h+2, z, x+10, h+2, z, 'chain', axis='x')
        m.box(x+11, h, z, x+12, h+2, z, BLACK)
    m.box(105, 57, -1, 107, 60, 1, RIM)
    m.box(105, 61, -1, 107, 61, 1, GOLD)
    m.put(106, 62, 0, SEA)


def _ice_belt(m, side):
    """艏柱两侧向后掠的包角，沿水线逐渐变薄。锚爪与包角之间留出凹槽。"""
    for u in span(3, 62):
        z = side*u
        h = 27+u//20 + max(0, 14-u)//2
        if 14 <= u <= 31:
            continue
        for y in span(h-2, h):
            x = _stem(z, y)
            m.put(x+1, y, z, RIM if y < h else IRON)
            if u < 13:
                m.put(x+2, y, z, OXIDE if y < h else GOLD)
            elif u % 6 in (2, 3):
                m.put(x+2, y, z, PIN if y == h-1 else RIM)
        if u not in (6, 12, 34, 46, 58):
            continue
        for y in span(19+u//20, _bow_top(z)-10):
            x = _stem(z, y)
            m.put(x+1, y, z, RIM if y < h else IRON)
            if y < h:
                m.put(x+2, y, z, RUST)
            elif (y-h) % 5 == 0:
                m.put(x+2, y, z, PIN)
    # 成对的圆形拖缆孔，套环上缘藏在舷带下，下面是凝固的流痕。
    for u in (40, 52):
        z = u*side
        y = _bow_top(z)-13
        for j, k in product(span(-3, 3), repeat=2):
            r = j*j+k*k
            if r > 10:
                continue
            x = _stem(z+k, y+j)
            m.put(x+1, y+j, z+k, BLACK if r < 4 else OCHRE)
            if r >= 4:
                m.put(x+2, y+j, z+k, GOLD if r <= 6 else RIM)
        _icicle(m, _stem(z, y-3)+2, y-3, z, 2 if u == 40 else 4)


def _screw(m, side):
    """双桨反向，南舷桨下叶崩落。轴穿过船排上的轴瓦，环罩吊在艉板下。"""
    y, z = 27, 25*side
    _shoe(m, -92, z, 24)
    m.box(-101, y-1, z-1, -87, y+1, z+1, SHAFT, axis='x')
    m.box(-95, y-2, z-2, -93, y+2, z+2, RIM)
    m.box(-92, 24, z-1, -90, 36, z+1, OXIDE)
    m.box(-98, 35, z-1, -89, 36, z+1, BLACK)
    m.box(-95, 26, z-1, -87, 28, z+1, SHAFT, axis='x')
    for j, k in product(span(-11, 11), repeat=2):
        r = j*j+k*k
        if 88 <= r < 125:
            mat = TEAL if r < 103 else RIM
            m.box(-101, y+j, z+k, -100, y+j, z+k, mat)
            if r >= 103:
                m.put(-102, y+j, z+k, IRON if min(abs(j), abs(k)) > 1 else OXIDE)
        elif r <= 10:
            m.box(-103, y+j, z+k, -98, y+j, z+k, RIM if r > 6 else OCHRE)
            if r < 5:
                m.put(-104, y+j, z+k, GOLD)
    m.put(-104, y, z, PIN)
    # 桨叶先张开再收尖，迎水缘和背水缘差一格桨距。
    for blade in range(4):
        for r, (low, high) in enumerate(((-1, 1), (-2, 1), (-2, 2), (-2, 2),
                                        (-1, 3), (0, 3), (1, 3), (2, 2)), 1):
            if side > 0 and blade == 2 and r > 3:
                break
            for q in span(low, high):
                j, k = r, q
                for _ in range(blade):
                    j, k = -k, j
                x = -102 if q == low else -100 if q == high else -101
                m.box(x, y+j, z+k*side, -101, y+j, z+k*side,
                      OCHRE if q == high else GOLD if q == low or r >= 7 else 'terracotta')
    for t in SIDES:
        # 桨罩下的固定楔，留出叶片转动的内径。
        m.box(-102, 16, z+t*9, -99, 18, z+t*6, OAK)
        _line(m, OXIDE, (-100, 18, z+t*8), (-96, 21, z+t*12), (-90, 32, z+t*14))
        m.box(-101, 34, z+t*7, -93, 36, z+t*7, OXIDE)
        m.put(-102, 35, z+t*7, PIN)


def _transom(z):
    u = abs(z)
    return -98 + max(0, u-23)**2//168


def _stern(m):
    for side in SIDES:
        _screw(m, side)
        # 两侧折开的船排支脚，托至船艉转角。
        for u in (43, 56):
            z = u*side
            _shoe(m, -92, z, 22)
            _line(m, SHAFT, (-92, 22, z), (-92, 26, z), (-88, 34, z), axis='y')
            _line(m, RIM, (-92, 22, z), (-96 if u < 50 else -93, 34, z))
            m.box(_transom(z), 32, z-1, -87, 33, z+1, KEEL, axis='x')
            m.box(-93, 24, z-1, -91, 24, z+1, IRON)
            m.put(-94, 24, z, PIN)
        _line(m, OXIDE, (-92, 22, 43*side), (-92, 32, 56*side))
        _line(m, RIM, (-92, 22, 56*side), (-92, 32, 43*side))

    # 宽艉板，底边避开桨罩，边缘渐渐变为露骨的翼板。
    for z in span(-65, 65):
        x = _transom(z)
        u = abs(z)
        top = 51+round(z/65)
        base = 28 + max(0, 8-abs(u-25)//2) - max(0, u-47)//3
        for y in span(base, top):
            d = top-y
            rise = min(3, max(0, 39-y)//3)
            a = min(-87, x+rise)
            if y < 39:
                mat = OXIDE if y == base or u % 9 == 0 else RUST if y <= base+3 else TEAL
            elif d in (0, 1, 8, 9):
                mat = OAK if d == 0 else BLACK if d == 9 else RUST
            elif 3 <= d <= 6:
                corner = abs((u+4) % 9-4) + abs(4.5-d)
                mat = GLASS if corner < 4 else IRON if corner < 5 else PLATE
                if u % 9 == 0:
                    mat = RIM
            else:
                mat = SALT if d <= 7 else SLATE
            back = min(-87, x+min(3, max(0, 40-y)//3))
            m.box(a, y, z, back, y, z, mat)
            if d in (0, 7, 10) or y == base or u % 9 == 0:
                m.put(a-1, y, z, GOLD if d == 10 else RIM if y == base else IRON)
            if u % 9 == 0 and d == 4:
                m.put(a-1, y, z, SEA if u % 27 == 0 else PIN)
        # 楼窗下的挑台，顶面木板收进机舱上方的两根纵梁。
        m.box(x-2, top-8, z, x, top-8, z, OAK)
        m.box(x, top, z, -87, top, z, OAK if u % 8 == 0 else DECK)
        m.put(x-1, top+1, z, CAP, type='bottom')
        if u % 8 == 0:
            m.box(x, top-1, z, -87, top-1, z, KEEL, axis='x')
            _line(m, RIM, (x-2, top-8, z), (x, top-11, z))
        if (z+5) % 17 in (0, 1, 2):
            _icicle(m, x-2, top-8, z, 2+u % 6)

    # 舵叶折向一侧，外露舵销夹在艉柱和压冰的暗红龙骨末端之间。
    m.box(-96, 16, -2, -87, 33, 2, OXIDE)
    m.box(-99, 17, -1, -97, 36, 1, SHAFT, axis='y')
    for i in range(10):
        x, z = -99-i, i//3
        m.box(x, 17+i//5, z, x, 30-i//3, z+1, RUST if i < 8 else TEAL)
        for h in (19, 25):
            m.box(x, h, z-1, x, h, z+2, RIM)
            m.put(x, h, z+2, PIN if i % 4 == 0 else IRON)


def _knees(m, end, side):
    """舱壁外沿的角肘。贴到两列外舱的边柱，上口抓住横肋，下口靠住冰面。"""
    for u in (7, 23, 37, 53):
        z = u*side
        x = end*87
        m.box(x, 15, z, x, 46, z, KEEL, axis='y')
        for h in (16, 32):
            outer = _stem(z, h) if end > 0 else _transom(z)
            m.box(x, h, z-1, x, h, z+1, IRON)
            m.put(x, h, z, PIN)
            if end < 0 and h == 16:
                # 艉板底下悬空给双桨，支架从冰面向内托住轴座。
                _line(m, RIM, (x, h, z), (-91, h+5, z), (-91, 32, z))
            else:
                m.box(x+end, h, z, outer, h, z, BEAM, axis='x')
                _line(m, OXIDE, (x, h+5, z), (x+end*min(5, abs(outer-x)), h, z))
        outside = _stem(z, 44) if end > 0 else _transom(z)
        m.box(x, 44, z, outside, 44, z, SHAFT, axis='x')
        if end < 0:
            m.box(x, 45, z, x, 50, z, OXIDE)
        else:
            _line(m, OXIDE, (x, 46, z), (outside, _bow_top(z)-1, z))


def _crossbeam(m, x):
    """船肋的上弧。两头直落舷梁，中间抬高，形成穿过甲板残片的拱腹。"""
    fore = x > 0
    for side in SIDES:
        z = 66*side
        h = _sheer(x, side)
        seat = 50-2*side if fore else 48
        m.box(x-1, min(h, seat), z, x+1, max(h, seat)+1, z, OXIDE)
        _line(m, KEEL, (x, seat, z), (x, seat, 57*side), (x, 51, 42*side),
              (x, 51, 0), axis='z')
        _line(m, RIM, (x, seat-1, z), (x, seat-1, 57*side),
              (x, 47, 40*side), (x, 47, 0))
        for i in span(0, 54):
            d = min(i % 10, 10-i % 10)
            y = 47 + min(4, d)
            if i >= 40:
                y = min(y, 51-(i-40)*(51-seat)//15)
            if i % 10 == 0:
                m.box(x, 47, i*side, x, 51, i*side, SHAFT, axis='y')
                m.put(x, 49, i*side, PIN)
            elif 47 < y < 51:
                m.box(x, y-1, i*side, x, y, i*side, RUST)
        for u in (19, 39, 59):
            y = 50 if u < 40 else seat
            m.box(x-1, y, u*side, x+1, y+1, u*side, OXIDE)
            m.put(x, y, u*side, GOLD)
        for u in (63, 64):
            m.box(x-2, seat, u*side, x+2, seat, u*side, IRON)
        if x == -60:
            m.box(x-2, 51, 42*side, x+2, 51, 0, DECK)
            for j in (-2, 2):
                m.box(x+j, 50, 42*side, x+j, 50, 0, BEAM, axis='z')


def _backbone(m):
    """艉楼和艏桅各有独立的承重纵梁。中跨已断，不能搭成固定的回路。"""
    for x in (-84, -60, -36, 60):
        _crossbeam(m, x)
    for side in SIDES:
        for u in (12, 39):
            z = u*side
            tip = -26 if u == 12 else -29+side*4
            m.box(-89, 50, z-1, tip, 50, z+1, DECK)
            m.box(-90, 49, z, tip-1, 49, z, KEEL, axis='x')
            for x in (-84, -72, -60, -48, -36):
                m.box(x-1, 49, z-1, x+1, 50, z+1, RIM)
                m.put(x, 50, z, PIN)
            m.box(tip, 50, z-1, tip, 50, z+1, PALE, axis='x')
            m.box(tip-3, 47, z, tip-3, 49, z, SHAFT, axis='y')
            m.put(tip-3, 47, z, GOLD)
        # 艏侧的纵梁穿进斜甲板，在舷外断开的地方只剩一层弯木。
        for u in (8, 36):
            z = u*side
            tip = 28+side*3 if u == 8 else 27-side*3
            top = _bow_top(z)
            _line(m, KEEL, (tip, 48, z), (36, 49, z), (60, 50, z),
                  (72, top-2, z), (91, top-2, z), axis='x')
            _line(m, OXIDE, (tip, 49, z), (36, 50, z), (60, 51, z),
                  (72, top-1, z), (91, top-1, z))
            for x in (tip, tip+7, 44, 60, 72, 84):
                y = 49 if x < 36 else 50 if x < 60 else 51 if x == 60 else top-1
                m.box(x, y-1, z-1, x, y, z+1, RIM)
                m.put(x, y, z, PIN)
            if u == 36:
                _line(m, RIM, (60, 49, z), (72, 47, 48*side), (87, 47, 56*side))
        # 脱落的天窗只剩侧框，背后可俯看拼图实际长出的房顶。
        m.box(53, 51, 8*side, 67, 51, 13*side, DECK)
        m.box(53, 51, 13*side, 67, 52, 13*side, OAK)
        for x in (53, 60, 67):
            m.box(x, 51, 13*side, x, 51, 0, BEAM, axis='z')
        for x in span(54, 66):
            if x != 60 and (x < 58 or side < 0 or x % 3):
                m.box(x, 51, 5*side, x, 51, 7*side, GLASS if x % 3 else TEAL)
    m.box(56, 51, -4, 64, 51, 4, OAK)


def _funnel(m, x, height):
    """后掠烟囱，黑色空管口和折雪帽。背风面留下两条纵向的烟渍。"""
    for y in span(52, height):
        offset = (y-52)//5
        for i, j in product(span(-4, 4), repeat=2):
            r = max(2*abs(i), 2*abs(j), abs(i)+abs(j)+2)
            if not (r in (7, 8) or r == 9 and y in (52, height-3, height)):
                continue
            mat = RUST if i > -3 else OXIDE
            if y >= height-3:
                mat = RIM if y == height else BLACK
            elif y in (height-7, height-6):
                mat = SALT if i > -3 else PLATE
            elif y == height-8:
                mat = GOLD
            elif y <= 53:
                mat = TEAL
            if i == -4 and abs(j) == 1:
                mat = BLACK
            m.put(x+i-offset, y, j, mat)
            if offset and (y-52) % 5 == 0:
                m.put(x+i-offset+1, y, j, mat)
    for side in SIDES:
        _line(m, SHAFT, (x+6, 52, side*6), (x+3, 58, side*4), axis='y')
        m.put(x+6, 52, side*6, PIN)


def _bridge(m):
    # 烟道座的双脊压在两根纵梁上。顶面分出百叶和三道踏板。
    for x in span(-88, -55):
        w = 12-max(0, abs(x+72)-12)
        m.box(x, 51, -w, x, 51, w, DECK if x % 6 else OAK)
        for side in SIDES:
            z = w*side
            m.put(x, 51, z, RIM)
            if x % 6 < 4:
                m.put(x, 52, z, CAP, type='bottom')
            if x % 2 and -86 < x < -62:
                m.box(x, 52, side*7, x, 52, side*9, LIP, type='bottom')
            if x % 7 == 0:
                m.box(x, 50, z, x, 50, 0, KEEL, axis='z')
    _funnel(m, -80, 65)
    _funnel(m, -64, 68)

    # 舵楼下窄上宽。两层带窗前壁逐级前探，翼台伸出玻璃转角之外。
    for z in span(-21, 21):
        a = abs(z)
        front = -31 - max(0, a-8)//2
        rear = -52 + max(0, a-11)//2
        m.box(rear, 51, z, front, 51, z, DECK if a % 5 else OAK)
        m.put(front, 51, z, RIM)
        if a in (0, 6, 12, 18, 21):
            m.box(-56, 50, z, front, 50, z, KEEL, axis='x')
        if a > 17:
            m.box(rear, 52, z, rear, 52, z, RIM)
            m.put(front, 52, z, RIM)
            if a == 21:
                m.box(rear, 52, z, front, 52, z, IRON)
                m.put(front, 53, z, SEA)
                m.put(front, 54, z, 'red_stained_glass' if z < 0 else 'green_stained_glass')
            continue
        for y in span(52, 62):
            upper = y >= 56
            w = 17 if upper else 14
            if a > w:
                continue
            lo = rear+(1 if upper else 2)
            hi = front-(1 if upper else 4)+(y >= 60)
            if y in (56, 62):
                m.box(lo-1, y, z, hi+2, y, z, TEAL if y == 62 else RIM)
                m.put(hi+2, y, z, SALT)
                if y == 62 and a in (0, 5, 10, 15):
                    m.box(lo, y, z, hi, y, z, IRON)
                continue
            for x in span(lo, hi):
                if x not in (lo, hi) and a < w:
                    continue
                t = a if a < w else x-lo
                if y in (53, 54, 58, 59, 60) and t % 5 and a != w-1:
                    mat = GLASS if y < 60 else LENS
                elif y in (52, 57):
                    mat = TEAL if y == 52 else OCHRE
                elif y in (55, 61) or a == w:
                    mat = SALT
                else:
                    mat = PLATE
                m.put(x, y, z, mat)
                if x == hi and y == 60:
                    m.put(x-1, y, z, mat)
        if a in (5, 10, 15):
            m.put(front, 61, z, SEA)
            m.put(front+1, 61, z, LIP, type='top')
    for side in SIDES:
        m.box(-51, 50, side*12, -51, 50, side*21, SHAFT, axis='z')
        _line(m, OXIDE, (-43, 51, side*18), (-43, 56, side*16))
        m.box(-47, 57, side*17, -47, 61, side*17, IRON)
        m.box(-49, 63, side*10, -45, 63, side*11, SNOW)
    # 观测桅，横置的扁雷达和偏心的小信号灯。
    m.box(-46, 63, -2, -43, 63, 2, RIM)
    m.box(-45, 64, -1, -44, 66, 1, PLATE)
    m.box(-45, 65, -9, -45, 65, 9, SHAFT, axis='z')
    m.box(-45, 66, -7, -45, 66, 7, SALT)
    m.box(-44, 67, 0, -44, 69, 0, SHAFT, axis='y')
    m.put(-44, 70, 0, SEA)
    m.box(-45, 66, 6, -45, 68, 6, RUST)


def _foremast(m):
    """断桅向艏倒下。横桁只剩左舷一整根，破缆一端仍系在甲板上。"""
    m.box(57, 52, -2, 63, 53, 2, RIM)
    for z in (-1, 0, 1):
        for i in (0, 1, 2):
            _line(m, KEEL if z else SHAFT, (59+i, 54, z), (63+i, 61, z),
                  (70+i, 67, z), axis='y')
        m.put(71, 68, z, PALE, axis='x')
    _line(m, BEAM, (63, 65, -18), (63, 61, 0), (63, 59, 9), axis='z')
    _line(m, RIM, (63, 64, -18), (63, 60, 0), (63, 58, 9))
    for z in (-3, 3):
        _line(m, BLACK, (71, 67, 0), (71, 67, z), (90, 57, z))
    _line(m, BLACK, (63, 65, -18), (60, 52, -32), (60, 51, -36))
    m.box(63, 53, 9, 63, 57, 9, 'chain', axis='y')
    m.put(63, 52, 9, PIN)
    # 绕在桁头上的残帆，沿风向撕成三条逐渐变短的布幅。
    for k, h in enumerate((4, 6, 5, 2, 3, 4, 2, 1)):
        z = k-17
        y = 63-k//4
        m.box(63, y-1, z, 63, y, z, SALT)
        _line(m, PLATE if k in (0, 4) else SALT,
              (63, y-1, z), (63-h//2, y-h, z))


def _crane_tower(m, side):
    """行车轨道外的一对门架腿。分叉的柱脚跨在船排两侧，斜撑抱住轨梁。"""
    z = 71*side
    for t in SIDES:
        x = 30+6*t
        _shoe(m, x, z, 21)
        m.box(x-1, 21, z-1, x+1, 24, z+1, RIM)
        m.box(x-1, 23, z-1, x+1, 23, z+1, GOLD)
        for y in span(25, 58):
            j = x-t*((y-25)//10)
            m.box(j-1, y, z, j+1, y, z, OCHRE if y % 9 else RIM)
            m.put(j, y, z+side, GOLD if y % 9 else PIN)
            m.put(j, y, z-side, SHAFT, axis='y')
        _line(m, RIM, (30+t*3, 50, z), (30+t*3, 57, 59*side),
              (30+t*3, 58, 52*side))
        _line(m, GOLD, (30+t*3, 51, z), (30+t*3, 58, 59*side))
        m.box(30+t*3, 57, side*69, 30+t*3, 66, side*69, OCHRE)
    for y in (25, 35, 45):
        d = 6-(y-25)//10
        _line(m, IRON, (30-d, y, z), (29+d, y+10, z))
        _line(m, RIM, (30+d, y, z), (31-d, y+10, z))
        m.box(30-d, y, z, 30+d, y, z, BLACK)
        m.put(30, y+5, z+side, PIN)
    m.box(26, 55, 69*side, 34, 58, 72*side, RIM)
    m.box(26, 58, 69*side, 34, 58, 72*side, GOLD)
    for x in (27, 33):
        m.put(x, 56, 73*side, SEA)
        m.put(x, 57, 73*side, LIP, type='top')


def _grab(m, z, bottom):
    """停在断面上方的行车小车。双索绕过滑轮，下钳扣拢，不落入舱区。"""
    m.box(26, 57, z-4, 34, 58, z+4, RIM)
    m.box(27, 56, z-3, 33, 56, z+3, GOLD)
    for s in SIDES:
        for x in (26, 34):
            m.box(x, 58, z+2*s, x, 60, z+4*s, BLACK)
            m.put(x, 59, z+3*s, PIN)
        m.box(30+2*s, bottom+4, z, 30+2*s, 55, z, 'chain', axis='y')
        m.box(30+2*s, bottom+4, z-1, 30+2*s, bottom+5, z+1, RIM)
        m.put(30+3*s, bottom+4, z, PIN)
        for k in (-1, 1):
            _line(m, BLACK, (30+2*s, bottom+4, z+k), (30+3*s, bottom+2, z+k),
                  (30+s, bottom, z+k), (30, bottom, z+k))
        m.box(30+s, bottom, z-1, 30+s, bottom, z+1, IRON)
        m.put(30+3*s, bottom+2, z, GOLD)
    m.box(28, bottom+4, z, 32, bottom+4, z, OCHRE)


def _gantry(m):
    for side in SIDES:
        _crane_tower(m, side)
    # 桁架双弦之间的斜腹杆在最高点反向，闭合到另一根弦上。
    for x in (27, 33):
        m.box(x, 59, -70, x, 60, 70, OCHRE)
        m.box(x, 59, -70, x, 59, 70, BLACK)
        m.box(x, 66, -70, x, 66, 70, GOLD)
        for i in range(20):
            z = -70+i*7
            a, b = (60, 66) if i % 2 else (66, 60)
            _line(m, GOLD, (x, a, z), (x, b, z+7))
            m.put(x, a, z, PIN)
            if i % 2 == 0:
                m.box(x, 61, z, x, 65, z, RIM)
                m.box(x, 67, z, x, 67, z+2, CAP, type='bottom')
    for z in range(-70, 71, 7):
        m.box(28, 59, z, 32, 59, z, SHAFT, axis='x')
        if z % 14 == 0:
            m.box(28, 66, z, 32, 66, z, RIM)
            m.put(30, 58, z, SEA)
    for z, y in ((-48, 49), (-20, 47), (22, 50)):
        _grab(m, z, y)
    # 驾驶室挂在南端内侧，前窗朝向三组吊具。
    m.box(23, 55, 48, 27, 55, 54, BLACK)
    m.box(23, 56, 48, 27, 56, 54, OCHRE)
    for x in (23, 27):
        m.box(x, 57, 48, x, 59, 54, GLASS)
        for z in (48, 52, 54):
            m.box(x, 57, z, x, 59, z, GOLD)
    for z in (48, 54):
        m.box(24, 57, z, 26, 59, z, GLASS if z == 48 else TEAL)
    m.box(22, 60, 47, 27, 60, 55, IRON)
    m.box(23, 61, 49, 26, 61, 53, SNOW)
    for z in (49, 53):
        _line(m, OCHRE, (23, 60, z), (27, 66, z))
        m.put(23, 55, z, SEA)


def _davits(m, x, side, boat):
    """同型艇架的两种状态。外侧的滑轮在艇梆正上方，吊索承在两道肋上。"""
    for t in SIDES:
        j = x+t*6
        h = _sheer(j, side)
        z = 71*side
        m.box(j-1, h, side*65, j+1, h+1, side*67, RIM)
        for dx in (0, t):
            _line(m, PLATE if not dx else IRON, (j+dx, h+2, side*66),
                  (j+dx, h+5, side*66), (j+dx, h+7, side*69), (j+dx, h+7, z))
        m.box(j, h+6, z, j, h+7, z, RIM)
        m.put(j+t, h+6, z, PIN)
        low = 44 if boat else h-t*3
        m.box(j, low+1, z, j, h+5, z, 'chain', axis='y')
        if boat:
            m.box(j, low, side*69, j, low, side*73, BEAM, axis='z')
            m.box(j, low-3, z, j, low-1, z, OAK)
        else:
            m.put(j, low, z, PIN)
            m.box(j, low-1, z, j+t, low-1, z, RIM)
            m.put(j+t, low, z, LIP, type='bottom')
    if not boat:
        return
    for i in span(-10, 10):
        a = abs(i)
        w = 2-max(0, a-7)//2
        y = 40+max(0, a-6)//2
        m.box(x+i, y, side*70, x+i, y, side*72, OXIDE)
        m.put(x+i, y, side*71, OAK)
        m.box(x+i, y+1, side*(71-w), x+i, y+1, side*(71+w), OCHRE)
        for t in SIDES:
            z = side*(71+w*t)
            m.put(x+i, y+2, z, SALT if 2 <= a <= 4 else OCHRE)
            m.put(x+i, y+3, z, OAK)
        if a in (0, 5, 9, 10):
            m.box(x+i, y+2, side*70, x+i, y+2, side*72, DECK)
        if a == 10:
            m.put(x+i, y+3, side*71, OAK)


def _snowdrifts(m):
    """上风口只剩压在护木内的雪，背风面在系缆桩和前后甲板堆成阶地。"""
    for side in SIDES:
        for u in (14, 34, 54):
            for end in SIDES:
                z = u*side
                x = _transom(z)+3 if end < 0 else _stem(z, 53)-3
                h = 51+round(z/65) if end < 0 else _bow_top(z)
                if end > 0 and u == 54:
                    x = 88
                for offset in (-1, 1):
                    j = z+offset
                    m.box(x, h, j, x, h+2, j, SHAFT, axis='y')
                    m.put(x, h+3, j, LIP, type='bottom')
                m.box(x, h+2, z-2, x, h+2, z+2, OAK)
                for i in span(-4, 6):
                    j = z+i*side
                    y = 51+round(j/65) if end < 0 else _bow_top(j)
                    a = _transom(j) if end < 0 else _stem(j, y)
                    for d in range(1, 2+(6-abs(i))//2):
                        p = a-end*d
                        if (p, y, j) in m.blocks and (p, y+1, j) not in m.blocks:
                            m.put(p, y+1, j, SNOW if d < 3 else CAP,
                                  **({} if d < 3 else {'type': 'bottom'}))
        for x in (-84, -60, -36, 60):
            for t in SIDES:
                for i in range(4, 14):
                    j = x+t*i
                    if abs(j) >= 87:
                        break
                    h = _sheer(j, side)
                    z = _wale(h, h)*side
                    for d in range(1, 1+(14-i)//3):
                        p = (j, h+1, z-d*side)
                        if p not in m.blocks and (j, h, p[2]) in m.blocks:
                            m.put(*p, SNOW)


def _pack_ice(m):
    """碎冰只堆在桩间与艏侧，躲开所有登陆轴线，留出螺旋桨和舵面。"""
    for x, z, a, b, h, dx, dz in (
        (98, -9, 5, 8, 15, 5, -3), (103, -4, 4, 5, 8, 1, 2),
        (100, 7, 6, 7, 6, 1, 3), (96, 18, 4, 6, 11, 3, -4),
        (92, 37, 4, 10, 18, 4, 2), (96, 42, 4, 6, 8, 1, 3),
        (92, -46, 5, 8, 9, 2, 4), (90, -54, 3, 6, 13, -1, 1),
        (-94, 38, 5, 4, 6, -3, 2), (-97, -42, 4, 5, 10, 2, -3),
        (-103, -9, 4, 5, 5, 1, 2), (-97, 9, 5, 4, 8, -1, 2),
        (-4, 68, 4, 4, 21, 4, -2), (3, 68, 5, 3, 12, 2, 2),
        (4, -68, 4, 4, 14, -3, 1), (-3, -67, 5, 3, 7, -2, 0),
        (60, 68, 7, 4, 16, -4, 1), (65, 68, 3, 4, 9, -1, 2),
        (56, -68, 4, 4, 7, 3, 0), (-31, -68, 7, 4, 20, 3, -1),
        (-25, -69, 3, 3, 9, 0, 1), (-60, 68, 7, 4, 8, -3, 1),
        (-85, 66, 4, 2, 11, 2, 1), (85, -66, 4, 2, 12, -2, -1),
    ):
        _floe(m, x, z, a, b, h, dx, dz)
    for x, z in ((-8, 68), (8, -68), (-107, -9), (-92, 9)):
        m.foot(x, 15, z, ICE)


def _capsized(m):
    """从北面先见冰壁，从南面才能看清向上翻出的船底和一列弯肋。"""
    for x, z, a, b, h, dx, dz in (
        (-16, -9, 8, 9, 22, 4, -2), (-8, -15, 6, 7, 29, 5, 2),
        (3, -12, 10, 10, 39, 6, -1), (14, -9, 9, 8, 33, 3, 3),
        (18, -16, 5, 6, 18, 1, 1), (-16, 15, 6, 6, 9, 3, -1),
        (12, 18, 8, 5, 14, -4, 1),
    ):
        _floe(m, x, z, a, b, h, dx, dz)
    for x, z in ((-24, -9), (3, -22), (23, -9)):
        m.foot(x, 15, z, ICE)

    for x in span(-23, 22):
        # 龙骨的高端从冰里斜着挑出，剖开的材心嵌在暗红护板内。
        y = 39+x//2
        m.box(x, y-2, -7, x, y+1, -5, OXIDE)
        m.box(x, y-1, -4, x, y, -4, KEEL, axis='x')
        m.box(x, y+1, -6, x, y+1, -5, RUST)
        if (x+1) % 8 == 0:
            m.box(x, y-2, -8, x, y+2, -4, RIM)
            m.put(x, y, -4, PIN)
        if -10 < x < 15:
            m.put(x, y+2, -6, SNOW)
    for z in (-7, -5):
        m.box(22, 48, z, 24, 50, z, KEEL, axis='x')
        m.box(24, 48, z, 24, 50, z, PALE, axis='x')
    m.box(20, 45, -7, 22, 47, -5, GOLD)
    m.put(22, 46, -6, SEA)
    m.put(23, 46, -6, GLASS)

    # 右侧短肋折在高处，几根完整的弧肋沿斜甲板落入南面的冰。
    for x, reach in ((-20, 16), (-12, 19), (-4, 21), (4, 20), (12, 16), (20, 11)):
        y = 39+x//2
        for offset, mat in ((-1, RUST), (0, KEEL), (1, OXIDE)):
            j = x+offset
            knots = [(j, y, -6), (j, y+4, -2), (j, y+5, 4),
                     (j, y+2, 10), (j, y-4, reach)]
            if x not in (-12, 12, 20):
                knots.append((j, 16, reach-2))
            elif x == 20:
                knots = knots[:3]
            _line(m, mat, *knots, **({'axis': 'z'} if mat == KEEL else {}))
        m.box(x-1, y+4, 2, x+1, y+6, 2, RIM)
        m.put(x, y+6, 2, PIN)
        if x not in (-12, 12, 20):
            m.box(x-2, 16, reach-3, x+2, 18, reach-1, BLACK)
            m.foot(x, 15, reach-2, RIM)
        else:
            k, h = (4, y+5) if x == 20 else (reach, y-4)
            m.box(x-1, h, k, x+1, h, k, PALE, axis='z')
            _icicle(m, x, h-1, k, 3 if x == 20 else 6)
        # 肋根的黑箍，旁边留一段与冰裂口颜色不同的机械管套。
        m.box(x-1, y-3, -5, x+1, y+1, -4, RIM)
        m.put(x, y-1, -3, GOLD)
        m.put(x, y, -3, PIN)
    _line(m, BEAM, (-20, 34, 2), (20, 54, 2), axis='x')
    _line(m, KEEL, (-20, 31, 10), (12, 47, 10), axis='x')


def build():
    """返回两组互不重叠的稀疏外景，落地点交给公共切片器处理。"""
    always, normal = Model(), Model()
    for end, side in product(SIDES, repeat=2):
        _flank(always, end, side)
        _knees(always, end, side)
    _bow(always)
    _stern(always)
    for side in SIDES:
        _ice_belt(always, side)
    _backbone(always)
    _bridge(always)
    _foremast(always)
    _gantry(always)
    _davits(always, -73, 1, True)
    _davits(always, -43, -1, False)
    _snowdrifts(always)
    _pack_ice(always)
    _capsized(normal)
    return {'always': always, 'normal': normal}
