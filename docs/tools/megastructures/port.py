"""望舒空港。局部坐标只描述室内，四壁均可接驳，不推断跑道或机坪方向。"""

from blocks import Model, span


ROOMS = {
    'entry': ('lunar_express', 'freight_incline'),
    'hall': ('departure_lounge', 'crescent_diner', 'quarantine',
             'baggage_sort', 'boarding_sleeve', 'engine_shop'),
    'fight': ('security_check', 'split_racks', 'gate_ambush'),
    'switch': ('cabin_drawbar', 'belly_drawbar'),
    'side': ('control_tower', 'lost_property'),
    'core': ('nose_hangar', 'engine_hangar', 'transfer_dock'),
}

LABELS = {
    'lunar_express': '月面列车站',
    'freight_incline': '牵引车卸货坡',
    'departure_lounge': '弦月候机厅',
    'crescent_diner': '月牙餐厅',
    'quarantine': '入港检疫廊',
    'baggage_sort': '行李分拣井',
    'boarding_sleeve': '破损登机廊桥',
    'engine_shop': '机务解体间',
    'security_check': '双列安检厅',
    'split_racks': '错层货架区',
    'gate_ambush': '截停登机口',
    'cabin_drawbar': '残机客舱牵引锁',
    'belly_drawbar': '货舱腹部牵引锁',
    'control_tower': '塔台瞭望席',
    'lost_property': '遗失行李库',
    'nose_hangar': '西重修库·机鼻',
    'engine_hangar': '东重修库·拆翼',
    'transfer_dock': '中转干坞·尾门',
}

# 月岩承台、冷白蒙皮、墨蓝窗带。实体金属只用装饰板、型材和少量吊链。
MOON = 'ad_astra:moon_stone_bricks'
DECK = 'ad_astra:polished_moon_stone'
FLUTE = 'ad_astra:moon_pillar'
PLATE = 'ad_astra:iron_plating'
PANEL = 'ad_astra:iron_panel'
JOINT = 'ad_astra:iron_factory_block'
PIPE = 'ad_astra:iron_pillar'
LIT = 'ad_astra:glowing_iron_pillar'
SPAR = 'ad_astra:steel_pillar'
SKIN = 'light_gray_concrete'
WHITE = 'white_concrete'
GRAPHITE = 'ad_astra:moon_deepslate'
BLACK = 'black_concrete'
BAND = 'ad_astra:chiseled_moon_stone_bricks'
TEAL = 'cyan_concrete'
GLASS = 'gray_stained_glass'
LENS = 'light_blue_stained_glass'
LAMP = 'sea_lantern'
TUG = 'ad_astra:desh_plateblock'
SLAB = 'smooth_stone_slab'
DARK_SLAB = 'ad_astra:moon_stone_brick_slab'
SIDES = (-1, 1)
CORNERS = ((-1, -1), (1, -1), (1, 1), (-1, 1))


class _Bay:
    """在一个象限绘制。局部 +x、+z 指向外墙，必要时交换两轴。"""

    def __init__(self, model, sx=1, sz=1, swap=False):
        self.model = model
        self.sx, self.sz, self.swap = sx, sz, swap

    def xyz(self, x, y, z):
        return (self.sx*z, y, self.sz*x) if self.swap else (self.sx*x, y, self.sz*z)

    def _state(self, props):
        if self.swap and props.get('axis') in ('x', 'z'):
            props['axis'] = 'z' if props['axis'] == 'x' else 'x'
        if 'facing' in props:
            dx, dz = {'east': (1, 0), 'west': (-1, 0),
                      'north': (0, -1), 'south': (0, 1)}[props['facing']]
            x, _, z = self.xyz(dx, 0, dz)
            props['facing'] = ('east' if x > 0 else 'west') if x else (
                'south' if z > 0 else 'north')
        return props

    def put(self, x, y, z, block, **props):
        self.model.put(*self.xyz(x, y, z), block, **self._state(props))

    def box(self, x, y, z, X, Y, Z, block, **props):
        self.model.box(*self.xyz(x, y, z), *self.xyz(X, Y, Z), block, **self._state(props))


def _stripe(m, r, trim):
    """四端灯带接到同一枚月牙。只动整格地板，留给装配器自由选门。"""
    for s in SIDES:
        for swap in (False, True):
            b = _Bay(m, s, 1, True) if swap else _Bay(m, 1, s)
            for x in (-2, 2):
                b.box(x, 0, 3, x, 0, r, trim)
                for z in range(5, r, 5):
                    b.put(x, 0, z, LIT, axis='z')
            b.box(-1, 0, r-1, 1, 0, r-1, WHITE)
    for x in span(-3, 3):
        for z in span(-3, 3):
            d = x*x + z*z
            if d <= 10:
                paper = (x-1)**2 + (z+1)**2
                m.put(x, 0, z, WHITE if paper > 6 else trim)


def _wall(b, cargo, drum, v):
    # The middle 5x5 is a single flush knockout panel, including on unused faces.
    B, P = b.box, b.put
    B(-11, 1, 11, 11, 11, 11, SKIN)
    B(-11, 1, 11, 11, 1, 11, MOON)
    B(-11, 6, 11, 11, 6, 11, GRAPHITE)
    B(-2, 1, 11, 2, 5, 11, PLATE)
    B(-2, 6, 11, 2, 6, 11, TEAL if not cargo else BAND)
    P(0, 6, 11, LIT, axis='x')
    for s in SIDES:
        B(4*s, 2, 11, 10*s, 5, 11, GRAPHITE)
        B(4*s, 3 if cargo else 2, 11, 9*s, 3 if cargo else 4, 11, GLASS)
        B(4*s, 5, 11, 10*s, 5, 11, BAND)
        B(3*s, 1, 11, 3*s, 6, 11, GRAPHITE)
        P(3*s, 2, 11, TEAL if not cargo else PANEL)
        P(3*s, 5, 11, JOINT)
        B(10*s, 1, 11, 10*s, 10, 11, FLUTE, axis='y')
        B(4*s, 7, 11, 9*s, 7, 11, PANEL)
        if cargo:
            for u in (5, 9):
                B(s*u, 2, 11, s*u, 8, 11, PIPE, axis='y')
            B(6*s, 8, 11, 8*s, 8, 11, GLASS)
        elif not drum:
            B(5*s, 8, 11, 9*s, 9, 11, GLASS)
        P((8 if v == 1 else 5)*s, 5, 11, LIT, axis='x')
        # Chamfer, then a layered corner corbel above the service bays.
        B(10*s, 1, 10, 10*s, 8, 10, GRAPHITE)
        B(10*s, 6, 10, 10*s, 7, 10, PLATE)
    if drum:
        B(-9, 7, 11, 9, 9, 11, GLASS)
        for x in (-7, 0, 7):
            B(x, 7, 11, x, 10, 11, GRAPHITE)


def _vault(m, shape, v):
    """客厅用内收的采光穹顶，指廊用拱架，机库用带下弦的空腹梁。"""
    m.box(-11, 12, -11, 11, 12, 11, SKIN)
    m.edge(-11, 12, -11, 11, 12, 11, GRAPHITE)
    if shape == 'drum':
        for x in span(-10, 10):
            for z in span(-10, 10):
                d = x*x + z*z
                if d > 105:
                    m.box(x, 10 if d < 146 else 9, z, x, 11, z, PANEL)
                elif 75 <= d <= 105:
                    m.put(x, 11, z, WHITE)
                if 27 <= d <= 42:
                    m.put(x, 12, z, LENS if x*z else LAMP)
                if 42 < d <= 56:
                    m.put(x, 11, z, TEAL)
                if (abs(x) == abs(z) or x*z == 0) and 53 <= d <= 110:
                    m.put(x, 11, z, PLATE)
        return

    if shape == 'hangar':
        # 机背上方留两格净空，承力轨贴顶，通道两侧无下垂的梁头。
        for s in SIDES:
            m.box(s*7, 11, -10, s*7, 11, 10, SPAR, axis='z')
            m.box(s*6, 12, -10, s*6, 12, 10, GLASS)
            for z in (-9, -4, 3, 8):
                m.put(s*7, 11, z, LIT, axis='z')
        return

    factory = shape == 'cargo'
    beam_lines = ((-8, -3, 3, 8), (-8, -5, 0, 5, 8), (-7, -2, 6))[v]
    b = _Bay(m, swap=shape == 'gallery' and v == 2)
    for s in SIDES:
        b.box(10*s, 9, -10, 10*s, 11, 10, GRAPHITE)
        b.box(9*s, 10, -10, 9*s, 11, 10, PLATE)
        b.box(8*s, 11, -10, 8*s, 11, 10, WHITE)
        x = (6 if factory else 3)*s
        b.box(x, 12, -10, x, 12, 10, GLASS if factory else LENS)
        b.box(x+s, 11, -10, x+s, 11, 10, BAND)
    for z in beam_lines:
        if factory:
            b.box(-10, 11, z, 10, 11, z, PIPE, axis='x')
            b.box(-10, 9, z, 10, 9, z, GRAPHITE)
            for x in span(-10, 10):
                if x % 4 == 0:
                    b.put(x, 10, z, JOINT)
                elif x % 2:
                    b.put(x, 10, z, 'ad_astra:moon_stone_brick_stairs',
                          facing='west' if x % 4 == 1 else 'east', half='top')
            for x in (-7, 7):
                b.put(x, 9, z, LIT, axis='x')
        else:
            for x in span(-10, 10):
                a = abs(x)
                y = 11 if a <= 4 else 10 if a <= 7 else 9 if a <= 9 else 8
                b.box(x, y, z, x, 11, z, WHITE)
                if a in (4, 7, 9):
                    b.put(x, y-1, z, 'polished_diorite_stairs',
                          facing='east' if x > 0 else 'west', half='top')
                if a == 3:
                    b.put(x, y, z, LAMP)


