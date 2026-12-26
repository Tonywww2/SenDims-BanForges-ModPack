"""深二 · 门瑞欧寺潮生院。只画静态建筑，门口、标记和事件由装配器处理。"""
from math import hypot

from blocks import BEAM, SEA, WOOD, Model, span


ROOMS = {
    'entry': ('mirror_wharf', 'reed_landing'),
    'hall': ('tree_walk', 'release_pool', 'sutra_archive', 'bell_walk',
             'lamp_loft', 'leaf_court'),
    'fight': ('moon_pass', 'stilt_pavilion', 'screen_court'),
    'switch': ('mortise_bay', 'joinery_hall'),
    'side': ('pollen_garden', 'paper_lodge'),
    'core': ('bell_sanctum', 'lantern_sanctum', 'sutra_sanctum'),
}
LABELS = {
    'mirror_wharf': '月门倒塔外埠', 'reed_landing': '乌篷芦花内埠',
    'tree_walk': '跨树回廊', 'release_pool': '双鲤放生池',
    'sutra_archive': '移壁藏经阁', 'bell_walk': '听风侧钟楼',
    'lamp_loft': '飞檐灯阁', 'leaf_court': '落叶院',
    'moon_pass': '交月夹道', 'stilt_pavilion': '悬桩水榭',
    'screen_court': '曲屏射庭', 'mortise_bay': '三榫水榭',
    'joinery_hall': '试拼榫卯室', 'pollen_garden': '授粉育种庭',
    'paper_lodge': '临水晒经庐', 'bell_sanctum': '潮钟内殿',
    'lantern_sanctum': '莲灯内殿', 'sutra_sanctum': '藏经内殿',
}

STRIP = 'integrateddynamics:menril_log_stripped'
SLAB = 'integrateddynamics:menril_slab'
STEP = 'integrateddynamics:menril_planks_stairs'
LEAF = 'integrateddynamics:menril_leaves'
INK = 'deepslate_tiles'
LIP = 'deepslate_tile_slab'
JADE = 'dark_prismarine'
WALL = 'white_concrete'
MILK = 'white_stained_glass'
WATER = 'cyan_stained_glass'
PAVE = 'polished_andesite'
STONE = 'stone_bricks'
FRET = 'chiseled_stone_bricks'
CHALK = 'polished_diorite'
BRONZE = 'orange_terracotta'
PIN = 'waxed_cut_copper_slab'
GLOW = 'shroomlight'
SIGNS = (-1, 1)
FACES = ('south', 'west', 'north', 'east')


class _Bay:
    """局部 +z 指向外墙，-z 朝向庭心。家具和檐口的朝向跟着木构一起转。"""

    def __init__(self, model, x=0, z=0, turn=0):
        self.model, self.x, self.z, self.turn = model, x, z, turn % 4

    def point(self, x, z):
        if self.turn & 1:
            x, z = -z, x
        if self.turn >= 2:
            x, z = -x, -z
        return x + self.x, z + self.z

    def at(self, x, z, turn=0):
        return _Bay(self.model, *self.point(x, z), self.turn + turn)

    def _props(self, props):
        if 'facing' in props:
            props['facing'] = FACES[(FACES.index(props['facing']) + self.turn) % 4]
        if self.turn & 1 and props.get('axis') in ('x', 'z'):
            props['axis'] = 'z' if props['axis'] == 'x' else 'x'
        return props

    def put(self, x, y, z, block, **props):
        x, z = self.point(x, z)
        self.model.put(x, y, z, block, **self._props(props))

    def box(self, x, y, z, X, Y, Z, block, **props):
        x, z = self.point(x, z)
        X, Z = self.point(X, Z)
        self.model.box(x, y, z, X, Y, Z, block, **self._props(props))

    def ring(self, r, y, block, **props):
        for side in range(4):
            self.at(0, 0, side).box(-r, y, r, r - 1, y, r, block, **props)


def _lamp(b, x, y, z, top, light=GLOW):
    """吊顶高度为 top，最低一格为 y。"""
    if y + 2 < top:
        b.box(x, y + 2, z, x, top - 1, z, 'chain', axis='y')
    b.put(x, y + 1, z, light)
    b.put(x, y, z, LIP, type='top')


def _post(b, x, z, h, base=1):
    b.put(x, base, z, FRET)
    b.box(x, base + 1, z, x, h - 1, z, BEAM, axis='y')
    b.put(x, h, z, STRIP, axis='x')


def _sill(b, r, end, high, style, short_bracket=False):
    """门扇位置整片实墙，开孔仅需切外面一层。侧窗看得到相邻庭院。"""
    b.box(-end, 1, r, end, high, r, WALL)
    b.box(-end, 1, r, end, 1, r, STONE)
    b.box(-end, high, r, end, high, r, BEAM, axis='x')
    b.box(-2, 1, r, 2, 5, r, WOOD)
    # 未被拼图选中的开间保持平整，在板壁上嵌一轮水纹。
    for x in span(-2, 2):
        b.put(x, 2 + (x in (-1, 0)), r, JADE)
        b.put(x, 1, r, STRIP, axis='x')
    b.put(0, 4, r, FRET)
    b.box(-3, 6, r, 3, 6, r, STRIP, axis='x')
    for s in SIGNS:
        _post(b, 3*s, r, high)
        # 悬桩水榭的末级踏步在 Y4，檐下短托留出转身的落脚面。
        if not short_bracket:
            b.put(5*s, 6, r - 1, SLAB, type='top')
        b.put(5*s, 7, r - 1, WOOD)
        b.put(2*s, 7, r, SEA)
        b.box(4*s, 2, r, (end - 1)*s, 2, r, WOOD)
        for i in range(5, end):
            # 月洞漏窗、船埠的低窗和楼上的竖长窗。
            edge = i in (5, end - 1)
            low = (2, 3 + edge, 3)[style]
            top = (5, 6 - edge, high - 1)[style]
            b.box(s*i, low, r, s*i, top, r, 'glass' if i % 2 else MILK)
            if style == 2 and i % 3 == 0:
                b.box(s*i, 2, r, s*i, top, r, STRIP, axis='y')
        _post(b, s*end, r, high)


def _deck(b, r):
    b.box(-r, 0, -r, r, 0, r, WOOD)
    b.ring(r, -1, STONE)
    b.ring(r, 0, PAVE)
    for s in SIGNS:
        b.box(s*3, -1, -r, s*3, -1, r, BEAM, axis='z')
        b.box(-r, -1, s*3, r, -1, s*3, BEAM, axis='x')
    # 两条连续石边夹着木桥，接四面任意拼口。中心不用玻璃或台阶。
    for i in range(4):
        side = b.at(0, 0, i)
        side.box(-2, 0, 2, -2, 0, r, JADE)
        side.box(2, 0, 2, 2, 0, r, JADE)
        side.box(-1, 0, r - 1, 1, 0, r, PAVE)
        for z in (2, r - 2):
            for x in (-2, 2):
                side.put(x, 0, z, FRET)
    b.box(-1, 0, -1, 1, 0, 1, PAVE)
    b.put(0, 0, 0, FRET)


