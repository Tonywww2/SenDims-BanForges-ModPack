"""Install empty, recoverable equipment as the last step of the offline refit.
Relic coordinates are relative to the walking deck, other templates use local XYZ.
Original equipment is outside this list and keeps its original placement and data.
"""
import json
from collections import defaultdict
from blocks import DATA, C, S, I, L, n, save, state

# Main quest chapters, independent of relic loot tiers.
CHAPTER = {
    'bonsaitrees3:bonsaipot': 1,
    'sakura:stone_mortar': 1,
    'sakura:fermenter': 1,
    'sakura:chopping_board': 1,
    'ad_astra:coal_generator': 2,
    'ad_astra:compressor': 2,
    'ad_astra:etrionic_blast_furnace': 2,
    'ad_astra:fuel_refinery': 2,
    'ad_astra:oxygen_loader': 2,
    'ae2:charger': 2,
    'integrateddynamics:squeezer': 2,
    'integrateddynamics:drying_basin': 2,
    'productivebees:centrifuge': 2,
    'ad_astra:water_pump': 3,
    'thermal:machine_pulverizer': 3,
    'thermal:machine_furnace': 3,
    'thermal:machine_bottler': 3,
    'ae2:inscriber': 4,
    'thermal:machine_chiller': 4,
    'thermal:machine_press': 4,
    'dustandash:milling_machine': 5,
    'nuclearcraft:manufactory': 6,
    'nuclearcraft:alloy_smelter': 6,
    'enderio:sag_mill': 6,
    'enderio:alloy_smelter': 6,
}

