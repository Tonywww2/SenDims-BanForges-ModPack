"""双环停堆站外站。半跨朝 +Z，d 是离两舱共用轴线 z=24 的距离。"""

from math import atan2, hypot, pi

from expanse_ring import (
    ALLOY, AQUA, ASH, CHAR, CLEAR, COAL, DECK, FIRE, ICE, IRON, LIGHT, MOSS,
    PALE, PIN, PLUM, ROSE, RUST, SEAM, SIGNS, SMOKE, SUN, WELD,
    _LIVERY, _View, _girder, _halo, _impeller, _rim, _saddle,
)


# 取各区原舱 z=15 处四向最高的壳顶，在旧舱檐下压一整圈玻璃。
# 最窄的圆舱到 |x|=11 仍有甲板。收边只占最后四列，不在厅里另立门框。
_LIP = {
    1: (19, 19, 19, 18, 18, 17, 16, 16, 16, 16, 16, 16, 16, 16, 14, 13),
    2: (19, 19, 19, 18, 18, 17, 18, 18, 18, 17, 16, 16, 16, 16, 16, 14),
    3: (18,) * 16,
    4: (19, 19, 19, 19, 18, 18, 16, 16, 16, 17, 18, 17, 16, 16, 15, 13),
    5: (18, 18, 18, 18, 18, 18, 18, 18, 18, 18, 16, 16, 16, 16, 15, 13),
    6: (19, 19, 19, 18, 19, 18, 17, 16, 16, 17, 18, 17, 16, 16, 14, 13),
}


def _pressure_hull(m, zone, roof, window, deck):
    """屋面按相邻四列中最低的一列补立板，折帆、凹槽及圆窗边缘也闭合。"""
    _, skin, band, pane = _LIVERY[zone]
    tiles = {}
    for x in range(-15, 16):
        for z in range(16, 25):
            h, plate = roof(x, 24-z)
            if z == 16:
                h = max(h, _LIP[zone][abs(x)])
            tiles[x, z] = h, plate

    for (x, z), (h, plate) in tiles.items():
        a, d = abs(x), 24-z
        m.put(x, 0, z, IRON if a == 15 else deck(x, d))
        # 从原舱下方的双龙骨接出，透明甲板下留空。
        if a in (2, 15):
            m.put(x, -1, z, CHAR if a == 2 else IRON)
            m.put(x, -2, z, ICE if a == 2 and z % 7 < 2 else IRON if a == 2 else skin)
        if d == 8 or (d == 0 and a >= 10):
            m.put(x, -1, z, WELD)
            if a in (2, 13):
                m.put(x, -2, z, PIN)

        m.put(x, h, z, plate)
        if a == 15:
            for y in range(1, h):
                block = IRON if y in (1, h-1) or d == 8 else window(y, d)
                m.put(x, y, z, block)
        elif d == 8:
            for y in range(1 if a >= 12 else 9, h):
                if y >= 9:
                    # 斜撑落在两肩，中央高窗可透视连续的吊轨。
                    brace = a + y - 20
                    block = (IRON if brace == 1 or y == h-1 else PALE if brace == 0
                             else band if a == 12 and y == 10 else pane if a >= 12 else CLEAR)
                else:
                    block = (IRON if y in (1, 8) else band if y == 2 else
                             WELD if a == 14 else pane)
                m.put(x, y, z, block)
        else:
            low = min(tiles.get(p, (h,))[0] for p in
                      ((x-1, z), (x+1, z), (x, z-1), (x, z+1)))
            for y in range(low, h):
                m.put(x, y, z, IRON if h-y > 1 else skin)


def _half_ring(m, r, y, metal, mark):
    """平放的分度环。两个半环在同一对侧轴承上合拢。"""
    for x, dz in _rim(r):
        if dz <= 0:
            m.put(x, y, 24+dz, metal if x*dz else mark)


def _seat(q, start, paint):
    """悬臂搭在原舱 (13,18,13) 的柱帽侧面，留出正交臂及柱帽自身。"""
    q.box(start, 18, 13, 12, 18, 13, WELD)
    q.box(12, 17, 13, 12, 18, 13, IRON)
    q.put(11, 18, 13, paint)