def _roof(b, style, short_bracket=False):
    # 下檐不铺满内层。瓦坡每次升高时压在前一圈上，屋内能看到椽条。
    for i in range(4):
        s = b.at(0, 0, i)
        _sill(s, 11, 10, 7, style, short_bracket)
        s.box(-11, 1, 11, -11, 7, 11, BEAM, axis='y')
        s.box(-10, 8, 10, 10, 8, 11, INK)
        s.put(-11, 8, 11, JADE)
        s.box(-9, 8, 9, 9, 8, 9, STRIP, axis='x')
        for x in (-9, -3, 3, 9):
            s.box(x, 8, 8, x, 8, 10, BEAM, axis='z')
        # 角梁抬起，瓦当挑出。每角只由一面生成。
        s.box(9, 9, 11, 11, 9, 11, JADE)
        s.box(11, 9, 9, 11, 9, 11, JADE)
        s.put(11, 10, 11, LIP, type='bottom')
        s.put(10, 8, 10, GLOW)
        s.box(9, 7, 10, 10, 7, 10, WOOD)

    for x in span(-9, 9):
        for z in span(-9, 9):
            a, c = abs(x), abs(z)
            d = max(a, c)
            if style == 0:  # 长脊歇山，船埠与工房
                d = max(a - 3, c)
                y = 9 + (d <= 6) + (d <= 3) + (d == 0)
                tile = JADE if d in (0, 8) or a - 3 == c else INK
            elif style == 1:  # 采光庭，天井用玻璃封顶
                y = 9 + (d <= 7) + (d <= 6)
                tile = JADE if d == 7 else INK
                if d < 6:
                    tile = STRIP if a == 3 or c == 3 else 'glass'
            else:  # 重檐，上层有一圈亮窗
                y = 9 + (d <= 7) + (d <= 6) + (d <= 5)
                tile = JADE if d == 6 or a == c else INK
                if d == 7:
                    tile = BEAM if min(a, c) in (3, 7) else MILK
            b.put(x, y, z, tile)
            if d in ((0, 3, 6) if style == 0 else (5, 6, 7)):
                if style == 1 and d == 5:
                    continue
                b.put(x, y - 1, z, WOOD if d == 7 else INK)
    if style == 0:
        for s in SIGNS:
            b.box(s*4, 11, 0, s*5, 11, 0, JADE)
            b.box(s*4, 12, 0, s*5, 12, 0, LIP, type='bottom')
    elif style == 1:
        b.ring(6, 12, LIP, type='bottom')
    else:
        b.ring(5, 11, STRIP)
        b.ring(4, 12, JADE)
        for s in SIGNS:
            b.box(-5, 11, s*3, 5, 11, s*3, BEAM, axis='x')


def _pool(b, w, d):
    """薄层镜水，灯、鱼和纹理都嵌在玻璃下方。"""
    for x in span(-w, w):
        for z in span(-d, d):
            edge = abs(x) == w and abs(z) == d
            if edge:
                b.put(x, 0, z, FRET)
            else:
                ripple = (2*x + z + z*z) % 7
                b.put(x, -1, z, JADE if ripple < 5 else 'prismarine')
                b.put(x, 0, z, WATER if ripple else 'light_blue_stained_glass')
    b.put(0, -1, -d, SEA)


def _moon(b, large=False, tall=False):
    """穿墙圆洞，圆弧以递进的立柱和过梁相接，下端留实底。"""
    if large:
        widths = (2, 3, 4, 4, 4, 4, 3, 2, 0)
    elif tall:
        widths = (1, 2, 2, 2, 2, 2, 1, 0)
    else:
        widths = (1, 2, 2, 2, 1, 0)
    r = max(widths) + 1
    for y, w in enumerate(widths, 1):
        for s in SIGNS:
            b.box(s*(w + 1), y, 0, s*r, y, 0, WALL)
            b.put(s*(w + 1), y, 0, JADE)
    h = len(widths)
    b.box(-1, h, 0, 1, h, 0, JADE)
    b.box(-r, h + 1, 0, r, h + 1, 0, INK)
    for s in SIGNS:
        b.put(s*r, 1, 0, FRET)
        b.put(s*r, h + 2, 0, LIP, type='bottom')
        if not large:
            b.put(s*r, h, -1, SLAB, type='top')


def _boat(b, roof):
    # 宽三长七的平底船，翘首、舷板、跳板与船舱分开。
    b.box(0, 1, -3, 0, 1, 3, 'spruce_planks')
    for s in SIGNS:
        b.box(s, 1, -2, s, 1, 2, 'dark_oak_slab', type='top')
        b.put(0, 2, s*3, 'spruce_stairs', facing='south' if s > 0 else 'north')
        b.put(s, 2, -2, 'spruce_slab', type='bottom')
        if roof:
            b.box(s, 2, 0, s, 2, 2, 'dark_oak_planks')
            b.box(s, 3, 0, s, 3, 2, 'deepslate_tile_stairs',
                  facing='west' if s > 0 else 'east')
    if roof:
        b.box(0, 3, 0, 0, 3, 2, INK)
        b.put(0, 3, 1, GLOW)
    else:
        b.box(-1, 2, 1, 1, 2, 1, 'spruce_slab', type='bottom')
        b.put(0, 2, -1, 'hay_block', axis='x')
    b.box(2, 1, -1, 3, 1, -1, SLAB, type='bottom')


def _tower(b, v):
    # 玻璃背后下三格是倒悬的檐和刹尖，上三格是立着的塔，横向水线共用。
    _pool(b, 3, 3)
    b.box(-2, 1, -1, 2, 3, -1, WATER)
    for sign in SIGNS:
        b.put(0, 4 + sign, 0, MILK)
        b.put(0, 4 + sign, 1, GLOW if sign > 0 else SEA)
        b.box(-2, 4 + 2*sign, 0, 2, 4 + 2*sign, 1, INK if sign > 0 else JADE)
        for s in SIGNS:
            b.put(s, 4 + sign, 0, STRIP, axis='y')
            b.put(s*2, 4 + 3*sign, 0, LIP, type='bottom' if sign > 0 else 'top')
        b.put(0, 4 + 3*sign, 0, BRONZE if sign > 0 else 'cyan_terracotta')
    b.box(-2, 4, -1, 2, 4, 1, JADE)
    b.box(-2, 4, -1, 2, 4, -1, 'light_blue_stained_glass')
    b.box(-1, 1, 2, 1, 4, 2, 'cyan_terracotta')
    b.put(0, 8, 0, PIN, type='bottom')
    for x in (-2, 2):
        b.put(x, -1, -2, SEA if v == 1 else CHALK)
    if v == 2:
        b.box(-3, 1, -2, -3, 1, 2, 'mossy_stone_bricks')
        b.put(-3, 2, 1, 'moss_block')