# On asteroids the first entry is preferred in damaged bases.
SITES = {
    'relics/mill': (3, [
        ('bonsaitrees3:bonsaipot', (5, 7, -12), 'south'),  # 工具房上层的育苗架
    ]),
    'relics/ecology': (3, [
        ('bonsaitrees3:bonsaipot', (3, 1, 13), 'north'),  # 试种露台末端
        ('sakura:fermenter', (-5, -4, 5), 'north'),  # 井下样本架旁
    ]),
    'relics/assay': (3, [
        ('sakura:stone_mortar', (-3, -4, 4), 'east'),  # 下望井旁的侧台
    ]),
    'relics/moon_port': (3, [
        ('sakura:chopping_board', (-14, 2, 78), 'north'),  # 到达厅侧面的配餐窗口
        ('sakura:fermenter', (-105, 9, -22), 'east'),  # 机库夹层的航食周转车旁
    ]),
    'relics/habitat': (3, [
        ('sakura:stone_mortar', (-7, 2, 25), 'south'),  # 食堂后厨粮袋旁
        ('sakura:fermenter', (12, 1, 25), 'south'),  # 冷藏壁龛
        ('bonsaitrees3:bonsaipot', (49, 8, -11), 'east'),  # 二层连廊靠室内花园的一端
    ]),
    'relics/field_lab': (3, [
        ('sakura:stone_mortar', (44, 1, -35), 'west'),  # 采样台背面的岩粉制备位
    ]),
    'relics/farm': (3, [
        ('bonsaitrees3:bonsaipot', (-43, 1, -17), 'north'),  # 第一座温室入口
        ('sakura:stone_mortar', (6, 1, -32), 'west'),  # 分拣线侧面的种壳筐旁
        ('bonsaitrees3:bonsaipot', (-2, 9, -10), 'south'),  # 跨罐桥尽头的留种架
    ]),
    'relics/kiln': (4, [
        ('ad_astra:etrionic_blast_furnace', (-8, 1, 0), 'south'),  # 卸料面背后的炉前位
        ('ad_astra:coal_generator', (-10, 8, 9), 'north'),  # 拱肋上方的独立检修台
    ]),
    'relics/brine': (5, [
        ('ad_astra:water_pump', (8, 1, 13), 'north'),  # 储罐背面脱开的回水口
        ('thermal:machine_bottler', (11, 9, -12), 'south'),  # 上层冰样交接台
    ]),
    'relics/mars_port': (5, [
        ('thermal:machine_pulverizer', (-48, 1, -18), 'east'),  # 列车卸样侧
        ('ad_astra:compressor', (60, 16, 26), 'north'),  # 门机检修间
        ('ad_astra:fuel_refinery', (-69, 1, -15), 'south'),  # 机库地面加注位
        ('ad_astra:oxygen_loader', (38, 17, 13), 'west'),  # 通往塔台的值班舱
    ]),
    'relics/polar': (5, [
        ('thermal:machine_pulverizer', (50, 1, -28), 'east'),  # 车库履带旁的岩样台
        ('thermal:machine_bottler', (-6, 8, -10), 'south'),  # 二层冷样吊架后
        ('ad_astra:oxygen_loader', (38, 1, 16), 'north'),  # 宿舍入口的气闸旁
    ]),
    'relics/menril': (6, [
        ('integrateddynamics:drying_basin', (10, 1, 64), 'west'),  # 临水侧埠的修书棚
    ]),
    'relics/data': (6, [
        ('ae2:charger', (14, 1, -24), 'west'),  # 机房外的拆柜工具台
        ('ad_astra:compressor', (-8, 7, -10), 'east'),  # 桥架回程侧的维修壁龛
    ]),
    'relics/mist': (6, [
        ('ad_astra:water_pump', (6, 1, 1), 'west'),  # 塔脚回水槽
        ('thermal:machine_bottler', (17, 9, 1), 'east'),  # 上层格栅桥尽头
    ]),
    'relics/mirror': (6, [
        ('thermal:machine_press', (5, 1, 3), 'south'),  # 镜板维修位
        ('ae2:charger', (-8, 13, -1), 'east'),  # 高处校准台侧面
    ]),
    'world_tree/old_reed_landing': (6, [
        ('integrateddynamics:drying_basin', (12, 8, 4), 'west'),  # 靠岸端的晾苇架
    ]),
    'world_tree/resin_collection_station': (6, [
        ('integrateddynamics:squeezer', (4, 3, 8), 'east'),  # 树干侧的压榨台
        ('integrateddynamics:drying_basin', (10, 3, 7), 'west'),  # 外侧晾架
    ]),
    'world_tree/submerged_sampling_capsule': (6, [
        ('thermal:machine_bottler', (5, 3, 12), 'north'),  # 干舱的样品架边
    ]),
    'world_tree_dungeons/hollow_heart_corridors': (6, [
        ('ad_astra:compressor', (13, 8, 17), 'north'),  # 核心外侧的修缮凹间
    ]),
    'world_tree_dungeons/sunken_root_observatory': (6, [
        ('ae2:charger', (2, 8, 4), 'south'),  # 核心室入口内的仪器柜
        ('thermal:machine_bottler', (13, 8, 17), 'north'),  # 回程侧样品台
    ]),
    'world_tree_dungeons/canopy_village': (6, [
        ('sakura:fermenter', (3, 2, 14), 'east'),  # 村心外侧公共工坊
    ]),
    'illager_corsair': (6, [
        ('thermal:machine_furnace', (23, 2, 9), 'north', '0'),  # 主货舱的铆钉加热台
    ]),
    'illager_galley': (6, [
        ('sakura:fermenter', (3, 2, 16), 'north', '1'),  # 艉部配给舱
    ]),
    'relics/fallout': (7, [
        ('thermal:machine_chiller', (28, -6, -2), 'east'),  # 黄罐下方的保存舱
        ('dustandash:milling_machine', (29, 1, -23), 'east'),  # 岩样室后工作台
        ('ad_astra:oxygen_loader', (-9, 1, 4), 'east'),  # 人员返回的气闸边
    ]),
    'relics/echo': (8, [
        ('ae2:charger', (-11, 1, 1), 'east'),  # 低梁旁的校零台
        ('ae2:inscriber', (14, 7, -4), 'south'),  # 对面悬镜下的记录位
    ]),
    'relics/winch': (9, [
        ('enderio:sag_mill', (11, 1, 4), 'south'),  # 锚座后方的取样线
        ('nuclearcraft:manufactory', (9, 15, 2), 'west'),  # 上层桁架内侧的维修台
    ]),
    'asteroid_belt/habitation_base': (9, [
        ('ad_astra:oxygen_loader', (8, 3, 4), 'east', 'core'),  # 主舱返回气闸的一侧
        ('thermal:machine_chiller', (14, 3, 8), 'west', 'mess'),  # 食堂备餐间
    ]),
    'asteroid_belt/mining_base': (9, [
        ('enderio:sag_mill', (13, 3, 7), 'south', 'drill'),  # 钻探舱的原矿旁
        ('nuclearcraft:manufactory', (13, 3, 7), 'south', 'workshop'),  # 维修舱远离旧线缆的一端
    ]),
    'asteroid_belt/research_base': (9, [
        ('ae2:inscriber', (13, 3, 3), 'east', 'lab'),  # 实验舱样品台
        ('enderio:alloy_smelter', (20, 3, 17), 'north', 'core'),  # 主舱材料分析角
    ]),
    'relics/hive': (10, [
        ('productivebees:centrifuge', (-11, 1, -12), 'south'),  # 下层蜂巢分拣位
        ('thermal:machine_bottler', (11, 7, 3), 'north'),  # 上层留样间
    ]),
    'relics/ring_port': (11, [
        ('ad_astra:oxygen_loader', (4, 1, -3), 'west'),  # 底层值班舱
        ('ad_astra:fuel_refinery', (-17, 12, 5), 'south'),  # 低位泊位的补给端
        ('dustandash:milling_machine', (-50, 34, -9), 'south'),  # 四层一侧维修间
        ('thermal:machine_press', (50, 34, -9), 'south'),  # 对面装卸台
        ('nuclearcraft:manufactory', (4, 56, -5), 'west'),  # 上层外梯旁的检修间
    ]),
    'relics/reactor': (11, [
        ('ad_astra:water_pump', (-18, 12, -3), 'south'),  # 排空的冷却回路
        ('thermal:machine_chiller', (-43, 34, -6), 'east'),  # 冰库
        ('nuclearcraft:manufactory', (-36, 63, 3), 'north'),  # 涡轮检修台
        ('nuclearcraft:alloy_smelter', (44, 63, 6), 'north'),  # 上层维修间
        ('thermal:machine_press', (10, 67, 40), 'west'),  # 散热翼根部
    ]),
    'relics/ring_habitat': (11, [
        ('ad_astra:oxygen_loader', (-5, 1, -4), 'south'),  # 下层换乘气闸
        ('thermal:machine_bottler', (-34, 38, -9), 'south'),  # 食堂饮水台
        ('thermal:machine_chiller', (-53, 37, -9), 'west'),  # 食堂背面的冷藏间
        ('bonsaitrees3:bonsaipot', (50, 38, -3), 'south'),  # 种植舱端部
    ]),
    'relics/parallax': (11, [
        ('ae2:inscriber', (-4, 1, 16), 'east'),  # 近端基准台
        ('dustandash:milling_machine', (4, 1, -16), 'west'),  # 远端镜架背面的维修台
    ]),
}