def _port(m):
    """岁差换乘港。天球仪的两色子午架分开，在候船席上空托住分度盘。"""
    def roof(x, d):
        a, r = abs(x), int(hypot(x, d))
        h = 19 - max(0, (r*r-16)//30)
        return max(12, h), (CLEAR if r < 5 else SUN if r == 5 else
                            IRON if r == 6 or a in (9, 14) else ASH)

    def window(y, d):
        r = int(hypot(y-7, d))
        return (CLEAR if r < 4 else SUN if r == 4 else IRON if r == 5 else
                PALE if y in (2, 11) else SMOKE if d >= 7 else ASH)

    def deck(x, d):
        a, r = abs(x), int(hypot(x, d))
        if a <= 1:
            return DECK
        if a == 3:
            return ROSE if d in (3, 8) else PLUM
        return (IRON if r in (6, 9) else SUN if r == 7 and a%3 else
                PALE if a == 12 else WELD if a == 2 else ALLOY)

    _pressure_hull(m, 1, roof, window, deck)
    for r, y, metal in ((6, 14, SUN), (7, 14, IRON), (7, -2, ASH), (6, -3, SUN)):
        _half_ring(m, r, y, metal, PIN)
    for s in SIGNS:
        q = _View(m, s)
        # 双轨先贴原穹顶，过压边后分向天窗两边。每个转辙点都有一只压靴。
        q.box(3, 19, 0, 3, 19, 17, PALE)
        q.box(3, 20, 0, 3, 20, 17, ICE)
        for z in (0, 3, 10, 16):
            q.box(2, 19, z, 4, 19, z, IRON)
            q.put(3, 20, z, PIN)
        q.box(3, 19, 2, 3, 19, 4, IRON)
        _seat(q, 3, ICE)
        for i in range(4):
            q.box(3+i, 19, 17+i, 4+i, 19, 17+i, ICE)
        q.box(7, 19, 20, 7, 19, 24, ICE)
        q.box(7, 14, 24, 7, 19, 24, WELD)
        q.box(4, 14, 19, 4, 19, 19, WELD)
        q.box(6, -2, 24, 7, -1, 24, IRON)
        q.box(0, -2, 17, 0, -1, 18, IRON)

        # 两道拱脚贴着舷窗起拱，中间留一条从座背绕过的观星道。
        for i in range(10):
            q.box(13-i, 6+i, 20, 14-i, 6+i, 20, FIRE if 2 <= i <= 7 else PALE)
        q.put(7, 13, 20, LIGHT)
        q.box(10, 5, 18, 14, 5, 22, WELD)
        q.box(10, 5, 18, 10, 5, 22, PALE)
        q.put(11, 5, 20, LIGHT)
        for z in (18, 21):
            q.box(10, 1, z, 11, 1, z+1, ASH)
            q.box(11, 2, z, 11, 2, z+1, PLUM)
            q.put(10, 0, z, IRON)
        q.box(10, 1, 20, 11, 2, 20, CHAR)
        q.put(10, 2, 20, SUN)


def _loading(m):
    """白箍装料线。双导轨之间是校准横梁，外侧的瓷套分别停在起拔和脱离位。"""
    pane = _LIVERY[2][3]

    def roof(x, d):
        a = abs(x)
        r = int(hypot(a-11, d-4))
        if r <= 3:
            return (20, 20, 19, 18)[r], (pane, IRON, PALE, ICE)[r]
        h = max(13, 17-abs(a-7))
        return h, (pane if a <= 1 else WELD if a in (2, 5, 9) else PALE)

    def window(y, d):
        if d in (3, 5):
            return ICE if y in (3, 10) else IRON
        if d == 4:
            return WELD if y < 9 else PALE
        return pane if 4 <= y <= 9 else ICE if y == 3 else PALE

    def deck(x, d):
        a = abs(x)
        if a <= 1:
            return DECK
        if a == 7 or (d%2 == 0 and 7-(2 if d%4 == 0 else 1) <= a < 7):
            return WELD
        return (ICE if a == 2 or a == 13 else IRON if a in (3, 9) else ASH)

    _pressure_hull(m, 2, roof, window, deck)
    _girder(m, -8, 8, 20, 11, 3, ICE)
    for s in SIGNS:
        q = _View(m, s)
        q.box(7, 17, 0, 7, 18, 24, PALE)
        q.box(7, 19, 0, 7, 19, 24, ICE)
        for z in (0, 7, 14, 20, 24):
            q.box(6, 17, z, 8, 18, z, IRON)
            q.put(7, 19, z, PIN)
        q.box(7, 17, 6, 7, 18, 8, IRON)
        _seat(q, 8, PALE)
        q.box(7, 12, 20, 7, 17, 20, WELD)
        q.box(7, 14, 20, 11, 14, 20, PALE)
        q.box(7, 18, 20, 10, 18, 20, ASH)
        for x in (4, 6):
            q.box(x, 9, 20, x, 11, 20, ASH)
            q.put(x, 9, 20, ICE if x == 6 else LIGHT)

        # 两级隔热裙和甲板上的受料凹座同轴，未落下的套筒下方可穿行。
        for r, y, metal in ((3, -1, IRON), (2, -2, PALE), (1, -3, AQUA),
                            (2, 0, ICE), (3, 14, IRON), (2, 15, PALE)):
            _halo(q, 11, y, 20, r, metal, PIN)
        q.box(11, -1, 18, 11, -1, 22, WELD)
        q.box(11, -3, 20, 11, 0, 20, PIN)
        q.box(10, 1, 19, 12, 1, 21, WELD)
        q.put(11, 1, 20, COAL)
        for z in (19, 21):
            q.box(10, 2, z, 12, 2, z, PALE)
            q.put(11, 2, z, AQUA)
        low = 3 if s < 0 else 7
        for dx, dz in _rim(2):
            x, z = 11+dx, 20+dz
            q.box(x, 10, z, x, 18, z, PALE if dx*dz else WELD)
            for y in (10, 13, 17):
                q.put(x, y, z, ICE if dx*dz else PIN)
        for dx, dz in _rim(1):
            x, z = 11+dx, 20+dz
            q.box(x, low, z, x, 11, z, ASH if dx*dz else PALE)
            q.put(x, low, z, IRON)
            q.put(x, low+1, z, AQUA)
        q.put(9, 10, 20, LIGHT)


def _sail(m):
    """永夜散热帆。沿供回管逐排展开的翅片，下方是反向折入舱内的遮光板。"""
    pane = _LIVERY[3][3]

    def roof(x, d):
        a = abs(x)
        h = 17 - a//4 - d%4
        return h, (IRON if a in (2, 14, 15) else AQUA if a == 3 else
                   WELD if a in (7, 11) else
                   pane if d%4 == 3 else CHAR if d%4 else COAL)

    def window(y, d):
        pitch = (y+d) % 8
        return (AQUA if y == 2 else PALE if pitch == 1 else IRON if pitch == 0
                else SMOKE if y <= 7 else pane)

    def deck(x, d):
        a = abs(x)
        if a <= 1:
            return DECK
        return (AQUA if a == 2 else PALE if a in (3, 12) else
                CHAR if d%4 == 0 or a in (7, 14) else pane)

    _pressure_hull(m, 3, roof, window, deck)
    for s in SIGNS:
        q = _View(m, s)
        q.box(2, 18, 0, 2, 18, 24, WELD)
        q.box(2, 19, 0, 2, 19, 24, AQUA)
        q.put(2, 19, 0, PIN)
        # 靠近舱心的短翅收在对角线内。四岔合拢时两组翅片不会互斩。
        for z, tip in ((6, 5), (10, 9), (14, 13), (18, 14), (22, 14)):
            q.box(2, 17, z, 3, 18, z, IRON)
            q.put(2, 19, z, PALE)
            for x in range(3, tip+1):
                y = 17+(x-3)//5
                q.box(x, y, z, x, y+1, z, SEAM)
                q.put(x, y, z, AQUA if x < tip else PIN)
                q.put(x, y+1, z, PALE if x == tip else CHAR)
                if z > 15:
                    q.put(x, y+1, z+1, COAL)
        _seat(q, 11, AQUA)
        # 热管的舱内段并入原掠日热管廊。翅根上下贯穿压力壳。
        q.box(2, 10, 16, 2, 11, 24, IRON)
        q.box(2, 10, 16, 2, 10, 24, AQUA)
        for z in (16, 20, 24):
            q.box(2, 11, z, 2, 18, z, WELD)
            q.box(3, -1, z, 14, -1, z, SEAM)
            q.box(3, -2, z, 13, -2, z, PALE)
            q.box(4, -3, z, 7, -3, z, AQUA)
            for x in range(3, 15):
                y = 10-(x-3)//4
                q.box(x, y, z, x, y+1, z, CHAR)
                q.put(x, y, z, AQUA if x%4 else ASH)
        q.put(4, 10, 20, LIGHT)
        # 斜置挡屏和回流管箱之间留横穿口，靠窗两列始终可以绕行。
        for i in range(7):
            x = 10+i//3
            q.box(x, 1+i, 18, x, 1+i, 20, COAL)
            q.box(x, 1+i, 20, 10+(i+1)//3, 1+i, 20, AQUA)
        q.box(10, 1, 18, 11, 1, 20, IRON)
        q.box(10, 1, 23, 12, 2, 23, WELD)
        q.box(10, 2, 23, 12, 2, 23, AQUA)
        q.put(11, 2, 23, LIGHT)


def _amber(m):
    """琥珀备用线。两道回空辊床夹着试压筒壳，过分界后有罐的一侧对调。"""
    pane = _LIVERY[4][3]

    def roof(x, d):
        a = abs(x)
        h = (18, 18, 18, 17, 16, 14, 12, 13, 15, 16, 16, 16, 15, 14, 12, 11)[a]
        return h, (IRON if a in (6, 14) or d in (0, 6) else FIRE if a in (4, 12)
                   else pane if a in (2, 10) else RUST if a < 6 else ALLOY)

    def window(y, d):
        r = hypot(y-6, d)
        return (pane if r < 3 else FIRE if r < 4 else IRON if r < 5 else
                SMOKE if d >= 6 and y >= 4 else ASH)

    def deck(x, d):
        a = abs(x)
        return (DECK if a < 2 else FIRE if a in (2, 8) else IRON if a in (5, 9, 13)
                else RUST if a > 9 and d%2 else ALLOY)

    _pressure_hull(m, 4, roof, window, deck)
    # 试压管沿整列筒壳翻上大脊。中心十字的同层用色一致，可接另外三向。
    m.box(-1, 19, 0, 1, 19, 24, RUST)
    m.box(0, 18, 0, 0, 18, 24, IRON)
    m.box(0, 20, 0, 0, 20, 24, FIRE)
    m.put(0, 20, 0, PIN)
    for z in (7, 14, 18, 24):
        m.box(-2, 18, z, 2, 19, z, IRON)
        m.box(-1, 20, z, 1, 20, z, ASH)
        m.put(0, 20, z, PIN)

    for s in SIGNS:
        q = _View(m, s)
        _seat(q, 1, FIRE)
        # 内弧沿试压管回转；外弧扣在滚床上，谷底是一对连续的深色拉梁。
        q.box(6, 11, 16, 6, 12, 24, CHAR)
        q.box(6, 10, 16, 6, 10, 24, FIRE)
        for z in (18, 24):
            last = 17
            for x, y in enumerate((17, 17, 17, 16, 15, 13, 11, 12, 14, 15, 15, 15, 14, 13, 11)):
                q.box(x, y, z, x, last, z, ASH if x < 6 else WELD)
                last = y
            q.put(6, 10, z, LIGHT)
            q.box(14, 9, z, 14, 11, z, FIRE)
        for x in (9, 13):
            q.box(x, -2, 16, x, -1, 24, IRON)
            q.box(x, -2, 16, x, -2, 24, PALE)
            for z in (18, 22):
                q.put(x, -3, z, FIRE)
                q.box(x, -1, z, 11, -1, z, WELD)

        q.box(10, 1, 18, 12, 1, 22, FIRE)
        for z in (18, 20, 22):
            q.box(10, 1, z, 12, 1, z, ALLOY)
            q.put(10, 1, z, PIN)
        if s > 0:
            # 顶起的鞍座只托住内侧三列，外侧两列可从罐肩下穿过去。
            for z in (19, 21):
                q.box(10, 1, z, 12, 3, z, CHAR)
                q.box(10, 3, z, 11, 4, z, IRON)
                q.put(10, 3, z, FIRE)
            _saddle(q, 12, 6, 18, 22, 2, RUST, FIRE)
            q.put(12, 6, 22, PIN)
        else:
            q.box(11, 1, 22, 12, 3, 22, WELD)
            q.box(11, 3, 22, 12, 3, 22, FIRE)


def _unloading(m):
    """落星卸芯井。两舱共用一副桁车和一张捕获网，空钩停在井口正上方。"""
    pane = _LIVERY[5][3]

    def roof(x, d):
        a, r = abs(x), int(hypot(x, d))
        if a < 9:
            return (18 if r <= 7 else 16), (pane if r < 6 else PLUM if r == 6 else
                                             ROSE if r == 7 else WELD)
        return 16-(a-9)//2, (ASH if a < 11 else SMOKE if a < 14 and d else WELD)

    def window(y, d):
        brace = d+y-10
        return (IRON if brace == 0 else ASH if brace == 1 else
                ROSE if y == 2 else CLEAR if y < 8 else pane)

    def deck(x, d):
        a, r = abs(x), int(hypot(x, d))
        if r in (6, 7):
            return PLUM if r == 6 else ROSE
        if a <= 1:
            return DECK
        if r < 6:
            return IRON if (a-d)%4 < 2 or (a+d)%4 == 0 else SMOKE
        return CHAR if a != 9 else ASH

    _pressure_hull(m, 5, roof, window, deck)
    _half_ring(m, 7, -1, IRON, PIN)
    _half_ring(m, 6, 12, ASH, ROSE)
    _half_ring(m, 7, 12, PLUM, PIN)
    _girder(m, -9, 9, 24, 14, 3, ROSE)
    m.box(-1, 13, 23, 1, 14, 24, WELD)
    m.put(0, 13, 23, ROSE)
    for s in SIGNS:
        q = _View(m, s)
        # 双高轨跨过旧舱，端部为止挡。正交轨在 (±9,±9) 共用腹杆。
        q.box(9, 17, 0, 9, 17, 24, IRON)
        q.box(9, 20, 0, 9, 20, 24, PLUM)
        for z in range(25):
            rise = abs(z%6-3)
            q.box(9, 17+rise, z, 9, min(18+rise, 20), z, ASH)
            if z in (0, 9, 15, 24):
                q.box(9, 17, z, 9, 19, z, WELD)
                q.put(9, 20, z, ROSE)
        _seat(q, 9, ROSE)
        q.box(9, 14, 16, 9, 15, 24, IRON)
        q.box(9, 14, 16, 9, 14, 24, PLUM)
        q.box(8, 14, 23, 10, 15, 24, WELD)
        q.put(9, 14, 23, PIN)
        q.box(7, 12, 24, 7, 14, 24, IRON)
        q.box(5, 12, 19, 5, 18, 19, WELD)
        q.put(5, 12, 19, LIGHT)

        # 双瓣内扣，钩尖下仍然有七格净空。井底的斜拉撑与捕获环搭接。
        q.box(3, 9, 24, 3, 13, 24, WELD)
        q.box(3, 8, 23, 3, 10, 24, PLUM)
        q.box(2, 8, 23, 3, 8, 24, ROSE)
        q.put(3, 10, 23, PIN)
        q.box(5, -1, 19, 13, -1, 19, IRON)
        for i in range(8):
            q.box(6+i, -2, 22-i//2, 7+i, -2, 22-i//2, PLUM)
        q.box(13, -3, 18, 13, -1, 20, WELD)
        q.put(13, -3, 19, ROSE)

        # 靠窗的退料架，一边尚有紫色滤饼，另一边只剩夹板和透光滤网。
        q.box(10, 1, 18, 12, 1, 22, IRON)
        for z in (18, 22):
            q.box(10, 2, z, 12, 4, z, WELD)
            q.put(10, 3, z, LIGHT if z == 18 else PIN)
        q.box(12, 4, 19, 12, 4, 21, ASH)
        for z in (19, 21):
            q.box(10, 2, z, 12, 3, z, pane)
        if s < 0:
            q.box(10, 2, 20, 12, 3, 20, PLUM)
        q.box(10, 1, 18, 10, 1, 22, ROSE)


def _rotor(m):
    """零转速机列。分瓣蜗壳内露出一整级止转叶轮，两端的轴瓦固定在长轴上。"""
    pane = _LIVERY[6][3]

    def roof(x, d):
        # 向前后错开半瓣，转过分界后延续同一旋向。
        a = abs(x)
        crest = abs(abs(x-d//2)-7)
        h = max(13, 18-crest, 17-a)
        glass = (a in (2, 3) and crest >= 4) or (a >= 5 and crest == 3)
        return h, (pane if glass else MOSS if not crest
                   else ASH if crest == 1 else IRON if crest < 3 else WELD)

    def window(y, d):
        pitch = (d+y//2)%6
        return (WELD if y == 7 else MOSS if pitch == 0 else
                IRON if pitch == 1 else SMOKE if pitch == 2 else pane)

    def deck(x, d):
        if abs(x) < 2:
            return DECK
        r = int(hypot(x, d))
        return (SEAM if r in (4, 8) else MOSS if r == 7 else
                ASH if abs(x-d//2) in (3, 9) else WELD)

    _pressure_hull(m, 6, roof, window, deck)
    # 主轴不加整片盖板，弧形抱瓦的脚落在舱顶；旧舱正中留方形对接键。
    m.box(0, 18, 0, 0, 19, 24, IRON)
    m.box(0, 19, 0, 0, 19, 24, MOSS)
    m.put(0, 19, 0, PIN)
    for z in (5, 13, 19, 24):
        m.box(-3, 16, z, 3, 16, z, WELD)
        m.box(-1, 20, z, 1, 20, z, ASH)
        for s in SIGNS:
            q = _View(m, s)
            q.box(2, 17, z, 3, 18, z, CHAR)
            q.box(1, 19, z, 2, 19, z, ASH)
            q.put(3, 17, z, PIN)

    # 八道后掠导叶，每半边卸去一片，仅在轴套上留根。空槽能看见上面的壳窗。
    _half_ring(m, 8, 11, IRON, MOSS)
    _half_ring(m, 8, -1, SEAM, PIN)
    _half_ring(m, 3, -2, ASH, MOSS)
    m.box(-1, 10, 23, 1, 17, 24, IRON)
    m.box(-2, 11, 22, 2, 12, 24, WELD)
    m.put(0, 10, 24, LIGHT)
    for x in range(-7, 8):
        for d in range(8):
            r = hypot(x, d)
            if not 2 <= r < 8:
                continue
            blade, phase = divmod(atan2(d, x) + r/12, pi/4)
            if phase < .36 and (blade != 2 or r < 4):
                m.put(x, 11, 24-d, ASH if phase < .22 else WELD)
                if r > 4 and phase < .18:
                    m.put(x, 10, 24-d, MOSS)

    for s in SIGNS:
        q = _View(m, s)
        _seat(q, 4, MOSS)
        q.box(6, 11, 19, 6, 15, 19, WELD)
        q.box(8, 11, 24, 8, 17, 24, WELD)
        q.box(3, -2, 24, 8, -2, 24, IRON)
        q.box(7, -3, 24, 9, -3, 24, MOSS)
        # 侧面开罩，横向短轴从窗腹伸到锁住的侧轮。轴瓦下仍有内外两条路。
        q.box(10, 1, 19, 12, 2, 21, CHAR)
        q.box(10, 2, 19, 10, 2, 21, MOSS)
        q.box(11, 5, 20, 14, 5, 20, WELD)
        _impeller(q.across(), 20, 5, 11, 3, (0, 1) if s < 0 else (3,))
        for z in (19, 21):
            q.put(11, 3, z, IRON)
        q.box(11, 8, 20, 11, 13, 20, IRON)
        q.box(10, 9, 20, 12, 9, 20, ASH)
        q.put(11, 9, 20, PIN)


_BAYS = {1: _port, 2: _loading, 3: _sail, 4: _amber, 5: _unloading, 6: _rotor}


def build(m, zone):
    """在空 Model 中绘制同区、同标高的一面。拼图口和导航砖由总装接管。"""
    _BAYS[zone](m)
