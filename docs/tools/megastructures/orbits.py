"""土星环 · 双环停堆站外架。两座立环共用竖直拆芯孔，原点为底层舱面中心。

XZ 平面上只在四周合拢。舱位上、下的吊座属于环架，接舱的脚由装配器按实选舱位补。
真空中没有向地形延伸的支柱。普通版在两只端鼓之间补上拆空的中段。
"""

from math import atan2, cos, hypot, pi, sin

from blocks import Model, span


SIDES = (-1, 1)
RIB = 'polished_deepslate'
JOINT = 'chiseled_deepslate'
BEAM = 'polished_basalt'
IRON = 'polished_andesite'
SKIN = 'light_gray_concrete'
SEAM = 'cyan_terracotta'
WHITE = 'white_concrete'
ICE = 'light_blue_concrete'
BLUE = 'cyan_concrete'
ASH = 'gray_concrete'
COKE = 'black_concrete'
CHAR = 'deepslate_tiles'
RUST = 'red_terracotta'
SCORIA = 'brown_terracotta'
HEAT = 'orange_concrete'
LOCK = 'yellow_concrete'
SEA = 'sea_lantern'
AMBER = 'ochre_froglight'


class _Arm:
    """u 沿环向外，v 沿横担。镜像、转轴后再确定有纹理的杆件朝向。"""

    def __init__(self, model, side, cross=1, short=False):
        self.m = model
        self.side, self.cross, self.short = side, cross, short

    def pos(self, u, y, v):
        u, v = self.side*u, self.cross*v
        return (v, y, u) if self.short else (u, y, v)

    def put(self, u, y, v, block, **props):
        self.m.put(*self.pos(u, y, v), block, **props)

    def box(self, u, y, v, U, Y, V, block, **props):
        self.m.box(*self.pos(u, y, v), *self.pos(U, Y, V), block, **props)

    def line(self, a, b, block):
        """逐轴补转角；斜撑、折管及弦杆在格网上始终有面接触。"""
        start, end = self.pos(*a), self.pos(*b)
        delta = tuple(e-s for s, e in zip(start, end))
        n = max(map(abs, delta))
        axis = max(range(3), key=lambda i: abs(delta[i]))
        props = {'axis': 'xyz'[axis]} if block in (BEAM, 'chain') else {}
        p = list(start)
        self.m.put(*p, block, **props)
        for step in range(1, n+1):
            for i, d in enumerate(delta):
                if d:
                    to = start[i] + round(d*step/n)
                    if p[i] != to:
                        p[i] = to
                        self.m.put(*p, block, **props)


# 从上轴承向外，绕过远端再回到底轴承。每站给出外弦 u,y 与内弦 u,y。
# 上下弧不等高，肩部收紧，给四层舱体和最外侧的入口保留矩形净空。
_LONG = (
    (16, 77, 16, 68), (29, 77, 29, 68), (42, 77, 42, 68),
    (55, 76, 55, 67), (68, 75, 67, 66), (80, 73, 78, 64),
    (91, 70, 88, 62), (100, 65, 95, 61), (107, 58, 100, 55),
    (112, 49, 104, 46), (114, 40, 105, 39), (115, 30, 106, 30),
    (114, 20, 105, 21), (112, 11, 104, 14), (108, 4, 100, 6),
    (102, -3, 96, -2), (93, -8, 88, -3), (82, -10, 78, -4),
    (69, -12, 67, -5), (55, -13, 55, -6), (42, -13, 42, -6),
    (29, -13, 29, -6), (16, -13, 16, -6),
)
_SHORT = (
    (16, 77, 16, 68), (28, 76, 28, 67), (40, 74, 40, 65),
    (50, 72, 50, 63), (60, 68, 58, 61), (68, 62, 64, 61),
    (73, 56, 67, 54), (77, 48, 70, 46), (79, 39, 71, 38),
    (79, 30, 71, 30), (79, 21, 71, 22), (77, 12, 70, 14),
    (74, 5, 68, 7), (70, -2, 65, -2), (62, -7, 57, -3),
    (52, -10, 49, -4), (40, -12, 40, -5), (28, -13, 28, -6),
    (16, -13, 16, -6),
)