COUNTERS = {
    ('relics/mill', (5, 7, -12)): 'spruce_planks',
    ('relics/habitat', (49, 8, -11)): 'birch_planks',
}
FRONTS = {'east': (1, 0), 'west': (-1, 0), 'north': (0, -1), 'south': (0, 1)}
FIXED = {'sakura:stone_mortar', 'bonsaitrees3:bonsaipot',
         'productivebees:centrifuge', 'integrateddynamics:drying_basin'}


def targets(site, xyz, part=None):
    """Return each mutually exclusive variant once, in template-local coordinates."""
    folder, _, key = site.partition('/')
    if folder == 'relics':
        spec = json.loads((DATA/f'worldgen/structure/{site}.json').read_text(encoding='utf8'))
        path, = spec['templates']
        offset = (0, 0, 0)
        if spec.get('wings'):
            x, _, z = xyz
            u, v = (x+20)//40+4, (z+20)//40+4
            if (u, v) != (4, 4):
                path += f'_parts/{u}_{v}'
                offset = next(w['offset'] for w in spec['wings'] if w['id'] == path)
        local = tuple(a+b-c for a,b,c in zip(xyz, spec['deck'], offset))
        yield path.split(':')[1], local
    elif folder == 'asteroid_belt':
        family = key.removesuffix('_base')
        wing = part if part == 'core' else 'ii/'+part
        for suffix in ['', '_ruined0', '_ruined1'] + (['_ruined2'] if part == 'core' else []):
            yield f'{folder}/{family}/{wing}{suffix}', xyz
    elif folder == 'world_tree':
        for variant in ('intact', 'overgrown', 'ruined'):
            yield f'{site}/ii/{variant}', xyz
    elif folder == 'world_tree_dungeons':
        for variant in ('core_0', 'core_1'):
            yield f'{site}/ii/{variant}', xyz
    elif site in ('illager_corsair', 'illager_galley'):
        yield f'relics/ii/hulls/{site}/{site}_part_{part}', xyz
    else:
        raise ValueError(site)


