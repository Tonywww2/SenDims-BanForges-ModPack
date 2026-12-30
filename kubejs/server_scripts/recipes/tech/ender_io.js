ServerEvents.recipes(event => {

    event.shaped('enderio:enderman_head', [
        'EEE',
        'EHE',
        'EEE'
    ], {
        E: 'minecraft:ender_eye',
        H: '#forge:heads'
    }).id('sdbf:enderman_head')

    event.shaped('enderio:void_chassis', [
        'ABA',
        'CDC',
        'AEA'
    ], {
        A: '#forge:dusts/grains_of_infinity',
        B: '#forge:gears/steel',
        C: 'kubejs:gamma_dust',
        D: 'thermal:machine_frame',
        E: ['thermal:energy_cell', "nuclearcraft:elite_voltaic_pile", 'kubejs:tidal_abacus'],
    }).id('sdbf:void_chassis')

    event.recipes.enderio.alloy_smelting('kubejs:soul_filter_matrix', [
        '#forge:dusts/quartz',
        'pneumaticcraft:ingot_iron_compressed',
        '#forge:dusts/grains_of_infinity'
    ], 12000).id('sdbf:soul_filter_matrix')

    event.custom({
        "type": "enderio:soul_binding",
        "energy": 16000,
        "entity_type": "minecraft:enderman",
        "exp": 4,
        "input": {
            "item": "kubejs:soul_filter_matrix"
        },
        "output": {
            "item": "kubejs:charged_soul_filter"
        }
    }).id('sdbf:charged_soul_filter')

    event.replaceInput({id : "enderio:alloy_smelter"},
        "minecraft:furnace",
        'enderio:primitive_alloy_smelter'
    )

    event.replaceInput({id : "enderio:primitive_alloy_smelter"},
        "enderio:grains_of_infinity",
        'enderio:void_chassis'
    )

    event.replaceInput({id : "enderio:ensouled_chassis"},
        "minecraft:quartz",
        'enderio:void_chassis'
    )

    event.replaceInput({id : "enderio:basic_capacitor"},
        "#forge:ingots/copper",
        'kubejs:capacitor'
    )

    event.replaceInput({id : "enderio:basic_capacitor"},
        "minecraft:gold_nugget",
        '#forge:ingots/energetic_alloy'
    )

    // SAG磨粉机：赛特斯石英水晶 / 福鲁伊克斯水晶 → 对应粉，参数同 enderio:sag_milling/quartz
    let sagAeDustRecipes = [
        ['certus_quartz', 'forge:gems/certus_quartz', 'ae2:certus_quartz_dust'],
        ['fluix', 'forge:gems/fluix', 'ae2:fluix_dust']
    ]

    sagAeDustRecipes.forEach(([material, input, output]) => {
        event.custom({
            type: 'enderio:sag_milling',
            bonus: 'chance_only',
            energy: 2400,
            input: { tag: input },
            outputs: [
                { chance: 1.0, item: { item: output }, optional: false },
                { chance: 0.1, item: { item: output }, optional: false }
            ]
        }).id(`sdbf:sag_milling/${material}_dust`)
    })

})
