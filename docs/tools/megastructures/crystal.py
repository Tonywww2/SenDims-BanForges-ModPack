"""深一 · 回声晶井外景。四座岩壁锚台承起吊冠，三道开口箍逐级收进井内。

最高一层房顶之上的梁从 Y45 开始。井内共用的吊架到 Y36 为止，
最下道箍、晶尖和承盘随回收厅的有无换装。所有缺口都保留洞腔原状。
"""
from math import atan2, ceil, cos, degrees, hypot, radians, sin

from blocks import Model, span


SIDES = (-1, 1)
FACES = ('south', 'west', 'north', 'east')
WEB = 'polished_basalt'
RIM = 'polished_deepslate'
DARK = 'deepslate_tiles'
HUB = 'chiseled_deepslate'
STEEL = 'polished_andesite'
EDGE = 'smooth_stone'
SLATE = 'cyan_terracotta'
PLATE = 'gray_concrete'
RUST = 'factory_blocks:rust_plates'
GRID = 'factory_blocks:grate'
LACE = 'factory_blocks:rusty_scaffold'
WIRE = 'factory_blocks:cables'
VENT = 'factory_blocks:vent'
BAND = 'factory_blocks:hazard'
OCHRE = 'yellow_terracotta'
COPPER = 'orange_terracotta'
SEAM = 'brown_terracotta'
OXIDE = 'warped_planks'
PINK = 'polished_granite'
FROST = 'calcite'
MILK = 'white_concrete'
BLUE = 'light_blue_concrete'
DEEP = 'cyan_concrete'
ICE = 'light_blue_stained_glass'
LENS = 'cyan_stained_glass'
VEIL = 'white_stained_glass'
COLD = 'verdant_froglight'
AMBER = 'ochre_froglight'


def _strut(m, start, end, block):
    """依次补齐每个折角。即便是穿过三个坐标轴的斜拉杆也有面接触。"""
    delta = [b-a for a, b in zip(start, end)]
    axis = max(range(3), key=lambda i: abs(delta[i]))
    length = abs(delta[axis])
    props = {'axis': 'xyz'[axis]} if block == WEB else {}
    p = list(start)
    m.put(*p, block, **props)
    for k in range(1, length+1):
        for i, d in enumerate(delta):
            v = start[i] + round(k*d/length)
            if p[i] != v:
                p[i] = v
                m.put(*p, block, **props)


class _Bay:
    """面朝岩壁，局部 +Z 向外。一起旋转梁纹、踏步和倒角。"""
    def __init__(self, m, turn):
        self.m = m
        self.turn = turn % 4

    def pos(self, x, y, z):
        return ((x, y, z), (-z, y, x), (-x, y, -z), (z, y, -x))[self.turn]

    def rotate(self, props):
        if self.turn % 2 and props.get('axis') in ('x', 'z'):
            props['axis'] = 'x' if props['axis'] == 'z' else 'z'
        if props.get('facing') in FACES:
            props['facing'] = FACES[(FACES.index(props['facing']) + self.turn) % 4]
        return props

    def put(self, x, y, z, b, **props):
        self.m.put(*self.pos(x, y, z), b, **self.rotate(props))

    def box(self, x, y, z, X, Y, Z, b, **props):
        self.m.box(*self.pos(x, y, z), *self.pos(X, Y, Z), b, **self.rotate(props))

    def rod(self, a, b, material):
        _strut(self.m, self.pos(*a), self.pos(*b), material)


def _abutment(q, end):
    """岩层内的八角承压面，外露两排锚栓，斜撑合拢在下弦的最后一个节间。"""
    for x in span(-8, 8):
        for h in span(-6, 6):
            d = min(8-abs(x), 6-abs(h), 11-abs(x)-abs(h))
            if d < 0:
                continue
            y = 51+h
            q.put(x, y, end, 'deepslate_bricks' if d else 'tuff')
            if d or abs(x) in (3, 6):
                q.put(x, y, end-1, RIM if d < 2 else PLATE)
            if d >= 2 and (abs(x) in (2, 5) or abs(h) == 3):
                q.put(x, y, end-2, STEEL if h >= 0 else SLATE)
    for s in SIDES:
        q.box(s*5, 47, end-3, s*5, 55, end-3, WEB)
        q.box(s*6, 49, end-2, s*6, 53, end-2, VENT)
        q.rod((s*5, 46, end-2), (s*3, 50, end-12), RIM)
        q.rod((s*5, 55, end-2), (s*3, 52, end-10), STEEL)
        for h in (48, 54):
            q.box(s*4, h, end-4, s*6, h, end-3, RUST)
            q.put(s*5, h, end-5, HUB)
        q.put(s*6, 51, end-3, OCHRE)
    q.box(-4, 46, end-4, 4, 46, end-2, DARK)
    q.box(-2, 47, end-5, 2, 47, end-2, GRID)
    q.put(0, 46, end-5, AMBER)