def _shell(shape, v):
    m = Model()
    cargo = shape in ('cargo', 'hangar')
    m.box(-11, -1, -11, 11, -1, 11, MOON)
    m.box(-11, 0, -11, 11, 0, 11, DECK if cargo else 'smooth_stone')
    m.edge(-10, 0, -10, 10, 0, 10, GRAPHITE)
    for s in SIDES:
        for swap in (False, True):
            b = _Bay(m, s, 1, True) if swap else _Bay(m, 1, s)
            _wall(b, cargo, shape == 'drum', v)
    for sx, sz in CORNERS:
        b = _Bay(m, sx, sz)
        b.box(4, 0, 4, 9, 0, 9, BAND if cargo else DECK)
        b.box(5, 0, 5, 8, 0, 8, DECK if cargo else SKIN)
        b.put(9, 0, 9, LIT, axis='y')
        b.put(4, 0, 4, PANEL)
    _stripe(m, 11, GRAPHITE if cargo else TEAL)
    _vault(m, shape, v)
    return m


def _seats(b, x, z, n, y=1, facing='south'):
    b.box(x, y, z, x+n-1, y, z, 'dark_oak_stairs', facing=facing)
    for u in (x-1, x+n):
        b.put(u, y, z, SLAB, type='bottom')


def _case(b, x, y, z, colour):
    # Packed cloth and a short raised handle. No inventory or neighbouring block state.
    b.put(x, y, z, ('cyan_wool', 'blue_wool', 'brown_wool', 'red_wool')[colour % 4])
    b.put(x, y+1, z, DARK_SLAB, type='bottom')


def _belt(b, x, z, end, y=1):
    b.box(x, y, z, x, y, end, BLACK)
    for u in (x-1, x+1):
        b.box(u, y, z, u, y, end, SLAB, type='bottom')
    for w in range(z+1, end+1, 3):
        b.put(x, y, w, GRAPHITE)


def _pallet(b, x, z, height, y=1, colour=BAND):
    b.box(x-1, y, z-1, x+1, y, z+1, 'spruce_planks')
    b.box(x-1, y+1, z-1, x+1, y+height, z+1, colour)
    b.box(x, y+1, z-1, x, y+height, z+1, PLATE)
    b.box(x-1, y+height, z, x+1, y+height, z, GRAPHITE)
    b.put(x, y+height, z, JOINT)


def _tractor(b, x, z, y=1, cab=True):
    """低鼻牵引车，朝局部 -Z，沿 +Z 留出挂钩。"""
    for dx in SIDES:
        for dz in (0, 3):
            b.put(x+dx, y, z+dz, BLACK)
        b.box(x+dx, y+1, z, x+dx, y+1, z+3, TUG)
        b.put(x+dx, y+1, z, LIT, axis='z')
    b.box(x, y, z, x, y+1, z+3, GRAPHITE)
    b.put(x, y+1, z, TUG)
    b.put(x, y+1, z+3, JOINT)
    if cab:
        b.box(x-1, y+2, z+1, x+1, y+2, z+1, GLASS)
        b.box(x-1, y+3, z+1, x+1, y+3, z+2, SLAB, type='bottom')
        for dx in SIDES:
            b.put(x+dx, y+2, z+2, TUG)
    else:
        b.put(x, y+2, z+2, 'ad_astra:moon_stone_brick_stairs', facing='south')


def _lunar_express(m, v):
    # 相对的两截车厢让出完整横穿口，行李带插进站台下，不穿出模板。
    for s in SIDES:
        b = _Bay(m, s, -1)
        B, P = b.box, b.put
        van = (s == 1 and v == 2)
        door = 5 if s == -1 or v == 1 else 7
        for z in (7, 9):
            B(3, 0, z, 10, 0, z, GRAPHITE)
            for x in (4, 8):
                P(x, 1, z, BLACK)
        B(3, 2, 6, 9, 2, 10, PLATE)
        B(3, 5, 6, 9, 5, 10, WHITE)
        B(4, 6, 7, 9, 6, 9, SKIN)
        B(5, 7, 8, 8, 7, 8, DARK_SLAB, type='bottom')
        for z in (6, 10):
            B(3, 3, z, 9, 3, z, TEAL)
            B(3, 4, z, 9, 4, z, GRAPHITE if van else GLASS)
            for x in (4, 9):
                B(x, 3, z, x, 4, z, WHITE)
        B(9, 3, 7, 9, 4, 9, PANEL)
        B(3, 3, 7, 3, 4, 9, GLASS)
        B(3, 2, 7, 3, 2, 9, BAND)
        for z in (7, 9):
            P(3, 3, z, LAMP)
            P(3, 5, z, 'polished_diorite_stairs', facing='east')
        for u in (door, door+1):
            for y in (3, 4):
                m.blocks.pop(b.xyz(u, y, 6))
            P(u, 1, 4, 'polished_andesite_stairs', facing='south')
            P(u, 2, 5, 'polished_andesite_stairs', facing='south')
            P(u, 1, 5, DECK)
            P(u, 5, 6, LIT, axis='x')
        if van:
            for x in (5, 7, 8):
                _case(b, x, 3, 9, x)
        else:
            _seats(b, 5, 9, 3, y=3)
        # 车底分出行李带。另半边是空出的接人台。
        if (s == -1) != (v == 1):
            x = 8 if door == 5 else 4
            _belt(b, x, 3, 6)
            _case(b, x, 2, 3, v)
        else:
            _case(b, 4 if door == 7 else 8, 1, 4, 2+v)

    for s in SIDES:
        b = _Bay(m, s, 1)
        if s == 1 and v != 0:
            _tractor(b, 7, 4, cab=v == 2)
            _case(b, 5, 1, 8, 3)
        else:
            _seats(b, 4, 6+v, 4-v)
            _seats(b, 6, 9, 3)
            _case(b, 8-v, 1, 4, v)
        b.box(4, 6, 5, 9, 6, 5, TEAL)
        for x in (4, 9):
            b.box(x, 7, 5, x, 11, 5, 'chain', axis='y')
            b.put(x, 6, 5, LAMP)


def _ramp(b, x, z, w, h):
    """A broad walk-up including its side profile and a solid landing."""
    for i in range(h):
        if i:
            b.box(x, 1, z+i, x+w-1, i, z+i, MOON)
        b.box(x, i+1, z+i, x+w-1, i+1, z+i, 'polished_andesite_stairs', facing='south')
    b.box(x, 1, z+h, x+w-1, h, z+h, DECK)