def _bow(q):
    """双腹桁架。两侧斜撑反相，弦间能透过星空；外弦的干管一直回到端鼓。"""
    stations = _SHORT if q.short else _LONG
    cold = not q.short
    paint, jacket, inlay = (ICE, WHITE, BLUE) if cold else (HEAT, ASH, RUST)
    for i, ((u, y, r, h), (U, Y, R, H)) in enumerate(zip(stations, stations[1:])):
        bay = min(i, len(stations)-2-i)
        for s in SIDES:
            v = 3*s
            brace = IRON if cold else SEAM
            if (i % 2) == (s > 0):
                q.line((u, y, v), (R, H, v), brace)
            else:
                q.line((r, h, v), (U, Y, v), brace)
            q.line((r, h, v), (R, H, v), RIB)
            q.line((u, y, v), (U, Y, v), jacket if bay % 4 != 2 else inlay)
            if bay in (1, 4, 5, 8):
                q.line((u, y, 4*s), (U, Y, 4*s), paint if bay != 5 else inlay)
            # 每隔两跨包一片整流罩。热环东南肩露出烧蚀后的内衬。
            if bay in (0, 3, 6, 9):
                stripped = not cold and q.side == 1 and i == 6
                if not stripped or s < 0:
                    q.line((u, y, 2*s), (U, Y, 2*s), SKIN if cold else CHAR)
                    q.line((u, y, s), (U, Y, s), SEAM if cold else SCORIA)
        q.line((u, y, 0), (U, Y, 0), paint if bay % 3 else inlay)
        q.line((r, h, 0), (R, H, 0), SEAM if cold else COKE)

    for i, (u, y, r, h) in enumerate(stations):
        q.box(u, y, -3, u, y, 3, RIB)
        q.box(r, h, -3, r, h, 3, IRON)
        for s in SIDES:
            q.line((u, y, 3*s), (r, h, 3*s), BEAM)
            q.put(u, y, 4*s, JOINT)
            q.put(r, h, 4*s, inlay)
            if i % 3 == 1:
                q.line((u, y, 4*s), (r, h, 4*s), jacket)
                q.put(u, y, 5*s, paint)
                q.put(r, h, 5*s, JOINT)
        q.put(u, y, 0, SEA if cold and i in (4, 11, 18) else IRON)
        if not cold and i in (3, 9, 15):
            q.put(u, y, 0, AMBER)


def _trunnion(q):
    """立环腰部的空心耳座。框内同轴的四只锁爪咬住横梁，背面接散热总管。"""
    outer, inner = (79, 71) if q.short else (115, 106)
    stripe, edge = (HEAT, CHAR) if q.short else (ICE, WHITE)
    for dy in span(-9, 9):
        for v in span(-9, 9):
            radius = round(hypot(dy, v))
            y = 30+dy
            if radius in (7, 8):
                q.put(outer-2, y, v, RIB if radius == 7 else edge)
                q.put(inner, y, v, SEAM)
            if radius == 6:
                q.put(outer-1, y, v, stripe if abs(v*dy) > 8 else IRON)
                q.put(outer-2, y, v, ASH)
            if radius == 4:
                q.put(outer, y, v, JOINT if not dy*v else edge)
                q.put(outer-1, y, v, RIB)
            if radius <= 8 and min(abs(dy), abs(v)) <= 1:
                q.box(inner, y, v, outer-2, y, v, BEAM, axis='z' if q.short else 'x')
                if 5 <= radius <= 8:
                    q.put(outer-1, y, v, IRON)
                    q.put(outer, y, v, LOCK if radius == 7 else ASH)
    for s in SIDES:
        q.box(inner-1, 28, 6*s, outer-2, 32, 7*s, RIB)
        q.put(outer, 30, 6*s, AMBER if q.short else SEA)
        for t in SIDES:
            q.line((inner, 30+5*t, 5*s), (outer-2, 30+5*t, 5*s), BEAM)
            q.put(outer-1, 30+5*t, 5*s, JOINT)


