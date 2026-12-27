"""六蜡育王宫外环。局部南为 +Z。只产出拼图图纸、体素和落点。"""

from math import cos, hypot, pi, sin, sqrt

from blocks import Model, span


ZONES = {
    1: '唤群花萼',
    2: '百轮炼蜡坊',
    3: '双谱择种院',
    4: '悬乳王胎殿',
    5: '振翅试飞场',
    6: '蜕冕蜂后宫',
}

# 同一列在六宫承担同一种通路职责。朝外的两间门厅标记两个不同的亲本方向。
_STEMS = ('', 'calyx', 'mill', 'strain', 'brood', 'flight', 'regalia')
_ROLES = {
    'lip':   ('hall',     '招蜂花唇 进料斗 白金母谱 哺浆门 初振风口 旧王前室'),
    'fork':  ('hall',     '返粉花萼 出模台 赤青父谱 覆蜡门 归航风口 新王前室'),
    'rest':  ('hall',     '含苞小庭 晾蜡架 存谱轩 叠卵廊 息翅架 折冠室'),
    'store': ('cache',    '粉囊库 蜡锭库 种模窝 温床库 旅蜂棚 蜕壳藏'),
    'join':  ('hall',     '并蒂口 缝带桥 双螺旋廊 抱巢台 回风台 垂绶阶'),
    'eve':   ('hall',     '吐蕊台 送模轨 合谱台 破壳台 换羽台 受礼台'),
    'rush':  ('skirmish', '裂荚冲坡 拉蜡直床 银锭列阵 分卵沟 贴地掠翔 断矛列'),
    'hide':  ('ambush',   '苞下伏兵 冷却夹道 朱枝密林 卵壳迷巷 逆风鳍阵 蜡衣屏'),
    'bow':   ('crossfire','对生花药 齿轮绞架 重瓣金阶 并排暖床 双翼引桥 侍卫长阶'),
    'cut':   ('skirmish', '折枝突围 截蜡砧 青晶断面 授浆湾 低空环门 裂冠奔袭'),
    'guard': ('hold',     '轮生蜜盘 熔蜡坩埚 抱种环 乳滴回廊 复眼靶场 环玺内廷'),
    'spur':  ('elite',    '刺蕊哨塔 双缸顶杆 选父天平 半蜕王蛹 拦空索桥 戟门蜡骑'),
    'crest': ('elite',    '长喙采粉 飞轮中轴 四谱交锋 群侍育床 蜂阵前锋 蜕翼大阶'),
    'royal': ('vault',    '万粉朝花 六轴压蜡机 合翅种树 初生王台 迁群大回旋 蜂后加冕'),
}
# 变体直接改变剖面、进攻方向或遮挡。用不同池隔开同宫两场遭遇，避免重复抽到同一战场。
_VARIANTS = {
    'rest': ('廊桥', '深庭'),
    'store': ('高架', '地窖'),
    'rush': ('分流',),
    'hide': ('裂隙',),
    'bow': ('偏弦',),
    'cut': ('越脊',),
}
POOLS = {}
LABELS = {}
ORIENTED = set()
_PLANS = {}
for _zone in ZONES:
    for _role, (_, _titles) in _ROLES.items():
        _pool = _STEMS[_zone] + '_' + _role
        _variants = ('',) + _VARIANTS.get(_role, ())
        POOLS[_pool] = tuple(_pool if not i else f'{_pool}_{i}' for i in range(len(_variants)))
        if _role in ('lip', 'fork'):
            ORIENTED.add(_pool)
        for _v, _name in enumerate(POOLS[_pool]):
            _PLANS[_name] = _zone, _role, _v
            LABELS[_name] = _titles.split()[_zone - 1] + _variants[_v]


def layout(rng):
    """围着旧巢逐段接建。北为 -Z，标高以引桥抵达总门处的地板为零。"""
    rooms, edges = {}, []

    def route(zone, *stops):
        # (x, z, h, 房型) 新建，(x, z) 接入已有房间。只有同一路上连续的两站开门。
        points = []
        for stop in stops:
            point = stop[:2]
            if len(stop) == 4:
                x, z, h, role = stop
                if point in rooms:
                    raise ValueError(('wax overlap', point))
                mode = 'hub' if point == (0, 4) else _ROLES[role][0]
                rooms[point] = (x, z, h, zone, mode, _STEMS[zone] + '_' + role)
            elif point not in rooms:
                raise ValueError(('wax missing room', point))
            points.append(point)
        edges.extend(zip(points, points[1:]))

    # 免战内勤路。南边绕出一个装卸角，东边从蜡库逐级上到种院和暖房，
    # 西边从王宫降到两个不同高度的风口。十二座门厅的长檐都朝本宫支路。
    route(1, (-4, 4, 0, 'rest'), (-3, 4, 0, 'rest'), (-2, 4, 0, 'store'), (-1, 4, 0, 'rest'),
          (0, 4, 0, 'lip'), (1, 4, 0, 'rest'), (2, 4, 0, 'fork'),
          (2, 5, 0, 'store'), (3, 5, 0, 'store'))
    route(2, (3, 5), (4, 5, 0, 'store'), (4, 4, 0, 'lip'), (4, 3, 0, 'rest'),
          (4, 2, 0, 'fork'), (4, 1, 0, 'rest'), (4, 0, 0, 'store'))
    route(3, (4, 0), (4, -1, 4, 'rest'), (4, -2, 4, 'lip'), (4, -3, 4, 'store'),
          (4, -4, 8, 'fork'), (3, -4, 8, 'rest'))
    route(4, (3, -4), (2, -4, 10, 'rest'), (1, -4, 10, 'fork'), (0, -4, 10, 'store'),
          (-1, -4, 10, 'lip'), (-2, -4, 10, 'rest'))
    route(6, (-2, -4), (-3, -4, 14, 'store'), (-4, -4, 14, 'fork'),
          (-4, -3, 10, 'rest'), (-4, -2, 10, 'lip'))
    route(5, (-4, -2), (-4, -1, 10, 'lip'), (-4, 0, 10, 'rest'), (-4, 1, 6, 'store'),
          (-4, 2, 2, 'rest'), (-4, 3, 0, 'fork'), (-4, 4))

    # 唤群花萼。返粉口朝蜡坊卸货。西岸宽时，花盘贴着旅蜂棚铺开，南面留出
    # 一道深口，西岸窄时，花盘沿总门中轴向南探出，两边围出落脚的浅湾。
    west = rng.randrange(2)
    if west:
        route(1, (0, 4), (0, 5, 0, 'rush'), (0, 6, 4, 'join'), (-1, 6, 4, 'bow'),
              (-2, 6, 4, 'eve'), (-2, 7, 8, 'royal'), (-3, 7, 8, 'crest'),
              (-3, 6, 4, 'guard'), (-2, 6))
        route(1, (-4, 4), (-4, 5, 0, 'store'), (-4, 6, 4, 'spur'), (-3, 6))
        route(1, (2, 5), (2, 6, 0, 'hide'), (1, 6, 4, 'cut'), (0, 6))
        route(1, (-4, 4), (-5, 4, 0, 'rest'))
    else:
        route(1, (0, 4), (0, 5, 0, 'rush'), (0, 6, 4, 'bow'), (0, 7, 4, 'eve'),
              (0, 8, 8, 'royal'), (-1, 8, 8, 'crest'), (-1, 7, 4, 'guard'))
        yard = rng.choice(((-1, 6), (-2, 7)))
        route(1, (-2, 4), (-2, 5, 0, 'store'), (-2, 6, 4, 'spur'), (*yard, 4, 'rest'), (-1, 7))
        edges.append((yard, (0, 6)) if yard == (-1, 6) else ((-1, 7), (0, 7)))
        bend = rng.choice(((1, 6), (2, 7)))
        route(1, (2, 5), (2, 6, 0, 'hide'), (*bend, 4, 'cut'), (1, 7, 4, 'join'), (0, 7))
        if bend == (1, 6):
            edges.append(((0, 6), bend))

    # 百轮炼蜡坊。南线沿进料、拉床、熔锅下沉，北线经截蜡、冷却、晾架回库。
    # 压机按场地向北、向东或向南扩建，顶杆随压机移位，中间留散热缝。
    bed = rng.choice((-6, -5))
    route(2, (4, 4), (5, 4, -3, 'rush'), (6, 4, bed, 'bow'), (7, 4, bed, 'join'))
    route(2, (4, 2), (5, 2, 0, 'rest'), (6, 2, 0, 'rest'), (7, 2, -3, 'hide'))
    route(2, (5, 2), (5, 1, 0, 'store'), (5, 0, 0, 'store'))
    if rng.randrange(2):  # 成品多铺一列晾架，或在原料一侧加一座卸料厅
        edges.append(((4, 1), (5, 1)))
        route(2, (5, 1), (6, 1, 0, 'rest'), (6, 2))
    else:
        edges.append(((4, 0), (5, 0)))
        route(2, (4, 5), (5, 5, -3, 'rest'), (5, 4))
    press = rng.choice(('north', 'east', 'south'))
    if press == 'north':
        route(2, (7, 4), (8, 4, bed, 'guard'), (8, 3, bed, 'crest'), (9, 3, bed, 'rest'),
              (9, 2, bed, 'spur'), (9, 1, bed, 'royal'), (8, 1, bed, 'eve'),
              (7, 1, -3, 'cut'), (7, 2))
    elif press == 'east':
        route(2, (7, 4), (8, 4, bed, 'guard'), (9, 4, bed, 'crest'), (10, 4, bed, 'spur'),
              (10, 3, bed, 'royal'), (9, 3, bed, 'rest'), (9, 2, bed, 'eve'),
              (8, 2, -3, 'cut'), (7, 2))
        edges.append(((9, 3), (9, 4)))
    else:
        route(2, (7, 4), (7, 5, bed, 'guard'), (8, 5, bed, 'crest'), (9, 5, bed, 'royal'),
              (9, 4, bed, 'spur'), (9, 3, bed, 'eve'), (8, 3, -3, 'cut'),
              (8, 2, -3, 'rest'), (7, 2))

    # 双谱择种院。蜡库向北送模，母谱沿东墙升高，父谱贴北墙，两者隔着采光井。
    # 种树在东北角移动，亲本两路此长彼消，合谱台始终紧挨种树。
    tree = rng.choice((7, 8, 9))
    north = tree - 14  # 到树的东西、南北步数之和不变
    white = [(x, -2) for x in range(7, tree + 1)] + [(tree, z) for z in range(-3, north, -1)]
    blue = [(5, z) for z in range(-5, north - 1, -1)] + [(x, north) for x in range(6, tree)]
    if rng.randrange(2):
        white[tree - 7] = (tree - 1, -3)  # 切去东南角，给蜡坊留一处通风口
    route(3, (4, -2), (5, -2, 4, 'rest'), (6, -2, 4, 'rush'), (*white[0], 4, 'rest'),
          (*white[1], 8, 'rest'), (*white[2], 8, 'bow'), (*white[3], 8, 'guard'),
          (*white[4], 12, 'eve'), (tree, north, 12, 'royal'))
    route(3, (5, 0), (5, -1, 4, 'store'), (5, -2))
    route(3, (4, -4), (5, -4, 8, 'hide'), (*blue[0], 8, 'store'), (*blue[1], 12, 'cut'),
          (*blue[2], 12, 'spur'), (*blue[3], 12, 'crest'), (tree, north))
    route(3, blue[-1], (tree - 1, north + 1, 12, 'join'), white[-1])
    if tree == 7:
        edges.append((blue[1], (6, -6)))
    route(3, (3, -4), (3, -5, 8, 'rest'))

    # 悬乳王胎殿。温床贴着种院和王宫收发，两路都先过前室，才进恒高的育幼层。
    # 初生王台四面都包在巢室里，北墙以叠卵廊、备用暖床和王蛹挡风，不穿堂。
    warm = rng.choice((14, 15))
    route(4, (3, -5), (2, -5, 10, 'store'), (2, -4))
    route(4, (-2, -4), (-2, -5, 10, 'rest'), (-2, -6, warm, 'store'),
          (-2, -7, warm, 'guard'), (-1, -7, warm, 'crest'), (0, -7, warm, 'royal'),
          (1, -7, warm, 'eve'), (1, -6, warm, 'cut'), (1, -5, 10, 'hide'), (1, -4))
    route(4, (-1, -4), (-1, -5, 10, 'rush'), (-1, -6, warm, 'bow'),
          (0, -6, warm, 'join'), (1, -6))
    edges.append(((-1, -6), (-1, -7)))
    for side in (-1, 1):
        edges.append(((2 * side, -5), (side, -5)))
    if rng.randrange(2):
        route(4, (-2, -7), (-2, -8, warm, 'rest'), (-1, -8, warm, 'rest'),
              (0, -8, warm, 'store'), (1, -8, warm, 'spur'), (1, -7))
    else:
        route(4, (-1, -7), (-1, -8, warm, 'rest'), (0, -8, warm, 'store'),
              (1, -8, warm, 'spur'), (1, -7))
        route(4, (-1, -5), (0, -5, 10, 'rest'), (1, -5))

    # 蜕冕蜂后宫。高座内收，南门先过卫队，北门经蜡衣屏换道或上受礼台。
    # 西墙的卫廊或包到御座背后，或向试飞场多挑一列。东侧另留育床交班口。
    route(6, (-4, -2), (-5, -2, 10, 'rest'), (-6, -2, 14, 'rush'), (-6, -3, 14, 'rest'),
          (-6, -4, 14, 'join'), (-6, -5, 18, 'spur'), (-5, -5, 20, 'royal'),
          (-5, -6, 20, 'eve'), (-4, -6, 18, 'crest'), (-4, -5, 14, 'cut'), (-4, -4))
    route(6, (-4, -4), (-5, -4, 14, 'hide'), (-6, -4))
    route(6, (-3, -4), (-3, -5, 14, 'rest'), (-3, -6, 14, 'store'), (-2, -6))
    edges.append(((-3, -5), (-4, -5)))
    route(6, (-6, -2), (-7, -2, 14, 'store'), (-7, -3, 14, 'bow'),
          (-7, -4, 14, 'guard'), (-6, -4))
    route(6, (-6, -5), (-6, -6, 18, 'rest'), (-5, -6))
    if rng.randrange(2):
        route(6, (-7, -4), (-7, -5, 18, 'rest'), (-7, -6, 18, 'store'), (-6, -6))
    else:
        route(6, (-7, -4), (-8, -4, 14, 'rest'), (-8, -3, 14, 'store'), (-7, -3))

    # 振翅试飞场。两条岸线只在巢壁下回转。x <= -7、z = 0..2 整带朝西留空，
    # 不放房间也不架桥。北岸是上升的起飞台，南岸低位收蜂，拦空索桥护住棚口。
    route(5, (-4, 3), (-5, 3, 0, 'store'), (-6, 3, 0, 'cut'), (-6, 2, 2, 'rest'),
          (-6, 1, 6, 'hide'), (-6, 0, 10, 'rush'))
    if west:
        route(5, (-6, 3), (-7, 3, 0, 'spur'), (-7, 4, 0, 'rest'), (-6, 4, 0, 'rest'), (-5, 4))
        edges.append(((-6, 4), (-6, 3)))
    else:
        route(5, (-4, 4), (-5, 4, 0, 'rest'), (-6, 4, 0, 'spur'), (-6, 3))
        route(5, (-5, 3), (-5, 2, 2, 'rest'), (-6, 2))
    edges.append(((-5, 3), (-5, 4)))
    route(5, (-4, -1), (-5, -1, 10, 'bow'), (-6, -1, 14, 'join'),
          (-7, -1, 14, 'guard'), (-8, -1, 14, 'rest'))
    edges.append(((-6, 0), (-6, -1)))
    edges.append(((-7, -2), (-7, -1)))  # 西墙卫队可直接下到靶场
    # 北岸在不同距离向北折一格，或一直伸到 x = -12，西面始终留空。
    turn = rng.choice((8, 9, 10, 11, 12))
    tip = [(-d, -1) for d in range(9, turn + 1)] + [(-d, -2) for d in range(turn, 12)]
    route(5, (-8, -1), (*tip[0], 14, 'store'), (*tip[1], 18, 'eve'),
          (*tip[2], 18, 'crest'), (*tip[3], 18, 'royal'))
    return list(rooms.values()), edges


