ServerEvents.recipes(event => {
    // 原配方仍可使用。这六张配方有不同的产量，或需要整套替换多种原料。
    event.shaped('3x integratedtunnels:part_interface_item', [
        'IRI',
        'HCH',
        'IRI'
    ], {
        I: '#forge:ingots/iron',
        R: '#forge:dusts/redstone',
        H: 'minecraft:hopper',
        C: 'kubejs:echo_resonator'
    }).id('sdbf:mega/well/item_interfaces')

    event.shaped('2x thermal:machine_frame', [
        'CAC',
        'ABA',
        'CAC'
    ], {
        C: '#forge:ingots/steel',
        A: '#forge:glass',
        B: 'kubejs:avionics'
    }).id('sdbf:mega/port/machine_frames')

    event.shapeless('2x nuclearcraft:plate_basic', ['kubejs:menril_carbon'])
        .id('sdbf:mega/tide/basic_plates')

    event.shaped('kubejs:multifaceted_ambrosia', [
        'WBW',
        'CDC',
        'RER'
    ], {
        W: 'kubejs:gilded_wax',
        B: 'umapyoi:sweet_cupcake',
        C: 'the_bumblezone:glistering_honey_crystal',
        D: 'the_bumblezone:royal_jelly_bottle',
        R: 'kubejs:wing_reed',
        E: 'umapyoi:hachimi_big'
    }).id('sdbf:mega/wax/ambrosia')

    event.shaped('slashblade_sendims:heated_comb_augment', [
        'WGW',
        'RDR',
        'CWC'
    ], {
        W: 'kubejs:gilded_wax',
        G: 'kubejs:crown_metal',
        R: 'kubejs:wing_reed',
        D: 'productivebees:inactive_dragon_egg',
        C: '#forge:storage_blocks/copper'
    }).id('sdbf:mega/wax/heated_comb')

    event.shaped('slashblade_sendims:integral_component_5', [
        'APA',
        'DCD',
        'FPF'
    ], {
        A: 'kubejs:saturn_ring_alloy_ingot',
        P: 'kubejs:pressure_accumulator',
        D: 'thermal:upgrade_augment_3',
        C: 'kubejs:basepoint_alloy',
        F: 'kubejs:radiator_fin'
    }).id('sdbf:mega/ring/integral_component')

    // 模组自带的工作台配方仅扩展指定原料，保留其他格的替换规则和成品拆解。
    let addAlternative = (id, original, alternative) => {
        event.replaceInput({ id: id }, original, Ingredient.of([original, alternative]))
    }
    addAlternative('ae2:network/cells/item_storage_cell_1k', 'ae2:cell_component_1k', 'kubejs:sounding_quartz')
    addAlternative('ae2:network/blocks/storage_drive', 'ae2:engineering_processor', 'kubejs:sounding_quartz')
    addAlternative('ae2:network/blocks/controller', 'ae2:engineering_processor', 'kubejs:echo_resonator')
    addAlternative('nuclearcraft:chamber_terminal', 'nuclearcraft:plate_extreme', 'kubejs:cryo_vane')
    addAlternative('nuclearcraft:chamber_port', 'nuclearcraft:plate_extreme', 'kubejs:cryo_vane')
})