def _return_bend(q):
    """从长环耳座斜收至散热器端盖。沿边界绕弯，避开舱外登船台。"""
    elbows = ((110, 7), (109, 18), (106, 30), (102, 42),
              (98, 54), (96, 64), (92, 68))
    cold = q.side < 0
    jacket, band = (WHITE, BLUE) if cold else (ASH, RUST)
    for i, ((x, z), (X, Z)) in enumerate(zip(elbows, elbows[1:])):
        for d in SIDES:
            y = 30+2*d
            q.line((x, y, z), (X, y, Z), jacket if d > 0 else RIB)
            q.line((x+2, y, z), (X+2, y, Z), IRON)
        a, b = (28, 32) if i % 2 else (32, 28)
        q.line((x+2, a, z), (X+2, b, Z), SEAM)
        q.line((x, 30, z), (X, 30, Z), band)
    for x, z in elbows:
        q.box(x, 28, z, x+2, 32, z, BEAM, axis='y')
        q.put(x+3, 30, z, JOINT)
        q.put(x+3, 31, z, band)
    q.box(91, 27, 66, 93, 33, 69, RIB)
    q.box(93, 28, 67, 94, 32, 68, jacket)
    q.box(92, 29, 70, 92, 31, 70, band)
    q.put(92, 30, 71, JOINT)


def _separator(q):
    """回弯上的分离筒。相邻两段总管一进一回，对角倒置；东南只剩两只端盖和拉杆。"""
    d = q.side*q.cross
    x, z, X, Z = (107, 30, 103, 42) if d > 0 else (103, 42, 107, 30)
    base = 30+2*d
    empty = q.side == q.cross == 1
    coat, trim, stripe = (WHITE, ICE, BLUE) if q.side < 0 else (ASH, RUST, HEAT)
    q.box(x-1, base, z-1, x+1, base+d, z+1, RIB)
    for a in span(-3, 3):
        for b in span(-3, 3):
            r2 = a*a+b*b
            if r2 > 10:
                continue
            u, v = x+a, z+b
            q.put(u, base+2*d, v, IRON if r2 >= 8 else RIB)
            q.put(u, base+12*d, v, ASH if r2 < 8 else IRON)
            if r2 <= 4:
                q.put(u, base+13*d, v, RIB)
            if r2 == 8:
                q.line((u, base+3*d, v), (u, base+11*d, v), BEAM)
            elif r2 >= 9 and not empty:
                for h in span(3, 11):
                    block = trim if r2 == 9 else coat
                    if h in (4, 10):
                        block = stripe
                    q.put(u, base+h*d, v, block)
    for h in (2, 12):
        q.box(x+4, base+h*d, z-1, x+4, base+h*d, z+1, RIB)
        q.put(x+4, base+h*d, z, JOINT)
    if empty:
        q.box(x, base+3*d, z, x, base+5*d, z, CHAR)
        q.put(x, base+6*d, z, RUST)
    else:
        q.box(x+4, base+5*d, z, x+4, base+9*d, z, SEAM)
        q.put(x+4, base+7*d, z, stripe)
    tip = base+14*d
    q.line((x, tip, z), (X, tip, Z), trim)
    q.line((X, tip, Z), (X, base, Z), BEAM)
    q.put(X, tip, Z, JOINT)
    q.put(X, base+3*d, Z, stripe)


