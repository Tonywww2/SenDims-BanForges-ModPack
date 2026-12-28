"""冰封船坞同层合楼。+Z 从原舱室中心指向共用横剖面，Z=24 只画一次。"""

# 与 expanse_dock 的船板、护舷、机座及两色断面同料。只用完整方块封舱。
S = (-1, 1)
STONE, PLATE, DARK = 'polished_andesite', 'smooth_stone', 'polished_deepslate'
BLACK, BOLT, ASH = 'deepslate_tiles', 'chiseled_deepslate', 'gray_concrete'
RED, IRON, RUST = 'red_terracotta', 'red_nether_bricks', 'orange_terracotta'
TEAL, OCHRE, NAVY = 'cyan_terracotta', 'yellow_terracotta', 'blue_terracotta'
PAINT, WHITE, BLUE = 'light_gray_concrete', 'white_concrete', 'light_blue_concrete'
DECK, OAK, PINE = 'spruce_planks', 'dark_oak_planks', 'birch_planks'
BEAM, MAST = 'stripped_mangrove_log', 'stripped_spruce_log'
LENS, GLASS, CRYSTAL = 'light_blue_stained_glass', 'cyan_stained_glass', 'blue_stained_glass'
SNOW, ICE = 'snow_block', 'packed_ice'
SEA, LAMP = 'sea_lantern', 'ochre_froglight'
ACCENT = (None, WHITE, TEAL, RUST, BLUE, RED, OCHRE, OAK, NAVY)


