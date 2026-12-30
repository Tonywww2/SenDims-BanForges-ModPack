ServerEvents.tags("item", event => {
    // 平成之梦退出小花标签以禁用噬魂炖菜，仍可用作普通花。
    event.add('minecraft:flowers', 'botania:heisei_dream');
    global.confluenceHealingPotions.forEach(id => event.remove('c:potions', id));

    // 这些武器还能从实体代码直接掉落，由 SenDims 在汇流追加掉落后过滤。
    let directDrops = new Set(['confluence:terraprisma', 'confluence:kaleidoscope',
        'confluence:bloody_machete', 'confluence:bladed_glove']);
    global.confluenceRemovedItems.forEach(id => {
        if (directDrops.has(id)) event.add('sdbf:disabled_confluence_drops', id);
    });

    // 展开嵌套标签后过滤，确保通过 #forge:ores_in_ground/stone 引入的矿石也被移除。
    let excludedBoonDrops = new Set([
        'sgjourney:naquadah_ore',
        'sgjourney:naquadria_ore',
        'sgjourney:trinium_ore'
    ]);
    let boonDrops = event.get('apotheosis:boon_drops');
    let allowedBoonDrops = [];
    boonDrops.getObjectIds().forEach(id => {
        let itemId = String(id);
        if (!excludedBoonDrops.has(itemId)) allowedBoonDrops.push(itemId);
    });
    boonDrops.removeAll();
    boonDrops.add(allowedBoonDrops);

    // event.removeAll('twilightforest:portal/activator')

    // event.add('twilightforest:portal/activator',
    //     'minecraft:nether_star'
    // )

    // NuclearCraft 1.2.36 的钚燃料再处理配方（HEP/LEP-239、HEP/LEP-241 及 TRISO 变体共 8 个）
    // 输出 #forge:dusts/americium/242，但模组没有定义这个标签；空标签会让配方被判为不完整而丢弃。
    event.add("forge:dusts/americium/242", "nuclearcraft:americium_242")

    event.add("itemfilters:check_nbt", [
        "slashblade:slashblade",
        'slashblade_sendims:structure_quill'

    ])

    event.add("slashblade_sendims:the_nectar_quest_items", [
        "the_bumblezone:essence_calming",
        "the_bumblezone:essence_radiance",
        "the_bumblezone:essence_continuity",
        "the_bumblezone:essence_knowing",
        "the_bumblezone:essence_life",
        "the_bumblezone:essence_raging",
        "the_bumblezone:essence_of_the_bees"

    ])

    event.add("slashblade_sendims:blessing_petals_items", [
        '#minecraft:music_discs'

    ])

    event.add('elder_bosses:malenia_offerings', [
        'kubejs:corrupted_crystalotus'
    ])

    // TODO 证章强化材料
    // 0-1
    event.add('slashblade_sendims:drc_rank_material_1',
        "cataclysm:witherite_ingot",
        "twilightforest:naga_scale",
        "deep_aether:skyjade"

    )
    // 1-2
    event.add('slashblade_sendims:drc_rank_material_2',
        "ad_astra:energizer",
        "twilightforest:giant_obsidian",
        "integrateddynamics:delay",
        "ad_astra:solar_panel"

    )
    // 2-3
    event.add('slashblade_sendims:drc_rank_material_3',
        "cataclysm:void_core",
        "botania:terrasteel_ingot",
        "ad_astra:calorite_sliding_door"

    )
    // 3-4
    event.add('slashblade_sendims:drc_rank_material_4',
        "kubejs:galatic_cycle_component",           // 星空循环组件
        "kubejs:ml_computing_ingot",
        "kubejs:radiation_components",

    )
    // 4-5
    event.add('slashblade_sendims:drc_rank_material_5',
        "kubejs:storm_hydrogen_crystal",
        "deeprealm_4th:star_slurry",
        "block_factorys_bosses:sandworm_gauntlet"

    )

    // 阶段0
    event.add("slashblade_sendims:drc_health_material_0", [
        '#forge:ingots/desh',               // 戴斯
        '#forge:gems/diamond',              // 钻石
        '#forge:rods/blaze',                // 烈焰棒
        'ae2:calculation_processor',        // 运算处理器
        'deep_aether:metal_mixture',                   // 天晶混合
        "slashblade_sendims:blood_jade"
    ])
    event.add("slashblade_sendims:drc_damage_material_0", [
        '#forge:gems/ambrosium',          // 神能晶
        'yungscavebiomes:rare_ice',       // 魔幻冰
        '#forge:ingots/ironwood',         // 铁木锭
        'minecraft:ghast_tear',           // 恶魂泪
        "minecraft:wither_skeleton_skull",          // 凋零头
        "slashblade_sendims:blood_marrow"
    ])

    // 阶段1
    event.add("slashblade_sendims:drc_health_material_1", [
        "minecraft:netherite_ingot",                // 下界合金锭
        'ad_astra:cryo_freezer',
        'twilightforest:alpha_yeti_fur',
        'twilightforest:knightmetal_ring',
        "undergarden:utherium_crystal",                         // 御腐水晶
        "undergarden:cloggrum_ingot",                           // 厄瑟锭
        "midnight:ebonite",                                     // 黯铁
        "undergarden:froststeel_ingot",                         // 霜钢
        "cyclic:sprout_seed",                                   // 魔豆

    ])
    event.add("slashblade_sendims:drc_damage_material_1", [
        'twilightforest:carminite',          // 砷铅铁 (砷铅铁矿石)
        "midnight:corrupted_pearl",                 // 腐化珍珠
        "midnight:nagrilite_ingot",                 // 夜冥锭
        "#forge:ingots/calorite",                   // 耐热金属
        "midnight:dark_pearl",                      // 黑暗珍珠
        "#forge:ingots/ostrum"
      ])

    // 阶段2
    event.add("slashblade_sendims:drc_health_material_2", [
        "cataclysm:koboleton_bone",                             // 骸龙之骨
        "kubejs:mysterious_alkali_crystal",         // 神秘碱晶
        "midnight:virilux",                         // 幽光
        "nuclearcraft:magnesium_ingot",                 // 镁锭
        "kubejs:bizarre_matter_dust",                   // 奇异物质尘
        "the_bumblezone:redstone_honey_web",            // 红石蜜蜂网
        "enderio:end_steel_ingot",                      // 末地钢
        "undergarden:forgotten_ingot",                   // 遗忆锭
        "kubejs:menril-silicon_sic_sic_cmc_ingot"               // menril-silicon_sic_sic_cmc_ingot

    ])
    event.add("slashblade_sendims:drc_damage_material_2", [
        "slashblade:proudsoul_sphere",
        "cataclysm:ancient_metal_ingot",             // 远古金属锭
        "nuclearcraft:thorium_ingot",              // 钍锭
        "nuclearcraft:lithium_ingot",              // 锂锭
        "undergarden:regalium_crystal",            // 贵豪
        "integrateddynamics:logic_director",       // 逻辑导向

    ])

    // 阶段3
    event.add("slashblade_sendims:drc_health_material_3", [
        "kubejs:multifaceted_ambrosia",                 // 多面蜜酒
        "kubejs:saturn_ring_alloy_ingot",          // 土星环合金锭
        "kubejs:chaotic_truth",                    // 混沌真理
        "kubejs:alpha_dust",                       // alpha
        "enderio:end_steel_block",
        "nuclearcraft:xenorium_298",
        "tetra:dragon_sinew",
        "slashblade:proudsoul_crystal",
        
    ])
    event.add("slashblade_sendims:drc_damage_material_3", [
        "cataclysm:essence_of_the_storm",          // 风暴精华
        "kubejs:titan-ii_composite_ingot",         // 泰坦二型复合锭
        "kubejs:ancient_soul",                     // 古代灵魂
        "draconicevolution:draconium_core"
    ])

    // 阶段4
    event.add("slashblade_sendims:drc_health_material_4", [
        "darkerdepths:forsaken_bronze_ingot",
        'apotheosis:mythic_material',
        "sgjourney:unity_shard",
        "sgjourney:trinium_block",
        "titan_moon:cryo_alloy_ingot"
    ])
    event.add("slashblade_sendims:drc_damage_material_4", [
        "kubejs:basepoint_alloy",                  // 奇点合金
        "kubejs:radiation_components",              // 辐射零件组
        "draconicevolution:small_chaos_frag",
        "titan_moon:bio_battery"
    ])

    // 阶段5
    event.add("slashblade_sendims:drc_health_material_5", [
        "titan_moon:cryo_alloy_ingot",
        "kubejs:omni_aether_01"
    ])
    event.add("slashblade_sendims:drc_damage_material_5", [
        "titan_moon:bio_battery", 
        "draconicevolution:small_chaos_frag",
        "slashblade_sendims:soul_crystal_cluster",
        "elder_bosses:gate_fragment"
    ])

    // 终焉城堡的四色符文碎片，转色配方用（docs/development/终焉城堡内容设计-2026-11-18.md 5.2）
    event.add('kubejs:castle_rune_shards', [
        'kubejs:castle_rune_shard_yellow',
        'kubejs:castle_rune_shard_blue',
        'kubejs:castle_rune_shard_pink',
        'kubejs:castle_rune_shard_violet'
    ])


})
