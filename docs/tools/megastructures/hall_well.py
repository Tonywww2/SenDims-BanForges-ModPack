"""回声晶井同层合楼。沿 +Z 从旧井架伸出，到 z=24 与对面的半跨合榫。"""
from expanse_well import (
    BEAM, BLACK, BLUE, BRICK, COLD, FROST, GLASS, GOLD, LAMP, MOSS,
    PLATE, RED, RIB, RUST, SHALE, SIGNS, STONE, TEAL, TILE, WHITE, WOOD, _STYLE,
)


BOLT = 'chiseled_deepslate'
SILT = 'brown_terracotta'
BAY = range(16, 25)


def _oct(x, z):
    """以两房分界为圆心，取与晶井承盘同形的八边形等距线。"""
    a, b = abs(x), 24 - z
    return max(a, b, (2 * (a + b) + 1) // 3)


def _deck(m, zone):
    """角墩下的双弦穿过整跨。走道两边留出换班道和靠窗检修道。"""
    pier, trim, _, deck, _, _ = _STYLE[zone]
    m.box(-15, -1, 16, 15, -1, 24, BRICK)
    m.box(-15, 0, 16, 15, 0, 24, deck)
    for z in (16, 20, 24):
        m.box(-15, -2, z, 15, -2, z, TILE)
        m.box(-11, -3, z, 11, -3, z, RIB, axis='x')
    for s in SIGNS:
        for x in (11, 13):
            m.box(s*x, -2, 16, s*x, -2, 24, TILE)
            m.box(s*x, -1, 16, s*x, -1, 24, PLATE)
        m.box(s*11, -3, 16, s*11, -3, 24, TILE)
        m.box(s*15, -2, 16, s*15, 0, 24, TILE)
        m.box(s*14, 0, 16, s*14, 0, 24, BLACK)
        m.box(s*10, 0, 16, s*12, 0, 24, TILE)
        m.box(s*9, 0, 16, s*9, 0, 24, trim)
        m.box(s*3, 0, 16, s*3, 0, 24, trim)
        m.box(s*2, 0, 16, s*2, 0, 24, TILE)
        for z in (16, 20, 24):
            m.put(s*13, 0, z, PLATE)
            m.put(s*9, 0, z, BOLT)
        # 装车、编组、初碎三段与旧房的埋轨同轨距，门槛仍归运行时。
        if zone <= 3:
            m.box(s, 0, 16, s, 0, 24, PLATE)
    for z in (16, 20, 24):
        m.put(0, 0, z, pier)
    for s in SIGNS:
        m.put(s*3, 0, 17, LAMP)


def _skin(m, zone, section):
    """实顶按四邻最低檐高向下翻边。先封闭壳体，后面的构件只叠加实块。"""
    pier, trim, pane, _, _, _ = _STYLE[zone]
    roof = {(x, z): section(x, z) for x in range(-15, 16) for z in BAY}
    for (x, z), (h, cap) in roof.items():
        a = abs(x)
        low = min(roof.get(p, (h,))[0] for p in
                  ((x-1, z), (x+1, z), (x, z-1), (x, z+1)))
        if z == 24:
            # 偏心棚的另一面是旋转后的低檐，翻边须同时搭住两侧。
            low = min(low, roof[-x, 23][0])
        if a == 15:
            m.box(x, 1, z, x, h, z, BRICK)
            m.put(x, 2, z, TILE)
            if z > 16:
                m.box(x, 3, z, x, h-2, z, pane)
            m.put(x, h-1, z, trim)
        if z == 16:
            # 原房四向取样中，fan 和 outfalls 有低至八格的实顶。
            sill = 8 if zone == 4 or (zone == 6 and a == 9) else 9
            m.box(x, sill, z, x, h, z, pane if zone in (4, 5) else GLASS)
            m.put(x, 9, z, TILE if a >= 10 else trim)
            if a in (11, 15):
                m.box(x, 9, z, x, h, z, pier)
            m.put(x, h-1, z, TILE)
        elif low < h and a < 15:
            m.box(x, low, z, x, h-1, z, pane)
        m.put(x, h, z, cap)


def _hoist_roof(x, z):
    a = abs(x)
    h = 19 - max(0, a-4)//3 - max(0, a-11)
    if z == 16:
        h = max(h, 16, 20 - max(0, a-4))
    if a in (4, 10, 15) or z in (16, 21):
        return h, RIB
    return h, 'orange_stained_glass' if a <= 2 or a == 8 else BLACK


def _hoist(m):
    """垂日天车井。两道行车梁托住一台横移车，整轮只在两房正中出现一次。"""
    _skin(m, 1, _hoist_roof)
    for s in SIGNS:
        x = s*11
        # 上弦的索鞍和下弦的托轨以原房 ±11 的交点为支座。
        m.box(x, 14, 0, x, 14, 24, TILE)
        m.box(x, 17, 0, x, 17, 24, PLATE)
        for z in range(25):
            d = min(abs(z-t) for t in (0, 6, 11, 17, 24))
            m.box(x, 14+d, z, x, min(17, 15+d), z, RIB)
            if not d:
                m.box(x, 14, z, x, 17, z, RUST)
            m.put(x, 18, z, WHITE if not d else FROST)
        # 索鞍后方的方窗与上弦同高，下槛顺着行车梁进入室内。
        m.box(s*4, 10, 16, s*4, 19, 16, RIB)
        m.box(0, 14, 16, x, 14, 16, RIB, axis='x')
        m.put(s*4, 14, 16, GOLD)
        # 高窗的两副人字撑在跨中相抵。牛腿只到窗上沿，下面能绕过吊斗。
        m.box(s*15, 1, 16, s*15, 13, 17, RIB)
        m.box(s*15, 7, 17, s*15, 7, 24, RUST)
        m.box(s*15, 11, 17, s*15, 11, 24, PLATE)
        for z in range(17, 25):
            k = z-17
            m.box(s*15, 2+k, z, s*15, 3+k, z, RIB)
            m.put(s*15, 2+k, z, GOLD)
        for z in (17, 24):
            for i in range(5):
                m.box(s*(15-i), 6+2*i, z, s*(15-i), 8+2*i, z, RIB)
            m.put(s*14, 8, z, RUST)
            m.put(s*12, 12, z, PLATE)
        m.box(x, 12, 16, x, 13, 24, RIB, axis='z')
        m.box(x, 11, 18, x, 11, 22, PLATE)
        # 一边是提至腰高的矿斗，另一边是悬起的石配重。
        bottom = 1 if s < 0 else 4
        m.box(x-1, bottom, 18, x+1, bottom, 22, PLATE)
        for z in (18, 22):
            m.box(x, bottom+1, z, x, 11, z, BLACK)
            m.box(x-1, bottom+1, z, x+1, bottom+2, z, RUST)
            m.put(x, bottom+2, z, BOLT)
        if s < 0:
            m.box(x-1, 2, 19, x+1, 2, 21, WOOD)
            m.box(x, 3, 19, x, 3, 21, SHALE)
            m.put(x, 4, 20, WHITE)
        else:
            m.box(x-1, 5, 19, x+1, 7, 21, STONE)
            m.box(x-1, 6, 19, x+1, 6, 21, GOLD)
        m.put(s*10, bottom, 20, LAMP)
        m.box(s*10, 13, 21, 0, 13, 21, RIB, axis='x')
        for i in range(5):
            m.box(s*(10-i), 13+i, 21, s*(10-i), 14+i, 21, RUST)
            m.put(s*(10-i), 14+i, 21, GOLD)

    # 横轴穿过轮心。轮缘和对角辐条加厚到相邻像素共面。
    for x in range(-5, 6):
        for dy in range(-5, 6):
            r2 = x*x + dy*dy
            if 17 <= r2 <= 30:
                m.put(x, 13+dy, 24, GOLD if r2 >= 23 else RUST)
            elif r2 < 17 and (not x*dy or (abs(x), abs(dy)) in ((2, 1), (2, 2), (3, 2))):
                m.put(x, 13+dy, 24, PLATE)
    m.box(-1, 12, 23, 1, 14, 24, RUST)
    m.box(0, 13, 21, 0, 13, 24, RIB, axis='z')
    m.put(0, 13, 21, LAMP)
    for x in range(-8, 9):
        for z in BAY:
            if abs(x) > 2 and _oct(x, z) in (6, 7):
                m.put(x, 0, z, RUST if _oct(x, z) == 6 else TILE)


def _rail_roof(x, z):
    # 单坡棚在高侧提起一道排烟窗，到跨中才收回对称的木屋架。
    a = abs(x)
    h = 17 - a//2
    if x < 0 and z < 24:
        h = max(10, h-3)
    if z == 16:
        h = max(15, 17-max(0, a-12))
    if z in (16, 19, 24) or a in (0, 8, 15):
        return h, BEAM
    return h, 'gray_stained_glass' if a in (2, 3, 9) else BLACK


def _rail(m):
    """折辙斜巷。屋脊分岔为斜撑，地上两股到发线在正线两边各让出一列车。"""
    _skin(m, 2, _rail_roof)
    m.box(0, 17, 0, 0, 17, 24, TILE)
    m.box(0, 18, 0, 0, 18, 24, GOLD)
    for z in (0, 5, 11, 16, 19, 24):
        m.put(0, 18, z, PLATE)
        m.box(0, 14, z, 0, 16, z, BEAM)
    for s in SIGNS:
        # 枕木垛和旧车后面各有两格宽的让车道。
        for z in BAY:
            if z % 2 == 0:
                m.box(s*2, 0, z, s*8, 0, z, BEAM, axis='x')
                m.put(0, 0, z, BEAM, axis='x')
            for x in (10, 12):
                m.put(s*x, 0, z, PLATE)
            # 岔轨先分外股，再收内股。过辙叉后恢复一格的轨间空隙。
            for start, end in ((17, 6), (20, 4)):
                if z >= start:
                    u, v = min(end, z-start+1), min(end, z-start+2)
                    m.box(s*u, 0, z, s*v, 0, z, PLATE)
            if z in (17, 21):
                m.put(s*8, 0, z, GOLD)
        for z in range(5, 17):
            u = (z-4)//2
            m.box(s*u, 15, z, s*(u+1), 15, z, BEAM, axis='z')
            if z in (5, 11, 16):
                m.box(0, 15, z, s*(u+1), 15, z, BEAM, axis='x')
                m.put(s*(u+1), 15, z, PLATE)
        # 高位回空线压在木牛腿上，下面的横木架由贴窗的老柱承重。
        for z in (16, 19, 24):
            m.box(s*15, 1, z, s*15, 10, z, BEAM)
            m.box(s*15, 6, z, s*10, 6, z, BEAM, axis='x')
            m.box(s*15, 5, z, s*13, 5, z, BEAM, axis='x')
            m.put(s*15, 2, z, PLATE)
            m.put(s*13, 5, z, GOLD)
            m.put(s*10, 6, z, LAMP if z == 19 else PLATE)
            m.box(s*11, 9, z, 0, 9, z, BEAM, axis='x')
            for u in range(12):
                h = _rail_roof(s*u, z)[0]
                y = min(h, 15-u//2)
                m.box(s*u, y-1, z, s*u, y, z, BEAM)
            m.box(s*11, 7, z, s*11, 10, z, BEAM)
            m.put(s*11, 9, z, GOLD)
        m.box(s*10, 7, 16, s*12, 7, 24, WOOD)
        for x in (10, 12):
            m.box(s*x, 7, 16, s*x, 7, 24, TILE)
        m.box(s*15, 6, 16, s*15, 6, 24, GOLD)
        for z in range(20, 24):
            m.box(s*15, z-18, z, s*15, z-17, z, BEAM)
        for z in (16, 19, 24):
            m.box(0, 10, z, 0, 16, z, BEAM)
            m.put(s*4, 9, z, PLATE)
    # 木斗车，留空车厢。在另一条线上放横竖交叠的备用枕木。
    for x in (10, 12):
        for z in (19, 22):
            m.put(x, 1, z, BOLT)
        m.box(x, 3, 18, x, 3, 23, WOOD)
    m.box(10, 2, 18, 12, 2, 23, PLATE)
    for z in (18, 23):
        m.box(10, 3, z, 12, 3, z, GOLD)
        m.put(11, 1, z, BEAM, axis='z')
    for x in (-12, -10):
        m.box(x, 1, 18, x, 1, 22, BEAM, axis='z')
    for z in (18, 20, 22):
        m.box(-12, 2, z, -10, 2, z, BEAM, axis='x')
    m.box(-12, 3, 19, -11, 3, 22, BEAM, axis='z')
    m.box(-11, 4, 19, -11, 4, 21, GOLD)


def _mill_roof(x, z):
    # 齿背向跨中伏下，陡的一面用四格高的红玻璃封闭。
    h = (19, 14, 13, 13, 18, 17, 16, 15, 14)[z-16]
    a = abs(x)
    if z == 16:
        h -= 2 if a < 4 or a == 15 else 0
    else:
        h -= max(0, a-9)//2
    if z in (16, 20) or a in (5, 12, 15):
        return h, RED if z == 20 else RIB
    return h, 'red_stained_glass' if z == 21 else BLACK


def _mill(m):
    """百齿碎岩场。两条传动轴穿过锯齿顶，凸轮把两排破碎齿压向粗筛。"""
    _skin(m, 3, _mill_roof)
    for s in SIGNS:
        x = s*5
        # 两轴在老房的四个交点共用同形的轴瓦，侧面的配重轮齿隔节交替。
        m.box(x, 16, 0, x, 16, 16, TILE)
        for z in (0, 5, 10, 15):
            m.box(x, 14, z, x, 18, z, SHALE)
            m.box(x-1, 15, z, x+1, 17, z, RED)
            m.put(x, 18, z, WHITE)
            m.put(x, 16, z, BOLT)
            m.put(x+s, 14, z, PLATE)
        for z in (4, 6):
            m.put(x, 16, z, RED)
        # 屋内底轴在天窗前转入压梁，回程辊在跨中连成一体。
        m.box(x, 12, 16, x, 18, 16, RED)
        m.put(x, 16, 16, BOLT)
        m.box(s*8, 10, 16, s*8, 18, 16, SHALE)
        m.box(x, 12, 16, x, 12, 24, RIB, axis='z')
        m.box(x, 12, 20, x, 18, 20, RED)
        m.box(x, 11, 23, x, 13, 24, PLATE)
        m.box(0, 12, 24, s*12, 12, 24, RIB, axis='x')
        m.box(s*4, 11, 24, s*6, 13, 24, SHALE)
        m.put(x, 11, 24, RED)
        for u in (3, 8, 12):
            m.box(s*u, 12, 20, s*u, _mill_roof(s*u, 20)[0], 20, RIB)
        # 两侧落杵相差一格行程，齿下可直接横穿。
        y = 9 if s < 0 else 10
        m.box(s*6, y+2, 20, s*8, 15, 21, RIB)
        m.box(s*4, y, 19, s*10, y+1, 22, RED)
        m.box(s*5, y+1, 19, s*9, y+1, 19, PLATE)
        for u in (4, 6, 8, 10):
            m.box(s*u, y-1, 19, s*u, y-1, 22, WHITE)
        m.put(s*7, y, 19, LAMP)
        # 机脚藏进层岩，白色矿线穿过立面、斜断面和地筛。
        for z in BAY:
            t = z-16
            h = _mill_roof(s*15, z)[0]
            sill = 2 + t//2
            m.box(s*15, 1, z, s*15, sill, z, SHALE)
            m.put(s*15, sill, z, WHITE)
            if z in (16, 19, 20, 24):
                m.box(s*15, sill+1, z, s*15, h, z, RIB)
                m.put(s*15, sill+1, z, RED)
            m.box(s*15, h-1, z, s*15, h, z, RED if z == 20 else STONE)
            for u in range(4, 9):
                m.put(s*u, 0, z, RIB if u % 2 else TILE)
            if z in (18, 23):
                m.box(s*4, 0, z, s*8, 0, z, RED)
        for z in (16, 20, 24):
            for u in range(12, 15):
                m.box(s*u, 19-u, z, s*u, 21-u, z, SHALE)
            m.box(s*12, 9, z, s*12, _mill_roof(12, z)[0], z, RIB)
            m.put(s*12, 9, z, RED)
        for z in range(18, 23):
            t = z-18 if s > 0 else 22-z
            for u in (10, 11, 12):
                h = 1 + (t+u-10)//2
                m.box(s*u, 1, z, s*u, h, z, SHALE)
                m.put(s*u, h, z, STONE if u == 10 else 'granite')
                if t < 4:
                    m.put(s*u, max(1, h-1), z, WHITE)
        m.box(s*12, 1, 20, s*12, 7, 20, RIB)
        m.put(s*12, 3, 20, PLATE)
        m.put(s*12, 6, 20, RED)
    for x in range(-10, 1):
        z = 24 + x//2
        m.put(x, 0, z, PLATE if x == -1 else WHITE)
        if x < -2:
            m.put(x, 0, z+1, STONE)


def _bed_roof(x, z):
    # 尖拱两腰一直落到中央谷沟和外侧矮墙，晶窗之间留两道不透光的背板。
    a = abs(x)
    h = 19 - abs(a-7)
    if z == 16:
        h = max(h, 17 if 4 <= a <= 10 else 16 if a <= 13 else 14)
    if a == 0 or a == 15:
        return h, TEAL
    if z in (16, 18, 24) or a == 7:
        return h, WHITE
    return h, TEAL if a in (2, 12) else FROST


def _prism(m, x, z, root, tip, lean, radius):
    """让棱线随晶轴偏转。只画近侧半瓣，跨中不向另一半写块。"""
    length = abs(root-tip)
    for t in range(length+1):
        y = root+t if tip > root else root-t
        cx = x + round(lean * t / length)
        r = min(radius, length-t)
        for i in range(-r, r+1):
            for j in range(-r, r+1):
                if z+j > 24 or abs(i)+abs(j) > r + r//2:
                    continue
                if not i and not j:
                    b = COLD if radius and t == length-1 else FROST
                elif i*x > 0:
                    b = WHITE
                else:
                    b = BLUE if j == 0 else FROST
                m.put(cx+i, y, z+j, b)


def _nursery(m):
    """雪笋母床。一本分为双脊，采光沟下两列倒生晶与窗边的幼芽相向生长。"""
    _skin(m, 4, _bed_roof)
    m.box(0, 12, 16, 0, 12, 24, TEAL)
    m.box(0, 13, 16, 0, 13, 24, BLUE)
    for s in SIGNS:
        # 在原房中心共根，向外张成两枝。相邻方向只在中心共用同一榫头。
        for z in range(17):
            u = max(0, min(7, z-2))
            y = 15 + min(4, z//2)
            m.box(s*u, y-1, z, s*max(0, u-1), y, z, WHITE)
            m.put(s*u, y, z, BLUE)
            if z >= 10:
                m.put(s*8, 18, z, FROST)
                m.put(s*7, 20, z, WHITE if z in (10, 16) else FROST)
        m.box(s*7, 20, 17, s*7, 20, 24, FROST)
        for u in range(15):
            y = 17 - abs(u-7)
            m.box(s*u, y-1, 16, s*u, y, 16, WHITE)
        for z in (18, 24):
            for u in range(15):
                h = _bed_roof(s*u, z)[0]
                m.box(s*u, h-2, z, s*u, h, z, WHITE)
                if u in (1, 13):
                    m.put(s*u, h-2, z, BLUE)
            m.put(s*7, 20, z, WHITE)
        # 侧窗里两道从窗台起拱的方解石镶边，在窗心并尖。
        for z in BAY:
            d = abs(z-20)
            h = 10-d
            m.box(s*15, h-1, z, s*15, h, z, WHITE)
            if d == 4:
                m.box(s*15, 1, z, s*15, h, z, TEAL)
            m.put(s*15, 2, z, BLUE)
        # 一个偏光床，一个截芽床。两端开口均能绕回床后。
        m.box(s*10, 1, 18, s*12, 1, 22, TEAL)
        for z in (18, 22):
            m.box(s*10, 2, z, s*12, 2, z, WHITE)
        m.box(s*10, 2, 19, s*10, 2, 21, FROST)
        _prism(m, s*11, 20, 2, 7 if s > 0 else 5, 0, 1)
        _prism(m, s*12, 22, 3, 5, 0, 0)
        # 中央两枚斜晶的根部嵌在脊骨里，末端离开行走面九格。
        _prism(m, s*7, 24, 18, 9, -2*s, 2)
        _prism(m, s*8, 21, 17, 13, s, 1)
        for z in BAY:
            for u in range(1, 10):
                d = _oct(u-5, z)
                if d <= 4:
                    b = (WHITE, BLUE, 'diorite', WHITE, TEAL)[d]
                    m.put(s*u, 0, z, b)


def _tone_roof(x, z):
    a = abs(x)
    h = (18, 18, 18, 17, 17, 16, 16, 15, 15, 14, 13, 13, 12, 11, 11, 10)[a]
    if z == 16:
        h = max(16, h+1, 17 if a == 9 else 0)
    if z in (16, 20, 24):
        return h, TEAL
    return h, GLASS if a in (0, 1, 6, 7, 12) else BLACK


def _pipe(m, s, z, height):
    """管口开在密封檐外。黑色内膛下仍有整块实底，窗边四格净高不变。"""
    for dx in (-1, 0, 1):
        for dz in (-1, 0, 1):
            if z+dz > 24:
                continue
            x, v = s*(14+dx), z+dz
            if dx and dz:
                # 管间的外窗一直封到方唇，朝厅的一面保留凹槽。
                if dx > 0:
                    m.box(x, 5, v, x, height-1, v, GLASS)
                m.put(x, height, v, WHITE)
            elif dx or dz:
                m.box(x, 5, v, x, height-1, v, TEAL)
                m.put(x, height-2, v, RIB)
                m.put(x, height, v, WHITE)
            else:
                m.box(x, 5, v, x, height-1, v, BLACK)
    m.put(s*13, 6, z, WHITE)
    m.put(s*13, 7, z, GLASS)
    m.put(s*15, height-1, z, BLUE)


def _listening(m):
    """千弦听矿台。槽肋穹顶汇入外墙石管，旧房中心作一柄沿屋背分开的定音叉。"""
    _skin(m, 5, _tone_roof)
    m.box(0, 15, 0, 0, 16, 4, TEAL)
    m.box(-3, 15, 4, 3, 16, 4, WHITE)
    for s in SIGNS:
        for z in range(4, 25):
            h = 16 + min(3, (z-4)//3)
            m.box(s*3, h-1, z, s*3, h, z, TEAL)
            m.put(s*3, h, z, WHITE if z in (4, 13, 16, 24) else GLASS)
            if z in (8, 13):
                m.box(s*3, 14, z, s*3, h-1, z, TEAL)
                m.put(s*3, 14, z, BLUE)
        m.box(s*3, 12, 16, s*3, 17, 16, TEAL)
        m.box(0, 12, 16, s*3, 12, 16, WHITE)
        # 弦长逐级加大，最中央的高弦在叉柄下合音。
        for z in (16, 20, 24):
            for u in range(14):
                h = _tone_roof(u, z)[0]
                m.box(s*u, h-2, z, s*u, h-1, z, TEAL)
                if z != 16:
                    m.put(s*u, h-2, z, WHITE if u in (3, 8, 12) else TEAL)
        for u in range(10):
            y = 10 + (9-u)//3
            m.box(s*u, y, 20, s*u, y+1, 20, WHITE)
            if u % 2:
                m.box(s*u, y+2, 20, s*u, _tone_roof(u, 20)[0]-2, 20, GLASS)
        m.put(s*9, 10, 20, COLD)
        # 管长隔着中线对答。最高的共鸣管由两半跨各画一半。
        _pipe(m, s, 17, 14 if s < 0 else 17)
        _pipe(m, s, 20, 17 if s < 0 else 14)
        _pipe(m, s, 24, 20)
        m.box(s*15, 1, 16, s*15, 4, 16, TEAL)
        m.box(s*15, 1, 24, s*15, 4, 24, TEAL)
        m.box(s*15, 4, 16, s*15, 4, 24, WHITE)
        m.box(s*10, 1, 19, s*12, 1, 21, TILE)
        m.box(s*11, 2, 19, s*11, 3, 21, TEAL)
        if s < 0:
            m.box(-11, 3, 18, -11, 3, 22, TEAL)
            for z in (18, 22):
                m.box(-11, 4, z, -11, 9, z, WHITE)
                m.put(-11, 8, z, BLUE)
                m.put(-11, 9, z, FROST)
        else:
            for z in range(18, 23):
                y = z-13
                m.box(11, 1, z, 11, y, z, TEAL if z in (18, 22) else GLASS)
                m.box(11, y, z, 11, y+1, z, WHITE)
        m.put(s*10, 1, 20, COLD)
    # 从共鸣管下向内传播的弧线，在两房中间相切。
    for x in range(-9, 10):
        for z in BAY:
            r = round(((10-abs(x))**2 + (24-z)**2)**0.5)
            if r in (3, 6, 9, 10):
                m.put(x, 0, z, WHITE if r in (3, 10) else TEAL)


def _sump_roof(x, z):
    a = abs(x)
    d = _oct(x, z)
    if z == 16:
        # 高位拦砂墙同时收住旧房最高一圈倒阶顶。
        return (20 if a <= 10 else 17), MOSS
    if a > 11:
        return 27-a, TILE if a == 15 else BRICK
    h = 10 + 2*min(3, d//2)
    if d < 6:
        return h, MOSS if d % 2 else SHALE
    return h, 'lime_stained_glass' if a in (7, 8) else BRICK


def _settling(m):
    """归砂沉井。屋顶两道回填干渠在老房相交，内收的倒阶顶本身就是漏斗。"""
    _skin(m, 6, _sump_roof)
    for s in SIGNS:
        # 交叉处去掉内唇，共用一块方形的沉砂池底。四向叠放时块状态相同。
        for z in range(25):
            m.box(s*9, 16, z, s*11, 16, z, TILE)
            m.put(s*10, 16, z, SILT if not 9 <= z <= 11 else SHALE)
            for u in (9, 11):
                x = s*u
                if z != 10:
                    m.put(x, 17, z, MOSS)
                if z in (0, 5, 9, 11, 15, 20, 24):
                    m.box(x, 14, z, x, 15, z, RIB)
                    m.put(x, 16, z, BOLT)
                elif z in (9, 10, 11):
                    m.put(x, 16, z, SHALE)
        # 拦砂墙上的落水口引至两道吊槽，透过绿窗能看见渠底。
        m.box(s*9, 9, 16, s*11, 17, 16, BRICK)
        m.box(s*10, 10, 16, s*10, 16, 16, SILT)
        m.put(s*10, 10, 16, MOSS)
        for u in range(9):
            # 旧房中央的高位拦砂栅向下收成两片斜闸。
            m.box(s*u, 10+u, 16, s*u, 11+u, 16, BRICK)
            m.put(s*u, 11+u, 16, MOSS)
        for z in (16, 20, 24):
            for u in range(11, 16):
                h = 24-u
                m.box(s*u, h-1, z, s*u, h+1, z, BRICK)
                m.put(s*u, h-1, z, MOSS)
            m.box(s*15, 1, z, s*15, 12, z, BRICK)
            m.put(s*15, 5, z, BOLT)
        for z in BAY:
            h = 3 + (24-z)//2
            m.box(s*15, 1, z, s*15, h, z, SHALE)
            m.put(s*15, h, z, MOSS)
            m.put(s*15, 10, z, TILE)
        # 两侧分别留有闸板与标尺。干泥面压在矮堤之间，后方通道可绕过闸机。
        m.box(s*10, 1, 18, s*12, 1, 22, TILE)
        m.box(s*11, 1, 19, s*11, 1, 21, SILT)
        for u in (10, 12):
            m.box(s*u, 2, 18, s*u, 2, 22, MOSS)
        if s > 0:
            m.box(10, 2, 20, 12, 4, 20, SHALE)
            m.box(10, 5, 20, 12, 5, 20, PLATE)
            m.box(11, 6, 20, 11, 13, 20, RIB)
        else:
            m.box(-12, 2, 19, -12, 10, 19, BRICK)
            for y in (3, 5, 7, 9):
                m.put(-12, y, 19, WHITE)
            m.box(-12, 2, 21, -11, 3, 22, SILT)
        m.put(s*10, 2, 18, LAMP)
    # 漏斗内外两层台肩错开一格，喉部是实底。正下方用石材嵌出同心的接砂盘。
    for x in range(-9, 10):
        for z in BAY:
            d = _oct(x, z)
            if d <= 6:
                h = _sump_roof(x, z)[0]
                y = 8 + d
                m.box(x, y, z, x, h, z, BRICK)
                m.put(x, y, z, MOSS if d in (1, 5) else TILE)
                m.put(x, h, z, SILT if d < 2 else MOSS if d % 2 else SHALE)
            if d <= 8:
                b = (BOLT, SILT, SHALE, MOSS, TILE, SHALE, STONE, MOSS, TILE)[d]
                m.put(x, 0, z, b)
    m.put(0, 8, 24, LAMP)


_HALLS = {1: _hoist, 2: _rail, 3: _mill, 4: _nursery, 5: _listening, 6: _settling}


def build(m, zone):
    """绘入空的 assemble.Model。原房只叠加屋架，不开门、不清空、不写拼图。"""
    draw = _HALLS[zone]
    _deck(m, zone)
    draw(m)
