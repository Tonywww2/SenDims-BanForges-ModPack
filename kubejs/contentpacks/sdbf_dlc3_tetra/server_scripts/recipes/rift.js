// 裂隙挑战的配方（裂隙挑战文档第 2、7 节）。珍珠合成时直接带 I 阶核心（物品的默认实例）；II–IV 阶核心、稳定器、探针、
// 坚冰之炬与超频在 Tetra 工作台施工。裂隙残片没有配方，只从裂隙掉落。
ServerEvents.recipes(event => {
    event.shapeless(Item.getItem('sdbf_dlc3_tetra:rift_pearl').getDefaultInstance(), [
        'minecraft:copper_block',
        'minecraft:amethyst_block',
        'minecraft:ender_pearl'
    ]).id('sdbf_dlc3_tetra:rift_pearl')

    // 能量供应 I–IV：主手拿着、副手拿珍珠右键充能，另扣裂隙残片
    let supplies = [
        ['minecraft:redstone_block', 'minecraft:amethyst_block', 'minecraft:ender_pearl'],
        ['enderio:vibrant_alloy_ingot', 'minecraft:redstone_block', 'aether:zanite_gemstone'],
        ['cataclysm:lacrima', 'kubejs:alter_fiery', 'minecraft:ender_pearl'],
        ['titan_moon:bio_battery', 'titan_moon:cryo_alloy_ingot', 'minecraft:ender_pearl']
    ]
    supplies.forEach((items, i) => {
        event.shapeless(`sdbf_dlc3_tetra:energy_supply_${i + 1}`, items).id(`sdbf_dlc3_tetra:energy_supply_${i + 1}`)
    })

    // 坚冰之炬：装在珍珠的探针位，开神话首领复战
    event.shapeless('sdbf_dlc3_tetra:frost_torch', [
        'twilightforest:aurora_block',
        'ad_astra:mercury_stone',
        'minecraft:diamond',
        'aether_redux:refined_sentrite'
    ]).id('sdbf_dlc3_tetra:frost_torch')
})