def _quay(b, v):
    # 系缆短桩与收起的帆布，长埠、短埠和双泊位。
    end = (2, 0, 3)[v]
    b.box(-3, 0, -3, 3, 0, end, 'spruce_planks')
    for x in (-3, 3):
        b.box(x, -1, end, x, 1, end, BEAM, axis='y')
        b.put(x, 2, end, SLAB, type='bottom')
    b.box(-2, 1, -2, 0, 1, -2, 'hay_block', axis='x')
    if v != 0:
        b.put(-2, 2, -2, 'white_wool')
        b.box(2, 1, -3, 2, 1, -1, 'stripped_spruce_log', axis='z')
    if v != 1:
        _post(b, -3, -2, 4)
        _post(b, 3, -2, 4)
        b.box(-3, 4, -2, 3, 4, -2, BEAM, axis='x')
        b.box(-2, 4, -1, 2, 4, 0, 'light_gray_wool')
        b.box(-2, 3, 0, 2, 3, 0, 'cyan_wool')
        _lamp(b, 2, 2, -2, 4)


def _entry(b, kind, v):
    if kind == 'mirror_wharf':
        # 室外在局部南侧，转向后让入口斜视线穿过月门正对塔身。
        b = b.at(0, 0, 2)
        _moon(b.at(6, 3), tall=True)
        _tower(b.at(7, 7), v)
        _pool(b.at(-6, 6), 3, 3)
        _boat(b.at(-6, 6, 1 if v == 1 else 0), v == 2)
        _quay(b.at(-6, -6, 2 if v == 1 else 0), v)
        _pool(b.at(7, -6), 3, 3)
        b.box(4, 0, -6 - v, 6, 0, -3, 'spruce_planks')
        for x in (4, 6):
            b.box(x, -1, -7 - v, x, 1, -7 - v, BEAM, axis='y')
            b.put(x, 2, -7 - v, SLAB, type='bottom')
        _lamp(b, 9, 4, -4, 9, SEA)
    else:
        for s in SIGNS:
            q = b.at(6*s, 6*s, 0 if s > 0 else 2)
            _pool(q, 3, 3)
            _boat(q.at(0, 0, 1 if v == 2 and s < 0 else 0), s > 0 or v == 1)
            p = b.at(-6*s, 6*s, 1 if s > 0 else 3)
            _quay(p, (v + s) % 3)
            # 收帆的高桅与码头横枋相系。
            p.box(-3, 1, 3, -3, 7, 3, STRIP, axis='y')
            p.box(-3, 6, 3, 1, 6, 3, STRIP, axis='x')
            p.box(-2, 5, 3, 0, 5, 3, 'white_wool')
            p.box(-2, 3 + v, 3, -2, 4 + v, 3, 'cyan_wool')
            _lamp(p, 1, 3 + (v == 0), 3, 6)


def _tree(b, v, autumn=False, bridge=False):
    """根盘有几处探出卵石滩，分杈上方用小片不规则树冠，不跨过轴线。"""
    for x, z, n in ((-1, 0, 2), (1, 0, 1), (0, 1, 2), (0, -1, 1)):
        b.box(x, 1, z, n*x, 1, n*z, BEAM, axis='x' if x else 'z')
        b.put(x, 2, z, 'mossy_cobblestone' if z else BEAM)
    b.box(0, 1, 0, 0, 4, 0, BEAM, axis='y')
    b.box(0, 4, 0, 1, 4, 0, BEAM, axis='x')
    b.box(1, 5, 0, 1, 7, 0, BEAM, axis='y')
    for n, (x, y, z) in enumerate(((-2, 4 + (v == 1), -1), (1, 5, 2),
                                    (2, 6, -2), (0, 7, 0))):
        pivot = 0 if y <= 4 else 1
        b.box(pivot, y, 0, x, y, 0, BEAM, axis='x')
        if z:
            b.box(x, y, 0, x, y, z, BEAM, axis='z')
        for dx in span(-2, 2):
            for dz in span(-2, 2):
                dist = dx*dx + dz*dz
                if dist > 4 + ((n + v) % 2) or max(abs(x + dx), abs(z + dz)) > 3:
                    continue
                if bridge and (x + dx > 1 or z + dz < -1):
                    continue
                for dy in ((1, 2) if dist <= 1 and y <= 6 else (1,)):
                    color = 'azalea_leaves' if autumn else LEAF
                    if autumn and (dx + 2*dz + n + v) % 4 == 0:
                        color = 'flowering_azalea_leaves'
                    b.put(x + dx, y + dy, z + dz, color, persistent='true')
    b.put(-2, 3 + (v == 1), -1, GLOW)


def _stairs(b, start, h, width=2):
    for i in range(h):
        z = start + i
        if i:
            b.box(0, 1, z, width - 1, i, z, WOOD)
        b.box(0, i + 1, z, width - 1, i + 1, z, STEP, facing='south')


def _walk(b, v, tree=False):
    # 两端各留六格起步，十字上方整段桥底都在 y=6。
    if tree:
        _tree(b.at(7, -4, 2), v, bridge=True)
    b.box(3, 6, -4, 9, 6, 4, WOOD)
    for z in (-4, 4):
        for x in (4, 9):
            _post(b, x, z, 6)
        b.box(3, 6, z, 9, 6, z, BEAM, axis='x')
    # 内侧栏板从双列楼梯的落脚面之后起步。
    b.box(3, 7, -2, 3, 7, 3, SLAB, type='bottom')
    b.box(9, 7, -3, 9, 7, 3, SLAB, type='bottom')
    _stairs(b.at(3, 0), -9, 6)
    if tree:
        b.put(6, 6, -4, BEAM, axis='y')
    if v == 0:
        _stairs(b.at(7, 0, 2), -9, 6)
    elif v == 1:
        b.box(3, 6, 5, 8, 6, 7, WOOD)
        b.box(5, 7, 7, 8, 7, 7, SLAB, type='bottom')
        b.put(8, 7, 7, SEA)
    else:
        b.box(3, 6, 5, 5, 6, 7, SLAB, type='top')
        b.box(4, 7, 7, 5, 7, 7, 'spruce_slab', type='bottom')
        b.put(8, 7, 4, SEA)
    _lamp(b, 4, 3, 3, 6, SEA)
    _lamp(b, 8, 3, -3, 6)