# 釉色、样本和机件全用廉价实块。蜂房只在格唇露出，薄片和琥珀不占落脚面。
COMB = 'the_bumblezone:porous_honeycomb_block'
BARK = 'stripped_dark_oak_log'
HUSK = 'brown_terracotta'
BRICK = 'mud_bricks'
CLAY = 'terracotta'
BUTTER = 'smooth_sandstone'
CUT = 'cut_sandstone'
GOLD = 'yellow_terracotta'
RUST = 'smooth_red_sandstone'
MOSS = 'moss_block'
GREEN = 'green_terracotta'
TEAL = 'warped_planks'
INK = 'black_terracotta'
PINK = 'pink_terracotta'
MILK = 'white_terracotta'
AMBER = 'orange_stained_glass'
VEIL = 'yellow_stained_glass'
LIT = 'shroomlight'
RED = 'red_terracotta'
MOULDS = ('light_gray_concrete', 'yellow_concrete', 'red_concrete', 'light_blue_concrete')
ACCENT = ('', PINK, RUST, TEAL, MILK, 'light_blue_terracotta', 'purple_terracotta')
BASE = ('', GREEN, INK, HUSK, GOLD, 'cyan_terracotta', RED)
_CUTS = (0, 31, 34, 32, 30, 32, 33)
_OUTWARD = (0, 0, 3, 3, 2, 1, 1)
SIGNS = (-1, 1)
STEP = ((1, 0), (0, 1), (-1, 0), (0, -1))
HEX = ((2, 0), (1, 2), (-1, 2), (-2, 0), (-1, -2), (1, -2))


# 从门往廊心看，半幅由 x=4 读到 14。先合后开的两片萼，或向外鼓起的两扇翅。
# 留白处保留原廊的玻璃、花心和侧窗。上下两支在最外一道蜡筋处各自回折。
_THROATS = (
    #   z=0         |z=±1       |z=±2       |z=±3
    (
        '            |           |           |           ',  # 12
        '   +o:      |    +:o    |           |           ',
        '  +:aa:     |   +:a:+   |      +:   |           ',
        ' +:gga:     |  +:ga r   | :r  +:or  |      :+:  ',
        '::gg  r     | :ag   r   |:ro  a:#   | :r   :o:  ',
        'r#    #     |rr#    #   |r#    #    |r#o   #r#  ',
        '#     #r    |#      #r  |#     ##   |##    ##   ',
        '       r:   |       r:  |       r   |           ',
        '       :+   |       :   |           |           ',
        '       :+   |       r   |           |           ',
        '      rr    |      rr   |       r   |       :   ',
        'o:   r#     |o    r#    |:r    ##   |rr    #r   ',
        'r:orr#      |:r  r##    |r:   r#    |:or  r:r   ',
        '#rr##       |#r  ##     |#r  ##     |#r:rr##r   ',
        '  #         |           |           |    ##:    ',
    ),
    (
        '  :o        |           |           |           ',  # 12
        ' +:a+       |  +:       |        +: |           ',
        '+:ga:       | +:a+    :+|  +    +:o |           ',
        ':ag r   +o: |:agar   +o:| :r   +:o: |      :+:  ',
        'rg  # r+:o: |rg  #  :a:r|:ro   :a:# | :r   :o:  ',
        '#   # #:ar  |#   ###r # |r#      #  |r#o   #r#  ',
        '    ###r    |           |#          |##    ##   ',
        '            |           |           |           ',
        '            |           |           |           ',
        '            |           |           |           ',
        '    +o:     |     +:    |      +    |       :   ',
        '   +o:r     |    +o:    |     +o:   |rr    #r   ',
        'r  :r#      |:  :r#     |:r  :r#    |:or  r:r   ',
        '#rrr#       |#  ##      |#   ##     |#r:rr##r   ',
        ' ##         |           |           |    ##:    ',
    ),
)


def tie(m, rise, variant):
    """七格细胞颈。门下沿、门楣和窗湾的两根蜡脉分别接回房间。"""
    wax = {'#': HUSK, 'r': RUST, ':': GOLD, '+': BUTTER, 'o': COMB, 'a': AMBER, 'g': VEIL}
    for row, course in enumerate(_THROATS[variant]):
        for offset, profile in enumerate(course.split('|')):
            for x, key in enumerate(profile, 4):
                if key == ' ':
                    continue
                for z in (-offset, offset) if offset else (0,):
                    deck = ((z+3)*rise+3)//6
                    for s in SIGNS:
                        m.put(s*x, deck+12-row, z, wax[key])

    # 上坡时在低一侧补齐顶板的竖缝，不加厚通行侧的墙。
    for z in range(-3, 3):
        y = ((z+3)*rise+3)//6
        if y < ((z+4)*rise+3)//6:
            for x in span(-4, 4):
                if (x, y+7, z) not in m.blocks:
                    m.put(x, y+7, z, VEIL if abs(x) < 3 else RUST)