def _leaf(q, x, index, d):
    """一片散热翅。上下两叶向舷外张开，管脊、压边和退台百叶均为实物。"""
    cold = q.side < 0
    high = d > 0
    root = 33 if high else 27
    length = (13 if high else 17) - (3, 1, 0, 0, 0, 1, 3)[index]
    # 热端一束断在根部，向两侧逐渐恢复。保留整根背脊，残片不悬空。
    damage = 0
    if not cold and q.cross == 1:
        damage = ((0, 1, 4, 9, 6, 1, 0) if high else (0, 0, 1, 4, 10, 5, 0))[index]
    elif not cold and index == 1 and not high:
        damage = 6
    edge, rib = (WHITE, BLUE) if cold else (ASH, CHAR)
    prev = 70
    for h in range(length-damage+1):
        y = root+d*h
        z = 70+(h+1)//3
        # 薄片的两端倒角，各片外侧的脊线又比片面突出一格。
        left = length-h
        width = 1 if left == 0 or not h else 2 if left == 1 or h == 1 else 3
        for u in span(-width, width):
            if damage and u and h > length-damage-(u*5+index) % 4:
                continue
            if not h or not left:
                material = IRON
            elif abs(u) == width:
                material = edge if (h+index) % 7 else SKIN if cold else SCORIA
            elif not u:
                material = rib
            elif cold:
                material = ICE if abs(u) == 1 else SKIN if h % 5 == 2 else WHITE
            elif damage and left < damage+6:
                material = COKE if (u+h) % 3 else CHAR
            else:
                material = SCORIA if abs(u) == 1 else COKE
            q.box(x+u, y, prev, x+u, y, z, material)
        q.put(x, y, z+1, SKIN if cold else RIB)
        if h and h % 4 == 2 and h < length-damage-3:
            q.box(x-2, y, z+1, x+2, y, z+1, 'smooth_stone_slab' if cold
                  else 'polished_deepslate_slab', type='bottom' if high else 'top')
            q.put(x, y, z+1, BLUE if cold else RUST)
        prev = z
    # 焦黑的裂口伸出两根长短不同的芯条。
    if damage >= 4:
        y = root+d*(length-damage)
        q.line((x, y, prev+1), (x, y+3*d, prev+1), BEAM)
        q.box(x+1, y+d, prev+1, x+1, y+2*d, prev+1, RUST)
        q.put(x, y+4*d, prev+1, JOINT)


def _radiators(q):
    """两根分流管在长、短环间闭合，每十二格一只横轴，冷端和焦端可以隔站辨认。"""
    _return_bend(q)
    _separator(q)
    cold = q.side < 0
    paint, casing = (ICE, WHITE) if cold else (HEAT, CHAR)
    for y in (28, 32):
        q.box(6, y, 66, 92, y, 66, BEAM, axis='x')
        q.box(6, y, 69, 92, y, 69, casing)
        q.box(6, y, 67, 7, y, 71, IRON)
    q.box(6, 30, 68, 92, 30, 68, BLUE if cold else RUST)
    q.box(6, 29, 68, 7, 31, 71, RIB)
    for i, x in enumerate(range(14, 87, 12)):
        for d in SIDES:
            _leaf(q, x, i, d)
            q.box(x-1, 30+2*d, 66, x+1, 30+2*d, 70, RIB)
            q.box(x-1, 30+3*d, 70, x+1, 30+3*d, 71, casing)
            q.put(x+2*d, 30, 70, JOINT)
            q.line((x+5*d, 28, 66), (x, 32, 66), IRON)
        q.box(x-1, 29, 68, x+1, 31, 71, ASH)
        q.box(x, 28, 71, x, 32, 71, paint)
        q.put(x, 30, 72, JOINT)
        q.put(x, 30, 66, paint)


def _yokes(q, u, top):
    """顶上横挑，底下纵托。分叉小梁的座面正对各舱 (±8, ±8) 的龙骨交点。

    u=15 时跳过中心四格，短梁改从另一圈引出。没有舱的地方只留下空座。
    """
    sign, seat = (1, 61) if top else (-1, -2)
    # 由环根到梢部逐级减小梁高，下面的长梁多经过一列舱。
    stations = ([(7, 67, 74), (23, 66, 72), (37, 65, 69), (53, 64, 66)]
                if top else [(7, -6, -11), (23, -6, -10), (37, -5, -10),
                             (53, -5, -9), (67, -5, -8), (83, -4, -7)])
    if u == 15:
        stations = stations[2:]
        a, y, h, b = (3, 67, 76, 28) if top else (3, -6, -13, 29)
    elif top:
        a, y, h, b = (45, 68, 77, 3) if u == 45 else (75, 65, 74, 3)
    else:
        a, y, h, b = (45, -5, -11, 3)
    q.box(a, y, b, a, h, b, BEAM, axis='y')
    for i, (v, inner, outer) in enumerate(stations):
        q.line((a, y, b), (u, inner, v), RIB)
        q.line((a, h, b), (u, outer, v), SKIN if top else SEAM)
        if not i % 2:
            q.line((a, h, b), (u, inner, v), IRON)
        else:
            q.line((a, y, b), (u, outer, v), IRON)
        q.box(u, inner, v, u, outer, v, BEAM, axis='y')
        q.put(u, outer, v, JOINT)
        for s in SIDES:
            tip = u+8*s
            q.line((u, inner, v), (tip, seat+sign, v), IRON)
            q.box(tip-1, seat, v-1, tip+1, seat, v+1, ASH)
            q.put(tip, seat, v, JOINT)
            q.put(tip, seat+sign, v, BLUE if (q.side if top else q.cross) < 0 else RUST)
        a, y, h, b = u, inner, outer, v