def _freight_incline(m, v):
    for i, (sx, sz) in enumerate(CORNERS):
        b = _Bay(m, sx, sz)
        if i in ((0, 1), (0, 2), (3,))[v]:
            h = (2, 3, 3)[v]
            u = 4 if i == 0 else 7
            _ramp(b, u, 7-h, 3, h)
            b.box(3, h, 7, 10, h, 9, PLATE)
            b.box(3, h, 7, 10, h, 7, BAND)
            for x in (3, 6, 10):
                b.box(x, 1, 9, x, h, 9, PIPE, axis='y')
                b.put(x, h, 7, LIT, axis='x')
            _pallet(b, 8 if u == 4 else 4, 8, 2, h+1, TEAL)
        elif i == 2 or (v == 1 and i == 1):
            _pallet(b, 7, 6, 3, colour=SKIN)
            _pallet(b, 4, 8, 1)
        else:
            _tractor(b, 5+v, 3, cab=i != 0)
            b.box(5+v, 1, 7, 5+v, 1, 8, PIPE, axis='z')
            b.box(4+v, 1, 9, 6+v, 1, 9, GRAPHITE)
            _case(b, 5+v, 2, 9, i)
    # 悬吊空货叉与坡顶平行，三种卸货状态对应不同吊点。
    x = (-5, 7, -7)[v]
    m.box(x-2, 8, -10, x-2, 8, 10, SPAR, axis='z')
    m.box(x+2, 8, -10, x+2, 8, 10, SPAR, axis='z')
    # 坡道侧收短吊链，叉尖停在首级之前；托盘侧仍然低挂。
    z, fork_y = ((-4, 5), (-4, 3), (3, 5))[v]
    m.box(x-2, 7, z, x+2, 7, z, PANEL)
    for u in (x-2, x+2):
        m.box(u, fork_y+1, z, u, 6, z, 'chain', axis='y')
        m.put(u, fork_y, z, JOINT)
        m.put(u+(1 if u < x else -1), fork_y, z, DARK_SLAB, type='top')


def _departure_lounge(m, v):
    # 开放的月球仪：剖开的两片弧面、斜切的轨道和一颗附着的小卫星。
    for x in span(-5, 5):
        for z in span(-5, 5):
            d = x*x + z*z
            if 16 <= d <= 26:
                y = 7 + (x+5)//4
                m.put(x, y, z, SLAB, type='top')
                if (x+5) % 4 == 0:
                    m.put(x, y, z, PLATE)
                    m.put(x, y-1, z, PLATE)
    for z in (-4, 4):
        m.put(0, 8, z, PLATE)
        m.box(0, 9, z, 0, 11, z, 'chain', axis='y')
    m.put(4, 9, 0, PLATE)
    m.box(4, 10, 0, 4, 11, 0, 'chain', axis='y')
    m.put(-5, 7, 0, LAMP)
    m.box(0, 9, 0, 0, 11, 0, PIPE, axis='y')
    for y, r in ((6, 1), (7, 2), (8, 2), (9, 1)):
        for x in span(-r, r):
            for z in span(-r, r):
                if x*x + z*z <= r*r+1:
                    m.put(x, y, z, 'calcite' if x-z < 1 else DECK)
    m.put(0, 6, 0, LAMP)

    for i, (sx, sz) in enumerate(CORNERS):
        b = _Bay(m, sx, sz, swap=i == 1 or (v == 2 and i == 2))
        if i == (1, 3, 0)[v]:
            # 儿童区的软垫、小火箭和被推散的积木。
            b.box(4, 0, 4, 9, 0, 9, 'light_blue_wool')
            b.box(5, 0, 5, 8, 0, 8, 'white_wool')
            b.box(7, 1, 7, 7, 4, 7, WHITE)
            b.put(7, 3, 7, TEAL)
            b.put(7, 5, 7, 'red_wool')
            for dx, dz, face in ((0, 1, 'north'), (0, -1, 'south'),
                                 (1, 0, 'west'), (-1, 0, 'east')):
                b.put(7+dx, 1, 7+dz, 'birch_stairs', facing=face)
            b.put(4, 1, 6, 'red_wool')
            b.put(5, 1, 4, 'blue_wool')
        else:
            count = (4, 2, 3)[(v+i) % 3]
            _seats(b, 4, 5+i % 2, count)
            if v != 2 or i == 1:
                _seats(b, 6, 8, 3, facing='north')
            _case(b, 5 if i % 2 else 9, 1, 7, v+i)
            b.put(9, 1, 4, 'dark_oak_stairs', facing='east')


def _crescent_diner(m, v):
    for i, (sx, sz) in enumerate(CORNERS):
        b = _Bay(m, sx, sz, swap=i == 3 or (v == 1 and i == 2))
        if i in ((0,), (1, 2), (3,))[v]:
            # L 形备餐台、带托盘的出餐口与分层遮篷。
            b.box(4, 1, 4, 9, 1, 4, 'stripped_spruce_wood', axis='y')
            b.box(4, 1, 5, 4, 1, 8, 'stripped_spruce_wood', axis='y')
            b.box(4, 2, 4, 9, 2, 4, SLAB, type='bottom')
            b.box(4, 2, 5, 4, 2, 8, SLAB, type='bottom')
            b.box(6, 1, 9, 9, 1, 9, GRAPHITE)
            for x in (6, 9):
                b.box(x, 2, 9, x, 4, 9, 'birch_planks')
            b.box(7, 4, 9, 8, 4, 9, 'spruce_slab', type='top')
            for x, z in ((4, 4), (9, 4), (4, 8)):
                b.box(x, 2, z, x, 5, z, PIPE, axis='y')
                b.put(x, 4, z, LAMP)
            for u in range(5):
                b.box(4+u, 5, 4, 4+u, 5, 8-u, 'birch_planks')
                b.put(4+u, 5, 8-u, TEAL)
            b.put(9, 5, 4, TEAL)
            for x in (6, 8):
                b.put(x, 1, 3, 'spruce_stairs', facing='north')
        else:
            # 从撤走双桌，到临窗长桌，再到挪开的对坐卡座。
            x = 5+(i+v) % 3
            z = 6 if v == 0 else 7
            n = 3 if v == 1 else 2
            b.box(x, 1, z, x+n-1, 1, z, 'spruce_slab', type='top')
            b.put(x, 1, z, 'stripped_birch_log', axis='y')
            b.put(x, 2, z, 'white_carpet')
            _seats(b, x, z+1, n)
            if i != v:
                _seats(b, x, z-1, n, facing='north')
            else:
                b.put(x-2, 1, 4, 'dark_oak_stairs', facing='west')
                _case(b, 9, 1, z-2, i)
            b.box(x, 6, z, x, 11, z, 'chain', axis='y')
            b.put(x, 5, z, LAMP)
            b.box(x-1, 5, z, x-1, 5, z, 'birch_slab', type='top')
            b.put(x+1, 5, z, 'birch_slab', type='top')


def _quarantine(m, v):
    # 可从两端穿过的玻璃留观室。撤走的床留下两条平行的地脚线。
    for i, (sx, sz) in enumerate(CORNERS):
        b = _Bay(m, sx, sz, swap=i % 2 == v % 2)
        if i in ((0, 3), (0, 2), (1,))[v]:
            for x in (4, 9):
                b.box(x, 1, 4, x, 1, 9, PLATE)
                b.box(x, 2, 4, x, 4, 9, LENS)
                for z in (4, 9):
                    b.box(x, 1, z, x, 5, z, PIPE, axis='y')
                    b.put(x, 4, z, LIT, axis='y')
            b.box(4, 5, 4, 9, 5, 9, WHITE)
            b.box(5, 5, 5, 8, 5, 8, BAND)
            b.box(6, 5, 4, 7, 5, 4, TEAL)
            for x in (5, 8):
                b.box(x, 0, 4, x, 0, 9, WHITE)
                b.put(x, 5, 7, LAMP)
            if i != 2:
                b.box(8, 1, 5, 8, 1, 7, SLAB, type='top')
                b.put(8, 1, 8, 'birch_stairs', facing='south')
                b.put(8, 2, 7, 'white_carpet')
        else:
            _seats(b, 6, 9, 3)
            x = 5+v
            b.box(x, 1, 4, x, 1, 7, SKIN)
            b.box(x, 2, 5, x, 3, 7, GLASS)
            b.box(x, 4, 4, x, 4, 7, TEAL)
            b.put(x, 2, 4, SLAB, type='bottom')
            b.put(x, 4, 4, LAMP)
            _case(b, x+2, 1, 5, i)


