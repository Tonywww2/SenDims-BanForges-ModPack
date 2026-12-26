"""Wangshu cargo manifests. Randomizable containers resolve these on first access."""
from loot import item, pool, rewards, uniform


# Each triple is (item, maximum count, weight). Stock fills ordinary lockers,
# trade adds worksite parts from II, and scarce stock is a single roll from III.
# Keep Desh and infinity powder out of repeatable low-risk supply pools.
MANIFESTS = {
    'passenger': (
        [('ad_astra:cheese', 2, 5), ('bread', 2, 3), ('ad_astra:iron_panel', 4, 4),
         ('ad_astra:small_white_industrial_lamp', 1, 2), ('ad_astra:iron_rod', 1, 2),
         ('redstone_torch', 1, 2)],
        [('ad_astra:iron_plate', 1, 4), ('cooked_beef', 2, 2), ('repeater', 1, 2),
         ('pipez:item_pipe', 1, 2), ('ae2:quartz_fiber', 1, 2)],
        [('golden_carrot', 2, 2), ('ad_astra:steel_plate', 1, 4),
         ('thermal:copper_gear', 1, 3), ('pipez:item_pipe', 3, 3)]),
    'maintenance': (
        [('ad_astra:steel_nugget', 4, 5), ('ad_astra:iron_panel', 5, 4),
         ('ad_astra:iron_rod', 2, 4), ('ad_astra:iron_plate', 1, 2),
         ('ad_astra:steel_rod', 1, 1), ('redstone', 3, 2)],
        [('ad_astra:steel_rod', 2, 4), ('ad_astra:steel_plate', 1, 3),
         ('pipez:fluid_pipe', 2, 4), ('piston', 1, 3), ('thermal:iron_gear', 1, 2)],
        [('ad_astra:steel_plate', 3, 5), ('thermal:iron_gear', 2, 4),
         ('ad_astra:desh_plate', 1, 3), ('ad_astra:desh_ingot', 1, 1)]),
    'cargo': (
        [('ad_astra:iron_panel', 6, 5), ('ad_astra:steel_nugget', 4, 4),
         ('ad_astra:iron_rod', 2, 4), ('ad_astra:iron_plate', 1, 3),
         ('iron_ingot', 2, 2), ('pipez:item_pipe', 1, 1)],
        [('pipez:item_pipe', 3, 5), ('ad_astra:iron_plate', 3, 4),
         ('piston', 1, 2), ('thermal:iron_gear', 1, 2), ('ad_astra:steel_rod', 2, 3)],
        [('ad_astra:steel_plate', 3, 4), ('thermal:copper_gear', 2, 3),
         ('ad_astra:desh_ingot', 2, 3), ('ad_astra:desh_plate', 1, 2)]),
    'security': (
        [('redstone_torch', 2, 4), ('ad_astra:iron_rod', 1, 3),
         ('ad_astra:steel_panel', 4, 4), ('redstone', 3, 3),
         ('ad_astra:small_white_industrial_lamp', 1, 2), ('repeater', 1, 1)],
        [('piston', 1, 4), ('repeater', 2, 4), ('ad_astra:steel_rod', 1, 3),
         ('comparator', 1, 2), ('ad_astra:iron_plate', 2, 2)],
        [('ad_astra:steel_plate', 2, 5), ('thermal:iron_gear', 1, 3),
         ('ae2:quartz_fiber', 3, 3), ('golden_apple', 1, 1)]),
    'science': (
        [('ad_astra:moon_sand', 3, 3), ('ad_astra:moon_stone', 2, 2),
         ('glass', 3, 3), ('redstone', 2, 3), ('ae2:quartz_fiber', 1, 2),
         ('ad_astra:small_white_industrial_lamp', 1, 2)],
        [('ae2:quartz_fiber', 3, 5), ('ae2:certus_quartz_crystal', 2, 3),
         ('pipez:fluid_pipe', 2, 3), ('comparator', 1, 2), ('repeater', 1, 2)],
        [('ae2:certus_quartz_crystal', 5, 4), ('ae2:quartz_fiber', 5, 3),
         ('enderio:grains_of_infinity', 2, 3), ('ad_astra:desh_ingot', 1, 2)]),
    'power': (
        [('redstone', 4, 5), ('redstone_torch', 2, 4), ('ad_astra:steel_nugget', 4, 4),
         ('ad_astra:steel_panel', 4, 3), ('copper_ingot', 1, 2), ('pipez:energy_pipe', 1, 1)],
        [('pipez:energy_pipe', 3, 5), ('thermal:copper_gear', 1, 3), ('repeater', 2, 3),
         ('ae2:quartz_fiber', 2, 2), ('pipez:fluid_pipe', 2, 2)],
        [('ad_astra:steel_plate', 2, 4), ('thermal:copper_gear', 2, 3),
         ('pipez:energy_pipe', 5, 4), ('ad_astra:desh_plate', 1, 2)]),
}

# A single airport contains thousands of boxes. Scale the chance of each
# relic pool separately so a public waiting room cannot replace a finale.
GRADES = (
    # everyday, trade, scarce, soul, salvage, gem
    ((2, 3), (0, 0), 0,   .06, .02, .002),
    ((2, 3), (1, 1), 0,   .18, .08, .015),
    ((3, 4), (1, 2), .20, .42, .23, .06),
    ((3, 4), (2, 3), .65, .80, .60, .25),
    ((4, 5), (3, 3), 1,  1,   1,   .60),
)


def chance(p, value):
    if value < 1:
        p['conditions'] = [dict(condition='minecraft:random_chance', chance=value)]
    return p


def draw(entries, counts):
    a, b = counts
    return pool(*(item(key, size, weight=w) for key, size, w in entries),
                rolls=a if a == b else uniform(a, b))


def export(directory, dump):
    for name, (stock, trade, scarce) in MANIFESTS.items():
        for grade, (a, b, bonus, *extras) in enumerate(GRADES, 1):
            pools = [draw(stock, a)]
            if b[0]:
                pools.append(draw(trade, b))
            if bonus:
                pools.append(chance(draw(scarce, (1, 1)), bonus))
            tier = 1 if grade < 4 else 2
            pools.extend(chance(p, probability) for p, probability in zip(rewards(tier), extras, strict=True))
            dump(directory / name / f'{grade}.json', dict(type='minecraft:chest', pools=pools))
