"""深园 · 雨幕隔离院外景。悬架、两座外翼和岩顶下的植物观察井。

中央井的四只吊耳止于 Y14，承接专房底面或普通版标本钟。
顶轨在 Y47 共用。两种中段各自把井底的荷载传给顶轨。
模板不清场，也不生成通往拼图房的出口。所有断桥都是外景。
"""

from math import hypot

from blocks import Model, span


_SIDES = (-1, 1)
_AXES = ((1, 0), (0, 1), (-1, 0), (0, -1))

_BEAM = 'polished_basalt'
_IRON = 'polished_andesite'
_EDGE = 'polished_deepslate'
_ROCK = 'undergarden:polished_depthrock'
_TILE = 'undergarden:depthrock_tiles'
_COLD = 'undergarden:shiverstone_bricks'
_JOINT = 'chiseled_deepslate'
_WET = 'cyan_terracotta'
_TAR = 'gray_concrete'
_SEAL = 'black_concrete'
_FOG = 'light_gray_concrete'
_ENAMEL = 'white_concrete'
_RIM = 'smooth_stone'
_BLUE = 'cyan_concrete'
_CLIP = 'yellow_terracotta'
_SCAR = 'red_terracotta'
_RUST = 'terracotta'
_PIPE = 'stripped_warped_stem'
_BARK = 'undergarden:stripped_smogstem_log'
_VEIN = 'stripped_crimson_stem'
_ROT = 'nether_wart_block'
_GLASS = 'cyan_stained_glass'
_SMOKE = 'gray_stained_glass'
_CLEAR = 'light_blue_stained_glass'
_PEARL = 'white_stained_glass'
_RESIN = 'orange_stained_glass'
_LIP = 'polished_deepslate_slab'
_SILL = 'smooth_stone_slab'
_SEA = 'sea_lantern'
_WARM = 'shroomlight'


def _run(m, b, *points):
    """沿折线铺杆，转弯和斜段逐轴补格，木纹和管纹随轴转向。"""
    for a, end in zip(points, points[1:]):
        delta = [q-p for p, q in zip(a, end)]
        n = max(map(abs, delta))
        p = list(a)
        axial = b in (_BEAM, _BARK, _PIPE, _VEIN)
        if axial:
            m.put(*a, b, axis='xyz'[max(range(3), key=lambda i: abs(delta[i]))])
        else:
            m.put(*a, b)
        for i in range(1, n+1):
            for j in range(3):
                target = a[j] + round(i*delta[j]/n)
                if target != p[j]:
                    p[j] = target
                    if axial:
                        m.put(*p, b, axis='xyz'[j])
                    else:
                        m.put(*p, b)


def _circle(r, inner=0):
    for x in span(-r, r):
        for z in span(-r, r):
            d = int(hypot(x, z) + .5)
            if inner <= d <= r:
                yield x, z, d


def _ring(m, y, radius, inner, block, z0=0):
    for x, z, _ in _circle(radius, inner):
        m.put(x, y, z+z0, block)


def _drip(m, x, y, z, length):
    """落水紧贴出水嘴。深色玻璃中间的浅段模拟断流，不悬置水珠。"""
    m.put(x, y, z, _IRON)
    m.put(x, y-1, z, _EDGE)
    for k in range(2, length):
        tone = _SMOKE if k % 7 in (2, 3) else _GLASS
        m.put(x, y-k, z, _CLEAR if k % 7 == 0 else tone)
    m.put(x, y-length, z, _PEARL if length % 2 else _GLASS)


def _truss(m, a, b, offset, along_x):
    """三格高的双弦梁，腹板交替外露。半砖止于下翼缘，不下探到房顶。"""
    def point(t, y, side=0):
        return (t, y, offset+side) if along_x else (offset+side, y, t)

    for t in span(a, b):
        phase = (t-a) % 8
        splice = phase == 0 or t == b
        m.put(*point(t, 45), _BEAM, axis='x' if along_x else 'z')
        m.put(*point(t, 47), _ROCK if phase < 6 else _IRON)
        if splice or phase in (1, 3, 5, 7):
            m.put(*point(t, 46), _IRON if splice else _WET)
        for s in _SIDES:
            if splice:
                m.put(*point(t, 45, s), _EDGE)
                m.put(*point(t, 46, s), _CLIP)
                m.put(*point(t, 47, s), _EDGE)
            elif phase in (2, 6):
                m.put(*point(t, 45, s), _LIP, type='top')


def _crown(m):
    # 内横梁绕过专房。两条外横梁与纵向边梁由削角斜撑合龙。
    for s in _SIDES:
        _truss(m, -53, 53, s*54, True)
        _truss(m, -54, 54, s*30, False)
        _truss(m, -41, 41, s*73, False)
        _truss(m, -54, 54, s*53, False)
        for t in _SIDES:
            _truss(m, 25*s, 78*s, t*24, True)
            for y, b in ((45, _BEAM), (46, _WET), (47, _EDGE)):
                _run(m, b, (s*53, y, t*54), (s*60, y, t*54),
                     (s*73, y, t*41))
            # 主吊点与选址器的四根岩顶取样柱重合，副吊点分担外翼。
            for x, z in ((30*s, 24*t), (73*s, 24*t), (53*s, 54*t)):
                m.box(x-1, 45, z-1, x+1, 46, z+1, _EDGE)
                for dx, dz in _AXES:
                    m.put(x+dx, 46, z+dz, _JOINT)
                    m.put(x+dx, 47, z+dz, _IRON)
        # 横向回水管在两侧各自折回，不指向某个随机气闸。
        for t in _SIDES:
            m.box(31*s, 46, 22*t, 73*s, 46, 22*t, _PIPE, axis='x')
            for x in (31, 42, 53, 64, 73):
                m.box(x*s, 46, 22*t, x*s, 46, 24*t, _IRON)
    # Y47 单层十字顶轨压在专房顶板或标本钟吊盘上。
    m.box(-30, 47, 0, 30, 47, 0, _BEAM, axis='x')
    m.box(0, 47, -54, 0, 47, 54, _BEAM, axis='z')
    for s in _SIDES:
        m.box(-30, 47, 24*s, 30, 47, 24*s, _EDGE)
        m.box(s, 47, -2, s, 47, 2, _IRON)
        m.box(18*s, 47, -24, 18*s, 47, 24, _BEAM, axis='z')
        for t in _SIDES:
            _run(m, _IRON, (18*s, 47, 15*t), (27*s, 47, 24*t))
            m.box(17*s, 47, 10*t, 19*s, 47, 12*t, _EDGE)
    m.hanger(0, 47, 0, _BEAM)
    for s in _SIDES:
        for t in _SIDES:
            for x, z in ((30, 24), (73, 24), (53, 54)):
                m.hanger(s*x, 47, t*z, _BEAM)


