"""潮生院合殿。每次画一边，房心为原点，向 +Z 到两院共用的中缝。"""
from math import hypot

from blocks import BEAM, WOOD
from expanse_tide import (
    ACCENT, CLEAR, CYAN, DARK, FOAM, FRET, GOLD, INK, JADE, LIGHT, MIST,
    MOSS, PALE, PEARL, PINK, RED, RIM, ROD, STEP, TILE, WHITE,
)


_SIDES = (-1, 1)
_BAY = range(16, 25)


def _inlay(zone, x, d):
    """两院合看一幅地画。d 从合缝向旧院数，池色用实心石、釉砖和蓝木。"""
    a = abs(x)
    if a == 15:
        return TILE
    if a >= 12:
        return ROD if a == 14 or d == 8 else WOOD
    if d >= 5 and a <= 2:
        if a == 2:
            return FRET if d in (5, 8) else TILE
        return WOOD if d == 8 else STEP
    if zone == 1:
        # 丹墀上的拜席向两岸展宽，池边三道白浪与量潮尺相对。
        edge = 3 + max(0, 3-d)
        if a <= edge:
            if a == edge:
                return GOLD if d in (0, 3) else PALE
            return FRET if a == d == 0 else RED
        wave = (a + (d-4)**2//5) % 5
        return (WHITE, PALE, RIM, JADE, JADE)[wave]
    if zone == 2:
        # 双栈在系缆石前横向会合，榫头嵌进桥面。
        if d <= 1:
            return FRET if a in (3, 9) and not d else STEP
        if a in (3, 9):
            return GOLD if d == 5 else DARK
        if 3 < a < 9:
            return ROD if d in (3, 7) else WOOD
        return JADE if a == 0 or d % 4 else RIM
    if zone == 3:
        ring = round(hypot(11-a, d-3))
        if ring <= 3:
            return MOSS if ring != 2 else ACCENT[2]
        if ring in (5, 8, 11):
            return ROD if d != 3 else GOLD
        return WOOD if ring < 9 else STEP
    if zone == 4:
        # 两面背靠背的团扇，扇钉在正中。
        if a + d <= 1:
            return GOLD
        if a <= d + 2:
            if a in (0, d//2+1, d+2):
                return DARK
            return WHITE if d < 6 else ACCENT[3]
        return PALE if a == d+3 else RIM
    if zone == 5:
        if not d:
            return GOLD if a in (0, 7) else TILE
        if a*a + d*d > 53:
            return PALE if x > 0 else INK
        eye = x*x + (d-4)**2
        if eye <= 1:
            return GOLD if not eye else INK
        return PALE if x > 0 or eye <= 12 else INK
    if zone == 6:
        r = round(hypot(x, d))
        if r in (3, 7):
            return GOLD if a*d == 0 or a == d else ACCENT[5]
        if r < 3:
            return FRET if not r else TILE
        return RIM if r in (4, 8) else WOOD
    if zone == 7:
        # 暗渠绕过碓座，穿过轮下。浅色水花落在桨尖正下方。
        bank = (10, 10, 9, 7, 5, 4, 4, 5, 6)[d]
        if a == bank:
            return PALE
        if abs(a-bank) <= 2:
            return JADE if a < bank else ACCENT[6]
        return TILE if a > bank else STEP
    r = round(hypot(a, d))
    vein = min(a, d, abs(a-d))
    if r <= 1:
        return GOLD
    if r <= 7 and vein <= min(2, 7-r):
        return PINK if not vein else PALE
    return MOSS if (a-9)**2 + (d-5)**2 <= 6 else JADE


def _deck(m, zone):
    # 与原墩帽的 ±13、±9、±3 地梁对接。下弦从墩头向跨心逐级收分。
    m.box(-15, -1, 16, 15, -1, 24, INK)
    for z in _BAY:
        for x in range(-15, 16):
            m.put(x, 0, z, _inlay(zone, x, 24-z))
    for z in (16, 20, 24):
        m.box(-15, -2, z, 15, -2, z, ROD, axis='x')
    for s in _SIDES:
        # 旧门灯随外墙撤去，改为四枚平嵌的灯钉，照到合缝而不抢导航砖。
        m.put(s*4, 0, 20, LIGHT)
        m.box(15*s, -1, 16, 15*s, -1, 24, ROD, axis='z')
        for i in (3, 9, 13):
            m.box(i*s, -2, 16, i*s, -2, 24, BEAM, axis='z')
        for i in (12, 13, 14):
            m.box(i*s, -3, 16, i*s, -3, 21-abs(i-13)*2, TILE)
        m.box(13*s, -2, 16, 15*s, -2, 18, TILE)


# 旧院 z=15 转过四向的最高瓦面包络，按 |x| 从正中到翼角。
# 横披的上缘可高于它，下缘始终压至 y=9，连铸钟坞最低一层檐也能搭住。
_GABLE = {
    1: (20,19,19,18,18,18,17,17,17,17,17,17,17,17,18,18),
    2: (17,17,17,17,17,17,16,16,17,17,16,16,15,15,14,14),
    3: (18,18,18,18,18,18,18,18,18,18,18,18,18,18,17,17),
    4: (19,19,19,18,17,17,17,16,16,17,17,16,16,15,15,15),
    5: (16,16,16,16,16,16,17,17,17,16,16,16,16,16,16,15),
    6: (15,15,16,17,17,17,17,17,17,17,17,17,17,17,17,17),
    7: (17,17,18,18,19,19,19,19,19,19,19,18,18,17,16,15),
    8: (17,17,17,16,16,17,17,17,17,16,16,15,16,16,15,15),
}


def _canopy(zone, x, d):
    """合殿上盖的净轮廓。檐下的梁、吊架和悬件另画。"""
    a = abs(x)
    if zone == 1:
        # 朱脊歇山：戗脊从长脊两头分向四角，檐口最后两格反翘。
        hip = a + max(0, d-3)
        h = 20 - (hip+1)//2 - (a >= 8) + max(0, a+d-19)
        if not a:
            return 20, RED
        if a in (5, 6) and d <= 3:
            return h, MIST
        return h, RIM if hip == 14 or a == 14 else INK
    if zone == 2:
        # 龙骨似翻舟，顺桥看拱背，横桥看两排明瓦。
        h = 20 - d*d//18 - (a+1)//2
        if not a:
            return h, ACCENT[1]
        return h, CLEAR if a in (3, 4, 10) and d not in (0, 6) else RIM if a == 14 else INK
    if zone == 3:
        # 八角树井从四条叉枝上升起。井框以内也有实心明瓦。
        r = max(a, d, (a+d)*5//7)
        spoke = a == d or not a*d
        if r <= 7:
            return 20 - r//4, BEAM if spoke else CLEAR
        if r == 8:
            return 18, JADE
        return 16 - (r-9)//2, BEAM if spoke else INK
    if zone == 4:
        # 从束骨到扇缘，七折交替起伏。相对的两扇只在外弧相接。
        width = 15-d
        if a > width:
            return 12 + (a+d-16)//3, INK
        fold = round(6*a/width)
        h = 19 - a//3 - d//4 - 2*(fold % 2)
        if not d or a == width:
            return h, PALE
        return h, MIST if fold % 2 else ACCENT[3] if not a else INK
    if zone == 5:
        # 双脊之间下凹成镜槽。中缝以金瓦交接，过缝后黑白易位。
        h = 20 - abs(a-6) - int(a > 12)
        if a <= 2:
            return 14 + a, RIM if not a else MIST
        if a == 6:
            return h, GOLD
        if not d:
            return h, JADE
        return h, PALE if x > 0 else INK
    if zone == 6:
        # 钟亭有两次跳檐，金圈与窗腰夹出透光的暗层。
        r = max(a, d, (a+d)*5//7)
        if r <= 4:
            return 20 - r//3, GOLD if r in (0, 4) else INK
        if r <= 9:
            return 17 - (r-5)//2, RIM if r == 9 else INK
        return 13 - (r-10)//3, GOLD if r == 10 else INK
    if zone == 7:
        # 卷棚上脊兼作明槽。两道天光落在轮架内侧。
        if a <= 1:
            return 19, FOAM if not a else CYAN
        if a == 2:
            return 20, JADE
        return 19 - a*a//29, CYAN if a in (7, 8) and d not in (0, 6) else INK
    # 八瓣莲顶。长瓣翻起，短瓣夹在长瓣之间，深色瓦底连续封住瓣隙。
    r = round(hypot(a, d))
    vein = min(a, d, abs(a-d))
    if r <= 2:
        return 19, GOLD if not r else MIST
    if r <= 10 and vein <= min(2, 10-r):
        return 18 + r//5 - vein, PINK if not vein else PEARL
    return max(11, 17-r//3) + int(a >= 14 and d <= 2), JADE if a == 14 else INK


def _spine(zone):
    """房心只叠合一个四向同形的榫帽。其余脊瓦和托臂都收在 |x| < z 内。"""
    tiles = {}
    for x in (-1, 0, 1):
        for z in (0, 1):
            r = abs(x)+z
            tiles[x, z] = 20-r, (ACCENT[zone-1], RIM, INK)[r]
    for z in range(2, 16):
        # 双鲤从榫帽下分脊，抵达新殿时已相距十二格。
        if zone == 5:
            offset = min(6, (z-1)//2)
            for s in _SIDES:
                tiles[s*offset, z] = 20, GOLD
                tiles[s*(offset+1), z] = 19, PALE if s > 0 else INK
                if offset >= 2:
                    tiles[s*(offset-1), z] = 19, MIST
            continue
        width = {
            1: 2 + (z in (7, 13)),
            2: 1 + (5 <= z <= 11),
            3: 1 + max(0, min(3, z-4, 14-z)),
            4: 1 + z//5,
            6: 1 + (z//3 % 2),
            7: 2,
            8: 1 + max(0, 3-abs(z-9)//2),
        }[zone]
        w = min(z-1, width)
        for x in range(-w, w+1):
            a = abs(x)
            if zone == 1:
                h, tile = 20-a, RED if not a else RIM if a == w else INK
            elif zone == 2:
                h = 20 - (z-8)**2//17 - a
                tile = ACCENT[1] if not a else CLEAR if w == 2 and a == 1 else INK
            elif zone == 3:
                h = 18 + (w >= 3) + (not a)
                tile = BEAM if a in (0, w) or z == 9 else CLEAR
            elif zone == 4:
                h = 19 - a%2 - a//2
                tile = PALE if a == w else MIST if a%2 else ACCENT[3]
            elif zone == 6:
                h = 20 - a - w//2
                tile = GOLD if not a else INK
            elif zone == 7:
                h, tile = _canopy(zone, x, 0)
            else:
                h = 20 - (a+1)//2 - (w == 1)
                tile = PINK if a in (0, w) else PEARL
            tiles[x, z] = h, tile
    return tiles


def _roof(m, zone):
    tiles = _spine(zone)
    for x in range(-15, 16):
        for z in _BAY:
            h, tile = _canopy(zone, x, 24-z)
            # 横脊外有一坡回瓦，向下衔接内檐，翼角只在端部上挑。
            hip = _GABLE[zone][abs(x)] - 2*(z-16)
            if h < hip:
                h, tile = hip, RIM if z == 16 else INK
            # 桥津、曲水的宽角旧院在 x=16 仍有室内，一直探到 z=18。
            # 翼角回挑盖住侧接缝，单侧开厅时也能兜住旁边那片旧瓦。
            if zone in (2, 7) and abs(x) >= 13 and z <= 20:
                tip = 14 if zone == 2 else min(16, z-2)
                wing = tip - (15-abs(x)) - 2*max(0, z-18)
                if h <= wing:
                    h, tile = wing, JADE if abs(x) == 15 else RIM
            tiles[x, z] = h, tile

    # 高瓦一侧封到相邻低瓦的顶面；包含纵向、横向和折面交界的陡跳。
    for (x, z), (h, tile) in tiles.items():
        low = min(tiles.get(p, (h,))[0] for p in
                  ((x-1,z), (x+1,z), (x,z-1), (x,z+1)))
        if z == 16:
            a = abs(x)
            m.put(x, 9, z, ROD, axis='x')
            post = a in (6, 12, 15)
            m.box(x, 10, z, x, h-1, z, BEAM if post else CLEAR if a < 6 else MIST)
            m.put(x, h-1, z, ROD, axis='z')
            if post:
                m.put(x, 9, z, GOLD)
            elif h >= 16:
                m.put(x, 14, z, ACCENT[zone-1] if a in (5, 7, 11, 13) else WOOD)
        elif h > low:
            m.box(x, low, z, x, h-1, z, INK if z < 16 else WOOD)
            if h-low >= 2 and z > 16:
                m.put(x, low, z, BEAM, axis='z')
                m.box(x, low+1, z, x, h-1, z, ROD if z%3 == 1 else MIST)
        m.put(x, h, z, tile)

    # 两榀横托只占屋脊下的一条，保留原殿重檐、天井和两侧的高亭。
    for z in (6, 13):
        w = max(x for x, v in tiles if v == z)
        m.box(-w-1, 15, z, w+1, 15, z, ROD, axis='x')
        for s in _SIDES:
            m.put(s*w, 14, z, TILE)
            m.box(s*w, 16, z, s*w, tiles[s*w,z][0]-1, z, BEAM)
            m.put(s*(w+1), 16, z, RIM)
    return {p: ht[0] for p, ht in tiles.items()}


def _pane(zone, s, d, y):
    """从两岸看的整面临水窗，左右半扇沿合缝对花。"""
    if d == 8:
        return FRET if y == 1 else BEAM
    if y == 1:
        return TILE if d else FRET
    if y == 9:
        return ROD
    if y > 9:
        return BEAM if d in (0, 5) else MIST if y < 13 else WOOD
    if zone == 1:
        if d == 5:
            return RED if y < 8 else GOLD
        edge = max(0, d-2) if d < 5 else 1
        if y < 3+edge or y > 8-edge:
            return WHITE
        return DARK if y == 3+edge else CLEAR
    if zone == 2:
        arch = 8 - d*d//8
        if y == arch:
            return ROD
        if y > arch:
            return BEAM if d in (4, 7) else WHITE
        return FOAM if y == 2 else CLEAR
    if zone == 3:
        fork = max(0, (y-3)//2)
        if abs(d-4) == fork:
            return BEAM
        return CYAN if y < 3 or abs(d-4) < fork else CLEAR
    if zone == 4:
        r = round(hypot(y-5, d))
        if r <= 3:
            return DARK if r == 3 else CLEAR
        return ACCENT[3] if d == 6 or y == 2 else MIST
    if zone == 5:
        if not d:
            return GOLD if y == 5 else RIM
        r = round(hypot(y-5, d-4))
        if r in (1, 2):
            return MIST if s > 0 else CYAN
        return PALE if (s > 0) == (r >= 3) else INK
    if zone == 6:
        lip = 3 if d <= 2 else 4
        if y == lip or d in (0, 5):
            return GOLD if y == lip else BEAM
        return WHITE if y < lip else MIST if y >= 7 else CLEAR
    if zone == 7:
        r = round(hypot(d, y-5))
        return ROD if r == 5 else FOAM if r < 5 else WHITE
    spread = (0, 0, 0, 1, 1, 2, 2, 1, 0)[y]
    k = min(d, abs(d-5))
    if k == spread:
        return PINK
    return PEARL if k < spread else WHITE


def _walls(m, zone, heights):
    for s in _SIDES:
        x = 15*s
        for z in _BAY:
            h = heights[x,z]
            for y in range(1, h):
                tile = _pane(zone, s, 24-z, y)
                if tile == ROD:
                    m.put(x, y, z, tile, axis='z')
                else:
                    m.put(x, y, z, tile)
            m.put(x, h-1, z, DARK)
        # 侧庑的檐枋向殿内挑一跳。退后两格的木道从栱座下经过。
        m.box(s*14, 8, 16, s*14, 8, 24, ROD, axis='z')
        for z in (16, 21):
            # 船舷占到第十二格，渡口将落地柱退入窗框，留两格净宽。
            post = s*(15 if zone == 2 else 14)
            m.box(post, 1, z, post, 7, z, BEAM)
            m.put(post, 1, z, FRET)
            m.box(s*13, 7, z, s*14, 7, z, WOOD)
            m.put(s*13, 8, z, GOLD)
            m.box(s*13, 9, z, s*14, 9, z, BEAM, axis='x')


def _brace(m, start, end, timber=BEAM):
    """斜撑每一步搭住上一段，转折处有完整接触面。"""
    dx, dy, dz = (b-a for a, b in zip(start, end))
    length = max(abs(dx), abs(dy), abs(dz))
    axis = 'x' if abs(dx) == length else 'z' if abs(dz) == length else 'y'
    old = start
    for i in range(1, length+1):
        p = tuple(a+round(v*i/length) for a, v in zip(start, (dx, dy, dz)))
        m.box(*old, *p, timber, axis=axis)
        old = p


def _drop(m, x, z, bottom, top, foot):
    if top > bottom:
        m.box(x, bottom+1, z, x, top, z, DARK)
    m.put(x, bottom, z, foot)


def _surge(m, h):
    # 候潮丹墀。大梁不落中柱，双抄斗栱挑起两侧次梁，枋下挂一对朱灯。
    m.box(-11, 12, 20, 11, 12, 20, BEAM, axis='x')
    m.box(-8, 11, 20, 8, 11, 20, RED)
    for s in _SIDES:
        x = 11*s
        m.box(x, 1, 19, x, 1, 21, PALE)
        m.put(x, 1, 20, FRET)
        m.box(x, 2, 20, x, 8, 20, RED)
        m.box(x, 9, 19, x, 9, 21, ROD, axis='z')
        m.box(9*s, 10, 20, 13*s, 10, 20, GOLD)
        for a in (9, 11, 13):
            m.box(a*s, 11, 20 if a == 13 else 19, a*s, 11, 21, ROD, axis='z')
        m.box(8*s, 12, 18, 8*s, 12, 24, ROD, axis='z')
        _brace(m, (8*s, 12, 20), (3*s, 16, 20))
        m.box(3*s, 16, 20, 3*s, h[3*s,20]-1, 20, ROD)
        _drop(m, 6*s, 20, 9, 10, LIGHT)
        m.put(6*s, 8, 20, RED)
        # 量潮木靠窗立在白石座上，水线以上还露出两齿。
        m.box(14*s, 1, 17, 14*s, 1, 20, PALE)
        m.box(14*s, 2, 18, 14*s, 7, 18, DARK)
        for y in (2, 4, 6):
            m.put(14*s, y, 18, GOLD if y == 4 else PALE)
        m.box(14*s, 2, 19, 14*s, 4, 19, CYAN)
        m.put(14*s, 4, 19, FOAM)


def _ferry(m, h):
    # 折虹桥津。整道拱肋与拱背之间的短柱长度随坡变化。
    old = 16
    for a in range(15):
        y = 16 - round(9*(a/14)**2)
        for s in _SIDES:
            x = a*s
            m.box(x, y-1, 24, x, old, 24, ROD, axis='x')
            m.put(x, y-1, 24, PALE)
            if a in (0, 5, 10, 14):
                m.box(x, y+1, 24, x, h[x,24]-1, 24, BEAM)
        old = y
    for s in _SIDES:
        # 两院各造半条搁上船架的小舟。舷下留龙骨，横担由三角吊臂托住。
        x = 11*s
        m.box(15*s, 1, 24, 15*s, 7, 24, BEAM)
        m.put(15*s, 1, 24, FRET)
        m.box(14*s, 5, 24, 14*s, 7, 24, ROD)
        m.box(10*s, 1, 21, 12*s, 1, 21, TILE)
        m.box(x, 1, 19, x, 1, 24, DARK)
        m.box(x, 2, 18, x, 2, 24, WOOD)
        m.put(x, 3, 18, GOLD)
        for a in (10, 12):
            m.box(a*s, 2, 19, a*s, 2, 24, DARK)
            m.box(a*s, 3, 19, a*s, 3, 20, ROD, axis='z')
        m.box(10*s, 3, 21, 12*s, 3, 21, BEAM, axis='x')
        m.box(8*s, 10, 21, 14*s, 10, 21, ROD, axis='x')
        _brace(m, (14*s, 6, 21), (10*s, 10, 21))
        m.box(8*s, 10, 21, 8*s, 10, 24, BEAM, axis='z')
        m.box(8*s, 11, 24, 8*s, 13, 24, BEAM)
        _drop(m, x, 21, 4, 9, GOLD)
        _drop(m, 8*s, 21, 8, 9, LIGHT)


def _grove(m, h):
    # 穿云根院。两株老木在八角井下交上枝，低处的板根夹出育籽床。
    for s in _SIDES:
        x = 11*s
        m.box(x, 1, 20, x, 9, 21, BEAM)
        _brace(m, (x, 5, 20), (10*s, 1, 18), ROD)
        _brace(m, (x, 4, 21), (10*s, 1, 24), ROD)
        _brace(m, (x, 7, 21), (7*s, 12, 24))
        _brace(m, (7*s, 12, 24), (0, 16, 24))
        _brace(m, (x, 7, 20), (7*s, 12, 17), ROD)
        _brace(m, (7*s, 12, 17), (7*s, 12, 24), ROD)
        for z in (18, 23):
            # 枝叶用苔块和绿陶，井柱从树冠中穿过。
            m.box(6*s, 13, z-1, 8*s, 13, z+1, MOSS)
            m.box(6*s, 14, z, 8*s, 14, z, ACCENT[2])
            m.box(7*s, 13, z, 7*s, h[7*s,z]-1, z, BEAM)
            m.put(7*s, 12, z, LIGHT if z == 23 else GOLD)
        m.box(14*s, 1, 17, 14*s, 1, 20, WOOD)
        for z in (17, 19):
            m.put(14*s, 2, z, MOSS)
            m.put(14*s, 3, z, ROD)
            m.put(14*s, 4, z, ACCENT[2])
        m.box(10*s, 1, 20, 10*s, 1, 21, MOSS)
    m.box(0, 16, 24, 0, h[0,24]-1, 24, BEAM)


def _silk(m, h):
    # 隔扇迷汀。扇骨由内向外张开，扇钉下露金头；侧面是错位的晾绢架。
    for x in range(-9, 10, 3):
        top = min(h[x,24]-1, 14)
        _brace(m, (0, 11, 17), (x, top, 24), ROD)
    m.box(0, 10, 17, 0, h[0,17]-1, 17, BEAM)
    m.put(0, 9, 17, GOLD)
    for s in _SIDES:
        # 外扇骨贴住折面下缘，榫钉透过明瓦可见。
        m.put(6*s, 14, 22, GOLD)
        x = 11*s
        z = 18 if s > 0 else 21
        m.box(x, 9, 16, x, 9, 24, ROD, axis='z')
        m.box(10*s, 1, z, 10*s, 1, z+2, DARK)
        m.box(10*s, 2, z, 10*s, 3, z+2, MIST if s > 0 else PEARL)
        m.box(10*s, 4, z, 10*s, 4, z+2, ROD, axis='z')
        m.put(10*s, 4, z, GOLD)
        for v, y in ((17, 6), (19, 4), (22, 5)):
            m.box(x, y, v, x, 8, v+1, PEARL if v == 19 else MIST)
            m.box(x, y, v, x, y, v+1, ACCENT[3])
        m.box(x, 1, z, x, 8, z, BEAM)
        m.box(7*s, 10, 21, 14*s, 10, 21, BEAM, axis='x')
        _drop(m, 7*s, 21, 8, 9, LIGHT)


def _mirror(m, h):
    # 分影玄坛。悬环和照壁一虚一实，过了金缝，刚才在脚下的砚台悬到了头顶。
    for s in _SIDES:
        body, reverse = (INK, PALE) if s < 0 else (PALE, INK)
        x = 6*s
        for u in range(-4, 5):
            for v in range(-4, 5):
                r2 = u*u+v*v
                if 11 <= r2 <= 20:
                    m.put(x+u, 12+v, 20, body if v >= 0 else reverse)
        m.box(x, 16, 20, x, h[x,20]-1, 20, ROD)
        m.put(x, 16, 20, GOLD)
        m.put(x, 8, 20, LIGHT)
        m.put(x, 0, 20, GOLD)
        m.box(10*s, 12, 20, 12*s, 12, 20, BEAM, axis='x')
        _brace(m, (12*s, 11, 20), (14*s, 9, 20), ROD)
        m.box(11*s, 1, 18, 11*s, 11, 18, body)
        m.box(11*s, 11, 18, 11*s, 11, 23, ROD, axis='z')
        if s < 0:
            m.box(10*s, 1, 19, 11*s, 2, 22, INK)
            m.box(10*s, 3, 19, 11*s, 3, 22, PALE)
            m.box(11*s, 4, 20, 11*s, 7, 21, MIST)
        else:
            m.box(10*s, 9, 19, 11*s, 10, 22, PALE)
            m.box(10*s, 8, 19, 11*s, 8, 22, INK)
            m.box(11*s, 4, 20, 11*s, 7, 21, CYAN)
        m.put(11*s, 5, 20, GOLD)


def _chime(m, h):
    # 悬钟风岫。跨缝铸成一口空心钟，钟唇正对地面内圈，撞木吊在两侧。
    m.box(-8, 15, 24, 8, 15, 24, BEAM, axis='x')
    m.box(0, 14, 24, 0, h[0,24]-1, 24, ROD)
    for y, radius in enumerate((3, 3, 2, 2, 2, 1), 9):
        for x in range(-radius, radius+1):
            for d in range(radius+1):
                # 在折角留一格铜，保证上下两圈和同一圈的相邻块都有面接触。
                if (radius-1)**2 < x*x+d*d <= radius*(radius+1):
                    m.put(x, y, 24-d, GOLD if y in (9, 11, 14) else ACCENT[5])
    _drop(m, 0, 24, 8, 13, LIGHT)
    for s in _SIDES:
        x = 11*s
        m.box(x, 1, 22, x, 11, 22, BEAM)
        m.box(x, 1, 21, x, 1, 23, TILE)
        m.box(x, 11, 20, x, 11, 24, ROD, axis='z')
        _brace(m, (x, 10, 22), (7*s, 15, 24))
        m.box(4*s, 9, 24, x, 9, 24, ROD, axis='x')
        for a in (5, 9):
            _drop(m, a*s, 24, 9, h[a*s,24]-1, GOLD)
        # 一排待校音的小铎，铜口高低依次错开。
        m.box(11*s, 7, 19, 14*s, 7, 19, BEAM, axis='x')
        m.box(x, 7, 19, x, 7, 22, ROD, axis='z')
        for a in (11, 13):
            lip = 4 if a == 11 else 5
            _drop(m, a*s, 19, lip, 6, ACCENT[5])
            m.box(a*s, lip, 18, a*s, lip, 20, GOLD)
            m.put(a*s, lip-1, 19, LIGHT if a == 11 else DARK)


def _mill(m, h):
    # 回澜曲水。脊槽分水到两岸木槽，在轮顶收口。用整块染色玻璃代水。
    m.box(-11, 13, 18, 11, 13, 18, BEAM, axis='x')
    m.box(-11, 14, 18, 11, 14, 18, CYAN)
    m.box(-1, 15, 18, 1, h[0,18]-1, 18, FOAM)
    for s in _SIDES:
        x = 11*s
        for a in (10, 12):
            m.box(a*s, 11, 16, a*s, 12, 22, ROD, axis='z')
            _brace(m, (14*s, 7, 21), (a*s, 11, 21))
        m.box(x, 11, 16, x, 11, 22, CYAN)
        m.box(x, 11, 18, x, 14, 18, FOAM)
        m.box(x, 9, 22, x, 11, 22, FOAM)
        # 两半合成八片斗板，绕成直径九格的竖轮，轴穿桩头。
        for d in range(5):
            for dy in range(-4, 5):
                r = round(hypot(d, dy))
                if r == 4:
                    m.put(x, 5+dy, 24-d, WOOD)
                    if d*dy == 0 or d == abs(dy):
                        end = 11 if dy < 0 else 12
                        m.box(10*s, 5+dy, 24-d, end*s, 5+dy, 24-d, ROD, axis='x')
                elif r < 4 and (d*dy == 0 or 0 <= d-abs(dy) <= 1):
                    m.put(x, 5+dy, 24-d, DARK)
        m.box(10*s, 1, 24, 10*s, 4, 24, TILE)
        m.box(10*s, 5, 24, 14*s, 5, 24, BEAM, axis='x')
        m.put(10*s, 5, 24, GOLD)
        m.put(10*s, 4, 24, FRET)
        # 碓杵与石臼靠窗，避开轴下的检修道。
        m.box(14*s, 1, 18, 14*s, 1, 20, STEP)
        m.put(14*s, 2, 19, FRET)
        m.box(14*s, 5, 19, 14*s, 5, 24, ROD, axis='z')
        m.box(14*s, 3, 19, 14*s, 4, 19, BEAM)
        _drop(m, 7*s, 18, 9, 12, LIGHT)


def _lotus(m, h):
    # 栖霞莲浦。花托在合缝上，八支木肋向上反卷，外缘由四枝莲梗托住。
    m.box(0, 10, 24, 0, h[0,24]-1, 24, BEAM)
    for x in range(-7, 8):
        for d in range(8):
            r = round(hypot(x, d))
            vein = min(abs(x), d, abs(abs(x)-d))
            if r > 7 or vein > min(1, 7-r):
                continue
            y = 10 + r*r//12
            if r <= 1:
                m.put(x, 10, 24-d, GOLD)
            elif vein:
                m.put(x, y, 24-d, PEARL)
            else:
                m.box(x, y-1, 24-d, x, y, 24-d, ROD)
                m.put(x, y+1, 24-d, PINK)
    m.put(0, 9, 24, LIGHT)
    for s in _SIDES:
        x = 11*s
        m.box(x, 1, 19, x, 8, 19, BEAM)
        _brace(m, (x, 8, 19), (5*s, 14, 19), ROD)
        _brace(m, (x, 7, 19), (7*s, 14, 24), ROD)
        # 荷叶小台缺口面向殿心，半掩着竹篮般的采莲灯。
        m.box(10*s, 1, 18, x, 1, 20, MOSS)
        m.box(x, 1, 21, x, 1, 23, ACCENT[2])
        m.box(10*s, 1, 22, x, 1, 22, RIM)
        m.put(x, 2, 22, WOOD)
        for v in (21, 23):
            m.put(x, 2, v, PINK)
            m.put(x, 3, v, PEARL)
        m.put(x, 3, 22, LIGHT)
        m.put(10*s, 2, 22, PINK)


_HALLS = {1: _surge, 2: _ferry, 3: _grove, 4: _silk,
          5: _mirror, 6: _chime, 7: _mill, 8: _lotus}


def build(m, zone):
    """按潮生院片区号就地画半跨；不清空旧院，不放拼图口或导航砖。"""
    draw = _HALLS[zone]
    _deck(m, zone)
    heights = _roof(m, zone)
    _walls(m, zone, heights)
    draw(m, heights)