def _winch(q, z, open_drum):
    """横向卷筒，两侧轮缘包着十字辐。拆空的半边露出轴和刹瓦。"""
    q.box(-5, 51, z, 5, 51, z, WEB, axis='x')
    for s in SIDES:
        for h in span(-3, 3):
            for v in span(-3, 3):
                a, b = sorted((abs(h), abs(v)))
                if a+b > 4:
                    continue
                if a+b >= 3:
                    q.put(4*s, 51+h, z+v, STEEL if h >= 0 else RUST)
                elif not a:
                    q.put(4*s, 51+h, z+v, SLATE)
                if (not open_drum or s < 0) and a+b <= 2:
                    q.box(0, 51+h, z+v, 2*s, 51+h, z+v, WIRE)
        q.put(5*s, 51, z, HUB)
        q.box(4*s, 47, z-1, 4*s, 47, z+1, BAND if s > 0 else SLATE)
        q.box(3*s, 47, z, 3*s, 51, z, RIM)
        q.put(4*s, 55, z, 'polished_andesite_slab', type='bottom')


def _cantilever(q):
    # 长轴比短轴多一节。梁底曲线压低到岩壁，向井眼递升。
    long = q.turn % 2
    end = 76 if long else 63
    stations = [(10, 51, 54), (19, 50, 55), (29, 48, 56), (39, 48, 56)]
    stations += [(50, 47, 55), (61, 46, 55), (73, 46, 55)] if long else [
        (49, 47, 55), (60, 46, 55)]
    for i, ((z, lo, hi), (Z, low, high)) in enumerate(zip(stations, stations[1:])):
        for s in SIDES:
            x = s*3
            if (i % 2) == (s == 1):
                q.rod((x, lo, z), (x, high, Z), STEEL)
            else:
                q.rod((x, hi, z), (x, low, Z), SLATE)
            q.rod((x, hi, z), (x, high, Z), WEB)
            q.rod((x, lo, z), (x, low, Z), RIM)
            q.rod((x-s, lo, z), (x-s, low, Z), STEEL if i % 3 else PLATE)
            if i in (0, 2, len(stations)-2):
                q.rod((s, hi, z), (s, high, Z), GRID)
            # 腹板外侧的斜拉索沿半跨收回，不封住三角窗。
            if i == 1:
                q.rod((x, hi, z), (s*13, 48, 26), WEB)
                q.rod((x, hi-1, z), (s*13, 47, 26), RUST)
        q.rod((0, hi, z), (0, high, Z), RIM)
        q.rod((0, lo+1, z), (0, low+1, Z), COPPER if q.turn in (0, 3) else WIRE)
        if i >= 2:
            q.rod((-3, hi, z), (3, high, Z), SLATE if i % 2 else RIM)

    for i, (z, lo, hi) in enumerate(stations):
        q.box(-3, lo, z, 3, lo, z, WEB, axis='x')
        q.box(-3, hi, z, 3, hi, z, STEEL)
        q.box(-1, lo+1, z, 1, lo+1, z, RUST)
        for s in SIDES:
            q.box(3*s, lo+1, z, 3*s, hi-1, z, WEB)
            for y in (lo, hi):
                q.box(4*s, y, z-1, 4*s, y, z+1, SLATE if y == hi else RUST)
                q.put(4*s, y, z, HUB)
            if i % 2 == 0:
                q.put(3*s, hi+1, z, 'polished_deepslate_slab', type='bottom')
                q.put(3*s, lo-1, z, 'polished_andesite_slab', type='top')
        if i in (1, 4):
            q.put(0, lo, z, AMBER)
    if long:
        _winch(q, 55 if q.turn == 1 else 44, q.turn == 1)
    else:
        # 短梁的束管夹座，预留透光的腹腔。
        for z in (34, 54):
            q.box(-3, 54, z-1, 3, 54, z+1, GRID)
            q.box(-2, 53, z, 2, 53, z, RUST)
            q.box(-1, 52, z, 1, 52, z, VENT)
    _abutment(q, end)


def _hoop(m, radius, y, cuts, phase, gaps):
    """三层工字截面环。角度按 X 正轴往南量，断口两端各有护板和露出的下唇。"""
    step = 360/cuts
    reach = radius+3
    for x in span(-reach, reach):
        for z in span(-reach, reach):
            offset = hypot(x, z) - radius
            if abs(offset) > 1.72:
                continue
            angle = (degrees(atan2(z, x))-phase) % 360
            k = round(angle/step) % cuts
            az = (angle-k*step+180) % 360-180
            left, right = gaps[k-1], gaps[k]
            margin = min(az + step/2-left, step/2-right-az)
            if margin < 0:
                continue
            lip = margin*radius/57.3
            tooth = abs(az)*radius/57.3
            joint = lip < 2.1 or 5 < tooth < 6.5
            # 滚边、凹腹与下弦阴线。每段弧都以中央轭架承重。
            if abs(offset) < .88 or joint:
                m.put(x, y, z, RUST if lip < 1.15 else SLATE if joint else DARK)
            if lip > .85 or offset < .6:
                m.put(x, y+1, z, STEEL if offset > -.6 else RIM)
            m.put(x, y-1, z, RIM if offset < -.65 else STEEL if joint else PLATE)
            if 1.15 < lip < 2.6 and abs(offset) < 1:
                m.put(x, y+2, z, 'polished_deepslate_slab', type='bottom')
            if lip < 1.15 and abs(offset) < .78:
                m.put(x, y-1, z, OCHRE)
            if joint and .75 < offset and lip >= 2.1:
                m.put(x, y, z, EDGE)