def _hex(x, z):
    return max(abs(z), abs(x) + abs(z)//2)


def _turn(x, z, side):
    return ((x, z), (-z, x), (-x, -z), (z, -x))[side % 4]


def _face(m, side, u, y, d, v, top, back, block):
    x, z = _turn(u, d, side)
    a, b = _turn(v, back, side)
    m.box(x, y, z, a, top, b, block)


# 每笔从起点放样到端点，每个梢头记作 (x, z, 高度)。分叉共用根部，交叠处取较高的壳。
# 有变体的池按原次序列出剖面。门厅长轴沿 _portico 的出宫方向。
def _fan(kind, x, z, width, *tips):
    return tuple((kind, x, z, i, j, width, h) for i, j, h in tips)


def _rows(kind, start, end, *sections, across=False):
    return tuple((kind, start, k, end, k, r, h) if across else
                 (kind, k, start, k, end, r, h) for k, r, h in sections)


def _cells(*caps):
    return tuple(('cap', x, z, x, z, r, h) for x, z, r, h in caps)


def _bloom(x, z, length, width, high, low):
    return _fan('petal', x, z, width, *((x+i*length, z+j*length, high if k%2 else low)
                                        for k, (i, j) in enumerate(HEX)))


def _plumes(x, z, width, *tips):
    return _fan('wing', x, z, width, *tips)


def _fork(x, z, width, *tips):
    return _fan('petal', x, z, width, *tips)


def _twin(x, z, width, white, blue):
    return _fan('ivory', x, z, width, *white) + _fan('teal', x, z, width, *blue)


def _pleat(x, z, width, *tips):
    return _fan('fold', x, z, width, *tips)


_MANTLES = {
    1: dict(
        # 总门向南展开；返程门留一片宽唇，两枚花萼回抱。
        lip=_bloom(0, 0, 8, 5, 18, 20) + _fork(0, 0, 6, (0, 20, 17)),
        fork=_fork(0, -9, 8, (-6, 19, 19), (12, 13, 16), (14, -13, 14)),
        rest=(_cells((-4, 2, 9, 18)) + _fork(-5, 5, 6, (5, -16, 15), (13, 9, 14)),
              _fork(-8, -17, 7, (-8, 19, 19), (13, 9, 15), (16, -6, 16)),
              _fork(-12, 13, 6, (11, 14, 15), (-16, -10, 14)) +
              _fork(12, -13, 5, (-8, -14, 16), (17, 6, 14))),
        store=(_cells((-8, 8, 8, 16), (8, -8, 8, 16), (0, 0, 6, 14)),
               _fork(0, 16, 6, (-15, -10, 19), (10, -17, 18)) +
               _cells((-9, -6, 6, 17), (6, -10, 5, 16)),
               _fork(10, 9, 9, (-14, -15, 15)) + _cells((-11, 9, 5, 14), (11, -9, 5, 14))),
        join=_bloom(-8, 2, 5, 4, 19, 16) + _bloom(8, -2, 5, 4, 16, 19),
        eve=_fork(0, 11, 5, (-16, -7, 15), (0, -20, 20), (16, -7, 15)) + _cells((0, -5, 7, 17)),
        rush=(_fork(0, 1, 9, (-15, -15, 17), (15, 15, 16)),
              _fork(3, 14, 7, (15, -13, 16), (-11, -17, 19), (-18, 7, 14))),
        hide=(_bloom(-2, -2, 6, 5, 16, 14),
              _fork(-14, 2, 6, (-4, 18, 19), (-1, -16, 17)) +
              _fork(14, -2, 6, (6, -14, 16), (5, 14, 14))),
        bow=(_fork(0, 0, 8, (-17, 10, 19), (17, -10, 19)) + _cells((0, 0, 6, 16)),
             _fork(-16, 10, 7, (9, 18, 15), (14, -13, 19), (-6, -16, 16))),
        cut=(_fork(-14, -14, 6, (9, 1, 17)) + _fork(14, 14, 5, (0, 3, 15), (-15, 11, 16)),
             _fork(12, -12, 8, (-14, 14, 19)) + _fork(0, 0, 5, (15, 13, 17), (-15, -13, 17))),
        guard=_bloom(0, 0, 7, 5, 14, 16) + _cells((0, 0, 8, 18)),
        spur=_fork(-4, 5, 4, (-16, 12, 19), (3, -20, 20), (18, -6, 18), (-12, -14, 15)),
        crest=_fork(-5, 7, 7, (-18, -6, 17), (6, -19, 20), (17, 4, 18), (8, 18, 16)) +
              _cells((-5, 7, 7, 19)),
        royal=_bloom(0, 0, 9, 6, 20, 20) + _cells((0, 0, 7, 19))),
    2: dict(
        lip=_rows('saw', -17, 18, (-12, 5, 19), (0, 6, 16), (11, 4, 14), across=True),
        fork=_rows('roll', -17, 17, (-8, 8, 19), (7, 6, 16)),
        rest=(_rows('saw', -14, 14, (-10, 4, 14), (0, 5, 16), (10, 4, 14)),
              _rows('roll', -19, 19, (-8, 6, 19)) + _rows('saw', -9, 12, (7, 7, 15)),
              _rows('saw', -16, 6, (-10, 6, 16), (4, 6, 14), across=True) +
              _rows('saw', 16, -8, (10, 5, 15))),
        store=(_rows('die', -14, 14, (-9, 5, 15), (6, 7, 16), across=True),
               _rows('roll', -15, 15, (-12, 4, 15), (0, 7, 20), (12, 4, 15)),
               _rows('die', -13, 13, (0, 10, 14)) + _rows('roll', -18, 18, (-13, 3, 13), (13, 3, 13))),
        join=_rows('roll', -16, 16, (-10, 5, 16), (10, 5, 16), across=True) +
             _rows('die', -19, 19, (0, 6, 18)),
        eve=_rows('die', -18, 18, (-7, 4, 15), (7, 4, 15)) + _rows('roll', -19, 19, (-6, 6, 19), across=True),
        rush=(_rows('roll', -19, 19, (0, 9, 17)),
              _rows('roll', -17, 8, (-9, 6, 15)) + _rows('roll', -6, 17, (7, 8, 18))),
        hide=(_rows('saw', -16, 16, (-12, 4, 16), (-3, 4, 14), (6, 4, 16), across=True),
              _rows('saw', 14, -14, (-11, 6, 18), (10, 5, 17), across=True)),
        bow=(_rows('roll', -10, 17, (-8, 7, 19), (8, 7, 19)),
             _rows('die', -15, 15, (-10, 6, 16), across=True) + _rows('roll', -18, 18, (8, 7, 19), across=True)),
        cut=(_rows('die', -15, 1, (-8, 6, 17), across=True) + _rows('die', -1, 15, (8, 6, 17), across=True),
             _rows('saw', -16, 16, (-9, 8, 19), (8, 7, 15))),
        guard=_cells((0, 0, 13, 18)) + _rows('roll', -14, 14, (-13, 3, 16), (13, 3, 16)),
        spur=_cells((-8, -8, 8, 20), (8, 8, 8, 20)) + _fan('die', -13, -13, 5, (13, 13, 16)),
        crest=_rows('roll', -19, 19, (0, 10, 20), across=True) + _rows('saw', -11, 11, (-12, 4, 15), (12, 4, 15)),
        royal=_rows('roll', -17, 17, (-11, 5, 17), (0, 6, 20), (11, 5, 17)) +
              _rows('die', -17, 17, (-8, 2, 19), (8, 2, 19), across=True)),
    3: dict(
        lip=_twin(-16, 0, 7, ((19, -8, 20), (13, -17, 16)), ((18, 9, 16),)),
        fork=_twin(-15, 0, 6, ((16, -12, 15),), ((19, 5, 19), (8, 18, 18))),
        rest=(_twin(0, 14, 7, ((-11, -14, 17),), ((8, -10, 15),)),
              _twin(-9, 17, 5, ((-9, -17, 19),), ((14, 0, 17), (3, -13, 16))),
              _twin(-12, -11, 6, ((-10, 16, 14),), ((15, -9, 16),))),
        store=(_twin(0, 0, 7, ((-16, 13, 16), (13, 16, 15)), ((14, -14, 17),)),
               _rows('ivory', -16, 8, (-9, 7, 18)) + _rows('teal', -8, 17, (8, 7, 19)),
               _twin(-16, 8, 6, ((13, 12, 14),), ((15, -15, 15),))),
        join=(('weave', 0, -19, 0, 19, 5, 19),),
        eve=_twin(0, -4, 6, ((-15, 14, 17),), ((15, 14, 17),)) + _cells((0, -6, 9, 19)),
        rush=(_rows('ivory', -14, 14, (-11, 4, 15), (0, 5, 17), (11, 4, 15)),
              _twin(2, 14, 6, ((-10, -17, 18), (10, -13, 16)), ((-14, 10, 14),))),
        hide=(_twin(0, 12, 5, ((-6, -17, 15),), ((0, -11, 17), (-17, 1, 16), (16, -8, 18))),
              _twin(0, 0, 5, ((-15, -10, 17), (-12, 14, 16)), ((16, 11, 18), (12, -14, 15)))),
        bow=(_rows('ivory', -18, 18, (9, 7, 19), (-8, 6, 16), across=True),
             _twin(13, 12, 8, ((-16, 10, 19),), ((-7, -16, 16),))),
        cut=(_twin(2, -2, 8, ((15, -15, 15),), ((-15, 15, 19),)),
             _twin(11, 13, 5, ((-17, 5, 16),), ((-11, -17, 19), (10, -14, 17)))),
        guard=_twin(0, 0, 8, ((-14, 0, 17), (14, 0, 17)), ((0, -16, 16), (0, 16, 16))),
        spur=_twin(0, 11, 5, ((-16, -9, 16),), ((16, -9, 20),)) +
             _cells((-11, -9, 6, 15), (11, -9, 6, 19)),
        crest=_twin(0, 0, 7, ((-16, -13, 19), (16, 13, 19)), ((-16, 13, 17), (16, -13, 17))),
        royal=_twin(0, 1, 6, ((-17, 12, 20), (-14, -15, 18)), ((17, 12, 20), (14, -15, 18))) +
              _plumes(0, 0, 5, (-20, -2, 19), (20, -2, 19)) + _cells((0, 0, 6, 20))),
    4: dict(
        lip=_cells((0, -10, 10, 19), (-9, 5, 7, 15), (9, 5, 7, 15)),
        fork=_cells((-5, -3, 12, 18), (9, -11, 6, 16), (10, 4, 7, 15), (0, 12, 5, 14)),
        rest=(_cells((-6, -6, 12, 18), (7, 7, 8, 15)),
              _cells((-8, -11, 6, 15), (-8, 0, 8, 19), (-8, 11, 6, 15), (8, 0, 7, 15)),
              _fan('pod', -14, -7, 8, (14, -7, 16)) + _cells((10, 7, 6, 14))),
        store=(_fan('pod', -17, 9, 9, (17, -9, 17)) + _cells((-11, -10, 6, 14), (11, 10, 5, 14)),
               _cells((-9, 9, 8, 18), (9, -9, 8, 19), (-7, -7, 6, 15), (7, 7, 6, 15)),
               _cells(*((i*5, j*5, 6, 14) for i, j in HEX))),
        join=_cells((0, 0, 10, 19), (0, -14, 6, 17), (0, 14, 6, 17), (-13, 0, 5, 14), (13, 0, 5, 14)),
        eve=_cells((0, -6, 12, 20)) + _fan('pod', -14, 10, 6, (14, 10, 16)),
        rush=(_fan('pod', -17, 8, 6, (8, 8, 16)) + _fan('pod', 17, -8, 6, (-8, -8, 16)),
              _cells((-12, 6, 5, 14), (0, 0, 8, 18), (12, -6, 5, 14))),
        hide=(_cells(*((x, z, 8, 16) for x in (-8, 8) for z in (-7, 7))),
              _cells((-10, -7, 8, 18), (-10, 7, 6, 15), (10, 0, 9, 17))),
        bow=(_cells(*((x, z, 6, 18 if not z else 16) for x in (-10, 10) for z in (-11, 0, 11))),
             _cells((10, 0, 10, 19), (-10, -6, 7, 17), (-10, 8, 7, 17))),
        cut=(_cells((-8, -8, 10, 18), (8, 8, 8, 15), (12, -9, 4, 14)),
             _cells((-7, 4, 11, 19), (10, -8, 8, 16))),
        guard=_cells(*((5*i, 5*j, 7, 18 if k%2 else 16) for k, (i, j) in enumerate(HEX))),
        spur=_fan('pod', 0, -19, 11, (0, 10, 20)) + _cells((-11, 10, 6, 14)),
        crest=_cells((-6, 6, 10, 20), (8, 8, 7, 17), (8, -7, 9, 18), (-7, -9, 6, 15)),
        royal=_cells((0, 0, 13, 20), *((6*i, 6*j, 6, 16) for i, j in HEX))),
    5: dict(
        lip=_plumes(14, 0, 8, (-18, -12, 19), (-19, 9, 17)),
        fork=_plumes(-18, 0, 6, (14, 16, 16), (18, 0, 20), (11, -16, 16)),
        rest=(_plumes(-14, -12, 9, (15, 14, 16), (13, -2, 14)),
              _plumes(-8, 17, 6, (-10, -19, 19), (15, -10, 17)),
              _plumes(-15, -5, 6, (0, -18, 15), (17, 5, 14)) + _plumes(12, 9, 4, (-10, 16, 15))),
        store=(_plumes(0, -11, 7, (-16, 12, 16), (16, 12, 16)),
               _plumes(0, 0, 6, (-19, 11, 19), (19, -11, 19), (9, 17, 16), (-9, -17, 16)),
               _plumes(0, 17, 9, (0, -19, 14))),
        join=_plumes(-14, 0, 6, (9, -17, 18), (16, -5, 19)) +
             _plumes(14, 0, 6, (-9, 17, 18), (-16, 5, 19)),
        eve=_plumes(0, 8, 6, (-17, -12, 19), (17, -12, 19), (0, -17, 16)),
        rush=(_plumes(-17, -9, 6, (16, -5, 15)) + _plumes(17, 9, 6, (-16, 5, 15)),
              _plumes(-15, -14, 8, (15, 14, 19)) + _plumes(13, -8, 5, (-9, 13, 16))),
        hide=(_plumes(0, 0, 6, (-17, 8, 17), (11, 16, 14), (12, -16, 16)),
              _plumes(-10, -16, 5, (-18, 8, 17), (0, 15, 16), (17, 4, 19))),
        bow=(_plumes(0, 0, 8, (-20, 0, 19), (20, 0, 19)),
             _plumes(-11, 4, 8, (16, -14, 20), (13, 15, 17))),
        cut=(_plumes(8, -16, 7, (-11, 17, 17)) + _plumes(11, 13, 4, (-15, -2, 15)),
             _plumes(0, 0, 5, (-17, -12, 18), (13, -15, 16), (2, 20, 19))),
        guard=_plumes(0, 0, 6, (-18, -9, 17), (9, -18, 17), (18, 9, 17), (-9, 18, 17)),
        spur=_plumes(0, -8, 7, (-17, -14, 20), (17, -14, 20), (-12, 17, 16), (12, 17, 16)),
        crest=_plumes(0, -13, 6, (-18, 8, 18), (0, 19, 20), (18, 8, 18)),
        royal=_plumes(-9, -6, 7, (16, -14, 20), (19, 6, 18)) +
              _plumes(9, 6, 7, (-16, 14, 20), (-19, -6, 18))),
    6: dict(
        lip=_pleat(14, 0, 7, (-18, 0, 19), (-12, -14, 15), (-12, 14, 15)),
        fork=_pleat(-17, 0, 8, (15, -14, 18), (15, 14, 18)),
        rest=(_pleat(-10, 9, 8, (14, 10, 17), (-9, -16, 14)),
              _pleat(-8, 16, 6, (-8, -18, 19), (14, -8, 15)),
              _pleat(0, -12, 6, (-17, 5, 15), (14, 11, 14))),
        store=(_pleat(-12, -11, 9, (12, 13, 16)) + _cells((9, -9, 6, 15)),
               _pleat(0, 0, 7, (-15, 14, 19), (15, -14, 19), (12, 10, 15)),
               _rows('fold', -15, 15, (-9, 6, 14), (9, 6, 14))),
        join=_pleat(0, -16, 6, (-14, 13, 16), (0, 18, 19), (14, 13, 16)),
        eve=_pleat(0, 11, 8, (-14, -14, 17), (14, -14, 17)) + _cells((0, -5, 8, 18)),
        rush=(_pleat(0, 0, 5, (-8, -17, 17), (8, 17, 17)),
              _pleat(9, 12, 5, (-16, -10, 19), (11, -16, 16), (-13, 16, 14))),
        hide=(_pleat(-2, -14, 9, (-12, 12, 15), (15, 8, 16)),
              _pleat(-14, -6, 7, (9, -16, 18)) + _pleat(14, 6, 7, (-9, 16, 16))),
        bow=(_pleat(0, 0, 7, (-13, 14, 19), (14, 13, 17), (11, -15, 15), (-12, -15, 14)),
             _pleat(13, -14, 9, (-13, 15, 19), (13, 14, 16))),
        cut=(_pleat(-12, 10, 7, (-12, -12, 17), (15, 9, 16)),
             _pleat(0, 0, 7, (-15, -13, 18), (15, 13, 17))),
        guard=(('band', 0, 0, 0, 0, 10, 17),),
        spur=_rows('fold', -16, 16, (-11, 4, 18), (11, 4, 18)) + _pleat(0, 16, 6, (0, -16, 20)),
        crest=_plumes(0, 1, 7, (-18, -12, 19), (18, 12, 19)) +
              _pleat(0, 0, 6, (-14, 14, 17), (14, -14, 17)),
        royal=(('crown', 0, 0, 0, 0, 14, 20),)),
}


def silhouette(name):
    """返回真正参与放样的不可变剖面组合，含各支的轴线、半宽和标高。"""
    zone, role, variant = _PLANS[name]
    forms = _MANTLES[zone][role]
    return forms[variant] if role in _VARIANTS else forms


def _section(section, x, z, zone):
    """屋面剖面。局部纵坐标 t 从根到梢，u 是横向格距。"""
    kind, a, b, i, j, r, peak = section
    x, z = x-a, z-b
    dx, dz = i-a, j-b
    if kind == 'cap':
        d = _hex(x, z)
        if d > r:
            return
        # 先鼓起，再压平封盖。两圈之间的肩面露一线蜜色。
        lip = max(1, r//3)
        y = peak - (5*d*d)//(r*r)
        if d <= lip:
            return peak, COMB if d == lip else MILK if zone == 4 else ACCENT[zone]
        if d == r-1 or d == lip+1:
            return y, BUTTER
        if not x or not z or abs(x)*2 == abs(z):
            return y, AMBER
        return y, HUSK if d == r else RUST if d == r-2 else GOLD
    if kind in ('band', 'crown'):
        radius = _hex(x, z)
        d = abs(radius-r)
        if kind == 'crown' and radius < r-3:
            return 15, ACCENT[6] if radius < r-5 else RED
        if d > 3:
            return
        if kind == 'band':
            return peak-d, GOLD if d == 1 else RED if d else ACCENT[6]
        # 冕座整圈抬起，六处稜角才拔高，齿间仍有低檐。
        tip = min(_hex(x-u*(r//2), z-v*(r//2)) for u, v in HEX)
        y = peak - min(6, max(0, tip-1)) - d//2
        return y, BUTTER if tip <= 1 else GOLD if d in (0, 3) else ACCENT[6] if tip < 4 else RED

    length = hypot(dx, dz)
    along = (x*dx+z*dz)/length
    end = min(along, length-along)
    if end < -0.5:
        return
    t = max(0, min(1, along/length))
    u = (x*dz-z*dx)/length
    if kind == 'weave':
        # 合谱的两座长拱各换两次边，交叉点交替从另一拱上方越过。
        bend = 7*cos(2*pi*t)
        v = 2*sin(2*pi*t)
        return max((_strand(abs(u-s*bend), r, peak-2+round(s*v), s > 0) for s in SIGNS),
                   key=lambda p: p[0] if p else 0)

    if kind in ('petal', 'wing'):
        arch = max(0, 4*t*(1-t))
        width = 1 + r*sqrt(arch)
        if kind == 'wing':
            # 前缘成弓，后缘收成梭尾。主翅骨在宽处再分出一条副脉。
            u += (1 if dx > 0 or (not dx and dz > 0) else -1)*arch*r*.45
            if abs(u) > width:
                return
            f = u/width
            y = peak - round((peak-14)*(1-t)**1.5 + 2*abs(f+.25))
            if width-abs(u) < 1.2 or end < 1:
                return y, TEAL
            if abs(u+.25*width) < .8 or t > .38 and abs(u-.48*width) < .65:
                return min(peak, y+1), BUTTER
            return y, ACCENT[5] if f < -.4 else MILK if f < 0 or t > .65 else VEIL
        if abs(u) > width:
            return
        # 萼底先下沉，末段连同两侧瓣唇向上翻卷。
        curl = max(0, (t-.23)/.77)**1.5
        y = peak - round((peak-15)*(1-curl) + 1.6*(1-abs(u)/width) - max(0, 1-4*t))
        if end < 1 or width-abs(u) < 1:
            return y, MILK if t > .63 else HUSK if t > .26 else GREEN
        if abs(u) < .9:
            return min(peak, y+1), GOLD if t < .65 else BUTTER
        # 花色收在反卷的唇上，乳白的中脉从金色萼根中分出两枝。
        if t > .38 and abs(abs(u)-width*(t-.25)) < .52:
            return y, MILK
        return y, PINK if t > .42 else GOLD if t > .22 else RUST

    d = abs(u)
    if d > r:
        return
    if kind == 'pod':
        # 蛹身丰腹、尖尾，三道横向节带包住纵向封口。
        width = r*sqrt(max(0, 4*t*(1-t)))*(1.25-.55*t)
        if width < d:
            return
        y = peak-round((r-width)*.6 + 4*(d/r)**2)
        if width-d < 1 or abs(t-.5) < .035:
            return y, RUST
        if d < 1.5 or abs(abs(t-.5)-.24)*length < 1:
            return y, BUTTER
        return y, MILK if d < r*.45 else GOLD
    if kind == 'roll':
        y = peak-r+round(sqrt(r*r-d*d))
        collar = min(end, abs(along-length/2) if length > 30 else length)
        if collar <= 1 or d == r:
            return y, INK if collar < .5 or d == r else HUSK
        if collar <= 2 or d < 1:
            return y, GOLD
        return y, RUST if d < .72*r else HUSK
    if kind == 'saw':
        offset = u if dx+dz > 0 else -u
        y = peak-round(5*(r-offset)/(2*r))
        return y, INK if offset > r-1 or end < 1 else AMBER if offset > r-3 else RUST
    if kind == 'die':
        if d > r-2 and end < d-r+2:
            return
        return peak-int(d > r-2), INK if d > r-2 or end < 2 else GOLD if d < 2 else RUST
    if kind == 'fold':
        # 幔顶收脊，向两侧折成阔斜面，在檐口分出燕尾。
        if length-along < (1-d/r)*3:
            return
        y = peak-round(3*d/r + (peak-15)*max(0, 1-t*1.6))
        if end < 4 or d < 1:
            return y, BUTTER if d < 1 and t > .6 else GOLD
        return y, HUSK if d > r-1 else ACCENT[6] if d < r*.4 else RED if d < r*.72 else RUST
    if kind in ('ivory', 'teal'):
        return _strand(d, r, peak-round((1-t)*(peak-14)), kind == 'ivory')
    raise ValueError(kind)


def _strand(d, r, peak, white):
    if d > r:
        return
    if d < 1.4:
        return peak, GOLD if white else MILK
    return peak-round(3*d/r), HUSK if d > r-1 else BUTTER if white else TEAL


def _bays(heights):
    """沿每扇门两侧寻找主脊的落点，整扇窗湾随之偏移。"""
    bays = {}
    for side in range(4):
        for sign in SIGNS:
            high, center = max((heights[_turn(sign*u, d, side)], u)
                               for u in range(6, 15) for d in (11, 14, 17))
            bays[side, sign] = high, min(12, max(7, center))
    return bays


def _skirt(zone, x, z):
    # 低屋面在大构件之间露出连续搭接的蜂房，格心略凹。
    row = (z+6)//12
    d = _hex((x+6*row+6) % 12-6, z-12*row)
    if d >= 6:
        return 0, HUSK if zone == 2 else RUST
    if d == 5:
        return 1, GOLD
    return int(d >= 3), CLAY if d <= 2 else RUST if zone == 4 else GOLD


def _sepal(a, b, high, center, tile):
    """低坡上从各自的脊脚分枝，两梢分别落在门肩和外窗。高屋盖穿过时让开。"""
    if b < 10 or a > 14:
        return tile
    k = 20-b
    axis = 8 + round((center-8)*k/10)
    width = (3, 3, 4, 4, 4, 4, 3, 3, 2, 1, 0)[k]
    gap = abs(a-axis) - width
    if gap == 0:
        return BUTTER if a > axis and (k <= 3 or high >= 15) else GOLD
    if gap == 1:
        return HUSK if k < 6 else RUST
    if gap == -1:
        return GOLD
    if gap < -1 and k < 6:
        return AMBER if a == axis and 1 < k < 5 else RUST
    return tile


def _roof(name, interior):
    zone, role, v = _PLANS[name]
    forms = silhouette(name)
    # 育床、飞蜂和桥面各自撑起局部屋面，吊杆在成壳后再接。高架库
    # 取高腰，地窖沿外沿下收。屋面以下的折边仍须给桥上留出四格。
    clearance = {}
    for x, y, z in interior.blocks:
        if y >= 6:
            need = y+5 if y <= 7 else min(20, y+1)
            clearance[x, z] = max(clearance.get((x, z), 0), need)
    eave = {'rest': (10, 12, 9)[v], 'store': (11, 13, 9)[v], 'lip': 13,
            'fork': 11, 'join': 12, 'crest': 12, 'royal': 13}.get(role, 10)
    heights, tiles, field = {}, {}, set()
    for x in span(-20, 20):
        for z in span(-20, 20):
            h = _hex(x, z)
            rise, tile = _skirt(zone, x, z)
            top = max(9, 12-max(0, h-13)//2, eave-1+rise)
            field.add((x, z))
            for form in forms:
                sample = _section(form, x, z, zone)
                if sample and sample[0] >= top:
                    top, tile = sample
                    field.discard((x, z))
            heights[x, z] = max(top, clearance.get((x, z), 0))
            tiles[x, z] = tile

    bays = _bays(heights)
    footprint = {}
    for (x, z), top in heights.items():
        a, b = sorted((abs(x), abs(z)))
        side = (0 if z > 0 else 2) if b == abs(z) else (3 if x > 0 else 1)
        u, _ = _turn(x, z, -side)
        high, center = bays[side, 1 if u >= 0 else -1]
        gap = abs(a-center)
        # 旧墙以内不缩地板。高窗凸出，侧翼过渡到窄腰，再落回柱脚外的切角。
        old_bay = a in (8, 9, 10) if zone in (1, 4) else a in (6, 13)
        edge = 20 if a <= 4 or old_bay else 18 + (gap <= 3 and high >= 14) + (gap <= 2 and high >= 16)
        cut = _CUTS[zone] + (high >= 16) + (high >= 18)
        if b > edge or a+b > cut:
            continue
        footprint[x, z] = high, center
        if b < 11:
            continue
        # 拱肩从落点越过外墙。双门厅只向本宫挑出大门楣，其余低侧可见阶状露台。
        if a <= 5 and role in ('lip', 'fork') and side == _OUTWARD[zone]:
            h = (18 if role == 'lip' else 16) - a//2 - abs(b-17)//3
            tile = BUTTER if a in (0, 5) or b == 20 else ACCENT[zone]
        elif high >= 15 and gap <= 5:
            h = high - 1 - (b-11)//4 - gap*gap//7
            tile = CUT if gap == 3 else BASE[zone] if gap == 4 else GOLD if gap <= 1 else RUST
        else:
            continue
        if h > top:
            heights[x, z], tiles[x, z] = h, tile

    # 由主拱向外放肩台。退第一层时留窗带，之后逐层收向低檐。
    for step, trim in ((2, BASE[zone]), (1, CUT), (1, RUST), (1, GOLD)):
        prev = heights.copy()
        for (x, z), y in prev.items():
            shoulder = max(prev.get((x+i, z+j), 0) for i, j in STEP)-step
            if shoulder > y:
                heights[x, z] = shoulder
                if y <= eave+1 and tiles[x, z] in (HUSK, RUST, CLAY, GOLD):
                    tiles[x, z] = trim
    for (x, z), (high, center) in footprint.items():
        if (x, z) in field:
            a, b = sorted((abs(x), abs(z)))
            tiles[x, z] = _sepal(a, b, high, center, tiles[x, z])
    return {p: (heights[p], tiles[p], high, center) for p, (high, center) in footprint.items()}


def _paving(zone, x, z):
    a, b = sorted((abs(x), abs(z)))
    h = _hex(x, z)
    if b <= 3:
        return (LIT, GOLD, CUT, BASE[zone])[h] if h <= 3 else BUTTER
    if a <= 2:
        if a == 2:
            return LIT if b in (5, 12, 18) else ACCENT[zone]
        return CUT if a or b % 4 else GOLD
    if zone == 1:
        mark = min(_hex(x-5*i, z-5*j) for i, j in HEX)
        if mark <= 4:
            return (LIT, GOLD, PINK, MILK, GREEN)[mark]
    elif zone == 2:
        if abs(x) in (5, 8, 14):
            return LIT if z % 7 == 0 else INK
        if 5 < abs(x) < 8:
            return GOLD if z % 3 else RUST
    elif zone == 3:
        if abs(a - abs((b % 12)-6) - 3) <= 1:
            return MOULDS[(x > 0) + 2*(z > 0)] if a % 3 else CUT
    elif zone == 4:
        row = (z+3)//6
        cell = _hex((x+4*row+4) % 8-4, z-6*row)
        if cell >= 3:
            return GOLD if cell == 3 else COMB
    elif zone == 5:
        if (abs(x) - abs(z)//2) % 8 in (0, 1):
            return MILK if abs(z) % 5 else TEAL
    elif h in (7, 8, 13, 14):
        return GOLD if h % 2 else BASE[zone]
    if h in (11, 12):
        return BUTTER if h == 11 else CUT
    if a in (5, 12) and b in (10, 14):
        return LIT
    return BRICK if b > 15 else CLAY if h > 8 else GOLD


def _window(zone, u, y):
    """六种窗棂的实心剖面。深窗之外再做凸肋和挑檐。"""
    a = abs(u)
    if a < 4 or y < 3:
        return HUSK
    if zone == 1:
        # 水滴形花苞
        r = (0, 1, 2, 3, 3, 2, 2, 1, 0)[min(8, y-3)]
        t = abs(a-9)
        if y <= 11 and t <= r:
            return GREEN if t == r else PINK if t == r-1 else VEIL
    elif zone == 2:
        # 蜂蜡风箱鳃片
        if 6 <= a <= 14 and y <= 10:
            return (INK, RUST, AMBER, GOLD)[(y + a//3) % 4]
    elif zone == 3:
        # 对向编股
        t = abs(a-10)
        if t == abs(4-(y-2) % 8):
            return TEAL if u > 0 else MILK
        if t < 3:
            return VEIL if y % 3 else GOLD
    elif zone == 4:
        # 交错王浆格
        r = _hex((y-2) % 6-3, (a+3*((y-2)//6)) % 6-3)
        return (AMBER, VEIL, COMB, GOLD, RUST)[r]
    elif zone == 5:
        # 羽骨之间的斜长孔
        t = y - a//2
        if 5 <= a <= 15 and 0 <= t <= 4:
            return TEAL if t in (0, 4) else 'light_blue_stained_glass' if t < 3 else MILK
    elif 6 <= a <= 14:
        # 垂幔和分叉的紫尾
        hem = 4 + abs(a-10)//2
        if y == hem:
            return GOLD
        if y > hem:
            return ACCENT[zone] if a in (7, 8, 12, 13) else RED if a != 10 else AMBER
    return BRICK if y < 4 else GOLD if y < 10 else BASE[zone]


def _wall(zone, u, y, top, high, center):
    # 高跨为整扇高窗，矮跨为沉入檐下的小龛。两侧扶壁在窗头分叉。
    a = abs(u)
    if y >= top-1:
        return HUSK if a >= 14 or a in (4, 5, 11, 12) else BASE[zone]
    if a <= 3:
        if top >= 13 and y >= 8:
            d = _hex(u, y - (top+6)//2)
            if d <= 3:
                return (LIT if top >= 16 else COMB, AMBER, GOLD, ACCENT[zone])[d]
        return GOLD if y == 7 + (3-a)//2 else HUSK
    # 下摆在大窗和切角下沉，细颈处翻起。折角两侧的深棕骨架在檐下散开。
    if a >= 15:
        # 斜角上半扇蜂房。对面的半扇随邻窗错高，在转角汇合。
        eye = _hex(a-18, y-5)
        if eye < 3:
            return (AMBER, VEIL, GOLD)[eye]
        if eye == 3:
            return CUT if y > 5 else RUST
        return BARK if y <= top-3 else HUSK
    if a == 4:
        return CUT if y in (2, 8) else GOLD if y in (1, 7) else BARK
    if y <= 2:
        return GOLD if y == 2 and 7 <= a <= 11 else RUST if y == 2 else HUSK
    d = abs(a-center)
    if high >= 15:
        if d == 3:
            return CUT if y in (3, top-3) else BARK
        if y >= 9 and d <= 2:
            if y == top-2 or y == 9:
                return CUT if d else LIT if high >= 18 and y == top-2 else COMB
            return BASE[zone] if d == 2 else VEIL if d else ACCENT[zone]
    elif y == 3+d//2 or y == top-2-d//2:
        return COMB if not d else ACCENT[zone]
    return _window(zone, (a-center+10)*(1 if u > 0 else -1), y)


def _drum(x, y, z, forms, outer):
    # 滚筒的端盖与纵向弧顶共轴。紧靠檐边时把端面一直收到外墙。
    for kind, a, b, i, j, r, peak in forms:
        if kind != 'roll':
            continue
        u, depth, ends = (x-a, z, (b, j)) if a == i else (z-b, x, (a, i))
        if depth not in ends and not (outer and y >= 8 and any(
                abs(end) >= 15 and end*depth > 0 and abs(depth) > abs(end) for end in ends)):
            continue
        v = y-(peak-r)
        d = u*u+v*v
        if d <= r*(r+1):
            if d >= (r-1)**2:
                return INK
            if d <= 2:
                return GOLD
            return RUST if u*v == 0 or abs(u) == abs(v) else HUSK


def _belly(m, zone, x, z, a, b, center):
    """从花心向四门分流。长瓣在半途分成小孔，外缘伸到柱靴和门侧枝的交点。"""
    if b <= 6:
        # 保留各宫的花心：车床、双股和六芒。出花心后不再横平竖直铺满腹底。
        if zone == 2:
            rib = a == 0
        elif zone in (3, 5):
            rib = b-a <= 1
        else:
            rib = z == 0 or abs(2*abs(x)-abs(z)) <= 1
        if rib:
            m.put(x, -1, z, BRICK if b <= 1 else RUST)
            if b <= 1 or b == 6:
                m.put(x, -2, z, BRICK if b <= 1 else LIT)
        elif _hex(x, z) == 6:
            m.put(x, -1, z, HUSK)
        return
    # 每行给出左右两条分枝相对轴线的距离。窗湾越偏，外枝越向柱脚弯曲。
    inner, outer = ((3, 6), (3, 7), (3, 8), (3, 8), (4, 8), (5, 8), (6, 7),
                    (6, 6), (5, 5), (4, 4), (4, 4), (3, 3), (3, 3))[b-7]
    if 10 <= b <= 12 and center >= 10:
        outer += 1
    if a in (inner, outer):
        m.put(x, -1, z, GOLD if b <= 16 else BRICK)
        if b == 14:
            m.put(x, -2, z, RUST)
    elif a == inner+1 or b <= 9 and a == outer+1:
        m.put(x, -1, z, RUST)
    if b == 12 and 8 <= a <= 11:
        m.put(x, -1, z, RUST)
    if b == 13 and a in (6, 7, 8):
        m.put(x, -2, z, CUT if a == 7 else GOLD)
        m.put(x, -1, z, HUSK)
        if a == 7:
            m.put(x, -3, z, COMB)


def _wax_forks(m, roof):
    """一根柱分给相邻两扇窗。接廊时两条脉续过门外，封窗时留下反卷的蜡唇。"""
    for side in range(4):
        for s in SIGNS:
            # 下枝从 (13,13) 柱靴向外拓，在窗底分出向门折返的一小股。
            for d, u in enumerate((12, 11, 10, 9, 9, 10, 10), 14):
                _face(m, side, s*u, -1, d, s*(u+1), -1, d, RUST)
                _face(m, side, s*u, -2, d, s*u, -2, d, GOLD if d < 18 else HUSK)
            _face(m, side, s*8, -1, 17, s*9, -1, 18, GOLD)
            _face(m, side, s*6, -1, 18, s*8, -1, 18, RUST)
            _face(m, side, s*5, -1, 19, s*6, -1, 19, GOLD)
            _face(m, side, s*4, -1, 20, s*5, -1, 20, HUSK)

            # 窗深因分宫和主脊而异。只补墙外到接口的距离，不涂掉滚筒端盖或窗棂。
            # 两瓣在肩、腹各反折一次，露出中间的玻璃。两组分别从 y=0、7 向上读。
            for u, low, high in (
                (5,  (),                 (HUSK, GOLD)),
                (6,  (),                 (HUSK, RUST)),
                (10, (RUST, GOLD),       (None, HUSK, GOLD)),
                (11, (RUST, COMB, RUST), (HUSK, GOLD, BUTTER)),
                (12, (None, None, RUST), (HUSK, RUST, GOLD)),
            ):
                for d in range(20, 15, -1):
                    x, z = _turn(s*u, d, side)
                    if (x, z) in roof:
                        break
                    for start, layers in ((0, low), (7, high)):
                        for y, tile in enumerate(layers, start):
                            if tile:
                                m.put(x, y, z, tile)


def _shell(m, name, interior):
    zone = _PLANS[name][0]
    forms = silhouette(name)
    roof = _roof(name, interior)
    for (x, z), (top, tile, high, center) in roof.items():
        a, b = sorted((abs(x), abs(z)))
        rim = min(roof.get((x+i, z+j), (0,))[0] for i, j in STEP)
        trench = (x, -1, z) in interior.blocks or (x, -2, z) in interior.blocks
        if not trench:
            m.put(x, 0, z, _paving(zone, x, z))
        # 沉粉槽自带底壳，柱脚另由 _roots 补实。
        if not trench and not rim:
            # 腹边不再齐平。深窗和外角各垂一滴，留出回到主柱的凹槽。
            tail = min(abs(a-center), abs(a-15))
            # 高窗下积蜜，背阴的尖端收进暗壳。偏心高脊才在切角带出第二滴。
            honey = a == center and high >= 16 or a == 15 and center <= 9 and high >= 18
            m.put(x, -1, z, RUST if tail <= 1 and high >= 15 else HUSK)
            if a <= 3 or tail <= 1:
                m.put(x, -2, z, GOLD if honey else HUSK)
            if not tail and high >= 15:
                m.put(x, -3, z, COMB if honey else BARK)
            if a >= 4:
                m.put(x, 0, z, CLAY if tail <= 1 else BRICK)
        elif not trench:
            _belly(m, zone, x, z, a, b, center)
        # 每处陡坎一直封到邻列屋面；立面、天窗与檐唇在同一条截线上收边。
        u = x if abs(z) >= abs(x) else z
        for y in range(rim or 1, top):
            if not rim:
                mat = _wall(zone, u, y, top, high, center)
            elif y == top-1:
                mat = HUSK if tile == BASE[zone] or zone == 1 and tile in (MILK, PINK) else BASE[zone]
            elif y == rim:
                mat = CUT
            else:
                mat = AMBER if zone in (2, 4, 6) else VEIL
            if zone == 2:
                mat = _drum(x, y, z, forms, not rim) or mat
            m.put(x, y, z, mat)
        if not rim and tile in (RUST, GOLD):
            tile = CUT if a <= 4 or high >= 16 else RUST
        m.put(x, top, z, tile)
        # 原六条灯脉贴梁暗藏，低顶不再向下悬挂。
        if rim >= 12 and top >= 13 and _hex(x, z) in (6, 13, 17):
            if z == 0 or abs(2*abs(x)-abs(z)) <= 1:
                m.put(x, min(rim, top-1), z, LIT)

    for side in range(4):
        for s in SIGNS:
            # 门内撑脚。进深 19、20 为密封双层。
            _face(m, side, 3*s, 1, 18, 3*s, 8, 20, BARK)
            _face(m, side, 3*s, 4, 18, 3*s, 4, 20, LIT)
        _face(m, side, -2, 1, 19, 2, 5, 20, BRICK)
        for u in span(-2, 2):
            for y in span(1, 5):
                r = _hex(y-3, u)
                if r < 3:
                    _face(m, side, u, y, 19, u, y, 20, (COMB, GOLD, BASE[zone])[r])
        _face(m, side, -3, 6, 18, 3, 6, 20, CUT)
        _face(m, side, -2, 7, 18, 2, 7, 20, ACCENT[zone])
        _face(m, side, 0, 6, 18, 0, 6, 20, LIT)
    _wax_forks(m, roof)
    return roof


def _roots(m, zone, roof):
    """与巢壁接合的四根柱。柱靴向下收尖，柱首收进各自的屋脊。"""
    for sx in SIGNS:
        for sz in SIGNS:
            x, z = sx*13, sz*13
            for i in span(-3, 3):
                for j in span(-3, 3):
                    # 向外长、向室内收，切角的最外圈仍交给天然地形。
                    a, b = x+sx*i, z+sz*j
                    if (a, b) not in roof:
                        continue
                    top = roof[a, b][0]
                    r = _hex(i, j)
                    if r <= 3 and (a, 0, b) in m.blocks:
                        low = -3 if r <= 1 else -2 if r == 2 else -1
                        m.box(a, low, b, a, -1, b, HUSK if r == 2 else BRICK)
                        if (i-2*j+zone) % 4 == 0:
                            m.put(a, low, b, COMB)
                    if 1 <= r <= 3 and (not i or not j or i == j) and 8+r < top:
                        m.box(a, 8+r, b, a, top-1, b, BARK if r == 1 else BRICK)
                    if i >= 0 and j >= 0 and r in (1, 2):
                        m.box(a, 1, b, a, 4-r, b, COMB if i == j else GOLD)
            top = roof[x, z][0]
            m.box(x, -3, z, x, top, z, BARK)
            for h in (-2, 3, 8, top):
                m.put(x, h, z, ACCENT[zone] if h != 3 else LIT)


def _pad(m, x, z, h, across=False, width=2, tile=CUT):
    """可从内侧逐格登上的平台。四角削一格，中心至少留一块三乘三的平面。"""
    for u in span(-width, width):
        for d in span(-2, 2):
            if abs(u) == width and abs(d) == 2:
                continue
            m.box(x+u, 1, z+d, x+u, h, z+d, BRICK)
            m.put(x+u, h, z+d, tile if abs(u) < width and abs(d) < 2 else GOLD)
    dx = (1 if x > 0 else -1) if across else 0
    dz = 0 if across else (1 if z > 0 else -1)
    for y in range(1, h):
        n = (width if across else 2) + h-y
        i, j = x-dx*n, z-dz*n
        m.box(i-abs(dz), 1, j-abs(dx), i+abs(dz), y, j+abs(dx), HUSK)
        m.box(i-abs(dz), y, j-abs(dx), i+abs(dz), y, j+abs(dx), tile)
        if y == 1:
            m.put(i, y, j, LIT)
    return (x, h, z)


def _span(m, side, d, height, trim):
    """两端起坡的三宽飞桥。桥面净跨中线，从任一侧下穿可换到桥背。"""
    knee = 15 - height
    for u in span(-14, 14):
        y = min(15-abs(u), height)
        if abs(u) >= knee:
            _face(m, side, u, 1, d-1, u, y, d+1, BRICK)
        if abs(u) == knee-1:
            _face(m, side, u, 1, d, u, y, d, BARK)
        _face(m, side, u, y, d-1, u, y, d+1, CUT)
        _face(m, side, u, y, d+1, u, y, d+1, trim if u % 5 else LIT)
        if y == height and abs(u) < knee and (height >= 7 or abs(u) > 2):
            _face(m, side, u, y-1, d, u, y-1, d, BARK if u % 6 else LIT)
    return [_point(side, u, height, d) for u in (-5, 5)]


def _trench(m, x, z, along_x, length=5, depth=2):
    """沉粉槽，两端和长边都能踏出。中段三宽，最深处另有整层槽底。"""
    for u in span(-length, length):
        for t in span(-depth-1, depth+1):
            i, j = (x+u, z+t) if along_x else (x+t, z+u)
            y = -min(length-abs(u), depth, depth+1-abs(t))
            for k in range(y+1, 1):
                m.blocks.pop((i, k, j), None)
            # 高低两列在台阶处共用一层侧壁，槽底也有底壳。
            m.put(i, y-1, j, BRICK)
            m.put(i, y, j, HUSK if y < 0 else RUST)
            if not t and u % 4 == 0:
                m.put(i, y, j, LIT)
    return x, -depth, z


def _comb(m, x, y, z, r, material, inner=0):
    for i in span(-r, r):
        for j in span(-r, r):
            if inner <= _hex(i, j) <= r:
                m.put(x+i, y, z+j, material)


def _stem(m, x, z, y, h, mat=BARK):
    m.box(x, y, z, x, h, z, mat)
    for dx, dz in STEP:
        m.put(x+dx, y, z+dz, HUSK)
    m.put(x, y+1, z, LIT)


class _Interior(Model):
    def __init__(self):
        super().__init__()
        self.ties = []


def _tie(m, x, y, z, tile=HUSK):
    m.ties.append((x, y, z, tile))


def _flower(m, x, z, base, size, folded=False):
    # 花心与花粉棒为实心。六片花瓣由深色萼底向浅色尖端翻卷，花下可以穿行。
    _comb(m, x, base, z, 2, GREEN)
    _comb(m, x, base+1, z, 2, GOLD)
    for dx, dz in HEX:
        for k in range(1, size+1):
            a, b = x+k*dx, z+k*dz
            y = base + (k if folded else (k-1)**2//max(2, size-1))
            r = min(k, size+1-k, 3)
            _comb(m, a, y, b, r, GREEN if k == 1 else RED)
            _comb(m, a, y+1, b, r, PINK if k < size else MILK)
            m.put(a, y+1, b, BUTTER if k == size else GOLD)
            if k > 1:
                # 相邻瓣节的竖向接缝。
                m.box(a-dx//2, y-1, b-dz//2, a-dx//2, y, b-dz//2, PINK)
        m.put(x+dx, base+2, z+dz, LIT)
    m.put(x, base+2, z, COMB)


def _wheel(m, side, u, y, d, radius, teeth=True):
    """立式轮盘，空出轮辐之间的视线。可用两层套轮作压机。"""
    for i in span(-radius-1, radius+1):
        for j in span(-radius-1, radius+1):
            dist = i*i + j*j
            rim = (radius-1)**2 <= dist <= radius*(radius+1)
            tooth = (teeth and radius*(radius+1) < dist <= (radius+1)**2+1 and
                     (min(abs(i), abs(j)) <= 1 or abs(i) == abs(j)))
            if rim or tooth:
                _face(m, side, u+i, y+j, d, u+i, y+j, d+1, RUST if rim else GOLD)
            elif dist < (radius-1)**2 and (not i or not j or abs(abs(i)-abs(j)) <= 1):
                _face(m, side, u+i, y+j, d+1, u+i, y+j, d+1, BARK)
    _face(m, side, u-1, y-1, d-1, u+1, y+1, d+1, INK)
    _face(m, side, u, y, d-1, u, y, d-1, LIT)
    if d >= 14:
        _face(m, side, u, y, d+2, u, y, 20 if abs(u) <= 4 else 18, BARK)


def _sample(m, side, u, y, d, kind):
    # 铁、金、红石、钻石的模芯。轮廓分别为扁锭、双锭、分枝、切面。
    pattern = (
        ('.....', '.###.', '#####', '####.', '.....'),
        ('.##..', '####.', '.....', '.####', '..##.'),
        ('#...#', '##.##', '..#..', '.###.', '..#..'),
        ('.###.', '#####', '.###.', '..#..', '.....'),
    )[kind]
    for j, row in enumerate(pattern, -2):
        width = 3-abs(j)//2
        _face(m, side, u-width, y-j, d+1, u+width, y-j, d+1, INK)
        for i, ch in enumerate(row, -2):
            if ch == '#':
                _face(m, side, u+i, y-j, d, u+i, y-j, d, MOULDS[kind])
        for s in SIGNS:
            _face(m, side, u+s*width, y-j, d, u+s*width, y-j, d, BUTTER)
    for s in SIGNS:
        _face(m, side, u-1, y+3*s, d, u+1, y+3*s, d+1, TEAL)
    _face(m, side, u, y-3, d, u, y-3, d, LIT)
    if d >= 14:
        _face(m, side, u-1, y, d+2, u+1, y, 18, BARK)


def _sac(m, x, bottom, z, r, *, split=False):
    """尖端朝下的王台。剖面里是蜷成弯月的乳白幼虫，外壁留隔格采光的琥珀缝。"""
    for k in range(2*r+3):
        radius = min(r, (k+1)//2+1, 2*r+3-k)
        y = bottom + k
        for i in span(-radius, radius):
            for j in span(-radius, radius):
                if not max(1, radius-1) <= _hex(i, j) <= radius:
                    continue
                if split and j < 0 and abs(i) < max(1, radius-1):
                    continue
                seam = (i == 0 or j == 0 or abs(i)*2 == abs(j))
                mat = COMB if seam else AMBER if (i+j) % 3 else VEIL
                m.put(x+i, y, z+j, BUTTER if k in (1, 2*r+1) else mat)
        if 2 <= k <= 2*r and r > 1:
            offset = (k-r-1)**2//r
            m.box(x-offset, y, z, x-offset+min(1, r-2), y, z, MILK if k % 3 else LIT)
    m.put(x, bottom, z, LIT)
    m.put(x, bottom+2*r+2, z, GOLD)
    if bottom > 1:
        _tie(m, x, bottom+2*r+2, z, COMB)


def _wing(m, x, y, z, sign, reach, sweep):
    """蜂翅前缘厚、后缘窄。两条翅脉在翼尖合流，透明处仅填一层。"""
    for k in span(1, reach):
        a = x + sign*k
        h = y + (k+1)//4
        mid = z + sweep*(k//2)
        wide = min(3, (k+2)//2, reach-k+1)
        for j in span(-wide, wide):
            edge = abs(j) == wide
            mat = TEAL if edge else CUT if not j else VEIL if j > 0 else AMBER
            m.put(a, h, mid+j, mat)
            if j == -wide:
                m.put(a, h-1, mid+j, BARK)
        if k == reach:
            m.put(a, h, mid, LIT)


def _bee(m, x, y, z, sign, queen=False):
    # 飞蜂腹部逐节收细，复眼、口器、触须与六条足均为静态体素；正面朝 sign * Z。
    r = 2 if queen else 1
    length = 5*r
    for k in span(-length, 3*r):
        w = min(r+1, (k+length+1)//2, 3*r-k+1)
        stripe = k < 0 and (-k//r) % 2
        for i in span(-w, w):
            for j in span(-w, w):
                if abs(i)+abs(j) <= w+1:
                    mat = INK if stripe or k >= r else GOLD if j > -w else CUT
                    m.put(x+i, y+j, z+k*sign, mat)
    for s in SIGNS:
        for k in range(3):
            m.box(x+s*r, y-r, z+sign*(k-2), x+s*(r+1), y-r-1, z+sign*(k-2), HUSK)
            m.box(x+s*(r+2), y-r-1-k%2, z+sign*(k-2), x+s*(r+2), y-r-1, z+sign*(k-2), INK)
        m.box(x+s*r, y, z+sign*2*r, x+s*(r+1), y+r-1, z+sign*(2*r+1), LIT)
        for k in span(0, r):
            if k:
                m.box(x+s*k, y+r+k-1, z+sign*(2*r+k-1),
                      x+s*(1+k), y+r+k-1, z+sign*(2*r+k), HUSK)
            m.put(x+s*(1+k), y+r+k, z+sign*(2*r+k), HUSK if k < r else GOLD)
        _wing(m, x+s*r, y+r, z, s, 12 if queen else 5, sign)
        _wing(m, x+s*r, y+r, z-2*sign, s, 8 if queen else 3, -sign)
    _tie(m, x, y+r+1, z-2*sign, GOLD)


def _crown(m, x, y, z, r):
    for k, tile in enumerate((HUSK, GOLD, RED)):
        _comb(m, x, y+k, z, r, tile, r-1)
    for i, j in HEX:
        a, b = x+i*(r//2), z+j*(r//2)
        m.box(a, y+1, b, a, y+4, b, GOLD)
        m.put(a, y+2, b, ACCENT[6])
        m.put(a, y+5, b, LIT)


def _exhibit(m, zone, side, u, d, kind):
    """从各宫正题截下的小剖面，在外环就能辨认下一种设施。"""
    x, z = _turn(u, d, side)
    if zone == 1:
        _stem(m, x, z, 1, 4+kind, GREEN)
        _flower(m, x, z, 4+kind, 2, kind % 2 == 0)
    elif zone == 2:
        for s in SIGNS:
            _face(m, side, u+2*s, 1, d+1, u+2*s, 5, d+1, BARK)
        _wheel(m, side, u, 5, d, 3, not kind % 2)
        _face(m, side, u-3, 1, d-2, u+3, 1, d-1, RUST)
        _face(m, side, u-1, 2, d-2, u+2, 2, d-2, BUTTER)
    elif zone == 3:
        _face(m, side, u-2, 1, d, u+2, 1, d+1, TEAL)
        _face(m, side, u, 2, d+1, u, 10, d+1, BARK)
        _sample(m, side, u, 6, d, kind)
    elif zone == 4:
        _comb(m, x, 1, z, 3, COMB)
        _sac(m, x, 2, z, 2, split=bool(kind % 2))
        m.box(x, 9, z, x, 12, z, GOLD)
    elif zone == 5:
        for s in SIGNS:
            _stem(m, x+3*s, z, 1, 5+s)
        m.box(x-3, 6, z, x+3, 6, z, BARK)
        _wing(m, x-3, 6, z, 1, 6, 1 if kind % 2 else -1)
    else:
        _comb(m, x, 1, z, 3, RED)
        _comb(m, x, 2, z, 2, HUSK)
        _crown(m, x, 3, z, 2)


def _portico(m, zone, second):
    """向真出口挑出的长檐只在 lip/fork 使用。南口兼作总入口。"""
    side = _OUTWARD[zone]
    for s in SIGNS:
        _exhibit(m, zone, side, 9*s, 11, 2*second + (s > 0))
        for v in (6, 15):
            _face(m, side, 5*s, 1, v, 5*s, 10, v, BARK)
            _face(m, side, 5*s, 5, v, 5*s, 5, v, LIT)
        _face(m, side, 5*s, 10, 5, 5*s, 10, 18, BASE[zone])
        for d in range(6, 18):
            _face(m, side, 2*s, 0, d, 2*s, 0, d,
                  MOULDS[2*second+(s > 0)] if zone == 3 else ACCENT[zone])
            if d % 3 == 0:
                _face(m, side, 4*s, 9, d, 6*s, 9, d, COMB)
                _face(m, side, 3*s, 0, d, 3*s, 0, d, LIT)
        _pad(m, *_turn(s*10, -10, side), 3, side % 2 == 1, tile=ACCENT[zone])
    for d in (6, 10, 15):
        for u in span(-4, 4):
            y = 12-abs(u)//2
            _face(m, side, u, y, d, u, y+1, d, GOLD if u else LIT)
    if zone == 1 and not second:
        # 总入口抬头看六瓣缩景，依次是粉蕊、轮盘、谱模、卵囊、蜂翼和王冠的釉色。
        for i, (dx, dz) in enumerate(HEX, 1):
            x, z = 3*dx, 3*dz
            _comb(m, x, 12, z, 2, ACCENT[i])
            _comb(m, x, 11, z, 1, BASE[i])
            m.put(x, 10, z, LIT)
            m.box(x, 13, z, x, 19, z, COMB)
    return [_point(side, 10, 3, -10)]


def _point(side, u, y, d):
    x, z = _turn(u, d, side)
    return x, y, z


def _gallery(m, zone, role, v):
    if role in ('lip', 'fork'):
        return _portico(m, zone, role == 'fork')
    if role == 'join':
        # 交汇口的双股索与六道横榫，地面双色带在下方平交。
        for s in SIGNS:
            _pad(m, 11*s, -10*s, 4, True)
            _exhibit(m, zone, 0 if s == 1 else 2, 9, 9, 1+(s > 0))
        for z in span(-17, 17):
            x = abs((z+6) % 16-8)-4
            for s in SIGNS:
                y = 11+s*(abs((z+2) % 16-8)//2-2)
                m.box(s*x, y, z, s*x+1, y+1, z, TEAL if s > 0 else GOLD)
                m.put(s*x, 0, z, ACCENT[zone] if s > 0 else BASE[zone])
                if z % 5 == 0:
                    m.box(s*x, y, z, s*x, 16, z, BRICK)
                    _tie(m, s*x, 16, z)
                    m.put(s*x, y-1, z, LIT)
            if z % 3 == 1:
                m.box(min(x, -x), 11, z, max(x, -x), 11, z, CUT)
        return [(11, 4, -10)]
    if role == 'eve':
        # 跨过门头的看台可以平视高处的正殿预告。
        _span(m, 0, 9, 7, ACCENT[zone])
        for s in SIGNS:
            _exhibit(m, zone, 2, 8*s, 9, 2 + (s > 0))
        if zone == 5:
            _bee(m, 0, 11, -4, 1)
        if zone == 4:
            _sac(m, 0, 8, -5, 3, split=True)
        if zone == 6:
            _crown(m, 0, 10, -5, 4)
            for s in SIGNS:
                _tie(m, 4*s, 15, -5, GOLD)
        return [(-5, 7, 9), (5, 7, 9)]

    if role == 'rest':
        if v == 0:
            for side in range(4):
                _exhibit(m, zone, side, 9, 9, side)
            return [(-5, 0, -12)]
        if v == 1:
            _span(m, 1, 8, 6, ACCENT[zone])
            for u in (-9, 9):
                _exhibit(m, zone, 3, u, 9, 2+(u > 0))
            return [(-8, 6, 5)]
        for s in SIGNS:
            _trench(m, 9*s, 8*s, False)
            _exhibit(m, zone, 1 if s < 0 else 3, 9, 9, 1+(s > 0))
        return [(9, -2, 8)]

    # 储藏室的拱桁、货架与两排筛下料。槽底、双层挑仓、地面矮仓分开处理。
    loot = []
    for s in SIGNS:
        _exhibit(m, zone, 0 if s > 0 else 2, 9, 10, v+(s > 0))
        for k in (5, 14):
            _stem(m, s*k, -15*s, 1, 7)
        m.box(5*s, 7, -15*s, 14*s, 7, -15*s, BARK)
        for k in range(6, 14, 2):
            top = 3+(k+v) % 3
            m.box(k*s, top, -15*s, k*s, 6, -15*s, GOLD)
            m.box(k*s, top, -15*s, k*s, top+1, -14*s, COMB)
            m.put(k*s, top-1, -15*s, LIT if k % 4 else CUT)
        if v == 2:
            loot.append(_trench(m, 9*s, -8*s, True))
        elif v == 1:
            loot.append(_pad(m, 10*s, -10*s, 4, True, width=3, tile=ACCENT[zone]))
        else:
            for row in range(3):
                m.box(6*s, 1, -s*(7+2*row), 11*s, row+1, -s*(8+2*row), BRICK)
                m.box(7*s, row+1, -s*(7+2*row), 10*s, row+1, -s*(8+2*row), GOLD)
            loot.append((s*9, 3, -s*11))
    return loot


# 每场前排按交锋次序手摆，末四处从贯通的低位刀路切入。
# 高位只放在有步行梯的台面，领队可以从台口退到中心。返回的是支撑块坐标。
def _line(front, distances, loot):
    spawns = list(front)
    for (dx, dz), d in zip(STEP, distances):
        spawns.append((dx*d, 0, dz*d))
    return spawns, loot


def _ground(*pairs):
    return [(x, 0, z) for x, z in pairs]


def _calyx(m, role, v):
    if role == 'rush':
        # 裂开的长荚偏向两侧。分流时一路贴槽滑行，一路上坡越过花梗。
        front = []
        for s in SIGNS:
            if s < 0 and v:
                front.append(_pad(m, -10, 10, 4, True, width=3, tile=GREEN))
            else:
                front.append(_trench(m, 9*s, -8*s, False))
            _stem(m, 9*s, 9*s, 1, 5, GREEN)
            _flower(m, 9*s, 9*s, 5, 2, True)
        front += _ground((5, 6), (-5, -6))
        return _line(front, (13, 9, 8, 14), _ground((14, 5)))
    if role == 'hide':
        front = []
        # 花苞下的低孔和外侧的明路。裂隙型把两片花苞拉开，另两片压向内圈。
        for i, (sx, sz) in enumerate(((1, 1), (-1, -1), (1, -1), (-1, 1))):
            x, z = sx*(8+v*(2 if i < 2 else -2)), sz*8
            _stem(m, x, z, 1, 6, GREEN)
            _flower(m, x, z, 6, 2, i >= 2)
            m.box(x-sx, 1, z, x+sx, 3, z+sz, MOSS)
            front.append((x, 0, z+sz*4))
        return _line(front, (6, 14, 11, 7), _ground((15, -6)))
    if role == 'bow':
        front = []
        for s in SIGNS:
            if v and s > 0:
                front.extend(_span(m, 0, 10, 6, PINK))
            else:
                for t in SIGNS:
                    front.append(_pad(m, t*10, s*10, 3+(s == t), True, tile=PINK))
            _stem(m, s*7, -5*s, 1, 11, GREEN)
            _flower(m, s*7, -5*s, 11, 2)
        return _line(front, (10, 13, 10, 7), _ground((6, -15)))
    if role == 'cut':
        front = []
        for s in SIGNS:
            for k in span(0, 7):
                x, z = s*(5+k), s*(6+k//2)
                y = 1+k//2
                m.box(x, 1, z-s, x, y, z+s, GREEN)
                m.put(x, y, z, LIT if k in (0, 6) else BUTTER)
            front.append(_pad(m, -10*s, 9*s, 2+2*v, tile=MOSS))
            if v:
                _flower(m, 11*s, 9*s, 9, 2)
                m.box(11*s, 5, 9*s, 11*s, 9, 9*s, GREEN)
        front += _ground((-9, -4), (9, 4))
        return _line(front, (7, 11, 14, 8), _ground((-15, -5)))
    if role == 'guard':
        # 三片花托拱卫，第四象限是一块能抢占的高地。
        for x, z in ((7, 7), (-7, 7), (-7, -7)):
            _comb(m, x, 1, z, 3, GREEN)
            _comb(m, x, 2, z, 2, PINK, 2)
            _comb(m, x, 2, z, 1, GOLD)
        front = [_pad(m, 10, -10, 4)] + _ground((-11, 4), (-5, -12), (6, 12))
        return _line(front, (9, 7, 9, 7), _ground((5, -15)))
    if role == 'spur':
        front = [_pad(m, 10, -9, 4, True), _pad(m, -10, 9, 4, True)]
        for s in SIGNS:
            for i in range(3):
                x, z = s*(6+3*i), s*(10-2*i)
                _stem(m, x, z, 1, 6+2*i, GREEN)
                _comb(m, x, 7+2*i, z, 1, GOLD)
                m.put(x, 8+2*i, z, LIT)
        return _line(front + _ground((5, 5), (-5, -5)), (14, 9, 14, 9),
                     _ground((14, -6), (-14, 6)))
    if role == 'crest':
        _bee(m, -3, 11, -4, 1)
        for i in span(1, 5):
            m.box(-3, 10-i, i-1, -3, 11-i, i, HUSK)
        _stem(m, -5, 7, 1, 7, GREEN)
        _flower(m, -5, 7, 7, 2)
        front = _ground((6, 5), (-9, 9), (6, -9), (-10, -6))
        return _line(front, (10, 14, 13, 6), _ground((12, 7), (-6, -14)))

    # 十三格半径的大花自顶倒挂，花丝下垂六点。粉斗、对角登坡和低处的两片空场。
    _flower(m, 0, 0, 10, 6)
    m.box(-1, 13, -1, 1, 20, 1, GREEN)
    for dx, dz in HEX:
        m.box(3*dx, 8, 3*dz, 3*dx, 12, 3*dz, GOLD)
        _comb(m, 3*dx, 7, 3*dz, 1, LIT)
    front = _ground((5, -6), (-5, 6))
    for s in SIGNS:
        front.append(_pad(m, 11*s, 10*s, 4, tile=PINK))
        for y in span(1, 3):
            _comb(m, 10*s, y, -10*s, 4-y, GOLD if y < 3 else COMB)
    return _line(front, (12, 8, 12, 8), _ground((-15, 5), (15, -5)))


def _mill(m, role, v):
    if role == 'rush':
        front = []
        for s in SIGNS:
            # 低矮蜡条可翻过，另一条连续推杆会切断侧向斩线。
            x = 6*s
            for t in SIGNS:
                m.box(x, 1, 4*t, x+s, 1+v*(s > 0), 12*t, RUST)
            for z in range(-12, 13, 3):
                if abs(z) < 4:
                    continue
                m.box(x, 1, z, x+s, 1, z, INK)
                if v and z in (-6, 6):
                    m.box(x, 2, z, x+s, 4, z, GOLD)
            front.extend(_ground((10*s, 8*s), (10*s, -7*s)))
        return _line(front, (12, 14, 12, 6), _ground((11, -13)))
    if role == 'hide':
        front = []
        for s in SIGNS:
            d = 8+v*2
            for k in range(4):
                u = -11 + 7*k
                _face(m, 0, u, 1, s*d, u+1, 5+k%2, s*(d+1), INK)
                _face(m, 0, u, 4, s*d, u+1, 4, s*(d+1), RUST)
                if v and abs(u) > 7:
                    _face(m, 0, u, 1, s*(d-3), u+1, 3, s*d, BRICK)
            m.box(-11, 7, s*d, 11, 7, s*d, BARK)
            front.extend(_ground((7*s, (d+3)*s), (-7*s, (d-3)*s)))
        return _line(front, (7, 12, 7, 12), _ground((14, 5)))
    if role == 'bow':
        front = _span(m, 0, 7, 7, RUST)
        for s in SIGNS:
            _wheel(m, 0, s*8, 8, 12, 5)
            _stem(m, 8*s, 11, 1, 8)
            if v:
                front.append(_pad(m, s*10, -10, 4, True, tile=RUST))
        if not v:
            front += _span(m, 2, 11, 6, INK)
        return _line(front, (13, 10, 13, 7), _ground((6, -15)))
    if role == 'cut':
        front = []
        for s in SIGNS:
            # 反向双砧，上轨伸入空中，刀口下还有一条可低穿的直线。
            m.box(s*5, 1, s*6, s*12, 2, s*8, INK)
            m.box(s*6, 3, s*6, s*11, 3, s*8, RUST)
            m.box(s*5, 8, s*7, s*15, 9, s*7, BRICK)
            m.box(s*7, 6, s*7, s*11, 7, s*7, INK)
            _stem(m, s*15, s*7, 1, 9)
            if v:
                front.append(_pad(m, -10*s, 9*s, 3, True, tile=RUST))
            else:
                front.append(_trench(m, -9*s, 9*s, True))
        return _line(front + _ground((7, 11), (-7, -11)), (8, 12, 8, 12), _ground((-5, 15)))
    if role == 'guard':
        for s in SIGNS:
            for x in (-9, 9):
                _comb(m, x, 1, 9*s, 3, INK)
                _comb(m, x, 2, 9*s, 3, BRICK, 2)
                _comb(m, x, 2, 9*s, 1, AMBER)
                _comb(m, x, 3, 9*s, 3, RUST, 3)
                m.put(x, 2, 9*s, LIT)
            m.box(-9, 9, s*9, 9, 9, s*9, BARK)
            for x in (-9, 9):
                m.box(x, 6, s*9, x, 14, s*9, GOLD)
        front = _ground((-5, 5), (5, -5), (5, 5), (-5, -5))
        return _line(front, (12, 12, 12, 12), _ground((-15, 6)))
    if role == 'spur':
        front = _ground((6, -6), (-6, 6))
        for s in SIGNS:
            _comb(m, 8*s, 1, 8*s, 3, INK)
            for k in range(2, 12):
                _comb(m, 8*s, k, 8*s, 2 if k <= 5 else 1, GOLD if k % 3 else RUST)
            _comb(m, 8*s, 12, 8*s, 4, HUSK)
            front.append(_pad(m, 10*s, -10*s, 3, True))
        return _line(front, (14, 8, 14, 8), _ground((15, 5), (-15, -5)))
    if role == 'crest':
        # 人能从两只巨轮的轴下通过。一侧走高架，另一侧借槽底绕行。
        for side in (1, 3):
            _wheel(m, side, 0, 12, 14, 5)
        m.box(-14, 11, 0, 14, 12, 0, INK)
        front = _ground((-8, 4)) + _span(m, 0, 9, 6, INK) + [_trench(m, 8, -9, False)]
        return _line(front, (10, 6, 10, 12), _ground((-10, -9), (6, 15)))

    # 六根螺杆从压盘咬进屋架。长轴下留整条突进线，压盘下方另有一圈错齿。
    for y in (9, 10, 13):
        _comb(m, 0, y, 0, 9, INK if y != 10 else RUST, 3 if y < 13 else 8)
    for i, (dx, dz) in enumerate(HEX):
        x, z = dx*4, dz*4
        for y in span(11, 19):
            _comb(m, x, y, z, 1, RUST if y % 2 else BRICK)
            m.put(x+STEP[y % 4][0], y, z+STEP[y % 4][1], GOLD)
        m.box(x, 7+i%2, z, x, 9, z, RUST)
        m.put(x, 7+i%2, z, LIT)
    for side in (0, 2):
        _wheel(m, side, 0, 11, 15, 4)
    front = _ground((-6, -5), (6, 5))
    for s in SIGNS:
        front.append(_trench(m, 9*s, -8*s, True))
        _pad(m, 10*s, 10*s, 3, True, tile=RUST)
    return _line(front, (12, 11, 12, 11), [(10, 3, 10), (-10, 3, -10)])


def _strain(m, role, v):
    if role == 'rush':
        # 三段扁锭从一整条模带中脱出，分流时让出右侧明路。
        for side in (0, 2):
            _sample(m, side, -8, 6, 15, 0)
            for k in range(3):
                u = -10 + k if v else -8
                d = 5+3*k
                _face(m, side, u-2, 1, d, u+2, 1+k, d+1, MOULDS[0])
                _face(m, side, u-2, 1, d, u-2, 1+k, d+1, TEAL)
            if v:
                _face(m, side, 6, 1, 6, 6, 4, 11, TEAL)
        return _line(_ground((-4, -6), (4, 6), (-14, 7), (14, -7)),
                     (11, 13, 11, 13), _ground((10, 12)))
    if role == 'hide':
        front = []
        for i in range(4):
            # 红枝的枝根截视线，枝梢沿墙对拢。两个断枝缺口可以横切。
            d = 7 + (i % 2)*3*v
            _face(m, i, 8, 1, d, 9, 6, d+1, RED)
            for s in SIGNS:
                for j in range(1, 4):
                    u = 8+s*j
                    _face(m, i, u, 4+j, d, u, 5+j, d+1, MOULDS[2])
                _face(m, i, 8+s*3, 9, d, 8+s*3, 9, d+1, LIT)
            if v and i % 2:
                _face(m, i, 5, 1, 6, 8, 3, 6, HUSK)
            front.append(_point(i, 8, 0, d+4))
            _sample(m, i, -7, 9, 15, 2)
        return _line(front, (7, 10, 7, 10), _ground((5, 15)))
    if role == 'bow':
        front = []
        for s in SIGNS:
            # 一条横脊有两个同高火力面；偏弦型的远端变成独立低岸。
            _sample(m, 0, s*9, 10, 15, 1)
            front.append(_pad(m, s*10, 10, 6, tile=MOULDS[1]))
            if v:
                front.append(_pad(m, s*10, -8, 2, tile=MOULDS[1]))
        m.box(-8, 6, 9, 8, 6, 11, GOLD)
        if not v:
            front.extend(_span(m, 2, 8, 7, TEAL))
        return _line(front, (10, 14, 10, 13), _ground((15, 5)))
    if role == 'cut':
        front = []
        for s in SIGNS:
            _sample(m, 1 if s < 0 else 3, 8, 7, 15, 3)
            # 凸窗退到样本架背后时，改由上方的梁悬挂。
            _tie(m, 15*s, 10, -8*s, TEAL)
            for k in range(6):
                x, z = s*(5+k), -s*(10-k)
                m.box(x, 1, z, x+s, 2+abs(k-2), z+s, TEAL)
                m.put(x, 3+abs(k-2), z, MOULDS[3])
            if v:
                front.append(_pad(m, 10*s, 10*s, 4, tile=MOULDS[3]))
            else:
                front.append(_trench(m, 9*s, 9*s, False))
        return _line(front + _ground((11, -11), (-11, 11)),
                     (13, 7, 13, 7), _ground((5, -15)))
    if role == 'guard':
        front = []
        for i in range(4):
            _sample(m, i, 8, 6, 14, i % 2)
            for u in (5, 11):
                _face(m, i, u, 1, 7, u, 3, 11, TEAL)
                _face(m, i, u, 4, 7, u, 4, 11, MOULDS[i % 2])
            front.append(_point(i, 8, 0, 9))
        return _line(front, (8, 8, 8, 8), _ground((-6, 14)))
    if role == 'spur':
        # 天平倾斜，两端的秤盘分别是射台和浅坑。
        for k in span(-13, 13):
            y = 12+k//6
            m.box(k, y, -9, k, y+1, -9, TEAL)
        front = [_pad(m, 10, -9, 4, True), _trench(m, -9, -9, False)]
        for s in SIGNS:
            _sample(m, 2, -9*s, 7, 15, 2+(s > 0))
            for t in SIGNS:
                m.box(9*s+3*t, 5, -9, 9*s+3*t, 12+s*2, -9, GOLD)
        return _line(front + _ground((6, 9), (-6, 9)), (14, 6, 14, 12),
                     _ground((11, 11), (-11, 11)))
    if role == 'crest':
        front = _ground((6, -6), (-6, 6))
        for i in range(4):
            _sample(m, i, 10, 7, 14, i)
            for k in range(6):
                _face(m, i, 5+k, 0, 5+k, 6+k, 0, 5+k, MOULDS[i])
            if i % 2 == 0:
                x, z = _turn(10, 9, i)
                front.append(_pad(m, x, z, 4, True, tile=MOULDS[i]))
            else:
                _face(m, i, 8, 1, 8, 11, 2, 8, TEAL)
        return _line(front, (9, 13, 9, 13), _ground((15, -5), (-15, 5)))

    # 四支有实体样本的亲本枝交织到同一枚空模。顶端两片横展的蜂翅也标出错层方向。
    front = []
    for i in range(4):
        x, z = _turn(10, 10, i)
        _sample(m, i, 9, 8, 14, i)
        _stem(m, x, z, 1, 9, TEAL)
        for k in range(9):
            j = 10-k
            y = 9+k//2
            _face(m, i, j, y, j, j+1, y+1, j+1, MOULDS[i])
            _face(m, i, j-1, y+1, j, j, y+1, j+1, TEAL)
        front.append(_point(i, 9, 0, 6))
    for s in SIGNS:
        _wing(m, 0, 14, 0, s, 14, 1)
        _wing(m, 0, 14, -2, s, 10, -1)
    _comb(m, 0, 13, 0, 3, BUTTER, 2)
    _comb(m, 0, 12, 0, 2, LIT, 2)
    m.box(0, 15, 0, 0, 20, 0, BARK)
    return _line(front, (12, 12, 12, 12), _ground((5, 14), (-5, -14)))


def _brood(m, role, v):
    if role == 'rush':
        front = []
        for s in SIGNS:
            front.append(_trench(m, s*9, s*9, not v))
            for k in range(3):
                x, z = s*(5+4*k), -s*(8+v*2*(k % 2))
                _sac(m, x, 1, z, 1)
                _comb(m, x, 1, z, 2, GOLD, 2)
        return _line(front + _ground((7, -4), (-7, 4)), (10, 12, 10, 12),
                     _ground((6, -14)))
    if role == 'hide':
        front = []
        for i in range(4):
            # 半壳开裂方向交替，壳背的人可从任一缺口夹击。
            u = 8+v*(i % 2)*2
            for y in span(1, 5):
                for a in span(-3, 3):
                    if v and a == 0:
                        continue
                    d = 6+abs(a)//2
                    _face(m, i, u+a, y, d, u+a, y, d+1, COMB if y < 5 else BUTTER)
            front.append(_point(i, u, 0, 11))
            x, z = _turn(u, 7, i)
            _sac(m, x, 8, z, 2)
        return _line(front, (7, 14, 7, 14), _ground((15, -6)))
    if role == 'bow':
        front = []
        for i in (1, 3):
            if i == 1 and v:
                for s in SIGNS:
                    front.append(_pad(m, -10, s*10, 4, True))
            else:
                front.extend(_span(m, i, 9, 6, MILK))
            for u in (-6, 0, 6):
                x, z = _turn(u, 14, i)
                _sac(m, x, 7, z, 2, split=True)
        return _line(front, (6, 13, 6, 13), _ground((6, 15)))
    if role == 'cut':
        front = []
        for s in SIGNS:
            # 哺育勺一端是圆腹，柄部斜向抬离地面。
            x, z = s*9, s*9
            _comb(m, x, 1, z, 4, CUT)
            _comb(m, x, 2, z, 3, GOLD, 3)
            _comb(m, x, 1, z, 2, MILK)
            front.append((x, 1, z))
            for k in range(4):
                m.box(x+(3+k)*s, 1, z, x+(3+k)*s, 2+k, z+s, BUTTER)
            if v:
                front.append(_pad(m, x, -z, 4, True, tile=MILK))
            else:
                front.append(_trench(m, x, -z, True))
        return _line(front, (12, 6, 12, 6), _ground((6, -15)))
    if role == 'guard':
        for k, (dx, dz) in enumerate(HEX):
            x, z = dx*5, dz*5
            _sac(m, x, 7+k%2, z, 2)
            m.box(x, 14, z, x, 17, z, COMB)
            _comb(m, x, 0, z, 2, MILK, 2)
        return _line(_ground((7, 6), (-7, -6), (-7, 6), (7, -6)),
                     (11, 11, 11, 11), _ground((11, -11)))
    if role == 'spur':
        _sac(m, 0, 7, -9, 4, split=True)
        front = _ground((6, -8), (-6, -8)) + _span(m, 0, 10, 6, GOLD)
        for s in SIGNS:
            for y in range(3):
                m.box(8*s, y+1, -5-y, 11*s, y+1, -4-y, BUTTER)
        return _line(front, (12, 6, 12, 12), _ground((10, -11), (-10, -11)))
    if role == 'crest':
        front = []
        for i in range(4):
            x, z = _turn(10, 10, i)
            front.append(_pad(m, x, z, 2+i, i%2 == 0, tile=MILK))
            a, b = _turn(6, 6, i)
            _sac(m, a, 2+i, b, 2, split=i == 3)
            _comb(m, a, 1, b, 2, COMB)
        return _line(front, (6, 10, 14, 10), _ground((15, 5), (-15, -5)))

    # 中心十一格宽的巨大切开王台。北侧的高桥平视幼虫，南侧看完整的蜡盖。
    _sac(m, 0, 7, 0, 5, split=True)
    _comb(m, 0, 20, 0, 4, COMB)
    for dx, dz in HEX:
        m.box(dx*2, 15, dz*2, dx*2, 19, dz*2, BUTTER)
    front = _ground((-6, 5), (6, 5)) + _span(m, 2, 10, 7, MILK)
    for s in SIGNS:
        _pad(m, 10*s, 10, 3, True)
        _sac(m, 10*s, 8, 10, 2)
    return _line(front, (10, 12, 10, 6), [(10, 3, 10), (-10, 3, 10)])


def _hoop(m, side, u, d, h):
    # 标靶下半圈嵌在两只叉座内，中央可直接穿过。
    for k in range(-4, 5):
        w = 4 - max(0, abs(k)-1)
        y = h+k
        for s in SIGNS:
            _face(m, side, u+s*w, y, d, u+s*min(w+1, 4), y, d+1, TEAL if k >= 0 else HUSK)
            if abs(k) == 4:
                _face(m, side, u-1, y, d, u+1, y, d+1, GOLD)
            if not k:
                _face(m, side, u+s*w, 1, d, u+s*w, h, d+1, BARK)
                _face(m, side, u+s*w, h, d, u+s*w, h, d+1, LIT)


def _flight(m, role, v):
    if role == 'rush':
        front = []
        for s in SIGNS:
            _bee(m, s*7, 8+v*4, s*8, -s)
            if s < 0 and v:
                front.append(_pad(m, -10, -9, 4, True))
            else:
                front.append((7*s, 0, 9*s))
            for k in range(4):
                x, z = 5*s+k*s, -s*(6+k)
                m.box(x, 1, z, x+2*s, 1+k//2, z, TEAL)
                m.put(x+2*s, 1+k//2, z, CUT)
        return _line(front + _ground((-12, 5), (12, -5)), (12, 6, 12, 6), _ground((5, -14)))
    if role == 'hide':
        front = []
        for i in range(4):
            x, z = _turn(7, 8, i)
            for j in range(6):
                y = 2+j if i%2 else 7-j
                u = 5+j
                d = 7+j//2 + v*(i%2)
                _face(m, i, u, 1, d, u, y, d+1, TEAL)
                _face(m, i, u, y, d, u, y, d+1, MILK)
            if v and i % 2 == 0:
                _wing(m, x, 8, z, -1 if x < 0 else 1, 5, 1)
                _tie(m, x+(1 if x > 0 else -1), 8, z)
            front.append(_point(i, 7, 0, 13))
        return _line(front, (8, 12, 8, 12), _ground((15, 5)))
    if role == 'bow':
        # 左右翼桥有不同净高，偏弦的内桥换成背靠背的两段翼根。
        front = _span(m, 1, 7, 7, TEAL)
        if v:
            for s in SIGNS:
                front.append(_pad(m, 10, s*9, 4, tile=TEAL))
            _hoop(m, 3, 0, 12, 10)
        else:
            front.extend(_span(m, 3, 11, 6, GOLD))
        for s in SIGNS:
            _wing(m, s*6, 11, 0, s, 9, -s)
            _tie(m, s*8, 11, -s)
        return _line(front, (6, 11, 13, 11), _ground((-5, -15)))
    if role == 'cut':
        front = []
        for s in SIGNS:
            _hoop(m, 0, s*9, 7*s, 9 if v else 7)
            front += _ground((9*s, s*4), (9*s, s*12))
            if v:
                _pad(m, -10*s, 10*s, 3, True, tile=TEAL)
        return _line(front, (10, 14, 10, 14), _ground((5, -15)))
    if role == 'guard':
        for i in range(4):
            _hoop(m, i, 0, 13, 10)
            _face(m, i, -3, 10, 13, 3, 10, 13, GOLD)
            _face(m, i, 0, 7, 13, 0, 13, 13, GOLD)
            _face(m, i, 0, 10, 12, 0, 10, 13, LIT)
        front = _ground((5, 7), (-7, 5), (-5, -7), (7, -5))
        return _line(front, (13, 13, 13, 13), _ground((-10, -11)))
    if role == 'spur':
        front = _ground((-6, -5), (6, -8)) + _span(m, 0, 8, 7, TEAL)
        for s in SIGNS:
            _stem(m, s*11, -8, 1, 13)
            for x in range(12):
                y = 9+x*x//30
                m.box(s*x, y, -8, s*x, y+1, -8, BARK)
                if x % 3 == 0:
                    m.put(s*x, y-1, -8, VEIL)
            _wing(m, s*4, 12, -6, s, 8, -1)
        return _line(front, (11, 12, 11, 12), _ground((-6, 14), (6, 14)))
    if role == 'crest':
        _bee(m, 0, 11, 4, 1)
        front = _ground((0, 7), (-5, -6))
        for s in SIGNS:
            _bee(m, 9*s, 10, -5, 1)
            front.append(_pad(m, 10*s, 9, 4, True, tile=TEAL))
        return _line(front, (12, 13, 12, 12), _ground((-10, -11), (10, -11)))

    # 迁群在椭圆航迹上交换上下层。低侧是迎面掠过的飞蜂，高侧越过两扇风门。
    for x, y, z, sign in ((-9, 10, 5, 1), (8, 11, -6, -1),
                          (5, 14, 8, -1), (-5, 15, -8, 1)):
        _bee(m, x, y, z, sign)
    for side in (0, 2):
        _hoop(m, side, 0, 14, 10)
    front = _ground((6, 5), (-6, -5))
    for s in SIGNS:
        front.append(_pad(m, 10*s, -9*s, 4, True, tile=TEAL))
        _trench(m, 10*s, 9*s, False)
    return _line(front, (10, 12, 10, 12), [(10, -2, 9), (-10, -2, -9)])


def _lance(m, x, z, h):
    _stem(m, x, z, 1, h-2)
    m.box(x-1, h-3, z, x+1, h-1, z, RED)
    m.box(x, h-2, z, x, h, z, GOLD)
    m.put(x, h+1, z, LIT)


def _regalia(m, role, v):
    if role == 'rush':
        front = []
        for s in SIGNS:
            for k in range(4):
                x, z = s*(6+v*(k % 2)*4), s*(5+3*k)
                _lance(m, x, z, (4, 10, 6, 8)[k])
            front.extend(_ground((s*12, s*5), (-s*9, s*8)))
        return _line(front, (7, 13, 7, 13), _ground((5, -14)))
    if role == 'hide':
        front = []
        for i in range(4):
            # 错开的披风屏，前襟实心，后襟能透视下一处伏口。
            for u in span(5, 11):
                if v and u in (7, 8, 9):
                    continue
                d = 7+abs(u-8)//2
                _face(m, i, u, 1, d, u, 6, d, RED if u <= 8 else AMBER)
                _face(m, i, u, 7, d, u, 7, d, GOLD)
            front.append(_point(i, 8, 0, 11))
        return _line(front, (11, 7, 11, 7), _ground((15, 5)))
    if role == 'bow':
        front = []
        for i in range(4):
            x, z = _turn(10, 10, i)
            h = 2+(i if not v else (1-i)%4)
            front.append(_pad(m, x, z, h, i%2 == v, width=3, tile=RED))
            if v and i%2:
                _face(m, i, 5, 1, 5, 5, h+2, 8, HUSK)
            _face(m, i, 8, h+3, 14, 12, h+4, 15, ACCENT[6])
            _face(m, i, 10, 1, 15, 10, h+4, 15, BARK)
        return _line(front, (7, 12, 7, 12), _ground((6, 15)))
    if role == 'cut':
        front = []
        for s in SIGNS:
            x, z = 8*s, s*8
            _crown(m, x, 1, z, 4)
            _comb(m, x, 1, z, 2, RED)
            # 掀掉正对中线的三格，冠带内部可以直接穿行。
            for u in span(-1, 1):
                for d in span(2, 4):
                    for y in span(1, 6):
                        m.blocks.pop((x+u, y, z-s*d), None)
            front.append((x, 1, z))
            if v:
                front.append(_pad(m, -10*s, 9*s, 4))
            else:
                front.append((s*-8, 0, s*9))
        return _line(front, (13, 6, 13, 6), _ground((-5, -15)))
    if role == 'guard':
        front = []
        for i in range(4):
            _face(m, i, 5, 1, 10, 11, 1, 11, RED)
            _face(m, i, 10, 1, 6, 11, 2, 10, HUSK)
            _face(m, i, 10, 3, 8, 11, 3, 10, GOLD)
            front.append(_point(i, 6, 0, 6))
        _crown(m, 0, 10, 0, 6)
        return _line(front, (11, 11, 11, 11), _ground((-6, 15)))
    if role == 'spur':
        front = _ground((-6, 5), (6, -5))
        for side in (0, 2):
            for s in SIGNS:
                x, z = _turn(s*5, 10, side)
                _lance(m, x, z, 12)
            _face(m, side, -5, 8, 10, 5, 9, 10, ACCENT[6])
            _face(m, side, -3, 7, 10, 3, 7, 10, GOLD)
            x, z = _turn(10, 9, side)
            front.append(_pad(m, x, z, 4, tile=RED))
        return _line(front, (14, 8, 14, 8), _ground((-11, 10), (11, -10)))
    if role == 'crest':
        front = _ground((6, 6), (-6, -6))
        for s in SIGNS:
            _wing(m, s*3, 10, -s*7, s, 12, s)
            _tie(m, s*5, 10, -s*6)
            front.append(_pad(m, s*10, -9*s, 5, True, tile=ACCENT[6]))
            for k in range(3):
                y = 2+k*2
                m.box(s*(7+3*k), 1, 8*s, s*(8+3*k), y, 9*s, HUSK)
                m.box(s*(7+3*k), y, 8*s, s*(8+3*k), y, 9*s, GOLD)
        return _line(front, (9, 13, 9, 13), _ground((6, 14), (-6, -14)))

    # 四翅从王座上空向外张开。王冠稍向前倾，朝向南面的觐见阶。
    _bee(m, 0, 12, -2, 1, queen=True)
    _crown(m, 0, 15, 3, 4)
    front = _ground((0, 8), (-6, -5), (6, -5))
    for s in SIGNS:
        front.append(_pad(m, 10*s, -10, 5, True, tile=ACCENT[6]))
        m.box(8*s, 6, -13, 11*s, 12, -13, RED)
        for j in range(4):
            m.box((8+j)*s, 12, -13, (8+j)*s, 14+j%2, -13, GOLD)
        _lance(m, 7*s, 10, 10)
        _pad(m, 11*s, 9, 3, tile=RED)
    return _line(front, (13, 14, 13, 11), [(11, 3, 9), (-11, 3, 9)])


_FIGHTS = {1: _calyx, 2: _mill, 3: _strain, 4: _brood, 5: _flight, 6: _regalia}


def build(m: Model, name):
    """画入空模型。返回坐标均为支撑面，装配者负责凿门、交互与奖励。"""
    zone, role, variant = _PLANS[name]
    interior = _Interior()
    if _ROLES[role][0] in ('hall', 'cache'):
        spawns, loot = [], _gallery(interior, zone, role, variant)
    else:
        spawns, loot = _FIGHTS[zone](interior, role, variant)
    roof = _shell(m, name, interior)
    m.blocks.update(interior.blocks)
    for x, y, z, tile in interior.ties:
        for k in range(y+1, roof[x, z][0]):
            if (x, k, z) in m.blocks:
                break
            m.put(x, k, z, tile)
    _roots(m, zone, roof)
    return {'spawns': spawns, 'loot': loot}