def _baggage_sort(m, v):
    # 两条分拣线一高一低。落带一侧可从检修台绕到管井背面。
    for s in SIDES:
        x = 6 if s < 0 else 7
        lifted = (s < 0, s > 0, True)[v]
        b = _Bay(m, s, 1)
        if lifted:
            _belt(b, x, -10, 10, 6)
            for z in (-9, -3, 1, 4, 7):
                _case(b, x, 7, z, z+v)
        for t in SIDES:
            b = _Bay(m, s, t)
            if lifted and (s == t or v == 1):
                # 弧角玻璃竖井，透明侧窗里卡着两件行李。
                b.box(x-1, 1, 7, x+1, 5, 7, GLASS)
                b.box(x-1, 1, 9, x+1, 5, 9, BAND)
                for dx in SIDES:
                    b.box(x+dx, 1, 8, x+dx, 5, 8, PIPE, axis='y')
                    b.put(x+dx, 3, 8, LIT, axis='y')
                b.put(x, 2, 8, 'brown_wool')
                b.put(x, 3, 8, GRAPHITE)
                _case(b, x, 4, 8, 1)
                b.put(x, 1, 8, BLACK)
                _belt(b, x, 3, 6)
                _case(b, x, 2, 4, 3)
            elif s == -t:
                if lifted:
                    # 平台与上行皮带只差一阶。入口落在两条边梁之间，避开行李。
                    _ramp(b, 3, 3, 2, 5)
                    b.box(3, 5, 8, x-2, 5, 9, PLATE)
                    b.box(x-1, 6, 8, x-1, 6, 9, 'polished_andesite_stairs', facing='east')
                    b.box(3, 1, 9, 3, 5, 9, FLUTE, axis='y')
                    b.put(3, 5, 8, LAMP)
                else:
                    _ramp(b, 3, 3, 2, 4)
                    b.box(3, 4, 7, 9, 4, 9, PLATE)
                    b.box(9, 1, 9, 9, 4, 9, FLUTE, axis='y')
                    b.box(5, 5, 7, 8, 5, 7, GLASS)
                    b.put(8, 5, 8, LAMP)
                _belt(b, 7, 3, 6)
            else:
                _belt(b, x, 3, 9)
                for z in (4, 7, 9):
                    _case(b, x, 2, z, z+v)
                b.box(x-2, 1, 8, x-2, 5, 8, JOINT)
                b.box(x-2, 5, 8, x+2, 5, 8, GRAPHITE)
                b.box(x+2, 1, 8, x+2, 5, 8, PIPE, axis='y')
                b.put(x, 5, 8, LAMP)


def _boarding_sleeve(m, v):
    """仅室内留存的一截伸缩套筒，两头都止于接驳墙内侧。"""
    broken = ((-7, -6, -5), (4, 5, 6, 7), (-5, 5, 6))[v]
    for t in SIDES:
        for k in span(3, 10):
            z = k*t
            w = 4 if k < (7, 5, 9)[v] else 5
            rib = k in (3, 6, 9, 10)
            m.box(-w, 0, z, w, 0, z, SKIN if rib else DECK)
            m.box(-w+1, 6, z, w-1, 6, z, PLATE if rib else GLASS)
            m.put(0, 6, z, LIT if rib else WHITE, **({'axis': 'z'} if rib else {}))
            for s in SIDES:
                x = w*s
                m.put(x-s, 0, z, TEAL)
                if z in broken and s == (1 if v == 1 else -1):
                    if k % 2:
                        m.put(x, 5, z, JOINT)
                        m.put(x, 4, z, 'chain', axis='y')
                    m.put(x, 6, z, GRAPHITE)
                    continue
                m.put(x, 1, z, BAND)
                m.box(x, 2, z, x, 4, z, PANEL if rib else GLASS)
                m.put(x, 5, z, TEAL if rib else WHITE)
                m.put(x, 6, z, GRAPHITE)
        b = _Bay(m, 1 if v == 1 else -1, t)
        if any(k*t in broken for k in range(3, 10)):
            b.box(5, 0, 5, 10, 0, 7, PLATE)
            b.box(8, 1, 8, 9, 2, 8, PANEL)
            b.box(9, 3, 8, 9, 4, 8, PIPE, axis='y')
            b.box(8, 4, 8, 9, 4, 8, JOINT)
            _case(b, 7, 1, 4, v)
        else:
            _seats(b, 7, 8, 2)
        _case(_Bay(m, -b.sx, t), 7, 1, 5+v, v+1)


def _fan(b, x, y, z, stripped=False, flush=False):
    """外径七格的拆散风扇段。仅保留环壳、毂和四片残叶。"""
    for u in span(-3, 3):
        for w in span(-3, 3):
            d = u*u + w*w
            if d > 12 or (stripped and u > 0 and w > 0):
                continue
            b.put(x+u, y+w, z+1, BLACK if d <= 6 else BAND)
            if d >= 7:
                b.put(x+u, y+w, z, PLATE if d <= 10 else SKIN)
            elif (w == 0 and u or u == 0 and w):
                b.put(x+u, y+w, z, GRAPHITE)
    for u, w in ((-2, 1), (1, 2), (2, -1), (-1, -2)):
        if stripped and u > 0:
            continue
        b.put(x+u, y+w, z, PANEL)
    hub = z if flush else z-1
    b.box(x, y, hub, x, y, z+1, PIPE, axis='z')
    b.put(x, y, hub, JOINT)


def _engine_shop(m, v):
    # 压在两只鞍座上的风扇与推到一边的导流罩。备件是可拆的普通型材。
    for i, (s, t) in enumerate(CORNERS):
        b = _Bay(m, s, t, swap=(i == 2 and v != 1))
        if i == 0 or i == (2, 1, 0)[v]:
            z = (8, 7, 6)[v]
            for x in (4, 8):
                b.box(x, 1, z-1, x, 1, z+2, GRAPHITE)
                b.put(x, 2, z+1, JOINT)
            _fan(b, 6, 4, z, stripped=i != 0 or v == 2)
        elif i == 3:
            for z in (5, 8):
                b.box(4, 1, z, 9, 1, z, 'spruce_planks')
            for x in range(5, 9, 2):
                b.box(x, 2, 4, x, 2, 9-v, SPAR, axis='z')
                b.put(x, 2, 4, JOINT)
            b.box(4, 1, 5, 4, 5, 5, PIPE, axis='y')
            b.box(4, 5, 5, 7, 5, 5, PLATE)
            b.put(7, 5, 5, LAMP)
        elif v == 1:
            _tractor(b, 6, 4)
        else:
            for x in (5, 8):
                b.box(x, 1, 5, x, 3, 9, BAND)
                b.box(x, 3, 5, x, 3, 9, PLATE)
                b.box(x, 4, 5, x, 4, 9, SLAB, type='bottom')
            b.box(6, 1, 5, 7, 1, 9, GRAPHITE)
            b.box(6, 2, 7, 7, 2, 7, PIPE, axis='x')


# 两条战斗轴都留足九格宽、七格高。利用四角换位，遮挡不落在轴上。
def _security_check(m, v):
    for i, (s, t) in enumerate(CORNERS):
        b = _Bay(m, s, t, swap=(i == 1 and v != 1) or (i == 3 and v == 2))
        if i in ((0, 1, 3), (0, 2), (2,))[v]:
            # 两格人行检查框与一条被小件占住的输送槽共用中柱。
            z = 6+(i+v) % 3
            for x in (5, 8):
                b.box(x, 1, z, x, 4, z, PLATE)
                b.put(x, 3, z, LIT, axis='y')
                b.put(x, 1, z, GRAPHITE)
            b.box(5, 5, z, 8, 5, z, TEAL)
            b.box(6, 4, z, 7, 4, z, WHITE)
            b.box(9, 1, 5, 9, 1, 10, BLACK)
            b.box(10, 1, z, 10, 4, z, GRAPHITE)
            b.box(8, 4, z, 10, 4, z, BAND)
            _case(b, 9, 2, z-1, v+i)
            if v == 0:
                b.box(5, 1, z+1, 5, 1, 9, SLAB, type='bottom')
        elif i == 1:
            b.box(6, 1, 5, 6, 1, 8, SKIN)
            b.box(6, 2, 6, 6, 3, 8, GLASS)
            b.box(6, 4, 5, 6, 4, 8, WHITE)
            b.put(6, 4, 5, LAMP)
            b.put(8, 1, 7, 'dark_oak_stairs', facing='east')
        else:
            _seats(b, 6, 8, 2 if v == 2 else 3)
            _case(b, 8, 1, 5, i)
            if v == 2:
                b.box(5, 1, 5, 5, 2, 7, BAND)
                b.put(5, 3, 7, LIT, axis='x')