def _bearing(m, top):
    """外露的拆芯转盘。十六片掠斜的锁瓦叠在黑衬上，中央留直径 21 的通孔。"""
    face, inward = (80, -1) if top else (-14, 1)
    for x in span(-18, 18):
        for z in span(-18, 18):
            r = round(hypot(x, z))
            if not 11 <= r <= 18:
                continue
            arc = round(64*atan2(z, x)/pi)
            tooth = (arc+inward*(r-13)) % 8
            cold = x+z < 0
            jacket, band, edge = (WHITE, ICE, BLUE) if cold else (ASH, RUST, CHAR)
            if 12 <= r <= 16 and tooth <= 3:
                m.put(x, face, z, band if tooth == 0 else jacket)
            if r < 13 or tooth <= 5:
                block = IRON if r == 11 else edge if tooth == 5 else SEAM
                m.put(x, face+inward, z, block)
            m.put(x, face+2*inward, z, COKE if 12 <= r <= 16 else RIB)
            # 双层筒壁之间是通透的环槽。隔一块抽掉外壳，露出深色的内圈。
            if r in (11, 17):
                for i in span(3, 10):
                    if i in (3, 6, 10):
                        block = IRON if i != 6 else edge
                    elif r == 11 and arc % 8 in (0, 1, 2):
                        block = SEAM
                    elif r == 17 and arc % 16 in (0, 1, 2, 3, 13, 14, 15):
                        block = jacket if i != 7 else band
                    else:
                        continue
                    m.put(x, face+i*inward, z, block)
            elif r == 18 and arc % 16 not in (7, 8, 9):
                m.put(x, face+6*inward, z, RIB)
            if 11 <= r <= 17:
                if r in (12, 16) or arc % 8 in (0, 1):
                    m.put(x, face+10*inward, z, IRON if r == 12 else RIB)
                if 12 <= r <= 16:
                    m.put(x, face+11*inward, z, edge if r == 16 else ASH)
                if 12 <= r <= 14:
                    m.put(x, face+12*inward, z, RIB if r == 12 else IRON)

    for side in SIDES:
        for short in (False, True):
            # 四个锻座包住主弦，锁片跨过两侧的腹杆。
            q = _Arm(m, side, short=short)
            outer, inner = (77, 68) if top else (-13, -6)
            for s in SIDES:
                q.box(16, outer, 3*s, 18, inner, 4*s, RIB)
                q.box(16, outer, 5*s, 17, inner, 5*s, IRON)
                for y in (outer, inner):
                    q.box(17, y, 2*s, 21, y, 3*s, ASH if short else WHITE)
                    q.put(19, y, 3*s, HEAT if short else ICE)
                    q.put(17, y, 6*s, JOINT)
            q.box(16, outer, -2, 16, inner, 2, BEAM, axis='y')
            q.put(16, face, 0, LOCK)
            # 对角耳片下是两鼓间的主拉杆。
            for s in SIDES:
                q.box(10, face+3*inward, 11*s, 11, face+11*inward, 11*s, BEAM, axis='y')
                q.put(11, face, 11*s, JOINT)
                q.put(11, face+inward, 11*s, RIB)