def _jaw(q):
    """一副向内咬合的双颊吊爪，外侧支起第二圈，内侧可隔着晶面看到锈衬。"""
    for s in SIDES:
        x = s*2
        q.rod((x, 51, 12), (x, 46, 14), RIM)
        q.rod((x, 46, 14), (x, 42, 10), STEEL)
        q.rod((x, 45, 14), (x, 41, 10), RUST)
        q.box(x, 41, 7, x, 42, 10, RIM)
        q.put(x, 41, 7, OCHRE)
        q.box(s*3, 45, 13, s*3, 47, 15, SLATE)
        q.put(s*4, 46, 14, HUB)
        q.box(x, 39, 20, x, 50, 20, WIRE if s < 0 else WEB)
        q.rod((x, 40, 21), (x, 47, 24), STEEL)
        q.rod((x, 47, 24), (x, 47, 28), RIM)
        q.box(s*3, 38, 19, s*3, 40, 21, RIM)
        q.put(s*3, 39, 20, HUB)
        q.box(s*3, 46, 27, s*3, 49, 30, RIM)
        q.put(s*4, 48, 29, HUB)
    q.box(-2, 46, 14, 2, 46, 14, WEB, axis='x')
    q.box(-1, 42, 8, 1, 42, 10, PLATE)
    q.box(-1, 43, 10, 1, 43, 10, VENT)
    q.put(0, 41, 9, COLD)
    q.box(-2, 40, 19, 2, 40, 21, RUST)
    q.box(-1, 39, 22, 1, 40, 22, STEEL)
    q.put(0, 39, 22, BAND)
    q.box(-1, 36, 20, 1, 36, 20, RIM)
    q.box(-2, 49, 28, 2, 49, 30, RUST)
    q.box(-1, 46, 31, 1, 48, 31, SLATE)
    q.put(0, 47, 31, AMBER)


def _crown(m):
    """吊冠顶部为开孔压盖，从高处能看到晶根内圈及四块分开的锁瓦。"""
    for x in span(-12, 12):
        for z in span(-12, 12):
            r = hypot(x, z)
            a, b = sorted((abs(x), abs(z)))
            if r < 5.5:
                m.put(x, 51, z, FROST if a == b or not a else ICE)
                m.put(x, 52, z, LENS if r > 4 else VEIL)
                if r < 3.4:
                    m.put(x, 53, z, BLUE if a else FROST)
                continue
            if r >= 12.45:
                continue
            m.put(x, 51, z, RUST if r < 9 else RIM)
            m.put(x, 54, z, STEEL if r > 10 else GRID if r > 7 else SLATE)
            if r < 7 or r >= 10.75 or a == b or a < 2:
                m.box(x, 52, z, x, 53, z, PLATE if r >= 10 else WEB)
            if a > 1 and r <= 11:
                m.put(x, 55, z, RIM if abs(a-b) > 1 else EDGE)
                if 7 < r < 10:
                    m.put(x, 56, z, RUST if abs(a-b) < 2 else SLATE)
            if 8.25 < r < 11 and a > 2:
                m.put(x, 50, z, STEEL if r > 9.5 else RUST)
    m.put(0, 53, 0, COLD)
    for i in range(4):
        q = _Bay(m, i)
        _cantilever(q)
        _jaw(q)
        q.box(5, 57, 5, 7, 57, 7, RIM)
        q.put(6, 57, 6, HUB)
        q.box(-1, 54, 6, 1, 55, 8, STEEL)
        q.put(0, 55, 7, OCHRE)


# 吊点在第二箍有实腹的位置。北面一只，另两只让开东西方向的井内视线。
# (上耳，弧心，下爪，横销方向)
SLINGS = (
    ((0, -20), (0, -14), (0, -10), (1, 0)),
    ((17, 10), (12, 7), (9, 5), (0, 1)),
    ((-17, 10), (-12, 7), (-9, 5), (0, 1)),
)