def _split_racks(m, v):
    for i, (s, t) in enumerate(CORNERS):
        b = _Bay(m, s, t, swap=i in ((1,), (2, 3), (0, 2))[v])
        if i in ((0, 2), (1,), (0, 1, 3))[v]:
            # 侧梯直接接上层空架。下层有净高两格的贯通空格。
            _ramp(b, 5, 5, 2, 3)
            for x in (7, 10):
                for z in (5, 9):
                    b.box(x, 1, z, x, 6, z, PIPE, axis='y')
                    b.put(x, 2, z, LIT, axis='y')
            b.box(7, 3, 5, 10, 3, 9, PANEL)
            b.box(5, 3, 8, 7, 3, 9, PLATE)
            b.box(7, 6, 5, 10, 6, 9, GRAPHITE)
            b.box(8, 6, 6, 9, 6, 8, SLAB, type='top')
            if (i+v) % 2:
                b.box(9, 1, 6, 10, 2, 7, 'spruce_planks')
                b.box(9, 2, 6, 10, 2, 6, BAND)
            else:
                b.box(9, 4, 6, 10, 5, 7, SKIN)
                b.box(9, 4, 7, 10, 4, 7, TEAL)
        elif i != 2:
            _pallet(b, 6+v, 7, 1+v)
            _case(b, 9, 1, 5, 0)
        else:
            _tractor(b, 7, 6, cab=False)


def _gate_ambush(m, v):
    # 玻璃后先见人影；横移可绕开压在折叠舱门下的地勤车。
    for i, (s, t) in enumerate(CORNERS):
        b = _Bay(m, s, t, swap=i in ((3,), (0, 2), (2, 3))[v])
        if i in ((0, 1), (0, 2, 3), (1, 3))[v]:
            for x in (5, 10):
                b.box(x, 1, 8, x, 6, 8, GRAPHITE)
                b.box(x, 5, 7, x, 6, 7, PANEL)
                b.put(x, 4, 8, LAMP)
                b.put(x, 1, 7, 'ad_astra:moon_stone_brick_stairs', facing='south')
            b.box(5, 6, 7, 10, 6, 8, WHITE)
            b.box(6, 5, 8, 9, 5, 8, BAND)
            b.box(6, 5, 7, 9, 5, 7, SLAB, type='top')
            b.box(5, 1, 5, 5, 1, 6, TEAL)
            b.box(5, 2, 5, 5, 4, 7, GLASS)
            b.box(5, 5, 5, 5, 5, 6, PANEL)
            if i == v:
                b.box(6, 1, 8, 7, 3, 8, SKIN)
                b.box(6, 3, 8, 7, 3, 8, GLASS)
            elif i == 3:
                _case(b, 9, 1, 7, v)
        elif i == 2 or v == 1:
            _tractor(b, 7, 5, cab=v != 1)
        else:
            b.box(6, 1, 6, 8, 1, 6, PLATE)
            b.box(6, 2, 6, 7, 2, 6, SLAB, type='bottom')
            b.put(9, 1, 7, 'dark_oak_stairs', facing='east')


def _drawbar(m, v):
    # 鼻轮叉—牵引杆—灯圈锁销。白色嵌线收向中央五格平台，不假设哪面接主路。
    x = (5, 6, 7)[v]
    b = _Bay(m, -1 if v == 1 else 1, 1)
    for dx in SIDES:
        b.box(x+dx, 1, 8, x+dx, 2, 9, BLACK)
        b.put(x+dx, 2, 8, JOINT)
        b.box(x+dx, 1, 4, x+dx, 1, 5, TEAL)
        b.put(x+dx, 2, 4, LIT, axis='z')
        b.box(x+dx, 0, 3, x+dx, 0, 8, WHITE)
    b.box(x, 1, 9, x, 5, 9, SPAR, axis='y')
    b.box(x-1, 3, 9, x+1, 3, 9, PANEL)
    b.box(x-2, 6, 9, x+2, 6, 10, GRAPHITE)
    b.box(x-1, 7, 9, x+1, 7, 10, WHITE)
    b.box(x, 1, 5, x, 1, 8, PIPE, axis='z')
    b.put(x, 1, 4, JOINT)
    b.put(x, 2, 4, PIPE, axis='y')
    b.put(x, 3, 4, LAMP)
    b.box(x-1, 0, 3, 2, 0, 3, WHITE)
    b.put(x, 0, 3, LIT, axis='z')


def _cabin_drawbar(m, v):
    _drawbar(m, v)
    # 舷窗和内衬只在客舱一侧保留。断面可上，另一半暴露在拆除工位上。
    for s in SIDES:
        b = _Bay(m, s, -1)
        cut = s == -1 and v != 1
        end = 6 if cut else 9
        b.box(3, 2, 5, end, 2, 9, PLATE)
        b.box(3, 3, 9, end, 5, 9, WHITE)
        b.box(3, 4, 9, end, 4, 9, BAND)
        for x in range(3, end+1, 2):
            b.put(x, 4, 9, GLASS)
            b.box(x, 1, 6, x, 1, 9, GRAPHITE)
            b.box(x, 6, 5, x, 6, 9, PIPE, axis='z')
            b.box(x, 7, 6, x, 7, 8, WHITE)
            b.put(x, 6, 7, LIT, axis='x')
            if x > 5:
                b.box(x, 3, 5, x, 5, 5, SKIN)
                b.put(x, 4, 5, GLASS)
        _ramp(b, 3, 3, 2, 2)
        if cut:
            _case(b, 6, 3, 8, 3)
            b.box(8, 1, 6, 9, 1, 8, PANEL)
            b.put(8, 2, 7, PIPE, axis='x')
        else:
            _seats(b, 5, 8, 3, y=3)
            if v == 1:
                b.box(6, 6, 5, 9, 6, 9, SKIN)
    m.box(-3, 7, -8, 3, 7, -6, SKIN)
    m.box(-3, 6, -7, 3, 6, -7, BAND)
    b = _Bay(m, 1 if v == 1 else -1, 1)
    if v == 2:
        _pallet(b, 7, 6, 2, colour=SKIN)
    else:
        _tractor(b, 6, 4, cab=v == 1)


def _belly_drawbar(m, v):
    _drawbar(m, v)
    # 开腹后的横向肋框和上方剥落的槽板。由两排货物之间能直接看见锁销。
    for x in (-9, -6, -3, 3, 6, 9):
        for t in SIDES:
            m.box(x, 6, t*7, x, 7, t*8, PLATE)
            m.box(x, 6, t*4, x, 6, t*6, PANEL)
            m.put(x, 6, t*7, LIT, axis='z')
        m.box(x, 6, -3, x, 6, 3, GRAPHITE)
    for z in (-8, 8, -3, 3):
        m.box(-10, 7, z, 10, 7, z, PIPE, axis='x')
    for s in SIDES:
        m.box(9*s, 1, -8, 9*s, 6, -8, FLUTE, axis='y')
        m.box(9*s, 1, 8, 9*s, 6, 8, FLUTE, axis='y')
        b = _Bay(m, s, -1)
        if s == -1 and v != 2:
            _belt(b, 5, 3, 9)
            _case(b, 5, 2, 4+v, 0)
            _case(b, 5, 2, 8, 2)
        else:
            _pallet(b, 5+v, 6, 2+v, colour=TEAL)
            if v == 0:
                _pallet(b, 8, 4, 1, colour=SKIN)
    b = _Bay(m, 1 if v == 1 else -1, 1)
    _pallet(b, 5, 8, 2 if v == 0 else 1, colour=SKIN)
    if v != 2:
        _case(b, 8, 1, 4, 3)


def _control_tower(m, v):
    # 半层临窗席。望远镜的基座、俯仰轴与带遮光圈的镜筒均为静态构件。
    for i, (s, t) in enumerate(CORNERS):
        b = _Bay(m, s, t, swap=i in (1, 2))
        if i in ((0, 2), (2, 3), (0, 1, 3))[v]:
            _ramp(b, 3, 3, 3, 5)
            b.box(3, 5, 8, 9, 5, 10, PLATE)
            b.box(6, 5, 4, 10, 5, 9, PLATE)
            for x, z in ((6, 4), (9, 9), (9, 4)):
                b.box(x, 1, z, x, 5, z, FLUTE, axis='y')
                b.put(x, 3, z, LIT, axis='y')
            b.box(6, 6, 4, 6, 6, 6, GLASS)
            b.box(6, 6, 4, 10, 6, 4, BAND)
            b.box(3, 6, 9, 5, 6, 9, PANEL)
            b.put(5, 6, 9, LIT, axis='z')
            b.put(8, 6, 7, JOINT)
            b.box(8, 7, 6, 8, 7, 8, PIPE, axis='z')
            b.put(8, 7, 9, LENS)
            b.put(8, 7, 5, GRAPHITE)
            b.put(9, 6, 6, 'dark_oak_stairs', facing='north')
        else:
            _seats(b, 5, 8, 3)
            b.box(5, 1, 6, 8, 1, 6, BAND)
            for x in (5, 8):
                b.put(x, 2, 6, SLAB, type='bottom')
            # 失物库也有同样的双联行李托盘。
            _case(b, 6, 2, 6, 1)
            _case(b, 7, 2, 6, 3)
    # 穹顶下的收发天线剖面，抛物形背板对着喇叭口。
    m.box(0, 7, 0, 0, 11, 0, SPAR, axis='y')
    m.box(-1, 8, 0, 1, 8, 0, JOINT)
    b = _Bay(m, 1, -1 if v == 0 else 1, swap=v == 2)
    for x in span(-4, 4):
        z = 1-(x*x)//6
        b.box(x, 7, z, x, 9, z, WHITE)
        b.put(x, 8, z, TEAL)
        if abs(x) in (3, 4):
            b.put(x, 8, z+1, PLATE)
    b.box(0, 8, -3, 0, 8, 0, PIPE, axis='z')
    b.put(0, 8, -4, LAMP)


