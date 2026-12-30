ServerEvents.recipes(event => {

    sqRecipe(event, "sgjourney:stargate/milky_way/terra_stargate", 'minecraft:ender_eye', 1, "s4");
    sqRecipe(event, "darkerdepths:catacombs", 'minecraft:soul_lantern', 1, "s4");

    // 太空防护附魔书：耀魂结晶替代板材，硅岩锭替代石材；结晶上下位置区分两本书。
    event.shaped(Item.of('minecraft:enchanted_book', '{StoredEnchantments:[{id:"ad_astra_giselle_addon:space_fire_proof",lvl:1s}]}'), [
        'R#R',
        'RBR',
        'RRR'
    ], {
        B: 'minecraft:book',
        '#': 'slashblade:proudsoul_crystal',
        R: 'sgjourney:naquadah_ingot'
    }).id('sdbf:enchanted_book_space_fire_proof_s4');

    event.shaped(Item.of('minecraft:enchanted_book', '{StoredEnchantments:[{id:"ad_astra_giselle_addon:acid_rain_proof",lvl:1s}]}'), [
        'RRR',
        'RBR',
        'R#R'
    ], {
        B: 'minecraft:book',
        '#': 'slashblade:proudsoul_crystal',
        R: 'sgjourney:naquadah_ingot'
    }).id('sdbf:enchanted_book_acid_rain_proof_s4');

    // 保留原氧气罐升级逻辑，继承氧气和充气模式。
    event.custom({
        type: 'ad_astra_giselle_addon:can_upgrading',
        result: { item: 'ad_astra_giselle_addon:netherite_oxygen_can' },
        pattern: [' N ', 'OCO', 'OOO'],
        key: {
            N: { tag: 'forge:ingots/netherite' },
            O: { item: 'slashblade:proudsoul_crystal' },
            C: { item: 'ad_astra_giselle_addon:oxygen_can' }
        }
    }).id('sdbf:netherite_oxygen_can_s4');

    event.shapeless('2x kubejs:ml_computing_ingot', [
        'kubejs:ml_computing_ingot',
        'computercraft:computer_advanced',
        '3x slashblade:proudsoul_crystal',
        '4x #forge:ingots/enderium'
    ]).id("sdbf:ml_computing_ingot_s4")

    event.shaped('easy_villagers:auto_trader', [
        'GGG',
        'GRG',
        'INI'
    ], {
        G: '#forge:glass_panes/colorless',
        I: 'kubejs:ml_computing_ingot',
        R: '#forge:dusts/redstone',
        N: '#forge:ingots/netherite'
    }).id('sdbf:auto_trader_s4')

    event.shaped('kubejs:anchor_shard', [
        'ABC',
        'DED',
        ' D '
    ], {
        B: Item.of('productivebees:configurable_comb', '{EntityTag:{type:"productivebees:diamond"}}').weakNBT(),
        A: 'kubejs:multifaceted_ambrosia',
        C: 'ae2things:disk_housing',
        D: 'nuclearcraft:plate_basic',
        E: '#the_bumblezone:essence_items'
    }).keepIngredient('#the_bumblezone:essence_items')
        .id('sdbf:anchor_shard_s4')

    event.recipes.thermal.smelter('2x kubejs:ml_computing_ingot', [
        'kubejs:ml_computing_ingot',
        '2x slashblade:proudsoul_crystal',
        '4x #forge:ingots/enderium'
    ])
        .energy(16384)
        .id("sdbf:ml_computing_ingot_acc_s4")

    // 圣剑系列：金纸竹光 + 大太刀 → 必胜黄金之剑（阶段四末期·空岛之下）
    event.recipes.slashblade.slashblade_shaped_recipe("slashblade:slashblade", [
        "AES",
        "GBM",
        " S "
    ], {
        "G": SlashBladeIngredient.of(
            SlashBladeRequestDefinition.newInstance()
                .name("last_smith:goldenbamboo")
                .build()
        ),
        "B": SlashBladeIngredient.of(
            SlashBladeRequestDefinition.newInstance()
                .name("last_smith:nameless_odachi")
                .build()
        ),
        "A": 'kubejs:celestial_filling_alloy_ingot',
        "E": 'sgjourney:matok',
        "M": 'kubejs:ml_computing_ingot',
        "S": 'slashblade:proudsoul_crystal'
    }, "slashblade_sendims:caliburn")
        .id("sdbf:caliburn_s4")

    // 咒王刀「御厨子」：阶段四末期，三把复杂前置均要求锻造100，并消耗最后的天狗刀匠之书。
    event.recipes.slashblade.slashblade_shaped_recipe("slashblade:slashblade", [
        "DND",
        "BTX",
        "ACQ"
    ], {
        "D": 'kubejs:delta_dust',
        "N": SlashBladeIngredient.of(
            SlashBladeRequestDefinition.newInstance()
                .name("sjap_adder:kamuy_dark")
                .refineCount(100)
                .build()
        ),
        "B": SlashBladeIngredient.of(
            SlashBladeRequestDefinition.newInstance()
                .name("sjap_adder:crimsoncherryex")
                .refineCount(100)
                .build()
        ),
        "T": 'kubejs:chaotic_truth',
        "X": SlashBladeIngredient.of(
            SlashBladeRequestDefinition.newInstance()
                .name("slashblade_addon:nihilbx")
                .refineCount(100)
                .build()
        ),
        "A": Ingredient.of(['kubejs:celestial_filling_alloy_ingot', 'kubejs:twin_ring_core']),
        "C": 'last_smith:scroll_tengu_full',
        "Q": 'slashblade:proudsoul_crystal'
    }, "slashblade_sendims:mizushi")
        .id("sdbf:mizushi_s4")

    // 六眼刀「无下限」：苍、赫分居两侧，天云「无念」为刀心。与御厨子同阶。
    let limitlessBlade = (name) => SlashBladeIngredient.of(
        SlashBladeRequestDefinition.newInstance().name(name).refineCount(100).build()
    )
    event.recipes.slashblade.slashblade_shaped_recipe("slashblade:slashblade", [
        "CGC",
        "WNF",
        "ABA"
    ], {
        "C": "slashblade:proudsoul_crystal",
        "G": Ingredient.of(["kubejs:galatic_cycle_component", 'kubejs:twin_ring_core']),
        "W": limitlessBlade("slashblade_addon:kamuy_water"),
        "N": limitlessBlade("last_smith:amagumo_munin"),
        "F": limitlessBlade("slashblade_addon:kamuy_fire"),
        "A": "kubejs:basepoint_alloy",
        "B": "kubejs:celestial_filling_alloy_ingot"
    }, "slashblade_sendims:limitless")
        .id("sdbf:limitless_s4")

    // 无名系列：雷霆 → 天罚（主世界）
    event.recipes.slashblade.slashblade_shaped_recipe("slashblade:slashblade", [
        "MQS",
        "TBV",
        "SQM"
    ], {
        "B": SlashBladeIngredient.of(
            SlashBladeRequestDefinition.newInstance()
                .name("slashblade:nameless_thunder")
                .killCount(10000)
                .proudSoul(100000)
                .refineCount(100)
                .build()
        ),
        "M": 'kubejs:ml_computing_ingot',
        "Q": 'darkerdepths:forsaken_bronze_scrap',
        "S": 'slashblade:proudsoul_crystal',
        "T": 'minecraft:totem_of_undying',
        "V": 'cataclysm:void_core'
    }, "slashblade:nameless_judgement")
        .id("sdbf:nameless_judgement_s4")

    event.recipes.slashblade.slashblade_shaped_recipe("slashblade:slashblade", [
        "EBE",
        "KAD",
        "ECE"
    ], {
        "A": "minecraft:diamond_block", // 钻石块 (Diamond Block)
        "E": 'kubejs:ml_computing_ingot',
        "C": "minecraft:obsidian",     // 黑曜石 (Obsidian)
        "B": "minecraft:glowstone",
        "D": SlashBladeIngredient.of(
            SlashBladeRequestDefinition.newInstance()
                .name("foxextra:foxex_white")
                .killCount(10000)             // 要求：1000 击杀 (Kill Count)
                .proudSoul(100000)            // 要求：30000 耀魂 (Proud Soul)
                .refineCount(100)             // 要求：20 锻造 (Refine Count)
                .build()
        ),
        "K": SlashBladeIngredient.of(
            SlashBladeRequestDefinition.newInstance()
                .name("foxextra:foxex_black")
                .killCount(10000)             // 要求：1000 击杀 (Kill Count)
                .proudSoul(100000)            // 要求：30000 耀魂 (Proud Soul)
                .refineCount(100)             // 要求：20 锻造 (Refine Count)
                .build()
        )
    }, "foxextra:foxexfinal")
        .id("sdbf:foxexfinal_s4")

    event.recipes.slashblade.slashblade_shaped_recipe("slashblade:slashblade", [
        "BZB",
        "XWY",
        "CDC"
    ], {
        "B": 'kubejs:storm_hydrogen_crystal',
        "C": "minecraft:netherite_ingot",           // 下界合金锭
        "D": "minecraft:totem_of_undying",          // 不死图腾
        "W": SlashBladeIngredient.of(
            SlashBladeRequestDefinition.newInstance()
                .name("slashblade_addon:nihilex")
                .killCount(5000)                        // 要求：3000 击杀 (Kill Count)
                .proudSoul(50000)                       // 要求：30000 耀魂 (Proud Soul)
                .refineCount(100)                        // 要求：20 锻造 (Refine Count)
                .build()
        ),
        "X": SlashBladeIngredient.of(
            SlashBladeRequestDefinition.newInstance()
                .name("last_smith:hakurouken_nether")
                .killCount(5000)                        // 要求：3000 击杀 (Kill Count)
                .proudSoul(50000)                       // 要求：30000 耀魂 (Proud Soul)
                .refineCount(100)                        // 要求：20 锻造 (Refine Count)
                .build()
        ),
        "Y": SlashBladeIngredient.of(
            SlashBladeRequestDefinition.newInstance()
                .name("last_smith:roukanken_nether")
                .killCount(20000)                        // 要求：3000 击杀 (Kill Count)
                .proudSoul(150000)                       // 要求：30000 耀魂 (Proud Soul)
                .refineCount(100)                        // 要求：20 锻造 (Refine Count)
                .build()
        ),
        "Z": SlashBladeIngredient.of(
            SlashBladeRequestDefinition.newInstance()
                .name("slashblade:rivers_of_blood")
                .killCount(5000)                        // 要求：3000 击杀 (Kill Count)
                .proudSoul(50000)                       // 要求：30000 耀魂 (Proud Soul)
                .refineCount(50)                        // 要求：20 锻造 (Refine Count)
                .build()
        )
    }, "sjap_adder:nihilulex")
        .id("sdbf:nihilulex_s4")

    event.recipes.slashblade.slashblade_shaped_recipe("slashblade:slashblade", [
        "BWC",
        "XYZ",
        "DAE"
    ], {
        "A": 'sgjourney:classic_stargate_ring_block',
        "B": '#forge:storage_blocks/invar',
        "C": '#forge:storage_blocks/lumium',
        "D": '#forge:storage_blocks/signalum',
        "E": '#forge:storage_blocks/enderium',
        "W": SlashBladeIngredient.of(
            SlashBladeRequestDefinition.newInstance()
                .name("slashblade_addon:kamuy_none")
                .killCount(5000)                     // 要求：500 击杀 (Kill Count)
                .proudSoul(50000)                    // 要求：5000 耀魂 (Proud Soul)
                .refineCount(100)                    // 要求：20 锻造 (Refine Count)
                .build()
        ),
        "X": SlashBladeIngredient.of(
            SlashBladeRequestDefinition.newInstance()
                .name("last_smith:roukanken")
                .killCount(10000)                     // 要求：500 击杀 (Kill Count)
                .proudSoul(80000)                    // 要求：5000 耀魂 (Proud Soul)
                .refineCount(50)                    // 要求：20 锻造 (Refine Count)
                .build()
        ),
        "Y": SlashBladeIngredient.of(
            SlashBladeRequestDefinition.newInstance()
                .name("last_smith:oboro_muramasa")
                .killCount(10000)                     // 要求：500 击杀 (Kill Count)
                .proudSoul(80000)                    // 要求：5000 耀魂 (Proud Soul)
                .refineCount(50)                    // 要求：20 锻造 (Refine Count)
                .build()
        ),
        "Z": SlashBladeIngredient.of(
            SlashBladeRequestDefinition.newInstance()
                .name("slashblade_addon:green_mist")
                .killCount(5000)                     // 要求：500 击杀 (Kill Count)
                .proudSoul(10000)                    // 要求：5000 耀魂 (Proud Soul)
                .refineCount(50)                    // 要求：20 锻造 (Refine Count)
                .build()
        ),
    }, "slashblade_addon:kamuy_lightning")
        .id("sdbf:kamuy_lightning_s4")

    event.recipes.slashblade.slashblade_shaped_recipe("slashblade:slashblade", [
        "CAC",
        "BWE",
        "XYZ"
    ], {
        "A": 'sgjourney:crystal_base',
        "B": "minecraft:sculk_sensor",                // 潜声传感器 (Sculk Sensor)
        "C": "minecraft:echo_shard",                  // 回响碎片 (Echo Shard)
        "E": "minecraft:calibrated_sculk_sensor",     // 校准潜声传感器 (Calibrated Sculk Sensor)
        "W": SlashBladeIngredient.of(
            SlashBladeRequestDefinition.newInstance()
                .name("slashblade_addon:kamuy_none")
                .killCount(5000)                     // 要求：500 击杀 (Kill Count)
                .proudSoul(50000)                    // 要求：5000 耀魂 (Proud Soul)
                .refineCount(100)                    // 要求：20 锻造 (Refine Count)
                .build()
        ),
        "X": SlashBladeIngredient.of(
            SlashBladeRequestDefinition.newInstance()
                .name("slashblade:hand_of_malenia")
                .killCount(5000)                           // 要求：500 击杀 (Kill Count)
                .proudSoul(50000)                          // 要求：5000 耀魂 (Proud Soul)
                .refineCount(50)                          // 要求：20 锻造 (Refine Count)
                .build()
        ),
        "Y": SlashBladeIngredient.of(
            SlashBladeRequestDefinition.newInstance()
                .name("last_smith:yamato_neo")
                .killCount(5000)                           // 要求：500 击杀 (Kill Count)
                .proudSoul(50000)                          // 要求：5000 耀魂 (Proud Soul)
                .refineCount(50)                          // 要求：20 锻造 (Refine Count)
                .build()
        ),
        "Z": SlashBladeIngredient.of(
            SlashBladeRequestDefinition.newInstance()
                .name("slashblade:ssa_raye")
                .killCount(5000)                           // 要求：500 击杀 (Kill Count)
                .proudSoul(50000)                          // 要求：5000 耀魂 (Proud Soul)
                .refineCount(50)                          // 要求：20 锻造 (Refine Count)
                .build()
        ),
    }, "sjap_adder:kamuy_dark")
        .id("sdbf:kamuy_dark_s4")

})