def equipment_state(machine, front):
    if machine in FIXED:
        return state(machine, ())
    if machine == 'integrateddynamics:squeezer':
        return state(machine, [('axis', 'x' if front in ('east', 'west') else 'z')])
    return state(machine, [('facing', front)])


def furnish(path, jobs):
    tag = n.load(path)
    palette, blocks = tag['palette'], tag['blocks']
    by_pos = {tuple(b['pos']): b for b in blocks}
    air = state('air', ())

    def current(pos):
        return palette[by_pos[pos]['state']] if pos in by_pos else air

    def place(pos, block, data=None):
        if not all(0 <= u < length for u,length in zip(pos, tag['size'])):
            raise ValueError(f'Out of bounds: {path} {pos}')
        before = by_pos.get(pos)
        if before is not None:
            if current(pos) == block and before.get('nbt') == data:
                return
            if current(pos) != air or 'nbt' in before:
                raise ValueError(f'Occupied: {path} {pos} {current(pos)}')
        if block not in palette:
            palette.append(block)
        if before is None:
            before = C(pos=L[I](pos))
            blocks.append(before)
            by_pos[pos] = before
        before['state'] = I(palette.index(block))
        if data is not None:
            before['nbt'] = data

    for machine, pos, front, counter, role in jobs:
        x, y, z = pos
        dx, dz = FRONTS[front]
        if counter:
            place((x, y-1, z), state(counter, ()))
        floor = y-1
        if current((x+dx, floor, z+dz)) == air:
            floor -= 1
        for foot in [(x, y-1, z), (x+dx, floor, z+dz)]:
            if current(foot) == air or 'nbt' in by_pos[foot]:
                raise ValueError(f'Missing or occupied support: {path} {foot}')
        # Explicit clearance also carves sparse templates out of surrounding terrain.
        for h in range(floor+1, y+2):
            place((x+dx, h, z+dz), air)
        for h in range(1, 4 if machine == 'integrateddynamics:squeezer' else 2):
            place((x, y+h, z), air)
        if role:
            label = f'station/{role}/{machine}/{front}'
            place(pos, state('structure_block', [('mode','data')]),
                  C(id=S('minecraft:structure_block'), mode=S('DATA'), metadata=S(label)))
        else:
            place(pos, equipment_state(machine, front))
    save(path, tag)


def install(settlements=None):
    jobs = defaultdict(list)
    for site, (chapter, slots) in SITES.items():
        belt = site.startswith('asteroid_belt/')
        if settlements is not None and not belt and site.removeprefix('relics/') not in settlements:
            continue
        for i, (machine, xyz, front, *part) in enumerate(slots):
            if CHAPTER[machine] > chapter-2:
                raise ValueError(f'{site} cannot offer {machine} in chapter {chapter}')
            role = ('primary', 'secondary')[i] if belt else None
            for template, pos in targets(site, xyz, *part):
                if belt and jobs[template]:
                    raise ValueError(f'Only one station marker per piece: {template}')
                jobs[template].append((machine, pos, front, COUNTERS.get((site, xyz)), role))
    for name, slots in jobs.items():
        furnish(DATA/f'structures/{name}.nbt', slots)
