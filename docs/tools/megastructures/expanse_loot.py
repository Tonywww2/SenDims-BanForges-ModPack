"""One-time district finds. All resources remain obtainable through normal play.
All rare accessory and mystery rolls belong to credited fixed guard kills.
"""
from blocks import write
from loot import item, pool, rewards
from plans import SITES
from workshop import supplies


# One per district kit. Cache barrels and the extra barrel in elite rooms share the reserve roll.
SITE_MATERIALS = {
    'well': 'kubejs:hoist_spring',
    'tide': 'kubejs:menril_carbon',
    'rain': 'kubejs:lead_filter',
    'wax': 'kubejs:gilded_wax',
    'ring': 'kubejs:radiator_fin',
    'dock': 'kubejs:keel_plate',
}


def crop(key, low=1, high=None, weight=1):
    return item(key, high if high is not None else low, low, weight)


def bee(kind):
    # Present a release-ready bee, never an entity UUID, home hive or a modified trait.
    entry = item('productivebees:bee_cage')
    tag = ('{entity:"productivebees:configurable_bee",type:"productivebees:' + kind +
           '",name:"entity.productivebees.' + kind + '_bee",is_localized_name:1b,'
           'isProductiveBee:1b,mod:"productivebees",bee_type:"hive",Age:0,Health:10.0f,MaxHealth:10.0f,'
           'bee_productivity:0,bee_endurance:1,bee_temper:1,bee_behavior:0,bee_weather_tolerance:0}')
    entry['functions'] = [dict(function='minecraft:set_nbt', tag=tag)]
    return entry


# One row per vault. These are working sets, not four independent rolls from the same list.
KITS = {
    'well': [
        [('pipez:energy_pipe', 6), ('redstone', 12), ('repeater', 3)],
        [('pipez:item_pipe', 8), ('hopper', 2), ('ad_astra:iron_rod', 6)],
        [('thermal:iron_gear', 4), ('ad_astra:iron_plate', 8), ('piston', 4)],
        [('ae2:certus_quartz_crystal', 12), ('ae2:charged_certus_quartz_crystal', 4), ('ae2:certus_quartz_dust', 8)],
        [('ae2:quartz_fiber', 6), ('ae2:fluix_glass_cable', 8), ('ae2:fluix_crystal', 3)],
        [('ae2:printed_silicon', 4), ('ae2:printed_logic_processor', 4), ('redstone', 4)],
    ],
    'tide': [
        [('integrateddynamics:logic_programmer', 1), ('integrateddynamics:variable', 16)],
        [('integrateddynamics:cable', 24), ('integrateddynamics:crystalized_menril_chunk', 12)],
        [('productivebees:feeder', 1), ('productivebees:bee_cage', 4), ('productivebees:honey_treat', 8)],
        [('integrateddynamics:variablestore', 2), ('integrateddynamics:variable', 16)],
        [('integrateddynamics:proxy', 2), ('integrateddynamics:cable', 12)],
        [('ae2:calculation_processor', 3), ('ae2:logic_processor', 3), ('ae2:quartz_fiber', 8)],
        [('pipez:fluid_pipe', 12), ('pneumaticcraft:small_tank', 2), ('ad_astra:steel_plate', 6)],
        [('integrateddynamics:energy_battery', 1), ('pipez:energy_pipe', 12), ('integrateddynamics:proto_chorus', 6)],
    ],
    'rain': [
        [('pipez:fluid_pipe', 18), ('pneumaticcraft:small_tank', 2), ('nuclearcraft:radaway', 3)],
        [('productivebees:centrifuge', 1), ('pipez:item_pipe', 8), ('hopper', 2)],
        [('undergarden:cloggrum_ingot', 12), ('undergarden:froststeel_ingot', 6), ('undergarden:regalium_crystal', 2)],
        [('nuclearcraft:rad_x', 5), ('nuclearcraft:radaway', 5)],
        [('undergarden:gloomgourd_seeds', 6), ('undergarden:ditchbulb', 10), ('productivebees:honey_treat', 6)],
        [('nuclearcraft:coil_copper', 3), ('thermal:rf_coil', 2), ('pipez:energy_pipe', 12)],
        [('thermal:machine_frame', 1), ('nuclearcraft:basic_electric_circuit', 3), ('ad_astra:steel_plate', 8)],
        [('undergarden:regalium_crystal', 4), ('undergarden:raw_froststeel', 8), ('pipez:item_pipe', 12)],
    ],
    'wax': [
        [('productivebees:feeder', 2), ('productivebees:bee_cage', 6), ('productivebees:honey_treat', 12)],
        [('productivebees:powered_centrifuge', 1), ('pipez:item_pipe', 8), ('pipez:energy_pipe', 6)],
        [bee('gold'), ('productivebees:bee_cage', 3), ('productivebees:upgrade_breeding', 1)],
        [('productivebees:incubator', 1), ('productivebees:upgrade_base', 3), ('productivebees:honey_treat', 8)],
        [('productivebees:catcher', 1), ('productivebees:upgrade_range', 1), ('productivebees:bee_cage', 6)],
        [('productivebees:upgrade_productivity', 2), ('the_bumblezone:glistering_honey_crystal', 6), ('productivebees:upgrade_base', 3)],
    ],
    'ring': [
        [('pneumaticcraft:pressure_tube', 16), ('pneumaticcraft:printed_circuit_board', 2), ('pneumaticcraft:small_tank', 2)],
        [('nuclearcraft:chassis', 2), ('nuclearcraft:plate_advanced', 6), ('nuclearcraft:basic_electric_circuit', 4)],
        [('nuclearcraft:graphite_ingot', 20), ('nuclearcraft:boron_ingot', 10), ('pipez:fluid_pipe', 18)],
        [('pneumaticcraft:fluid_mixer', 1), ('pneumaticcraft:plastic', 8), ('pipez:fluid_pipe', 12)],
        [('kubejs:irradiated_saturn_dust', 4), ('kubejs:saturn_regolith', 16), ('nuclearcraft:tough_alloy_ingot', 2)],
        [('nuclearcraft:melter', 1), ('kubejs:compressed_proudsoul_cake', 2), ('pipez:energy_pipe', 12)],
    ],
    'dock': [
        [('ae2:engineering_processor', 6), ('ae2:fluix_smart_cable', 16), ('ae2:quartz_fiber', 12)],
        [('pneumaticcraft:small_tank', 4), ('pipez:fluid_pipe', 18), ('ad_astra:ice_shard', 16)],
        [('thermal:rf_coil', 3), ('thermal:iron_gear', 8), ('ad_astra:steel_rod', 16)],
        [('kubejs:permafrost_crystal_dust', 24), ('blue_ice', 12), ('ad_astra:ice_shard', 12)],
        [('thermal:machine_frame', 2), ('ad_astra:steel_plate', 24), ('nuclearcraft:plate_advanced', 6)],
        [('pipez:universal_pipe', 12), ('pneumaticcraft:speed_upgrade', 2), ('piston', 8)],
        [('pneumaticcraft:thermopneumatic_processing_plant', 1), ('kubejs:charged_soul_filter', 2), ('pneumaticcraft:pressure_tube', 12)],
        [('kubejs:frost_crystal_embryo', 2), ('kubejs:compressed_proudsoul_cake', 3), ('ad_astra:ice_shard', 12)],
    ],
}