def _rain_lips(m):
    """两端的悬挑集水槽。只有槽唇垂下，避开所有可能的入口和回程台前方。"""
    for s in _SIDES:
        # 南端让出正对温室的视野，北端只剩一截完整的梳状分流板。
        for x, falls in (
            (s*30, (8, 13, 22, 26, 11, 0, 0, 6, 15, 9, 5)),
            (-s*30 if s > 0 else 0, (0, 7, 12, 0, 5, 17, 21, 13, 8)),
        ):
            half = len(falls)//2
            for t in _SIDES:
                u = x+t*half
                _run(m, _BEAM, (x+2*t, 47, s*54), (u, 47, s*58), (u, 47, s*64))
                m.box(u, 45, s*54, u, 45, s*64, _EDGE)
                for d in (55, 59, 63):
                    m.box(u, 45, s*d, u, 47, s*d, _IRON)
                m.put(u, 46, s*64, _CLIP)
            m.box(x, 46, s*54, x, 46, s*63, _PIPE, axis='z')
            m.box(x-half, 46, s*62, x+half, 46, s*63, _WET)
            m.box(x-half, 45, s*63, x+half, 45, s*64, _ROCK)
            m.box(x-half+1, 46, s*64, x+half-1, 46, s*64, _RIM)
            for i, length in enumerate(falls):
                if length:
                    u = x+s*(i-half)
                    _drip(m, u, 44, s*64, length)
                    if length > 16:
                        m.box(u, 37, s*64, u, 42, s*64, _SMOKE)


class _Wing:
    """两翼相差半圈。u 向外，v 由病房指向废液沉降筒。"""

    def __init__(self, model, side):
        self.m = model
        self.side = side

    def put(self, u, y, v, b, **props):
        self.m.put((73+u)*self.side, y, v*self.side, b, **props)

    def box(self, u, y, v, U, Y, V, b, **props):
        s = self.side
        self.m.box((73+u)*s, y, v*s, (73+U)*s, Y, V*s, b, **props)

    def facing(self, direction):
        return 'south' if direction*self.side > 0 else 'north'


def _ward_end(w, y, v, side):
    """削角的盲端。接轨侧是密封隔板，背面用凸出的瓷十字和两排百叶识别病区。"""
    for j in range(1, 5):
        d = v + j*side
        width = 6-max(0, j-1)
        w.box(-width, y, d, width, y, d, _ROCK)
        w.box(-width, y+9, d, width, y+9, d, _IRON)
        w.box(1-width, y+10, d, width-1, y+10, d, _SILL, type='bottom')
        for t in _SIDES:
            u = width*t
            w.box(u, y+1, d, u, y+8, d, _WET)
            w.box(u, y+2, d, u, y+6, d, _SMOKE if j == 1 else _GLASS)
            w.put(u, y+7, d, _RIM)
            w.put(u, y+8, d, _TAR)
            w.box(u, y-1, d, (width-1)*t, y-1, d, _EDGE)
            w.box(u, y+1, d-side, u, y+8, d-side, _BEAM, axis='y')
    d = v+4*side
    w.box(-3, y+1, d, 3, y+8, d, _TAR)
    for t in _SIDES:
        w.box(t*3, y+1, d, t*3, y+8, d, _IRON)
        for k in (2, 4, 6):
            w.put(t*3, y+k, d+side, _LIP, type='top')
    if side < 0:
        w.box(-2, y+2, d, 2, y+6, d, _BLUE)
        w.box(0, y+2, d-1, 0, y+6, d-1, _ENAMEL)
        w.box(-2, y+4, d-1, 2, y+4, d-1, _ENAMEL)
        w.box(-3, y+7, d-1, 3, y+7, d-1, _SILL, type='top')
    else:
        w.box(-2, y+1, d, 2, y+6, d, _ROCK)
        for k in range(2, 6):
            w.box(-2, y+k, d, 2, y+k, d, _FOG if k % 2 else _IRON)
        w.box(0, y+1, d, 0, y+6, d, _SEAL)
        w.box(-2, y+7, d, 2, y+7, d, _CLIP)


def _ward_bay(w, y, v, index):
    # 一间暗窗宽五格。窗下板缝的水痕沿外露排管继续向下。
    for t in _SIDES:
        u = t*6
        w.box(u, y+1, v+1, u, y+8, v+5, _WET)
        w.box(u, y+1, v+1, u, y+1, v+5, _FOG)
        w.box(u, y+7, v+1, u, y+7, v+5, _RIM)
        w.box(u, y+8, v+1, u, y+8, v+5, _TAR)
        # 朝向上层回程台的这扇窗用平口，平台外再留三格净空。
        if not (t == -1 and v == -18):
            w.box(t*7, y+7, v+1, t*7, y+7, v+5, _SILL, type='top')
        w.box(t*7, y, v+1, t*7, y, v+5, _LIP, type='top')
        broken = w.side < 0 and t == 1 and index == 2
        for j in range(1, 6):
            d = v+j
            if broken:
                # 锐角朝向室内，长碎片搁在向内弯曲的窗台上。
                h = (5, 2, 0, 1, 4)[j-1]
                if h:
                    w.box(u, y+2, d, u, y+1+h, d, _GLASS)
                if j in (2, 3, 4):
                    w.put(u, y+6, d, _SMOKE)
                    w.put(5, y+1, d, _IRON)
                    w.put(4, y+1, d, _CLEAR)
            elif j == 3:
                w.box(u, y+2, d, u, y+6, d, _TAR)
                w.put(u, y+2, d, _BLUE)
            else:
                k = (index*3 + j + t) % 4
                w.box(u, y+2, d, u, y+6, d, _SMOKE)
                w.box(u, y+6-k, d, u, y+6, d, _GLASS)
                if k == 3:
                    w.put(u, y+1, d, _WET)
        if broken:
            _run(w, _VEIN, (7, y+5, v+1), (6, y+5, v+2),
                 (4, y+3, v+3), (3, y+3, v+5))
            w.box(7, y+3, v+1, 7, y+4, v+2, _ROT)
            w.put(7, y+3, v+3, _RESIN)
            continue
        # 窗后的脚轮、空床垫和偏开的帘子，给烟玻璃留下景深。
        a = 3*t
        if (index+t*w.side) % 4:
            for k in (2, 4):
                w.put(a, y+1, v+k, _EDGE)
            w.put(a, y+1, v+3, _LIP, type='top')
            w.box(a, y+2, v+2, a, y+2, v+4, 'cyan_wool')
            w.put(a, y+2, v+4, 'white_wool')
            w.put(a, y+2, v+5, 'polished_andesite_stairs',
                  facing=w.facing(1), half='top', shape='straight')
        w.box(t*2, y+7, v+1, 5*t, y+7, v+1, _BEAM, axis='x')
        w.box(t*4, y+3+(index % 2), v+1, t*5, y+6, v+1, _FOG)


