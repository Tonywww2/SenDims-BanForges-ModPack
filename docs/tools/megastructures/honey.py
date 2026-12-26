"""六蜡育王宫外景。六道弓肋托着镂空花冠，残脾从拱肩向洞底垂落。

普通房最高到 44，南北两排房最远可能到 |z|=86。低处仅占中央、四个
切角和最外围的窄带。王台在 14 和 47 两个承接面之间整段可换。
"""
from math import cos, pi, sin, sqrt

from blocks import Model, span


BARK = 'brown_terracotta'
CLAY = 'mud_bricks'
SHADOW = 'red_terracotta'
COPPER = 'smooth_red_sandstone'
RUSSET = 'orange_terracotta'
GOLD = 'yellow_terracotta'
POLLEN = 'yellow_concrete'
WAX = 'smooth_sandstone'
TRIM = 'cut_sandstone'
TIP = 'calcite'
SEAM = 'warped_planks'
PATINA = 'cyan_terracotta'
COMB = 'the_bumblezone:porous_honeycomb_block'
SEAL = 'honeycomb_block'
CARVED = 'the_bumblezone:carvable_wax'
AMBER = 'orange_stained_glass'
HONEY = 'yellow_stained_glass'
NECTAR = 'honey_block'
GLEAM = 'white_stained_glass'
LAMP = 'shroomlight'
SIGNS = (-1, 1)
# 先从东向南转。肋在六角顶点，花瓣从相邻两肋之间挑出。
ROOTS = ((1, 0), (1, 1), (-1, 1), (-1, 0), (-1, -1), (1, -1))
AXES = tuple((cos(i*pi/3), sin(i*pi/3)) for i in range(6))


def _line(m, block, *nodes):
    """沿三轴逐个补角，让斜肋和分叉的细蜡丝始终有面相接。"""
    p = list(nodes[0])
    m.put(*p, block)
    for a, b in zip(nodes, nodes[1:]):
        delta = [j-i for i, j in zip(a, b)]
        length = max(map(abs, delta))
        for t in range(1, length+1):
            for i, d in enumerate(delta):
                v = a[i] + round(t*d/length)
                if p[i] != v:
                    p[i] = v
                    m.put(*p, block)


def _polar(i, r, y, across=0):
    c, s = AXES[i]
    return round(r*c-across*s), y, round(r*s+across*c)


def _profile(rows, r):
    """折线截面，各站依次给出纵距和同一截面上的尺寸。"""
    for a, b in zip(rows, rows[1:]):
        if r <= b[0]:
            t = (r-a[0]) / (b[0]-a[0])
            return tuple(i+(j-i)*t for i, j in zip(a[1:], b[1:]))
    return rows[-1][1:]


# 花冠的瓣根、腰、卷边、瓣尖。第三列为中缝标高，第四列为两翼上卷量。
_PETAL = (
    (8, 3, 52, 1), (15, 7, 50, 2), (26, 10, 48, 3), (38, 15, 47, 4),
    (49, 18, 48, 4), (57, 17, 50, 4), (66, 13, 53, 3),
    (73, 7, 56, 2), (77, 2, 58, 1), (78, .6, 59, 0),
)