def _garden(b, v):
    # 白砂耙纹、三山石与靠石的坐板。
    for x in span(-3, 3):
        for z in span(-3, 3):
            ring = int(hypot(x + 1, z - 1) + 0.5)
            b.put(x, 0, z, 'calcite' if ring % 2 else CHALK)
    for x, z, h in ((-1, 1, 3), (0, 2, 2), (2, v - 2, 1), (-2, 0, 1)):
        b.box(x, 1, z, x, h, z, 'tuff')
        b.put(x, h + 1, z, 'mossy_cobblestone_slab', type='bottom')
    b.box(-2, 1, -3, 1, 1, -3, SLAB, type='bottom')
    b.put(-2, 1, 2, SEA)


def _pool_view(b, v):
    _pool(b, 3, 3)
    # 朱背白尾双鲤，视线自高廊穿过玻璃。
    for n in range(2):
        f = b.at(0, 0, 2*n + v)
        for x, z in ((-2, 1), (-1, 0), (-2, 0), (-1, -1), (0, -2), (1, -2)):
            f.put(x, -1, z, 'orange_concrete' if x + z == -2 else WALL)
            f.put(x, 0, z, 'light_blue_stained_glass')
    for x, z in (((2, 2), (-3, -1)), ((3, 1), (2, 2), (0, 3)), ((-2, 2),))[v]:
        b.put(x, 0, z, 'green_terracotta')
        b.put(x, 1, z, 'brick_slab', type='bottom')


def _desk(b, v):
    b.box(-2, 1, 0, 2, 1, 0, SLAB, type='top')
    for x in (-2, 2):
        b.put(x, 1, 0, BEAM, axis='y')
    b.box(-1, 2, 0, 0, 2, 0, 'smooth_sandstone_slab', type='bottom')
    b.put(1, 2, 0, 'polished_blackstone_slab', type='bottom')
    b.put(-2, 2, 0, GLOW)
    for x in ((-1, 1), (0,), (-2, 0, 2))[v]:
        b.put(x, 1, -2, STEP, facing='north')


def _shelf(b, height, empty=False):
    for x in (-2, 2):
        b.box(x, 1, 0, x, height, 0, STRIP, axis='y')
    b.box(-1, 1, 0, 1, 1, 0, WOOD)
    for y in range(2, height):
        if empty:
            if y % 2:
                b.box(-1, y, 0, 1, y, 0, 'smooth_stone_slab', type='bottom')
        else:
            b.box(-1, y, 0, 1, y, 0, 'bookshelf')
    b.box(-2, height, 0, 2, height, 0, BEAM, axis='x')


def _archive(b, v):
    # 拖槽从完整的书墙延伸到错开的半扇书架。背后只剩银色空托。
    for s in SIGNS:
        bay = b.at(s*6, 0)
        _shelf(bay.at(0, 10), 6, True)
        _shelf(bay.at(0, -10), 5)
        bay.box(-2, 0, 4, 2, 0, 4, PAVE)
        bay.box(s*2, 0, 4, s*2, 0, 9, STRIP, axis='z')
        if (s < 0 and v != 2) or (s > 0 and v == 1):
            _shelf(bay.at(s*3, 6, 1), 5)
            bay.put(s, 0, 7, SEA)
        else:
            _shelf(bay.at(s, 5), 4 + (v == 0))
        _desk(bay.at(0, -6, 2 if v == 1 else 0), (v + s) % 3)
        bay.box(s*3, 2, -9, s*3, 3 + v, -9, 'bookshelf')
        bay.put(s*3, 1, -9, WOOD)
        _lamp(bay, -s*2, 4, 7, 9, SEA)


def _bell(b, bottom, top):
    # 悬钟用陶胎和斑驳的绿锈表现铸纹，只在钟钮嵌真铜。
    for s in SIGNS:
        b.box(-1, bottom, s, 1, bottom, s, JADE)
        b.put(s, bottom, 0, JADE)
    b.box(-1, bottom + 1, -1, 1, bottom + 1, 1, 'yellow_terracotta')
    b.put(0, bottom + 1, 0, GLOW)
    for s in SIGNS:
        b.put(s, bottom + 1, 0, BRONZE)
        b.put(0, bottom + 1, s, BRONZE)
    b.put(0, bottom + 2, 0, 'waxed_cut_copper')
    if bottom + 3 < top:
        b.box(0, bottom + 3, 0, 0, top - 1, 0, 'chain', axis='y')


def _loft(b, kind, v):
    _walk(b, v, kind == 'tree_walk')
    if kind == 'tree_walk':
        _garden(b.at(-6, 6, v), v)
        _pool_view(b.at(-6, -6), v)
        for x, z in ((-4, -2), (-5, 3), (-6, -3), (-3, 6)):
            b.put(x, 0, z, 'moss_block')
    elif kind == 'bell_walk':
        # 钟、悬木和跨枋，廊上能看见钟钮，廊下能看见钟腹。
        _post(b, -6, 3, 7)
        _post(b, -6, 9, 7)
        b.box(-6, 7, 3, -6, 7, 9, BEAM, axis='z')
        _bell(b.at(-6, 6), 2 + (v == 2), 7)
        b.box(-10, 3 + (v == 2), 6, -8, 3 + (v == 2), 6, STRIP, axis='x')
        b.box(-10, 7, 6, -6, 7, 6, BEAM, axis='x')
        for x in (-10, -8):
            b.box(x, 4 + (v == 2), 6, x, 6, 6, 'chain', axis='y')
        _desk(b.at(-6, -6, v), v)
    else:
        # 挂灯随廊层次递升，槽内地灯照出另一条回路。
        for j, z in enumerate((-7, -3, 3, 7)):
            b.box(-10, 7, z, -3, 7, z, BEAM, axis='x')
            _post(b, -10, z, 7)
            for i, x in enumerate((-8, -6, -4)):
                bottom = 2 + (i + j + v) % 4
                _lamp(b, x, max(4, bottom) if z < 0 else bottom, z, 7, SEA if i == v else GLOW)
        _pool(b.at(-6, 6), 2, 3)
        _desk(b.at(-6, -5), v)


