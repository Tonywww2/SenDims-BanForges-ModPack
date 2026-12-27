"""冰星 · 冰封船坞扩建。北岸造段，西艉东艏，干坞中线为 Z=9。"""

from itertools import product

from blocks import Model, span, LAMP, SEA


ZONES = {
    1: '北舷引航楼', 2: '系泊艇港', 3: '双螺艉井', 4: '退潮冰阶',
    5: '赤脊总段', 6: '跨海龙门', 7: '百工舱街', 8: '撞冰舰艏',
}


def layout(rng):
    """北岸进料、西艉检修、东艏出坞。Z≥6 的干坞连同两岸可沿厂前线西移一跨。"""
    decks, modes, edges = {}, {}, set()

    def join(*points):
        for a, b in zip(points, points[1:]):
            assert a in decks and b in decks, (a, b)
            edges.add(tuple(sorted((a, b))))

    def run(zone, height, start, end=None):
        # 每段平台独占格点。接入另一层或另一座建筑时单独开门。
        x, z = start
        u, v = end or start
        assert x == u or z == v
        dx, dz = (u > x) - (u < x), (v > z) - (v < z)
        for i in range(abs(u-x) + abs(v-z) + 1):
            p = x + i*dx, z + i*dz
            assert p not in decks, p
            decks[p] = height, zone
            if i:
                join((p[0]-dx, p[1]-dz), p)

    def seats(mode, *places):
        for p in places:
            assert p in decks and p not in modes, (mode, p)
            modes[p] = mode

    # 引桥到达的平层往西通工场，向南下船台。向东沿两道楼梯上引航楼，
    # 授旗场在顶端朝向出坞方向，司机从低一层侧门换班。
    run(1, 0, (-3, 4), (0, 4))
    run(1, 0, (-1, 5), (0, 5))
    for x in (1, 2):
        run(1, 5*x, (x, 4), (x, 5))
        for z in (4, 5):
            join((x-1, z), (x, z))
    run(1, 15, (3, 4))
    join((2, 4), (3, 4))
    join((0, 4), (0, 5))
    join((-1, 4), (-1, 5))
    seats('hub', (0, 4))
    seats('cache', (-3, 4))
    seats('skirmish', (-1, 5))
    seats('hold', (1, 4))
    seats('ambush', (1, 5))
    seats('elite', (2, 4))
    seats('crossfire', (2, 5))
    seats('vault', (3, 4))

    # 艇港向西敞开。北端两排转运台分别沿东岸接回工场。外侧高栈供换班，
    # 内侧低栈供绞盘卸载。宽池缩短指栈，窄池可向西多伸出泊位，不在池中搭桥。
    # 北堤外缘 Z、高栈端、低栈端、南码头端。泊位沿两侧错开，最多用 21 间。
    north, high, pier, quay = rng.choice((
        (-4, -6, -7, -9), (-4, -7, -6, -9),
        (-3, -7, -7, -9), (-3, -6, -8, -9),
        (-3, -6, -7, -10), (-3, -6, -7, -9),
    ))
    run(2, -4, (high, north), (-4, north))
    run(2, -8, (pier, north+1), (-5, north+1))
    run(2, -4, (-4, north+1), (-4, 2))
    run(2, -8, (-5, north+2), (-5, 1))
    run(2, -4, (quay, 2), (-5, 2))
    for x in range(max(high, pier), -3):
        join((x, north), (x, north+1))
    join((-5, north+1), (-5, north+2))
    join((-5, 1), (-5, 2))
    for z in (north+1, rng.choice((-1, 0)), 2):
        join((-5, z), (-4, z))
    seats('vault', (quay, 2))
    seats('hold', (quay+1, 2))
    seats('crossfire', (pier, north+1), (-6, 2))
    seats('ambush', (-5, north+1), (-5, 1))
    seats('skirmish', (-7, 2), (-5, 0))
    seats('elite', (high, north))
    seats('cache', (-4, north), (-5, 2))

    # 北排收料、存木样、锯切、蒸弯。南排工长台分派两条出料线，帆场独占西端。
    offset = rng.choice((-1, 0))
    saw, kiln = rng.sample((-7, -6), 2)
    west, east = rng.choice((-7, -6)), -4+offset
    run(7, 0, (-7, 3), (-4, 3))
    run(7, 0, (-8, 4), (-4, 4))
    for x in (-4, -5, saw):
        join((x, 2), (x, 3))
    for x in (-7, rng.choice((-6, -5)), -4):
        join((x, 3), (x, 4))
    join((-4, 4), (-3, 4))
    for x in (west, east):
        run(7, 0, (x, 5))
        join((x, 4), (x, 5))
    seats('cache', (-4, 3))
    seats('skirmish', (saw, 3), (west, 5))
    seats('hold', (kiln, 3))
    seats('elite', (-6, 4))
    seats('ambush', (-7, 4))
    seats('crossfire', (-5, 3))
    seats('vault', (-8, 4))

    # 行车主轨沿北坞壁通长铺平，东端另设高位吊装台。移台只改变对接的轨位，
    # 料口、引航梯和司机室都留在岸上。以下 Z≥6 的 X 均以船台为准。
    run(6, 4, (-9, 6), (5, 6))
    run(6, 10, (3, 5), (5, 5))
    join((2, 5), (3, 5))
    for x in (west, east, 0, 3, 4):
        join((x, 5), (x-offset, 6))
    seats('vault', (5, 5))
    seats('elite', (4, 5))
    seats('hold', (-7, 6), (4, 6))
    seats('skirmish', (-8, 6), (-3, 6))
    seats('crossfire', (3, 6), (5, 6))
    seats('ambush', (-9, 6), (2, 6))
    seats('cache', (-6, 6), (-2, 6))

    # 干坞西端封闭。艉井两旁是平行的拆装位，其中一侧横穿到西坞壁抽轴，
    # 另一侧留给拆出的桨叶。分离器、推力瓦、双螺井依次向西，井室不挡通行。
    slip = rng.choice((8, 10))
    motor = rng.choice((-6, -5))
    run(3, -1, (-9, 7))
    run(3, -6, (-9, 8), (-9, 10))
    join((-9, 6), (-9, 7), (-9, 8))
    run(3, -6, (-8, slip))
    for z in (8, 9, 10):
        run(3, -6, (-7, z), (-5, z))
    join((-9, slip), (-8, slip), (-7, slip))
    run(3, -1, (motor, 7))
    join((motor, 6), (motor, 7), (motor, 8))
    join((-6, 8), (-6, 9), (-6, 10))
    join((-7, 8), (-7, 9), (-7, 10))
    seats('vault', (-7, 9))
    seats('hold', (-6, 9))
    seats('elite', (-5, 9))
    seats('crossfire', (-8, slip))
    seats('skirmish', (-6, 8), (-6, 10))
    seats('ambush', (-9, 9))
    seats('cache', (-5, 8), (-5, 10))

    # 南岸较低。主排水廊从西坞壁到艏锚位，冰阶再降一级到廊外的深槽。
    # 检修梯分别下到艉轴、托墩和锚机，东端到此为止，后面是敞开的坞口。
    drain = rng.choice((-4, -3, -2, -1, 0))
    aft = rng.choice((-6, -5))
    run(4, -10, (-9, 12), (3, 12))
    for x, h in ((-9, -10), (aft, -8), (3, -6)):
        run(4, h, (x, 11))
        join((x, 11), (x, 12))
    for x in (-9, aft):
        join((x, 10), (x, 11))
    run(4, -15, (drain, 13), (drain+1, 13))
    for x in (drain, drain+1):
        join((x, 12), (x, 13))
    seats('vault', (drain+1, 13))
    seats('elite', (drain, 13))
    seats('cache', (-8, 12), (2, 12))
    seats('skirmish', (-7, 12), (0, 12))
    seats('crossfire', (-9, 11), (3, 11))
    seats('ambush', (-4, 12), (aft, 11))
    seats('hold', (-2, 12))

    # 龙骨及两列肋座同标高。对着装卸梯开横门，合龙缝在另一跨的侧舱，
    # 主纵桁从艉机舱到艏楼始终贯通。南北两条检修路各可绕回纵桁。
    # 换班梯和墩座楼梯相错一两跨，二者之间留出不穿战区的通道。
    stool = rng.choice((-1, 1))
    lift = rng.choice((-stool, 0))
    seam = rng.choice((8, 10))
    for z in (8, 9, 10):
        run(5, -6, (-4, z), (2, z))
    join((-5, 9), (-4, 9))
    side = rng.choice((8, 10))
    join((-5, side), (-4, side))
    for z, x, outside, h in ((8, lift, 6, -1), (10, stool, 12, -8)):
        mid = (outside+z)//2
        run(5, h, (x, mid))
        join((x, outside), (x, mid), (x, z), (x, 9))
        for rib in (-4, 2):
            join((rib, z), (rib, 9))
    seats('vault', (-3, seam))
    seats('elite', (2, 8))
    seats('hold', (0, 10), (-2, 8))
    seats('cache', (lift, 7), (stool, 11), (-1, 9))
    seats('skirmish', (-4, 9), (-2, 9), (-stool, 10), (-3, 18-seam))
    seats('crossfire', (2, 10), (-3, 9))
    seats('ambush', *((x, 8) for x in (-1, 0, 1) if x != lift))

    # 艏楼由两级整段平台托起。北侧吊艏梁，南侧上锚；两条锚道错开入中线。
    # 舰艏破冰刀只开西门，艏前五排网格（Z=7..11）全部留给下水航道。
    crane = rng.choice((4, 5))
    for z in (8, 9, 10):
        run(8, -2, (3, z), (4, z))
        run(8, 2, (5, z), (6, z))
        join((4, z), (5, z))
    join((2, 9), (3, 9))
    join((2, 18-side), (3, 18-side))
    run(6, 1 if crane == 4 else 3, (crane, 7))
    join((crane, 6), (crane, 7), (crane, 8))
    join((3, 10), (3, 11))
    for z, hatch in ((8, crane), (10, rng.choice((3, 9-crane)))):
        join((hatch, z), (hatch, 9))
        join((6, z), (6, 9))
    run(8, 8, (7, 9))
    run(8, 14, (8, 9))
    join((6, 9), (7, 9), (8, 9))
    seats('vault', (8, 9))
    seats('elite', (5, 9))
    seats('hold', (3, 10))
    seats('ambush', (7, 9))
    seats('skirmish', (5, 8), (5, 10))
    seats('crossfire', (3, 8), (4, 9))
    seats('cache', (6, 8), (6, 10))

    def world(x, z):
        return (x+offset if z >= 6 else x, z)

    nodes = []
    for p, (h, zone) in decks.items():
        mode = modes.get(p, 'hall')
        nodes.append((*world(*p), h, zone, mode, _pool(zone, mode)))
    return nodes, sorted((world(*a), world(*b)) for a, b in edges)


# 池按场所和打法区分。舷窗、水线、吊轨及龙骨的纵向都是船长方向。
POOLS, LABELS, _DRAW = {}, {}, {}
ORIENTED = set()
_DISTRICTS = ('', 'pilot', 'mooring', 'stern', 'tideway', 'keel', 'traveller', 'loft', 'prow')


def _pool(zone, mode):
    return _DISTRICTS[zone] + '_' + mode


def _district(zone, draw, **groups):
    for mode, entries in groups.items():
        key = _pool(zone, mode)
        POOLS[key] = tuple(name for name, label in entries)
        ORIENTED.add(key)
        for name, label in entries:
            LABELS[name] = label
            _DRAW[name] = (zone, draw)


S = (-1, 1)
QUADS = tuple(product(S, repeat=2))
STONE, PLATE, DARK = 'polished_andesite', 'smooth_stone', 'polished_deepslate'
BLACK, BOLT, ASH = 'deepslate_tiles', 'chiseled_deepslate', 'gray_concrete'
RED, IRON, RUST = 'red_terracotta', 'red_nether_bricks', 'orange_terracotta'
TEAL, OCHRE, NAVY = 'cyan_terracotta', 'yellow_terracotta', 'blue_terracotta'
PAINT, WHITE, BLUE = 'light_gray_concrete', 'white_concrete', 'light_blue_concrete'
DECK, OAK, PINE = 'spruce_planks', 'dark_oak_planks', 'birch_planks'
BEAM, MAST = 'stripped_mangrove_log', 'stripped_spruce_log'
LENS, GLASS, ICE = 'light_blue_stained_glass', 'cyan_stained_glass', 'packed_ice'
SNOW, CRYSTAL = 'snow_block', 'blue_stained_glass'
_ACCENT = ('', WHITE, TEAL, RUST, BLUE, RED, OCHRE, OAK, NAVY)
# 片区色保留在地坪、舱门与机具上。向外挑出的檐板和窗楣用同一批船板。
_FASCIA = ('', WHITE, PAINT, WHITE, SNOW, TEAL, WHITE, PAINT, WHITE)
_CUT = (0, 33, 34, 32, 33, 37, 36, 35, 34)


def _timber(m, x, y, z, u, v, w, wood=BEAM):
    m.box(x, y, z, u, v, w, wood, axis='x' if x != u else 'z' if z != w else 'y')


# 同一组共用完整剖面、舷窗和吊装设备。只按工序分组，不因战斗难度或编号换皮。
_FORMS = {
    'wheelhouse': ('shipwrights_model',),
    'chart': ('chart_balcony',),
    'flag': ('admirals_walk',),
    'yards': ('signal_lockers',),
    'bells': ('telegraph',),
    'range': ('sightline',),
    'compass': ('binnacle',),
    'wings': ('lookouts',),
    'baffles': ('blind_baffles',),
    'helm': ('rudder_race', 'helm_court'),

    'slip': ('tender_berth',),
    'mooring': ('bollard_chase',),
    'drying': ('net_dryer',),
    'spurs': ('quay_spurs',),
    'winches': ('capstan_bank',),
    'float': ('float_repair',),
    'ring': ('buoy_ring',),
    'davit': ('davits', 'slip_lanes'),
    'boats': ('overturned', 'two_tugs'),
    'quay': ('harbourmaster',),
    'fleet': ('escort_basin',),

    'shafts': ('shaft_gallery',),
    'axles': ('axle_chase',),
    'collars': ('gasket_rack',),
    'clutch': ('split_clutch',),
    'poop': ('stern_steps',),
    'steering': ('rudder_blades',),
    'locker': ('tool_cage',),
    'turbine': ('unshipped', 'thrust_pads'),
    'balance': ('shaft_balancers',),
    'transom': ('counterrotation',),

    'fault': ('pressure_ridge', 'rift_fins'),
    'serac': ('calving_window',),
    'bore': ('auger_bank',),
    'core': ('locked_core',),
    'pack': ('fast_ice',),
    'sluice': ('skate_cut',),
    'caves': ('ice_caves',),
    'teeth': ('pressure_teeth',),
    'shelves': ('terrace_race', 'hanging_shelf'),
    'cascade': ('icefall',),
    'gorge': ('ebb_canyon',),

    'bilge': ('underside',),
    'rollers': ('bed_rollers',),
    'ribs': ('spare_ribs',),
    'weave': ('rib_weave',),
    'scarf': ('long_scarf', 'scarf_shadows'),
    'loft': ('rib_loft',),
    'saddle': ('dry_fit', 'keel_stools'),
    'knees': ('knee_stock',),
    'jaws': ('clamp_jaws',),
    'wedges': ('wedge_bin', 'shim_rows'),
    'stringers': ('high_stringers',),
    'splice': ('splice_walk', 'laying_off'),
    'cant': ('cant_frames',),
    'join': ('closing_seam',),

    'shed': ('trolley_shed',),
    'hooks': ('hook_run',),
    'cab': ('lift_cabin',),
    'cable': ('wire_spools',),
    'pads': ('erection_pads',),
    'hatches': ('hatch_cradles',),
    'balance_rail': ('weight_race',),
    'derrick': ('load_test',),
    'gantry': ('overhead_cranes',),
    'pits': ('lift_pit', 'underslung'),
    'screen': ('lift_screens',),
    'incline': ('sloped_carriage',),
    'tandem': ('tandem_lift',),

    'bunks': ('watch_bunks',),
    'canvas': ('sailmakers',),
    'dryer': ('drying_sails',),
    'galley': ('mess_tables',),
    'rack': ('pattern_racks',),
    'mould': ('mould_loft',),
    'saw': ('turning_shop', 'saw_pit'),
    'kiln': ('stove_banks',),
    'studio': ('foremans_bench',),
    'sails': ('master_sail',),

    'hawse': ('hawse_pipes',),
    'catheads': ('anchors_aweigh',),
    'breakwater': ('breakers',),
    'ram': ('plough',),
    'spray': ('spray_deck',),
    'chain': ('chain_locker',),
    'fins': ('blade_rows',),
    'wave': ('bow_spray',),
    'foresail': ('foresheets',),
    'sponsons': ('wing_decks',),
    'warps': ('windlass',),
    'knife': ('stem_knife',),
}
_PROFILES = {name: form for form, names in _FORMS.items() for name in names}