def _ears(m):
    for (x, z), _, _, (u, v) in SLINGS:
        m.box(x-1, 36, z-1, x+1, 37, z+1, RIM)
        m.box(x-2*u, 36, z-2*v, x+2*u, 36, z+2*v, WEB, axis='x' if u else 'z')
        for s in SIDES:
            m.put(x+2*s*u, 36, z+2*s*v, HUB)
        m.put(x, 36, z, RUST)
    # 供料管的止口，回收厅版到此封住。
    m.box(-19, 36, -9, -17, 36, -7, SLATE)
    m.put(-18, 36, -8, VENT)


def _lower_hoop(m, short):
    y = 32 if short else 22
    _hoop(m, 14, y, 3, 30, (12, 18, 9))
    for (x, z), (a, b), (c, d), (u, v) in SLINGS:
        # 回收厅版把两节拉杆折回肩下，弧心仍悬在同一组上耳。
        joint = 35 if short else 28
        for s in SIDES:
            i, j = s*u, s*v
            m.box(x+i, joint, z+j, x+i, 35, z+j, WIRE if s < 0 else WEB)
            _strut(m, (x+i, joint, z+j), (a+i, y+1, b+j), RIM)
            _strut(m, (a+i, y, b+j), (c+i, y, d+j), RUST)
            m.put(c+i, y-1, d+j, SLATE)
            m.put(c+i, y+1, d+j, STEEL)
        m.box(x-1, joint-1, z-1, x+1, joint, z+1, SLATE)
        m.box(x-u*2, joint, z-v*2, x+u*2, joint, z+v*2, RUST)
        _strut(m, (x, joint-1, z), (a, y, b), STEEL)
        m.box(a-1, y-1, b-1, a+1, y+1, b+1, RIM)
        m.box(a-u*2, y, b-v*2, a+u*2, y, b+v*2, WEB, axis='x' if u else 'z')
        m.box(c-u, y, d-v, c+u, y, d+v, STEEL)
        m.put(a, y-1, b, AMBER)
        m.put(c, y, d, BAND)


def _facet(face, edge, depth, along, t, thin):
    """冷暗面、乳白面和透光面两两交替。细亮棱在最外层，斜向生长带藏在玻璃后。"""
    if edge < .54 and depth < 1.1:
        return VEIL if face % 3 == 0 else FROST
    if depth > .98:
        return (FROST, BLUE, MILK, DEEP, BLUE, FROST)[face]
    if -.48 < along + (t-.5)*.92 < -.36:
        return MILK if face % 2 else VEIL
    if face in (0, 3):
        return ICE if along > -.18 else BLUE
    if face in (1, 4):
        if along < -.28:
            return LENS if not thin else DEEP
        return DEEP if along < .05 else BLUE
    if along > .19:
        return ICE if thin else VEIL
    if face == 5 and along < -.12:
        return BLUE
    return MILK if along < -.16 else FROST


def _prism(m, root, tip, size, roll):
    """用六个切平面的交集造单晶。交替的长短锥面从不同高度收尖。

    大晶柱只做两层晶皮和透过玻璃可见的乳芯。小晶片实心，端点保持单格。
    """
    x, y, z = root
    X, Y, Z = tip
    height = abs(Y-y)
    dy = 1 if Y > y else -1
    normals = [(cos(radians(roll+60*i)), sin(radians(roll+60*i))) for i in range(6)]
    thin = size <= 2.45
    for k in range(height):
        t = k/height
        cx, cz = x+(X-x)*t, z+(Z-z)*t
        h = y+dy*k
        # 根部有一圈逆斜面，中央直段留出宽阔的解理面。
        neck = min(1, .76+.09*k)
        scale = max(1, size*min(neck, (1-t)*2.9))
        reach = ceil(1.35*scale)
        planes = [max(.9, size*min(neck, (1-t)*s)) for s in (2.1, 3.4)*3]
        for i in span(round(cx)-reach, round(cx)+reach):
            for j in span(round(cz)-reach, round(cz)+reach):
                u, v = i-cx, j-cz
                dist = [p-u*a-v*b for p, (a, b) in zip(planes, normals)]
                depth = min(dist)
                if depth < 0:
                    continue
                if not thin and depth > 1.78:
                    if size > 4 and u*u+v*v <= 2.5:
                        m.put(i, h, j, FROST if v < 0 else BLUE)
                    continue
                face = dist.index(depth)
                a, b = normals[face]
                along = (v*a-u*b)/scale
                edge = min(dist[face-1], dist[(face+1) % 6])-depth
                m.put(i, h, j, _facet(face, edge, depth, along, t, thin))
    # 大倾角的末端最后半截可能只和上一层共棱。
    if (X, Y-dy, Z) not in m.blocks:
        m.put(X, Y-dy, Z, VEIL)
    m.put(X, Y, Z, ICE)


