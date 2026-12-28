"""六蜡育王宫同层合楼。+Z 沿共用屋脊，z=24 为两端共用的截面。"""

from assemble import Model
from expanse_wax import (
    ACCENT, AMBER, BARK, BASE, BRICK, BUTTER, CLAY, COMB, CUT, GOLD,
    GREEN, HUSK, INK, LIT, MILK, MOULDS, MOSS, PINK, RED, RUST, SIGNS,
    TEAL, VEIL, _hex,
)


SKY = 'light_blue_stained_glass'


# a 是离中轴的距离，d 从两室中缝向旧室量。屋面同时给出外皮与陡坎的包边。
def _calyx(a, d):
    # 六瓣共一个下凹的花心。宽瓣向两侧反卷，四片长瓣伸过旧室的檐口。
    r = _hex(a, d)
    if r <= 3:
        return 15 + (r == 3), (COMB, VEIL, AMBER, GOLD)[r], GREEN
    if a >= 2*d:
        lip = a - 12 + d*d//4
        h = 16 + (a-4)//3 + (d > 1) - 2*max(0, lip)
        if lip >= 0:
            return max(12, h), MILK if not lip else GREEN if lip == 1 else HUSK, GOLD
        vein = d == 0 or d == (a-3)//3
    else:
        gap = abs(a - (d+2)//2)
        h = 15 + (d-2)//2 + (gap == 2) - max(0, gap-2)
        vein = not gap
        if gap >= 3:
            return max(12, h), MILK if gap == 3 else GREEN, HUSK
    return h, BUTTER if vein else PINK if r >= 6 else RUST, PINK


def _mill(a, d):
    # 中间的辊筒嵌在两排锯齿顶之间。竖直采光面朝向机床。
    collar = d in (0, 6)
    if a <= 4:
        h = (19, 19, 18, 17, 15)[a]
        return h + collar, INK if collar else GOLD if a == 0 else RUST, HUSK
    n = (a-5) % 5
    h = 17 - n - (a >= 10) if a < 15 else 13
    return h + collar, INK if collar or not n else RUST if n < 4 else HUSK, AMBER if not collar else GOLD


def _strain(a, d):
    # 两道拱在离中缝四格处交会。上层拱的跨越处由 _skin 分出白、青两股。
    gap = abs(a - abs(d-4))
    h = max(12, 18 + (d in (3, 4, 5)) - gap//2 - gap//4)
    return h, GOLD if gap == 0 else BUTTER if gap <= 2 else VEIL if gap == 3 else HUSK, TEAL


def _brood(a, d):
    # 中央整格与四个偏置的小格共用沉边，格顶有一圈套口。
    r = _hex(a, d)
    cell = _hex(a-10, d-4)
    if r <= 8:
        h = max(15, 20 - r*r//9)
        tile = (MILK, MILK, COMB, BUTTER, GOLD, AMBER, GOLD, RUST, BUTTER)[r]
    else:
        h = 17 - cell*cell//6
        tile = (COMB, MILK, BUTTER, VEIL, GOLD, RUST)[min(5, cell)]
    return max(12, h), tile, BUTTER


def _flight(a, d):
    # 胸背、翼沟、上举的长前翅。翼梢斜掠过接缝，后缘露出一层短翅。
    if a < 5:
        return 18 - a//2, GOLD if not a else MILK if a <= 2 else TEAL, HUSK
    tip = 9 + (d+1)//2
    delta = tip-a
    h = 20 - (delta+1)//2 if delta >= 0 else 20 + delta
    vein = d == 0 or a == 5+d//2
    tile = TEAL if delta in (-1, 0) else BUTTER if vein else SKY if delta in (2, 3) else ACCENT[5]
    return max(14, h), tile, MILK


def _regalia(a, d):
    # 披幔中脊从六齿冕环下穿过。冕齿只在六个折角拔高。
    ring = abs(_hex(a, d)-8)
    if ring <= 1:
        corner = min(abs(a-8)+d, abs(a-4)+8-d)
        h = 17 + max(0, 3-corner) - ring
        return h, BUTTER if not corner else GOLD if not ring else ACCENT[6], RED
    h = 18 - a//2 + (a % 4 == 1)
    return max(12, h), GOLD if a == 0 else ACCENT[6] if a % 4 in (0, 1) else RED, HUSK


_ROOFS = {1: _calyx, 2: _mill, 3: _strain, 4: _brood, 5: _flight, 6: _regalia}

# 旧室高顶有时高过新跨低檐。从中轴读到侧墙的横窗上沿，覆盖各宫所有旧室
# 四向 z=15 一排的檐下空隙。只抬这一扇窗及其斜撑，窗外仍按各自屋面放坡。
_HEADS = {
    1: (17, 17, 18, 19, 18, 18, 18, 19, 18, 17, 17, 18, 17, 16, 16, 14),
    2: (19, 19, 19, 18, 18, 19, 19, 18, 18, 18, 18, 18, 17, 17, 17, 14),
    3: (17, 17, 17, 18, 18, 18, 17, 18, 19, 19, 19, 18, 18, 17, 17, 14),
    4: (18, 17, 17, 16, 17, 16, 16, 16, 17, 17, 18, 17, 16, 15, 15, 13),
    5: (19, 19, 18, 18, 18, 17, 18, 18, 18, 18, 18, 19, 19, 20, 19, 18),
    6: (18, 17, 17, 18, 20, 18, 18, 19, 18, 17, 17, 17, 18, 17, 17, 14),
}


def _window(zone, d, y, top):
    """整扇窗跨过两房分界。窗台、彩玻璃、檐梁都在 x=±15 这一层封实。"""
    if d == 8:
        return CUT if y in (2, 8) else BARK
    if y <= 2:
        return HUSK if y == 1 else RUST
    if y == top-1:
        return BASE[zone]
    if zone == 1:
        w = (1, 2, 3, 3, 3, 2, 2, 1, 0)[min(y-3, 8)]
        t = abs(d-4)
        if y <= 11 and t <= w:
            return GREEN if t == w else PINK if t == w-1 else VEIL
        if y == 9+abs(d-4)//2:
            return MILK
    elif zone == 2:
        # 斜向的排气鳃藏在轮辐之后。
        return (INK, RUST, AMBER, AMBER, HUSK)[(y-d//2) % 5] if d != 7 else INK
    elif zone == 3:
        t = abs(4-(y-2) % 8)
        if d in (t, 7-t):
            return MILK if d == t else TEAL
        return VEIL if (d < t or d > 7-t) else AMBER
    elif zone == 4:
        row = (y-2)//6
        r = _hex((d+4*row+4) % 8-4, y-5-6*row)
        return (MILK, VEIL, AMBER, COMB, GOLD, RUST)[r]
    elif zone == 5:
        t = y-3-(7-d)//2
        if t in (0, 5, 9):
            return TEAL
        if 1 <= t <= 4 or 6 <= t <= 8:
            return SKY if t != 4 else MILK
    else:
        hem = 3+abs(d-4)
        if y == hem:
            return GOLD
        if y > hem:
            return AMBER if d <= 1 else ACCENT[6] if d in (3, 4, 7) else RED
        return VEIL
    return BRICK if y < 5 else GOLD if y < 10 else RUST


def _skin(m, zone):
    roof = _ROOFS[zone]
    heights = {}
    for x in range(-15, 16):
        for z in range(16, 25):
            a, d = abs(x), 24-z
            h, tile, edge = roof(a, d)
            if zone == 3 and d and abs(a-abs(d-4)) <= 2:
                white = x*(d-4) >= 0
                h -= 0 if white else min(2, 4-abs(d-4))
                tile = (GOLD if white else MILK) if a == abs(d-4) else BUTTER if white else TEAL
            if z == 16:
                h = max(h, _HEADS[zone][a])
            elif z <= 18 and a in (6, 12, 14):
                brace = _HEADS[zone][a]-2*(z-16)
                if brace > h:
                    h, tile, edge = brace, GOLD, BASE[zone]
            heights[x, z] = h, tile, edge

    for (x, z), (h, tile, edge) in heights.items():
        a, d = abs(x), 24-z
        if a == 15:
            for y in range(1, h):
                m.put(x, y, z, _window(zone, d, y, h))
        elif z == 16:
            # 接旧顶的横窗从九格高处连续封到檐口。窗下整跨无门梃。
            for y in range(9, h):
                if y == 9 or y == h-1:
                    block = BASE[zone]
                elif y == 10 + (3-abs(a % 6-3)):
                    block = GOLD
                elif a % 6 == 0:
                    block = ACCENT[zone]
                else:
                    block = SKY if zone == 5 else VEIL if a <= 8 else AMBER
                m.put(x, y, z, block)
        else:
            # 高列落到最低相邻列的实际顶面，包括锯顶、反卷瓣唇和纵向台阶。
            forward = (x, z+1) if z < 24 else (-x, 23)
            low = min(heights[p][0] for p in ((x-1, z), (x+1, z), (x, z-1), forward))
            for y in range(low, h):
                m.put(x, y, z, edge)
        m.put(x, h, z, tile)
    # 窗肩从柱靴外侧挑起，横过侧道接到九格高的横窗下沿。
    for s in SIGNS:
        m.box(s*14, 1, 16, s*14, 3, 16, BARK)
        for a in range(10, 15):
            m.put(s*a, 18-a, 16, BASE[zone])
            m.put(s*a, 19-a, 16, GOLD if a in (10, 14) else ACCENT[zone])
    return heights


# 每道脊从房心的同一枚顶扣放样到 z=15，最后一节嵌入新跨横窗。
# 依次为 (z, 横距, 脊高)。除顶扣外只占 |x| < z，四向都开时也不互相改色。
_SPINES = {
    1: ((2, 1, 19), (6, 4, 17), (10, 7, 19), (12, 7, 19), (15, 5, 18)),
    2: ((2, 1, 19), (5, 2, 18), (15, 2, 18)),
    3: ((2, 1, 19), (7, 5, 17), (12, 0, 19), (15, -3, 18)),
    4: ((2, 1, 19), (6, 4, 17), (8, 4, 17), (12, 1, 19), (15, 3, 17)),
    5: ((2, 1, 19), (6, 4, 17), (9, 7, 17), (13, 11, 20), (15, 12, 19)),
    6: ((2, 1, 19), (7, 2, 17), (10, 2, 18), (12, 1, 19), (15, 1, 18)),
}


def _ridge(m, zone):
    m.box(0, 19, 0, 0, 20, 1, GOLD)
    m.put(0, 20, 0, COMB)
    m.box(-1, 18, 2, 1, 19, 2, BUTTER)
    m.put(0, 20, 2, GOLD)
    points = _SPINES[zone]
    for s in SIGNS:
        last = s
        for (z0, a0, h0), (z1, a1, h1) in zip(points, points[1:]):
            for z in range(z0+1, z1+1):
                t = (z-z0)/(z1-z0)
                x = s * round(a0+(a1-a0)*t)
                h = round(h0+(h1-h0)*t)
                cap, trim = GOLD, ACCENT[zone]
                if zone == 1:
                    cap = MILK if z >= 8 else BUTTER
                    trim = PINK if z >= 6 else GREEN
                elif zone == 2:
                    # 两条箍边之间是完整的瓦背，黑箍接进旧辊筒。
                    cap = INK if z in (6, 12) else RUST
                    m.box(s, 18, z, s, 19, z, cap)
                    m.put(0, 19, z, INK if cap == INK else GOLD)
                elif zone == 3:
                    # 白股过桥，青股在下。交点处两股仍各自连续。
                    if s == 1:
                        h -= max(0, 3-abs(12-z))
                        cap, trim = TEAL, MILK
                    else:
                        trim = BUTTER
                elif zone == 4:
                    cap = COMB if z in (6, 7, 8) else BUTTER
                elif zone == 5:
                    cap = TEAL if z < 9 else MILK
                elif zone == 6:
                    if z in (7, 12):
                        m.box(x, h+1, z, x, 20, z, BUTTER)
                    m.box(0, h-1, z, x-s, h-1, z, RED)
                # 一格高差或横移都有整面相咬的竖榫，不能只在棱角处斜接。
                m.box(last, h-1, z, x, h, z, trim)
                m.put(x, h, z, cap)
                if z >= 5 and zone != 3:
                    m.put(x+s, h-1, z, trim)
                if z in (6, 12) and zone != 3:
                    m.box(x, 14, z, x, h-2, z, BASE[zone])
                    m.put(x, 14, z, GOLD)
                last = x


def _paving(zone, x, d):
    a = abs(x)
    if a <= 2 and d >= 4:
        # 接回原室浅色干道。d=5 的导航色带和灯钉留给装配端覆盖。
        return ACCENT[zone] if a == 2 else CUT
    if a == 15:
        return HUSK
    if a >= 12:
        return CUT if a == 12 else BRICK if a == 13 else BASE[zone]
    r = _hex(a, d)
    if zone == 1:
        petal = min(_hex(a-7, d), _hex(a-4, d-6))
        if petal <= 3:
            return (GOLD, PINK, MILK, GREEN)[petal]
        if r <= 3:
            return (GOLD, GOLD, RUST, BUTTER)[r]
    elif zone == 2:
        if a in (5, 8, 11):
            return INK
        if 5 < a < 8:
            return GOLD if d % 3 else HUSK
        return BRICK if a >= 9 else CUT if a < 2 else RUST if a == 2 else CLAY
    elif zone == 3:
        gap = abs(a-abs(d-4)-3)
        if gap <= 1:
            if d in (0, 4):
                return GOLD if not gap else BUTTER
            if not gap:
                return MOULDS[2*(x > 0)+(d < 4)]
            return TEAL if x*(d-4) < 0 else MILK
    elif zone == 4:
        cell = _hex((a+4*((d+3)//6)+4) % 8-4, (d+3) % 6-3)
        return MILK if cell <= 1 else BUTTER if cell == 2 else GOLD if cell == 3 else RUST
    elif zone == 5:
        if a in (4, 9):
            return MILK if d < 6 else TEAL
        if a >= 5:
            return BUTTER if a+d//2 in (8, 9) else BASE[5] if a < 9 else TEAL
        return CUT if not a and d <= 2 else CLAY
    else:
        if r in (4, 8, 9):
            return GOLD if r != 9 else HUSK
        if r < 8:
            return RED if a <= 2 or d <= 1 else ACCENT[6]
    return CLAY if a < 9 else BRICK


def _deck(m, zone):
    for z in range(16, 25):
        d = 24-z
        for x in range(-15, 16):
            m.put(x, 0, z, _paving(zone, x, d))
        # 续接旧室 (±13,13) 的柱靴和 (±5,15) 的腹肋。两股内枝在中缝下合拢。
        for s in SIGNS:
            root = (d+1)//2
            m.box(s*root, -1, z, s*(root+1), -1, z, GOLD)
            if d <= 3:
                m.put(s*root, -2, z, BASE[zone])
            a = 7+d//2
            m.box(s*13, -1, z, s*15, -1, z, HUSK)
            m.put(s*13, -2, z, BRICK)
            m.box(s*a, -1, z, s*(a+1), -1, z, RUST)
            m.put(s*a, -2, z, GOLD)
            if d in (0, 8):
                m.box(s*a, -1, z, s*13, -1, z, BRICK)
                m.put(s*13, -3, z, COMB)
            if d == 3:
                m.put(s*6, 0, z, LIT)
    m.box(-7, -1, 24, 7, -1, 24, HUSK)
    m.box(-3, -2, 24, 3, -2, 24, RUST)
    m.put(0, -3, 24, ACCENT[zone])


def _hang(m, roof, x, y, z, block):
    m.box(x, y, z, x, roof[x, z][0]-1, z, block)


def _pollen(m, roof):
    # 两侧花粉斗一深一浅，传粉盘在另一头换边。花萼从窗台上反卷到花丝外侧。
    for s in SIGNS:
        m.box(s*10, 1, 19, s*11, 1, 22, GREEN)
        for z in (19, 22):
            m.box(s*10, 2, z, s*11, 2, z, PINK)
            m.put(s*11, 3, z, MILK)
        for z in (20, 21):
            m.put(s*10, 2, z, MOSS if s < 0 else GOLD)
            m.box(s*11, 2, z, s*11, 3+(s > 0 and z == 20), z, COMB if s < 0 else GOLD)
        m.box(s*14, 1, 20, s*14, 6, 20, GREEN)
        for a in range(8, 15):
            y = 6+(14-a)*2//3
            width = min(2, a-8, 14-a)
            m.box(s*a, y, 20-width, s*a, y+1, 20+width, PINK if a > 8 else MILK)
            m.put(s*a, y, 20, GREEN if a > 10 else BUTTER)

        # 从两面合看共六支，长花丝只垂到九格。花药下留整条刀路。
        for a, z, y in ((6, 24, 9), (3, 19, 10)):
            _hang(m, roof, s*a, y, z, GOLD)
            m.box(s*(a-1), y, z, s*(a+1), y, z, BUTTER)
            m.put(s*a, y-1, z, LIT if z == 24 else COMB)
    for x in range(-3, 4):
        for d in range(4):
            r = _hex(x, d)
            if r <= 3:
                _hang(m, roof, x, 12+r//2, 24-d, (GOLD, COMB, PINK, MILK)[r])


def _rollers(m, roof):
    # 一整只飞轮跨两半窗，轴从空心轮辐伸出，拐臂带起床面正上方的压头。
    for s in SIGNS:
        for d in range(6):
            for j in range(-5, 6):
                r2 = d*d + j*j
                if 13 <= r2 <= 20:
                    block = RUST
                elif 20 < r2 <= 26 and min(d, abs(j)) <= 1:
                    block = GOLD
                elif r2 < 13 and (not d or not j or abs(j) == d):
                    block = HUSK
                else:
                    continue
                m.put(s*14, 7+j, 24-d, block)
        m.box(s*11, 7, 24, s*14, 7, 24, BARK, axis='x')
        m.box(s*11, 7, 20, s*11, 7, 24, INK)
        m.put(s*10, 7, 24, LIT)
        m.box(s*10, 1, 18, s*11, 1, 22, INK)
        for z in (18, 20, 22):
            m.box(s*10, 1, z, s*11, 1, z, BARK, axis='x')
        m.box(s*10, 2, 19, s*11, 2, 20 if s < 0 else 21, BUTTER)
        m.box(s*11, 5, 20, s*11, 9, 20, GOLD)
        m.box(s*10, 4, 19, s*11, 5, 21, INK)
        _hang(m, roof, s*5, 10, 20, HUSK)
    m.box(-15, 10, 20, 15, 10, 20, BARK, axis='x')
    m.box(-12, 9, 20, 12, 9, 20, INK)
    for x in (-11, -5, 0, 5, 11):
        m.box(x, 9, 19, x, 10, 21, RUST)


def _pedigree(m, roof):
    # 一对亲本并陈：白金一侧低架放扁锭，背后嵌双锭。赤青一侧为切面和分枝。
    for s in SIGNS:
        m.box(s*10, 1, 19, s*11, 1, 22, TEAL)
        m.box(s*11, 2, 19, s*11, 2, 22, HUSK)
        if s < 0:
            m.box(-11, 3, 19, -11, 3, 22, MOULDS[0])
            m.box(-11, 4, 20, -11, 4, 21, MOULDS[0])
            sample = ('.##..', '####.', '.....', '.####', '..##.')
        else:
            m.box(11, 3, 20, 11, 3, 21, MOULDS[3])
            m.box(11, 4, 19, 11, 4, 22, MOULDS[3])
            m.box(11, 5, 20, 11, 5, 21, MOULDS[3])
            sample = ('#...#', '##.##', '..#..', '.###.', '..#..')
        for j, row in enumerate(sample):
            for z, ch in enumerate(row, 18):
                if ch == '#':
                    m.put(s*14, 9-j, z, MOULDS[1 if s < 0 else 2])
        m.box(s*14, 4, 18, s*14, 4, 22, TEAL if s > 0 else BUTTER)
        m.put(s*14, 4, 20, LIT)

        # 屋内悬股在交叉前分出高差，穿过对侧窗楣。下股背后仍能看见上股。
        _hang(m, roof, s*4, 12, 24, GOLD)
        for d in range(1, 9):
            x = s*(4-d)
            y = 12+s*min(2, d, 8-d)
            m.box(x, y, 24-d, x+s, y+1, 24-d, TEAL if s > 0 else BUTTER)
            if d in (2, 6):
                m.box(x, 12, 24-d, x, y, 24-d, GOLD)
    for z in (18, 22, 24):
        a = 4 if z == 24 else 2
        m.box(-a, 12, z, a, 12, z, CUT)


def _nursery(m, roof):
    # 一对半透明卵囊悬在暖床内侧。错开的剖面能从两头看见蜷曲的幼体。
    for s in SIGNS:
        x, z = s*6, 21
        _hang(m, roof, x, 14, z, COMB)
        for k, radius in enumerate((0, 1, 2, 2, 2, 1, 0)):
            for i in range(-radius, radius+1):
                for j in range(-radius, radius+1):
                    r = _hex(i, j)
                    if r == radius or (k == 4 and r == 1 and abs(i) == 1):
                        lip = k in (0, 1, 5, 6)
                        tile = BUTTER if lip else GOLD if j == s or i == 2*s else VEIL
                        m.put(x+i, 8+k, z+j, tile)
            if 2 <= k <= 4:
                m.put(x+s, 8+k, z, MILK)
        m.put(x, 9, z, LIT)
        m.put(x, 13, z, MILK)
        m.put(x, 10, z, MILK)
        m.put(x, 12, z, MILK)

        m.box(s*10, 1, 18, s*11, 1, 22, GOLD)
        m.box(s*11, 2, 18, s*11, 2, 22, COMB)
        for end in (18, 22):
            m.put(s*10, 2, end, BUTTER)
            m.put(s*11, 3, end, BUTTER)
        if s > 0:
            m.box(s*11, 3, 19, s*11, 3, 21, MILK)
            m.put(s*11, 4, 20, VEIL)
        else:
            m.box(s*10, 1, 19, s*10, 1, 21, MILK)
    # 纵向的授浆槽与两条横向抱箍在玻璃穹顶下相交。
    m.box(0, 15, 16, 0, 15, 24, BUTTER)
    m.box(-6, 15, 21, 6, 15, 21, GOLD)
    _hang(m, roof, 0, 15, 24, COMB)


def _airfield(m, roof):
    # 试飞环由两扇翼架托住，下沿八格。环下无立柱，斜向翼膜让出中央视野。
    for s in SIGNS:
        for j in range(-4, 5):
            a = 5-max(0, abs(j)-1)
            m.box(s*a, 12+j, 23, s*(a+1), 12+j, 24, TEAL if j >= 0 else HUSK)
            if abs(j) == 4:
                m.box(0, 12+j, 23, s*a, 12+j, 24, GOLD)
        m.put(s*5, 12, 23, LIT)
        m.box(s*6, 12, 24, s*15, 12, 24, BARK, axis='x')
        for a in range(7, 15):
            z = 24-(a-7)//2
            y = 12+(a-7)//3
            width = min(3, 15-a, a-6)
            m.box(s*a, y, z-width, s*a, y, z, SKY)
            m.box(s*a, y-1, z, s*a, y, z, TEAL)
            m.put(s*a, y, z-width, MILK)
        _hang(m, roof, s*10, 13, 23, MILK)

        # 收拢的导风鳍逐片降到起飞线，外侧仍可沿舷窗绕行。
        for i in range(4):
            y = 5-i if s > 0 else 2+i
            m.box(s*11, 1, 19+i, s*11, y-1, 19+i, TEAL)
            m.put(s*11, y, 19+i, MILK)
        m.box(s*14, 1, 17, s*14, 2, 22, BASE[5])
        m.box(s*14, 2, 18, s*14, 2, 21, BUTTER)


def _court(m, roof):
    # 将冠环投到室内，六个角悬起一整圈金边。红幔顺着悬环卷向两侧。
    for x in range(-6, 7):
        for d in range(7):
            if _hex(x, d) == 6:
                m.box(x, 11, 24-d, x, 12, 24-d, RED)
                m.put(x, 10, 24-d, GOLD)
            elif d in (2, 4, 6) and abs(x) == 7-d//2:
                m.put(x, 11, 24-d, ACCENT[6])
    for s in SIGNS:
        for a, z in ((6, 24), (3, 18)):
            _hang(m, roof, s*a, 12, z, GOLD)
            m.put(s*a, 11, z, ACCENT[6])
            m.put(s*a, 9, z, LIT if z == 24 else BUTTER)
        m.box(s*6, 11, 24, s*15, 11, 24, GOLD)
        for d in range(5):
            a = 10 + d//3
            hem = 5+abs(d-2)
            m.box(s*a, hem, 24-d, s*a, 11, 24-d, ACCENT[6] if d in (1, 2) else RED)
            if d == 3:
                m.box(s*10, hem, 24-d, s*11, 11, 24-d, RED)
            m.put(s*a, hem, 24-d, GOLD)
        m.box(s*10, 11, 20, s*15, 11, 20, BARK, axis='x')
        # 拆下的仪戟靠在盾座后面，两侧戟尖错高，仪仗背后是侍卫的换位道。
        m.box(s*10, 1, 18, s*11, 1, 20, HUSK)
        m.box(s*10, 2, 18, s*10, 3, 20, RED)
        m.box(s*10, 2, 19, s*10, 4, 19, GOLD)
        h = 7+s
        m.box(s*11, 2, 18, s*11, h, 18, BARK)
        m.box(s*11, h-1, 17, s*11, h, 19, GOLD)
        m.put(s*11, h+1, 18, BUTTER)


_SCENES = {1: _pollen, 2: _rollers, 3: _pedigree, 4: _nursery, 5: _airfield, 6: _court}


def build(m: Model, zone: int):
    """只向空模型写入实体，清空旧墙、拼图口和导航地砖由拼装端处理。"""
    scene = _SCENES[zone]
    _deck(m, zone)
    roof = _skin(m, zone)
    _ridge(m, zone)
    scene(m, roof)
