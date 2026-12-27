// priority: 125
// 仅在重载时生成。四项数组为均衡模板的攻、血、甲、魔抗，单个数字只覆盖攻击。
// 仍会应用阶段系数、随机浮动和个人难度。
// 同一维度内先列具体群系或 #群系标签，最后用 * 兜底。不配置的怪、区域沿用原表。
let buildEnemyEncounters = () => {
    let rows = [];
    let ordinary = [typeA, typeB, typeC, typeD, typeSlime, typeGuardian, typeEnderman];
    let field = ['minecraft:zombie', 'minecraft:zombie_villager', 'minecraft:skeleton',
        'minecraft:spider', 'minecraft:cave_spider', 'minecraft:creeper', 'minecraft:witch',
        'minecraft:slime', 'minecraft:enderman', 'minecraft:drowned', 'minecraft:stray'];
    let add = (dimension, area, ids, target) => {
        let stage = dimensionStages.get(dimension);
        let base = typeA[stage];
        let attackOnly = typeof target === 'number';
        let targetAttack = attackOnly ? target : target[0];
        let mobs = {};
        ids.forEach(id => {
            let template = mobTypes.get(id);
            if (ordinary.indexOf(template) < 0 || twilightRegionTypes.has(id)) return;
            let v = template[stage];
            // 沿用已实装的职业比例（包括末影人的独立修正）和魔抗差值，史莱姆固定魔抗不动。
            let stats = v.slice();
            stats[0] = Math.round(v[0] * targetAttack / base[0]);
            if (!attackOnly) {
                stats[1] = Math.round(v[1] * target[1] / base[1]);
                stats[2] = Math.round(v[2] * target[2] / base[2]);
                if (template !== typeSlime) stats[3] = v[3] + target[3] - base[3];
            }
            mobs[id] = stats;
        });
        rows.push({dimension: dimension, area: area, mobs: mobs});
        return mobs;
    };

    // 深一入口位于 Y285。只给上层洞窟及三种地表群系的野怪保留 2 甲入门档。
    let upperCaves = [
        'cavernous:crystal_caves', 'cavernous:tropical_caves', 'cavernous:painted_caves',
        'cavernous:marble_caves', 'cavernous:desert_caves', 'cavernous:icy_caves', 'cavernous:marshy_caves',
        'sdbf:deep_realm_1/corruption_surface', 'sdbf:deep_realm_1/crimson_surface', 'sdbf:deep_realm_1/jungle_surface'
    ];
    let caveField = field.concat([
        'confluence:spore_skeleton', 'confluence:spore_zombie', 'confluence:hat_spore_zombie',
        'confluence:spore_bat', 'confluence:ghost', 'confluence:demon_eye',
        'confluence:decayeder', 'confluence:devourer', 'confluence:eater_of_souls', 'confluence:corruptor',
        'confluence:corrupt_slime', 'confluence:slimer', 'confluence:blood_crawler', 'confluence:bloody_spore',
        'confluence:crimera', 'confluence:face_monster', 'confluence:crimslime', 'confluence:herpling',
        'confluence:blood_feeder', 'confluence:hornet', 'confluence:moss_hornet', 'confluence:jungle_creeper',
        'confluence:jungle_bat', 'confluence:giant_flying_fox', 'confluence:giant_tortoise',
        'confluence:man_eater', 'confluence:snatcher', 'confluence:piranha', 'confluence:arapaima', 'confluence:derpling'
    ]);
    upperCaves.forEach(area => add('sdbf:deep_realm_level_1', area, caveField, [8, 45, 2, 0]));

    // 深一之后的第一批敌人。暮色后续分区和天境地牢不动。
    add('twilightforest:twilight_forest', '*', field.concat([
        'twilightforest:death_tome', 'twilightforest:wraith', 'twilightforest:kobold',
        'twilightforest:redcap', 'twilightforest:redcap_sapper', 'twilightforest:fire_beetle',
        'twilightforest:adherent', 'twilightforest:skeleton_druid', 'twilightforest:harbinger_cube'
    ]), [13, 95, 3, 10]);
    add('aether:the_aether', '*', ['aether:aechor_plant', 'aether:blue_swet', 'aether:golden_swet',
        'ancient_aether:festive_swet', 'aether:cockatrice', 'aether:zephyr', 'deep_aether:venomite'
    ], [13, 95, 3, 10]);
    add('ad_astra:moon', '*', ['ad_astra:star_crawler', 'ad_astra:corrupted_lunarian'], [13, 95, 3, 10]);
    add('minecraft:the_nether', '*', ['minecraft:piglin', 'minecraft:zombified_piglin', 'minecraft:hoglin',
        'minecraft:magma_cube', 'quark:foxhound', 'quark:wraith'
    ], [27, 170, 6, 10]);
    add('minecraft:the_nether', '*', ['confluence:hell_bat', 'confluence:lava_slime',
        'confluence:demon', 'confluence:voodoo_demon', 'confluence:fire_imp'
    ], 27);

    // 暮色+天境可直接进入深二。SenDims 已移除汇流的困难世界额外增幅，此处无需再除以 1.5。
    let sea = 'sdbf:deep_realm_level_2';
    let wildlife = field.concat([
        'confluence:spore_skeleton', 'confluence:spore_zombie', 'confluence:hat_spore_zombie',
        'confluence:granite_elemental', 'confluence:spore_bat', 'confluence:possessed_armor',
        'confluence:pixie', 'confluence:unicorn', 'confluence:gastropod', 'confluence:chaos_elemental',
        'confluence:luminous_slime', 'confluence:illuminant_bat', 'confluence:flying_fish',
        'confluence:arapaima', 'confluence:piranha', 'confluence:shark', 'confluence:green_jellyfish',
        'confluence:pink_jellyfish', 'confluence:blue_jellyfish'
    ]);
    // 从暮色雪原和天境直达时，按上一阶段的甲接第一击。食人鱼仍保留脆皮模板的高攻击。
    let roots = add(sea, 'sdbf:world_tree_roots', wildlife, [43, 350, 8, 15]);
    // 保留入口重甲怪的定位。N0 浮动中点按 11 点整数甲结算。
    roots['confluence:granite_elemental'][2] = 13;
    add(sea, 'sdbf:world_tree_shallows', wildlife, [48, 425, 11, 18]);
    add(sea, 'sdbf:world_tree_depths', wildlife, [62, 565, 15, 20]);
    add(sea, 'sdbf:world_tree_hallow_roots', wildlife, [51, 445, 11, 18]);
    add(sea, 'sdbf:world_tree_hallow_shallows', wildlife, [60, 535, 14, 20]);
    add(sea, 'sdbf:world_tree_hallow_depths', wildlife, [76, 745, 18, 22]);

    // 金星、水星和深二共用档位，但前往这些星球的装备门槛更高。
    let planets = ['ad_astra:pygro', 'ad_astra:zombified_pygro', 'ad_astra:mogler',
        'ad_astra:zombified_mogler', 'ad_astra:sulfur_creeper'];
    add('ad_astra:venus', '*', planets, [64, 550, 17, 20]);
    add('ad_astra:mercury', '*', planets, [71, 550, 17, 20]);
    // 水星三角洲自然生成的是岩浆怪，攻击结算还会加 2 点。
    add('ad_astra:mercury', '*', ['minecraft:magma_cube'], 71);
    add('midnight:the_midnight', '*', ['midnight:rifter', 'midnight:nightshade', 'midnight:slink',
        'midnight:nightstag', 'midnight:nova', 'midnight:stinger', 'midnight:crystal_bug'
    ], [102, 990, 30, 22]);
    // 深园的催化剂需要午夜材料。遗忆守卫及其地牢守军沿用原档。
    add('undergarden:undergarden', '*', ['undergarden:rotbeast', 'undergarden:rotling',
        'undergarden:rotwalker', 'undergarden:sploogie', 'undergarden:nargoyle',
        'undergarden:muncher', 'undergarden:scintling', 'nuclearcraft:feral_ghoul'
    ], 128);

    // 末地主岛优先削减成群末影人的血量，外岛和深四其它分支保留进阶空间。
    add('minecraft:the_end', 'minecraft:the_end', ['minecraft:enderman', 'minecraft:endermite'], [180, 2100, 53, 24]);
    add('minecraft:the_end', '*', ['minecraft:enderman', 'minecraft:endermite', 'minecraft:shulker'], [200, 2900, 60, 24]);

    // 末地之后两条探索路线都可能先走。保留飞龙、卫城、蜂后及试炼专属实体的原档。
    add('sdbf:asteroid_belt', '*', ['minecraft:zombie', 'minecraft:spider', 'minecraft:cave_spider',
        'confluence:demon_eye', 'confluence:meteor_head', 'confluence:wandering_eye_fish'
    ], 264);
    add('the_bumblezone:the_bumblezone', '*', ['minecraft:slime', 'minecraft:spider',
        'minecraft:cave_spider', 'minecraft:phantom', 'minecraft:enderman',
        'the_bumblezone:honey_slime', 'the_bumblezone:variant_bee'
    ], 390);

    add('deeprealm_4th:fourth_layer', '#deeprealm_4th:region/temperate_tropical', field, [1050, 24300, 315, 28]);
    return rows;
};