def _petals(m):
    """先在世界方格上反投影，再补相邻蜡片的折边，避免旋转薄曲面时漏格。

    每侧开两扇翼窗。近心侧是向外分叉的琥珀细脉，远端有两颗泪状斑；
    瓣尖和主脉抬起，瓣背露出更深的红褐色中肋。
    """
    surface = {}
    for x in span(-78, 78):
        for z in span(-78, 78):
            # 最近的瓣轴相对南北最多偏 60 度。
            a, b = abs(x), abs(z)
            r, u = (b, a) if a*sqrt(3) <= b else (
                (a*sqrt(3)+b)/2, abs(a-b*sqrt(3))/2)
            if not 8 <= r <= 78:
                continue
            w, h, lift = _profile(_PETAL, r)
            edge = w-u
            if edge < 0:
                continue
            y = round(h + lift*(u/w)**2)
            vein = 1.2 + 1.9*max(0, 1-abs(r-27)/23)
            # 两扇窗在中段会合成一根斜向上挑的侧脉。
            fork = r - 11*u/w
            inner = 19 < fork < 33
            outer = 36 < fork < 53
            if edge < 1.2:
                tile = TIP if r >= 44 else TRIM
                back = RUSSET if r > 24 else SHADOW
            elif edge < 2.7:
                tile, back = (WAX if r >= 32 else GOLD), None
            elif u <= vein:
                tile = COPPER if u < .7 else POLLEN if r > 31 else GOLD
                back = BARK if u < .7 else SHADOW
                y += int(u < .7 and 14 < r < 72)
            elif inner or outer:
                t = (fork-19)/14 if inner else (fork-36)/17
                wing = (u-vein)/(w-vein-2.7)
                if abs(wing-.51) < .45*sin(pi*t)**.62:
                    continue
                tile = AMBER if inner else HONEY
                back = None
            elif fork > 53:
                eye = ((r-63)/8)**2 + ((u-.47*w)/3.35)**2
                tile = (AMBER if eye < .48 else POLLEN if eye < 1
                        else GOLD if eye < 1.5 else WAX)
                back = COPPER if .84 < eye < 1.25 else None
            else:
                tile = GOLD if fork < 19 else WAX
                back = COPPER if 34 < fork < 35.5 else None
            surface[x, z] = y, tile, back

    for (x, z), (y, tile, back) in surface.items():
        low = min(surface.get((x+i, z+j), (y,))[0]
                  for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        m.put(x, y, z, tile)
        for k in range(min(low, y-int(back is not None)), y):
            m.put(x, k, z, back or tile)


def _heart(m):
    """上下两圈错层六角花托。中央透光孔上立六枚对合的花药，向下露出蜜珠。"""
    for x in span(-14, 14):
        for z in span(-13, 13):
            h = max(abs(z), abs(x)+abs(z)//2)
            if h > 13:
                continue
            spoke = not z or abs(2*abs(x)-abs(z)) <= 1
            if h <= 3:
                y = 47 + int(h >= 2)
                m.put(x, y, z, GLEAM if x == -1 else HONEY)
                m.put(x, y+1, z, LAMP if h == 0 else AMBER)
                continue
            if h < 7:
                m.put(x, 49, z, COPPER if h == 4 else GOLD)
                m.put(x, 50, z, SEAL if h == 4 else HONEY)
                m.put(x, 51, z, POLLEN if spoke else AMBER)
            if h in (6, 7, 11, 12) or spoke:
                m.box(x, 50, z, x, 52, z, SEAM if spoke else BARK)
            if h >= 7:
                m.put(x, 49, z, TRIM if h == 13 else GOLD if spoke else CLAY)
                m.put(x, 52, z, WAX if h == 13 else COPPER if h >= 11 else GOLD)
            if 6 <= h <= 9:
                m.put(x, 53, z, WAX if h == 9 else SEAL if spoke else POLLEN)
            if h in (4, 5, 10):
                m.put(x, 48, z, TRIM if h == 10 else GOLD)
            if h == 6 and not (x % 3):
                m.put(x, 48, z, LAMP)
    for i in range(6):
        for s in SIGNS:
            _line(m, WAX, _polar(i, 10, 52, s*2), _polar(i, 8, 54, s*2),
                  _polar(i, 7, 56, s), _polar(i, 6, 57))
            _line(m, COPPER, _polar(i, 11, 52, s), _polar(i, 9, 55, s), _polar(i, 7, 57))
        _line(m, GOLD, _polar(i, 9, 53), _polar(i, 7, 57), _polar(i, 6, 59))
        x, y, z = _polar(i, 6, 58)
        m.put(x, y, z, LAMP)
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            m.put(x+dx, y, z+dz, HONEY)
        m.put(x, y+1, z, POLLEN)


def _pier(m, i):
    """两股捧合的弯脚，中间留出一道长梭形孔。东西两座压扁在三格厚的岩沿上。"""
    sx, sz = ROOTS[i]

    def pos(u, y, d=0):
        if not sz:
            return sx*(95+d), y, sx*u
        # 两道出口的轴线分别在 |x| 和 |z| = 75。把双脚收进 64…72 的角心。
        r = round(_profile(((0, 68), (10, 68), (15, 67), (19, 68), (27, 70),
                            (33, 68), (42, 68), (44, 66)), y)[0])
        return sx*(r+d-u), y, sz*(r+d+u)

    for s in SIGNS:
        u = s*(2 if sz else 8)
        x, _, z = pos(u, 0)
        m.foot(x, -1, z, CLAY)
        for y, material in enumerate((BARK, CLAY, TRIM, SHADOW, RUSSET, GOLD)):
            width = 2 if y < 3 else 1
            m.box(x-(width if sz else 1), y, z-width, x+(width if sz else 1), y, z+width, material)
        m.put(*pos(u, 3, 1), CARVED, carving='flower')
        # 沿两条相缠弧线镶三色窄边。拱腰外翻，一对浅色倒钩咬住拱顶。
        curve = ((6, 2, 8), (13, 2, 7), (19, 2, 5),
                 (23, 1, 2), (27, 0, 0), (31, 1, 2), (35, 2, 3),
                 (39, 1, 2), (42, 0, 0), (44, 0, 0))
        course = [(s*(a if sz else b), y) for y, a, b in curve]
        for du, d, material in ((0, -1, BARK), (0, 0, SHADOW), (0, 1, COPPER),
                                (-s, 0, SEAM), (s, 0, GOLD)):
            _line(m, material, *(pos(v+du, y, d) for v, y in course))
        for y, a, b in curve[:-1]:
            v = s*(a if sz else b)
            if y in (6, 19, 35):
                for d in (-1, 1):
                    _line(m, TRIM, pos(v-1, y, d), pos(v+1, y, d))
                    m.put(*pos(v, y, d), CARVED, carving='diamond')
        _line(m, PATINA, pos(u, 4), pos(u-s, 10), pos(s*2, 16), pos(0, 17))
        _line(m, WAX, pos(0, 17), pos(s*2, 21), pos(0, 26))
        _line(m, GOLD, pos(0, 28), pos(s*2, 34), pos(0, 39))

    for y, w in ((17, 0), (18, 0), (19, 1), (20, 1), (21, 1), (22, 0), (23, 0),
                 (30, 0), (31, 0), (32, 1), (33, 1), (34, 1), (35, 0), (36, 0)):
        _line(m, HONEY if y in (19, 20, 32, 33) else AMBER, pos(-w, y), pos(w, y))
        if y in (20, 33):
            m.put(*pos(0, y), LAMP)
    for y in span(40, 44):
        width = 3-abs(42-y)
        for d in (-1, 0, 1):
            _line(m, TRIM if y == 42 else COPPER if d else CLAY, pos(-width, y, d), pos(width, y, d))
        m.put(*pos(0, y, 1), SEAM if y != 42 else LAMP)


def _porch_arch(m, sx, sz):
    """一座角墩托两扇侧拱。外爪贴着洞壁折回，三层桥头各留五格宽的视线。"""
    for swap in (False, True):
        def pos(u, y, d=0):
            a, b = 65+d, 75+u
            return (sx*b, y, sz*a) if swap else (sx*a, y, sz*b)

        m.foot(*pos(5, -1), CLAY)
        for y, material in enumerate((BARK, CLAY, COPPER, TRIM)):
            for d in (-1, 0, 1):
                _line(m, material, pos(4, y, d), pos(6-int(d == 1), y, d))
        outer = ((5, 3), (4, 8), (3, 13), (4, 19), (4, 24),
                 (5, 28), (4, 34), (4, 39), (2, 42), (0, 44))
        for d, material in ((-1, SEAM), (0, CLAY), (1, COPPER)):
            _line(m, material, *(pos(u, y, d) for u, y in outer))
        _line(m, GOLD, pos(5, 4), pos(5, 10), pos(4, 13), pos(5, 20),
              pos(5, 29), pos(5, 36), pos(4, 39))
        for level in (0, 16, 32):
            for d, material in ((0, BARK), (1, WAX)):
                _line(m, material, *(pos(u, level+y, d) for u, y in (
                    (-6, 4), (-4, 5), (-3, 7), (0, 9), (3, 7), (4, 5))))
            _line(m, RUSSET, pos(-6, level+6), pos(-2, level+10), pos(1, level+10),
                  pos(4, level+7))
            m.put(*pos(0, level+8, 1), LAMP)
            m.put(*pos(0, level+9, 1), CARVED, carving='flower')
            m.put(*pos(4, level+5, 1), SEAM)
        _line(m, COPPER, pos(0, 44), pos(-4, 43), pos(-9, 43, 1))


def _arch(m, i):
    """薄铜色的双弦骨架。下弦从房顶以上才开始横移，四角向内扭转到正六边形。"""
    sx, sz = ROOTS[i]

    def path(d, lower):
        if sz:
            root = ((66, 43, 66), (65, 45, 65), (62, 46, 65), (52, 48, 64)) if lower else (
                (66, 43, 66), (65, 46, 65), (62, 50, 65), (55, 54, 65))
            start = [(sx*(x+d), y, sz*z) for x, y, z in root]
            d *= -sx*sz
        else:
            root = ((95, 43), (94, 45), (89, 46), (82, 48)) if lower else (
                (95, 43), (94, 46), (91, 50), (83, 54))
            start = [(sx*x, y, sx*d) for x, y in root]
        inner = ((70, 50), (56, 51), (40, 50), (29, 48), (20, 48), (10, 50)) if lower else (
            (70, 56), (56, 57), (40, 56), (29, 54), (20, 52), (10, 51))
        return start + [_polar(i, r, y, d) for r, y in inner]

    for d, upper, lower in ((-1, RUSSET, PATINA), (1, RUSSET, PATINA), (0, COPPER, BARK)):
        _line(m, upper, *path(d, False))
        _line(m, lower, *path(d, True))
    _line(m, SEAM, *((x, y-1, z) for x, y, z in path(0, False)))
    # 拱眼两端加压榫。只把拱背上露出的两枚小扣件做成真铜。
    top, low = path(0, False), path(0, True)
    for k in (2, 3, 4, 5, 6, 7, 8):
        x, y, z = top[k]
        _line(m, GOLD if k % 2 else COPPER, low[k], top[k])
        if k in (3, 6):
            m.put(x, y+1, z, 'waxed_cut_copper_slab', type='bottom')
        if k in (4, 7):
            m.put(x, y-2, z, CARVED, carving='flower')
        for d in SIGNS:
            p = path(d, False)[k]
            m.put(*p, TRIM)
    for s in SIGNS:
        # 上下两道枝拱敛在花瓣反卷的唇边，给薄翼一条看得见的承力路径。
        for dy, block in ((0, SEAM), (-1, COPPER)):
            _line(m, block, *(_polar(i, r, y+dy, s*w) for r, y, w in (
                (70, 55, 0), (64, 55, 4), (57, 54, 7), (51, 52, 9),
                (42, 51, 8), (33, 51, 5), (28, 53, 1))))
        _line(m, GOLD, _polar(i, 56, 51), _polar(i, 52, 50, s*5),
              _polar(i, 49, 51, s*9), _polar(i, 48, 51, s*11))
        _line(m, TRIM, _polar(i, 39, 50, s), _polar(i, 44, 50, s*5), _polar(i, 46, 51, s*9))


# 自上而下，奇数行错开半个巢距。方向由支座朝断口。
# o 空脾，a 浅蜜，c 封盖，d 溢蜜，/ 和 > 分别沿下缘和外缘撕开。
_COMBS = (
    ('oca', 'od', 'o/'),
    ('oad', 'c/', 'oa', '/'),
    ('oac', 'ca', 'od>'),
    ('oc>', 'ad', 'o/', '/'),
    ('oaco', 'cod>', 'ao', 'd>'),
    ('coad', 'oa', 'd/>'),
    ('aoca', 'oac/', 'a d', '/'),
    ('codo', 'a  /', 'od>', '/'),
)


def _drip(m, pos, u, y, length, lean, thick):
    """一缕凝住的蜜。宽的挂口收成丝，末端重新胀起，亮线只走受光一边。"""
    for j in range(length+1):
        t = length-j
        w = 2 if j == 0 or t in (2, 3) else 1 if j <= 2 or t in (1, 4, 5) else 0
        # 蜜珠背后保留一道琥珀暗边。靠近流口较厚，细丝只占一列。
        if thick and (j < 3 or 1 <= t <= 4):
            m.put(*pos(u, y-j, -1), AMBER)
        for k in span(-w, w):
            b = HONEY if (k == -w and w) or t == 0 else AMBER
            m.put(*pos(u+k, y-j, 0), b)
            if (w and k < w) or j < 4 or j == length//2:
                m.put(*pos(u+k, y-j, 1), HONEY if k <= 0 else AMBER)
        if t in (2, 3):
            m.put(*pos(u-1, y-j, 1), GLEAM)
            m.put(*pos(u, y-j, 1), NECTAR)
        if t == 3:
            m.put(*pos(u, y-j, 0), LAMP)
    # 邻近一根未拉长的短丝，留出缝隙，以实物相连的蜡面为起点。
    v = u+3*lean
    _line(m, AMBER, pos(u, y, 1), pos(v, y+1, 1), pos(v, y-3, 1))
    m.put(*pos(v, y-4, 1), HONEY)


def _cell(m, pos, u, y, style, thick):
    """尖顶六角，前唇、沉进一格的底膜和内侧蜡圈。裂口贯穿各层。"""
    for dy in span(-6, 6):
        for dx in span(-5, 5):
            rim = min(5-abs(dx), (12-abs(dx)-2*abs(dy))//2)
            if rim < 0:
                continue
            cut = 10
            if style == '/':
                cut = dy-dx//2+(0, 1, 0, -2, -1)[dx % 5]
            if style == '>':
                cut = dy//2-dx+(0, -1, 1, 0)[dy % 4]
            if cut < 0:
                continue
            a, b = u+dx, y+dy
            if not rim:
                front = (COMB if cut < 2 else WAX if dy > 2 else
                         GOLD if dy > -3 else COPPER)
                m.put(*pos(a, b, 0), CLAY if dy < 0 else RUSSET)
                m.put(*pos(a, b, 1), front)
                if thick and (abs(dx) == 5 or dy < -2):
                    m.put(*pos(a, b, -1), TRIM if dy >= 0 else SHADOW)
                if dy == 6:
                    m.put(*pos(a, b, 1), CARVED, carving='flower')
            elif rim == 1:
                m.put(*pos(a, b, 0), COMB if dy < -1 else TRIM if dy > 2 else GOLD)
                if dy <= -3 and style in ('d', 'a'):
                    m.put(*pos(a, b, 1), AMBER)
            elif style == 'c':
                m.put(*pos(a, b, 0), GOLD if rim == 2 else WAX)
                if rim >= 3:
                    m.put(*pos(a, b, 1), SEAL if rim == 3 else TRIM)
            elif style in ('a', 'd'):
                level = (2 if style == 'd' else -1) - int(dx > 1)
                if dy <= level:
                    m.put(*pos(a, b, 0), HONEY if dy == level or dx == -2 else AMBER)
                if dy == level-1 and dx == -1:
                    m.put(*pos(a, b, 1), GLEAM)
    if style == 'c':
        m.put(*pos(u, y, 1), CARVED, carving='diamond')


def _sling(m, sx, sz, end):
    """从瓣背挑出的回勾，捎住巢梁外端。斜跨的两根弦围成狭长的透空叶片。"""
    if end:
        top = ((60, 54, 34), (66, 56, 38), (74, 56, 41), (82, 54, 41),
               (89, 51, 38), (95, 46, 32))
        low = ((60, 53, 34), (66, 51, 37), (75, 49, 38), (84, 48, 37),
               (90, 47, 34), (95, 46, 32))
    else:
        top = ((1, 54, 68), (4, 56, 74), (9, 56, 80), (15, 54, 84),
               (21, 51, 86), (25, 49, 87))
        low = ((1, 53, 68), (4, 51, 74), (9, 48, 81), (15, 46, 85),
               (18, 46, 87), (25, 49, 87))

    def pos(node, dy=0):
        x, y, z = node
        return sx*x, y+dy, sz*z

    for curve, dy, tile in ((top, 0, COPPER), (top, -1, SEAM),
                            (low, 0, BARK), (low, 1, GOLD)):
        _line(m, tile, *(pos(p, dy) for p in curve))
    for i in (1, 3, 4):
        _line(m, TRIM, pos(low[i]), pos(top[i]))
    _line(m, HONEY, pos(low[2], 1), pos(top[2], -1))
    m.put(*pos(low[2], 2), LAMP)
    m.put(*pos(top[2]), CARVED, carving='diamond')


def _broken_comb(m, side, sx, sz):
    """四片挂在角墩的挑梁上，另四片贴着东西弯脚。侧看能望穿两端的剖口。"""
    end = side < 4

    def pos(u, y, d):
        if end:
            return sx*(95+d), y, sz*u
        return sx*(57-u), y, sz*(87+d)

    # 吊梁从墩头向两侧舒开，绕过弧面，顶上保留一排开窗。
    for d, block in ((0, BARK), (1, COPPER), (-1, SEAM)):
        if end:
            root = [pos(0, 42, d), pos(5, 46, d)]
        else:
            root = [(sx*(66+d), 43, sz*66), (sx*(65+d), 46, sz*70),
                    (sx*(60+d), 50, sz*77), (sx*(51+d), 48, sz*84), pos(8, 46, d)]
        tip = 32 if end else 42
        _line(m, block, *root, pos(13, 49, d), pos(22, 51, d), pos(tip-5, 49, d), pos(tip, 45, d))
    # 东西向的空巢眼对准 z=±15 两座平台。上两层的中心在 35、19；
    # 下层则保留从地面直通断脾下方的整道裂口。
    start, top, pitch = (15, 35, 8) if end else (12, 39, 9)
    _line(m, GOLD, pos(7, 46, 0), pos(18, 46, 0), pos(tip, 45, 0))
    for u in range(start, start+len(_COMBS[side][0])*10, 10):
        crown = top+6
        h = 49 if u < 20 else 50 if u < 30 else 46
        _line(m, TRIM, pos(u, crown, 0), pos(u, h, 0), pos(u-2, h, 0))
        _line(m, RUSSET, pos(u-1, crown, 0), pos(u-5, h-1, 0))
        m.put(*pos(u, crown+1, 1), SEAM)
    spills = []
    for row, cells in enumerate(_COMBS[side]):
        for j, style in enumerate(cells):
            if style != ' ':
                u, y = start+10*j+5*(row % 2), top-pitch*row
                _cell(m, pos, u, y, style, end)
                if style == 'd':
                    spills.append((u, y-5))
    # 让满格下唇流出的蜜覆在断面上，避免被下一排边框切断。
    for u, lip in spills:
        length = min(lip-2, 13+(u+5*side) % 18)
        _drip(m, pos, u, lip, length, 1 if side % 2 else -1, end)
    _sling(m, sx, sz, end)


def _hex(x, z):
    """与拱肋同向，东西为尖角。返回该点所处六边形的外接圆半径。"""
    return round(max(abs(x)+abs(z)/sqrt(3), 2*abs(z)/sqrt(3)))


def _pollen_cup(m):
    """空心王室下面的沉粉盘。浅槽向六脚放射，积粉偏在盘的一边。"""
    for x in span(-12, 12):
        for z in span(-10, 10):
            r = _hex(x, z)
            if r > 12:
                continue
            m.put(x, 0, z, CLAY if r <= 10 else BARK)
            if r >= 9:
                m.put(x, 1, z, GOLD if r == 9 else COPPER if r == 10 else TRIM)
                if r in (10, 11):
                    m.put(x, 2, z, WAX if r == 11 else SEAL)
            else:
                # 三道交叠的粉丘露出下面的蜜色浅滩。
                drift = max(4-((x+3)**2+(z-1)**2)/6, 3-((x-2)**2+(z-4)**2)/4,
                            2-((x+1)**2+(z+5)**2)/5)
                if drift > 0:
                    height = 1+int(drift)
                    m.box(x, 1, z, x, height, z, GOLD)
                    m.put(x, height, z, POLLEN if height <= 3 else WAX)
                else:
                    m.put(x, 1, z, AMBER if r > 5 else HONEY)
    m.foot(0, -1, 0, CLAY)
    for i in range(6):
        for u in SIGNS:
            _line(m, TRIM, _polar(i, 10, 2, u*2), _polar(i, 14, 1, u*2),
                  _polar(i, 19, 1, u))
        for u in (-1, 0, 1):
            _line(m, BARK, _polar(i, 11, 0, u), _polar(i, 20, 0, u))
            _line(m, HONEY if u == -1 else AMBER, _polar(i, 9, 2, u),
                  _polar(i, 14, 1, u), _polar(i, 18, 1, u))
        m.put(*_polar(i, 13, 0), LAMP)


def _pedestal(m):
    """外脚向内抱住盘底，再分叉托住内外两圈梁。上沿也承接专房整片底板。"""
    _pollen_cup(m)
    for i in range(6):
        x, _, z = _polar(i, 20, 0)
        m.foot(x, -1, z, CLAY)
        for y, block in enumerate((BARK, CLAY, TRIM, COPPER)):
            w = 2 if y < 3 else 1
            m.box(x-w, y, z-w, x+w, y, z+w, block)
        for u in (-1, 0, 1):
            for d, b in ((-1, BARK), (0, CLAY), (1, SEAM if u else GOLD)):
                _line(m, b, *(_polar(i, r+d, y, u) for r, y in (
                    (20, 3), (19, 6), (18, 8), (18, 10), (21, 14))))
            _line(m, COPPER if u else WAX, _polar(i, 19, 4, u), _polar(i, 16, 9, u),
                  _polar(i, 13, 12, u), _polar(i, 8, 14, u))
            _line(m, BARK, _polar(i, 18, 7, u), _polar(i, 14, 12, u),
                  _polar(i, 12, 14, u))
        for sign in SIGNS:
            _line(m, GOLD, _polar(i, 20, 3, 2*sign), _polar(i, 18, 8, 2*sign),
                  _polar(i, 18, 11, 4*sign), _polar(i, 17, 14, 8*sign))
            _line(m, TRIM, _polar(i, 18, 8, sign), _polar(i, 17, 12, 5*sign),
                  _polar(i, 16, 14, 7*sign))
        _line(m, HONEY, _polar(i, 19, 5), _polar(i, 16, 10), _polar(i, 15, 12))
        m.put(*_polar(i, 19, 8), LAMP)
        m.put(*_polar(i, 20, 12), CARVED, carving='diamond')

    # 四只短挑梁接住方形王室的切角，避免底板四角悬挑过远。
    for sx in SIGNS:
        for sz in SIGNS:
            for d, tile in ((-1, CLAY), (0, SEAM), (1, COPPER)):
                _line(m, tile, (sx*(10+d), 7, sz*16), (sx*(13+d), 11, sz*18),
                      (sx*(17+d), 13, sz*20), (sx*(20+d), 14, sz*20))
    for x in span(-22, 22):
        for z in span(-19, 19):
            r = _hex(x, z)
            if r in (8, 9, 19, 20, 21, 22):
                m.put(x, 14, z, WAX if r in (8, 22) else BARK if r == 20 else COPPER)
            if r in (9, 20):
                m.put(x, 13, z, GOLD if r == 9 else SEAM)


def _collar(m):
    """花托下缘的六个榫座。普通版接在开敞的冠架上，首领版直接坐在穹顶上。"""
    for i in range(6):
        for u in (-2, -1, 0, 1, 2):
            _line(m, BARK if u else SEAM, _polar(i, 12, 49, u),
                  _polar(i, 16, 47, u), _polar(i, 21, 47, u))
            _line(m, TRIM if abs(u) == 2 else COPPER, _polar(i, 16, 48, u),
                  _polar(i, 21, 48, u), _polar(i, 25, 49, u))
        for side in SIGNS:
            _line(m, GOLD, _polar(i, 20, 47, 2*side), _polar(i, 19, 47, 5*side),
                  _polar(i, 18, 48, 7*side), _polar(i, 17, 50, 8*side))
        m.put(*_polar(i, 15, 47), LAMP)


def _throne(m):
    """普通版的剖面，朝南的空座落在浅色盘心。四片翅膀从椅背向后掠。"""
    for x in span(-12, 12):
        for z in span(-11, 11):
            r = _hex(x, z)
            if r > 12:
                continue
            m.put(x, 15, z, COPPER if r in (7, 12) else CLAY)
            if r < 11:
                m.put(x, 16, z, SEAM if r == 9 else WAX if r == 10 else TRIM)
            if r < 7:
                m.put(x, 17, z, GOLD if r == 6 else WAX)

    # 六条狭槽从外环对向空座，内端收成六枚嵌进台面的花粉粒。
    for i in range(6):
        for u in (-1, 0, 1):
            _line(m, BARK, _polar(i, 10, 15, u), _polar(i, 20, 15, u))
            _line(m, AMBER if u == 0 else GOLD,
                  _polar(i, 9, 16, u), _polar(i, 20, 16, u))
        _line(m, HONEY, _polar(i, 7, 16), _polar(i, 10, 16))
        m.put(*_polar(i, 6, 17), POLLEN)
        m.put(*_polar(i, 11, 15), LAMP)

    m.box(-3, 18, -4, 3, 18, 1, BARK)
    m.box(-2, 19, -3, 2, 19, 0, SHADOW)
    m.box(-1, 19, -2, 1, 19, 0, RUSSET)
    m.box(-2, 18, 2, 2, 18, 2, 'cut_sandstone_slab', type='bottom')
    for y, width in enumerate((3, 3, 3, 3, 4, 4, 3, 2, 1, 0), 19):
        for x in span(-width, width):
            edge = abs(x) == width
            m.put(x, y, -4, SEAM if edge else BARK)
            if not edge:
                m.put(x, y, -3, TRIM if abs(x) == width-1 else SHADOW)
    for side in SIGNS:
        x = side*3
        m.box(x, 19, -3, x, 20, 1, COPPER)
        m.box(x, 21, -3, x, 21, 0, 'smooth_sandstone_slab', type='bottom')
        m.put(x, 20, 1, CARVED, carving='flower')
        m.put(x, 21, 1, POLLEN)
        _line(m, GOLD, (x, 21, -4), (x+side, 24, -4), (x, 26, -4), (side, 27, -4))
        # 两翅之间留一道楔形天光。每段折面先包边，再用细脉缝合。
        for contour in (
            ((3, 22, 23), (6, 23, 26), (10, 25, 29), (13, 28, 30), (14, 30, 30)),
            ((3, 20, 21), (6, 19, 21), (9, 20, 22), (11, 22, 22)),
        ):
            prev = None
            for u in span(contour[0][0], contour[-1][0]):
                low, high = map(round, _profile(contour, u))
                z = -4-(u-3)//4
                for y in span(low, high):
                    m.put(side*u, y, z, HONEY if y == high-1 else AMBER)
                if prev:
                    _line(m, GOLD, prev[0], (side*u, low, z))
                    _line(m, WAX, prev[1], (side*u, high, z))
                prev = (side*u, low, z), (side*u, high, z)
        _line(m, TRIM, (side*5, 24, -4), (side*9, 26, -5), (side*12, 28, -6))
        m.put(side*9, 27, -5, NECTAR)
    m.put(0, 24, -3, CARVED, carving='diamond')
    m.put(0, 27, -3, LAMP)
    m.put(0, 28, -4, POLLEN)


def _drop(m):
    """花心向下拉出一枚大蜜滴。空心琥珀壳里藏光，只在收腰和滴尖用实蜜。"""
    for y, r in enumerate((0, 2, 3, 4, 5, 5, 5, 4, 3, 3, 2, 1, 1, 2, 3), 32):
        for x in span(-r, r):
            for z in span(-r, r):
                d = x*x+z*z
                if d > (r+.45)**2 or (r >= 3 and (r-1.15)**2 > d):
                    continue
                b = AMBER if z < 0 or x > 1 else HONEY
                if x == -2 and z > 0 and 35 <= y <= 38:
                    b = GLEAM
                if (y <= 33 or y in (43, 44)) and abs(x)+abs(z) <= 1:
                    b = NECTAR
                m.put(x, y, z, b)
    _line(m, HONEY, (0, 33, 0), (0, 42, 0))
    _line(m, AMBER, (0, 45, 0), (0, 46, 0))
    for y in (34, 37, 41):
        m.put(0, y, 0, LAMP)
    for i in range(6):
        _line(m, SEAM, _polar(i, 17, 46), _polar(i, 12, 45), _polar(i, 9, 45),
              _polar(i, 7, 46))
        _line(m, COPPER, _polar(i, 16, 46), _polar(i, 11, 46), _polar(i, 7, 46))
        _line(m, GOLD, _polar(i, 7, 46), _polar(i, 5, 45), _polar(i, 3, 45),
              _polar(i, 2, 43))
        _line(m, WAX, _polar(i, 5, 46, 1), _polar(i, 3, 46, 1), _polar(i, 2, 44, 1))


def _gallery(m):
    """沿六条荷载线分出窄腰双肋。花蜜只从相间的三只花萼垂下。"""
    for i in range(6):
        for height, r, w in ((15, 20, 2), (16, 20, 2), (17, 20, 1),
                             (45, 19, 1), (46, 19, 2)):
            for d in (-1, 0, 1):
                tile = TRIM if height in (17, 45) else COPPER if d == 1 else BARK
                _line(m, tile, _polar(i, r+d, height, -w), _polar(i, r+d, height, w))
        for side in SIGNS:
            for d, b in ((-1, BARK), (0, COPPER), (1, SEAM)):
                _line(m, b, *(_polar(i, r+d, y, u*side) for r, y, u in (
                    (20, 17, 1), (21, 21, 3), (21, 28, 6), (20, 33, 6),
                    (19, 38, 4), (18, 42, 1), (19, 45, 1))))
            _line(m, WAX, *(_polar(i, r, y, u*side) for r, y, u in (
                (20, 17, 0), (21, 22, 2), (21, 28, 5), (20, 34, 5),
                (18, 40, 1), (18, 42, 0))))
            _line(m, GOLD, _polar(i, 20, 34, 6*side), _polar(i, 18, 39, 8*side),
                  _polar(i, 17, 43, 8*side), _polar(i, 19, 46, 4*side))
            _line(m, TRIM, _polar(i, 19, 38, 4*side), _polar(i, 17, 42, 6*side),
                  _polar(i, 17, 45, 7*side))
            _line(m, LAMP, _polar(i, 21, 31, 6*side), _polar(i, 21, 32, 6*side))
        if i % 2 == 0:
            for y, width in enumerate((0, 1, 2, 2, 1, 0, 0, 0, 0, 1, 1, 2), 29):
                _line(m, AMBER, _polar(i, 19, y, -width), _polar(i, 19, y),
                      _polar(i, 19, y, width))
                m.put(*_polar(i, 19, y, -width), HONEY)
            _line(m, GOLD, _polar(i, 19, 40, -2), _polar(i, 18, 42), _polar(i, 19, 40, 2))
            m.put(*_polar(i, 19, 31), LAMP)
            m.put(*_polar(i, 20, 31), NECTAR)


def _diadem(m):
    """首领版的远景区别。六根拱肋的内端各顶一颗琥珀，珠间垂下两道薄金弧。"""
    for i in range(6):
        for side in SIGNS:
            _line(m, SEAM, _polar(i, 20, 53), _polar(i, 20, 55, side*3),
                  _polar(i, 21, 57, side*2), _polar(i, 22, 59))
            _line(m, GOLD, _polar(i, 21, 54, side), _polar(i, 21, 56, side*2),
                  _polar(i, 22, 58, side))
        for y, w in enumerate((1, 2, 2, 1, 0), 54):
            _line(m, HONEY if y >= 56 else AMBER, _polar(i, 20, y, -w),
                  _polar(i, 20, y), _polar(i, 20, y, w))
        m.put(*_polar(i, 20, 56), LAMP)
        m.put(*_polar(i, 22, 59), TIP)
        a, b = _polar(i, 20, 56, 2), _polar((i+1) % 6, 20, 56, -2)
        for lift, tile in ((0, COPPER), (2, GOLD)):
            _line(m, tile, a, *((round(a[0]+(b[0]-a[0])*t), 53+lift+rise,
                                  round(a[2]+(b[2]-a[2])*t))
                                 for t, rise in ((.2, 1), (.5, 0), (.8, 1))), b)


def build():
    always = Model()
    _petals(always)
    _heart(always)
    _collar(always)
    _pedestal(always)
    for i, (sx, sz) in enumerate(ROOTS):
        _pier(always, i)
        _arch(always, i)
        if sz:
            _porch_arch(always, sx, sz)
    for side, (sx, sz) in enumerate(((1, 1), (1, -1), (-1, -1), (-1, 1))):
        _broken_comb(always, side, sx, sz)
        _broken_comb(always, side+4, sx, sz)

    normal = Model()
    _throne(normal)
    _drop(normal)
    _gallery(normal)
    challenge = Model()
    _diadem(challenge)
    return {'always': always, 'normal': normal, 'challenge': challenge}