def _register(m, face, d):
    """朝向空堆膛的环形对接面，留十六处空栓槽和四对咬合牙。"""
    for x in span(-17, 17):
        for z in span(-17, 17):
            r = round(hypot(x, z))
            if not 11 <= r <= 17:
                continue
            phase = round(64*atan2(z, x)/pi) % 8
            cold = x+z < 0
            band = BLUE if cold else RUST
            if 12 <= r <= 16:
                m.put(x, face+d, z, COKE if r == 14 else SEAM)
            if r in (11, 12, 16) or phase not in (3, 4, 5):
                material = band if r == 11 else JOINT if r == 14 and not phase else IRON
                m.put(x, face, z, material)
            if r in (12, 13, 14):
                m.put(x, face+2*d, z, RIB)
            if r == 15:
                m.put(x, face+3*d, z, ASH)
                m.put(x, face+2*d, z, band)
            if r == 16 and phase in (0, 1, 7):
                m.put(x, face+2*d, z, RIB)
                m.put(x, face+3*d, z, JOINT)
    for side in SIDES:
        for short in (False, True):
            q = _Arm(m, side, short=short)
            for s in SIDES:
                q.box(13, face, s, 17, face+2*d, 2*s, RIB)
                q.put(16, face, 2*s, LOCK)
            q.put(11, face, 0, SEA if side < 0 else AMBER)


def _stator(m, top):
    """端鼓与对接环之间的空定子。反向偏转半个齿距，近看能从长窗看到另一重肋。"""
    face, d, end = (47, 1, 68) if top else (14, -1, -2)
    _bearing(m, top)
    _register(m, face, d)
    q = _Arm(m, 1)
    for i in range(16):
        a = i*pi/8
        b = a+d*pi/16
        cold = cos(a)+sin(a) < 0
        skin = (WHITE if cold else ASH) if i % 2 == 0 else (BLUE if cold else RUST)
        for r, block in ((12, RIB), (13, skin)):
            base = round(r*cos(a)), face+2*d, round(r*sin(a))
            cap = round(r*cos(b)), end, round(r*sin(b))
            q.line(base, cap, block)
    for sx in SIDES:
        for sz in SIDES:
            m.box(sx*10, face, sz*10, sx*11, end, sz*11, BEAM, axis='y')
            for y in (face+4*d, end-2*d):
                m.box(sx*10, y, sz*10, sx*12, y, sz*12, RIB)
                m.put(sx*12, y, sz*12, JOINT)


def _pipe(q, start, end, broken=False):
    """五格粗的空管，管壁包覆到法兰。断口逐条缩短，不在真空中放介质或碎屑。"""
    cold = q.side < 0
    coat, seam, band = (WHITE, ICE, BLUE) if cold else (ASH, SCORIA, RUST)
    d = 1 if end > start else -1
    for a in span(-3, 3):
        for b in span(-3, 3):
            r2 = a*a+b*b
            u, v = 20+a, 5+b
            if r2 in (2, 4, 5):
                loss = 0
                if broken:
                    loss = (a+2*b+d) % 3 if cold else (2*a-b+d) % 4
                tip = end-d*loss
                for y in span(start, tip):
                    block = seam if not a*b else RIB if r2 == 2 else coat
                    if broken and y == tip:
                        block = SKIN if cold else COKE
                    elif not cold and broken and abs(y-tip) <= 2:
                        block = CHAR
                    q.put(u, y, v, block)
            if r2 in (8, 9, 10):
                collars = (start+2*d,) if broken else (start, start+4*d, end)
                for y in collars:
                    q.put(u, y, v, JOINT if r2 == 9 else band if r2 == 8 else IRON)
    if broken:
        # 断管法兰由保留在两道导轨上的斜叉承重。
        for v in (3, 7):
            q.line((13, start+5*d, v), (17, start+2*d, v), RIB)
            q.put(17, start+2*d, v, JOINT)
    else:
        # 外端弯进分配鼓，内端由对接环上的叉架抱住。
        q.box(15, start, 4, 18, start+2*d, 6, RIB)
        q.box(16, start+d, 5, 20, start+d, 5, band)
        q.box(19, start, 4, 21, start, 6, IRON)
        for v in (3, 7):
            q.box(14, end, v, 18, end-d, v, ASH)
            q.put(17, end, v, LOCK)


