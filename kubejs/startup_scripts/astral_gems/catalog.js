// priority: 40
// 星界宝石目录。编号: [物品, 阶级, α、β、γ、δ 各自的徽章]
// 阶级 low、mid、high 决定至少要用哪一阶加工剂。
// 徽章写作 '主属性 分数>属性'，可以有多条加成；主属性占徽章效率的 70%。
// 分数：S 力量、G 敏捷、I 智力、C 体质、P 感知、M 魔力，相加用 +。属性简称见 balance.js。
// 作为填充物的规则在 SenDims 的 astralgem/GemRules.java，说明文字在 assets/sdbf_astral/lang/zh_cn.json。
let ASTRAL_GEMS = {
    // 粗制绿宝石
    1: ['tetra:pristine_emerald', 'low', 'purity C>max_health', 'size C>healing_received'],
    // 粗制青金石
    2: ['tetra:pristine_lapis', 'low', 'polish I>experience_gained', 'purity I>magic_penetration'],
    // 粗制钻石
    3: ['tetra:pristine_diamond', 'low', 'purity G>armor_pierce', 'size S>armor_shred'],
    // 石英
    4: ['minecraft:quartz', 'low', 'polish P>experience_gained', 'purity M>magic_penetration'],
    // 粗制紫水晶
    5: ['tetra:pristine_amethyst', 'low', 'purity G+M>crit_chance', 'size G+M>crit_damage'],
    // 海晶砂粒
    6: ['minecraft:prismarine_crystals', 'low',
        'purity P>healing_received', 'polish M>cold_damage', 'size C>healing_received M>cold_damage'],
    // 充能赛特斯石英水晶
    7: ['ae2:charged_certus_quartz_crystal', 'low',
        'polish P>experience_gained', 'size P>crit_chance', 'purity G+M>crit_damage'],
    // 福鲁伊克斯水晶
    8: ['ae2:fluix_crystal', 'low',
        'purity G+M>slashblade_damage', 'size I>frenzy_damage', 'polish M>fire_damage M>cold_damage'],
    // 魔力钻石
    9: ['botania:mana_diamond', 'mid', 'purity M>magic_penetration', 'size M>cold_damage', 'polish M>frenzy_damage'],
    // 龙石
    10: ['botania:dragonstone', 'high', 'purity S>crit_damage', 'size S>frenzy_damage', 'polish S>slashblade_damage'],
    // 穹玉晶石
    11: ['deep_aether:skyjade', 'low', 'polish G>crit_chance', 'purity C>healing_received'],
    // 脉冲水晶
    12: ['enderio:pulsating_crystal', 'mid', 'polish P>experience_gained', 'polish P>crit_chance'],
    // 振动水晶
    13: ['enderio:vibrant_crystal', 'mid', 'polish S>slashblade_damage', 'purity I>crit_damage'],
    // 末影水晶
    14: ['enderio:ender_crystal', 'mid', 'polish G>armor_pierce', 'size M>magic_penetration'],
    // 诱引水晶
    15: ['enderio:enticing_crystal', 'mid',
        'purity P>experience_gained', 'polish P>healing_received', 'purity I>experience_gained'],
    // 天气水晶
    16: ['enderio:weather_crystal', 'mid',
        'polish P>experience_gained', 'polish M>cold_damage', 'size M>fire_damage'],
    // 预知水晶
    17: ['enderio:prescient_crystal', 'mid', 'polish I>crit_damage', 'size I>frenzy_damage'],
    // 砷化硼
    18: ['nuclearcraft:boron_arsenide_gem', 'mid', 'purity C>max_health', 'size S>fire_damage'],
    // 方氟钾石
    19: ['nuclearcraft:carobbiite_gem', 'mid',
        'purity I>magic_penetration', 'polish I>frenzy_damage', 'purity P>experience_gained'],
    // 氟盐
    20: ['nuclearcraft:villiaumite_gem', 'mid', 'purity I+M>magic_penetration', 'size P>healing_received'],
    // 氟石
    21: ['nuclearcraft:fluorite_gem', 'mid',
        'purity P>experience_gained', 'polish I+M>fire_damage I+M>cold_damage', 'size P>magic_penetration'],
    // 菱锰
    22: ['nuclearcraft:rhodochrosite_gem', 'mid',
        'purity C>max_health', 'polish C>healing_received', 'size I>frenzy_damage'],
    // 六方氮化硼
    23: ['nuclearcraft:boron_nitride_gem', 'mid',
        'purity C>armor_shred', 'polish C>max_health', 'size S>slashblade_damage'],
    // 紫晶石
    24: ['aether:zanite_gemstone', 'low', 'purity S>attack_damage', 'polish S>crit_damage'],
    // 砷铅铁矿石
    25: ['twilightforest:carminite', 'low',
        'purity M>fire_damage', 'polish M>fire_damage M>cold_damage', 'size M>frenzy_damage'],
    // 磷灰石
    26: ['thermal:apatite', 'low', 'purity C>healing_received', 'size P>experience_gained'],
    // 朱砂
    27: ['thermal:cinnabar', 'low', 'purity M>frenzy_damage', 'purity M>fire_damage'],
    // 硝石
    28: ['thermal:niter', 'low', 'polish S>armor_shred', 'size M>fire_damage'],
    // 红宝石
    29: ['thermal:ruby', 'low', 'purity S>attack_damage', 'polish M>crit_damage', 'size M>fire_damage'],
    // 蓝宝石
    30: ['thermal:sapphire', 'low', 'purity I>crit_damage', 'polish M>cold_damage', 'size I>magic_penetration'],
    // 充能红石
    31: ['appflux:charged_redstone', 'low', 'purity I>magic_penetration', 'size G+I>experience_gained'],
    // 豆腐宝石
    32: ['tofucraft:tofugem', 'low', 'purity C>healing_received', 'size C>max_health'],
    // 毛豆宝石
    33: ['tofucraft:zundaruby', 'low', 'purity G>crit_chance', 'size G>crit_damage'],
    // 泪宝石
    34: ['cataclysm:lacrima', 'high',
        'polish M>frenzy_damage', 'purity I>slashblade_damage', 'size C>max_health C>healing_received',
        'size S>attack_damage S>armor_shred']
};

AstralGems.catalog(ASTRAL_GEMS);