def _yokes(w, y, start):
    """纵轨下的三副鞍座。每副一对斜拉杆，绕到外墙抱住病区的两根底梁。"""
    w.box(0, y+10, start, 0, y+10, 6, _BEAM, axis='z')
    for v in (start, -12, 6):
        w.box(-5, 44, v, 5, 44, v, _BEAM, axis='x')
        w.box(-1, 43, v-1, 1, 44, v+1, _EDGE)
        for t in _SIDES:
            _run(w, _BEAM, (5*t, y-2, v), (8*t, y-1, v),
                 (8*t, y+9, v), (4*t, y+13, v), (0, 44, v))
            foot = max(start-3, min(9, v+6*t))
            _run(w, _IRON, (0, y+10, foot), (0, y+11, foot),
                 (0, 43, v+t))
            w.box(2*t, 43, v-1, 2*t, 44, v+1, _IRON)
            w.put(2*t, 43, v, _CLIP)
            w.box(8*t, y, v, 8*t, y+1, v, _IRON)
            w.box(8*t, y+7, v-1, 8*t, y+9, v+1, _EDGE)
            w.put(8*t, y+7, v, _CLIP)
            w.put(8*t, y+8, v, _JOINT)
            w.box(5*t, y+10, v, 5*t, 43, v, _IRON)
            w.put(5*t, 43, v, _JOINT)


