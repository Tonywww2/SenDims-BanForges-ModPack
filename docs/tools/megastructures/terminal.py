"""望舒空港中央航站楼。南望机坪，北端的月面列车停在高架线上。

地面 Y16，十字通道宽五格，站台与观景环廊共用 Y24。场景不挖岩层，
不指定外围拼图的去向。两版共用 Y13…14 桩基，封存货机出现时只在
坞顶 Y47…49 加开敞的翼肋。
"""

from math import cos, pi, sin

from blocks import Model, span


MOON = 'ad_astra:moon_stone_bricks'
DECK = 'ad_astra:polished_moon_stone'
FLUTE = 'ad_astra:moon_pillar'
JOINT = 'ad_astra:chiseled_moon_stone_bricks'
STONE = 'polished_andesite'
SILVER = 'smooth_stone'
RIB = 'ad_astra:iron_panel'
TILE = 'ad_astra:steel_plating'
DARK = 'ad_astra:moon_deepslate'
BLACK = 'black_concrete'
BAND = 'ad_astra:chiseled_moon_stone_bricks'
TEAL = 'cyan_concrete'
SKIN = 'light_gray_concrete'
WHITE = 'white_concrete'
GLASS = 'gray_stained_glass'
LENS = 'light_blue_stained_glass'
LAMP = 'sea_lantern'
SLAB = 'smooth_stone_slab'
TRIM = 'ad_astra:moon_stone_brick_slab'
SIDES = (-1, 1)
PADS = ((19, -80), (7, -80), (14, -68), (18, -51), (8, -46))


