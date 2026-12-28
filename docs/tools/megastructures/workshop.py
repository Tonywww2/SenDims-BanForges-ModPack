"""Hall barrels. Team-dependent sword materials are awarded by MegaRewardProgress."""
from loot import item, pool, uniform


def part(name, low=1, high=1, weight=1):
    return item(name, high=high, low=low, weight=weight)


def supplies(site):
    # The separate accessory draw belongs to fixed guards in mega_mystery_loot.js.
    # Barrels can be opened by hoppers. Do not put quest-gated products in these pools.
    if site == 'well':
        local = [part('ae2:certus_quartz_crystal', 2, 4, 5), part('ae2:certus_quartz_dust', 2, 4, 3),
                 part('iron_ingot', 2, 3, 2)]
        field = [part('golden_carrot', 2, 3)]
        blade = [part('slashblade:proudsoul_tiny', 6, 12), part('slashblade:proudsoul', 2, 4, 2)]
    elif site == 'tide':
        local = [part('integrateddynamics:crystalized_menril_chunk', 4, 8, 5),
                 part('integrateddynamics:cable', 3, 6, 3), part('integrateddynamics:variable', 4, 8, 2)]
        field = [part('productivebees:bee_cage', 1, 2), part('productivebees:honey_treat', 2, 4)]
        blade = [part('slashblade:proudsoul', 4, 7, 4), part('ad_astra:steel_ingot', 2, 4, 2),
                 part('integrateddynamics:proto_chorus', 1, 2, 2)]
    elif site == 'rain':
        local = [part('nuclearcraft:radaway', 1, 2, 4), part('undergarden:ditchbulb', 3, 6, 2),
                 part('undergarden:gloomgourd_pie', 2, 3)]
        field = [part('nuclearcraft:rad_x', 1, 2, 2)]
        blade = [part('slashblade:proudsoul', 5, 8, 4), part('integrateddynamics:proto_chorus', 2, 3, 2),
                 part('blaze_powder', 3, 6, 2)]
    elif site == 'wax':
        local = [part('the_bumblezone:honey_crystal_shards', 4, 8, 3),
                 part('the_bumblezone:bee_bread', 2, 4, 2), part('productivebees:honey_treat', 3, 6, 3)]
        field = [part('productivebees:bee_cage', 2, 4, 3)]
        blade = [part('the_bumblezone:glistering_honey_crystal', 1, 3, 4),
                 part('slashblade:proudsoul', 6, 10, 2)]
    elif site == 'ring':
        local = [part('nuclearcraft:graphite_ingot', 3, 6, 3), part('nuclearcraft:boron_ingot', 2, 4, 2),
                 part('ad_astra:steel_plate', 2, 4, 3)]
        field = [part('nuclearcraft:radaway', 2, 4, 2), part('nuclearcraft:rad_x', 1, 2),
                 part('pipez:energy_pipe', 3, 6, 2), part('pipez:fluid_pipe', 3, 6, 2)]
        blade = [part('nuclearcraft:borax_dust', 4, 8, 3), part('slashblade:proudsoul', 6, 10, 2)]
    elif site == 'dock':
        local = [part('ad_astra:ice_shard', 3, 6, 2), part('ad_astra:steel_plate', 3, 6, 3),
                 part('ae2:quartz_fiber', 3, 6, 2), part('thermal:iron_gear', 1, 2, 2)]
        field = [part('pipez:fluid_pipe', 4, 8, 2), part('pipez:item_pipe', 4, 8, 2)]
        blade = [part('the_bumblezone:glistering_honey_crystal', 2, 4, 3),
                 part('nuclearcraft:borax_dust', 4, 8, 2), part('slashblade:proudsoul', 8, 12, 2)]
    else:
        raise ValueError(f'No hall supplies for {site}')

    return dict(type='minecraft:chest', pools=[
        pool(*local, rolls=uniform(1, 2)), pool(*field), pool(*blade),
    ])
