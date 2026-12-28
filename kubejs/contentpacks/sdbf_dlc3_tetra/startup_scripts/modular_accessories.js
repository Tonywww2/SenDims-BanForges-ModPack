// DLC3 的模块化饰品，用 Tetra JS 注册（新增物品规则第 4 节）。
// 模块、原理图与语言由 tools/design_model/export.py 导出到模组的 Tetra 数据；这里注册物品、模块槽与默认模块。
StartupEvents.registry('item', event => {
    // 默认模块（KubeLoader 的 setDefaultNbt）：创造栏与 JEI 显示的、合成产出的都是带这些模块的默认实例。
    // Tetra 物品的名称和贴图都来自模块，不写默认模块就显示为空。
    // NBT 写「模块槽 → 模块 key」与「模块 key_material → 变体 key」，变体与用料见 tools/design_model 的体系脚本。
    let modules = variants => {
        let nbt = {}
        Object.keys(variants).forEach(slot => {
            nbt[slot] = slot
            nbt[`${slot}_material`] = variants[slot]
        })
        return nbt
    }

    // 熔火之心（锻核位）：外壳、导管、火芯三个模块，火芯的变体决定饰品的档
    event.create('sdbf_dlc3_tetra:molten_heart', 'TetraJS:CuriosModularItem')
        .tjs$addMajorSlot('molten_heart/shell', 3, -1, true)
        .tjs$addMajorSlot('molten_heart/conduit', -13, -1, true)
        .tjs$addMajorSlot('molten_heart/core', 3, 19, true)
        .tjs$addCuriosSlot('forge_heart')
        .tjs$setProviderAttribute(false)
        .tjs$isUnbreakable()
        .setDefaultNbt(modules({
            'molten_heart/shell': 'molten_shell/alter_fiery',
            'molten_heart/conduit': 'molten_conduit/fire_charge',
            'molten_heart/core': 'molten_core/scoria'
        }))
    // 毒素瓶（锻核位）：瓶身、瓶塞、毒芯三个模块，毒芯的变体决定饰品的档
    event.create('sdbf_dlc3_tetra:toxin_vial', 'TetraJS:CuriosModularItem')
        .tjs$addMajorSlot('toxin_vial/bottle', 3, -1, true)
        .tjs$addMajorSlot('toxin_vial/stopper', -13, -1, true)
        .tjs$addMajorSlot('toxin_vial/core', 3, 19, true)
        .tjs$addCuriosSlot('forge_heart')
        .tjs$setProviderAttribute(false)
        .tjs$isUnbreakable()
        .setDefaultNbt(modules({
            'toxin_vial/bottle': 'toxin_bottle/corrupted_crystalotus',
            'toxin_vial/stopper': 'toxin_stopper/dark_planks',
            'toxin_vial/core': 'toxin_core/corrupted_crystalotus'
        }))
    // 动力核心（锻核位）：外壳定档，动力源只改外观（电机另扣刀上的 FE）
    event.create('sdbf_dlc3_tetra:power_core', 'TetraJS:CuriosModularItem')
        .tjs$addMajorSlot('power_core/shell', 3, -1, true)
        .tjs$addMajorSlot('power_core/source', 3, 19, true)
        .tjs$addCuriosSlot('forge_heart')
        .tjs$setProviderAttribute(false)
        .tjs$isUnbreakable()
        .setDefaultNbt(modules({
            'power_core/shell': 'power_shell/bronze',
            'power_core/source': 'power_source/boiler'
        }))
    // 活体核心（锻核位）：外壳定档，血清槽四选一，消化器
    event.create('sdbf_dlc3_tetra:living_core', 'TetraJS:CuriosModularItem')
        .tjs$addMajorSlot('living_core/shell', 3, -1, true)
        .tjs$addMajorSlot('living_core/serum', -13, -1, true)
        .tjs$addMajorSlot('living_core/digester', 3, 19, true)
        .tjs$addCuriosSlot('forge_heart')
        .tjs$setProviderAttribute(false)
        .tjs$isUnbreakable()
        .setDefaultNbt(modules({
            'living_core/shell': 'living_shell/crab_meat',
            'living_core/serum': 'living_serum/frenzy',
            'living_core/digester': 'living_digester/meef'
        }))
    // 灾变之心（锻核位）：基座，输出插件与防御插件都可空着，插件各自定档
    event.create('sdbf_dlc3_tetra:cataclysm_heart', 'TetraJS:CuriosModularItem')
        .tjs$addMajorSlot('cataclysm_heart/base', 3, -1, true)
        .tjs$addMajorSlot('cataclysm_heart/offense', -13, -1, false)
        .tjs$addMajorSlot('cataclysm_heart/defense', 3, 19, false)
        .tjs$addCuriosSlot('forge_heart')
        .tjs$setProviderAttribute(false)
        .tjs$isUnbreakable()
        .setDefaultNbt(modules({
            'cataclysm_heart/base': 'cataclysm_base/ironwood'
        }))
    // 炼金戒指（咒戒位）：戒坯，输出试剂与防御试剂都可空着，试剂各自定档
    event.create('sdbf_dlc3_tetra:alchemy_ring', 'TetraJS:CuriosModularItem')
        .tjs$addMajorSlot('alchemy_ring/band', 3, -1, true)
        .tjs$addMajorSlot('alchemy_ring/offense', -13, -1, false)
        .tjs$addMajorSlot('alchemy_ring/defense', 3, 19, false)
        .tjs$addCuriosSlot('hex_ring')
        .tjs$setProviderAttribute(false)
        .tjs$isUnbreakable()
        .setDefaultNbt(modules({
            'alchemy_ring/band': 'alchemy_band/gold'
        }))
    // 诅咒戒指（咒戒位）：戒坯，咒魂定档，两个诅咒槽各装一层承伤之咒或蚀甲之咒（可空）
    event.create('sdbf_dlc3_tetra:cursed_ring', 'TetraJS:CuriosModularItem')
        .tjs$addMajorSlot('cursed_ring/band', 3, -1, true)
        .tjs$addMajorSlot('cursed_ring/soul', 3, 19, false)
        .tjs$addMajorSlot('cursed_ring/curse_a', -13, -1, false)
        .tjs$addMajorSlot('cursed_ring/curse_b', -13, 19, false)
        .tjs$addCuriosSlot('hex_ring')
        .tjs$setProviderAttribute(false)
        .tjs$isUnbreakable()
        .setDefaultNbt(modules({
            'cursed_ring/band': 'cursed_band/copper'
        }))

    // 独立饰品：放主包已有的饰品位，属性由 Tetra 直接给（providerAttribute）；烈火、十字吊坠与阻力靴的功能由模组读取
    event.create('sdbf_dlc3_tetra:necklace', 'TetraJS:CuriosModularItem')
        .tjs$addMajorSlot('necklace/cord', 3, -1, true)
        .tjs$addMajorSlot('necklace/pendant', 3, 19, true)
        .tjs$addMajorSlot('necklace/plate', -13, 19, false)
        .tjs$addCuriosSlot('necklace')
        .tjs$setProviderAttribute(true)
        .tjs$isUnbreakable()
        .setDefaultNbt(modules({
            'necklace/cord': 'necklace_cord/string',
            'necklace/pendant': 'necklace_pendant/life_1'
        }))
    event.create('sdbf_dlc3_tetra:bracelet', 'TetraJS:CuriosModularItem')
        .tjs$addMajorSlot('bracelet/band', 3, -1, true)
        .tjs$addMajorSlot('bracelet/gem', 3, 19, false)
        .tjs$addCuriosSlot('hands')
        .tjs$setProviderAttribute(true)
        .tjs$isUnbreakable()
        .setDefaultNbt(modules({
            'bracelet/band': 'bracelet_band/copper'
        }))
    event.create('sdbf_dlc3_tetra:glove', 'TetraJS:CuriosModularItem')
        .tjs$addMajorSlot('glove/palm', 3, -1, true)
        .tjs$addMajorSlot('glove/knuckle', 3, 19, true)
        .tjs$addCuriosSlot('hands')
        .tjs$setProviderAttribute(true)
        .tjs$isUnbreakable()
        .setDefaultNbt(modules({
            'glove/palm': 'glove_palm/leather',
            'glove/knuckle': 'glove_knuckle/iron_1'
        }))
    event.create('sdbf_dlc3_tetra:wader_boots', 'TetraJS:CuriosModularItem')
        .tjs$addMajorSlot('wader_boots/shell', 3, -1, true)
        .tjs$addMajorSlot('wader_boots/sole', 3, 19, true)
        .tjs$addCuriosSlot('feet')
        .tjs$setProviderAttribute(true)
        .tjs$isUnbreakable()
        .setDefaultNbt(modules({
            'wader_boots/shell': 'wader_shell/leather',
            'wader_boots/sole': 'wader_sole/water'
        }))
    event.create('sdbf_dlc3_tetra:crown', 'TetraJS:CuriosModularItem')
        .tjs$addMajorSlot('crown/band', 3, -1, true)
        .tjs$addMajorSlot('crown/jewel', 3, 19, true)
        .tjs$addCuriosSlot('head')
        .tjs$setProviderAttribute(true)
        .tjs$isUnbreakable()
        .setDefaultNbt(modules({
            'crown/band': 'crown_band/gold',
            'crown/jewel': 'crown_jewel/life_1'
        }))
})