# The first three districts are free choice. Never require 100% completion or a specific route.
MILESTONES = {
    'well': ([('ae2:charger', 1), ('ae2:certus_quartz_crystal', 8)],
             [('ae2:inscriber', 1), ('ae2:cell_component_1k', 1)]),
    'tide': ([bee('iron'), ('productivebees:honey_treat', 4)],
             [bee('gold'), ('productivebees:breeding_chamber', 1)]),
    'rain': ([('thermal:machine_pulverizer', 1), ('undergarden:raw_cloggrum', 8)],
             [('thermal:machine_smelter', 1), ('undergarden:regalium_crystal', 4)]),
    'wax': ([bee('redstone'), ('productivebees:upgrade_productivity', 1)],
            [('productivebees:breeding_chamber', 1), ('productivebees:upgrade_productivity', 2)]),
    'ring': ([('nuclearcraft:irradiator', 1), ('kubejs:saturn_regolith', 32)],
             [('kubejs:irradiated_saturn_dust', 4), ('kubejs:bizarre_matter_dust', 1), ('nuclearcraft:tough_alloy_ingot', 1)]),
    'dock': ([('thermal:machine_crystallizer', 1), ('kubejs:permafrost_crystal_dust', 16)],
             [('kubejs:frost_crystal_embryo', 2), ('kubejs:compressed_proudsoul_cake', 4)]),
}