def _plank(zone, a, d):
    """a 离中纵线的距离，d 离合缝的距离。标线、滑道和放样线均与甲板齐平。"""
    if a == 15:
        return BLACK
    if d == 8 and a == 3:
        return ACCENT[zone]
    if a >= 12:
        return DARK if a == 14 else STONE if zone in (3, 4, 6) else DECK
    if zone == 1:
        # 罗经盘的四根长针、短针和分度圈，正对上方吊盘。
        r = a*a + d*d
        if 31 <= r <= 42:
            return OCHRE if a*d else WHITE
        if not min(a, d) and r < 31:
            return NAVY if r else OCHRE
        if a+d <= 4:
            return WHITE if min(a, d) == 1 else TEAL
        if a == d and a <= 4:
            return PINE
        return WHITE if a == 8 else OAK if a in (7, 9) else DECK
    if zone == 2:
        if a in (3, 7):
            return BOLT if d in (2, 6) else TEAL
        if 3 < a < 7:
            return STONE if d%4 == 0 else OAK
        return RED if a == 9 and d <= 4 else OAK if d in (0, 6) else DECK
    if zone == 3:
        if a in (7, 10):
            return RUST if d in (0, 4, 5) else DARK
        if 7 < a < 10:
            return BOLT if d%4 == 0 else ASH
        return DARK if d in (0, 6) else PLATE if a in (2, 3) else STONE
    if zone == 4:
        # 压雪带在两小段冰道之间留出能停刀的干地。
        if abs(a-4-d//3) <= 1:
            return SNOW if d in (0, 7, 8) else ICE
        if a == 9-d//4:
            return BLUE
        return STONE if a <= 2 or a > 9 else SNOW
    if zone == 5:
        if a <= 1:
            return RED if a == 0 else IRON
        if a in (5, 9):
            return BOLT if d in (0, 4, 8) else IRON
        return OAK if d%4 == 0 else RED if a == 3 else DECK
    if zone == 6:
        if a in (7, 9):
            return BOLT if d == 4 else DARK
        if a == 8:
            return PLATE
        if a == 4 or a < 4 and d == 6:
            return OCHRE if (a+d)//2 % 2 else BLACK
        return ASH if a < 4 else STONE
    if zone == 7:
        # 地上按实尺放肋样。纵向墨线夹着三道横向样板。
        w = 6-d*d//11
        if a == w or not a:
            return OAK
        if a < w:
            return RUST if d in (0, 4, 7) else PINE
        return DECK if a != 9 else OAK
    if a == 0:
        return IRON
    if a == 2+d//2:
        return WHITE
    if a in (8, 9):
        return DARK if (d+a//9)%4 < 2 else STONE
    return NAVY if a == 7 else DECK


def _bottom(m, zone):
    # 中桁和两条承台纵梁接回旧船底。横枕两端以肘板托住整个舷墙。
    m.box(-2, -1, 16, 2, -1, 24, RED)
    m.box(-1, -2, 16, 1, -1, 24, IRON)
    m.box(0, -3, 16, 0, -3, 24, BLACK)
    for s in S:
        m.box(s*13, -2, 16, s*13, -1, 24, DARK)
        m.box(s*15, -1, 16, s*15, -1, 24, ICE if zone == 4 else BLACK)
        for z in (16, 20, 24):
            m.box(s*3, -1, z, s*14, -1, z, DARK)
            m.box(s*10, -2, z, s*14, -2, z, STONE)
            m.box(s*12, -3, z, s*13, -3, z, BLACK)
            m.put(s*14, -2, z, BOLT)
    for x in range(-15, 16):
        for z in range(16, 25):
            m.put(x, 0, z, _plank(zone, abs(x), 24-z))


def _siding(zone, y, d):
    """外舷以整块玻璃开窗。水线向两头接原来的黑底、暗红护板。"""
    if zone == 4:
        line = 3 + (d+1)//3
        if y <= 2 and d >= 5:
            return BLACK if y == 1 else IRON
        if y in (line, line+1):
            return CRYSTAL if d == 3 else LENS
        return BLUE if y < line else SNOW if y >= 9 else ICE
    if y <= 2:
        return BLACK if y == 1 else IRON
    if zone == 1:
        if y in (4, 5, 6, 9):
            return GLASS if d not in (0, 7) else TEAL
        return TEAL if y == 7 else WHITE
    if zone == 2:
        r = (d-4)**2 + (y-6)**2
        if r <= 10:
            return LENS if r <= 5 else RED
        return OAK if d == 8 else DECK if y == 3 else TEAL
    if zone == 3:
        if d < 3 and 4 <= y <= 8:
            return GLASS if d < 2 or y == 6 else DARK
        if 4 <= d <= 7 and 4 <= y <= 8:
            return GLASS if y%2 == 0 else BLACK
        return RUST if y == 3 else ASH
    if zone == 5:
        if y == 7:
            return WHITE
        if (d-4)**2 + (y-5)**2 <= 4:
            return LENS if abs(d-4)+abs(y-5) <= 1 else DARK
        return TEAL if y < 7 else OAK if y in (8, 12) else DECK
    if zone == 6:
        if abs(y-3-d) <= 1:
            return OCHRE if y == 3+d else DARK
        return ASH if y in (3, 10) else GLASS
    if zone == 7:
        if d in (0, 4, 8) or y in (4, 9):
            return OAK
        if 5 <= y <= 8:
            return DECK if y == 7 else LENS
        return DECK if y == 3 else PINE
    line = 8-d//3
    if y == line:
        return WHITE
    if line-3 <= y < line and d not in (0, 7, 8):
        return GLASS
    return TEAL if y < line else NAVY


def _flashing(zone, a):
    """旧舱 Z=15 各朝向的最高接板标高。只在接缝上翻玻璃，保留低棚的轮廓。"""
    if zone == 1:
        return 18 if a <= 8 else 17 if a <= 12 else 14 if a <= 14 else 11
    if zone in (2, 3):
        return 19 if abs(a-10) <= 3 else 18 if a < 15 else 17
    if zone == 4:
        return 19 if a <= 11 else 18
    if zone == 5:
        return 19 if a <= 3 else 18 if a <= 12 else 17 if a == 13 else 16
    if zone == 6:
        return 16 if a <= 12 else 12 if a == 13 else 11
    if zone == 7:
        return 18
    return min(18, 30-a)


def _cover(m, zone, panel, ribs, frame):
    """高板下翻至相邻低板表面，坡折和高侧窗都不留斜缝。肋拱在蒙皮内侧。"""
    roof = {(x, z): panel(x, z) for x in range(-15, 16) for z in range(16, 25)}
    glass = LENS if zone in (2, 4, 5, 7) else GLASS
    for (x, z), (top, skin) in roof.items():
        a = abs(x)
        low = min(roof.get(p, (top,))[0] for p in
                  ((x-1, z), (x+1, z), (x, z-1), (x, z+1)))
        if a == 15:
            for y in range(1, top):
                m.put(x, y, z, _siding(zone, y, 24-z))
        elif z == 16:
            # 斜切的旧舱肩有几处降到八格。跨中只压一道窗槛，留通长透光面。
            sill = 8 if a >= 11 else 9
            for y in range(sill, top):
                bar = y == sill or a in (5, 11, 14)
                m.put(x, y, z, frame if bar else glass)
        for y in range(low, top):
            mat = glass if top-low >= 3 and y > low else skin
            m.put(x, y, z, frame if z in ribs else mat)
        m.put(x, top, z, frame if z in ribs else skin)
        if z in ribs and a < 15:
            m.put(x, low-1, z, frame)
        if z == 16:
            # 原舱高过新屋面时封住反向落差。靠肋的两片竖框在棚面上伸出短撑。
            high = _flashing(zone, a)
            for y in range(top+1, high+1):
                m.put(x, y, z, frame if a in (5, 11) else LENS)
            if a in (5, 11) and high >= top+3:
                m.box(x, top, 17, x, top+1, 17, frame)
                m.put(x, top+2, 16, BOLT)
    for s in S:
        for z in ribs:
            h = roof[s*15, z][0]
            m.box(s*14, 1, z, s*14, h-1, z, frame)
            m.box(s*14, h-3, z, s*13, h-2, z, frame)
            m.put(s*13, h-3, z, BOLT)
            m.put(s*14, 2, z, BOLT)


def _lantern(m, trim, crown):
    """引航楼和艇棚的连续采光脊。各向只铺自己一侧的斜接面，中心共用一块顶板。"""
    for z in range(16):
        m.put(0, 18, z, crown)
        for s in S:
            if z:
                m.put(s, 18, z, LENS)
            if z >= 2:
                m.box(2*s, 17, z, 2*s, 18, z, trim)
    for z in (3, 9, 15):
        m.box(-2, 17, z, 2, 17, z, trim)
        for s in S:
            m.box(2*s, 14, z, 2*s, 16, z, trim)
            m.box(2*s, 16, z, 3*s, 16, z, crown)


def _pilot(m):
    # 逐级退台的白色引航楼。两面连续的高侧窗夹着一条顶廊。
    def panel(x, z):
        a = abs(x)
        if a <= 2:
            return 18, (WHITE, LENS, TEAL)[a]
        if a <= 6:
            return 15, TEAL if a == 6 else WHITE
        if a <= 11:
            return 12 + (z >= 21), LENS if a in (8, 9) else WHITE
        return 11, WHITE

    _cover(m, 1, panel, (16, 22), TEAL)
    _lantern(m, TEAL, WHITE)
    # 三道退台各自出一格白檐，檐下蓝玻璃的窗带从外侧也能认出。
    for s in S:
        for a, h in ((3, 18), (7, 15)):
            m.box(a*s, h, 16, a*s, h, 24, WHITE)
        m.box(s*14, 8, 16, s*14, 8, 24, WHITE)
        # 海图案台、扶手和外侧的观测尺。人可从案后绕到另一舷。
        m.box(11*s, 1, 19, 11*s, 1, 22, NAVY)
        m.box(10*s, 2, 19, 11*s, 2, 22, PINE)
        m.box(11*s, 2, 20, 11*s, 2, 21, TEAL)
        m.put(11*s, 3, 19, OCHRE)
        m.put(11*s, 3, 22, LAMP)
        m.box(14*s, 3, 17, 14*s, 3, 21, DECK)
        m.box(14*s, 4, 19, 14*s, 5, 19, DARK)
        m.put(14*s, 6, 19, OCHRE)
        # 吊盘四根拉杆落到环上，中心灯与地上的罗经心重合。
        m.box(3*s, 11, 21, 3*s, 15, 21, DARK)
    for x in range(-4, 5):
        for d in range(5):
            r = x*x+d*d
            if 10 <= r <= 20:
                m.put(x, 11, 24-d, OCHRE)
            elif r < 10 and (not x or not d):
                m.put(x, 11, 24-d, WHITE)
    m.put(0, 10, 24, SEA)
    m.put(0, 11, 24, NAVY)


def _mooring(m):
    # 整跨弧顶，弧腹落在外舷。红艇架从舷侧肘板向内探过艇首。
    def panel(x, z):
        a = abs(x)
        h = 18-a*a//25
        return h, GLASS if a < 2 else OAK if a in (2, 9) else WHITE if a == 3 else TEAL

    _cover(m, 2, panel, (16, 20), OAK)
    _lantern(m, OAK, GLASS)
    for s in S:
        m.box(s*14, 3, 20, s*14, 13, 20, RED)
        m.box(s*10, 13, 20, s*14, 13, 20, RED)
        for i in range(4):
            m.box(s*(14-i), 9+i, 20, s*(14-i), 10+i, 20, IRON)
        for a in (10, 14):
            m.box(s*a, 5, 20, s*a, 12, 20, BLACK)
            m.put(s*a, 12, 20, BOLT)
        m.box(10*s, 4, 20, 14*s, 4, 20, DARK)
        # 两只十三格长的吊艇。龙骨、舷侧和横座在合缝处不断开，艇下留穿行空间。
        for d in range(7):
            z = 24-d
            width = 2 if d <= 3 else 1 if d <= 5 else 0
            m.put(12*s, 5, z, IRON)
            m.box((12-width)*s, 6, z, (12+width)*s, 6, z, TEAL)
            for t in S:
                m.put((12+width*t)*s, 7, z, WHITE)
            if d in (2, 5):
                m.box(11*s, 7, z, 13*s, 7, z, DECK)
            if d == 6:
                m.put(12*s, 8, z, RED)
        m.box(10*s, 1, 19, 11*s, 1, 20, DARK)
        m.box(11*s, 2, 19, 11*s, 2, 20, RED)
        m.box(11*s, 3, 18, 11*s, 3, 21, OAK)
        m.put(14*s, 7, 20, LAMP)


def _stern(m):
    # 双拱的中间是低于轴顶的排水谷。两条机壳封带在转角同高相交。
    def panel(x, z):
        r = abs(abs(x)-10)
        return max(11, 17-r*r//10), LENS if r < 2 else WHITE if r == 3 else STONE

    _cover(m, 3, panel, (16, 19), DARK)
    for s in S:
        m.box(10*s, 17, 0, 10*s, 18, 24, DARK)
        # 交叉处用十字箍，四个方向写入的衔接面同材同高。
        m.box(10*s, 17, 9, 10*s, 17, 11, RUST)
        for z in (0, 5, 10, 15, 19, 24):
            m.box(10*s, 14, z, 10*s, 17, z, RUST)
            m.box(9*s, 17, z, 11*s, 17, z, RUST)
            m.put(10*s, 18, z, BOLT)
        # 对接原舱六格高的长轴。下瓦座和半开的上箍之间露出橙色轴套。
        m.box(s*10, 6, 16, s*10, 6, 24, ASH)
        m.box(s*10, 1, 18, s*11, 2, 21, DARK)
        m.box(s*11, 3, 19, s*11, 7, 20, IRON)
        m.box(s*10, 3, 19, s*10, 5, 20, STONE)
        m.box(s*10, 6, 18, s*10, 6, 21, RUST)
        m.box(s*10, 7, 19, s*10, 7, 20, DARK)
        m.put(s*10, 4, 19, BOLT)
        m.put(s*10, 4, 20, SEA)
        # 靠窗一对反向叶轮。每个半面给出两叶，另一半绕轴转半周。
        m.box(s*11, 6, 24, s*14, 6, 24, STONE)
        m.put(s*10, 6, 24, BOLT)
        for i in range(1, 6):
            off = i//2
            m.box(s*14, 6+s*off, 24-i, s*14, 6+s*(off+1), 24-i, RUST)
            m.box(s*14, 6-s*i, 24-off, s*14, 6-s*i, 23-off, PAINT)
        m.box(s*14, 5, 23, s*14, 7, 24, DARK)
        m.put(s*14, 6, 24, OCHRE)


def _tideway(m):
    # 背风侧被挤高，断层斜穿原冰盖。裂口只用深蓝玻璃，和人造红色切口分开。
    crack = (0, 0, 0, 1, 1, 2, 2, 2, 1, 0, -1, -2, -2, -2, -1, 0,
             1, 1, 2, 2, 1, 0, -1, -1, 0)

    def panel(x, z):
        r = abs(x-crack[z])
        crest = 17 + (z in (16, 17, 18, 22, 23))
        if r <= 2:
            return crest + (r == 2), (CRYSTAL, LENS, SNOW)[r]
        h = max(10, crest-r//2-(r > 8))
        return h, LENS if r == 6 else ICE if r < 11 else SNOW

    _cover(m, 4, panel, (), ICE)
    for z in range(16):
        for i in range(-2, 3):
            x = crack[z]+i
            if abs(x) > z:
                continue
            h = 17 + (z in (4, 5, 6, 12, 13, 15))
            base = 14 if abs(i) == 2 and z in (5, 6, 11, 12, 15) else 16
            m.box(x, base, z, x, h, z, (CRYSTAL, LENS, ICE)[abs(i)])
            if abs(i) == 2:
                m.put(x, h+1, z, SNOW)
    for s in S:
        # 冰舌、透光断面和堆雪错开。两边冰脊在不同位置落地，后面留干燥的巡线道。
        for z in range(16, 24):
            h = 5-abs(z-(19+s))
            if h > 0:
                m.box(s*14, 1, z, s*14, h, z, ICE)
                m.put(s*14, h+1, z, SNOW)
            height = 4-abs(z-(20-s))
            if height > 0:
                m.box(s*11, 1, z, s*11, height, z, ICE)
                m.put(s*11, height+1, z, SNOW)
                if height >= 3:
                    m.box(s*10, 1, z, s*10, height-2, z, BLUE)
                    m.put(s*10, height-1, z, LENS)
        for x, z, drop in ((12, 18+s, 3), (9, 21-s, 4), (6, 22, 2)):
            h = panel(x*s, z)[0]
            m.box(x*s, h-drop, z, x*s, h, z, ICE)
            m.box(x*s, h-1, z, (x+1)*s, h-1, z, ICE)
            m.put(x*s, h-drop, z, LENS)
        m.put(14*s, 2, 19+s, SEA)


def _keel(m):
    # 深红脊背下的船台。屋面从龙骨向两侧降低，在舷缘再向上翻，露出一对纵向天窗。
    def panel(x, z):
        a = abs(x)
        if a <= 2:
            return 19, IRON if a < 2 else TEAL
        h = max(14, 19-(a-1)//2, 16 if a >= 13 else 14)
        return h, LENS if a in (6, 7) else TEAL if a == 14 else DECK

    _cover(m, 5, panel, (16, 24), OAK)
    # 原 _crown 的红木顶线在轴向保持 Y20，转向拼合处用一块无方向的榫座。
    m.box(0, 19, 0, 0, 19, 24, IRON)
    m.put(0, 20, 0, BOLT)
    m.box(0, 20, 1, 0, 20, 24, BEAM, axis='z')
    m.box(-1, 10, 16, 1, 11, 24, IRON)
    for s in S:
        m.box(s, 19, 1, s, 19, 24, IRON)
        m.box(2*s, 19, 2, 2*s, 19, 24, TEAL)
        m.box(2*s, 11, 16, 2*s, 11, 24, BEAM, axis='z')
        m.box(8*s, 11, 16, 8*s, 11, 24, DECK)
        for z in (4, 12, 20):
            m.box(2*s, 16, z, 2*s, 18, z, IRON)
            m.box(s, 15, z, 2*s, 16, z, DARK)
            m.put(2*s, 14, z, BOLT)
        # 原船腹的八格肋距。弯肋从中桁向舷顶抬升，肘板在靠舷处承接弧端。
        for z in (16, 24):
            for i in range(15):
                y = 11+i*i//52
                m.box(i*s, y, z, i*s, y+1, z, BEAM, axis='x')
            m.box(14*s, 12, z, 14*s, 15, z, BLACK)
            m.box(8*s, 11, z, 8*s, 13, z, MAST, axis='y')
            m.put(6*s, 11, z, LAMP)
            m.put(0, 10, z, BOLT)
        # 成对楔墩压住横滚木，背面可以穿行；夹口顶住向外张开的船肋。
        m.box(10*s, 1, 18, 11*s, 1, 22, BLACK)
        m.box(10*s, 2, 18, 11*s, 2, 22, MAST, axis='z')
        m.box(10*s, 3, 19, 11*s, 4, 21, RED)
        for y in range(5, 13):
            a = 10+(y-5)//2
            m.box(a*s, y, 20, (a+1)*s, y, 20, IRON if y%3 else DARK)
        m.box(13*s, 13, 20, 14*s, 15, 20, MAST, axis='y')
        m.put(10*s, 4, 20, BOLT)


def _traveller(m):
    # 低雨棚之上是两条通长的黄黑桁架。低弦托行车，顶弦从原吊车下面穿过。
    def panel(x, z):
        a = abs(x)
        if a in (8, 9, 10):
            return 14, TEAL if a == 9 else STONE
        if a > 10:
            return 11, ASH if a == 15 else LENS
        return 12, ASH if a in (0, 7) else GLASS

    _cover(m, 6, panel, (16, 20), ASH)
    for s in S:
        x = 9*s
        m.box(x, 15, 0, x, 15, 24, DARK)
        m.box(x, 19, 0, x, 19, 24, OCHRE)
        for z in range(25):
            k = abs(z%8-4)
            if not k:
                m.box(x, 16, z, x, 18, z, DARK)
            elif k < 4:
                m.box(x, 15+k, z, x, min(18, 16+k), z, OCHRE)
            if z%4 == 0:
                m.put(x, 14, z, BOLT)
        # 车轮和托座。小车横梁直接坐在两条轨道上，兜带从玻璃棚穿下。
        m.box(s*8, 15, 19, s*10, 16, 21, DARK)
        m.put(s*10, 16, 20, BOLT)
        m.box(s*2, 9, 20, s*2, 15, 20, BLACK)
        m.put(s*2, 10, 20, OCHRE)
        m.box(10*s, 1, 19, 11*s, 2, 21, ASH)
        m.box(10*s, 3, 19, 11*s, 3, 21, OCHRE)
        m.put(10*s, 2, 20, BOLT)
        m.box(14*s, 4, 18, 14*s, 9, 18, OCHRE)
        for i in range(5):
            m.box((14-i)*s, 8+i, 18, (14-i)*s, 9+i, 18, DARK)
    m.box(-8, 16, 20, 8, 16, 20, OCHRE)
    m.box(-3, 15, 19, 3, 15, 21, DARK)
    m.box(-2, 14, 20, 2, 14, 20, OCHRE)
    m.box(-1, 9, 18, 1, 9, 24, IRON)
    m.box(0, 10, 18, 0, 10, 24, RED)
    m.box(-1, 11, 18, 1, 11, 24, IRON)
    m.box(-2, 8, 20, 2, 8, 20, BLACK)
    m.put(0, 8, 20, LAMP)
    # 一端是下挂的司机室，另一端为压重。隔着吊件能看见对面相反的一组。
    m.box(-13, 5, 19, -10, 5, 21, DARK)
    m.box(-13, 6, 19, -10, 7, 21, GLASS)
    m.box(-13, 8, 19, -10, 8, 21, OCHRE)
    m.box(-11, 9, 20, -11, 14, 20, DARK)
    m.put(-10, 6, 20, SEA)
    m.box(10, 9, 19, 12, 11, 21, ASH)
    m.box(10, 10, 19, 12, 10, 21, RED)


def _loft(m):
    # 向外重复两次的锯齿屋面。陡面开高窗，缓坡下架木样。
    def panel(x, z):
        t = (abs(x)+1)%8
        return 11+t, WHITE if t == 7 else TEAL if t == 0 else DECK

    _cover(m, 7, panel, (16, 18, 24), OAK)
    for s in S:
        # 高窗上楣沿原工舱贯通。十字交点只有一根公共立木。
        m.box(6*s, 18, 0, 6*s, 18, 24, WHITE)
        m.box(6*s, 16, 0, 6*s, 17, 15, LENS)
        m.box(6*s, 15, 0, 6*s, 15, 15, OAK)
        for z in (0, 6, 12, 15):
            m.box(6*s, 14, z, 6*s, 17, z, MAST, axis='y')
        for z in (18, 24):
            m.box(s, 10, z, 13*s, 10, z, MAST, axis='x')
            m.box(6*s, 10, z, 6*s, 17, z, MAST, axis='y')
            for i in range(1, 5):
                m.box((6+i)*s, 14-i, z, (6+i)*s, 15-i, z, OAK)
            m.put(6*s, 9, z, LAMP)
        # 沿舷一排分层木样架，避开窗中的透光面。
        for y in (2, 4):
            m.box(14*s, y, 19, 14*s, y, 23, MAST, axis='z')
            m.put(14*s, y-1, 19, OAK)
            m.put(14*s, y-1, 23, OAK)
    m.box(0, 10, 18, 0, 11, 18, OAK)
    m.box(0, 10, 24, 0, 11, 24, OAK)
    # 一边放索挂帆，帆腹鼓向厅中。另一边的车床上还夹着未车圆的木坯。
    m.box(-11, 1, 18, -11, 10, 18, MAST, axis='y')
    m.box(-11, 10, 18, -11, 10, 23, MAST, axis='z')
    for i in range(6):
        x = -10 if 2 <= i <= 4 else -11
        m.box(x, 9-i, 19+i//2, -11, 9-i, 23-i//2, RUST if i == 1 else WHITE)
    m.box(-11, 1, 19, -10, 2, 22, DECK)
    m.box(-10, 2, 20, -10, 2, 21, PINE)
    m.box(10, 1, 17, 11, 1, 23, OAK)
    for z in (17, 23):
        m.box(10, 2, z, 11, 4, z, DARK)
        m.put(10, 3, z, OCHRE)
    m.box(11, 3, 18, 11, 3, 22, MAST, axis='z')
    m.box(10, 2, 19, 11, 3, 20, PINE)


def _prow(m):
    # 抬起两条白舷。两端从室心向外张开，在跨中向内收成破浪的折线。
    def rail(z):
        return 12 if z < 19 else 30-z

    def panel(x, z):
        a = abs(x)
        r = abs(a-rail(z))
        h = max(14-a//5, 17-2*r+(z >= 21))
        if r <= 2:
            return h, (WHITE, TEAL, LENS)[r]
        return h, IRON if not a else NAVY if a > rail(z) else DECK

    _cover(m, 8, panel, (16, 21), TEAL)
    for s in S:
        for z in range(16):
            a = 4*z//5
            b = max(0, 4*(z-1)//5)
            m.box(b*s, 16, z, a*s, 17, z, TEAL)
            m.box(b*s, 18, z, a*s, 18, z, WHITE)
            if z in (0, 6, 12, 15):
                m.box(a*s, 14, z, a*s, 15, z, DARK)
        for z in range(16, 25):
            a = rail(z)
            h = panel(a, z)[0]
            m.box(s*a, h, z, s*rail(z-1), h+1, z, WHITE)
        # 两根挑锚梁横跨锚道，竖锚在合缝处合爪。吊环中间留孔，爪尖回翻。
        m.box(10*s, 12, 23, 14*s, 12, 24, DARK)
        m.box(11*s, 11, 24, 11*s, 12, 24, IRON)
        m.box(11*s, 9, 23, 11*s, 11, 23, DARK)
        m.box(11*s, 2, 24, 11*s, 9, 24, BLACK)
        m.box(11*s, 7, 20, 11*s, 7, 24, OCHRE)
        m.put(10*s, 7, 24, BOLT)
        for d in range(6):
            y = 2+d*d//7
            m.box(11*s, y, 24-d, 11*s, y+1, 24-d, DARK)
        m.box(11*s, 5, 19, 11*s, 6, 20, STONE)
        m.box(10*s, 1, 22, 11*s, 1, 24, NAVY)
        m.put(10*s, 2, 24, BOLT)
        m.box(14*s, 1, 20, 14*s, 10, 20, TEAL)
        m.put(14*s, 6, 20, SEA)


_DISTRICTS = {
    1: _pilot, 2: _mooring, 3: _stern, 4: _tideway,
    5: _keel, 6: _traveller, 7: _loft, 8: _prow,
}


def build(m, zone):
    """向空的 assemble.Model 写入一个同标高半跨。方向、另一半和接口由总装处理。"""
    draw = _DISTRICTS[zone]
    _bottom(m, zone)
    draw(m)