def _backlight(m, short):
    """从四周找露在外面的一对晶皮，只点亮蓝玻璃后的一格，避免把光藏在交叠处。"""
    high = (((-6, 41), (5, 39)), ((-5, 40), (6, 43)),
            ((-5, 43), (5, 41)), ((-6, 42), (4, 40)))
    low = (((5, 31), (-7, 26), (0, 11)), ((-3, 34), (6, 29), (0, 18)),
           ((-6, 27), (2, 32), (1, 15)), ((-3, 31), (4, 24), (1, 20)))
    for turn in range(4):
        q = _Bay(m, turn)
        for x, y in high[turn] + (() if short else low[turn]):
            for z in range(19, 0, -1):
                if q.pos(x, y, z) in m.blocks and q.pos(x, y, z-1) in m.blocks:
                    q.put(x, y, z, ICE)
                    q.put(x, y, z-1, COLD)
                    break


def _bouquet(m, short):
    # 晶根错开半个切面。长柱错落穿过最小箍，短版的尖端悬在回收厅天窗上方。
    _prism(m, (-1, 50, 0), (0, 32 if short else 9, 0), 6.9, 14)
    # 外层晶柱向不同方向扇开，朝南保留一道从长晶根到尖端的通透纵缝。
    # 根部、长版晶尖、短版尖高、晶宽、切面方位。
    shafts = (
        ((-6, 50, -4), (-16, 26, -10), 35, 3.15, 42),
        ((3, 49, -6), (6, 17, -11), 33, 3.2, 21),
        ((7, 50, -2), (19, 26, -6), 37, 2.9, 5),
        ((6, 49, 4), (11, 15, 2), 34, 3.0, 38),
        ((-5, 49, 6), (-11, 21, 12), 33, 3.25, 16),
        ((-7, 48, 1), (-18, 27, 5), 36, 2.65, 49),
        ((2, 46, 6), (6, 25, 17), 35, 2.5, 9),
    )
    for base, tip, stop, width, roll in shafts:
        x, y, z = tip
        if short:
            x, y, z = round(x*.86), stop, round(z*.86)
        _prism(m, base, (x, y, z), width, roll)
    for a, b, r in (
        ((-6, 46, -7), (-10, 36, -13), 1.95),
        ((-9, 47, 2), (-16, 38, 8), 1.65),
        ((5, 48, -6), (12, 34, -12), 2.25),
        ((9, 47, 3), (16, 35, 7), 1.95),
        ((-2, 45, 7), (-3, 36, 13), 1.8),
        ((0, 48, -7), (-3, 37, -14), 2.1),
    ):
        _prism(m, a, b, r, 31)
    if not short:
        # 晶簇中腰的二次分叉，尖端不碰下方培养罐。
        _prism(m, (-9, 37, -5), (-12, 21, -4), 2.2, 35)
        _prism(m, (4, 36, -8), (1, 24, -13), 1.95, 12)
        _prism(m, (-6, 34, 8), (-4, 16, 10), 2.15, 6)
        _prism(m, (8, 30, 3), (7, 20, 8), 1.75, 28)
    _backlight(m, short)