def _hall(b, kind, v):
    if kind == 'sutra_archive':
        _archive(b, v)
    elif kind in ('tree_walk', 'bell_walk', 'lamp_loft'):
        _loft(b, kind, v)
    elif kind == 'release_pool':
        for s in SIGNS:
            _pool_view(b.at(s*6, s*6), (v + s) % 3)
        _garden(b.at(-6, 6, v), v)
        if v == 2:
            _tree(b.at(6, -6), v)
        else:
            _moon(b.at(6, -5 - 2*v, v))
            _desk(b.at(6, -9 + 6*v, 2 if v == 0 else 0), v)
    else:
        _tree(b.at(-6, 6, v), v, True)
        _garden(b.at(6, -6, v), v)
        _desk(b.at(-6, -6, v), v)
        if v == 1:
            _moon(b.at(6, 6, 1))
        else:
            _tree(b.at(6, 6, 2), 2 - v)
        for i, (x, z) in enumerate(((-9, 4), (-7, 3), (-5, 6), (-4, 4),
                                     (-4, 2), (-6, 5), (-3, 3), (5, 8), (7, 9))):
            b.put(x, 0, z, 'moss_block' if i % 3 else 'yellow_terracotta')


def _screen(b, length, h=4):
    """有实心背板的折屏。亮色浪头随屏宽变化，背面留绕行动线。"""
    for x in range(length):
        if x in (0, length - 1):
            _post(b, x, 0, h)
        else:
            b.put(x, 1, 0, WOOD)
            b.box(x, 2, 0, x, h - 1, 0, WALL)
            b.put(x, 2 + (x % 3 == 1), 0, 'cyan_terracotta')
            b.put(x, h, 0, BEAM, axis='x')
    b.put(0, h + 1, 0, LIP, type='bottom')
    b.put(length - 1, h + 1, 0, LIP, type='bottom')


def _fight(b, kind, v):
    # 只在四块 6×6 侧场做掩体，中央双轴各净宽九格。
    for i in range(4):
        q = b.at(0, 0, i)
        n = ((0, 1, 0, 1), (2, 0, 1, 0), (1, 2, 2, 0))[v][i]
        if kind == 'moon_pass':
            # 侧洞紧贴外墙，内缘在第五格。交错的墙尾给贴身突进留转角。
            gate = q.at(7, 5 + n, 0) if n != 2 else q.at(7, 7, 1)
            for y, w in enumerate((0, 1, 1, 1, 0), 1):
                for s in SIGNS:
                    gate.box(s*(w + 1), y, 0, s*2, y, 0, JADE)
            gate.box(-2, 6, 0, 2, 6, 0, JADE)
            gate.box(-2, 7, 0, 3, 7, 0, INK)
            gate.box(3, 1, 0, 3, 6, 0, WALL)
            gate.box(-2, 1, 1, -2, 2 + n, 1, STONE)
            gate.put(0, 6, 0, SEA)
            q.put(6, 0, 8, FRET)
        elif kind == 'stilt_pavilion':
            _pool(q.at(7, 7), 2, 2)
            if n == 2:
                _post(q, 6, 7, 7)
                _post(q, 9, 7, 7)
                q.box(6, 7, 7, 9, 7, 7, BEAM, axis='x')
                _lamp(q, 8, 4, 7, 7)
                continue
            for x in (5 + n, 10):
                for z in (6, 10):
                    _post(q, x, z, 4)
            q.box(5 + n, 4, 6, 10, 4, 10, WOOD)
            q.box(5 + n, 4, 6, 10, 4, 6, BEAM, axis='x')
            q.box(5 + n, 5, 7, 5 + n, 5, 9, SLAB, type='bottom')
            _lamp(q, 10, 2, 8, 4, SEA)
            if n == 0:
                _stairs(q.at(6, 5, 3), 0, 4, 1)
                q.put(10, 4, 5, WOOD)
            else:
                _screen(q.at(6, 9), 3, 3)
                _stairs(q.at(5, 6), 0, 4, 1)
                q.put(5, 4, 10, WOOD)
        else:
            if n == 2:
                _screen(q.at(6, 8), 5, 5)
                q.box(6, 1, 9, 6, 3, 10, WOOD)
                _lamp(q, 8, 4, 7, 9, SEA)
            else:
                _screen(q.at(5 + n, 6 + n), 4 + n)
                _screen(q.at(5 + n, 7 + n, 1), 3, 3 + n)
                q.put(8, 0, 8 + n, SEA)


# 钟的裙边、灯的菱框和经卷的两根轴。高处看投影，低处看榫面。
_TENONS = (
    ('..#..', '.###.', '.###.', '#####', '..#..'),
    ('..#..', '.#.#.', '#...#', '.#.#.', '..#..'),
    ('#...#', '#####', '#...#', '#####', '#...#'),
)


def _inlay(b, n):
    for row, line in enumerate(_TENONS[n]):
        for col, ch in enumerate(line):
            tile = CHALK if ch == '#' else JADE
            if col == row == 2:
                tile = SEA if ch == '#' else 'prismarine'
            b.put(col - 2, 0, row - 2, tile)


def _joinery(b, kind, v):
    # 三道榫都露出轮廓；哪个归位由装配器按本次终阁决定。
    for n in range(3):
        q = b.at(0, 0, n)
        bay = q.at(6, 9)
        wet = kind == 'mortise_bay'
        if wet:
            _pool(q.at(6, 6), 3, 3)
        else:
            q.box(3, 0, 3, 9, 0, 9, 'spruce_planks')
        _inlay(q.at(6, 5), n)
        for s in SIGNS:
            _post(bay, s*3, 0, 7)
            bay.box(s*3, 1, -2, s*3, 1, 1, STONE)
            bay.put(s*3, 2, -2, PIN, type='bottom')
        bay.box(-3, 7, 0, 3, 7, 0, STRIP, axis='x')
        bay.box(-2, 1, 0, 2, 1, 0, FRET)
        bay.box(-2, 2, 1, 2, 6, 1, WOOD if wet else STRIP)
        for row, line in enumerate(_TENONS[n]):
            for col, ch in enumerate(line):
                if ch == '#':
                    bay.put(col - 2, 6 - row, 0, CHALK)
                elif row == 2:
                    bay.put(col - 2, 4, 1, SEA)
        if (v + n) % 3 == 0:
            bay.box(-3, 7, -1, 3, 7, -1, JADE)
            _lamp(bay, 2, 4, -1, 7)
        elif (v + n) % 3 == 1:
            bay.box(3, 1, -6, 3, 1, -3, SLAB, type='bottom')
            bay.put(3, 0, -5, SEA)
        else:
            bay.box(-3, 1, -6, -3, 2, -4, 'stripped_spruce_log', axis='z')
            bay.put(-3, 3, -5, GLOW)
    work = b.at(6, -6, v)
    if kind == 'mortise_bay':
        _moon(work)
        work.box(-2, 1, 3, 2, 1, 3, SLAB, type='bottom')
    else:
        _desk(work, v)
        # 并排的榫料，一段留肩，一段已切槽。
        work.box(-3, 1, 3, 2, 1, 3, BEAM, axis='x')
        work.box(-3, 2, 3, -1, 2, 3, STRIP, axis='x')
        work.box(1, 2, 3, 2, 2, 3, STRIP, axis='x')
        work.put(0, 2, 3, PIN, type='bottom')