def silhouette(name):
    return _PROFILES[name]


def _hip(x, z, w, d, bevel=3):
    """到切角舱楼边缘的有向距离，负数在内。也用作逐级退台的等高线。"""
    a, b = abs(x), abs(z)
    return max(a-w, b-d, a+b-w-d+bevel)


def _bridge_roof(form, x, z):
    a, b = abs(x), abs(z)
    if form == 'wheelhouse':
        r = _hip(x-2, z+2, 12, 7, 5)
        h = 19 if r <= 0 else 16 if r <= 3 else 13 if r <= 7 or b <= 4 else 10
    elif form == 'chart':
        r = _hip(x+9, z, 5, 11)
        h = 18 if r <= 0 else 15 if r <= 4 else 12 if a < 17 and b < 16 else 9
    elif form == 'flag':
        r = _hip(x, z, 5, 16)
        h = 17 if r <= 0 else 14 if b <= 5 else 11
    elif form == 'bells':
        r = _hip(a-9, b-9, 5, 5)
        h = 16 if r <= 0 else 13 if a <= 9 and b <= 9 else 10
    elif form == 'yards':
        r = _hip(x, z, 16, 4)
        h = 14 if r <= 0 else 13 if b <= 12 else 9
    elif form == 'range':
        r = _hip(x, b-12, 16, 3)
        h = 17 if r <= 0 else 14 if a <= 5 and b <= 14 else 10
    elif form == 'compass':
        r = _hip(x, z, 9, 9, 5)
        h = 17 if r <= -5 else 14 if r <= 0 else 11 if r <= 6 else 9
    elif form == 'wings':
        r = _hip(x-(9 if z > 0 else -9), b-9, 6, 6)
        h = 18 if r <= 0 else 14 if abs(x-z) <= 9 else 10
    elif form == 'baffles':
        r = abs(abs(x+z//3)-8)-3
        h = 15 if r <= 0 and b <= 16 else 10
    else:  # 舵楼的前窗横跨甲板，背后留一段狭长的顶廊。
        r = _hip(x-7, z, 6, 16, 5)
        h = 18 if r <= 0 else 15 if a <= 15 and b <= 9 else 14 if a <= 17 and b <= 15 else 10
    if form == 'compass' and r <= -5:
        return h, TEAL if r == -5 or not x or not z else LENS
    rim = r == 0 or h <= 12 and b == 18
    return h, TEAL if rim else LENS if h >= 14 and b in (2, 3) and a < 13 else WHITE


def _boathouse(form, x, z):
    a, b = abs(x), abs(z)
    # 单泊位偏南，双泊位在中间留排水谷，晾网棚沿短边起拱。
    if form == 'slip':
        r, frame = abs(z-7), x
        h = max(10, 16-r*r//25) if z >= -6 else 11
    elif form == 'mooring':
        r, frame = b, x
        h = max(10, 17-r*r//22) if a <= 16 else 9
    elif form == 'spurs':
        r, frame = abs(a-11), z
        h = 15 if r <= 3 else 10
    elif form == 'drying':
        r, frame = abs(a-10), z
        h = 16-r*r//16 if b < 16 else 10
    elif form == 'winches':
        r, frame = abs(b-11), x
        h = 14 if r < 4 and -16 <= x <= 12 else 10
    elif form == 'float':
        r, frame = _hip(x+3, z+1, 8, 8, 5), x
        h = 17 if r <= -4 else 14 if r <= 0 else 11 if r <= 5 else 9
        return h, OAK if r in (-4, 0, 5) else LENS if r < -4 else TEAL
    elif form == 'ring':
        r = _hip(x, z, 15, 15, 9)
        h = 16 if -6 <= r <= 0 else 11
        return h, RED if r in (0, -6) else GLASS if r < -6 else TEAL
    elif form == 'davit':
        r, frame = b, x
        h = 14 if r <= 5 else 12 if r <= 12 else 10
    elif form == 'quay':
        r, frame = abs(x+9), z
        h = max(10, 18-r*r//17) if b <= 15 else 10
        if x >= 1 and b <= 12:
            h = 13
    else:
        r, frame = abs(b-10), x
        h = (19 if form == 'fleet' else 17) - r*r//15
    mat = OAK if frame % 8 == 0 or r == 5 else GLASS if r <= 2 else WHITE if r == 3 else DECK if h <= 10 else TEAL
    return h, mat


def _shaft_roof(form, x, z):
    a, b = abs(x), abs(z)
    r = abs(b-10)
    if form == 'poop':
        h = 17 if x < -8 else 14 if x < 3 else 12
        return h, RUST if x in (-9, 2) and r <= 3 else DARK if b in (4, 16) else GLASS if r < 3 and a%6 else STONE
    if form == 'steering':
        r = abs(z-x//3)
        h = 16 if r <= 4 else 13 if r <= 9 else 10
        return h, WHITE if r == 3 else TEAL if r == 9 else GLASS if r < 3 else ASH
    if form == 'locker':
        h = 16 if _hip(x, z+10, 15, 5) <= 0 else 13 if z < 1 else 10
        return h, PAINT if z in (-15, -5) else GLASS if abs(z+10) < 3 and x%6 else ASH
    if form == 'balance':
        r = abs(a-9)
        h = max(10, 17-r*r//11) if b <= 14 else 10
        return h, DARK if z%7 == 0 else LENS if r < 2 else WHITE if r == 3 else STONE
    h = max(10, 15-r*r//17)
    if form == 'axles':
        h = 17 if r < 6 else 11
    elif form == 'clutch':
        h = 18 if _hip(x+10, z, 6, 16) <= 0 else 14 if b < 12 else 11
    elif form == 'collars':
        h = max(11, h) + (4 if 5 <= a <= 11 else 0)
    elif form == 'transom':
        h += 4 if x <= -9 else 2 if x <= 6 else 0
    elif form == 'turbine':
        h = 16 if _hip(x, b-10, 9, 6) <= 0 else 11
    # 两根轴道上的带箍从艉端延伸到下段的纵桁。橙漆只留在轴套处。
    if r in (2, 3):
        return h, RUST if r == 3 and a in (8, 9, 16, 17) else WHITE if r == 2 else TEAL
    return h, DARK if a%8 == 0 or b == 0 else LENS if r == 5 else STONE


def _ice_roof(form, x, z):
    a, b = abs(x), abs(z)
    # 断层、冰斗和冰峡各自的走向。裂缝穿过整张盖板，蓝冰玻璃仍封底。
    if form == 'fault':
        r = abs(z-x//2+2)
        h = max(10, 19-r//2) if z >= x//2-2 else max(10, 15-r//3)
    elif form == 'serac':
        r = abs(z-9+x//6)
        h = 18 if r <= 3 else 13 if 5 <= z <= 14 else 10
    elif form == 'bore':
        r = _hip(a-11, b-11, 5, 5)
        h = 16 if -2 <= r <= 0 else 13 if r < -2 else 12 if r <= 4 else 10
    elif form == 'core':
        r = _hip(x+3, z-1, 10, 10, 6)
        h = 18 if r < -4 else 15 if r <= 0 else 11
    elif form == 'pack':
        r = b-a//2
        h = 10 if r < 6 else 13 if x < 4 else 15
    elif form == 'sluice':
        r = abs(b-8)
        h = 11 if r <= 3 else 14 if b < 8 else 12 + (b-12)//3
    elif form == 'caves':
        r = abs(b-8)
        h = max(10, 18-r*r//9-a//8)
    elif form == 'teeth':
        r = min(abs(z+x//2-8), abs(z+x//2+8))
        h = max(10, 18-r-abs(x-z)//9)
    elif form == 'shelves':
        r = abs(x-z//2+3)
        h = 18 if x < z//2-4 else 14 if x < z//2+7 else 10
    elif form == 'cascade':
        r = abs(z+x//5)
        h = 19 if z < -9 else 16 if z < -3 else 13 if z < 6 else 10
    else:
        r = abs(z-x//5)
        h = max(11, 16-a//4) if r <= 4 else 15 if r <= 9 else 19 if r <= 15 else 14
    return h, LENS if abs(r) <= 1 else BLUE if r == 2 else SNOW if (x-z)//6 % 4 == 0 or h >= 17 else ICE


def _keel_roof(form, x, z):
    # 不论护肩和舷台怎样变化，赤脊的接头在每个端面都是同一位置、同一断面。
    a, b = abs(x), abs(z)
    if b <= 2:
        # 最后六格把高脊斜落到廊顶。中线的红木骑在这层板上，
        # 相邻标高始终搭一格，端面 Y=13 与短廊最上层咬合。
        return min(19, 33-a), IRON if b < 2 else TEAL
    if form == 'bilge':
        h = max(10, 19-(b-1)*2//3)
    elif form == 'rollers':
        h = max(11, 17-(abs(a-10)**2)//9) if b < 15 else 10
    elif form == 'ribs':
        h = 16 if b <= 4 else 11
    elif form == 'weave':
        h = 18 if abs(a-7) <= 4 else 14 if b <= 14 else 10
    elif form == 'scarf':
        h = 17 if abs(z-x//3) <= 8 else 14 if abs(z-x//3) <= 13 else 12
    elif form == 'loft':
        h = 18 if _hip(x, z-10, 15, 6) <= 0 else 14 if b <= 9 else 10
    elif form == 'saddle':
        h = 17 if _hip(x, z, 10, 16, 6) <= 0 else 13 if b < 11 else 10
    elif form == 'knees':
        h = 18 if abs(a-9) <= 3 and b <= 15 else 14 if b < 7 else 10
    elif form == 'jaws':
        h = 18 if _hip(x, b-9, 13, 4) <= 0 else 11
    elif form == 'wedges':
        h = 11 if b > 16 else 16-(x+20)//8 if z > 0 else 16-(20-x)//8
    elif form == 'stringers':
        h = 17 if 8 <= b <= 15 else 13 if b < 8 else 10
    elif form == 'splice':
        h = 17 if b < 14 and x*z > 0 else 13 if b < 16 else 10
    elif form == 'cant':
        h = 18 if abs(a-b//2-4) <= 3 else 14 if a+b < 22 else 10
    else:
        h = 19 if a <= 4 and b <= 16 else 16 if a <= 11 and b <= 14 else 12
    if b in (3, 16):
        return h, PAINT if b == 3 else TEAL
    if form in ('knees', 'saddle', 'join') and a in (6, 12):
        return h, DARK if b < 14 else RED
    return h, GLASS if b in (6, 7) else OAK if x%8 == 0 else DECK


def _crane_roof(form, x, z):
    a, b = abs(x), abs(z)
    if form == 'shed':
        h = 13 if 7 <= a <= 11 and b <= 16 else 9
    elif form == 'hooks':
        h = 16 if 6 <= a <= 12 and b <= 16 else 10
    elif form == 'cab':
        h = 18 if _hip(x+9, z, 5, 13) <= 0 else 14 if x >= 4 and b < 15 else 10
    elif form == 'cable':
        h = 14 if 6 <= b <= 13 else 11
    elif form == 'pads':
        h = 15 if a <= 15 and b <= 11 else 10
    elif form == 'hatches':
        h = 15 if _hip(x+2, b-10, 14, 4) <= 0 else 10
    elif form == 'balance_rail':
        h = 14 if b <= 16 and (a <= 11 or b >= 11) else 9
    elif form == 'derrick':
        h = 13 if z <= -6 or x < -5 and z <= 12 or 6 <= x <= 12 and b <= 3 else 10
    elif form == 'pits':
        h = 14 if _hip(a-9, b-9, 5, 6, 2) <= 0 else 10
    elif form == 'screen':
        h = 16 if z < -8 else 13 if z < 4 or x < -5 and z <= 12 else 10
    elif form == 'incline':
        h = 14 if 8 <= a <= 11 and b <= 6 else 12 if a <= 15 and b >= 7 else 10
    elif form == 'tandem':
        h = 12 if 7 <= a <= 16 and b < 15 else 10
    else:
        h = 13 if 6 <= a <= 9 and 10 <= b <= 12 else 12 if 5 <= a <= 14 and b <= 14 else 10
    rail = a in (7, 11) if form not in ('cable', 'hatches', 'screen') else b in (6, 13)
    glass = h > 12 or form in ('shed', 'derrick', 'tandem', 'gantry', 'incline') and b < 15
    if rail:
        return h, OCHRE if b in (14, 15) or b in (6, 13) and a in (9, 10) else TEAL
    return h, ASH if b%8 == 0 else GLASS if glass and a%10 not in (0, 1) else STONE


def _workshop(form, x, z):
    a, b = abs(x), abs(z)
    if form == 'bunks':
        r = abs(b-9)
        h = max(9, 14-r//2)
    elif form == 'canvas':
        r = abs(z+9)
        h = max(10, 18-r//2)
    elif form == 'dryer':
        r = abs(x-z//3)
        h = min(18, 12+r*r//32)
    elif form == 'galley':
        r = b
        h = 16 if b <= 4 and a <= 16 else 13 if b < 11 else 10
    elif form == 'rack':
        r = (x+20)%8
        h = 13+r//2 if z <= 2 else 10
    elif form == 'mould':
        r = abs(x+9)
        h = 18 if r <= 4 and b < 16 else 14 if b < 16 else 11
    elif form == 'saw':
        r = (x+20)%13
        h = 11+r//2
    elif form == 'kiln':
        r = abs(b-9)
        h = 13 if r <= 4 else 10
    elif form == 'studio':
        r = abs(z+10)
        h = 17 if r <= 5 and a < 16 else 14 if a < 12 and z < 12 else 12 if a <= 10 and z < 16 else 10
    else:
        r = abs(b-6)
        h = max(10, 19-r*r//14-a//9)
    timber = x%8 == 0 or b in (0, 15)
    if form in ('saw', 'rack'):
        if b%8 == 0 or r == 0:
            return h, TEAL
        return h, LENS if r >= (6 if form == 'rack' else 10) else PAINT if r <= 2 else DECK
    return h, OAK if timber else LENS if r <= 1 else WHITE if r == 2 else TEAL if r == 3 else DECK


def _foredeck(form, x, z):
    a, b = abs(x), abs(z)
    # 只有最后一间的两道白舷汇入艏柱，其余舱的防波舷沿纵向延伸。
    w = 13
    rise = (x+20)//10
    if form == 'knife':
        w = 13-(x+20)//4
        h = 14+rise-min(3, max(0, b-w)//3)
    elif form == 'hawse':
        h = 16 if _hip(x, b-10, 15, 4) <= 0 else 13 if b <= w else 10
    elif form == 'catheads':
        w = 12
        h = 18 if _hip(x+11, z, 5, 15) <= 0 else 14 if b <= w else 10
    elif form == 'breakwater':
        w = 15-max(0, x+2)//3
        h = 12+rise if b <= w else 10
    elif form == 'ram':
        w = 16-(x+20)//5
        h = 18 if b <= w-5 and x >= -6 else 14 if b <= w else 11
    elif form == 'spray':
        h = 17 if _hip(x-9, z, 6, 15, 4) <= 0 else 13 if b < w else 10
    elif form == 'chain':
        w = 11
        h = 15 if _hip(x+1, z, 16, 6, 5) <= 0 else 11 if b <= w else 9
    elif form == 'fins':
        w = 16-(x+20)//6
        h = 14+rise if abs(b-w) <= 2 or b <= 3 else 11
    elif form == 'wave':
        w = 13+z//10
        h = 11 if x+z//2 < -6 else 14 if x+z//2 < 7 else 17
    elif form == 'foresail':
        h = 16 if -15 <= z <= -6 else 14 if a < 15 and b <= 13 else 11
    elif form == 'sponsons':
        w = 11+max(0, 14-a)//3
        h = 17 if 8 <= b <= w and a <= 14 else 12 if b < w else 11
    else:
        h = 16 if _hip(a-9, z-8, 6, 6, 4) <= 0 else 13 if b <= w else 10
    if b >= w:
        return h, WHITE if b == w else GLASS if b == w+1 else TEAL
    return h, RED if not b else OAK if b == 1 else DECK


_ROOFS = (None, _bridge_roof, _boathouse, _shaft_roof, _ice_roof,
          _keel_roof, _crane_roof, _workshop, _foredeck)


def _canopy(zone, form, x, z):
    # 舷墙在低位先收一次。仅在原楼板范围内留出露天肩台，四门和承台不随之内移。
    top, mat = _ROOFS[zone](form, x, z)
    a, b = abs(x), abs(z)
    if zone == 4:
        lip = a+b + (x-z)//6
        if lip >= 27 and max(a, b) >= 16 and not (form == 'serac' and z in range(8, 13)):
            return (8, SNOW) if lip >= 31 else (10, ICE)
    elif zone == 8:
        if form != 'knife' and b >= 17 - (x+20)//12 and a+b >= 20:
            return 9, WHITE if b == 20 else TEAL if b >= 18 else PAINT
    elif zone == 3:
        if x > (-10 if form in ('clutch', 'transom') else -14) and b >= 16 and a+b >= 24:
            return 8, DARK if b == 20 else STONE
    elif form in ('ribs', 'wedges', 'scarf', 'rollers', 'bilge', 'stringers', 'splice'):
        if b >= 18 or a+b >= 30 and b >= 12:
            return 8, WHITE if b == 20 else DECK
    elif form in ('drying', 'davit', 'fleet', 'spurs', 'saw', 'dryer', 'weave', 'hooks', 'tandem'):
        if a >= 17 and b >= 6:
            return 8, DARK if a == 20 else STONE
    elif form in ('join', 'studio', 'helm', 'mould'):
        # 合龙栈的纵梁和工长转台的外梯贴近斜角，在尽端之外才开始退台。
        if a+b >= _CUT[zone]-1:
            return 8, STONE
    elif a+b >= (26 if form in ('compass', 'wheelhouse', 'float', 'bunks', 'saddle', 'pits') else 29):
        return 8, _FASCIA[zone] if a+b == _CUT[zone] else STONE
    return top, mat


# 门舷两侧各留一段完整窗组。驾驶楼用通窗，机械舱为百叶，艇舱留圆窗。
_BANDS = {'wheelhouse', 'chart', 'range', 'wings', 'helm', 'drying', 'quay', 'spurs',
          'poop', 'loft', 'stringers', 'cab', 'screen', 'studio', 'spray', 'sponsons', 'catheads'}
_VENTS = {'winches', 'collars', 'locker', 'turbine', 'balance', 'knees', 'wedges',
          'cable', 'pits', 'hatches', 'rack', 'kiln', 'chain', 'warps'}
_TALL = {'yards', 'flag', 'davit', 'fleet', 'transom', 'clutch', 'ribs', 'cant', 'join',
         'gantry', 'hooks', 'incline', 'tandem', 'canvas', 'saw', 'sails', 'foresail'}


def _skin(zone, form, x, y, z, top):
    a, b = abs(x), abs(z)
    u = min(a, b)
    trim = _FASCIA[zone]
    if zone == 4:
        v = (x-z)//6 if form in ('gorge', 'fault', 'teeth') else (x+z)//9
        # 冰壁下透出几段被雪压住的水线。两头出冰，接回护舷。
        if u >= 8 and (abs(x+2*z) % 13 < 8 or u == 12) and y <= 3:
            return (BLACK, IRON, SNOW)[y-1]
        # 冰槽长边的暗缝接到两端护舷，透光的冰窗仍用整块玻璃。
        if b == 20 and y == 7:
            return GLASS if y < top-2 and (y+v)%7 <= 1 else TEAL
        if y >= top-2:
            return SNOW
        return LENS if (y+v)%7 <= 1 else BLUE if y <= 3 else ICE
    if y <= 2:
        return BLACK if y == 1 else IRON
    if y == top-1:
        return TEAL if zone in (1, 3, 6, 8) else DARK
    line = 4 + ((x+20)//14 if zone == 8 else 0)
    if y == line-1:
        return WHITE if zone in (1, 8) else PAINT
    if a+b >= _CUT[zone]-1:
        if y == line+4:
            return WHITE
        return DARK if (a-b)%6 in (0, 1) else TEAL
    if u == 3 or u >= 9 and (u-9)%6 == 0:
        return BOLT if y in (4, 8) else DARK
    pane = LENS if zone in (5, 8) else GLASS
    mid = min(top-4, line+2)
    if form in _BANDS:
        if mid-1 <= y <= mid+2:
            return pane
        if y in (mid-2, mid+3):
            return TEAL if zone == 1 else trim
    elif form in _VENTS:
        if 5 <= y <= 8:
            return STONE if u%6 in (1, 5) else BLACK if y%2 else pane
    elif form in _TALL:
        if 5 <= y <= top-3:
            return pane if u%3 else BLACK if y%4 else trim
    else:
        d = ((u+3)%6-3)**2+(y-mid)**2
        if d <= 8:
            return pane if d <= 4 else DARK
    if zone == 5:
        return TEAL if y <= 7 else WHITE if y == 8 else DECK
    if zone in (2, 7) and y <= 4:
        return DECK
    return ('', WHITE, TEAL, ASH, ICE, TEAL, ASH, PINE, TEAL)[zone]


_NEIGHBORS = ((0, 1), (0, -1), (1, 0), (-1, 0))


def _plate(m, zone, form, roof, x, z):
    # 高侧一直包到低侧面层。挑檐单独从高处伸出，冰洞压顶时窗楣和侧封仍在。
    top, mat = roof[x, z]
    low = top
    cap = _FASCIA[zone]
    # 纵向甲板边板随各自的屋盖起伏。艏段跟随原有的收分，冰层中只露出端头。
    a, b = abs(x), abs(z)
    if zone != 8 and mat not in (GLASS, LENS):
        if b == 12 and (zone != 4 or a >= 16):
            mat = WHITE if zone != 4 else SNOW
        elif b == 13 and zone in (1, 2, 5, 7):
            mat = TEAL
        elif b == 0 and a >= 16 and zone in (1, 2, 3, 6, 7):
            mat = RED if a < 20 else DARK
    for dx, dz in _NEIGHBORS:
        u, v = x+dx, z+dz
        h = roof.get((u, v), (top,))[0]
        low = min(h, low)
        if top-h >= 3:
            m.put(u, top, v, cap)
            if zone == 4:
                if (u+dx, v+dz) in roof and roof[u+dx, v+dz][0] < top-1:
                    m.put(u+dx, top, v+dz, ICE)
                if (x+z)%5 == 0:
                    m.box(u, top-2, v, u, top-1, v, LENS)
            elif (x+z)%6 == 0:
                m.put(u, top-1, v, DARK)
    m.put(x, top, z, mat)
    if low == top:
        return
    if zone == 4:
        m.box(x, low, z, x, top-1, z, ICE if (x-z)%7 else LENS)
        m.put(x, top-1, z, TEAL if top-low >= 3 else SNOW)
    elif top-low < 3:
        m.box(x, low, z, x, top-1, z, mat)
    else:
        frame = TEAL if zone == 5 else OAK if zone in (2, 7) else DARK
        pane = LENS if zone in (7, 8) else GLASS
        # 白檐下压一线阴影，工舱的高侧窗在外坡露出木过梁。
        if zone in (1, 8):
            cap = ASH
        elif zone == 7 and b >= 8:
            cap = DECK
        m.put(x, low, z, frame)
        for y in range(low+1, top):
            panel = frame if (x+z)%6 == 0 else pane
            if form in _VENTS and y < top-2 and y%2:
                panel = BLACK
            m.put(x, y, z, cap if y == top-1 else panel)


def _floor(zone, x, z):
    a, b = sorted((abs(x), abs(z)))
    if a == 3 and b >= 4:
        return SEA if b in (6, 16) else _ACCENT[zone]
    if a <= 2:
        return DARK if b in (3, 17, 19) else STONE if zone in (3, 4, 6) else DECK
    if zone == 4:
        return ICE if (x+z//3) % 11 < 4 else BLUE if (x-z)//4 % 2 else SNOW
    if zone in (3, 6):
        return DARK if z % 6 == 0 else _ACCENT[zone] if abs(z) in (9, 16) else STONE
    if zone == 5:
        return IRON if abs(z) in (5, 12) else RED if x % 8 == 0 else DECK
    return OAK if x % 7 == 0 else STONE if b > 16 else PINE if zone == 7 else DECK


def _cradle(m, zone):
    # (±13, ±13) 的承台竖向无空洞，四周逐层放宽。横枕接中纵桁，
    # 向外的斜撑在舷墙内收口，留给公共落地的最低一层是岩石或砌体。
    for s in S:
        m.box(-18, -1, s*13, 18, -1, s*13, IRON)
        m.box(s*13, -2, -18, s*13, -1, 18, DARK)
    for s, t in QUADS:
        x, z = 13*s, 13*t
        for i in range(3):
            r = i+1
            m.box(x-r, i-3, z-r, x+r, i-3, z+r, (BLACK, STONE, DARK)[i])
        for k in range(3):
            m.box(x+(k+2)*s, k-3, z-t, x+(k+3)*s, k-3, z+t, DARK)
            m.box(x-s, k-3, z+(k+2)*t, x+s, k-3, z+(k+3)*t, DARK)
        # 低位冰槽咬进台脚，艏与龙门则只在背风角挂少量霜壳。
        depth = 3 if zone == 4 else 2 if zone in (2, 3, 5) else 1
        for u in range(6, 17):
            v = min(20, _CUT[zone]-u)
            # 冰挂在水线下连成簇，地坪的积雪点位不变。
            drop = 1 + ((u+s*z)//3+zone) % depth
            m.box(s*u, -drop, t*v, s*u, -1, t*v, ICE if drop > 1 else STONE)
            if (u+s*z+zone) % depth:
                m.put(s*u, 0, t*v, SNOW)


def _landings(m, zone, form, roof):
    """舷侧转过斜角，收进两根承台纵梁。未接廊时，长梁在端面露出榫头。"""
    for s in S:
        # 两排纵桁从四座承台内沿穿过，台座本身仍用原来的实心砌体。
        for x in span(-20, 20):
            if not 10 <= abs(x) <= 16:
                m.put(x, -1, 12*s, DARK)
    # 上下两道压条沿两格厚的斜角转向，收进端面的轨座。
    for x, z in roof:
        a, b = abs(x), abs(z)
        if min(a, b) < 12 or max(a, b) < 20 and a+b < _CUT[zone]-1:
            continue
        if zone != 4:
            m.put(x, 2, z, IRON)
        m.put(x, 7, z, TEAL)
        m.put(x, 8, z, WHITE if zone != 4 else SNOW)

    for dx, dz in _NEIGHBORS:
        def pos(w, y, d=20):
            return d*dx + w*dz, y, d*dz + w*dx

        def knee(w, height, cap):
            # 低屋面上的梁头向内收两级，盖板的下缘始终贴合原有坡面。
            for i in (1, 2):
                x, _, z = pos(w, 0, 20-i)
                h = roof[x, z][0]
                if h < height-i:
                    m.box(x, h+1, z, x, height-i, z, TEAL)
                    m.put(x, height-i, z, cap)

        if form == 'knife' and dx == 1:
            continue  # 艏柱在 _fair_bow 中收成实刃，此面没有后续舱段。

        # 横向只露出压在门槛下的钢梁，避免未接通的舷窗下挂着红色断头。
        if dz:
            m.box(*pos(-3, -2), *pos(3, -1, 18), DARK)
            m.box(*pos(0, -3), *pos(0, -3, 18), BLACK)
            for w in span(-11, 11):
                x, _, z = pos(w, 0)
                if roof[x, z][0] <= 10 and m.blocks[x, 8, z][0] not in (LENS, GLASS):
                    m.put(x, 8, z, WHITE if zone != 4 else SNOW)

        # 纵梁居中，侧向梁头藏进窗楣。
        for w in range(-2, 3):
            x, _, z = pos(w, 0)
            h = roof[x, z][0]
            if h == 8:
                m.put(x, 9, z, TEAL)
            if dx:
                m.put(x, 10, z, IRON if abs(w) < 2 else BOLT)
                m.put(x, 11, z, TEAL if abs(w) == 2 else RED if not w else IRON)
            else:
                m.put(x, 10, z, DARK if abs(w) == 2 else GLASS)
                m.put(x, 11, z, _FASCIA[zone])
        if dx:
            m.put(*pos(0, 12), BEAM, axis='x')
            m.put(*pos(0, 13), BEAM, axis='x')
            knee(0, 13, RED)
            for s in S:
                m.put(*pos(s, 12), DARK)
        for s in S:
            # 轨座、甲板梁和水线护木分层咬合。端部的短斜板把荷载送入门边肋柱。
            w = 12*s
            m.box(*pos(w, -2), *pos(w, -1, 17), DARK)
            for y, mat in enumerate((BLACK, IRON, PAINT, BOLT, TEAL, LAMP if dx else DARK, TEAL, WHITE), 1):
                m.put(*pos(w, y), mat)
            if dx:
                m.put(*pos(11*s, 8), DECK)
            m.put(*pos(8*s, 9), DARK)
            m.put(*pos(8*s, 10), BOLT)
            m.put(*pos(8*s, 11), DECK if dx else WHITE)
            m.put(*pos(9*s, 9), TEAL)
            m.put(*pos(9*s, 10), WHITE)
            m.put(*pos(10*s, 9), WHITE)
            knee(8*s, 11, DECK if dx else WHITE)


def _shell(m, zone, form):
    # 下挂的船底纵梁、压舱斜角与连续面层。仅在真实轮廓内铺设。
    roof = {}
    for x, z in product(range(-20, 21), repeat=2):
        a, b = abs(x), abs(z)
        if a+b > _CUT[zone]:
            continue
        roof[x, z] = _canopy(zone, form, x, z)
        m.put(x, 0, z, _floor(zone, x, z))
        if b <= 2:
            m.box(x, -3 if b == 0 else -2, z, x, -1, z, IRON if b < 2 else RED)
        elif b in (11, 18) or a % 8 == 0 or max(a, b) == 20 or a+b == _CUT[zone]:
            m.put(x, -1, z, DARK)
    for (x, z), (top, _) in roof.items():
        _plate(m, zone, form, roof, x, z)
        a, b = abs(x), abs(z)
        if max(a, b) == 20 or a+b >= _CUT[zone]-1:
            for y in range(1, top):
                m.put(x, y, z, _skin(zone, form, x, y, z, top))
            drift = (x-z+zone) % 13
            if min(a, b) >= 5 and drift <= (8 if zone == 4 else 2):
                m.box(x, 1, z, x, 1+drift//2, z, ICE)
                m.put(x, 2+drift//2, z, SNOW)
    _cradle(m, zone)
    # 两格厚的闭合闸板，开孔边界之外保留锁座、灯楣和门槛。
    for sx, sz in _NEIGHBORS:
        for u in range(-3, 4):
            x, z = 19*sx + u*sz, 19*sz + u*sx
            for y in range(1, 7):
                mat = DARK if abs(u) == 3 or y == 6 else _ACCENT[zone] if y in (1, 5) or not u else STONE
                if not u and y == 6:
                    mat = SEA
                m.box(x, y, z, x+sx, y, z+sz, mat)
        for u in (-9, 9):
            x, z = 19*sx+u*sz, 19*sz+u*sx
            top = roof[x, z][0]
            m.box(x, 1, z, x, top-1, z, ICE if zone == 4 else DARK)
            m.put(x, 5, z, LAMP)
            if top < 13:
                continue
            for k in range(1, 4):
                m.box(x-k*sx, top-4+k, z-k*sz, x-k*sx, top-3+k, z-k*sz, _ACCENT[zone])
    _crown(m, zone, form, roof)
    # 雪只积在舱楼背风一侧的低檐脚下。
    for (x, z), (top, _) in roof.items():
        if zone == 4 or abs(z) < 9 or top >= 17:
            continue
        step = roof.get((x, z-1), (top,))[0]
        if step >= top+4 and (x, top+1, z) not in m.blocks:
            m.put(x, top+1, z, SNOW)
    _landings(m, zone, form, roof)


def _truss(m, x, y, reach, paint=OCHRE):
    """沿 Z 的双弦桁架，腹杆每四格交替接入上下弦。"""
    m.box(x, y, -reach, x, y, reach, DARK)
    m.box(x, y+4, -reach, x, y+4, reach, paint)
    for z in span(-reach, reach):
        h = abs(z % 8 - 4)
        m.box(x, y+max(0, h-1), z, x, y+h, z, paint)
        if z % 8 == 0:
            m.box(x, y+1, z, x, y+3, z, IRON)
            m.put(x, y, z, LAMP)


def _screw(m, x, y, z, r, spin=1):
    """有弯角的宽叶桨。毂后留出轴套，尖端与前一叶错开。"""
    for u, v in ((1, 0), (0, 1), (-1, 0), (0, -1)):
        for i in range(2, r+1):
            offset = i*i // (2*r)
            for j in range(offset-1, offset+2):
                yy, zz = y+u*i+spin*v*j, z+v*i-spin*u*j
                m.put(x, yy, zz, RUST if i == r else OCHRE)
                if j == offset:
                    m.put(x+1, yy, zz, RED)
    m.box(x-1, y-1, z-1, x+1, y+1, z+1, DARK)
    m.put(x+1, y, z, LAMP)


def _gallery(m, roof, x1, x2, z, h, paint):
    """舱楼外沿的架空操作廊。扶手靠舷，廊下的空档露出整条窗带。"""
    s = 1 if z > 0 else -1
    m.box(x1, h, z, x2, h, z+s, DARK)
    m.box(x1, h+2, z+s, x2, h+2, z+s, paint)
    for x in range(x1, x2+1):
        if x in (x1, x2) or x%6 == 0:
            m.box(x, roof[x, z][0], z, x, h, z, DARK)
            m.put(x, h+1, z+s, paint)
            m.put(x, h, z+s, BOLT)


def _funnel(m, roof, x, z, h, paint):
    """围绕封闭的暗色井口起风帽。"""
    base = roof[x, z][0]
    m.edge(x-1, base, z-1, x+1, h-1, z+1, ASH)
    m.edge(x-1, h-2, z-1, x+1, h-2, z+1, paint)
    m.box(x-1, h-1, z-1, x+1, h-1, z+1, BLACK)
    m.edge(x-2, h, z-2, x+2, h, z+2, DARK)
    for s in S:
        m.put(x+s, h, z+s, STONE)


def _yardarm(m, roof, x, h):
    _timber(m, x, roof[x, 0][0], 0, x, h, 0, MAST)
    _timber(m, x, h-2, -9, x, h-2, 9, MAST)
    for s in S:
        for i in range(1, 9):
            y = h-2-i//2
            m.box(x, y, s*i, x, y+1, s*i, DARK)
        m.put(x, h-2, 9*s, RED)
    m.put(x, h, 0, WHITE)


def _boat_cranes(m, roof, form):
    # 艇棚的短吊臂向内探，不与南岸的整跨龙门争天际线。
    if form in ('slip', 'davit', 'fleet'):
        for x in ((-11, 9) if form != 'fleet' else (-14, 0, 14)):
            for s in ((1,) if form == 'slip' else S):
                h = 20 if form == 'fleet' else 19
                m.box(x, roof[x, 17*s][0], 17*s, x, h-5, 17*s, IRON)
                for k in range(6):
                    m.box(x, h-6+k, (17-k)*s, x, h-5+k, (17-k)*s, RED)
                m.box(x, h, 12*s, x, h, 7*s, RED)
                m.box(x, roof[x, 7*s][0], 7*s, x, h-1, 7*s, BLACK)
    elif form == 'drying':
        for x in (-10, 10):
            _timber(m, x, 17, -15, x, 17, 15, BEAM)
            for z in (-13, 13):
                _timber(m, x-5, 17, z, x+5, 17, z, MAST)
    elif form == 'winches':
        _gallery(m, roof, -16, 12, -15, 13, RED)
        _gallery(m, roof, -16, 12, 15, 13, RED)
    elif form == 'quay':
        _gallery(m, roof, -14, 14, -16, 14, WHITE)
    elif form == 'float':
        _funnel(m, roof, 9, -5, 17, RED)


def _runway(m, x):
    """跨两条外轨的 A 字门腿。上弦留空，吊索从下弦的行车垂下。"""
    for s in S:
        z = s*17
        m.box(x-3, 12, z, x+3, 13, z, IRON)
        for t in S:
            m.put(x+t*3, 12, z+s, BOLT)
            for i in range(3):
                u = x+t*(3-i)
                m.box(u, 13+i, z, u, 14+i, z, OCHRE)
        m.box(x-1, 16, z-1, x+1, 16, z+1, DARK)
    for z in span(-18, 18):
        m.put(x, 17, z, TEAL)
        m.put(x, 20, z, OCHRE)
        k = abs(z%6-3)
        if k in (1, 2):
            m.put(x, 17+k, z, PAINT)
        elif z%6 == 0:
            m.box(x, 18, z, x, 19, z, DARK)
    # 固定端的压重块和从梁侧下挂的司机室。
    m.box(x-1, 15, -16, x+1, 17, -13, ASH)
    m.box(x-1, 16, -16, x+1, 16, -13, RED)
    m.box(x, 17, 10, x+3, 17, 14, OCHRE)
    m.box(x+1, 15, 10, x+3, 16, 14, GLASS)
    m.box(x+1, 14, 10, x+3, 14, 14, DARK)


def _suspended(m, x, z, y, half, lifts):
    """一根离开棚面的工字梁。吊带绕过下翼缘，双索接到各自的小车。"""
    m.box(x-half, y, z-1, x+half, y, z+1, IRON)
    m.box(x-half, y+1, z, x+half, y+1, z, RED)
    for u in lifts:
        m.box(u-1, 17, z-1, u+1, 18, z+1, DARK)
        m.box(u-1, 16, z-1, u+1, 16, z+1, OCHRE)
        m.box(u, y, z-1, u, y, z+1, BLACK)
        for s in S:
            m.box(u, y+1, z+s, u, 15, z+s, BLACK)
            m.put(u, 17, z+2*s, BOLT)


def _derrick(m):
    # 长悬臂朝艏，后端铸铁配重。桅根坐在横向跑道上，两侧斜撑夹住转座。
    m.box(-10, 13, -17, -8, 13, 17, DARK)
    for s in S:
        for i in range(4):
            m.box(-9, 13+i, 6+s*(4-i), -9, 14+i, 6+s*(4-i), OCHRE)
    m.box(-10, 16, 5, -8, 17, 7, IRON)
    for x in range(-17, 17):
        y = 14+(x+17)//10
        m.put(x, y, 6, DARK)
        m.put(x, y+1, 6, TEAL)
        m.put(x, y+3, 6, OCHRE)
        if x%4 == 0 or x in (-17, -7, 3, 13):
            m.put(x, y+2, 6, DARK)
    m.box(-17, 14, 4, -14, 17, 8, ASH)
    m.box(-17, 15, 4, -14, 15, 8, RED)
    m.box(-7, 15, 7, -4, 17, 9, GLASS)
    m.box(-7, 18, 7, -4, 18, 9, OCHRE)
    m.box(-7, 14, 7, -4, 14, 9, DARK)
    _suspended(m, 13, 6, 12, 5, (13,))


def _travelling_cranes(m, roof, form):
    # 外轨通长，桥吊只在总吊场成双。低棚让出天际线，斜梁在轨间错开。
    for s in S:
        m.box(-17, 12, 17*s, 17, 12, 17*s, DARK)
        # 止轮器落在斜角台座上。向内的撑脚与门腿间留出连续的轨下空隙。
        for t in S:
            for i in range(3):
                x, z = (17-i)*t, 17*s
                h = roof[x, z][0]
                if h < 12:
                    m.box(x, min(h+1+i, 12), z, x, 12, z, DARK)
            m.put(17*t, 12, 17*s, BOLT)
            m.put(17*t, 13, 17*s, PAINT)
        for x in (-9, 9):
            m.box(x, 1, s*17, x, 11, s*17, OCHRE)
            m.put(x, 13, s*17, DARK)
            m.put(x, 12, s*17, BOLT)
    if form == 'shed':
        _runway(m, 0)
        _suspended(m, 0, 4, 11, 5, (0,))
    elif form == 'gantry':
        _runway(m, 9)
        _suspended(m, 9, -5, 14, 7, (9,))
    elif form == 'tandem':
        for x in (-9, 9):
            _runway(m, x)
            for z in (-3, 3):
                m.box(x, 14, z, x, 17, z, BLACK)
        _suspended(m, 0, 0, 14, 16, (-9, 9))
    elif form == 'derrick':
        _derrick(m)
    elif form == 'balance_rail':
        for s in S:
            m.box(9*s, 15, -16, 9*s, 15, 16, DARK)
            m.box(7*s, 15, 8*s, 11*s, 17, 13*s, IRON)
            m.box(7*s, 16, 8*s, 11*s, 16, 13*s, OCHRE)
            m.box(9*s, 18, 8*s, 9*s, 18, 13*s, DARK)
    elif form == 'incline':
        for s in S:
            x = 9*s
            for i in range(33):
                z, y = s*(i-16), 13+i//7
                m.box(x, y, z, x, y+1, z, DARK)
                m.put(x, y+3, z, OCHRE)
                if i%7 in (0, 3) or i == 32:
                    m.box(x, y+1, z, x, y+2, z, OCHRE)
            m.box(x-1, 13, -16*s, x+1, 16, -13*s, IRON)
            m.box(x, 12, 16*s, x, 17, 16*s, OCHRE)
            m.box(x, 11, 7*s, x, 17, 7*s, BLACK)
    elif form == 'cab':
        _gallery(m, roof, -15, 12, -14, 15, OCHRE)
        for s in S:
            m.box(9, 13, s*10, 9, 14, s*10, BLACK)
    elif form == 'hatches':
        for x, s in product((-11, 7), S):
            m.box(x, 13, 10*s, x, 16, 10*s, BLACK)
            m.box(x, 16, 5*s, x, 16, 15*s, OCHRE)
    elif form == 'screen':
        _gallery(m, roof, -17, 17, 5, 13, OCHRE)
    elif form == 'cable':
        for x, s in product((-11, 11), S):
            _funnel(m, roof, x, 10*s, 17, OCHRE)


def _skylight(m, roof, x1, x2, z, frame):
    """有围板的低矮采光舱口，中脊抬高一格，两端切角。"""
    for x in span(x1, x2):
        end = min(x-x1, x2-x)
        w = 1 if end == 0 else 2
        y = roof[x, z][0]+1
        for i in span(-w, w):
            h = y+int(abs(i) < w and end > 0)
            m.box(x, min(roof[x, z+i][0]+1, h), z+i, x, h, z+i, DARK)
            m.put(x, h, z+i, frame if abs(i) == w or end%5 == 0 else LENS)


def _loft_details(m, roof, form):
    if form == 'kiln':
        for s, t in QUADS:
            _funnel(m, roof, s*8, t*9, 20 if s == t else 18, RED)
    elif form == 'galley':
        for x in (-10, -3):
            _funnel(m, roof, x, 0, 20, WHITE)
        _skylight(m, roof, 2, 14, 0, OAK)
    elif form == 'studio':
        _gallery(m, roof, -15, 15, -16, 14, PINE)
        _skylight(m, roof, -10, 3, 4, OAK)
        _funnel(m, roof, 8, 5, 19, RUST)
    elif form == 'sails':
        for s in S:
            _timber(m, -16, 19, s*6, 16, 19, s*6, MAST)
            for x in (-10, 10):
                for i in range(5, 17):
                    m.put(x, roof[x, i*s][0]+1, i*s, BEAM, axis='z')
    elif form == 'bunks':
        for s in S:
            for x in (-10, 5):
                _skylight(m, roof, x, x+6, 13*s, OAK)
        _funnel(m, roof, -4, 0, 16, RUST)
    elif form == 'canvas':
        # 挑到南坡外的晾帆横桁，白帆收成两幅不等长的三角。
        for x in (-14, 2, 13):
            _timber(m, x, roof[x, 9][0], 9, x, 19, 9, MAST)
        _timber(m, -15, 18, 9, 14, 18, 9, MAST)
        for x in span(-13, 12):
            if x != 2:
                drop = (1-x)//3 if x < 2 else (12-x)//3
                m.box(x, 17-drop, 9, x, 17, 9, WHITE if x not in (-13, 3) else RUST)
    elif form == 'dryer':
        for z in (-10, 7):
            _timber(m, -16, 18, z, 16, 18, z, MAST)
            for x in (-7, 7):
                _timber(m, x, roof[x, z][0], z, x, 19, z, BEAM)
    elif form == 'saw':
        for x in (-8, 5, 18):
            reach = 12 if x < 18 else 5
            _timber(m, x, 18, -reach, x, 18, reach, MAST)
            for z in range(-reach, reach+1, 6):
                _timber(m, x-3, 17, z, x, 17, z, BEAM)
    else:  # 木样架和样板间，横枕上架设成捆的长船材。
        for z, x1, x2 in (((8, -15, 11), (14, -8, 13)) if form == 'rack' else ((-9, 0, 15),)):
            y = roof[x1, z][0]
            for x in (x1+2, x2-2):
                _timber(m, x, y+1, z-3, x, y+1, z+3, BEAM)
            for dz in (-2, 0, 2):
                _timber(m, x1, y+2, z+dz, x2, y+2, z+dz, MAST)
            for x in (x1+2, x2-2):
                m.box(x, y+2, z-2, x, y+2, z+2, DARK)
        if form == 'mould':
            _skylight(m, roof, -2, 14, 6, OAK)


def _bulwark(m, roof, nose, reach, sweep):
    """V 形挡浪板。向艉的短肘板支住护舷，两列导水槽均向外敞开。"""
    for z in span(-reach, reach):
        b = abs(z)
        x = nose-b//sweep
        y = roof[x, z][0]
        h = y+(3 if b <= reach//2 else 2)
        m.box(x, y+1, z, x, h-1, z, TEAL)
        m.put(x, h, z, WHITE)
        if b%sweep == 0 and b:
            m.box(x+1, y+1, z, x+1, h, z, WHITE)
        if b%4 == 0:
            m.box(x-1, y+1, z, x-1, h-1, z, DARK)


def _foredeck_details(m, roof, form):
    for (x, z), (y, mat) in roof.items():
        if mat == WHITE:
            m.put(x, y+1, z, WHITE)
    if form == 'knife':
        # 两侧抬升的冰带和艏柱连成一体，末端由 _fair_bow 切出实体立刃。
        for x in span(-19, 19):
            w = 13-(x+20)//4
            for s in S:
                y = roof[x, s*w][0]
                m.box(x, y+1, s*w, x, y+2, s*w, WHITE)
                m.put(x, y+1, s*(w-1), TEAL if x%5 else RED)
        _bulwark(m, roof, 3, 8, 2)
        _skylight(m, roof, -16, -6, 0, WHITE)
        _timber(m, 7, 18, 0, 20, 18, 0)
        _timber(m, 14, 19, 0, 20, 19, 0)
    elif form == 'foresail':
        _yardarm(m, roof, -9, 20)
        _skylight(m, roof, 0, 12, -10, WHITE)
        _bulwark(m, roof, 9, 5, 2)
    elif form == 'spray':
        _gallery(m, roof, -15, 14, 16, 14, WHITE)
        _skylight(m, roof, -15, -3, 0, WHITE)
        for s in S:
            _funnel(m, roof, 8, 8*s, 20, RED)
    elif form in ('hawse', 'warps'):
        # 锚链在导槽里向东走，绕过两侧绞盘。
        for s in S:
            x, z = (8, 10*s) if form == 'hawse' else (9*s, 8)
            m.disk(x, 17, z, 3, TEAL)
            m.disk(x, 18, z, 2, IRON)
            m.disk(x, 19, z, 3, WHITE)
            m.disk(x, 19, z, 2, DARK)
            m.put(x, 19, z, BOLT)
            if form == 'hawse':
                for u in span(-13, 5):
                    m.put(u, 17, z, BLACK if u%3 else STONE)
            else:
                for v in span(-11, 5):
                    m.put(x, roof[x, v][0]+1, v, BLACK if v%3 else STONE)
        _bulwark(m, roof, -4 if form == 'hawse' else 12, 5, 2)
    elif form == 'catheads':
        for s in S:
            _timber(m, -13, 19, s*9, -2, 19, s*9)
            m.box(-3, 15, s*9, -3, 18, s*9, BLACK)
            m.box(-4, 15, s*9, -2, 16, s*9, OCHRE)
        _skylight(m, roof, 1, 14, 0, WHITE)
    elif form == 'chain':
        for x in (-12, 0, 12):
            m.box(x, 16, -5, x, 16, 5, DARK)
            for z in (-5, 5):
                m.put(x, 17, z, BOLT)
        for x in (-10, 2):
            _skylight(m, roof, x, x+8, 0, PAINT)
    elif form == 'sponsons':
        for s in S:
            _skylight(m, roof, -10, 10, 10*s, WHITE)
        _bulwark(m, roof, 15, 6, 1)
    elif form == 'fins':
        for x in (-11, 1, 13):
            _skylight(m, roof, x-4, x+4, 0, PAINT)
    elif form == 'wave':
        _bulwark(m, roof, 13, 10, 3)
        _skylight(m, roof, -16, -5, -6, WHITE)
    elif form == 'ram':
        _bulwark(m, roof, -9, 11, 2)
        _skylight(m, roof, -2, 12, 0, PAINT)
    else:
        _bulwark(m, roof, 13, 9, 2)
        _bulwark(m, roof, 2, 12, 3)
        for s in S:
            _skylight(m, roof, -16, -7, 6*s, WHITE)


def _crown(m, zone, form, roof):
    if zone == 1:
        if form == 'yards':
            _yardarm(m, roof, -11, 20)
            _yardarm(m, roof, 9, 19)
        elif form == 'chart':
            _gallery(m, roof, -14, 15, -16, 14, WHITE)
        elif form == 'range':
            for s in S:
                _gallery(m, roof, -14, 14, s*16, 14, WHITE)
        elif form == 'wheelhouse':
            _gallery(m, roof, -12, 14, -13, 15, WHITE)
            for x, z in product((-9, 4), (-4, 4)):
                m.box(x, 16, z, x, roof[x, z][0], z, DARK)
            for x in (-7, 11):
                m.box(x, 19, -4, x, 20, 4, TEAL)
        elif form == 'helm':
            _yardarm(m, roof, -8, 20)
    elif zone == 2:
        _boat_cranes(m, roof, form)
    elif zone == 3:
        for s in S:
            _screw(m, -18, 7, 10*s, 4, s)
            if form == 'turbine':
                _funnel(m, roof, s*5, 10*s, 20, RUST)
                _funnel(m, roof, -s*5, 10*s, 19, RUST)
            elif form in ('shafts', 'transom'):
                for x in span(-20, 20):
                    y = roof[x, 10*s][0]
                    m.put(x, y+1, 10*s, DARK)
        if form == 'locker':
            _gallery(m, roof, -15, 15, -16, 14, RUST)
    elif zone == 4:
        if form == 'cascade':
            for x in (-13, -7, 4, 12):
                for i in range(5):
                    z = i-8
                    m.box(x, 16, z, x+1, 19-i//2, z, ICE if i < 4 else LENS)
        elif form == 'serac':
            for x in (-14, -6, 7, 13):
                m.box(x, 12, 10, x+1, roof[x, 10][0], 10, ICE)
    elif zone == 5:
        # 连续可辨的龙骨横剖，U 形肋从船底次第咬到两舷。
        m.box(-20, 10, -1, 20, 11, 1, IRON)
        for s in S:
            _timber(m, -20, 11, 2*s, 20, 11, 2*s)
            m.box(-20, 11, 8*s, 20, 11, 8*s, DECK)
            for x in (-16, -8, 0, 8, 16):
                for i in range(17):
                    y = 11 + i*i//52
                    _timber(m, x, y, i*s, x+1, y+1, i*s)
                m.put(x, 11, 6*s, LAMP)
                m.box(x, 15, 16*s, x+1, 16, 16*s, BLACK)
                m.put(x, 10, 0, BOLT)
        for x in span(-20, 20):
            m.put(x, roof[x, 0][0]+1, 0, BEAM, axis='x')
        if form in ('ribs', 'bilge', 'cant'):
            for s in S:
                _timber(m, -18, 15, s*15, 18, 15, s*15, MAST)
        elif form == 'loft':
            _gallery(m, roof, -16, 16, 17, 14, RED)
        elif form == 'join':
            for x in (-5, 5):
                m.box(x, 16, -14, x, 19, 14, IRON)
                m.box(x, 20, -14, x, 20, 14, RED)
    elif zone == 6:
        _travelling_cranes(m, roof, form)
    elif zone == 7:
        _loft_details(m, roof, form)
    else:
        _foredeck_details(m, roof, form)


# 踏步用实心整块，每次升降一格。高架下方不填实，可从低位横切。
def _stage(m, x, z, w, d, h, along='x', face=DECK, ways=S):
    m.box(x-w, h, z-d, x+w, h, z+d, face)
    m.edge(x-w, h, z-d, x+w, h, z+d, DARK)
    for s, t in QUADS:
        m.box(x+w*s, 1, z+d*t, x+w*s, h, z+d*t, IRON)
        m.put(x+w*s, h, z+d*t, OCHRE)
    for s in ways:
        for i in range(1, h):
            a, b = w+i, d+i
            if along == 'x':
                m.box(x+s*a, 1, z-1, x+s*a, h-i, z+1, face)
            else:
                m.box(x-1, 1, z+s*b, x+1, h-i, z+s*b, face)


def _drum(m, x, z, r=2, h=3, body=DECK, y=0):
    for i in range(1, h+1):
        m.disk(x, y+i, z, r if i in (1, h) else r-1, DARK if i in (1, h) else body)
    m.put(x, y+h, z, BOLT)


def _jib(m, x, z, bottom, y=12):
    """黄黑滑车与偏心的 J 形吊钩。"""
    m.box(x-2, y-1, z-1, x+2, y, z+1, DARK)
    for s in S:
        m.box(x+s, bottom+3, z, x+s, y-2, z, BLACK)
        m.box(x-1, bottom+3, z+s, x+1, bottom+4, z+s, OCHRE)
        m.put(x, bottom+3, z+s, BOLT)
    m.box(x, bottom, z, x, bottom+4, z, DARK)
    m.box(x-2, bottom, z, x, bottom, z, DARK)
    m.put(x-2, bottom+1, z, RUST)


def _crate(m, x, z, h=2, body=DECK, y=0):
    m.box(x-1, y+1, z-1, x+1, y+h, z+1, body)
    m.box(x, y+1, z-1, x, y+h, z+1, OAK)
    m.box(x-1, y+h, z, x+1, y+h, z, DARK)
    m.put(x, y+h, z, OCHRE)


def _bridge(m, x, h=6, paint=DECK):
    """过街桥，两端双向登桥。轴线下可直走。"""
    for s in S:
        w = 2 if x else 4
        ways = tuple(t for t in S if not x or x*(x+t*(h+1)) > 2*abs(x))
        _stage(m, x, 11*s, w, 2, h, 'x', paint, ways)
    m.box(x-2, h, -9, x+2, h, 9, paint)
    for a in (-2, 2):
        m.box(x+a, h, -9, x+a, h, 9, RED)
        for z in (-6, 6):
            m.box(x+a, h+1, z, x+a, 12, z, DARK)


def _ground(*pairs):
    return [(x, 0, z) for x, z in pairs]


def _pair(x, y, z):
    return [(-x, y, z), (x, y, z)]


def _ends(x, y, z):
    return [(x, y, -z), (x, y, z)]


def _vessel(m, z, keel, length, beam, paint):
    """完整的坞中船，平艉、弧腹、长收尖、抬高一层的艏柱。length 为半长。"""
    for x in span(-length, length):
        aft, fore = length+x, length-x
        width = min(beam, 1+aft, (fore*beam+length//2)//length + (fore > 0))
        w = max(0, width-1)
        m.put(x, keel, z, IRON)
        m.box(x, keel+1, z-w, x, keel+1, z+w, RED)
        m.box(x, keel+2, z-width, x, keel+2, z+width, paint)
        m.box(x, keel+3, z-w, x, keel+3, z+w, DECK)
        for s in S:
            m.put(x, keel+3, z+width*s, WHITE)
            if width and x % 4 == 1:
                m.put(x, keel+2, z+width*s, LENS)
            if fore < length//3 or aft < 2:
                m.put(x, keel+4, z+width*s, paint)
    for y, mat in enumerate((WHITE, GLASS, DARK), keel+4):
        m.box(-length//2, y, z-1, -1, y, z+1, mat)
    m.box(-length//2, keel+7, z, -length//2, keel+8, z, IRON)
    m.box(2, keel+4, z, 2, keel+7, z, OAK)
    m.box(2, keel+6, z-2, 2, keel+6, z+2, OAK)
    m.put(2, keel+8, z, LAMP)


def _wheel(m, x, y, z, r, color):
    for u, v in product(span(-r, r), repeat=2):
        d = u*u+v*v
        if (r-1)**2 <= d <= r*r+r:
            m.box(x, y+u, z+v, x+1, y+u, z+v, color)
        elif (not u or not v or abs(u) == abs(v)) and d < r*r:
            m.put(x, y+u, z+v, DARK)
            if u and v:
                m.put(x, y+u, z+v-(1 if v > 0 else -1), DARK)
    m.box(x-1, y-1, z-1, x+2, y+1, z+1, IRON)
    m.put(x+2, y, z, LAMP)


def _pilot(m, name):
    if name == 'shipwrights_model':
        # 一进楼就能仰视整船。艏尖指向真实艏柱，下方三条嵌线照应两舷和龙骨。
        _vessel(m, 0, 7, 17, 6, NAVY)
        for x, z in product((-9, 4), (-4, 4)):
            m.box(x, 11, z, x, 16, z, DARK)
            _drum(m, x if x < 0 else 7, z*3, 2, 2, OCHRE)
        for z in (-6, 0, 6):
            m.box(-15, 0, z, 15-abs(z), 0, z, IRON if z == 0 else WHITE)
        return [], _pair(12, 0, -7)
    if name == 'chart_balcony':
        _bridge(m, -9)
        for z in (-12, 12):
            _stage(m, 10, z, 4, 2, 2, face=PINE)
            m.box(7, 3, z+1, 13, 3, z+1, TEAL)
        return [], [(-9, 6, 5)]
    if name == 'signal_lockers':
        for x, s in product((-11, 8, 13), S):
            _timber(m, x, 1, s*11, x, 13, s*11, MAST)
            for i, mat in enumerate((WHITE, RED, NAVY)):
                m.box(x+1, i+6, s*11, x+3, i+6, s*11, mat)
            _crate(m, x, s*9, 2, TEAL)
        return [], _ends(-8, 0, 9)
    if name == 'sightline':
        for s in S:
            _stage(m, 0, s*12, 10, 2, 6, ways=())
            # 跨门的测距桥以两端外梯登顶。
            for t in S:
                for i in range(1, 6):
                    m.box(t*(10+i), 1, s*12-1, t*(10+i), 6-i, s*12+1, STONE)
                    _drum(m, t*7, s*12, 1, 2, TEAL, 6)
        return [], [(4, 6, -12)]
    if name == 'binnacle':
        for s, t in QUADS:
            _stage(m, 10*s, 10*t, 3, 3, 2, 'z', TEAL)
            _drum(m, 11*s, 11*t, 2, 3, OCHRE, 2)
        return [], _pair(8, 2, -8)
    if name == 'rudder_race':
        for s in S:
            m.box(-13, 1, s*8, -5, 2, s*9, TEAL)
            m.box(5, 1, s*10, 13, 1, s*11, DECK)
            _wheel(m, 10, 5, 10*s, 4, OCHRE)
        return _ground((-9, 5), (8, -5), (-9, -5), (13, 4), (-7, 13), (6, -14), (0, 10)), [(15, 0, 6)]
    if name == 'lookouts':
        for s in S:
            _stage(m, 10*s, 9*s, 3, 3, 4, 'z', TEAL)
            m.box(s*6, 1, -s*5, s*8, 4, -s*7, WHITE)
            m.box(s*6, 4, -s*5, s*8, 4, -s*7, NAVY)
        return [(10, 4, 8), (-10, 4, -8)] + _ground((11, -6), (-11, 6), (0, 12), (0, -12), (6, 1)), [(-14, 0, 12)]
    if name == 'telegraph':
        for s, t in QUADS:
            x, z = s*(7 if s == t else 12), t*9
            _drum(m, x, z, 2, 4, OCHRE)
            m.box(x, 5, z, x, 12, z, IRON)
            m.box(x-2, 6, z, x+2, 6, z, RUST)
        return _ground((0, -9), (-8, 0), (0, 9), (8, 0), (-6, 9), (6, -9), (-13, -8), (13, 8)), [(15, 0, -5)]
    if name == 'blind_baffles':
        for s in S:
            for i in range(10):
                x = s*(5+i)
                m.box(x, 1, s*(5+i//2), x, 5, s*(6+i//2), WHITE if i % 3 else TEAL)
            m.box(s*8, 1, -s*13, s*9, 3, -s*7, STONE)
        return _ground((7, 11), (-7, -11), (-12, 9), (12, -9), (11, 4), (-11, -4), (0, -8)), [(-5, 0, 14)]
    if name == 'admirals_walk':
        _bridge(m, 0, 7, PINE)
        for s in S:
            _wheel(m, -14, 6, 8*s, 5, RED)
            _crate(m, 11, 7*s, 3)
        return [(0, 7, 7), (0, 7, -7)] + _ground((9, 0), (-9, 0), (6, 6), (6, -6), (-7, -8), (-7, 8)), _ends(13, 0, 11)
    # 两扇巨舵轮相向夹住无遮挡的授旗场，舵台可从南北两端反切。
    for s in S:
        _wheel(m, -16 if s < 0 else 15, 7, -9*s, 6, OCHRE)
        _stage(m, s*11, 0, 2, 6, 7, 'z', PINE)
        for z in (-11, 11):
            _timber(m, 9*s, 1, z, 9*s, 13, z)
            m.box(9*s, 9, z, 13*s, 12, z, TEAL)
    return _ground((0, -8), (0, 8), (-6, 5), (6, -5)) + _pair(11, 7, 4) + _pair(6, 0, 11), _pair(6, 0, -14)


_district(1, _pilot,
    hub=(('shipwrights_model', '悬空总装样船'),),
    hall=(('chart_balcony', '海图看台'), ('signal_lockers', '信号旗架'), ('sightline', '跨门测距桥')),
    cache=(('binnacle', '罗经校准台'),),
    skirmish=(('rudder_race', '舵柄赛道'),), crossfire=(('lookouts', '对角瞭台'),),
    hold=(('telegraph', '传令钟阵'),), ambush=(('blind_baffles', '折光风障'),),
    elite=(('admirals_walk', '领航官巡桥'),), vault=(('helm_court', '双舵授旗场'),))


def _pontoons(m, x, z, h, hull=TEAL):
    """工作艇的舷梯接到船中开口，艇首、艇尾均有落脚余量。"""
    _vessel(m, z, h, 12, 3, hull)
    s = 1 if z > 0 else -1
    if h == 1:
        # 低位检修艇抽去舯部一段，舱室由两边的龙门横梁托起。
        for i, y, j in product(range(-2, 3), range(1, 6), range(z-3, z+4)):
            m.blocks.pop((i, y, j), None)
        for i in (-3, 3):
            m.box(i, 1, z-2, i, 6, z+2, IRON)
        m.box(-3, 6, z-2, 3, 6, z+2, TEAL)
        for i in range(4):
            m.box(x-1, 1, z+(3+i)*s, x+1, 4-i, z+(3+i)*s, DECK)
    else:
        # 整艇抬升，纵向栈梯与艇并行，转过末级可直接跳帮。
        for i in range(9):
            m.box(x+i, 1, z+3*s, x+i, 9-i, z+5*s, DECK)
        for u in (-8, 6):
            m.box(u-1, 1, z, u+1, h, z, IRON)
            m.box(u-1, h-1, z-2, u+1, h, z+2, DARK)


def _mooring(m, name):
    if name == 'tender_berth':
        _pontoons(m, 5, 9, 1)
        _drum(m, -10, -10, 3, 3)
        _drum(m, 10, -10, 3, 3)
        return [], [(5, 4, 9)]
    if name == 'net_dryer':
        for x, s in product((-12, 8), S):
            _timber(m, x, 1, s*6, x, 11, s*6, MAST)
            _timber(m, x, 10, s*6, x, 10, s*15, MAST)
            for z in range(7, 16):
                m.box(x, 3+z%3, s*z, x, 9, s*z, GLASS if z%3 else OAK)
        return [], _ends(12, 0, 9)
    if name == 'capstan_bank':
        for x, s in product((-12, -6, 9), S):
            _drum(m, x, s*11, 2, 3, RED)
            _timber(m, x-2, 4, 11*s, x+2, 4, 11*s, MAST)
        return [], [(13, 0, 13)]
    if name == 'float_repair':
        _stage(m, -9, 11, 4, 3, 3)
        for x, z in ((9, -11), (10, 9), (-9, -9)):
            for i in range(4):
                m.disk(x, i+1, z, 3-i//2, WHITE if i%2 else RUST)
        return [], [(-11, 3, 11)]
    if name == 'bollard_chase':
        for s in S:
            for x in (-12, -5, 5, 12):
                _drum(m, x, s*(7 if x*s < 0 else 11), 2, 3, RED)
        return _ground((-8, -6), (8, 6), (-9, 12), (9, -12), (0, 11), (0, -11), (-12, 0)), [(15, 0, 5)]
    if name == 'slip_lanes':
        for s in S:
            _stage(m, s*9, -s*12, 5, 2, 2, 'z')
            m.box(s*5, 1, s*6, s*6, 2, s*15, RED)
            m.box(s*13, 1, s*6, s*14, 2, s*15, RED)
        return [(9, 2, -12), (-9, 2, 12)] + _ground((-9, -13), (9, 13), (-9, -6), (9, 6), (0, -8)), [(-15, 0, 5)]
    if name == 'two_tugs':
        for s in S:
            _pontoons(m, 5, 9*s, 6, NAVY if s < 0 else RED)
        return _ends(5, 9, 9) + _ground((-10, 2), (10, -2), (-6, 0), (0, -14), (0, 14), (15, 5)), _ends(-14, 0, 12)
    if name == 'quay_spurs':
        for s in S:
            _stage(m, s*11, 0, 2, 8, 6, 'z', TEAL)
            _crate(m, -6*s, 10*s, 3)
        return [(11, 6, -5), (-11, 6, 5)] + _ground((-6, 5), (6, -5), (0, 13), (0, -13), (9, 0)), [(5, 0, 14)]
    if name == 'buoy_ring':
        for s, t in QUADS:
            _drum(m, s*8, t*8, 3, 2, TEAL)
            m.box(s*8, 3, t*8, s*8, 6, t*8, RUST)
            m.put(s*8, 7, t*8, LAMP)
        return _ends(0, 0, 10) + _pair(10, 0, 0) + _ground((13, -7), (-13, 7), (-6, -13), (6, 13)), [(15, 0, 5)]
    if name in ('davits', 'overturned'):
        for s in S:
            if name == 'davits':
                for x in (-11, 11):
                    m.box(x-1, 1, 11*s, x+1, 11, 12*s, RED)
                    m.box(x, 11, 6*s, x, 12, 12*s, IRON)
                    _jib(m, x, 6*s, 2)
            else:
                for x in (-10, 10):
                    for k in range(-5, 6):
                        w = 3 - abs(k)//2
                        m.box(x-w, 1, 10*s+k, x+w, 1+w, 10*s+k, TEAL if k%3 else OAK)
                        m.put(x, w+2, 10*s+k, RED)
        return _ground((-5, 10), (5, -10), (15, 8), (-15, -7), (0, 7), (0, -7), (8, 0)), [(-5, 0, 15)]
    if name == 'harbourmaster':
        _pontoons(m, 5, -9, 1, RED)
        _bridge(m, -9)
        for x in (6, 13):
            _drum(m, x, 9, 3, 3)
        return [(5, 4, -9), (-9, 6, 6)] + _ground((11, 2), (0, 10), (-6, 0), (7, -2), (11, 14)), _ends(-14, 0, 6)
    # 两艇抬出冰面，外侧上船；桥头间保留十九格平底回旋区。
    for s in S:
        _pontoons(m, 5, 12*s, 6, RED if s > 0 else NAVY)
        for x in (-9, 7):
            m.box(x, 5, 14*s, x, 13, 14*s, BLACK)
            m.box(x, 13, 9*s, x, 14, 14*s, RUST)
    return _ground((0, 8), (0, -8), (-11, 0), (11, 0)) + _ends(5, 9, 12) + _pair(7, 0, -6), _ends(-15, 0, 7)


_district(2, _mooring,
    hall=(('tender_berth', '拖艇小泊位'), ('net_dryer', '晾网栈'), ('capstan_bank', '绞盘列')),
    cache=(('float_repair', '浮标修补棚'),),
    skirmish=(('bollard_chase', '缆桩追逐场'), ('slip_lanes', '双滑道')),
    crossfire=(('two_tugs', '并泊拖船'), ('quay_spurs', '高位指栈')),
    hold=(('buoy_ring', '环标锚地'),),
    ambush=(('davits', '垂钩艇架'), ('overturned', '倒扣艇阵')),
    elite=(('harbourmaster', '港务长泊桥'),), vault=(('escort_basin', '护航舰队首泊池'),))


def _bearing(m, x, z, y=5):
    m.box(x-2, 1, z-3, x+2, 2, z+3, DARK)
    m.box(x-1, 3, z-2, x+1, y+2, z+2, RED)
    m.box(x-2, y-1, z-1, x+2, y+1, z+1, STONE)
    _timber(m, x-2, y, z, x+2, y, z, MAST)
    m.put(x+2, y, z, BOLT)


def _stern(m, name):
    if name == 'shaft_gallery':
        for s in S:
            for x in (-12, 12):
                _bearing(m, x, 10*s)
            m.box(-16, 6, 10*s, 17, 6, 10*s, ASH)
            _screw(m, 14, 5, 10*s, 4, -s)
        return [], _ends(-5, 0, 10)
    if name == 'gasket_rack':
        for x in (-9, -5, 7, 11):
            _wheel(m, x, 5, -10 if x < 0 else 10, 4, RUST)
        return [], [(10, 0, -10)]
    if name == 'stern_steps':
        for s in S:
            _stage(m, s*10, 0, 2, 6, 6, 'z', STONE)
            _drum(m, s*10, -5*s, 2, 2, RUST, 6)
        return [], [(10, 6, 4)]
    if name == 'tool_cage':
        for s in S:
            _stage(m, 9*s, 10, 3, 3, 3, 'z')
            _bearing(m, s*9, -11)
            _jib(m, s*9, -11, 8, 14)
        return [], _pair(9, 3, 10)
    if name == 'axle_chase':
        for s in S:
            for x in (-11, 10):
                _bearing(m, x, s*10)
            m.box(-9, 6, 10*s, 8, 6, 10*s, ASH)
            m.box(-9, 0, 10*s, 8, 0, 10*s, RUST)
        return _ground((-6, -7), (6, 7), (-7, 14), (6, -14), (8, 0), (-8, 0), (0, 6)), [(13, 0, -5)]
    if name == 'unshipped':
        for s in S:
            _screw(m, s*9, 6, 10*s, 5, s)
            _bearing(m, -s*11, 10*s, 3)
            m.box(s*9, 1, 10*s, s*9, 6, 10*s, IRON)
        return _ground((5, -11), (-5, 11), (13, 9), (-13, -9), (0, 8), (0, -8), (-10, 2)), [(-6, 0, -14)]
    if name == 'shaft_balancers':
        for s in S:
            _stage(m, s*9, 10, 3, 3, 4, 'z', STONE)
            _bearing(m, s*9, -11)
            m.box(s*9, 7, -10, s*9, 7, 6, RUST)
        return _pair(9, 4, 10) + _ground((0, -11), (-13, -6), (13, -6), (6, 0), (-6, 0)), [(-5, 0, 14)]
    if name == 'thrust_pads':
        for x, z in ((-6, 10), (6, -10), (12, 7), (-12, -7)):
            _drum(m, x, z, 3, 4, RUST)
            m.box(x-1, 5, z-1, x+1, 11, z+1, ASH)
        return _ground((-7, 0), (7, 0), (0, -8), (0, 8), (-12, 10), (12, -10), (5, 9), (-5, -9)), [(6, 0, 14)]
    if name == 'rudder_blades':
        for s in S:
            for i in range(10):
                x = s*(5+i)
                m.box(x, 1, s*(6+i//3), x, 9-i//2, s*(7+i//3), NAVY if i else RED)
            _drum(m, -9*s, s*10, 3, 3)
        return _ground((5, 11), (-5, -11), (13, 5), (-13, -5), (-6, 4), (6, -4), (0, 12)), [(14, 0, -7)]
    if name == 'split_clutch':
        _bridge(m, 7, 6, STONE)
        for s in S:
            _wheel(m, -11, 7, s*10, 6, RED)
            _bearing(m, -9, s*10)
        return _ground((-8, 0), (0, -8), (0, 8), (-5, -8), (-5, 8), (12, 0)) + _ends(7, 6, 5), _ends(14, 0, 7)
    # 三层结构。两架离合支撑、架空长轴和一副几乎顶到拱顶的外露螺旋桨。
    for s in S:
        _screw(m, -13, 8, 10*s, 7, s)
        _bearing(m, 12, 11*s, 8)
        m.box(-12, 8, 10*s, 12, 8, 10*s, ASH)
        for x in (-6, 6):
            _stage(m, x, s*12, 2, 2, 3, 'z', STONE, (s,))
    return _ground((-9, 0), (9, 0), (6, -6), (-6, 6)) + _pair(6, 3, -12) + _pair(6, 3, 12), _ends(14, 0, 5)


_district(3, _stern,
    hall=(('shaft_gallery', '长轴廊'), ('gasket_rack', '轴封吊架'), ('stern_steps', '艉舵阶')),
    cache=(('tool_cage', '轴套备件篮'),),
    skirmish=(('axle_chase', '双轴追廊'), ('unshipped', '卸桨台')),
    crossfire=(('shaft_balancers', '轴系调平间'),), hold=(('thrust_pads', '推力瓦座'),),
    ambush=(('rudder_blades', '偏转舵叶'),), elite=(('split_clutch', '分离器走桥'),),
    vault=(('counterrotation', '逆转双螺井'),))


def _floe(m, x, z, r, h):
    """冰堆从白色压雪过渡到透明的断口，再向中线歪斜。"""
    for i in range(h):
        w = r*(h-i)//h
        a = x - (1 if x > 0 else -1)*(i//4)
        m.disk(a, i+1, z, w, SNOW if i == h-1 else BLUE if i == 0 else ICE)
        if i and i%4 == 0:
            m.put(a, i, z, ICE)
        if w:
            m.put(a, i+1, z-w, LENS)


def _iceshelf(m, x, z, h, width=3):
    """一条连续冰台向两边收低，正面露出三色冰带，外沿有压雪制动条。"""
    for i in range(-h-width+1, h+width):
        y = h - max(0, abs(i)-width)
        m.box(x+i, 1, z-2, x+i, y, z+2, BLUE)
        m.box(x+i, y, z-2, x+i, y, z+2, ICE)
        m.put(x+i, y, z+2 if z > 0 else z-2, SNOW)
        if y > 2:
            m.box(x+i, 2, z-2, x+i, 2, z+2, LENS if i % 4 else WHITE)


def _tideway(m, name):
    if name == 'pressure_ridge':
        for i, (x, z) in enumerate(((-13, 12), (-6, 7), (7, -11), (13, -11))):
            _floe(m, x, z, 3, 5+i)
        _iceshelf(m, 8, 8, 3)
        return [], [(8, 3, 8)]
    if name == 'calving_window':
        for s in S:
            _iceshelf(m, 9*s, -10, 4)
            for i in range(6):
                m.box(s*(5+2*i), 8, 8, s*(6+2*i), 12, 12, ICE)
                m.box(s*(5+2*i), 5+i%3, 9, s*(5+2*i), 9, 10, LENS)
        return [], _pair(10, 0, 10)
    if name == 'auger_bank':
        for x, s in product((-11, 11), S):
            _drum(m, x, s*11, 3, 2, TEAL)
            for y in range(3, 13):
                dx, dz = ((1, 0), (0, 1), (-1, 0), (0, -1))[y%4]
                m.box(x, y, s*11, x+dx, y, s*11+dz, STONE if y%2 else OCHRE)
        return [], [(6, 0, -10)]
    if name == 'locked_core':
        _iceshelf(m, -10, -10, 5)
        for x in (7, 12):
            for z in (-12, -8, 8, 12):
                m.box(x-1, 1, z-1, x+1, 5, z+1, LENS)
                m.box(x, 1, z, x, 4, z, SNOW)
                m.put(x, 5, z, TEAL)
        return [], [(-10, 5, -10)]
    if name == 'skate_cut':
        for s in S:
            m.box(-17, 0, s*7, 17, 0, s*10, ICE)
            _floe(m, 13*s, s*9, 3, 6)
            for x in (-7, 7):
                m.box(x, 0, s*7, x+1, 0, s*10, SNOW)
        return _ground((-12, 8), (12, -8), (-6, 8), (6, -8), (-9, 1), (9, -1), (0, 13)), [(6, 0, 14)]
    if name == 'pressure_teeth':
        for s in S:
            for i in range(3):
                _floe(m, (6+4*i)*s, (12-3*i)*s, 2, 4+2*i)
            _iceshelf(m, -9*s, 10*s, 2)
        return [(-9, 2, 10), (9, 2, -10)] + _ground((-5, -7), (5, 7), (-11, -14), (11, 14), (0, -9)), [(-14, 0, 10)]
    if name == 'terrace_race':
        for s in S:
            _iceshelf(m, 10*s, 6*s, 2, 2)
            _iceshelf(m, 10*s, 12*s, 5, 3)
            _floe(m, -10*s, 9*s, 3, 6)
        return [(10, 5, 12), (-10, 5, -12), (10, 2, 6), (-10, 2, -6)] + _ground((0, -8), (0, 8), (12, 0), (-12, 0)), [(6, 0, -14)]
    if name == 'hanging_shelf':
        _bridge(m, -10, 6, ICE)
        for z in (-11, 11):
            _iceshelf(m, 10, z, 4, 2)
        return _ends(-10, 6, 4) + _ends(10, 4, 11) + _ground((0, 11), (0, -11), (-6, 0), (6, 0)), [(15, 0, 6)]
    if name == 'fast_ice':
        for s, t in QUADS:
            m.box(s*5, 0, t*5, s*13, 0, t*13, ICE)
            _floe(m, s*9, t*9, 2, 7)
            m.box(s*5, 0, t*5, s*8, 0, t*5, SNOW)
        return _ground((7, 0), (-7, 0), (0, 7), (0, -7), (13, 9), (-13, -9), (-9, 13), (9, -13)), [(-6, 0, -14)]
    if name in ('rift_fins', 'ice_caves'):
        for s in S:
            if name == 'rift_fins':
                for i in range(9):
                    m.box(s*(6+i), 1, -s*(6+i//3), s*(6+i), 5+i%3, -s*(7+i//3), ICE)
            else:
                _floe(m, -7*s, 8*s, 3, 9)
                _floe(m, -14*s, 8*s, 2, 8)
                m.box(-7*s, 6, 7*s, -14*s, 8, 9*s, LENS)
            _floe(m, s*9, s*9, 3, 5)
        return _ground((-9, 13), (9, -13), (14, 9), (-14, -9), (5, 4), (-5, -4), (0, 10)), [(-5, 0, 14)]
    if name == 'icefall':
        for s in S:
            _iceshelf(m, 10*s, -11, 5)
            _floe(m, 11*s, 12, 3, 9)
            for i in range(6):
                m.box(10*s, 7-i, 5+i, 12*s, 9-i, 5+i, GLASS if i%2 else ICE)
        return _ground((0, -9), (0, 9), (-6, 6), (6, 6), (13, 0), (-13, 0)) + _pair(10, 5, -11), _pair(6, 0, 14)
    # 两岸的阶地互相错层，顶上横架一整道蓝冰断桥，桥下是无滑动的雪岛。
    for s, t in QUADS:
        _iceshelf(m, s*10, t*12, 6 if s == t else 3, 2)
    for x in span(-16, 16):
        y = 12 - abs(x)//4
        m.box(x, y, -2, x, y+2, 2, ICE if x%6 else LENS)
        if abs(x) >= 12:
            m.box(x, y-2, -1, x, y, 1, BLUE)
    m.disk(0, 0, 0, 8, SNOW)
    return _ground((0, 9), (0, -9), (9, 0), (-9, 0)) + [(10, 6, 12), (-10, 6, -12), (-10, 3, 12), (10, 3, -12)], _pair(15, 0, 6)


_district(4, _tideway,
    hall=(('pressure_ridge', '挤压冰脊'), ('calving_window', '崩冰天窗'), ('auger_bank', '钻冰机列')),
    cache=(('locked_core', '封冻冰芯库'),),
    skirmish=(('skate_cut', '刃滑快槽'), ('pressure_teeth', '错齿浮冰')),
    crossfire=(('terrace_race', '错层回流渠'), ('hanging_shelf', '悬冰高栈')),
    hold=(('fast_ice', '固着冰岛'),), ambush=(('rift_fins', '裂隙冰鳍'), ('ice_caves', '冰蚀拱洞')),
    elite=(('icefall', '倒悬冰瀑'),), vault=(('ebb_canyon', '退潮四阶峡'),))


def _shoe(m, x, z, height):
    """固定大船用的楔形墩，一面斜上，一面留出柱后的横移缝。"""
    s = 1 if z > 0 else -1
    m.box(x-2, 1, z-2, x+2, 1, z+2, BLACK)
    for i in range(2, height+1):
        u = z+s*((height-i)//2)
        m.box(x-1, i, u-s, x+1, i, u+s, RED if i%3 else OAK)
    _timber(m, x-2, height+1, z, x+2, height+1, z, MAST)


def _partial_rib(m, x, z, s):
    for i in range(9):
        dx = i*i//12
        m.box(x+dx*s, i+1, z-1, x+(dx+1)*s, i+1, z+1, RED if i%4 else BLACK)
        m.put(x+dx*s, i+1, z, BOLT if i%3 == 0 else IRON)


def _keel(m, name):
    if name == 'underside':
        for x, s in product((-12, 0, 12), S):
            if x:
                _shoe(m, x, s*9, 9)
            _timber(m, x-4, 7, s*5, x+4, 7, s*5)
            anchor = x if not x else 16 if x > 0 else -16
            m.box(anchor, 8, s*5, anchor, 11, s*5, BLACK)
        return [], _pair(9, 0, 13)
    if name == 'spare_ribs':
        for x, s in product((-10, -5, 5, 10), S):
            _partial_rib(m, x, 9*s, 1 if x > 0 else -1)
        return [], [(-7, 0, -14)]
    if name == 'long_scarf':
        for s in S:
            _stage(m, 0, s*12, 7, 2, 6, 'x', RED)
            for z in (11, 13):
                _timber(m, -14, 7, s*z, -3, 7, s*z)
                _timber(m, 4, 7, s*z, 14, 7, s*z, MAST)
        return [], [(2, 6, 12)]
    if name == 'rib_loft':
        for s in S:
            for i in range(4):
                _timber(m, s*(7+2*i), 1, -14, s*(7+2*i), 1, -5, MAST)
            _stage(m, s*10, 10, 3, 3, 4, 'z')
            _crate(m, 11*s, 11, 2, OAK, 4)
        return [], [(-9, 4, 9)]
    if name == 'dry_fit':
        for s in S:
            _shoe(m, 10*s, 9*s, 9)
            _wheel(m, -10*s, 5, 10*s, 4, RED)
        return [], _pair(6, 0, -9)
    if name in ('knee_stock', 'wedge_bin'):
        for s in S:
            _stage(m, 10*s, -10, 3, 3, 3, 'z')
            if name == 'knee_stock':
                _partial_rib(m, s*6, 10, s)
                _partial_rib(m, s*10, 10, s)
            else:
                for x in (7, 13):
                    _shoe(m, x*s, 9, x//2)
        return [], _pair(10, 3, -10)
    if name == 'rib_weave':
        for x, z in ((-13, 6), (-7, 12), (7, 6), (13, 12)):
            for s in S:
                _partial_rib(m, x, z*s, -1 if x > 0 else 1)
        return _ground((-7, 6), (13, -6), (7, 12), (-13, -12), (-8, 0), (8, 0), (0, -12)), [(5, 0, -15)]
    if name == 'shim_rows':
        for s in S:
            for i in range(4):
                _timber(m, s*5, i+1, s*(5+2*i), s*13, i+1, s*(5+2*i), MAST)
                m.box(5*s, 1, s*(5+2*i), 5*s, i+1, s*(5+2*i), IRON)
                m.box(13*s, 1, s*(5+2*i), 13*s, i+1, s*(5+2*i), IRON)
            _shoe(m, -11*s, 10*s, 6)
        return _ground((8, 14), (-8, -14), (8, -5), (-8, 5), (0, -9), (0, 9), (13, 2)), [(-15, 0, 5)]
    if name == 'bed_rollers':
        for x, s in product((-13, -6, 6, 13), S):
            m.box(x-1, 1, 7*s, x+1, 1, 13*s, BLACK)
            _timber(m, x, 2, 7*s, x, 2, 13*s, MAST)
            m.put(x, 2, 7*s, BOLT)
        return _ends(-9, 0, 10) + _ends(9, 0, 10) + _ground((7, 0), (-7, 0), (0, 12)), [(6, 0, 15)]
    if name in ('high_stringers', 'splice_walk'):
        for s in S:
            if name == 'high_stringers':
                _stage(m, 0, 11*s, 9, 2, 6, 'x', RED)
                _shoe(m, 12*s, 6*s, 7)
            else:
                _stage(m, 8*s, 11*s, 3, 2, 4, 'z', RED)
                _stage(m, -8*s, 11*s, 3, 2, 2, 'z', STONE)
        if name == 'high_stringers':
            return _pair(6, 6, 11) + _pair(6, 6, -11) + _ground((-10, 0), (10, 0), (0, -7)), [(-7, 0, 6)]
        return [(-8, 4, -11), (8, 4, 11), (-8, 2, 11), (8, 2, -11)] + _ground((0, 13), (0, -13), (11, 0)), [(-14, 0, -8)]
    if name in ('keel_stools', 'laying_off'):
        for s, t in QUADS:
            if name == 'keel_stools':
                _shoe(m, 7*s, 7*t, 8)
            else:
                _timber(m, 6*s, 1, 11*t, 14*s, 1, 11*t, MAST)
                _timber(m, 11*s, 1, 6*t, 11*s, 1, 14*t, MAST)
                m.box(s*11, 2, t*11, s*11, 10, t*11, IRON)
        return _ground((0, 8), (-8, 0), (0, -8), (8, 0), (14, 7), (-14, -7), (7, -14), (-7, 14)), [(12, 0, -5)]
    if name in ('scarf_shadows', 'clamp_jaws'):
        for s in S:
            if name == 'scarf_shadows':
                for i in range(6):
                    _timber(m, s*(6+i//2), i+1, 5*s, s*(6+i//2), i+1, 14*s)
                    if i in (2, 4):
                        _timber(m, s*(6+i//2), i, 5*s, s*(6+i//2), i, 14*s)
                _shoe(m, -9*s, 9*s, 5)
            else:
                for t in S:
                    m.box(9*s, 1, t*7, 10*s, 7, t*8, BLACK)
                    m.box(6*s, 6, t*7, 13*s, 7, t*8, RED)
                    m.box(12*s, 1, t*10, 13*s, 4, t*12, RED)
        return _ground((11, 14), (-11, -14), (5, -10), (-5, 10), (13, 4), (-13, -4), (0, -9)), [(6, 0, -15)]
    if name == 'cant_frames':
        for s in S:
            _stage(m, 10*s, 0, 2, 7, 6, 'z', RED)
            for t in S:
                _partial_rib(m, 5*s, 10*t, s)
        return _ground((-7, 0), (7, 0), (0, -11), (0, 11), (6, -6), (-6, 6)) + _pair(10, 6, 4), _pair(14, 0, 8)
    # 合龙缝。沿两舷奔跑到横梁的缺口再落下，正中可从龙骨腹线判断东西。
    for s in S:
        _stage(m, 0, 12*s, 10, 3, 6, 'x', RED)
        for x in (-8, 8):
            m.box(x, 7, 14*s, x, 15, 14*s, IRON)
            _timber(m, x, 12, 5*s, x, 12, 14*s)
        _timber(m, -18, 7, 15*s, 18, 7, 15*s)
        for t in S:
            _shoe(m, s*14, t*6, 8)
    return _ground((-10, 0), (10, 0), (6, -6), (-6, 6)) + _pair(6, 6, -12) + _pair(6, 6, 12), _ends(0, 6, 12)


_district(5, _keel,
    hall=(('underside', '船底仰廊'), ('spare_ribs', '肋弓堆场'), ('long_scarf', '长榫校合栈'),
          ('rib_loft', '拱架放样楼'), ('dry_fit', '预装段')),
    cache=(('knee_stock', '曲肘料库'), ('wedge_bin', '垫木仓')),
    skirmish=(('rib_weave', '穿肋巷'), ('shim_rows', '叠楔阶'), ('bed_rollers', '滚木船台')),
    crossfire=(('high_stringers', '纵桁双栈'), ('splice_walk', '接榫高低台')),
    hold=(('keel_stools', '四墩托架'), ('laying_off', '放样十字尺')),
    ambush=(('scarf_shadows', '长榫背阴处'), ('clamp_jaws', '肋夹口')),
    elite=(('cant_frames', '斜肋悬廊'),), vault=(('closing_seam', '赤脊合龙缝'),))


def _sling(m, x, z, y, body=RED):
    """兜底式吊带。外露的两根索穿过玻璃棚，对准棚顶行车。"""
    m.box(x-2, y, z-3, x+2, y+2, z+3, body)
    for t in S:
        m.box(x-2, y-1, z+t*2, x+2, y-1, z+t*2, DARK)
        for s in S:
            m.box(x+s*2, y, z+t*2, x+s*2, 13, z+t*2, BLACK)
            m.put(x+s*2, y, z+t*2, OCHRE)
    m.box(x-2, 13, z-2, x+2, 13, z+2, OCHRE)


def _traveller(m, name):
    if name == 'trolley_shed':
        for x in (-9, 9):
            _truss(m, x, 9, 16)
            _jib(m, x, -8, 3, 10)
            _drum(m, x, 10, 3, 3, RED)
        return [], _pair(12, 0, -13)
    if name == 'lift_cabin':
        for s in S:
            _stage(m, -9, s*10, 3, 3, 5, 'z', OCHRE)
            m.box(-12, 6, s*7, -12, 9, s*13, GLASS)
            m.box(-12, 10, s*7, -6, 10, s*13, ASH)
            _sling(m, 9, s*10, 5, STONE)
        return [], [(-9, 5, -10)]
    if name == 'wire_spools':
        for s in S:
            for x in (-11, 11):
                _drum(m, x, 10*s, 4, 5, OCHRE)
                m.box(x, 6, 10*s, x, 11, 10*s, BLACK)
            m.box(-11, 11, 10*s, 11, 11, 10*s, RED)
        return [], [(-5, 0, -11)]
    if name == 'hatch_cradles':
        for x, s in product((-11, 7), S):
            _crate(m, x, s*6, 3, RUST)
            _crate(m, x+2, s*10, 2, WHITE)
            _sling(m, x, s*10, 6)
        return [], _ends(13, 0, 10)
    if name in ('weight_race', 'hook_run'):
        for s in S:
            _truss(m, s*9, 9, 16)
            for i in (-12, -6, 6, 12):
                if name == 'weight_race' and i*s > 0:
                    _drum(m, 9*s, i, 2, 4, RUST)
                else:
                    _jib(m, 9*s, i, 2 if abs(i) == 6 else 4, 10)
        return _ground((5, 9), (-5, -9), (13, -6), (-13, 6), (0, 12), (0, -12), (10, 0)), [(15, 0, 10)]
    if name == 'overhead_cranes':
        for x in (-9, 9):
            _bridge(m, x, 7, OCHRE)
            for z in (-11, 11):
                m.box(x, 9, z, x, 13, z, BLACK)
        return _ends(-9, 7, 5) + _ends(9, 7, 5) + _ground((0, 10), (0, -10), (-7, 0), (7, 0)), [(5, 0, -6)]
    if name == 'load_test':
        _sling(m, 9, 0, 8, ASH)
        for s in S:
            _stage(m, -10, 10*s, 3, 3, 5, 'z', STONE)
            _stage(m, 9, 10*s, 4, 2, 3, 'z', RUST)
        return _ends(-10, 5, 10) + _ends(9, 3, 10) + _ground((6, 0), (-6, 0), (0, 11)), _ends(15, 0, 7)
    if name == 'lift_pit':
        for s, t in QUADS:
            _sling(m, s*9, t*9, 3 if s == t else 6, WHITE)
            m.edge(s*6, 0, t*5, s*12, 0, t*13, OCHRE)
        return _ground((-7, 0), (7, 0), (0, -8), (0, 8), (13, 8), (-13, -8), (-5, 9), (5, -9)), [(15, 0, -7)]
    if name == 'erection_pads':
        for s in S:
            for x in (-12, -6, 6, 12):
                m.box(x-1, 1, 8*s, x+1, 10, 9*s, ASH)
                m.box(x-1, 4, 8*s, x+1, 5, 9*s, OCHRE)
            m.box(-14, 11, s*8, 14, 12, s*9, RED)
        return _ground((-8, 0), (8, 0), (0, 10), (0, -10), (9, 13), (-9, -13), (9, -5), (-9, 5)), [(-5, 0, 14)]
    if name in ('underslung', 'lift_screens'):
        for s in S:
            if name == 'underslung':
                _sling(m, 9*s, 11*s, 2)
                _sling(m, 9*s, -7*s, 4, ASH)
            else:
                m.box(5*s, 1, 8*s, 13*s, 6, 9*s, STONE)
                m.box(6*s, 3, 8*s, 12*s, 4, 9*s, GLASS)
                _jib(m, 9*s, -8*s, 1)
        return _ground((-6, -16), (6, 16), (14, -7), (-14, 7), (6, 5), (-6, -5), (0, -12)), [(-5, 0, 14)]
    if name == 'sloped_carriage':
        for s in S:
            _stage(m, s*10, 11*s, 4, 2, 6, 'z', OCHRE)
            _jib(m, s*9, -9*s, 2)
            for i in range(14):
                m.box(9*s, 7+i//3, s*(7-i), 10*s, 8+i//3, s*(7-i), RED)
            m.box(9*s, 8, s*6, 9*s, 14, s*6, BLACK)
            m.box(9*s, 11, -s*6, 9*s, 14, -s*6, BLACK)
        return _ground((-7, 0), (7, 0), (-13, 8), (13, -8), (0, 10), (0, -10)) + [(-10, 6, -11), (10, 6, 11)], _ends(5, 0, 13)
    # 双龙门合吊一条 35 格的整段艏梁。沿两根梯梁登上对开的操作台。
    for s in S:
        _stage(m, 12*s, 0, 3, 8, 6, 'z', OCHRE)
        for t in S:
            m.box(s*9, 8, t*3, s*9, 14, t*3, BLACK)
            m.box(s*9, 7, t*3, s*9, 8, t*6, RUST)
            _jib(m, 9*s, 12*t, 3)
        _timber(m, -17, 9, s*2, 17, 9, s*2)
        m.box(-17, 10, s*3, 17, 10, s*3, RED)
    m.box(-17, 8, -1, 17, 10, 1, IRON)
    for x in (-10, -8, 8, 10):
        m.box(x, 7, -3, x, 7, 3, DARK)
    return _ground((0, 9), (0, -9), (6, -6), (-6, 6)) + _pair(12, 6, -5) + _pair(12, 6, 5), _pair(14, 6, 7)


_district(6, _traveller,
    hall=(('trolley_shed', '行车雨棚'), ('lift_cabin', '吊机司机室'), ('wire_spools', '钢缆盘库')),
    cache=(('hatch_cradles', '吊货筐架'),),
    skirmish=(('weight_race', '配重快道'), ('hook_run', '错钩廊')),
    crossfire=(('overhead_cranes', '两线高车'), ('load_test', '试重双台')),
    hold=(('lift_pit', '四吊位'), ('erection_pads', '立架基座')),
    ambush=(('underslung', '吊篮阴影'), ('lift_screens', '挡风屏背面')),
    elite=(('sloped_carriage', '斜梁行车'),), vault=(('tandem_lift', '双龙门抬艏场'),))


def _lathe(m, x, z, turned=False):
    m.box(x-4, 1, z-1, x+4, 1, z+1, OAK)
    for s in S:
        m.box(x+s*3, 2, z-1, x+s*4, 4, z+1, DARK)
        m.put(x+s*3, 4, z, OCHRE)
    _timber(m, x-3, 3, z, x+3, 3, z, MAST)
    if turned:
        m.box(x-1, 2, z-1, x+1, 4, z+1, PINE)


def _canvas(m, x, z, width, bottom):
    """悬在木杆上的三角风帆，鼓起的帆肚落在侧线。"""
    _timber(m, x-width, 11, z, x+width, 11, z, MAST)
    for s in S:
        _timber(m, x+s*width, 1, z, x+s*width, 11, z, MAST)
    last = 0
    for i in range(11-bottom):
        w = max(0, width-1-(width*i)//(11-bottom))
        bulge = min(i, 10-bottom-i)//2
        m.box(x-w, 10-i, z+last, x+w, 10-i, z+bulge, WHITE if i%4 else RUST)
        last = bulge
        m.put(x+w, 10-i, z+bulge, PINE)


def _loft(m, name):
    if name == 'watch_bunks':
        for x, s in product((-12, -6, 6, 12), S):
            m.box(x-1, 1, s*12, x+1, 5, s*13, OAK)
            for y in (1, 4):
                m.box(x-1, y, s*7, x+1, y, s*12, DECK)
                m.box(x-1, y+1, s*9, x+1, y+1, s*12, NAVY)
                m.put(x, y+1, s*8, WHITE)
        return [], [(9, 0, 10)]
    if name == 'sailmakers':
        for s in S:
            _canvas(m, 10*s, -11, 5, 2)
            _lathe(m, 10*s, 9)
        return [], [(-12, 0, -7)]
    if name == 'mess_tables':
        for s in S:
            for x in (-10, 10):
                m.box(x-4, 2, 10*s-1, x+4, 2, 10*s+1, PINE)
                for t in S:
                    m.box(x+3*t, 1, 10*s, x+3*t, 2, 10*s, DECK)
                    m.box(x-3, 1, 10*s+3*t, x+3, 1, 10*s+3*t, OAK)
        return [], [(6, 0, -14)]
    if name == 'pattern_racks':
        for s in S:
            for x in (6, 11, 15):
                _timber(m, x*s, 1, -12, x*s, 7, -12, MAST)
                for y in (2, 5):
                    m.box(x*s, y, -12, x*s, y, -6, OAK)
            _crate(m, 9*s, 10, 3, PINE)
        return [], _pair(12, 0, 10)
    if name == 'turning_shop':
        for s in S:
            _lathe(m, 10*s, s*7, True)
            _lathe(m, -10*s, s*12)
        return _ground((-11, 7), (11, -7), (-8, -12), (8, 12), (0, -8), (0, 8), (-8, 0)), [(15, 0, 10)]
    if name == 'saw_pit':
        for s in S:
            _wheel(m, s*10, 5, 10*s, 4, STONE)
            _stage(m, -s*9, s*10, 4, 2, 2, 'z', DECK)
            for x in (6, 14):
                _timber(m, x*s, 1, 6*s, x*s, 1, 14*s, MAST)
        return _ground((-6, -4), (6, 4), (-14, 6), (14, -6), (0, 9), (0, -9)) + [(9, 2, -10), (-9, 2, 10)], [(-5, 0, 15)]
    if name == 'mould_loft':
        _bridge(m, -9, 6, PINE)
        for s in S:
            _stage(m, 9, s*10, 3, 3, 4, 'z', PINE)
            _canvas(m, 11, 14*s, 4, 3)
        return _ends(9, 4, 10) + _ends(-9, 6, 5) + _ground((0, 12), (0, -12), (7, 0)), [(-5, 0, -6)]
    if name == 'stove_banks':
        for s, t in QUADS:
            x, z = 8*s, 9*t
            m.box(x-2, 1, z-2, x+2, 4, z+2, IRON)
            m.box(x-1, 2, z-2*t, x+1, 3, z-2*t, BLACK)
            m.put(x, 2, z-2*t, LAMP)
            m.box(x-1, 5, z-1, x+1, 12, z+1, ASH)
        return _ground((-8, 0), (0, 8), (8, 0), (0, -8), (-13, -10), (13, 10), (7, 14)), [(14, 0, -6)]
    if name == 'drying_sails':
        for s in S:
            _canvas(m, 10*s, 7*s, 6, 1)
            _canvas(m, -10*s, 12*s, 5, 2)
        return _ground((10, 12), (-10, -12), (9, -7), (-9, 7), (6, 3), (-6, -3), (0, 10)), [(5, 0, -15)]
    if name == 'foremans_bench':
        for s in S:
            _lathe(m, 10*s, 7, True)
            _stage(m, 10*s, -11, 4, 3, 5, 'z', PINE)
            _timber(m, s*14, 6, -13, s*14, 12, -13)
        _canvas(m, 0, 14, 9, 6)
        return _ground((0, 10), (0, -10), (-9, 0), (9, 0), (-11, 12), (11, 12)) + _pair(10, 5, -11), _pair(6, 0, 11)
    # 贯通上层的长工作台，两端下至放样场。曲木上方悬一张张开的整帆。
    for s in S:
        _stage(m, 0, s*12, 9, 2, 6, 'x', PINE)
        for t in S:
            _partial_rib(m, s*10, t*6, s)
            _timber(m, s*15, 8, t*6, s*15, 11, t*6, MAST)
    _canvas(m, 0, -5, 15, 7)
    _canvas(m, 0, 5, 15, 7)
    return _ground((0, -8), (0, 8), (9, 0), (-9, 0)) + _pair(5, 6, -12) + _pair(5, 6, 12), _pair(12, 0, -9)


_district(7, _loft,
    hall=(('watch_bunks', '轮值铺舱'), ('sailmakers', '帆匠间'), ('mess_tables', '长桌膳厅')),
    cache=(('pattern_racks', '木样架'),),
    skirmish=(('turning_shop', '车木间'), ('saw_pit', '剖板锯槽')),
    crossfire=(('mould_loft', '高架样板房'),), hold=(('stove_banks', '四座蒸木炉'),),
    ambush=(('drying_sails', '晾帆夹巷'),), elite=(('foremans_bench', '工长转台'),),
    vault=(('master_sail', '张帆大工场'),))


def _anchor(m, x, z, base):
    """正面朝 X 的整只海锚，锚冠、外翻的爪尖和吊环分层露出。"""
    m.box(x, base, z, x+1, base+8, z, BLACK)
    m.box(x-1, base+6, z-4, x+1, base+6, z+4, OCHRE)
    for s in S:
        m.box(x, base+8, z+s, x, base+10, z+s, DARK)
        for i in range(6):
            y = base + i*i//8
            m.box(x, y, z+i*s, x+1, y+1, z+i*s, DARK)
        m.box(x, base+3, z+4*s, x+1, base+4, z+5*s, STONE)
    m.put(x, base+10, z, DARK)
    m.put(x+1, base+6, z, BOLT)


def _cutwater(m, x, z, s, h):
    """前端狭窄的叠层破冰刃，从尾部的实心踏面登顶。"""
    for i in range(10):
        w = 2 if i < 6 else 1 if i < 9 else 0
        y = min(i+1, h)
        m.box(x+s*i, 1, z-w, x+s*i, y, z+w, NAVY)
        m.box(x+s*i, y, z-w, x+s*i, y, z+w, WHITE if w else RED)


def _fair_bow(m):
    """只在最前一舱收艏。每前进一格收两格，斜面两层相接，舱门仍有完整门套。"""
    for x in range(12, 21):
        w = 44 - 2*x
        for s in S:
            for i in range(w+1, 21):
                for y in range(-3, 21):
                    m.blocks.pop((x, y, s*i), None)
            for i in (w-1, w):
                if x == 20 and i == 3:
                    continue
                z = s*i
                top, _ = _foredeck('knife', x, z)
                m.box(x, -1, z, x, 2, z, BLACK)
                m.box(x, 3, z, x, top, z, TEAL)
                m.put(x, 3, z, IRON)
                m.put(x, 4, z, RED)
                m.put(x, 9, z, WHITE)
                if i == w-1 and x % 2 == 0:
                    m.box(x, 6, z, x, 7, z, GLASS)
                m.put(x, top, z, WHITE)
    # 竖向刃带在闸楣上方合拢，屋脊的红线一直伸到最前端。
    for y in range(7, 21):
        reach = min(3, 1+(y-7)//5)
        m.box(20, y, -reach, 20, y, reach, WHITE if y%4 else BLACK)
        m.put(20, y, 0, RED)
    m.put(20, 19, 0, LAMP)


def _prow(m, name):
    if name == 'hawse_pipes':
        for s in S:
            _anchor(m, 11, 10*s, 2)
            _wheel(m, -12, 6, 10*s, 5, NAVY)
            m.box(-11, 10, 10*s, 11, 10, 10*s, DARK)
        return [], _ends(-7, 0, 11)
    if name == 'breakers':
        for s in S:
            _cutwater(m, 5, s*9, 1, 5)
            _floe(m, -10, s*8, 4, 8)
        return [], [(9, 5, 9)]
    if name == 'spray_deck':
        _bridge(m, 9, 7, WHITE)
        for z in (-12, 12):
            _drum(m, -10, z, 3, 4, NAVY)
        return [], [(9, 7, 6)]
    if name == 'chain_locker':
        for s in S:
            _stage(m, s*10, -10, 3, 3, 3, 'z', STONE)
            for x in (6, 11):
                _wheel(m, x*s, 5, 10, 4, DARK)
        return [], _pair(10, 3, -10)
    if name == 'blade_rows':
        for s in S:
            for z in (-10, 10):
                _cutwater(m, 5*s, z, s, 3)
        return _ground((0, -9), (0, 9), (10, 5), (-10, -5), (9, -14), (-9, 14), (8, 0)), [(14, 0, 7)]
    if name == 'bow_spray':
        for s in S:
            for i in (6, 10, 14):
                _floe(m, s*i, s*(17-i//2), 2, 4+(i-6)//2)
            _cutwater(m, -14*s, 10*s, s, 4)
        return _ground((8, 6), (-8, -6), (0, 10), (0, -10), (-12, 5), (12, -5), (7, 0)), [(13, 0, -14)]
    if name == 'foresheets':
        for s in S:
            _stage(m, 10*s, 10, 3, 3, 5, 'z', WHITE)
            _anchor(m, 11*s, -10, 2)
            m.box(11*s, 12, -10, 11*s, 16, -10, DARK)
            _timber(m, s*13, 6, 10, s*13, 14, 10)
        return _pair(10, 5, 10) + _ground((-6, -10), (6, -10), (-12, 0), (12, 0), (0, 9)), [(-5, 0, 14)]
    if name == 'wing_decks':
        _bridge(m, -10, 6, NAVY)
        for s in S:
            _cutwater(m, 5, s*10, 1, 4)
        return _ends(-10, 6, 4) + _ends(10, 4, 10) + _ground((0, 9), (0, -9), (8, 0)), [(6, 0, 14)]
    if name == 'windlass':
        for s in S:
            _drum(m, 9*s, 10, 4, 4, RED)
            _anchor(m, 9*s, -11, 1)
            m.box(9*s, 9, -11, 9*s, 10, 10, DARK)
            m.box(9*s, 5, 10, 9*s, 9, 10, DARK)
        return _ground((6, 0), (-6, 0), (0, -10), (0, 10), (-14, -9), (15, 9), (-6, -7)), [(5, 0, 14)]
    if name == 'plough':
        for s in S:
            for i in range(10):
                x, z = 5+i, s*(13-i//2)
                m.box(x, 1, z, x, 3+i//3, z+s, NAVY)
                m.box(x, 4+i//3, z, x, 4+i//3, z+s, WHITE)
            _floe(m, -10, 10*s, 4, 9)
        return _ground((11, 14), (11, -14), (-5, -6), (-5, 6), (9, 5), (9, -5), (0, 12)), [(-15, 0, 6)]
    if name == 'anchors_aweigh':
        for s in S:
            _anchor(m, -11, 10*s, 2)
            _stage(m, 10, 10*s, 3, 3, 5, 'z', WHITE)
            _timber(m, -11, 13, s*10, 14, 13, s*10)
            m.box(13, 6, 10*s, 13, 13, 10*s, IRON)
        return _ground((-9, 0), (9, 0), (-6, 8), (-6, -8), (0, 10), (0, -10)) + _ends(10, 5, 10), _ends(-14, 0, 6)

    # 艏尖。正对入口可见自上而下展开的 V 形破冰刃，双层挑台俯视内侧雪浪。
    for x in range(-18, 21):
        w = (20-x)//3
        y = 8 + max(0, x+2)//5
        m.box(x, y, -1, x, y+1, 1, IRON)
        for s in S:
            for i in range(w+1):
                h = y + i//3
                m.put(x, h+1, s*i, NAVY if i < w else WHITE)
                if x%5 == 0:
                    m.box(x, h, s*i, x, h+1, s*i, RED)
            m.box(x, y+w//3+1, w*s, x, y+w//3+2, w*s, WHITE)
    for s in S:
        _stage(m, -7, 12*s, 4, 2, 5, 'x', NAVY, (-1,))
        _cutwater(m, 4, s*11, 1, 4)
        _floe(m, 13, s*6, 2, 7)
        _timber(m, -8, 6, s*14, -8, 13, s*14)
    _fair_bow(m)
    return _ground((9, 0), (-9, 0), (-5, 7), (-5, -7)) + _ends(-7, 5, 11) + _ends(9, 4, 11), _ends(-13, 0, 6)


_district(8, _prow,
    hall=(('hawse_pipes', '锚链孔廊'), ('breakers', '分浪刃'), ('spray_deck', '飞沫甲板')),
    cache=(('chain_locker', '锚链舱'),),
    skirmish=(('blade_rows', '四刃破冰阵'), ('bow_spray', '碎浪斜坡')),
    crossfire=(('foresheets', '前帆索台'), ('wing_decks', '双翼高舷')),
    hold=(('windlass', '锚机泊台'),), ambush=(('plough', '犁冰角'),),
    elite=(('anchors_aweigh', '起锚高架'),), vault=(('stem_knife', '舰艏破冰刀'),))


def tie(m, rise, variant):
    """沿七个坡段续接船底、护舷、甲板和上部纵桁。中心保留公共封闭舱道。"""
    levels = [(i*rise+3)//6 for i in range(7)]
    previous = None
    for i, y in enumerate(levels):
        z = i-3
        end = abs(z) == 3
        step = i > 0 and levels[i-1] < y
        # 宽桥中间加一根横枕；轻桥让出中跨，反向布置两片腹杆。
        rib = end or (not variant and z == 0)
        m.box(-2, y-2, z, 2, y-2, z, RED)
        m.box(-1, y-2, z, 1, y-2, z, IRON)
        m.put(0, y-3, z, IRON)

        # 坡面每升一格，低端的舱顶多咬一层。玻璃天窗仍能把光送入舱内。
        if z < 3 and levels[i+1] > y:
            for x in span(-4, 4):
                if (x, y+7, z) not in m.blocks:
                    mat = m.blocks[x, y+6, z][0]
                    m.put(x, y+7, z, LENS if mat == LENS else TEAL)

        # 红心梁骑在原拱顶上，两侧留明缝。借横枕的位置把梁脚分向两边。
        m.box(-1, y+10, z, 1, y+11, z, IRON)
        m.put(0, y+11, z, RED)
        m.put(0, y+12, z, IRON)
        m.put(0, y+13, z, BEAM, axis='z')
        if rib:
            m.box(-2, y+9, z, 2, y+9, z, DARK)
            m.put(0, y+9, z, LAMP)
        k = abs(z) if variant else 3-abs(z)
        joint = y+2+(5*k+1)//3
        for s in S:
            if rib:
                m.box(2*s, y+7, z, 2*s, y+10, z, DARK)
                m.box(4*s, y-1, z, 12*s, y-1, z, DARK)
                m.box(4*s, y+7, z, 12*s, y+7, z, TEAL)
                m.box(4*s, y+8, z, 11*s, y+8, z, MAST, axis='x')
                m.box(8*s, y+8, z, 8*s, y+10, z, DARK)
                m.put(8*s, y+10, z, BOLT)
            m.put(2*s, y+11, z, TEAL)
            m.put(8*s, y+11, z, DECK)
            if not rib:
                m.put(8*s, y+10, z, TEAL)

            # 护舷上下各用双层翼缘，跨过每一级落差。上层包木栈，内侧留吊装孔。
            x = 12*s
            # 腹杆从前一节的实际标高接到本节，坡向与杆向相同时也不留对角缝。
            if previous is not None:
                m.box(x, previous, z, x, joint, z, DARK)
            m.put(x, joint, z, PAINT)
            m.box(x, y-1, z, x, y+1, z, BLACK)
            m.put(x, y+2, z, IRON)
            m.put(x, y+7, z, TEAL)
            m.put(x, y+8, z, WHITE)
            m.box(10*s, y+8, z, 11*s, y+8, z, DECK)
            if not variant:
                m.box(5*s, y+7, z, 6*s, y+7, z, DECK)
                m.put(7*s, y+7, z, DARK)
                m.put(9*s, y+8, z, DECK)
            if end:
                m.put(x, y+3, z, PAINT)
                m.put(x, y+6, z, BOLT)
            # 外挑一道连续护缘，和端面转角搭接，短舱之间仍能看见腹杆下的空隙。
            m.put(13*s, y+7, z, WHITE if step else BOLT if rib else TEAL)
            m.put(13*s, y+8, z, WHITE)
            m.put(13*s, y+1, z, IRON if step else BLACK)
            m.put(13*s, y+2, z, IRON)
        previous = joint


def build(m: Model, name):
    zone, draw = _DRAW[name]
    _shell(m, zone, silhouette(name))
    spawns, loot = draw(m, name)
    return {'spawns': spawns, 'loot': loot}
