// DLC3 物品的 JEI 信息页（P8-04）：列表风格，不写阶段号（2026-12-03 作者定）。
// 文本在模组语言文件里（tools/design_model/lang 的 jei.sdbf_dlc3_tetra.info.<物品>.<行>），这里只列物品与行数。
let SDBF_DLC3_JEI_INFO = {
    'scorched_planks': 4,
    'paper_core_rod': 4,
    'scarlet_neodymium_ingot': 4,
    'azure_neodymium_ingot': 4,
    'swap_tool': 5,
    'whetstone_1': 3,
    'whetstone_2': 3,
    'charged_whetstone': 3,
    'overflow_stone': 3,
    'molten_heart': 5,
    'toxin_vial': 5,
    'power_core': 5,
    'living_core': 5,
    'cataclysm_heart': 5,
    'alchemy_ring': 5,
    'cursed_ring': 5,
    'necklace': 5,
    'bracelet': 5,
    'glove': 5,
    'wader_boots': 5,
    'crown': 5,
    'rift_pearl': 5,
    'rift_shard': 3,
    'energy_supply_1': 2,
    'energy_supply_2': 2,
    'energy_supply_3': 2,
    'energy_supply_4': 2,
    'frost_torch': 3
}

JEIEvents.information(event => {
    Object.keys(SDBF_DLC3_JEI_INFO).forEach(path => {
        let lines = []
        for (let i = 1; i <= SDBF_DLC3_JEI_INFO[path]; i++) {
            lines.push(Text.translate(`jei.sdbf_dlc3_tetra.info.${path}.${i}`))
        }
        // 模块化物品要展示带默认模块的成品；strongNBT 让 JEI 保留 NBT，直接写 ID 会得到没有名称和贴图的空物品
        event.addItem(Item.getItem(`sdbf_dlc3_tetra:${path}`).getDefaultInstance().strongNBT(), lines)
    })
})