def _bloom(b, color, height):
    b.box(0, 1, 0, 0, height - 1, 0, 'green_terracotta')
    b.put(0, height, 0, 'yellow_wool')
    for i in range(4):
        petal = b.at(0, 0, i)
        petal.put(0, height, 1, color)
        if i % 2:
            petal.put(0, height - 1, 1, 'flowering_azalea_leaves', persistent='true')
        else:
            petal.put(0, height + 1, 1, 'pink_stained_glass')


def _pollen(b, v):
    # 从授粉架到有花粉落点的花床。只有一块普通蜜脾，无巢、蜂或蜂具。
    for i, color in enumerate(('pink_wool', 'white_wool', 'orange_wool')):
        q = b.at(0, 0, i)
        q.box(4, 0, 4, 9, 0, 9, 'moss_block')
        for x in (3, 10):
            q.box(x, 1, 4, x, 1, 9, 'mossy_stone_brick_slab', type='bottom')
            _post(q, x, 8, 6)
        q.box(3, 6, 8, 10, 6, 8, BEAM, axis='x')
        for x in (4, 6, 8, 10):
            q.box(x, 6, 6, x, 6, 9, SLAB, type='top')
            q.put(x, 5, 9, 'flowering_azalea_leaves', persistent='true')
        j = (i + v) % 3
        _bloom(q.at(5 + j, 5), color, 2 + (j == 2))
        _bloom(q.at((8, 5, 8)[j], 8), ('white_wool', 'pink_wool', color)[j], 3)
        q.put(4 + j, 0, 4, 'yellow_wool')
        q.put(4 + j, 0, 3, 'yellow_terracotta')
        _lamp(q, 9, 3, 8, 6)
    work = b.at(6, -6, v)
    _desk(work, v)
    _shelf(work.at(0, 3), 4, True)
    work.put(-1, 2, 3, 'honeycomb_block')
    work.put(-3, 0, 1, SEA)
    work.put(-2, 0, 1, 'yellow_wool')


def _paper(b, v):
    for i in range(3):
        q = b.at(0, 0, i)
        j = (v + i) % 3
        if not i:
            _pool(q.at(6, 6), 3, 3)
        for x in (3, 9):
            _post(q, x, 5 + j, 6)
            q.box(x, 1, 4 + j, x, 1, 6 + j, WOOD)
        q.box(3, 6, 5 + j, 9, 6, 5 + j, BEAM, axis='x')
        for x in (4, 5, 7, 8):
            if j == 2 and x > 6:
                continue
            y = 2 if x < 6 else 3
            q.box(x, y + 1, 5 + j, x, 5, 5 + j, 'white_wool')
            q.put(x, y, 5 + j, ('light_blue_wool', 'light_gray_wool', WALL)[i])
        _lamp(q, 6, 3, 5 + j, 6, SEA if not i else GLOW)
        if j == 0:
            q.box(4, 1, 9, 7, 1, 9, 'bone_block', axis='z')
        else:
            q.box(4, 1, 3, 6, 1, 3, SLAB, type='bottom')
    _desk(b.at(6, -6, v), v)
    _shelf(b.at(6, -10), 4)


def _crown(b, n, v):
    # 吊顶构件都在八格以上，地面只借投影，不设台阶或吊索。
    if n == 0:
        _bell(b, 9, 12)
        b.ring(1, 8, BRONZE)
        b.ring(2, 8, 'dark_prismarine_slab', type='top')
        for s in SIGNS:
            b.box(3*s, 9, -2, 3*s, 9, 2, STRIP, axis='z')
            for z in (-2, 2):
                b.box(3*s, 10, z, 3*s, 11, z, 'chain', axis='y')
    elif n == 1:
        b.box(-1, 9, -1, 1, 11, 1, MILK)
        b.box(0, 8, 0, 0, 10, 0, GLOW)
        b.ring(1, 8, 'dark_prismarine_slab', type='top')
        for i in range(4):
            q = b.at(0, 0, i)
            q.box(-1, 9, 2, 1, 9, 2, JADE)
            q.box(-1, 10, 2, 1, 10, 2, 'pink_stained_glass')
            q.put(0, 10, 3, SEA)
            q.put(0, 11, 3, 'pink_stained_glass')
    else:
        for s in SIGNS:
            b.box(-3, 10, 3*s, 3, 10, 3*s, BEAM, axis='x')
            b.box(3*s, 10, -2, 3*s, 10, 2, BEAM, axis='z')
            b.box(s*2, 9, -2, s*2, 9, 2, 'bone_block', axis='z')
            b.box(s, 9, -2, s, 9, 2, 'smooth_sandstone_slab', type='top')
            b.box(0, 9, -2, 0, 9, 2, STRIP, axis='z')
            for x in (-2, 2):
                b.put(x, 9, s*3, BRONZE)
                b.put(x, 8, s*3, PIN, type='top')
        _lamp(b, 0, 8, 0, 12)
    for i in range(4):
        q = b.at(0, 0, i)
        _lamp(q, -3, 8 + ((i + v) % 2), 3, 11, SEA if n == 1 else GLOW)