def _rails(m):
    """中段只剩两圈导向轨和四道穿栓。中间一整节堆壳已被运走。"""
    for x in span(-16, 16):
        for z in span(-16, 16):
            r = round(hypot(x, z))
            if not 11 <= r <= 16:
                continue
            t = round(32*atan2(z, x)/pi) % 8
            cold = x+z < 0
            paint = ICE if cold else HEAT
            for y, d in ((20, -1), (41, 1)):
                if r in (11, 14, 15):
                    m.put(x, y, z, RIB if r == 11 else IRON if r == 14 else ASH)
                if r in (12, 13):
                    m.put(x, y, z, SEAM if t in (0, 1, 7) else COKE)
                if r == 12:
                    m.put(x, y+d, z, paint if t in (0, 1) else RIB)
                if r == 16 and t in (0, 1, 7):
                    m.put(x, y, z, JOINT if t == 0 else RIB)
                if r in (12, 13) and t == 0:
                    m.box(x, y+d, z, x, y+5*d, z, BEAM, axis='y')
    for sx in SIDES:
        for sz in SIDES:
            m.box(10*sx, 15, 10*sz, 11*sx, 46, 11*sz, BEAM, axis='y')
            m.box(12*sx, 15, 11*sz, 12*sx, 46, 11*sz, BLUE if sx < 0 else RUST)
            for y in (18, 23, 38, 43):
                m.box(10*sx, y, 10*sz, 12*sx, y, 12*sz, RIB)
                m.put(12*sx, y, 12*sz, JOINT)
                m.put(10*sx, y, 10*sz, LOCK)


def _puller(q, low):
    """拆卸滑车。双索垂下的开爪与下方空卡座相对，只占管线对侧的扇区。"""
    cold = q.side < 0
    casing, paint = (SKIN, ICE) if cold else (ASH, RUST)
    q.box(13, 44, -6, 22, 45, -4, RIB)
    q.box(15, 46, -6, 19, 46, -4, IRON)
    q.box(18, 43, -7, 21, 44, -3, casing)
    q.line((20, 43, -8), (20, 43, -2), BEAM)
    q.put(20, 43, -8, JOINT)
    q.put(20, 43, -2, JOINT)
    for s in SIDES:
        v = -5+2*s
        q.line((13, 41, v), (18, 44, v), BEAM)
        q.line((20, low+4, v), (20, 42, v), 'chain')
        q.box(19, low+2, v, 21, low+3, v, RIB)
        q.put(21, low+2, v, LOCK)
        # 叉尖向内扣，轮廓从另一环的腹板后仍清晰可辨。
        q.box(19, low, v, 20, low+1, v, casing)
        q.box(17, low-1, v, 19, low, v, ASH)
        q.put(17, low-1, v, LOCK)
        q.put(17, low, v, IRON)
        q.box(13, 19, v, 21, 20, v, RIB)
        q.box(18, 21, v, 21, 21, v, casing)
        q.put(20, 21, v, LOCK)
        q.line((15, 15, v), (20, 19, v), BEAM)
    q.box(19, low+2, -6, 21, low+3, -4, paint)
    q.put(22, low+2, -5, JOINT)
    q.box(14, 19, -6, 21, 19, -4, COKE)
    q.box(15, 20, -6, 17, 20, -4, IRON)
    q.put(17, 20, -5, SEA if cold else AMBER)


def build():
    always, normal = Model(), Model()
    for s in SIDES:
        for short in (False, True):
            q = _Arm(always, s, short=short)
            _bow(q)
            _trunnion(q)
        for t in SIDES:
            _radiators(_Arm(always, s, t))
            for u in (15, 45, 75):
                _yokes(_Arm(always, s, t), u, True)
            for u in (15, 45):
                _yokes(_Arm(always, s, t, short=True), u, False)

    _stator(always, True)
    _stator(always, False)
    _rails(normal)
    # 依次绕轴装配。两支长管从冰侧伸出，热端的上管则几乎齐根断裂。
    for side, short, bottom, top, grab in (
        (-1, False, 27, 37, 31), (-1, True, 24, 35, 27),
        (1, False, 25, 40, 35), (1, True, 22, 39, 30),
    ):
        cross = -side if short else side
        q = _Arm(always, side, cross, short)
        _pipe(q, -3, 14)
        _pipe(q, 69, 47)
        middle = _Arm(normal, side, cross, short)
        _pipe(middle, 15, bottom, True)
        _pipe(middle, 46, top, True)
        _puller(middle, grab)
    return {'always': always, 'normal': normal}