def _saucer(m):
    """三阶浅铜盘。底下的十字龙骨和八条斜肋把空心翻沿落在五处基座上。"""
    for x in span(-15, 15):
        for z in span(-15, 15):
            r = hypot(x, z)
            if r > 14.65:
                continue
            a, b = sorted((abs(x), abs(z)))
            ray = a == 0 or a == b
            seam = a == 1 or b-a == 1
            # 石座、浅槽和辐射形回流篦子。盘心下的镜片只在背后藏一盏灯。
            if r < 9.6 or r > 12.5 or ray or seam:
                m.put(x, 0, z, DARK if not ray else RIM)
            if r < 4.25:
                m.put(x, 0, z, FROST if ray else BLUE)
                m.put(x, 1, z, ICE if r < 3.2 else SLATE)
            elif r < 9.6:
                block = PINK if r < 5 or r > 8.45 else COPPER
                if ray:
                    block = GRID
                elif seam:
                    block = SEAM if a == 1 else PINK
                elif x+2*z > 13 or (x-z < -8 and z < 3):
                    block = OXIDE if z % 3 else SLATE
                m.put(x, 1, z, block)
            elif r < 12.5:
                if r < 10.8 or seam or ray:
                    m.put(x, 1, z, RUST if ray else SLATE)
                m.put(x, 2, z, GRID if ray else RIM if r < 10.55 else PINK if seam else COPPER)
            else:
                m.put(x, 1, z, RIM if ray else SLATE if r > 13.5 else DARK)
                m.put(x, 2, z, STEEL if ray else SEAM if r < 13.6 else RUST)
                m.put(x, 3, z, RIM if r > 13.75 else COPPER if not seam else PINK)
                if r > 13.35 and a > 2 and a+2 < b:
                    m.put(x, 4, z, 'polished_granite_slab', type='bottom')
    m.put(0, 0, 0, COLD)
    m.put(0, 1, 0, VEIL)
    m.foot(0, -1, 0, RIM)
    for k in range(4):
        q = _Bay(m, k)
        # 四对汇流齿，空出中轴。相邻的三个踏步分别嵌入盘内和盘外。
        q.box(-1, 0, 11, 1, 0, 18, RIM)
        m.foot(*q.pos(0, -1, 12), RIM)
        q.box(-1, 0, 18, 1, 0, 19, STEEL)
        q.box(-1, 1, 10, 1, 1, 16, RIM)
        q.box(-1, 2, 12, 1, 2, 15, STEEL)
        q.box(-1, 3, 13, 1, 3, 14, GRID)
        for y, z in ((1, 17), (2, 16), (3, 15)):
            q.box(-1, y, z, 1, y, z, 'polished_andesite_stairs', facing='north')
        for y, z in ((2, 10), (3, 12)):
            q.box(-1, y, z, 1, y, z, 'polished_granite_stairs', facing='south')
        for s in SIDES:
            q.box(2*s, 0, 14, 2*s, 1, 17, RIM)
            q.box(2*s, 2, 14, 2*s, 2, 16, RUST)
            q.box(2*s, 3, 14, 2*s, 3, 15, SLATE)
            q.put(2*s, 3, 14, HUB)
            q.put(2*s, 2, 16, OCHRE)
            q.box(3*s, 2, 10, 3*s, 3, 10, STEEL)
            q.put(3*s, 3, 11, 'polished_deepslate_slab', type='bottom')
            q.put(3*s, 3, 10, RUST)
            q.put(3*s, 2, 9, 'polished_granite_slab', type='bottom')
        q.put(0, 1, 5, COLD)
        q.put(0, 1, 8, SLATE)
        q.box(6, 2, 6, 7, 2, 7, RIM)
        q.put(6, 2, 6, AMBER)
        # 对角泄料槽接培养罐的底盘，槽边窄一层，露出暗色下衬。
        for s in (-2, -1, 0, 1, 2):
            q.rod((7+s, 1, 7), (14+s, 1, 14), DARK)
            q.rod((7+s, 2, 7), (14+s, 2, 14), COPPER if abs(s) == 2 else GRID)
        for s in SIDES:
            q.rod((9+2*s, 3, 9), (13+2*s, 3, 13), SLATE)
        q.put(10, 3, 10, HUB)
    # 承盘里只有掉落的晶皮和结垢。可回收的真晶芽留给养晶床。
    for x, z, dx in ((-4, 5, -1), (6, -2, 1), (5, -4, -1), (-2, -6, 1)):
        m.put(x, 2, z, FROST)
        m.put(x+dx, 2, z, 'diorite_slab', type='bottom')
    m.put(-4, 3, 5, ICE)
    m.put(6, 3, -2, VEIL)