def _front(a):
    """正面弧窗的平面折线，向两翼收回。"""
    return -42 - min(4, a//3) - max(0, a-14)


def _side(z):
    return min(19, 15+(z+70)//4)


def _foundation(m):
    # 两种上部结构共用台帽与地梁。Y15 起由普通版梁格或专房整块底板接手。
    for a, z in ((18, -80), (17, -51), (7, -46)):
        m.box(-a, 14, z, a, 14, z, FLUTE, axis='x')
    for s in SIDES:
        m.box(s*14, 14, -79, s*14, 14, -51, FLUTE, axis='z')
        m.box(s*8, 14, -51, s*8, 14, -47, FLUTE, axis='z')
        for a, z in PADS:
            x = s*a
            m.box(x-1, 14, z-1, x+1, 14, z+1, MOON)
            m.put(x, 14, z, JOINT)
            m.foot(x, 13, z, RIB)


def _paving(m):
    # 翼根台阶、站下广场和十字通路。天井下有一枚偏心月牙及两圈分度缝。
    deck = set()
    for x in span(-24, 24):
        a = abs(x)
        end = -36 - max(0, a-4)//2 - max(0, a-14)
        for z in span(-84+max(0, a-21), end):
            v = abs(z+60)
            if a > max(_side(z)+3, 24-max(0, v-3), 24-max(0, z+76)):
                continue
            deck.add((x, z))
            b = (DECK, STONE, DECK, SKIN)[(x//5 + z//6) % 4]
            if a % 5 == 0 or v % 6 == 0:
                b = MOON
            if a <= 2 or v <= 2:
                b = SILVER if min(a, v) < 2 else TEAL
            if (a == 2 and v in (10, 19)) or (v == 2 and a in (11, 21)):
                b = LAMP
            r = x*x + (z+59)**2
            if r <= 63:
                b = BAND if r <= 37 else DECK
                if r >= 49:
                    b = RIB if x % 3 and (z+59) % 3 else STONE
                if r <= 25:
                    b = WHITE if (x-2)**2 + (z+61)**2 > 19 else TEAL
            m.put(x, 16, z, b)

    for x, z in sorted(deck):
        if any((x+s, z) not in deck or (x, z+s) not in deck for s in SIDES):
            m.put(x, 15, z, MOON)
            if min(abs(x), abs(z+60)) > 2:
                m.put(x, 16, z, RIB)
                # 低矮的台地压边在四个入口断开，轨道下和广场尽端留落地灯。
                if (abs(x), z) in ((7, -84), (20, -84), (23, -64), (7, -37)):
                    m.put(x, 17, z, LAMP)
                    m.put(x, 18, z, TRIM, type='bottom')
                else:
                    m.put(x, 17, z, SLAB, type='bottom')
        elif z in (-80, -73, -68, -60, -51, -46, -42):
            m.put(x, 15, z, FLUTE, axis='x')
        elif abs(x) in (7, 8, 14, 19):
            m.put(x, 15, z, FLUTE, axis='z')
    for s in SIDES:
        for a, z in PADS:
            m.box(s*a-1, 15, z-1, s*a+1, 15, z+1, MOON)


def _rim(a):
    # 壳瓣的三个前缘尖端，与向北收成扇柄的后缘。
    back = (-79 if a <= 13 else
            (-78, -76, -74, -72, -70, -68, -65, -62, -59, -56, -52)[a-14])
    lip = (-36, -36, -36, -37, -37, -37, -38, -38, -39, -40, -42, -43,
           -43, -42, -41, -41, -40, -40, -39, -39, -38, -38, -38, -39, -40)
    return back, lip[a]


def _fold(a, z):
    """横剖面由一片中拱与两片反翘侧壳构成。谷线从站台向机坪张开。"""
    t = (z+80)/44
    valley = 5 + 7*t
    low = 31.5 + 4*t - 2*t*t + 1.2*t**4
    if a <= valley:
        u = a/valley
        height = low + (33 + 8*t + 7*t*t - low)*cos(pi*u/2)
    else:
        u = 1 + (a-valley)/(9+4*t)
        height = low + (2 + 1.5*t + 9*t*t)*sin((u-1)*1.96)
    return height, u


def _eye(x, z):
    return (x/6)**2 + ((z+59)/8)**2


def _skin(m):
    """用相邻标高收实每道折面。半砖收边；破口仅剥掉东翼两根筋之间的板。"""
    surface = {}
    for x in span(-24, 24):
        for z in span(*_rim(abs(x))):
            if _eye(x, z) < 0.64:
                continue
            h, u = _fold(abs(x), z)
            if (1.27 < u < 1.65 and x > 0
                    and -54 + (x % 3) <= z <= -47 - (x % 2)):
                continue
            surface[x, z] = h, u

    soffit = {}
    for (x, z), (h, u) in surface.items():
        a = abs(x)
        back, lip = _rim(a)
        y = int(h)
        near = [int(surface[p][0]) for p in ((x-1, z), (x+1, z), (x, z-1), (x, z+1))
                if p in surface]
        e = _eye(x, z)
        edge = len(near) < 4
        seam = min(abs(u-k) for k in (0.49, 1.26, 1.68)) < 0.052
        valley = abs(u-1) < 0.064
        b = SKIN if u < 0.49 or 1 < u < 1.68 else SILVER
        if seam or a == 0 or z in (-69, -49):
            b = DECK
        if valley:
            b = BAND if z % 6 else TEAL
        if 0.64 <= e < 1.48:
            b = LENS if 0.87 < e < 1.19 else TEAL if e < 0.87 else WHITE
        elif z >= lip-1 or edge:
            b = WHITE
        elif z == back+1 or z == lip-2:
            b = STONE
        elif z in (-74, -73, -45) and not (seam or valley):
            b = GLASS

        base = min([y, *near])
        soffit[x, z] = base
        if base < y:
            m.box(x, base, z, x, y-1, z, SKIN if b == WHITE else b)
        m.put(x, y, z, b)
        if edge or valley or e < 0.87:
            m.put(x, base-1, z, RIB if edge or valley else BAND)
            soffit[x, z] = base-1
        if edge and z >= lip-1:
            m.put(x, base-2, z, SLAB, type='top')
            soffit[x, z] = base-2
        if b not in (GLASS, LENS) and (seam or edge or h-y >= 0.54):
            m.put(x, y+1, z, TRIM if valley else SLAB, type='bottom')
    return soffit


def _strut(m, p, q, block):
    """斜梁在每次变向时留一格搭接，确保没有只碰棱角的受力点。"""
    delta = tuple(b-a for a, b in zip(p, q))
    steps = max(map(abs, delta))
    here = list(p)
    # 端部常嵌入已经成形的弦杆或壳板，保留接收构件的外皮。
    if p not in m.blocks:
        m.put(*p, block)
    for i in range(1, steps+1):
        for axis in (0, 2, 1):
            v = p[axis] + round(delta[axis]*i/steps)
            if v != here[axis]:
                here[axis] = v
                if tuple(here) not in m.blocks:
                    m.put(*here, block)


def _truss(m, soffit, z, nodes):
    """两道横跨大厅的桁架。上弦贴紧折壳，南跨下弦抬起，让出天井与弧窗。"""
    for s in SIDES:
        top, bottom = [], []
        for a in span(0, nodes[-1]):
            x = s*a
            # 东翼失去蒙皮的一段仍保留承力的弦杆。
            roof = int(_fold(a, z)[0])
            hi = min(roof-2, soffit.get((x, z), roof)-1)
            lo = 29
            if z == -51:
                lo += max(0, round(4 - a*a/25), (a-12)//3)
            top.append(hi)
            bottom.append(lo)
            if a:
                m.box(x, min(hi, top[a-1]), z, x, hi, z, RIB)
                m.box(x, lo, z, x, bottom[a-1], z, WHITE)
                if hi < top[a-1]:
                    m.box(x-s, hi, z, x-s, top[a-1], z, RIB)
            else:
                m.put(x, lo, z, WHITE)
                m.put(x, hi, z, RIB)
            if (x, z) in soffit and hi+1 < soffit[x, z]:
                m.put(x, hi+1, z, STONE)

        for i, (a, b) in enumerate(zip(nodes, nodes[1:])):
            left, right = (top, bottom) if i % 2 else (bottom, top)
            _strut(m, (s*a, left[a], z), (s*b, right[b], z), STONE)
        for a in nodes:
            x = s*a
            m.put(x, top[a], z, JOINT)
            m.put(x, bottom[a], z, BAND)
            if a in (0, nodes[-2]):
                m.put(x, bottom[a]-1, z, LAMP)


def _frame(m, soffit):
    _truss(m, soffit, -68, (0, 5, 9, 14, 17))
    _truss(m, soffit, -51, (0, 5, 10, 14, 18, 22))
    for s in SIDES:
        # 从扇柄发散的纵肋，穿过两道横架，在前檐的谷口收束。
        last = None
        for z in span(-78, -44):
            x = s*round(5 + 7*(z+80)/44)
            point = (x, soffit[x, z]-1, z)
            if last is not None:
                _strut(m, last, point, BAND)
            last = point

        for a, z, tip in ((14, -68, 17), (18, -51, 22)):
            x = s*a
            # 槽柱收腰，过环廊后分叉。两根外枝把翼尖的力传回平台下的桩帽。
            m.box(x-1, 17, z-1, x+1, 17, z+1, MOON)
            m.box(x, 18, z-1, x, 25, z+1, STONE)
            m.box(x-s, 18, z, x-s, 23, z, FLUTE, axis='y')
            m.box(x, 18, z, x, 29, z, RIB)
            m.put(x-s, 20, z, TEAL)
            _strut(m, (x, 29, z), (s*(a-4), 32, z), SKIN)
            _strut(m, (x, 25, z), (s*tip, 29 if z == -68 else 32, z), SKIN)
            m.put(x, 25, z, JOINT)
            m.box(x, 22, z-2, x, 23, z+2, BAND)
        _strut(m, (s*18, 26, -51), (s*20, 33, -47), WHITE)
        _strut(m, (s*20, 33, -47), (s*22, 41, -42), WHITE)
        m.box(s*22, 41, -42, s*22, soffit[s*22, -42]-1, -42, STONE)
        _strut(m, (s*20, 33, -47), (s*20, 37, -51), RIB)
        m.put(s*20, 33, -47, JOINT)

    # 断面下可见弦杆、弯折的次肋和两截长短不同的线束。
    _strut(m, (14, 36, -54), (14, 34, -52), RIB)
    _strut(m, (17, 38, -46), (17, 35, -48), STONE)
    for x, y, z, length in ((14, 34, -52, 3), (17, 35, -48, 6)):
        m.box(x, y-length, z, x, y-1, z, 'chain', axis='y')
        m.put(x, y-length-1, z, DARK)


def _oculus(m, soffit):
    """天井的下环独立悬在壳内，内缘与地上月相同心，中央始终见天。"""
    for x in span(-7, 7):
        for z in span(-68, -50):
            r = _eye(x, z)
            if not 0.77 <= r <= 1.29:
                continue
            m.put(x, 30, z, TEAL if r < 1 else BAND)
            if r < 1:
                m.put(x, 29, z, SLAB, type='top')
            else:
                m.put(x, 31, z, TRIM, type='bottom')
    for s in SIDES:
        for t in SIDES:
            for a, b in ((3, 7), (6, 3)):
                x, z = s*a, -59+t*b
                m.put(x, 30, z, JOINT)
                m.box(x, 31, z, x, soffit[x, z]-1, z, 'chain', axis='y')
                m.put(x, 29, z, LAMP if a == 3 else LENS)
            # 悬挂的银色短片错落成两道弧，留出南北方向的眺望视线。
            for a, b, y in ((4, 6, 27), (5, 5, 26), (6, 2, 28)):
                x, z = s*a, -59+t*b
                m.box(x, y+1, z, x, 29, z, 'chain', axis='y')
                m.put(x, y, z, WHITE if a != 5 else LENS)


def _bay(m, soffit, x, z, dx, dz, offset, mullion):
    """窗带在楼板外分缝，竖向遮阳翼置于玻璃外侧。高窗上沿跟随壳面。"""
    jamb = offset == 3
    breach = dz and 13 <= x <= 17
    head = min(soffit.get((x, z), 36), 34 if breach else 44)
    for y in range(17, head):
        if offset < 3 and y < 22:
            continue
        if breach and 25+abs(x-15) <= y:
            continue
        if y == 17:
            b = MOON
        elif y == 24:
            b = WHITE
        elif y == 23:
            b = BAND
        elif y in (22, 29, head-1):
            b = DARK
        elif mullion or jamb:
            b = STONE if y < 24 else SKIN
        elif y >= 30:
            # 上弦下的百叶间隙。两侧外廊可直接望进横架，正中留给月徽。
            if y < head-3 and (dx or offset > 7):
                continue
            b = LENS if y == head-2 else GLASS
        else:
            b = GLASS
        m.put(x, y, z, b)

    u, v = x+dx, z+dz
    if mullion or jamb:
        m.box(u, 17, v, u, 22, v, FLUTE, axis='y')
        m.put(u, 21, v, LAMP if jamb else JOINT)
        if not breach:
            m.box(u, 25, v, u, head-2, v, WHITE)
    m.put(u, 23, v, RIB)
    m.put(u, 24, v, SLAB, type='bottom')
    if not breach and (mullion or jamb):
        m.put(u, 29, v, TEAL)
    elif not breach:
        m.put(u, 29, v, TRIM, type='top')


def _curtain(m, soffit):
    # 每次折转在两片窗的阴角补一根竖梃。破口的窗框只剩腰梁和折角。
    for x in span(-19, 19):
        a = abs(x)
        z = _front(a)
        _bay(m, soffit, x, z, 0, 1, a, a in (6, 9, 12, 15, 18))
        if a and z != _front(a-1):
            m.box(x, 17, z+1, x, 23, z+1, STONE)
            m.put(x, 22, z+1, TEAL)
            if not 13 <= x <= 17:
                m.box(x, 25, z+1, x, 28, z+1, RIB)
    for s in SIDES:
        for z in span(-72, -52):
            x = s*_side(z)
            _bay(m, soffit, x, z, s, 0, abs(z+60), z in (-72, -67, -54))
            if _side(z) != _side(z+1):
                m.box(x+s, 22, z, x+s, 28, z, BAND)
                if abs(z+60) > 2:
                    m.box(x+s, 17, z, x+s, 21, z, STONE)
        # 东西两处侧门的短悬挑。保留贯穿的五宽五高十字通视带。
        for z in span(-64, -56):
            x = _side(z)
            m.box(s*(x+1), 22, z, s*21, 22, z, STONE if z % 4 == 0 else SKIN)
            m.put(s*21, 22, z, LAMP if z in (-63, -57) else BAND)
            m.put(s*22, 22, z, SLAB, type='top')
        for z in (-63, -57):
            _strut(m, (s*21, 23, z), (s*(_side(z)+1), 27, z), WHITE)

    # 旅客正门上方的薄翼与两端吊杆。一侧的风挡被拖出门框。
    for x in span(-8, 8):
        end = -38-abs(x)//3
        m.box(x, 22, _front(abs(x))+1, x, 22, end-1, DECK if x % 4 else STONE)
        m.put(x, 22, end, WHITE)
        m.put(x, 22, end-1, LAMP if abs(x) in (2, 6) else BAND)
        m.put(x, 22, end+1, SLAB, type='top')
        if abs(x) in (4, 7):
            m.box(x, 23, end, x, 28, end, 'chain', axis='y')
            m.box(x, 29, end, x, 29, _front(abs(x)), RIB)
    m.box(-4, 17, -40, -4, 20, -38, GLASS)
    m.box(-4, 21, -41, -4, 21, -38, BAND)
    m.box(4, 17, -41, 4, 18, -40, GLASS)
    m.put(4, 19, -41, TRIM, type='bottom')


def _moon(m, soffit):
    """悬在门楣与挑檐之间的弦月。月缺透出后方深窗，单点星灯另系在檐下。"""
    for x in span(-5, 5):
        for h in span(-5, 5):
            r = x*x+h*h
            cut = (x-2)**2 + (h-2)**2
            if r > 30 or cut <= 19:
                continue
            m.put(x, 36+h, -40, TEAL if r > 23 else WHITE)
            m.put(x, 36+h, -41, LAMP if cut <= 26 else BAND)
    for x, y in ((-2, 41), (4, 33)):
        m.box(x, y, -41, x, soffit[x, -41]-1, -41, 'chain', axis='y')
    m.box(2, 40, -40, 2, soffit[2, -40]-1, -40, 'chain', axis='y')
    m.box(1, 38, -40, 3, 38, -40, LENS)
    m.box(2, 37, -40, 2, 39, -40, LENS)
    m.put(2, 38, -40, LAMP)


def _gallery(m):
    """北站台沿两面侧窗收成环廊，在面向机坪的弧形挑台合拢。"""
    deck = set()
    for z in span(-77, -71):
        w = min(18, 14 + (-71-z))
        deck.update((x, z) for x in span(-w, w))
    for s in SIDES:
        for z in span(-70, -47):
            inner = 10 + (z >= -61) + (z >= -56)
            for a in range(inner, _side(z)):
                if z < _front(a):
                    deck.add((s*a, z))
        for a in span(0, 15):
            front = _front(a)
            deck.update((s*a, z) for z in range(front-5, front))

    for x, z in sorted(deck):
        a = abs(x)
        open_edge = any((x+s, z) not in deck or (x, z+s) not in deck for s in SIDES)
        tread = z == -71 and 7 <= a <= 9
        b = MOON if z in (-72, -75) or a == 13 else DECK
        if z == -76:
            b = TEAL if x % 5 else LAMP
        elif z == -77:
            b = WHITE
        elif tread:
            b = SILVER
        elif open_edge:
            b = BAND
        m.put(x, 24, z, b)
        if open_edge or a in (8, 14) or z in (-74, -68, -60, -51, -46):
            m.put(x, 23, z, STONE if tread else RIB)
        # 临窗留出贴玻璃的视野。沿天井一边用矮玻璃护栏和间隔的灯座。
        window = z >= -70 and (a == _side(z)-1 or z == _front(a)-1)
        if open_edge and z != -77 and not (tread or window):
            post = (a+z) % 5 == 0
            m.put(x, 25, z, SKIN if post else GLASS)
            if post:
                m.put(x, 23, z, LAMP)

    for s in SIDES:
        # 南廊的斜撑向窗外收束，承台承接观景台和背后的前窗。
        x = s*8
        m.box(x, 17, -46, x, 22, -46, FLUTE, axis='y')
        m.put(x, 17, -46, JOINT)
        m.put(x, 20, -46, BAND)
        for d in SIDES:
            _strut(m, (x, 20, -46), (x+3*d, 23, -46), STONE)
        m.box(x, 22, -48, x, 22, -45, RIB)
        _strut(m, (s*14, 20, -68), (s*11, 23, -68), STONE)
        _strut(m, (s*18, 20, -51), (s*14, 23, -51), STONE)
        # 东西门洞上的环廊由侧墙伸出的横梁承托。
        m.box(s*11, 23, -60, s*17, 23, -60, FLUTE, axis='x')
    m.box(-8, 23, -46, 8, 23, -46, FLUTE, axis='x')
    # 破窗处的临时护坎，脱落的面板还搭在下沿。
    for x in span(13, 17):
        m.put(x, 25, _front(x), RIB)
    m.box(14, 26, -46, 15, 26, -46, TRIM, type='bottom')
    m.put(16, 26, -48, SLAB, type='bottom')


def _stairs(m):
    # 两部停摆的扶梯，灰色踏板接至同高站台，梯下露出锯齿形裙板。
    for s in SIDES:
        for k in range(8):
            y, z = 17+k, -63-k
            m.box(s*7, y-1, z, s*9, y-1, z, RIB)
            m.box(s*7, y, z, s*9, y, z, 'polished_andesite_stairs', facing='north')
            for a in (6, 10):
                x = s*a
                m.box(x, y-1, z, x, y, z, SKIN)
                if a == 6 or y+1 < 24:
                    m.put(x, y+1, z, TEAL if k in (0, 7) else GLASS)
                if a == 6 or y+2 < 24:
                    m.put(x, y+2, z, TRIM, type='bottom')
        m.box(s*7, 17, -67, s*9, 19, -67, MOON)
        m.box(s*7, 20, -67, s*9, 20, -67, BAND)
        for a in (6, 10):
            m.put(s*a, 17, -63, LAMP)
            m.put(s*a, 24, -70, LAMP)


def _viaduct(m):
    """轨道与站台共用四座锤头墩。桥下中轴保留五格净高。"""
    for x in span(-24, 24):
        a = abs(x)
        m.box(x, 22, -83, x, 22, -78, RIB if x % 4 else STONE)
        for z in (-82, -79):
            m.put(x, 23, z, FLUTE, axis='x')
        m.put(x, 22, -83, JOINT if x % 6 == 0 else BAND)
        if a > 2:
            m.box(x, 21, -82, x, 21, -79, MOON if x % 4 == 0 else DARK)
        if a <= 18:
            m.put(x, 23, -77, WHITE)
            if x % 4 == 0:
                m.box(x, 23, -76, x, 23, -73, FLUTE, axis='z')
    for s in SIDES:
        for a in (7, 19):
            x = s*a
            m.box(x-1, 17, -81, x+1, 17, -79, MOON)
            m.box(x, 18, -81, x, 20, -79, FLUTE, axis='y')
            m.put(x, 19, -81, BAND)
            for d in SIDES:
                _strut(m, (x, 18, -80), (x+3*d, 21, -80), STONE)
            m.box(x, 21, -83, x, 21, -78, FLUTE, axis='z')
        # 托起候车区与北檐。列车停在两列站柱之外。
        x = s*13
        m.box(x, 17, -74, x, 29, -74, FLUTE, axis='y')
        m.box(x, 29, -74, x, 33, -74, STONE)
        m.put(x, 25, -74, JOINT)
        m.put(x, 28, -74, LAMP)
        for d in SIDES:
            _strut(m, (x, 19, -74), (x+4*d, 23, -74), SKIN)
            _strut(m, (x, 28, -74), (x+3*d, 32, -74), SKIN)
        m.box(x, 23, -77, x, 23, -73, BAND)
        # 两端限位器，东侧多留一段空轨和分离的牵引头。
        for z in (-82, -79):
            m.put(s*24, 23, z, JOINT)
            m.put(s*24, 24, z, RIB)
            m.put(s*24, 25, z, 'red_terracotta')
        m.box(s*24, 24, -81, s*24, 24, -80, STONE)


def _case(m, x, y, z, colour):
    m.put(x, y, z, colour+'_wool')
    m.put(x, y+1, z, TRIM, type='bottom')


def _train(m):
    """向西的两节短编组。前车仍开着门，后车半截用作行李车。"""
    for x in span(-22, 18):
        # 低鼻从挡风玻璃向上过渡到拱背，车间风挡窄一格。
        joint = x in (-2, -1)
        r = 1 if x < -20 or joint else 2
        top = min(28, 25+(x+22)) - int(joint)
        m.box(x, 24, -80-r, x, 24, -80+r, RIB if joint else SKIN)
        m.box(x, top, -80-r+1, x, top, -80+r-1, DARK if joint else WHITE)
        if x <= -19:
            m.box(x, 25, -80-r+1, x, top, -80+r-1, GLASS if x > -22 else WHITE)
            m.put(x, 25, -80, BAND)
        if x == 18:
            m.box(x, 25, -81, x, 27, -79, STONE)
            m.put(x, 26, -80, JOINT)
        for d in SIDES:
            z = -80+d*r
            if joint:
                m.box(x, 25, z, x, top, z, BLACK if x == -2 else RIB)
                continue
            if x < -18:
                m.box(x, 25, z, x, top, z, DARK if x > -22 else LAMP)
                m.put(x, 25, z, WHITE if x > -22 else LAMP)
                if x >= -20:
                    m.put(x, 26, z, GLASS)
                continue
            door = d > 0 and (-11 <= x <= -9 or 3 <= x <= 5 or 13 <= x <= 15)
            frame = x in (-18, -12, -8, -3, 0, 2, 6, 10, 12, 16, 18)
            m.put(x, 28, z, STONE if frame else WHITE)
            if door:
                m.put(x, 24, z, DECK)
                m.put(x, 28, z, LAMP if x in (-10, 4) else BAND)
                continue
            m.put(x, 25, z, TEAL if not frame else WHITE)
            m.put(x, 26, z, WHITE if frame else STONE if x > 10 else GLASS)
            m.put(x, 27, z, SKIN if x > 10 or frame else DARK)
            if x in (-3, 0):
                m.box(x, 25, z-d, x, 27, z-d, BAND)
            if x == 18:
                m.put(x, 26, z, 'red_stained_glass')
        if x in (-16, -15, -6, -5, 1, 2, 8, 9, 16):
            m.box(x, 29, -81, x, 29, -79, TRIM, type='bottom')
        elif -17 <= x <= -4 or 0 <= x <= 17:
            m.put(x, 29, -80, SLAB, type='bottom')

    # 驾驶席与两列不齐的靠窗座。连通处保留一条穿过风挡的走道。
    m.put(-18, 25, -80, 'ad_astra:moon_stone_brick_stairs', facing='east')
    for start, end in ((-16, -14), (-11, -9), (-7, -6), (2, 5), (8, 9)):
        m.box(start, 25, -81, end, 25, -81, 'dark_oak_stairs', facing='north')
    _case(m, -12, 25, -81, 'blue')
    # 转向架、联轴装置和后车敞开的货舱。
    for x in (-16, -6, 2, 15):
        m.box(x-1, 23, -81, x+1, 23, -79, TILE)
        for z in (-82, -78):
            m.box(x-1, 23, z, x+1, 23, z, BLACK)
            m.put(x, 23, z, JOINT)
    m.box(-3, 23, -80, 0, 23, -80, STONE)
    m.box(19, 24, -81, 19, 24, -79, RIB)
    m.put(20, 24, -80, JOINT)
    m.put(19, 25, -80, TRIM, type='bottom')
    m.box(11, 25, -81, 11, 27, -79, BAND)
    m.box(13, 25, -81, 17, 25, -81, BLACK)
    m.box(16, 26, -81, 17, 26, -81, SKIN)
    _case(m, 14, 26, -81, 'brown')
    _case(m, 16, 25, -79, 'cyan')
    for x in (-17, -12, -8, -3, 0, 2, 6, 12, 16, 18):
        m.put(x, 25, -77, BAND if x not in (-12, 6) else LAMP)
    _case(m, 15, 25, -76, 'red')
    _case(m, 16, 25, -75, 'brown')


def _baggage(m):
    # 轨板下开一个卸载口。输送带从桥腹露出，转平后卡在终端的滚轴前。
    for z in span(-79, -65):
        y = max(17, 22-(z+79))
        m.put(4, y, z, DARK if z % 3 == 0 else BLACK)
        for a in (3, 5):
            m.put(a, y, z, TRIM, type='bottom')
        if y > 17:
            m.box(3, y-1, z, 5, y-1, z, STONE)
    for z in (-76, -73, -65):
        m.box(3, 17, z, 5, 17, z, RIB)
        m.put(4, 17, z, BLACK)
    for a in (3, 5):
        m.box(a, 18, -76, a, 20, -76, MOON)
        m.box(a, 17, -66, a, 18, -65, BAND)
        m.put(a, 19, -65, SLAB, type='bottom')
    m.box(3, 21, -76, 5, 21, -76, RIB)
    m.put(4, 21, -76, LAMP)
    m.box(3, 17, -64, 5, 17, -64, STONE)
    m.put(4, 18, -64, TRIM, type='bottom')
    _case(m, 4, 18, -73, 'cyan')
    _case(m, 4, 18, -68, 'brown')
    _case(m, 4, 18, -66, 'blue')
    _case(m, 5, 17, -63, 'red')


def _lounge(m):
    # 站台中段的格梁和卸载口旁的暗廊。中间的通道从桥下可一直看见天井。
    m.box(-13, 22, -74, 13, 22, -74, FLUTE, axis='x')
    for x in (-9, 9):
        m.box(x, 17, -74, x, 21, -74, STONE)
        m.put(x, 18, -74, JOINT)
        for d in SIDES:
            _strut(m, (x, 19, -74), (x+3*d, 22, -74), RIB)
        m.put(x, 22, -73, LAMP)

    # 西侧寄存柜台已经卷起一半。传送带另一头的红箱在这里还剩一只。
    m.box(-5, 17, -74, -4, 17, -68, DECK)
    m.box(-5, 18, -74, -5, 18, -68, BAND)
    m.box(-5, 19, -73, -5, 19, -69, SLAB, type='bottom')
    for z in (-74, -68):
        m.box(-5, 18, z, -5, 22, z, STONE)
        m.put(-5, 20, z, TEAL)
    m.box(-5, 22, -73, -5, 22, -69, WHITE)
    m.box(-5, 21, -73, -5, 21, -71, RIB)
    m.put(-5, 21, -72, LAMP)
    _case(m, -4, 18, -72, 'red')
    _case(m, -4, 18, -70, 'cyan')
    _case(m, -6, 17, -72, 'brown')

    # 间断的排椅朝向南窗。西侧整排，东侧的两张被挪到碎片之外。
    for x, z, n in ((-13, -55, 4), (-13, -52, 2), (-9, -52, 2),
                    (-7, -49, 3), (9, -56, 2), (5, -50, 2)):
        m.box(x, 17, z, x+n-1, 17, z, 'dark_oak_stairs', facing='north')
        m.put(x-1, 17, z, TRIM, type='bottom')
        m.put(x+n, 17, z, SLAB, type='bottom')
    m.put(7, 17, -53, 'dark_oak_stairs', facing='east')
    _case(m, -11, 17, -54, 'blue')
    _case(m, -4, 17, -48, 'cyan')
    # 东侧板件顺着缺口落到雨棚下，露出压在弯框下面的一角座椅。
    m.box(12, 17, -53, 15, 17, -53, STONE)
    m.box(13, 17, -52, 15, 17, -51, SKIN)
    m.box(14, 18, -52, 15, 18, -52, TRIM, type='bottom')
    m.box(15, 17, -50, 16, 17, -49, GLASS)
    m.put(12, 17, -52, 'dark_oak_stairs', facing='west')
    for x, z in ((12, -50), (16, -54), (14, -55), (11, -51), (15, -48)):
        m.put(x, 17, z, SLAB, type='bottom')
    # 西窗仍有完整的遮阳板，另一侧只剩支撑。
    for s in SIDES:
        for a in (10, 15):
            m.box(s*a, 19, -48, s*a, 22, -48, 'chain', axis='y')
            m.put(s*a, 23, -48, JOINT)
            m.put(s*a, 19, -48, LAMP if s < 0 else DARK)
    m.box(-14, 19, -48, -11, 19, -48, TRIM, type='top')


def _dock_crown(m):
    """专房自行提供 Y15…46 的完整坞体。沿坞顶展开低矮的扇肋与月相检修口。"""
    for x in span(-23, 23):
        a = abs(x)
        back, tip = _rim(a)
        for z in span(back-3, min(tip, -37)):
            v = z+60
            r = x*x + v*v
            if r <= 90:
                # 嵌套的舱口、锁圈与偏心月牙呼应普通大厅的铺地和悬环。
                if r >= 46:
                    m.put(x, 47, z, RIB if r > 72 else BAND)
                    if 52 <= r <= 75:
                        m.put(x, 48, z, WHITE if a > 2 and abs(v) > 2 else TEAL)
                    if (a, abs(v)) in ((6, 6), (8, 0), (0, 8)):
                        m.put(x, 48, z, JOINT)
                        m.put(x, 49, z, SLAB, type='bottom')
                elif r <= 30 and (x-2)**2 + (v+2)**2 > 19:
                    m.put(x, 47, z, TEAL)
                    m.put(x, 48, z, WHITE)
                elif (x, v) == (2, -2):
                    m.put(x, 47, z, LAMP)
                    m.put(x, 48, z, LENS)
                continue

            # 四条曲线由北向南张开，半砖折边顺次抬高。专房可独立旋转，
            # 两个方向的天窗投影都只跨透明短节，不用实心装甲盖住采光带。
            t = (z+82)/46
            crests = (0, 3+5*t*t, 7+8*t, 11+11*t)
            d, blade = min((abs(a-c), i) for i, c in enumerate(crests))
            width = (1.5+2*t, 1.25+t, 1.8, 2.25)[blade]
            if d > width:
                continue
            if a in (10, 20) or abs(v) in (10, 20):
                if d < 1.1:
                    m.put(x, 47, z, LENS)
                continue
            if x > 0 and blade == 2 and -54 <= z <= -49:
                # 对应普通版的破壳，抽掉一跨，只剩底下的安装座。
                if d <= 0.6:
                    m.put(x, 47, z, JOINT)
                continue
            m.put(x, 47, z, RIB if d > width-0.7 else STONE)
            if d > width-0.55:
                continue
            if z <= back or z == tip or z == -37:
                m.put(x, 48, z, SLAB, type='bottom')
            elif d < 0.65:
                m.put(x, 48, z, BAND if blade in (1, 2) else WHITE)
                if t > 0.48 or blade == 3:
                    m.put(x, 49, z, SLAB, type='bottom')
            else:
                m.put(x, 48, z, SKIN)

    # 南北两组横向连接件，末端压到坞壁上方。开口保留在天窗位置。
    for z, reach in ((-76, 15), (-45, 23)):
        for x in span(-reach, reach):
            a = abs(x)
            if a in (10, 20):
                m.put(x, 47, z, GLASS)
            elif (x, 47, z) not in m.blocks:
                m.put(x, 47, z, FLUTE, axis='x')
            if a in (reach, 5):
                m.put(x, 47, z, JOINT)
                m.put(x, 48, z, LAMP if a == reach else TEAL)


def build():
    """仅返回外景。装配器叠加 always 和相应变体，专房由 port.arena 单独提供。"""
    always, normal, challenge = Model(), Model(), Model()
    _foundation(always)
    _paving(normal)
    soffit = _skin(normal)
    _curtain(normal, soffit)
    _gallery(normal)
    _stairs(normal)
    _viaduct(normal)
    _frame(normal, soffit)
    _oculus(normal, soffit)
    _moon(normal, soffit)
    _train(normal)
    _baggage(normal)
    _lounge(normal)
    _dock_crown(challenge)
    return {'always': always, 'normal': normal, 'challenge': challenge}