def _lost_property(m, v):
    for i, (s, t) in enumerate(CORNERS):
        b = _Bay(m, s, t, swap=i == 1 or (v == 2 and i == 0))
        if i == (0, 2, 1)[v]:
            # 撤空的认领柜台，蓝红两件在同一托盘上。
            b.box(4, 1, 4, 9, 1, 4, PANEL)
            b.box(4, 1, 5, 4, 1, 8, 'spruce_planks')
            _case(b, 6, 2, 4, 1)
            _case(b, 7, 2, 4, 3)
            b.put(8, 1, 7, 'dark_oak_stairs', facing='south')
            b.box(4, 2, 8, 4, 5, 8, FLUTE, axis='y')
            b.box(4, 5, 4, 4, 5, 8, TEAL)
            b.box(4, 5, 4, 9, 5, 4, TEAL)
            b.box(9, 2, 4, 9, 5, 4, PIPE, axis='y')
            b.put(6, 5, 4, LAMP)
        elif i == 3 and v:
            _belt(b, 5, 3, 9)
            _case(b, 5, 2, 6, 0)
            _pallet(b, 8, 8, 1, colour='brown_wool')
        else:
            # 面向过道的通透格架，空格和放倒的软包交错。
            z = (8, 6, 5)[(v+i) % 3]
            for x in (3, 6, 9):
                b.box(x, 1, z, x, 6, z, 'stripped_spruce_log', axis='y')
                b.put(x, 5, z, LIT, axis='x')
            for y in (1, 4, 7):
                b.box(3, y, z, 9, y, z, 'birch_planks')
            for j, x in enumerate((4, 5, 7, 8)):
                if j != i:
                    _case(b, x, 2 if j % 2 else 5, z, j+v)
            _case(b, 8, 1, z-2, i)
            if i == 2 and v == 1:
                b.box(4, 1, 9, 6, 1, 9, 'spruce_slab', type='bottom')
                b.put(5, 1, 9, 'white_wool')


def _stand(m, v):
    # 机位边界、牵引槽与轮胎压过的停机圆。战斗面上不铺半砖或轨道。
    m.disk(0, 0, 0, 7, SKIN, inner=6.4)
    for s in SIDES:
        for t in SIDES:
            b = _Bay(m, s, t)
            b.box(8, 0, 3, 8, 0, 8, TUG)
            b.box(3, 0, 8, 8, 0, 8, TUG)
            for i in (4, 7):
                b.put(i, 0, 8, WHITE)
                b.put(8, 0, i, WHITE)
            b.put(8, 0, 8, LAMP)
        m.box(s, 0, -10, s, 0, -4, PLATE)
    side = (-1, 1, -1)[v]
    _wing_stair(_Bay(m, side, 1))
    return side


def _wing_stair(b):
    # 地面路线保留，侧梯到达翼面；最后两踏悬挑在门侧，门前五格高不封。
    # 仅收起梯脚内角的包柱下段，保留两面外墙和上方的托臂。
    for y in range(1, 5):
        p = b.xyz(10, y, -10)
        if b.model.blocks.get(p, (None,))[0] == GRAPHITE:
            del b.model.blocks[p]
    _ramp(b, 9, -9, 2, 6)
    for y in (7, 8):
        b.box(9, y, y-10, 10, y, y-10, 'polished_andesite_stairs', facing='south')
        b.box(9, y-1, y-10, 10, y-1, y-10, GRAPHITE)
    b.box(4, 8, -1, 10, 8, 1, PLATE)
    b.box(4, 8, 0, 10, 8, 0, TEAL)
    for x in (4, 9):
        b.put(x, 8, -1, LIT, axis='x')
        b.put(x, 8, 1, LIT, axis='x')
    b.box(5, 9, 1, 9, 9, 1, GLASS)
    b.box(4, 8, 2, 6, 8, 2, PANEL)


def _gear(b, z, wide):
    # 轮对、轴帽、减振支柱和向内探出的翼根支点。
    for w in ((z-1, z+1) if wide else (z,)):
        b.box(9, 1, w-1, 9, 3, w+1, BLACK)
        b.put(9, 2, w, JOINT)
        b.put(9, 1, w-1, 'ad_astra:moon_stone_brick_stairs', facing='south', half='top')
        b.put(9, 1, w+1, 'ad_astra:moon_stone_brick_stairs', facing='north', half='top')
    b.box(10, 2, z, 10, 7, z, SPAR, axis='y')
    b.box(9, 2, z, 10, 2, z, PIPE, axis='x')
    b.box(9, 4, z, 10, 4, z, JOINT)
    b.box(9, 5, z, 9, 7, z, PIPE, axis='y')
    b.box(9, 7, z-1, 10, 7, z+1, GRAPHITE)
    b.put(9, 6, z, LIT, axis='y')


def _tender(b, z, cab):
    # 靠边停放的矮牵引车，宽两格。两侧可从车头、车尾绕出。
    b.box(9, 2, z, 10, 2, z+4, TUG)
    for x in (9, 10):
        b.put(x, 1, z, BLACK)
        b.put(x, 1, z+3, BLACK)
        b.put(x, 2, z, LIT, axis='z')
    b.box(9, 1, z+1, 10, 1, z+2, GRAPHITE)
    if cab:
        b.box(9, 3, z+1, 10, 3, z+1, GLASS)
        b.box(9, 3, z+2, 10, 3, z+2, TUG)
        b.box(9, 4, z+1, 10, 4, z+2, SLAB, type='bottom')
    else:
        b.put(9, 3, z+2, 'ad_astra:moon_stone_brick_stairs', facing='south')
    b.put(9, 2, z+4, JOINT)


def _nose_hangar(m, v):
    side = _stand(m, v)
    # 从下方看见渐收的机腹、探灯和轮架。挡风带高出后方的可走蒙皮。
    for z, width in enumerate((1, 2, 3, 3, 4, 4, 4, 4, 3, 3), -9):
        m.box(-width, 8, z, width, 8, z, SKIN)
        m.box(1-width, 9, z, width-1, 9, z, WHITE)
        m.put(0, 8, z, BAND)
        if -7 <= z <= -5:
            m.box(2-width, 10, z, width-2, 10, z, GLASS)
            for s in SIDES:
                m.put(s*(width-1), 10, z, GRAPHITE)
            m.put(0, 10, z, WHITE)
        for s in SIDES:
            m.put(width*s, 8, z, LAMP if z == -7 else TEAL)
    # 侧看蒙皮收尖，正面看见挡风带下探到门楣，两盏地灯映亮鼻锥。
    m.box(-2, 6, -10, 2, 6, -9, WHITE)
    m.box(-3, 7, -10, 3, 7, -9, SKIN)
    m.box(-4, 8, -10, 4, 8, -9, GRAPHITE)
    m.box(-3, 9, -10, 3, 9, -9, GRAPHITE)
    m.box(-2, 10, -10, 2, 10, -9, WHITE)
    m.box(-3, 8, -9, 3, 8, -9, GLASS)
    m.box(-2, 9, -9, 2, 9, -9, GLASS)
    m.box(0, 8, -9, 0, 9, -9, WHITE)
    for s in SIDES:
        m.put(2*s, 7, -9, LAMP)
        m.put(3*s, 7, -9, TEAL)
        m.box(3*s, 0, -4, 3*s, 0, -8, WHITE)
        for z in (-5, -7):
            m.box(4*s, 0, z, 5*s, 0, z, PANEL)
        # 远端的升降托架，拱下保留回程口。
        m.box(4*s, 1, 10, 5*s, 6, 10, GRAPHITE)
        m.box(4*s, 2, 9, 4*s, 5, 9, PIPE, axis='y')
        m.box(4*s, 1, 9, 5*s, 1, 9, JOINT)
        m.box(3*s, 6, 9, 5*s, 7, 10, TEAL)
        m.put(3*s, 6, 9, LAMP)
        m.box(3*s, 8, 6, 3*s, 8, 9, SPAR, axis='z')
    m.box(-3, 8, 1, 3, 8, 6, PLATE)
    m.box(-2, 9, 1, 2, 9, 5, WHITE)
    for s in SIDES:
        b = _Bay(m, s, 1)
        z = 5 if s == side else 6
        if v == 2 and s != side:
            # 拆走一组轮架，推入后梯，机背成为可从另一端返回的近路。
            _wing_stair(_Bay(m, s, -1))
        else:
            _gear(b, z, wide=s != side or v == 0)
        for x in span(3, 10):
            if v == 2 and s != side and x >= 9:
                continue
            start = 1 + (x-3)//2
            if v == 1 and s != side:
                start = 5
            b.box(x, 8, start, x, 8, z+1, SKIN)
            b.put(x, 8, start, GRAPHITE)
            b.put(x, 8, z, PLATE)
        b.put(8 if v == 2 and s != side else 9, 8, z, LIT, axis='x')
        if v == 2:
            for z in (2, 5):
                b.box(3, 9, z, 3, 10, z, PIPE, axis='y')
                b.box(0, 11, z, 3, 11, z, PLATE)
        b.box(3, 8, -4, 3, 11, -4, PIPE, axis='y')
    _tender(_Bay(m, -side, -1), 3+v, cab=v != 0)