def _core(b, kind, v):
    n = ROOMS['core'].index(kind)
    _crown(b, n, v)
    # 净地 17×17。前屏与外墙隔一格，能从背后切掉一翼的射界。
    for i in range(4):
        q = b.at(0, 0, i)
        j = ((0, 1, 0, 1), (1, 1, 2, 0), (2, 0, 2, 2))[v][i]
        _screen(q.at(5, 9), 4 - (j == 2), 4 + (j == 1))
        q.put(6 + j, 0, 10, SEA)
        if n == 0:
            for x in range(-9, -4, 2):
                q.box(x, 1, 10, x, 1 + (x == -7) + j, 10, STRIP, axis='y')
                q.put(x, 2 + (x == -7) + j, 10, JADE)
            q.box(-9, 7, 10, -5, 7, 10, BEAM, axis='x')
            _lamp(q, -6, 4 + (j == 1), 10, 7)
        elif n == 1:
            q.box(-9, 7, 10, -5, 7, 10, BEAM, axis='x')
            for k, x in enumerate((-9, -7, -5)):
                _lamp(q, x, 2 + (k + j) % 3, 10, 7, SEA if k == j else GLOW)
                q.put(x, 1, 10, 'dark_prismarine_slab', type='bottom')
        else:
            _shelf(q.at(-7, 10), 4 + j, j == 1)
            q.put(-10, 1, 10, WOOD)
            q.put(-10, 2, 10, GLOW)
        if j == 2:
            q.box(-7, 1, 9, -5, 1, 9, SLAB, type='bottom')
        q.box(-3, 0, 8, 3, 0, 8, PAVE)
        q.put(0, 0, 8, FRET)
        for x in (-4, 4):
            q.put(x, 0, 8, JADE)
    # 重檐内脊只缺一片瓦，以无色玻璃封雨。正下方的池底石榫同形。
    b.put(4, 12, 4, 'glass')
    _inlay(b.at(4, 4), n)
    for i in range(1, 4):
        q = b.at(0, 0, i)
        q.box(3, 0, 3, 5, 0, 5, PAVE)
        q.put(4, 0, 4, FRET)


def build(kind, variant):
    if kind not in LABELS or variant not in (0, 1, 2):
        raise ValueError((kind, variant))
    model = Model()
    b = _Bay(model)
    if kind in ROOMS['core'] or kind in ('bell_walk', 'lamp_loft', 'sutra_archive'):
        style = 2
    elif kind in ROOMS['entry'] or kind in ('paper_lodge', 'joinery_hall', 'screen_court'):
        style = 0
    else:
        style = 1
    _deck(b, 11)
    _roof(b, style, short_bracket=kind == 'stilt_pavilion')
    for i in range(4):
        q = b.at(0, 0, i)
        q.put(2, 0, 4, SEA)
        q.put(-2, 0, 4, FRET)
    if kind in ROOMS['entry']:
        _entry(b, kind, variant)
    elif kind in ROOMS['hall']:
        _hall(b, kind, variant)
    elif kind in ROOMS['fight']:
        _fight(b, kind, variant)
    elif kind in ROOMS['switch']:
        _joinery(b, kind, variant)
    elif kind == 'pollen_garden':
        _pollen(b, variant)
    elif kind == 'paper_lodge':
        _paper(b, variant)
    else:
        _core(b, kind, variant)
    return model


def _duel_floor(b):
    # 内外两股水流在剑庭石心分开。所有颜色都是平整的实方块。
    for x in span(-15, 15):
        for z in span(-15, 15):
            r = hypot(x, z)
            if r < 2.5:
                tile = PAVE if x or z else FRET
            elif r < 3.3:
                tile = CHALK
            elif r < 11.7:
                # 两道首尾相接的半圆，沿白沫细线接成 S 形。
                curve = hypot(x, abs(z) - 6)
                dark = (x < 0) if curve > 6 else (z > 0)
                tile = JADE if dark else 'smooth_stone'
                if abs(curve - 6) < .55 and x*z >= 0:
                    tile = 'prismarine_bricks' if dark else CHALK
                eye = hypot(x, abs(z) - 7)
                if eye <= 1.5:
                    tile = (PAVE if dark else JADE) if eye else SEA
                if (abs(x), abs(z)) == (7, 3):
                    tile = SEA
            elif r < 12.6:
                tile = CHALK
            elif r < 13.5:
                tile = INK
            elif r < 14.5:
                tile = FRET if min(abs(x), abs(z)) in (0, 7) else PAVE
            else:
                tile = STONE if max(abs(x), abs(z)) < 15 else WOOD
            b.put(x, 0, z, tile)
    for i in range(4):
        q = b.at(0, 0, i)
        q.box(-2, 0, 15, 2, 0, 23, PAVE)
        for s in SIGNS:
            q.box(s*3, 0, 15, s*3, 0, 23, JADE)
            q.box(s*4, 0, 16, s*4, 0, 23, STRIP, axis='z')
            for z in (16, 20, 23):
                q.put(s*3, 0, z, FRET)
            for x, z in ((5, 13), (10, 10), (14, 6)):
                q.put(s*x, 0, z, SEA)
        for x in (7, 11, 15):
            q.box(x, -1, 15, x, -1, 23, BEAM, axis='z')


def _blade_moon(b, flip):
    """月门上方的月轮和斜刃。刀镡、刀背、刃线分三层，轮廓可从对门读出。"""
    for x in span(-5, 5):
        for dy in span(-5, 5):
            r = hypot(x, dy)
            tile = INK if r > 5.3 else JADE if r > 4.5 else MILK
            b.put(x, 15 + dy, 16, tile)
            if r <= 4.5:
                back = SEA if (abs(x), abs(dy)) in ((3, 0), (0, 3), (2, 2)) else WALL
                b.put(x, 15 + dy, 17, back)
    # 向上弯的单刃，末端露出一格刀尖。
    for n, x in enumerate((-4, -3, -2, -1, 0, 1, 2, 3, 3, 4)):
        y = 11 + n
        if n <= 2:
            b.put(flip*x, y, 15, STRIP if n == 1 else BRONZE, axis='y')
            if n < 2:
                b.put(flip*(x + 1), y, 15, BEAM, axis='x')
        else:
            b.put(flip*x, y, 15, INK)
            b.put(flip*(x - 1), y, 15, CHALK)
    for k in (-1, 0, 1):
        b.put(flip*(-2 + k), 13 - k, 15, 'yellow_terracotta')
    b.put(-2*flip, 13, 15, PIN, type='top')


def _gallery(q, s):
    # 登楼梯占两列，梯后还有两格落脚面。台下另一条路绕到柱后。
    for a, c in ((7, 11), (14, 15)):
        q.box(s*a, 6, 16, s*c, 6, 23, WOOD)
        q.box(s*a, 6, 16, s*c, 6, 16, BEAM, axis='x')
        q.box(s*a, 7, 16, s*c, 7, 16, SLAB, type='bottom')
    q.box(s*12, 6, 22, s*13, 6, 23, WOOD)
    _stairs(q.at(12 if s == 1 else -13, 0), 16, 6)
    for z in (16, 20, 23):
        _post(q, s*6, z, 17 if z != 16 else 20)
        q.put(s*6, 6, z, FRET)
        q.put(s*6, 10, z, BRONZE)
        q.box(s*5, 7, z, s*6, 7, z, STRIP, axis='x')
    q.box(s*6, 8, 16, s*6, 8, 23, BEAM, axis='z')
    for x in (8, 11, 15):
        _post(q, s*x, 22, 6)
    _post(q, s*11, 16, 6)
    q.box(s*7, 6, 15, s*11, 6, 15, LIP, type='top')
    _lamp(q, s*9, 3, 17, 6, SEA)
    _lamp(q, s*14, 3, 20, 6)
    # 临庭悬挂的波纹罩檐。低点在十二格以上，廊上可俯视整座剑庭。
    q.box(s*7, 15, 16, s*15, 15, 16, BEAM, axis='x')
    q.box(s*7, 16, 16, s*15, 16, 16, INK)
    for x, depth in enumerate((2, 3, 2, 1, 2, 3, 3, 2, 1), 7):
        q.box(s*x, 15 - depth, 16, s*x, 14, 16, MILK)
        q.put(s*x, 15 - depth, 16, 'cyan_terracotta')
        q.put(s*x, 14 - depth, 16, SLAB, type='top')
    for x in (8, 13):
        _lamp(q, s*x, 10, 17, 16)
        q.box(s*x, 16, 16, s*x, 16, 19, BEAM, axis='z')
        q.box(s*x, 17, 19, s*x, 18, 19, STRIP, axis='y')