# Common scraps are small enough that breaking down every hall is never the best factory.
PARTS = {
    'well': [('ad_astra:iron_plate', 3, 6), ('thermal:iron_gear', 1, 2), ('repeater', 2, 3),
             ('pipez:item_pipe', 2, 4), ('ae2:quartz_fiber', 1, 3)],
    'tide': [('integrateddynamics:crystalized_menril_chunk', 5, 8), ('integrateddynamics:cable', 6, 10),
             ('integrateddynamics:variable', 6, 10), ('ae2:logic_processor', 1, 2), ('pipez:fluid_pipe', 3, 6)],
    'rain': [('undergarden:cloggrum_ingot', 4, 8), ('undergarden:froststeel_ingot', 2, 3),
             ('nuclearcraft:coil_copper', 1, 2), ('ad_astra:steel_plate', 3, 6), ('pipez:energy_pipe', 4, 8)],
    'wax': [('productivebees:upgrade_base', 1, 2), ('productivebees:honey_treat', 4, 8),
            ('productivebees:bee_cage', 2, 4), ('pipez:item_pipe', 4, 8),
            ('the_bumblezone:glistering_honey_crystal', 2, 4)],
    'ring': [('nuclearcraft:plate_advanced', 2, 4), ('pneumaticcraft:pressure_tube', 4, 8),
             ('nuclearcraft:basic_electric_circuit', 1, 3), ('nuclearcraft:graphite_ingot', 6, 12),
             ('kubejs:saturn_regolith', 8, 16)],
    'dock': [('ad_astra:steel_plate', 6, 10), ('ae2:engineering_processor', 1, 3),
             ('kubejs:permafrost_crystal_dust', 4, 8), ('pipez:universal_pipe', 3, 6),
             ('pneumaticcraft:printed_circuit_board', 1, 2)],
}
FORGE = {
    'well': [('slashblade:proudsoul', 8, 12), ('slashblade:proudsoul_ingot', 1, 2)],
    'tide': [('slashblade:proudsoul_ingot', 2, 4), ('last_smith:sakura', 6, 10), ('last_smith:sakura_full', 2, 3)],
    'rain': [('slashblade:proudsoul_ingot', 3, 6), ('last_smith:sakura_steel_ingot', 2, 3),
             ('last_smith:sakura_full', 3, 5)],
    'wax': [('slashblade:proudsoul_sphere', 1, 2), ('last_smith:sakura_sphere', 1, 2),
            ('last_smith:sakura_steel_ingot', 4, 6)],
    'ring': [('slashblade:proudsoul_sphere', 1, 2), ('kubejs:soul_filter_matrix', 2, 3),
             ('kubejs:condensed_proudsoul_cake', 2, 4)],
    'dock': [('slashblade:proudsoul_crystal', 1, 1), ('kubejs:charged_soul_filter', 2, 4),
             ('kubejs:compressed_proudsoul_cake', 2, 4)],
}


def fixed(bundle):
    return [pool(x if isinstance(x, dict) else crop(*x)) for x in bundle]


def chance(entries, probability):
    result = pool(*entries)
    if probability < 1:
        result['conditions'] = [dict(condition='minecraft:random_chance', chance=probability)]
    return result


def export_loot(data, site, zones):
    if sorted(zones) != list(range(1, len(KITS[site]) + 1)):
        raise ValueError((site, 'a vault has no kit'))
    tier = SITES[site].tier
    local, aid, blade = (p['entries'] for p in supplies(site)['pools'])
    parts = [crop(*x) for x in PARTS[site]]
    forge = [crop(*x) for x in FORGE[site]]
    material = item(SITE_MATERIALS[site])
    soul, salvage, gem = rewards(tier)
    path = data / 'loot_tables/chests/mega' / site / 'district'

    def save(name, *pools):
        write(path / (name + '.json'), dict(type='minecraft:chest', pools=list(pools)))

    save('field', pool(*local), chance(aid, .25))
    save('reserve', pool(*parts), pool(*aid, *blade), chance([material], .25))
    save('skirmish', pool(*aid), pool(*blade), chance(parts, .5))
    save('crossfire', pool(*parts), pool(*blade), salvage)
    save('hold', pool(*parts, rolls=2), pool(*aid), soul, gem)
    save('ambush', pool(*parts), pool(*blade), chance(forge, .20))
    save('elite', pool(*parts), soul, salvage, gem)
    for name, bonus in [('vault', []), ('debut', MILESTONES[site][0]),
                        ('breakthrough', MILESTONES[site][1])]:
        save(name, soul, salvage, gem, pool(*forge), *fixed(bonus))
    for i, kit in enumerate(KITS[site], 1):
        save('kit_' + str(i), *fixed(kit), pool(material))