def _engine_hangar(m, v):
    side = _stand(m, v)
    # 立起的两只空整流环，拆去最低的几片，从门内看过去仍能读出同心圆。
    for t in SIDES:
        for x in span(-6, 6):
            for y in span(1, 11):
                d = x*x + (y-4)**2
                if 19 <= d <= 40 and (abs(x) >= 3 or y > 5):
                    m.put(x, y, 10*t, TEAL if d < 30 else GRAPHITE)
                    if d < 27:
                        m.put(x, y, 9*t, LAMP if abs(x) == 4 and y == 7 else PLATE)
        m.box(4*t, 0, -5, 4*t, 0, 5, PLATE)
        for z in (-4, 0, 4):
            m.box(5*t, 0, z, 7*t, 0, z, WHITE)
    # 双翼被拉到不同工位，风扇正对主场，拆下的一段只剩空鞍与吊带。
    for i, (s, t) in enumerate(CORNERS):
        if s == side and t < 0:
            continue
        b = _Bay(m, s, t, swap=True)
        if i in ((1, 3), (2, 3), (1, 2))[v]:
            _fan(b, 6, 4, 9, stripped=i == 2 or v == 2, flush=True)
            b.box(4, 1, 9, 8, 1, 10, GRAPHITE)
            for x in (4, 8):
                b.box(x, 6, 10, x, 8, 10, PIPE, axis='y')
                b.put(x, 8, 9, JOINT)
        else:
            _tender(_Bay(m, s, t), 4, cab=v == 0)
        b.box(3, 8, 9, 9, 8, 10, GRAPHITE)
        for x in (4, 8):
            b.box(x, 8, 5, x, 8, 9, SPAR, axis='z')
            b.box(x, 9, 5, x, 11, 5, 'chain', axis='y')
    for x in span(-9, 9):
        u = abs(x)
        z = max(1, u-3)
        m.box(x, 8, z-1, x, 8, z+1, WHITE)
        m.put(x, 8, z, TEAL)
        if u in (3, 6, 9):
            m.put(x, 8, z+1, LAMP)
    # 可踏的空翼梁；从侧梯上来能看到未合拢的翼梢。
    m.box(-4, 8, -1, 4, 8, 1, PLATE)
    m.box(-2, 8, -7, 2, 8, -2, BAND)
    for x in (-2, 2):
        for z in (-6, -3):
            m.box(x, 9, z, x, 11, z, PIPE, axis='y')
            m.box(-1, 9, z, 1, 9, z, WHITE)


def _transfer_dock(m, v):
    side = _stand(m, v)
    # 拆到只剩龙骨的尾舱。肋框越靠尾端越张开，尾门下整片白色回落坪。
    m.box(-6, 0, 6, 6, 0, 10, SKIN)
    for x in (-5, -2, 2, 5):
        m.box(x, 0, 6, x, 0, 10, BAND)
        m.put(x, 0, 9, LIT, axis='z')
    m.box(-2, 8, -9, 2, 8, 8, PLATE)
    m.box(-1, 8, -9, 1, 8, 8, BAND)
    for z in ((-8, -5, -2, 2, 5, 8), (-8, -3, 3, 8), (-6, -3, 1, 4, 8))[v]:
        w = 3 if z < 0 else 4+z//4
        for s in SIDES:
            b = _Bay(m, s, 1)
            b.box(2, 8, z, w, 8, z, SKIN)
            b.box(w, 9, z, w, 10, z, PIPE, axis='y')
            b.box(w-1, 10, z, w, 11, z, WHITE)
            b.put(w, 8, z, LAMP)
            if z >= 5:
                b.box(w, 8, z, 9, 8, z, GRAPHITE)
    m.box(-4, 8, -1, 4, 8, 1, PLATE)
    for s in SIDES:
        b = _Bay(m, s, 1)
        if v == 1 and s == side:
            # 一侧轮组已撤：露出吊耳与铺在地上的三段短型材。
            b.box(9, 6, 4, 9, 8, 4, PIPE, axis='y')
            b.put(9, 5, 4, JOINT)
            for z in (4, 6, 8):
                b.box(9, 1, z, 10, 1, z, SPAR, axis='x')
        else:
            _gear(b, 6, wide=v != 1)
        b.box(9, 8, 4, 9, 8, 9, SPAR, axis='z')
        b.box(3, 1, 9, 7, 1, 10, GRAPHITE)
        for x in range(4, 8):
            b.box(x, 2, 9, x, x-2, 10, SKIN)
            b.put(x, x-2, 9, TEAL)
        b.box(3, 2, 10, 3, 7, 10, GRAPHITE)
        b.box(3, 3, 10, 3, 6, 10, LIT, axis='y')
        b.box(4, 6, 10, 7, 7, 10, PANEL)
        b.box(7, 6, 9, 7, 8, 9, PIPE, axis='y')
        b.box(6, 8, 9, 8, 8, 9, PANEL)
        b.box(2, 6, -10, 6, 7, -10, TEAL)
        b.box(4, 1, -10, 6, 6, -10, PANEL)
        b.box(5, 2, -9, 5, 6, -9, SPAR, axis='y')
        b.put(5, 3, -9, LIT, axis='y')
        for z in (-7, -4, 3):
            b.box(4, 0, z, 7, 0, z, PLATE)
    m.box(-2, 7, -10, 2, 7, -10, GRAPHITE)
    m.box(-2, 7, 10, 2, 7, 10, GRAPHITE)
    if v == 2:
        _wing_stair(_Bay(m, -side, 1))
    else:
        _tender(_Bay(m, -side, -1), 4, cab=v == 1)


_FITTINGS = {
    'lunar_express': ('gallery', _lunar_express),
    'freight_incline': ('cargo', _freight_incline),
    'departure_lounge': ('drum', _departure_lounge),
    'crescent_diner': ('drum', _crescent_diner),
    'quarantine': ('gallery', _quarantine),
    'baggage_sort': ('cargo', _baggage_sort),
    'boarding_sleeve': ('gallery', _boarding_sleeve),
    'engine_shop': ('cargo', _engine_shop),
    'security_check': ('gallery', _security_check),
    'split_racks': ('cargo', _split_racks),
    'gate_ambush': ('gallery', _gate_ambush),
    'cabin_drawbar': ('gallery', _cabin_drawbar),
    'belly_drawbar': ('cargo', _belly_drawbar),
    'control_tower': ('drum', _control_tower),
    'lost_property': ('cargo', _lost_property),
    'nose_hangar': ('hangar', _nose_hangar),
    'engine_hangar': ('hangar', _engine_hangar),
    'transfer_dock': ('hangar', _transfer_dock),
}


def build(kind, variant):
    if variant not in (0, 1, 2):
        raise ValueError(variant)
    shell, furnish = _FITTINGS[kind]
    m = _shell(shell, variant)
    furnish(m, variant)
    return m