def _outer_wall(q):
    _sill(q, 24, 23, 8, 2)
    q.box(-24, 1, 24, -24, 16, 24, BEAM, axis='y')
    q.box(-23, 9, 24, 23, 15, 24, WALL)
    for x in range(-20, 21, 5):
        q.box(x, 9, 24, x, 15, 24, BEAM, axis='y')
        for dx in (-2, -1, 1, 2):
            y = 11 if abs(dx) == 2 else 10
            q.box(x + dx, y, 24, x + dx, 24 - y, 24, MILK if abs(dx) == 2 else 'glass')
        q.box(x, 15, 22, x, 15, 24, STRIP, axis='z')
        q.put(x, 14, 23, WOOD)
        q.put(x, 15, 23, SEA)
    q.box(-23, 16, 24, 23, 16, 24, BEAM, axis='x')
    q.box(-5, 9, 16, 5, 9, 23, WOOD)
    for z in (18, 22):
        q.box(-6, 8, z, 6, 8, z, BEAM, axis='x')
        for x in (-4, 4):
            _lamp(q, x, 5, z, 8)
    _moon(q.at(0, 15), True)
    _gallery(q, -1)
    _gallery(q, 1)


def _corner(q, index):
    # 四柱落在圆庭以外。石座、蓝柱、层叠栌斗、出跳和转角梁。
    for y, tile in ((1, FRET), (2, PAVE), (15, STRIP), (17, WOOD), (18, JADE)):
        q.box(15, y, 15, 17, y, 17, tile)
    q.box(16, 3, 16, 16, 20, 16, BEAM, axis='y')
    for x, z in ((15, 16), (16, 15), (16, 17), (17, 16)):
        q.box(x, 3, z, x, 14, z, STRIP, axis='y')
        q.put(x, 4, z, BRONZE)
        q.put(x, 13, z, JADE)
        q.put(x, 16, z, GLOW)
    for h, extension in ((16, 2), (18, 3), (19, 4)):
        q.box(16 - extension, h, 16, 16 + extension, h, 16, BEAM, axis='x')
        q.box(16, h, 16 - extension, 16, h, 16 + extension, BEAM, axis='z')
    if index % 2:
        _tree(q.at(20, 20, index), index - 1, index == 3)
        q.box(19, 0, 18, 22, 0, 22, 'moss_block')
    else:
        _tower(q.at(20, 20, index), index)
    q.box(18, 15, 18, 23, 15, 18, BEAM, axis='x')
    q.box(18, 15, 18, 18, 15, 23, BEAM, axis='z')
    _lamp(q, 18, 9, 18, 15, SEA)


def _high_roof(b):
    # 三层瓦坡，退台处以竖窗承接。檐角抬高，脊线汇到八角藻井。
    for r in range(24, 0, -1):
        if r >= 16:
            y = 17 + (24 - r)//2
        elif r >= 9:
            y = 24 + (15 - r)//2
        else:
            y = 28 if r >= 6 else 29
        b.ring(r, y, JADE if r in (24, 16, 15, 9, 6) else INK)
        if r in (22, 20, 18, 16, 13, 11, 9, 8, 5):
            b.ring(r, y - 1, INK)
        if r == 15:
            for h in (21, 22, 23):
                b.ring(r, h, STRIP if h == 21 else MILK)
        if r >= 6:
            for i in range(4):
                q = b.at(0, 0, i)
                q.put(r, y, r, JADE)
                q.put(r, y - 1, r, BEAM, axis='x')
                if r in (22, 23, 24, 14, 15):
                    q.put(r, y + 1, r, JADE)
                    q.put(r - 1, y + 1, r, LIP, type='bottom')
                    q.put(r, y + 1, r - 1, LIP, type='bottom')
    b.put(0, 29, 0, 'glass')
    for i in range(4):
        q = b.at(0, 0, i)
        q.box(-16, 20, 16, 16, 20, 16, BEAM, axis='x')
        q.box(-15, 24, 16, 15, 24, 16, JADE)
        q.box(-16, 24, 16, -16, 25, 16, JADE)
        for x in (-15, -10, -5, 0, 5, 10):
            q.box(x, 21, 15, x, 23, 15, BEAM, axis='y')
            q.put(x, 22, 15, GLOW)
            q.box(x, 24, 15, x, 24, 17, BEAM, axis='z')
            q.put(x, 23, 17, SLAB, type='top')
        # 高处只垂四盏灯，照亮内圈削角和明梁。
        q.box(-8, 26, 8, 8, 26, 8, BEAM, axis='x')
        q.box(6, 26, 6, 6, 26, 8, BEAM, axis='z')
        _lamp(q, 6, 20, 6, 26, SEA)
        q.put(6, 22, 6, WOOD)
        q.box(-2, 30, 5, 2, 30, 5, JADE)
        q.box(3, 30, 4, 4, 30, 4, JADE)
        q.put(4, 30, 3, JADE)
    for x in span(-4, 4):
        for z in span(-4, 4):
            if abs(x) + abs(z) <= 6:
                b.put(x, 29, z, MILK if abs(x) + abs(z) == 6 else 'glass')


def arena(boss):
    """听潮剑庭。四面月门距庭心十五格，正中留出 29×29×15 的交锋空间。"""
    if boss != 'slashblade_sendims:twilight_blade_warden':
        raise ValueError(boss)
    model = Model()
    b = _Bay(model)
    _deck(b, 24)
    _duel_floor(b)
    for i in range(4):
        q = b.at(0, 0, i)
        _outer_wall(q)
        _blade_moon(q, 1 if i % 2 else -1)
        _corner(q, i)
    _high_roof(b)
    return model