def _ward(w, y, start):
    for v in span(start, 6):
        for u in span(-6, 6):
            a = abs(u)
            w.put(u, y, v, _EDGE if a == 6 else _COLD if a == 3 else _ROCK)
            w.put(u, y+9, v, _IRON if a == 6 else _TAR if a < 2 else _TILE)
        w.put(0, y+8, v, _BEAM, axis='z')
        if v % 6:
            continue
        w.box(-6, y-1, v, 6, y-1, v, _BEAM, axis='x')
        w.box(-6, y+10, v, 6, y+10, v, _IRON)
        for t in _SIDES:
            w.box(6*t, y, v, 6*t, y+9, v, _BEAM, axis='y')
            w.box(7*t, y+1, v, 7*t, y+8, v, _IRON)
            w.box(7*t, y+3, v, 7*t, y+6, v, _RIM)
            w.put(7*t, y+1, v, _CLIP)
            w.put(7*t, y+9, v, _EDGE)
            w.put(6*t, y-2, v, _JOINT)
        if v < 6:
            _ward_bay(w, y, v, (v-start)//6)
    _ward_end(w, y, start, -1)
    _ward_end(w, y, 6, 1)
    _yokes(w, y, start)
    for t in _SIDES:
        # 雨槽和贴墙回管。
        w.box(7*t, y+9, start, 7*t, y+9, 6, _ROCK)
        w.box(5*t, y-2, start, 5*t, y-2, 6, _PIPE, axis='z')
        for j, v in enumerate((start+3, -9, 4)):
            d = (j*5 + t*w.side) % 7
            w.box(8*t, y-d-3, v, 8*t, y+9, v, _PIPE, axis='y')
            w.box(5*t, y-2, v, 8*t, y-2, v, _IRON)
            w.put(8*t, y+7, v, _TAR)
            w.put(8*t, y+1, v, _IRON)
            _drip(w, 8*t, y-d-4, v, 6+d+2*j)


def _settler(w, floor, roof):
    """悬吊式双壁沉降筒。底部反冲洗口收至两格半径，剥落的一面露出捕集管。"""
    v = 27
    bottom = floor-7
    top = roof+8
    for y, r, hole, b in (
        (bottom-2, 2, 0, _SMOKE), (bottom-1, 3, 2, _IRON),
        (bottom, 4, 2, _EDGE), (bottom+1, 5, 0, _TILE),
        (bottom+2, 6, 4, _WET), (bottom+3, 7, 5, _ROCK),
        (bottom+4, 7, 6, _IRON), (floor-1, 8, 6, _EDGE),
        (floor, 8, 6, _FOG), (floor+7, 8, 6, _ROCK),
        (floor+8, 8, 7, _BLUE), (roof-1, 8, 6, _IRON),
        (roof, 8, 6, _EDGE), (top, 8, 6, _RIM),
        (top+1, 7, 4, _IRON), (top+2, 5, 0, _TILE),
    ):
        _ring(w, y, r, hole, b, v)
    for u, z, _ in _circle(7, 7):
        a, b = sorted((abs(u), abs(z)))
        d = z+v
        w.box(u, bottom+5, d, u, floor-2, d, _TAR)
        w.box(u, floor+1, d, u, floor+6, d, _WET if a < 2 else _FOG)
        w.box(u, floor+9, d, u, roof-2, d, _TAR if a == 0 else _WET)
        w.box(u, roof+1, d, u, top-1, d, _WET)
        if a in (1, 2, 4):
            w.box(u, floor+2, d, u, floor+5, d, _SMOKE)
            w.box(u, roof+2, d, u, top-2, d, _GLASS)
        if a in (2, 3, 4):
            if u > 0 and w.side < 0:
                w.box(u, floor+9, d, u, floor+8+a, d, _SCAR)
                w.box(u, floor+9+a, d, u, roof-2, d, _SMOKE)
            else:
                stain = (u+z*3) % 4
                w.box(u, floor+9, d, u, roof-2-stain, d, _GLASS)
        if a == 0 or a == b:
            w.box(u, bottom+3, d, u, top+1, d, _BEAM, axis='y')
            for y in (floor, floor+8, roof, top):
                w.put(u, y, d, _JOINT)
    for dx, dz in _AXES:
        # 护笼与四根厚吊杆咬合上方的十字横担。
        x, z = dx*8, v+dz*8
        w.box(x, floor-1, z, x, top+1, z, _EDGE)
        for y in (floor, roof, top):
            w.box(x-dz, y, z-dx, x+dz, y, z+dx, _CLIP)
        _run(w, _BEAM, (x, top+1, z), (5*dx, top+4, v+5*dz),
             (5*dx, 44, v+5*dz), (0, 44, v))
        w.box(3*dx, bottom+2, v+3*dz, 3*dx, top+1, v+3*dz, _PIPE, axis='y')
        for y in (floor+1, roof-2):
            _run(w, _IRON, (dx*3, y, v+dz*3), (dx*6, y, v+dz*6))
    # 排气百叶贴在面向外侧的凸罩上。只有西筒的滤网被腐化顶开。
    for y in (floor+2, roof+2):
        w.box(8, y-1, v-2, 8, y+4, v+2, _TAR)
        for n in range(4):
            w.box(9, y+n, v-2, 9, y+n, v+2, _SILL, type='top')
        for dz in (-3, 3):
            w.box(8, y-1, v+dz, 8, y+4, v+dz, _IRON)
    if w.side < 0:
        _run(w, _VEIN, (5, bottom+1, v-2), (8, bottom+4, v-2),
             (9, floor, v), (10, floor+4, v+1), (9, floor+7, v+3),
             (7, roof-2, v+3))
        w.box(8, floor+6, v+2, 9, floor+8, v+3, _ROT)
        w.put(10, floor+7, v+2, _RESIN)
        _run(w, _VEIN, (7, bottom+4, v-2), (7, bottom, v-5), (6, 5, v-5))
    for t in _SIDES:
        _drip(w, t*3, bottom-1, v, bottom-1+(t+1)//2)
        _drip(w, t*6, bottom+3, v+4, bottom+t)


def _gallery(w, y, start, end, broken, high):
    """廊桥残段。断口底板错开，断面能看到玻璃夹层、止动块和两道槽钢。"""
    for d in span(start, end):
        k = end-d if broken > 0 else d-start
        rib = k % 5 == 2 or d in (start, end) and k > 0
        for u in span(-4, 4):
            a = abs(u)
            if k or (u+int(high)) % 3:
                w.put(u, y, d, _IRON if a == 4 else _WET if a == 2 else _ROCK)
            if k > 1 or k == 1 and u < 1:
                w.put(u, y+6, d, _EDGE if rib or a > 2 else _COLD)
        for t in _SIDES:
            w.put(2*t, y-1, d, _BEAM, axis='z')
            if not k:
                w.put(2*t, y-1, d+broken, _CLIP)
                w.put(2*t, y-2, d, _LIP, type='top')
                continue
            u = 4*t
            if rib:
                w.box(u, y, d, u, y+6, d, _BEAM, axis='y')
                w.box(5*t, y, d, 5*t, y+5, d, _IRON)
                w.put(5*t, y+1, d, _CLIP)
                w.box(2*t, y-1, d, 4*t, y-1, d, _EDGE)
            elif k == 1:
                w.box(u, y+1, d, u, y+(3 if t == broken else 1), d, _GLASS)
                w.put(3*t, y+1, d, _CLEAR)
            else:
                w.put(u, y+1, d, _RIM)
                w.box(u, y+2, d, u, y+4, d, _SMOKE if high else _GLASS)
                w.put(u, y+5, d, _TAR)
    if start < 0:
        # 西端被拆走的回廊止于一块压边盲板。
        w.box(-3, y+1, start, 3, y+5, start, _WET)
        w.box(-2, y+2, start, 2, y+4, start, _SMOKE)
        w.box(0, y+2, start, 0, y+4, start, _IRON)


def _evacuation(w, floor, roof):
    """上层封床轨与下层回风廊断在不同位置，坠下的空床只剩头端还被挂住。"""
    lip = 2 if w.side > 0 else -3
    _gallery(w, roof, 11, 13, 1, True)
    _gallery(w, roof, 17, 20, -1, True)
    _gallery(w, floor, -21, lip, 1, False)
    _gallery(w, floor, lip+10, 20, -1, False)
    for t in _SIDES:
        for d in (-19, -7):
            w.box(t*4, floor+6, d, t*4, roof-1, d, _BEAM, axis='y')
            w.box(t*4, roof-1, d, t*5, roof-1, d, _IRON)
            w.put(t*4, floor+7, d, _CLIP)
        w.box(t*3, floor+6, 17, t*3, roof-1, 17, _BEAM, axis='y')
        w.box(t, floor-2, -20, t, floor-2, lip+1, _BEAM, axis='z')
        for d in range(-19, lip, 5):
            w.box(-2, floor-2, d, 2, floor-2, d, _IRON)
        w.box(t*2, roof-2, 7, t*2, roof-2, 14, _BEAM, axis='z')
        w.put(t*2, roof-2, 15, _JOINT)
    _drip(w, -4, floor-1, 17, floor-4)
    _drip(w, 4, floor-1, lip-2, 5)
    if w.side > 0:
        w.box(-1, floor-3, lip, 1, floor-3, lip, _IRON)
        w.put(0, floor-3, lip, _CLIP)
        for t in _SIDES:
            w.box(t, floor-6, lip, t, floor-4, lip, 'chain', axis='y')
            _run(w, _EDGE, (t, floor-7, lip-1), (t, floor-7, lip),
                 (t, floor-10, lip+3), (t, floor-11, lip+3))
        w.put(0, floor-7, lip-1, _IRON)
        w.put(0, floor-7, lip, 'white_wool')
        _run(w, 'cyan_wool', (0, floor-8, lip), (0, floor-10, lip+2))
        w.put(0, floor-10, lip+3, _IRON)
    else:
        _run(w, _PIPE, (0, floor-2, lip-2), (0, floor-3, lip-2),
             (0, floor-4, lip+3), (0, floor-7, lip+4))
        _drip(w, 0, floor-8, lip+4, 8)


def _underside(w, roof):
    """仰视时东病区露出瓷十字，西病区的吊篮还停在伸出檐口的工字轨下。"""
    if w.side > 0:
        for u, v, r in _circle(4):
            w.put(u, roof-2, v-26, _EDGE if r == 4 else _BLUE)
            if r <= 2 and (not u or not v):
                w.put(u, roof-3, v-26, _ENAMEL)
            if r == 4 and min(abs(u), abs(v)) == 1:
                w.put(u, roof-3, v-26, _JOINT)
        for t in _SIDES:
            w.box(4*t, roof-1, -29, 4*t, roof-1, -23, _IRON)
            for v in (-28, -26, -24):
                w.put(5*t, roof-3, v, _LIP, type='top')
        return

    for t in _SIDES:
        u = 3*t
        w.box(u, roof-2, -31, u, roof-2, -19, _BEAM, axis='z')
        w.box(u, roof-1, -27, u, roof-1, -19, _IRON)
        w.box(u, roof-3, -31, u, roof-1, -31, _EDGE)
        w.put(u, roof-2, -32, _CLIP)
        w.box(u, 8, -30, u, 8, -23, _BEAM, axis='z')
        for v in (-29, -24):
            w.box(u-1, roof-3, v, u+1, roof-2, v, _ROCK)
            w.put(u, roof-4, v, _JOINT)
            w.box(u, 13, v, u, roof-5, v, 'chain', axis='y')
            w.box(u, 9, v, u, 12, v, _IRON)
            w.put(u, 11, v, _CLIP)
        w.box(u, 10, -28, u, 10, -25, 'iron_bars', north='true', south='true')
        w.box(u, 11, -28, u, 11, -25, _LIP, type='bottom')
    for v in span(-30, -23):
        w.box(-3, 9, v, 3, 9, v, _EDGE if v in (-30, -23) else _WET)
    for v in (-29, -24):
        w.box(-3, 8, v, 3, 8, v, _IRON)
        w.box(-2, 10, v, 2, 10, v, 'iron_bars', east='true', west='true')
        w.box(-2, 11, v, 2, 11, v, _LIP, type='bottom')
    # 短管、拆下的卡箍和一段搭在篮边的软管。
    w.box(-2, 10, -28, -2, 10, -25, _PIPE, axis='z')
    w.put(-2, 10, -27, _CLIP)
    w.box(1, 10, -26, 2, 10, -25, _IRON)
    _run(w, _PIPE, (1, 11, -26), (2, 12, -26), (4, 12, -26),
         (4, 8, -26), (4, 7, -28))
    _drip(w, 4, 6, -28, 4)


def _well(m):
    """观察井向下露出的镜面，内收的三层法兰和向内折断的东侧夹层。"""
    for y, r, hole, b in (
        (-1, 5, 4, _EDGE), (0, 6, 4, _IRON), (1, 7, 5, _WET),
        (2, 9, 6, _ROCK), (3, 10, 8, _EDGE), (4, 11, 9, _FOG),
        (5, 10, 9, _IRON), (11, 10, 9, _WET), (12, 12, 9, _EDGE),
        (13, 13, 8, _ROCK), (14, 12, 7, _IRON)
    ):
        _ring(m, y, r, hole, b)
    for x, z, r in _circle(4):
        m.put(x, 0, z, _GLASS if r > 1 else _CLEAR)
        if not x or not z:
            m.put(x, -1, z, _IRON)
    for x, z, _ in _circle(9, 9):
        a = min(abs(x), abs(z))
        if x > 7 and -3 <= z <= 2:
            # 玻璃内卷后露出两层沉积物。
            h = (4, 2, 1, 0, 1, 3)[z+3]
            if h:
                m.box(x, 6, z, x, 5+h, z, _GLASS)
            m.box(x-2, 5, z, x-1, 5, z, _WET)
            m.put(x-2, 6, z, _CLEAR)
            m.put(x-1, 10, z, _SMOKE)
            m.put(x-1, 11, z, _EDGE)
        elif a in (0, 4, 6):
            m.box(x, 6, z, x, 10, z, _BEAM, axis='y')
        else:
            m.box(x, 6, z, x, 10, z, _SMOKE)
            m.box(x, 8+(x-z) % 3, z, x, 10, z, _GLASS)
    # 上层光井可以看到探头和四支悬垂取样管，探头底下不封实。
    for dx, dz in _AXES:
        _run(m, _IRON, (dx*8, 13, dz*8), (dx*4, 13, dz*4),
             (dx*3, 10, dz*3))
        m.box(dx*3, 5, dz*3, dx*3, 9, dz*3, _PIPE, axis='y')
        m.put(dx*3, 5, dz*3, _CLIP)
        m.put(dx*3, 4, dz*3, _SMOKE)
        _run(m, _BEAM, (dx*5, 0, dz*5), (dx*10, 3, dz*10),
             (dx*11, 5, dz*11))
        m.put(dx*10, 4, dz*10, _JOINT)
        if dx:
            m.put(dx*3, 11, 0, _SEA)
    # 井东的粗根从接缝逆向穿进玻璃。向外分叉后细根都收在最低一层以上。
    _run(m, _VEIN, (18, 5, -9), (15, 2, -7), (14, 2, -3),
         (11, 5, -1), (9, 7, 0), (5, 8, 0), (4, 10, 2))
    _run(m, _VEIN, (14, 2, -5), (14, 0, -1), (10, -1, 1))
    _run(m, _VEIN, (12, 4, -2), (10, 4, -4), (8, 1, -5), (6, 0, -5))
    for x, y, z in ((9, 7, 0), (12, 4, -2), (14, 2, -5), (8, 2, -5)):
        m.box(x, y-1, z-1, x+1, y, z, _ROT)
        m.put(x+1, y-1, z+1, _SCAR)
        m.put(x, y-2, z, _RESIN)


def _bearers(m):
    """四只座脚和外翻的吊耳；转接梁从井壁上方跨到两侧检验窗。"""
    for t in _SIDES:
        z = t*11
        m.box(-18, 13, z, 18, 13, z, _BEAM, axis='x')
        for s in _SIDES:
            x = s*18
            m.box(x-1, 12, z-1, x+1, 14, z+1, _EDGE)
            m.put(x, 13, z+2*t, _JOINT)
            m.put(x+s, 12, z, _CLIP)
            m.box(x, 4, z, x, 11, z, _BEAM, axis='y')
            m.box(x+s, 7, z, x+s, 10, z, _RIM)
            _run(m, _IRON, (x, 5, z), (s*13, 3, t*8), (s*8, 3, t*6))
            _run(m, _ROCK, (x, 10, z), (s*13, 13, z))
            m.box(s*13, 14, z, s*16, 14, z, _LIP, type='bottom')
    for s in _SIDES:
        x = s*18
        m.box(x, 13, -11, x, 13, 11, _BEAM, axis='z')
        m.box(x, 4, -11, x, 4, 11, _EDGE)
        m.box(s*17, 3, -10, s*17, 3, 10, _PIPE, axis='z')
        for z in (-9, 0, 9):
            m.box(16*s, 3, z, x, 4, z, _IRON)
        # 高低两排窄百叶向井外开，筒壁在其后，留下贯通视线的空隙。
        for z in span(-7, 7):
            u = (20-max(0, abs(z)-4))*s
            m.box(s*16, 5, z, u, 5, z, _ROCK)
            m.box(s*16, 12, z, u, 12, z, _IRON)
            if z % 4 == 0 or abs(z) >= 6:
                m.box(u, 6, z, u, 11, z, _BEAM, axis='y')
                m.put(u, 6, z, _CLIP)
            else:
                m.box(u, 6, z, u, 11, z, _WET if z % 2 else _GLASS)
                for y in (7, 9, 11):
                    m.put(u+s, y, z, _SILL, type='top')
        for z in (-7, 7):
            m.box(s*12, 12, z, s*17, 12, z, _EDGE)
            m.box(s*14, 5, z, s*17, 5, z, _BEAM, axis='x')
            _drip(m, s*16, 5, z, 5 if z*s < 0 else 4)


def _leaves(m, x, y, z, flower=False):
    name = 'flowering_azalea_leaves' if flower else 'azalea_leaves'
    m.put(x, y, z, name, persistent='true', distance='1')


def _nursery(m):
    """向南错出的单座弧顶温室。双层种植床下面有加温槽，温室外只有暗窗。"""
    # 每一拱段都在两种高度间补上竖玻璃。山墙向两头收口。
    for x in span(-16, 12):
        end = max(0, abs(x+2)-11)
        width = 5-end
        rib = x in (-16, -13, -8, -3, 2, 7, 9, 12)
        for u in span(-width, width):
            z = 16+u
            a = abs(u)+end
            top = (13, 13, 12, 12, 11, 9)[a]
            m.put(x, 3, z, _EDGE if a == 5 else _ROCK if rib else _COLD)
            if rib:
                m.put(x, 2, z, _BEAM, axis='z')
            elif a >= 4:
                m.put(x, 2, z, _WET)
            if a == 5 or end == 3:
                m.put(x, 4, z, _BLUE if rib else _RIM)
                post = rib and (end != 3 or abs(u) == 2)
                m.box(x, 5, z, x, top-1, z, _IRON if post else _GLASS)
                if not post:
                    m.box(x, 6, z, x, 8, z, _CLEAR)
            if a in (1, 3, 4) and end != 3:
                low = 9 if a == 4 else top-1
                m.box(x, low, z, x, top-1, z, _IRON if rib else _PEARL)
            m.put(x, top, z, _RIM if rib else _PEARL if u == 0 else _GLASS)
        if end == 0:
            m.put(x, 13, 16, _BEAM, axis='x')
            for t in _SIDES:
                m.put(x, 4, 16+6*t, _LIP, type='top')
                m.put(x, 9, 16+6*t, _SILL, type='top')
                m.put(x, 2, 16+2*t, _PIPE, axis='x')
            if rib:
                m.box(x, 10, 13, x, 10, 19, _IRON)
                m.box(x, 11, 16, x, 12, 16, _EDGE)
                m.put(x, 9, 16, _WARM)
    for x in (-13, 9):
        for z in (11, 21):
            m.box(x, 3, z, x, 13, z, _BEAM, axis='y')
            m.put(x, 11, z, _CLIP)
        m.box(x, 13, 11, x, 13, 21, _EDGE)
        m.box(x, 1, 11, x, 1, 21, _ROCK)
        _drip(m, x, 4, 22, 4)
    for t in _SIDES:
        z = 16+2*t
        m.box(-13, 4, z-1, 9, 4, z+1, _IRON)
        m.box(-12, 5, z, 8, 5, z, 'moss_block')
        for i, x in enumerate(range(-12, 9, 2)):
            h = 1 + (i*2 + t) % 3
            m.box(x, 6, z, x, 5+h, z, _BARK, axis='y')
            _leaves(m, x, 6+h, z, i % 3 == 0)
            _leaves(m, x, 5+h, z+t, i % 3 == 1)
            _leaves(m, x+1, 5+h, z)
            if h >= 3:
                _leaves(m, x-1, 5+h, z)
                _leaves(m, x, 5+h, z-t)
        for x in (-10, 0, 5):
            m.put(x, 4, z+t, _WARM)
            m.put(x, 3, z+t, _RESIN)
    m.box(-12, 1, 16, 8, 1, 16, _BEAM, axis='x')
    for x in (-10, -5, 0, 5):
        m.box(x, 2, 14, x, 2, 18, _IRON)
        m.put(x, 1, 16, _CLIP)


def _extracts(m):
    """北侧两只旧风罩；一边尚有叶轮，另一边只余半扇百叶与压扁的集液管。"""
    for s in _SIDES:
        x = 11*s
        for u, v, r in _circle(5):
            a, y = x+u, 8+v
            if r == 5:
                m.box(a, y, -19, a, y, -14, _TILE if v < 0 else _ROCK)
                m.put(a, y, -20, _IRON if abs(v) < 3 else _FOG)
            elif r == 4:
                m.put(a, y, -14, _EDGE)
                m.put(a, y, -19, _WET)
                m.put(a, y, -20, _EDGE)
                if not u or not v:
                    m.put(a, y, -21, _CLIP)
            else:
                m.put(a, y, -14, _TAR)
                if s == 1 and v % 2 == 0 and (u < 0 or v > 0):
                    m.put(a, y, -20, _SILL, type='top')
        for dx, dy in _AXES:
            if s < 0:
                _run(m, _IRON, (x, 8, -19), (x+2*dx, 8+2*dy, -19),
                     (x+3*dx+dy, 8+3*dy-dx, -19))
                m.put(x+dx+dy, 8+dy-dx, -19, _WET)
            _run(m, _BEAM, (x+4*dx, 8+4*dy, -14), (x, 8, -16))
        m.box(x, 8, -20, x, 8, -16, _BEAM, axis='z')
        m.put(x, 8, -20, _JOINT)
        for t in _SIDES:
            m.box(x+2*t, 13, -19, x+2*t, 13, -11, _BEAM, axis='z')
            m.put(x+2*t, 13, -20, _JOINT)
            _run(m, _IRON, (18*s, 8+t, -11), (16*s, 8+t, -16))
            _run(m, _PIPE, (s*7, 6+2*t, -7), (s*7, 6+2*t, -13),
                 (x, 6+2*t, -13))
        _run(m, _IRON, (x, 3, -17), (x, 2, -17), (x, 2, -22),
             (s*5, 2, -22), (s*5, 5, -22))
        _drip(m, s*8, 2, -22, 3)
    # 左罩有一节完好的回水弯，右罩已经被根系撕离。
    _run(m, _PIPE, (-5, 5, -22), (-5, 9, -22), (-5, 10, -13), (-4, 10, -9))
    _run(m, _VEIN, (11, 4, -18), (13, 6, -20), (14, 6, -22),
         (11, 3, -23), (10, 0, -23))
    m.box(12, 5, -21, 13, 6, -20, _ROT)
    m.put(13, 5, -22, _RESIN)
    m.put(5, 6, -22, _RUST)


def _specimen(m):
    """一株跨过观察窗的深园样木。顶梢仍在抽叶，东下枝从根部开始变色。"""
    # 根须贴着凹形栽床，枝梢和玻璃内壁之间留一格以上的间距。
    for x, z, r in _circle(7):
        m.put(x, 16, z, _WET if r == 7 else _ROCK)
        if r < 6:
            m.put(x, 17, z, 'moss_block' if x <= 2 else 'undergarden:deepsoil')
    for dx, dz in _AXES:
        _run(m, _VEIN if dx > 0 else _BARK, (dx*6, 17, dz*6),
             (dx*3, 18, dz*3), (dx, 21, dz))
    for u, v in ((0, 0), (1, 0), (0, 1)):
        _run(m, _BARK, (u, 18, v), (u-1, 23, v-1), (u+1, 27, v),
             (u-1, 30, v+1), (u-1, 33, v))
    # 按窗间缝隙分布树冠，加宽枝头而不把几片冠叶粘成一团。
    for i, (knee, tip) in enumerate((
        ((-4, 23, 1), (-6, 25, 2)), ((-3, 25, -3), (-4, 27, -5)),
        ((2, 26, -3), (4, 28, -5)), ((4, 29, 1), (6, 30, 2)),
        ((0, 30, 4), (1, 32, 6)), ((-4, 31, 1), (-5, 32, 2)),
        ((-1, 33, 0), (-2, 35, -1))
    )):
        x, y, z = tip
        _run(m, _BARK, (0, knee[1]-2, 0), knee, tip)
        for u, v, r in _circle(2):
            if r == 2 and (u+v+i) % 3 == 0:
                continue
            _leaves(m, x+u, y+1, z+v, (u-v+i) % 5 == 1)
            if r <= 1:
                _leaves(m, x+u, y+2, z+v, not r)
            elif u*v == 0:
                _leaves(m, x+u, y, z+v)
                _leaves(m, x+u, y-1, z+v)
        if i in (1, 3, 5):
            m.put(x, y, z+1, _WARM)
    for end in ((6, 25, 2), (5, 23, -4), (2, 24, 6)):
        x, y, z = end
        _run(m, _VEIN, (3, 18, 0), (2, 21, 0), (x, y-2, z), end)
        m.box(x-1, y, z, x+1, y+1, z, _ROT)
        m.box(x, y-1, z-1, x, y+1, z+1, _SCAR)
        m.put(x, y+2, z, _RESIN)
        m.put(x, y-2, z+1, _ROT)


def _bell(m):
    """收腰的标本钟。立筋隔开冷凝窗，每次变径均用双圈压住下层玻璃。"""
    for y, radius, inner, b in (
        (15, 10, 6, _EDGE), (16, 11, 7, _IRON), (17, 10, 8, _RIM),
        (18, 10, 9, _BLUE), (22, 10, 9, _WET), (23, 11, 10, _IRON),
        (30, 11, 10, _ROCK), (31, 11, 10, _FOG), (35, 10, 9, _WET),
        (36, 10, 9, _EDGE), (37, 9, 8, _RIM), (38, 9, 7, _IRON)
    ):
        _ring(m, y, radius, inner, b)
    for low, high, r in ((19, 21, 10), (24, 29, 11), (32, 34, 10)):
        for x, z, _ in _circle(r, r):
            a = min(abs(x), abs(z))
            if a in (3, 7):
                m.box(x, low, z, x, high, z, _BEAM, axis='y')
            else:
                m.box(x, low, z, x, high, z, _SMOKE if a == 6 else _GLASS)
                if a < 3 or a == 5:
                    m.box(x, low, z, x, high-(x-z) % 3, z, _CLEAR)
    for s in _SIDES:
        for t in _SIDES:
            for u in (0, 1):
                _run(m, _IRON if u else _BEAM, (s*(6+u), 16, t*7),
                     (s*(8+u), 23, t*8), (s*(8+u), 31, t*8),
                     (s*(6+u), 36, t*7))
            for y in (18, 23, 31, 35):
                m.box(s*7, y, t*7, s*9, y, t*8, _EDGE)
                m.put(s*9, y, t*8, _CLIP)
                m.put(s*8, y, t*7, _JOINT)
    _specimen(m)


def _bonnet(m):
    """玻璃穹肩向内收成吊盘，四道各自回折的导管夹在径向梁之间。"""
    for y, r, inner, material in (
        (38, 6, 0, _PEARL), (39, 8, 6, _ROCK), (40, 7, 5, _FOG),
        (41, 5, 3, _EDGE), (42, 4, 0, _IRON), (43, 3, 2, _BLUE),
        (44, 4, 2, _TILE), (45, 5, 2, _EDGE), (46, 4, 0, _ROCK),
    ):
        _ring(m, y, r, inner, material)
    m.box(-1, 43, -1, 1, 45, 1, _BEAM, axis='y')
    for dx, dz in _AXES:
        _run(m, _BEAM, (9*dx, 38, 9*dz), (6*dx, 40, 6*dz),
             (4*dx, 40, 4*dz), (2*dx, 42, 2*dz))
        m.put(dx*4, 38, dz*4, _SEA if dz else _IRON)
        m.put(dx*4, 39, dz*4, _IRON)
        _run(m, _PIPE, (8*dx-2*dz, 38, 8*dz+2*dx),
             (8*dx-2*dz, 42, 8*dz+2*dx), (4*dx-2*dz, 42, 4*dz+2*dx),
             (4*dx-2*dz, 45, 4*dz+2*dx))
        m.put(8*dx-2*dz, 41, 8*dz+2*dx, _CLIP)
        m.put(4*dx, 44, 4*dz, _JOINT)


def _suspension(m):
    """双弓形承力架。下端坐在井的四只吊耳上，腰间两层短臂卡住标本钟的箍。"""
    for s in _SIDES:
        x = 18*s
        m.box(x, 44, -11, x, 46, 11, _BEAM, axis='z')
        for t in _SIDES:
            z = t*11
            m.box(x-1, 15, z-1, x+1, 16, z+1, _EDGE)
            m.box(x-1, 43, z-1, x+1, 46, z+1, _ROCK)
            for i in (0, 1):
                _run(m, _BEAM if i == 0 else _IRON,
                     (x, 16, z+t*i), (s*20, 22, z+t*(2+i)),
                     (s*20, 32, z+t*(2+i)), (x, 38, z+t*i), (x, 44, z+t*i))
            _run(m, _BEAM, (x, 17, z), (s*13, 17, z),
                 (s*9, 16, t*7), (s*6, 16, t*7))
            for y in (23, 31):
                _run(m, _BEAM, (s*9, y, t*8), (s*14, y, z),
                     (s*20, y, t*13))
                m.box(s*19, y-1, t*12, s*21, y+1, t*14, _EDGE)
                m.box(s*21, y, t*12, s*21, y, t*14, _CLIP)
                m.put(s*21, y, t*13, _JOINT)
            _run(m, _RIM, (x, 39, z), (s*14, 38, z), (s*9, 33, t*8),
                 (s*9, 32, t*8))
            _run(m, _IRON, (x, 41, z), (s*12, 45, z), (0, 45, z))
            m.box(x, 46, z, 0, 46, z, _BEAM, axis='x')
            for u in (6, 12, 18):
                m.box(s*u, 45, z-t, s*u, 46, z+t, _EDGE)
                m.put(s*u, 45, z+t, _CLIP)
        m.box(4*s, 45, 0, x, 45, 0, _BEAM, axis='x')
        m.box(0, 45, 4*s, 0, 46, 11*s, _BEAM, axis='z')


def _optics(m):
    """东弓上沿齿条升降的观察镜。镜片后缩，透过环心正对树干的分杈。"""
    for z, h, r in _circle(5):
        y = 27+h
        if r >= 4:
            m.box(16, y, z, 18, y, z, _EDGE if r == 4 else _IRON)
            m.put(19, y, z, _RIM if r == 5 else _TAR)
            if not z or not h:
                m.put(20, y, z, _CLIP)
        else:
            m.put(17, y, z, _GLASS if r == 3 else _CLEAR)
            if h-z == 3:
                m.put(18, y, z, _PEARL)
    for t in _SIDES:
        m.box(16, 26, 6*t, 19, 28, 6*t, _ROCK)
        m.put(19, 27, 6*t, _JOINT)
        _run(m, _BEAM, (17, 27, 6*t), (20, 27, 9*t), (20, 27, 13*t))
        m.box(19, 24, 11*t, 19, 30, 11*t, _IRON)
        m.box(19, 24, 11*t, 19, 24, 13*t, _ROCK)
        m.box(19, 30, 11*t, 19, 30, 13*t, _ROCK)
        m.box(18+t, 33, 0, 18+t, 44, 0, _BEAM, axis='y')
    for y in range(34, 44, 2):
        m.box(18, y, 0, 20, y, 0, _IRON)
    m.box(17, 32, -1, 19, 34, 1, _EDGE)
    m.box(18, 33, -1, 18, 33, 1, _CLIP)


def _sample_pair(m):
    """西弓吊轨下的对照样本。一株刚发芽，另一株只剩穿出托盘的红根。"""
    m.box(-18, 35, -11, -16, 35, 11, _ROCK)
    m.box(-17, 34, -11, -17, 34, 11, _BEAM, axis='z')
    for t in _SIDES:
        z = t*5
        _run(m, _BEAM, (-17, 35, 11*t), (-18, 36, 12*t), (-18, 44, 11*t))
        m.box(-18, 33, z-1, -16, 34, z+1, _IRON)
        m.box(-17, 31, z, -17, 33, z, _PIPE, axis='y')
        for u, v, r in _circle(3):
            x, d = u-17, v+z
            m.put(x, 21, d, _EDGE if r == 3 else _IRON)
            m.put(x, 31, d, _IRON if r == 3 else _TILE)
            if r == 3:
                m.box(x, 22, d, x, 30, d, _GLASS if t < 0 else _SMOKE)
                m.put(x, 22, d, _RIM)
                m.put(x, 30, d, _WET)
                if not v or not u:
                    m.box(x, 22, d, x, 30, d, _BEAM, axis='y')
                    m.put(x, 23, d, _CLIP)
            elif r <= 1:
                m.put(x, 22, d, 'moss_block' if t < 0 else _RUST)
        m.put(-17, 30, z, _SEA if t < 0 else _RESIN)
    _run(m, _BARK, (-17, 23, -5), (-17, 25, -5), (-18, 27, -5))
    for dx, dz in _AXES:
        _leaves(m, -18+dx, 27, -5+dz, dx == -1)
        _leaves(m, -17+dx, 25, -5+dz)
    _leaves(m, -18, 28, -5, True)
    _run(m, _VEIN, (-17, 28, 6), (-16, 26, 5), (-17, 23, 5),
         (-17, 20, 4), (-19, 19, 4), (-19, 16, 6))
    m.box(-18, 23, 4, -17, 24, 6, _ROT)
    m.put(-18, 25, 5, _RESIN)
    _drip(m, -17, 20, 6, 4)


def _isolation(m):
    """负压解剖厅底托。四角的红箍代替普通版的黄夹，回气弯管从井两侧绕过。"""
    for s in _SIDES:
        x = 22*s
        m.box(x, 14, -17, x, 14, 17, _BEAM, axis='z')
        m.box(-17, 14, s*22, 17, 14, s*22, _BEAM, axis='x')
        m.box(-12, 13, s*22, 12, 13, s*22, _EDGE)
        _run(m, _PIPE, (x, 11, -17), (x, 11, -9), (x, 8, -6),
             (x, 8, 6), (x, 11, 9), (x, 11, 17))
        for t in _SIDES:
            _run(m, _BEAM, (x, 14, t*17), (s*17, 14, t*22))
            m.box(s*18, 13, t*14, s*18, 14, t*19, _IRON)
            m.box(s*17, 14, t*17, s*17, 14, t*22, _IRON)
            m.box(s*20, 13, t*11, x, 14, t*11, _EDGE)
            for z, y in ((t*5, 8), (t*11, 11)):
                m.box(x, y, z, x, 13, z, _IRON)
                m.put(x+s, y, z, _SCAR)
                m.put(x, y-1, z, _JOINT)
            # 对角两只过滤罐已经降下，另两角只露出挡板和短接头。
            low = 6 if s == t else 10
            for u, v, r in _circle(2):
                a, d = 19*s+u, 17*t+v
                m.put(a, 14, d, _ROCK)
                m.put(a, low, d, _EDGE if r == 2 else _SMOKE)
                if r == 2:
                    m.box(a, low+1, d, a, 13, d, _IRON if not u or not v else _WET)
                    m.put(a, low+1, d, _SCAR)
                    m.put(a, 13, d, _EDGE)
                    if low == 6 and u*v:
                        m.box(a, 8, d, a, 11, d, _SMOKE)
            m.box(19*s, low-1, 16*t, 19*s, 14, 18*t, _BEAM, axis='y')
            m.put(19*s, low-1, 17*t, _SCAR)
            if low == 6:
                _drip(m, 19*s, low-1, 16*t, 4+s)


def build():
    common = Model()
    _crown(common)
    _rain_lips(common)
    # 东侧长病区下方挂着坠床，西侧较高的一组破窗和破管彼此照应。
    for side, floor, roof, start in ((1, 12, 28, -30), (-1, 15, 31, -24)):
        wing = _Wing(common, side)
        _ward(wing, roof, start)
        _settler(wing, floor, roof)
        _evacuation(wing, floor, roof)
        _underside(wing, roof)
    _well(common)
    _bearers(common)
    _nursery(common)
    _extracts(common)

    normal = Model()
    _bell(normal)
    _bonnet(normal)
    _suspension(normal)
    _optics(normal)
    _sample_pair(normal)

    challenge = Model()
    _isolation(challenge)
    return {'always': common, 'normal': normal, 'challenge': challenge}

