// DLC3 注册的四种部件材料（新增物品规则第 3 节）
ServerEvents.recipes(event => {
    event.shapeless(Item.of('sdbf_dlc3_tetra:scorched_planks', 4), [
        '4x minecraft:oak_planks',
        'minecraft:charcoal'
    ]).id('sdbf_dlc3_tetra:scorched_planks')

    event.shapeless('sdbf_dlc3_tetra:paper_core_rod', [
        '4x minecraft:paper',
        'minecraft:stick'
    ]).id('sdbf_dlc3_tetra:paper_core_rod')

    event.shapeless(Item.of('sdbf_dlc3_tetra:scarlet_neodymium_ingot', 4), [
        'nuclearcraft:niobium_titanium_electromagnet',
        '2x confluence:crimtane_ingot',
        'minecraft:redstone_block'
    ]).id('sdbf_dlc3_tetra:scarlet_neodymium_ingot')

    event.shapeless(Item.of('sdbf_dlc3_tetra:azure_neodymium_ingot', 4), [
        'nuclearcraft:niobium_titanium_electromagnet',
        '2x confluence:demonite_ingot',
        '2x aether:zanite_gemstone'
    ]).id('sdbf_dlc3_tetra:azure_neodymium_ingot')
})
