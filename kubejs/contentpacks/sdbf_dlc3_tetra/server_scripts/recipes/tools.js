// DLC3 可换采集工具与磨刀石的配方（可换采集工具文档；用料未写明处为实装时拟定）。
// 可换头工具的升级在合成格里加料：保留原工具的头件与已有升级，只改载位或锤载体标记。
ServerEvents.recipes(event => {
    let TOOL = 'sdbf_dlc3_tetra:swap_tool'

    // 1.1：两个载位
    event.shapeless(TOOL, [
        'minecraft:copper_ingot',
        'minecraft:iron_ingot',
        'minecraft:stick'
    ]).id('sdbf_dlc3_tetra:swap_tool')

    // 升级：fromSlots 为升级前要求的载位数（null 不要求），返回升级后的工具；不满足要求时不能合成
    let upgrade = (id, inputs, fromSlots, apply) => {
        event.shapeless(TOOL, [TOOL].concat(inputs)).modifyResult((grid, result) => {
            let tool = grid.find(TOOL)
            if (tool == null || tool.isEmpty()) return Item.empty
            let out = tool.copy()
            out.count = 1
            let tag = out.getOrCreateTag()
            let slots = tag.contains('Slots') ? tag.getInt('Slots') : 2
            if (fromSlots != null && slots != fromSlots) return Item.empty
            if (!apply(tag, slots)) return Item.empty
            return out
        }).id(id)
    }
    // 1.2：锤载体（当前头件是 Tetra 工作台锤时可作锤）
    upgrade('sdbf_dlc3_tetra:swap_tool_hammer', ['minecraft:iron_block', 'aether_redux:refined_sentrite'], null, (tag, slots) => {
        if (tag.getBoolean('Hammer')) return false
        tag.putBoolean('Hammer', true)
        return true
    })
    // 1.2.3：第 3 个载位（剪切与清挖）
    upgrade('sdbf_dlc3_tetra:swap_tool_slot_3', ['minecraft:shears', 'twilightforest:ironwood_ingot', 'minecraft:leather'], 2, (tag, slots) => {
        tag.putInt('Slots', 3)
        return true
    })
    // 2.1.2：第 4 个载位
    upgrade('sdbf_dlc3_tetra:swap_tool_slot_4', ['botania:manasteel_ingot', 'enderio:vibrant_alloy_ingot'], 3, (tag, slots) => {
        tag.putInt('Slots', 4)
        return true
    })

    // 磨刀石 I（1.1）、磨刀石 II（1.2.5）、储能磨刀石（2.1.2）、溢出磨石（2.2.2）
    event.shapeless('sdbf_dlc3_tetra:whetstone_1', [
        'minecraft:flint',
        'minecraft:andesite',
        'minecraft:iron_nugget'
    ]).id('sdbf_dlc3_tetra:whetstone_1')
    event.shapeless('sdbf_dlc3_tetra:whetstone_2', [
        'sdbf_dlc3_tetra:whetstone_1',
        'aether_redux:refined_sentrite',
        'twilightforest:knightmetal_ingot'
    ]).id('sdbf_dlc3_tetra:whetstone_2')
    event.shapeless('sdbf_dlc3_tetra:charged_whetstone', [
        'sdbf_dlc3_tetra:whetstone_2',
        'botania:manasteel_ingot'
    ]).id('sdbf_dlc3_tetra:charged_whetstone')
    event.shapeless('sdbf_dlc3_tetra:overflow_stone', [
        'botania:manasteel_ingot',
        'undergarden:forgotten_ingot',
        'minecraft:quartz'
    ]).id('sdbf_dlc3_tetra:overflow_stone')
})