def _octagon(r):
    """罐体局部坐标及到最近切面的距离。"""
    for u in span(-r, r):
        for v in span(-r, r):
            d = min(r-abs(u), r-abs(v), r+r//2-abs(u)-abs(v))
            if d >= 0:
                yield u, v, d


def _bed(q):
    # 双层车架底盘、沉槽和一圈八角密封垫。
    for u, v, d in _octagon(6):
        x, z = 15+u, 15+v
        q.put(x, 0, z, RIM if d == 0 else 'deepslate_bricks')
        if d or u == 0 or v == 0:
            q.put(x, 1, z, GRID if d < 2 else SLATE)
        if d >= 2:
            q.put(x, 2, z, RUST if d == 2 else PINK)
    for u, v, d in _octagon(4):
        x, z = 15+u, 15+v
        q.put(x, 3, z, COPPER if not d else SLATE if d == 1 else RIM)
        if not d:
            q.put(x, 4, z, STEEL if not (u and v) else RUST)
    for a in SIDES:
        for b in SIDES:
            x, z = 15+4*a, 15+4*b
            q.box(x, 1, z, x, 2, z, RIM)
            q.put(x, 3, z, HUB)
            q.box(x-a, 2, z, x-a, 3, z-b, STEEL)
            q.put(x, 2, z-b, OCHRE)
    q.m.foot(*q.pos(15, -1, 15), RIM)


def _glasshouse(q, h):
    """四只同源培养罐：盛晶、迸裂、留着顶盖的空罐、只剩下座的废槽。"""
    kind = q.turn
    covered = kind in (0, 2)
    for u, v, d in _octagon(4):
        x, z = 15+u, 15+v
        if covered:
            q.put(x, h-1, z, SLATE if d else RUST)
            if d:
                q.put(x, h, z, RIM if d == 1 else GRID)
            if d > 2:
                q.put(x, h+1, z, STEEL)
        if d:
            continue
        highest = h-2
        if kind == 1:
            # 破口朝向晶井，背面残留一扇锯齿形高窗。
            highest = 4 + max(0, (6+u+v)//2 + (2*u+v) % 3-1)
        elif kind == 2 and u+v < -2:
            highest = 5 + abs(u) % 2
        elif kind == 3:
            highest = 4 + ((u-v) % 3 if u > 0 or v > 1 else 0)
        for y in range(5, highest+1):
            if u == 0 or v == 0:
                block = WEB if y != 7 else RUST
            elif y in (6, h-3) and (covered or u+v > 0):
                block = SLATE
            elif u+v >= 3:
                block = SLATE if (abs(u) == 2 or abs(v) == 2) else LENS
            else:
                block = ICE if y > 6 else LENS
            q.put(x, y, z, block)
    if covered:
        for u, v, d in _octagon(5):
            if not d:
                q.put(15+u, h-2, 15+v, STEEL if u and v else HUB)
                q.put(15+u, h-1, 15+v, 'polished_deepslate_slab', type='bottom')
        q.put(15, h-2, 15, COLD)
        q.put(15, h+1, 15, VENT)
    # 外护柱、抱瓦和断开的上拉杆。
    for i in range(4):
        side = _Bay(q.m, q.turn+i)
        interior = i in (1, 2)
        # 将朝外的一根立柱绕罐心转到其余三面。
        x, z = ((15, 15), (15, -15), (-15, -15), (-15, 15))[i]
        top = h-2 if covered else (5 if interior else h)
        side.box(x, 2, z+5, x, top, z+5, WEB)
        side.box(x, 4, z+4, x, top, z+4, LACE if interior else RIM)
        side.box(x-1, 4, z+5, x+1, 4, z+5, RUST)
        side.put(x, 4, z+5, HUB)
        if top >= 7:
            side.box(x-1, 7, z+5, x+1, 7, z+5, STEEL)
            side.put(x, 7, z+5, OCHRE)
        side.box(x-1, top, z+5, x+1, top, z+5, SLATE)
        side.put(x, top, z+5, HUB)
        if not covered and not interior:
            side.rod((x, top, z+4), (x+1, top+1, z+2), RUST)
            side.put(x+1, top+1, z+1, GRID)
    q.box(13, 2, 10, 13, 3, 11, VENT)
    q.put(13, 4, 10, 'polished_andesite_slab', type='bottom')
    q.put(13, 3, 10, AMBER if kind in (0, 2) else RUST)


def _specimens(q):
    # 罐内的晶体有正生和侧生两种方向。废槽沉积物已漫过拆掉的前框。
    if q.turn == 0:
        _prism(q.m, q.pos(15, 4, 15), q.pos(14, 13, 15), 2.15, 25)
        _prism(q.m, q.pos(16, 4, 15), q.pos(17, 10, 14), 1.35, 10)
        q.put(14, 9, 14, COLD)
        q.put(14, 9, 13, ICE)
    elif q.turn == 1:
        _prism(q.m, q.pos(15, 4, 16), q.pos(11, 15, 12), 2.25, 41)
        _prism(q.m, q.pos(14, 5, 15), q.pos(16, 10, 12), 1.45, 7)
        _prism(q.m, q.pos(16, 4, 15), q.pos(18, 13, 16), 1.65, 56)
        q.put(12, 11, 13, COLD)
        q.put(11, 11, 13, ICE)
    elif q.turn == 2:
        q.box(15, 11, 15, 15, 16, 15, WEB)
        q.box(14, 12, 14, 16, 12, 16, RUST)
        for x in (14, 16):
            q.box(x, 10, 15, x, 11, 15, STEEL)
        q.put(15, 4, 15, HUB)
        q.put(16, 4, 13, FROST)
    else:
        for u, v, d in _octagon(3):
            if u+v <= 1:
                q.put(15+u, 4, 15+v, 'tuff' if d else 'granite')
                if d and u+v < 0:
                    q.put(15+u, 5, 15+v, FROST if u == 0 else 'diorite_slab',
                          **({} if u == 0 else {'type': 'bottom'}))
        q.put(13, 5, 16, ICE)
        q.put(16, 5, 13, VEIL)


def _flange(q, x, y, z, broken):
    """沿 X 的空心法兰。四个压紧螺栓中的一个随下沿一起崩落。"""
    for u, v, d in _octagon(2):
        if not u and not v:
            continue
        if broken and u == -2 and v <= 0:
            continue
        mat = STEEL if d == 0 else RUST
        if not (u and v) and not d:
            mat = HUB
        q.put(x, y+u, z+v, mat)


def _feed_line(q, s, y, stop, drop=False):
    """从培养罐朝断口走。最里面的暗芯退后三格，露出一截空管口。"""
    z = 21
    start = 15*s
    q.box(start-1, y-1, 18, start+1, y+1, z, SLATE)
    q.box(start-1, y, 19, start+1, y, z, COPPER)
    q.box(start-1, y+1, 19, start+1, y+1, z, PINK)
    for x in span(start, stop):
        left = (x-stop)*s
        for h in SIDES:
            for v in (-1, 0, 1):
                if not drop and not left and h < 0 and v != 1:
                    continue
                block = SEAM if h < 0 else PINK if v == 0 else COPPER
                if not drop and left == 1 and h > 0:
                    block = OXIDE
                q.put(x, y+h, z+v, block)
        for v in SIDES:
            crust = left <= 2 or (q.turn == 1 and s < 0 and x < -9)
            q.put(x, y, z+v, OXIDE if crust else COPPER)
        if left == 3 or x == start:
            q.put(x, y, z, 'black_concrete')
    _flange(q, start-2*s, y, z, False)
    _flange(q, stop+2*s, y, z, not drop)
    # 管鞍在罐座下伸出的翼板上，两端都能独立承重。
    q.box(9*s, 0, 19, 13*s, 0, 22, RIM)
    q.box(10*s, 1, z, 10*s, y-2, z, LACE)
    q.box(10*s, 1, z-1, 10*s, y-2, z-1, WEB)
    q.box(10*s, y-2, z-1, 10*s, y-2, z+1, RUST)
    q.rod((12*s, 1, z), (10*s, y-3, z), SLATE)
    q.put(10*s, 1, z, HUB)
    if drop:
        # 后管拐下接铜盘，直角处的铁壳比铜皮多包一层。
        q.box(stop-1, 4, z-1, stop+1, y+1, z+1, COPPER)
        q.box(stop, 4, z-1, stop, y, z-1, PINK)
        for level in (4, 7, y):
            for u, v, d in _octagon(2):
                if not d:
                    q.put(stop+u, level, z+v, RUST if level == 7 else RIM)
        q.box(stop-1, 3, 13, stop+1, 4, z, SEAM)
        q.box(stop, 4, 13, stop, 4, z, COPPER)
        q.box(stop-1, 3, 17, stop+1, 4, 17, STEEL)
        q.put(stop, 4, 17, HUB)
        q.box(stop-1, 0, 19, stop+1, 2, z+1, SLATE)
        q.box(stop, 0, 14, stop, 0, 19, RIM)
    else:
        # 残留的下衬比镀层长，留下一处不对称断齿。
        q.put(stop-s, y-1, z+1, RUST)
        q.put(stop-s, y, z+1, PINK)
        if q.turn == 1:
            q.put(stop, y-2, z+1, FROST)


def _riser(m):
    """西北一对旧供料立管。粗管仍接在盖板上，伴管在弯头附近折断。"""
    m.box(-18, 22, -8, -18, 35, -8, COPPER)
    m.box(-17, 26, -8, -17, 35, -8, SEAM)
    m.box(-18, 22, -14, -18, 22, -8, COPPER)
    m.box(-18, 18, -14, -18, 22, -14, RUST)
    m.box(-18, 18, -15, -15, 18, -13, RIM)
    m.box(-17, 19, -14, -15, 19, -14, VENT)
    m.box(-17, 19, -13, -17, 23, -13, SEAM)
    m.box(-17, 23, -13, -17, 23, -11, OXIDE)
    for y in (23, 29, 35):
        m.box(-19, y, -9, -17, y, -7, RIM)
        m.put(-18, y, -7, HUB)
        m.put(-19, y, -8, RUST)
    m.box(-18, 21, -14, -18, 21, -12, OXIDE)
    m.box(-18, 27, -7, -18, 31, -7, OXIDE)
    m.put(-18, 30, -7, SLATE)


def _nursery(m):
    _saucer(m)
    for turn, height in enumerate((16, 12, 18, 8)):
        q = _Bay(m, turn)
        _bed(q)
        _glasshouse(q, height)
        _specimens(q)
    _feed_line(_Bay(m, 0), 1, 8, 7)
    _feed_line(_Bay(m, 0), -1, 5, -6)
    _feed_line(_Bay(m, 1), 1, 9, -1)
    _feed_line(_Bay(m, 1), -1, 11, -6)
    _feed_line(_Bay(m, 2), 1, 11, 6, drop=True)
    _feed_line(_Bay(m, 3), 1, 5, 4)
    _feed_line(_Bay(m, 3), -1, 9, -5)
    _riser(m)


def build():
    """只返回稀疏外景。两个版本的晶簇共用同一组钢爪和止口。"""
    frame = Model()
    _hoop(frame, 29, 47, 4, 0, (6, 12, 8, 9))
    _hoop(frame, 20, 38, 4, 0, (8, 8, 13, 6))
    _crown(frame)
    _ears(frame)
    result = {'always': frame}
    for name, short in (('normal', False), ('challenge', True)):
        m = Model()
        _bouquet(m, short)
        _lower_hoop(m, short)
        if not short:
            _nursery(m)
        # 钢爪嵌进晶根的位置只随公共件导出，拼入顺序不影响咬合处的外形。
        for p in frame.blocks.keys() & m.blocks.keys():
            del m.blocks[p]
        result[name] = m
    return result