def _dock_wall(b):
    B, P = b.box, b.put
    B(-24, 1, 24, 24, 29, 24, SKIN)
    B(-24, 1, 24, 24, 2, 24, MOON)
    B(-24, 6, 24, 24, 8, 24, BAND)
    B(-24, 18, 24, 24, 19, 24, GRAPHITE)
    B(-3, 6, 24, 3, 6, 24, TEAL)
    P(0, 6, 24, LIT, axis='x')
    for x in (-20, -12, -4, 4, 12, 20):
        B(x-3, 10, 24, x+3, 13, 24, GRAPHITE)
        B(x-3, 11, 24, x+3, 12, 24, GLASS)
        B(x-2, 21, 24, x+2, 22, 24, GLASS)
        B(x-2, 4, 24, x+2, 4, 24, PANEL)
        B(x-2, 27, 24, x+2, 28, 24, BAND)
        for dx in (-2, 2):
            P(x+dx, 10, 24, LIT, axis='x')
    B(-2, 1, 24, 2, 5, 24, PLATE)
    for x in (-23, -16, -8, 8, 16, 23):
        B(x, 1, 23, x, 27, 23, FLUTE, axis='y')
        for y in (3, 8, 14, 19, 25):
            B(x, y, 23, x, y+1, 23, GRAPHITE)
            P(x, y, 23, LIT, axis='y')
        for y in (6, 17, 26):
            B(x-1, y, 24, x+1, y, 24, JOINT)
    B(-23, 17, 23, 23, 17, 23, PIPE, axis='x')
    B(-23, 25, 23, 23, 25, 23, GRAPHITE)
    for s in SIDES:
        B(3*s, 1, 24, 3*s, 6, 24, PIPE, axis='y')
        B(4*s, 1, 23, 4*s, 5, 23, GRAPHITE)
        B(4*s, 4, 23, 4*s, 5, 23, LIT, axis='y')
        B(5*s, 7, 23, 19*s, 7, 23, PANEL)


def _dock_deck(m):
    m.box(-24, -1, -24, 24, -1, 24, MOON)
    m.box(-24, 0, -24, 24, 0, 24, DECK)
    m.edge(-23, 0, -23, 23, 0, 23, GRAPHITE)
    for x in span(-22, 22):
        for z in span(-18, 18):
            u, w = abs(x), abs(z)
            # 双折角机位与封存转盘。大块色面之间留出连续的冲刺线。
            if u+w > 33:
                block = GRAPHITE
            elif u+w == 33 or u == 22 or w == 18:
                block = TUG if min(u, w) > 3 else WHITE
            elif u == 19 or w == 15:
                block = BAND
            elif u % 6 == 0 and w % 6 == 0:
                block = PANEL
            else:
                continue
            m.put(x, 0, z, block)
    m.disk(0, 0, 0, 12, BAND, inner=11)
    m.disk(0, 0, 0, 10, SKIN, inner=9.5)
    m.disk(0, 0, 0, 8, GRAPHITE, inner=7.5)
    for s, t in CORNERS:
        b = _Bay(m, s, t)
        b.box(4, 0, 6, 4, 0, 22, PLATE)
        b.box(6, 0, 5, 21, 0, 5, PLATE)
        for x in (8, 13, 18):
            b.put(x, 0, 5, LIT, axis='x')
            b.put(x, 0, 15, LIT, axis='x')
            b.box(x, 0, 17, x+1, 0, 17, WHITE)
        for z in (7, 12, 17, 21):
            b.put(4, 0, z, LIT, axis='z')
            b.put(20, 0, z, LIT, axis='z')
        b.put(7, 0, 7, LAMP)
    _stripe(m, 24, GRAPHITE)


def _overhead(m):
    # 飞行体积为 x=-22..22、z=-18..18、y=1..25。断翼和龙骨全在其上。
    m.box(-24, 30, -24, 24, 30, 24, SKIN)
    for s in SIDES:
        for z in (10, 20):
            m.box(-22, 30, s*z, 22, 30, s*z, GLASS)
            m.box(-22, 29, s*(z-1), 22, 29, s*(z-1), PIPE, axis='x')
    for x in range(-18, 19, 6):
        m.box(x, 27, -23, x, 27, 23, GRAPHITE)
        m.box(x, 29, -23, x, 29, 23, PANEL)
        for s in SIDES:
            b = _Bay(m, 1, s)
            for z in (4, 8, 12, 16, 20):
                b.put(x, 28, z, JOINT)
                b.put(x, 28, z-1, 'ad_astra:moon_stone_brick_stairs', facing='south')
                b.put(x, 28, z+1, 'ad_astra:moon_stone_brick_stairs', facing='north')
                b.put(x, 27, z, LIT, axis='z')
            b.box(x, 26, 19, x, 28, 23, PLATE)
            b.put(x, 26, 19, LAMP)
    for x in span(-19, 17):
        w = min(6, 1 + (x+19)//2, 3 + (17-x)//2)
        m.box(x, 27, -w, x, 28, w, WHITE)
        m.box(x, 26, 1-w, x, 26, w-1, PANEL if x % 5 == 0 else SKIN)
        m.put(x, 26, 0, BLACK)
        for s in SIDES:
            m.put(x, 27, s*w, BAND)
            if x % 4 == 0:
                m.put(x, 26, s*(w-1), LIT, axis='x')
    for s in SIDES:
        b = _Bay(m, 1, s)
        for z in span(5, 17):
            x = (z-5)//2
            b.box(x-3, 27, z, x+4, 27, z, WHITE)
            b.box(x, 26, z, x+1, 26, z, GRAPHITE)
            b.put(x-3, 27, z, TEAL)
            if z in (9, 15, 17):
                b.put(x, 26, z, LAMP)


def _cradle(b, loaded):
    # 斜对置的两组支架留出背后的绕行带。每组两道承力腿在上方合拢。
    B, P = b.box, b.put
    for x, sign in ((6, 1), (16, -1)):
        B(x-2, 1, 19, x+2, 2, 21, GRAPHITE)
        B(x-1, 3, 19, x+1, 5, 21, PANEL)
        B(x, 3, 19, x, 5, 19, PIPE, axis='y')
        P(x, 4, 19, LAMP)
        for y in span(6, 22):
            u = x-sign*min(2, (y-5)//2)
            B(u-1, y, 21, u+1, y, 21, GRAPHITE)
            B(u, y, 20, u, y, 21, PLATE)
            if y in (8, 13, 18):
                P(u, y, 20, LIT, axis='y')
        B(x-2, 22, 19, x+2, 24, 21, GRAPHITE)
        B(x, 23, 19, x, 26, 21, JOINT)
        for z in (19, 21):
            B(x+sign, 17 if loaded else 12, z, x+sign, 22, z, 'chain', axis='y')
    B(4, 24, 20, 18, 25, 21, PANEL)
    B(4, 23, 19, 18, 23, 19, SPAR, axis='x')
    B(5, 1, 19, 17, 1, 20, BAND)
    if not loaded:
        # 空工位：吊索下垂，剩两只托钩和未搬走的防爆挡板。
        for x, sign in ((7, 1), (15, -1)):
            B(x, 11, 19, x, 11, 21, JOINT)
            B(x, 10, 19, x+sign, 10, 21, GRAPHITE)
            B(x, 2, 19, x+2*sign, 4, 20, BAND)
            B(x, 5, 19, x+2*sign, 5, 20, PLATE)
        return

    # 唯一封箱悬在一侧。内凹的装甲窗露出双炮管、束环与冷却中的红色狭缝。
    B(5, 7, 20, 17, 16, 21, BAND)
    B(5, 7, 19, 17, 7, 21, GRAPHITE)
    B(5, 16, 19, 17, 16, 21, PLATE)
    for x in (5, 7, 15, 17):
        B(x, 7, 19, x, 16, 19, PANEL if x in (5, 17) else PIPE,
          **({} if x in (5, 17) else {'axis': 'y'}))
        P(x, 8, 19, LIT, axis='y')
        P(x, 15, 19, JOINT)
    B(8, 10, 20, 14, 14, 20, BLACK)
    B(10, 10, 19, 12, 13, 19, GRAPHITE)
    B(10, 12, 19, 12, 12, 19, 'red_stained_glass')
    P(11, 12, 20, LAMP)
    for x in (8, 14):
        B(x, 9, 19, x, 14, 19, BLACK)
        B(x, 11, 19, x, 12, 19, SPAR, axis='y')
        P(x, 9, 19, JOINT)


def arena(boss):
    """封存重修坞。只有场景；生成、解锁和爆炸隔离由关卡系统负责。"""
    if boss != 'cataclysm:the_harbinger':
        raise ValueError(boss)
    m = Model()
    _dock_deck(m)
    for s in SIDES:
        _dock_wall(_Bay(m, 1, s))
        _dock_wall(_Bay(m, s, 1, swap=True))
        _cradle(_Bay(m, s, s), loaded=s < 0)
    _overhead(m)
    return m
