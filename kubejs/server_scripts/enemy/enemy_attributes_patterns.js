// priority: 200

let diffLevelPrefix = "dl_";
let health = "minecraft:generic.max_health"
let attack = "minecraft:generic.attack_damage"
let armor = "minecraft:generic.armor"
let magic_resist = "slashblade_sendims:magic_resistance"
let frenzy_resistance = "slashblade_sendims:frenzy_resistance"
// 攻击， 生命， 护甲， 魔抗
/**
 * 均衡模板
 */
let typeA = {
    isBoss: false,
    "0_1": [4, 20, 2, 0],

    "1_1": [8, 42, 3, 0],
    "1_2": [15.5, 120, 4, 10],
    "1_3": [32, 200, 7, 10],
    "1_4": [47, 285, 12, 15],

    "2_1": [87, 780, 22, 20],
    "2_2": [145, 1100, 40, 22],
    "2_3": [215, 3750, 68, 24],

    "3_1": [325, 4250, 98, 25],
    "3_2": [460, 7300, 145, 26],
    "3_3": [700, 12000, 205, 27],

    "4_1": [945, 16400, 305, 28],
    "4_2": [1200, 32300, 450, 30]
};
/**
 * 均衡模板 EX1
 */
let typeAEX1 = {
    isBoss: false,
    "0_1": [8, 42, 3, 0],

    "1_1": [15.5, 120, 4, 10],
    "1_2": [32, 200, 7, 10],
    "1_3": [47, 285, 12, 15],
    "1_4": [87, 780, 22, 20],

    "2_1": [145, 1100, 40, 22],
    "2_2": [215, 3750, 68, 24],
    "2_3": [325, 4250, 98, 25],

    "3_1": [460, 7300, 145, 26],
    "3_2": [700, 12000, 205, 27],
    "3_3": [945, 16400, 305, 28],

    "4_1": [1200, 32300, 450, 30],
    "4_2": [1600, 63000, 530, 32]
};
/**
 * 均衡模板 EX2
 */
let typeAEX2 = {
    isBoss: false,
    "0_1": [12, 120, 4, 5],

    "1_1": [24, 200, 6, 10],
    "1_2": [36, 285, 10, 15],
    "1_3": [65, 780, 19, 18],
    "1_4": [116, 1100, 34, 22],

    "2_1": [180, 3750, 58, 24],
    "2_2": [270, 4250, 86, 25],
    "2_3": [393, 7300, 126, 26],

    "3_1": [580, 12000, 181, 27],
    "3_2": [823, 16400, 268, 28],
    "3_3": [1073, 32700, 405, 30],

    "4_1": [1400, 63000, 500, 32],
    "4_2": [1750, 92000, 580, 35]
};

// 每个职业保留单独的甲值曲线；低档位避免四舍五入后轻甲与均衡甲完全相同。
let deriveTemplate = (baseTemplate, isBoss, mults, adds) => {
    let result = { isBoss: isBoss };
    for (let key in baseTemplate) {
        if (key !== "isBoss") {
            let v = baseTemplate[key];
            let armorRatio = Array.isArray(mults[2]) ? mults[2][Number(key.charAt(0))] : mults[2];
            result[key] = [
                Math.round(v[0] * mults[0] + adds[0]),
                Math.round(v[1] * mults[1] + adds[1]),
                Math.round(v[2] * armorRatio + adds[2]),
                Math.round(v[3] * mults[3] + adds[3])
            ];
        }
    }
    return result;
}

/**
 * 脆皮模板
 */
let typeB = deriveTemplate(typeA,
    false,
    [1.2, 0.5, [0.5, 0.5, 0.5, 0.55, 0.55], 1],
    [0, 0, 0, 10]
);

/**·
 * 坦克模板
 */
let typeC = deriveTemplate(typeA,
    false,
    [0.8, 1.8, [0.8, 0.8, 0.8, 0.85, 0.85], 1],
    [0, 0, 0, 10]
);

/**
 * 重甲模板
 */
let typeD = deriveTemplate(typeA,
    false,
    [0.9, 0.9, [1.5, 1.5, 1.4, 1.3, 1.25], 1],
    [0, 0, 0, -10]
);

/**
 * 史莱姆模板
 */
let typeSlime = deriveTemplate(typeA,
    false,
    [0.9, 1, 0.5, 0],
    [0, 0, 0, -10]
);

/**
 * 中立/默认模板
 */
let type0 = deriveTemplate(typeA,
    false,
    [0.6, 0.8, 0.4, 1],
    [0, 0, 0, 0]
);

/**·
 * 坦克模板 EX2
 */
let typeCEX2 = deriveTemplate(typeAEX2,
    false,
    [0.8, 1.8, [0.8, 0.8, 0.8, 0.85, 0.85], 1],
    [0, 0, 0, 10]
);

/**
 * 精英怪模板
 */
let typeAE = deriveTemplate(typeA,
    true,
    [1.15, 4, 1, 1],
    [0, 0, 0, 20]
);

/**
 * BOSS1
 */
let bossType1 = deriveTemplate(typeA,
    true,
    [1.15, 12, 1, 1],
    [0, 0, 0, 20]
);

/**
 * BOSS2
 */
let bossType2 = deriveTemplate(typeA,
    true,
    [1.1, 20, 1.1, 1],
    [0, 0, 0, 25]
);

/**
 * BOSS3
 */
let bossType3 = deriveTemplate(typeA,
    true,
    [1.1, 25, 1.0, 1],
    [0, 0, 0, 30]
);

/**
 * BOSS4
 */
let bossType4 = deriveTemplate(typeA,
    true,
    [1.2, 30, 1.0, 1],
    [0, 0, 0, 35]
);

/**
 * BOSS1Weak
 */
let bossType1W = deriveTemplate(typeA,
    true,
    [1.15, 3, 1, 1],
    [0, 0, 0, 10]
);

/**
 * BOSS EX1
 */
let bossType1EX1 = deriveTemplate(typeAEX1,
    true,
    [1.15, 6, 1, 1],
    [0, 0, 0, 20]
);

/**
 * BOSS EX2
 */
let bossType2EX2 = deriveTemplate(typeAEX2,
    true,
    [1.1, 9, 1.1, 1],
    [0, 0, 0, 25]
);
/**
 * BOSS 九头蛇
 */
let bossTypeHydra = deriveTemplate(typeAEX2,
    true,
    [1.1, 3, 0, 1],
    [0, 0, 0, 5]
);
/**
 * BOSS 九头蛇（均衡基准）：暮色分区表用，形状同 bossTypeHydra。九头蛇只有张开的嘴吃全额伤害，其余部位只吃 1/8，
 * 所以生命只取 3 倍。基准改为均衡模板，强度由档位偏移决定。
 */
let bossTypeHydraA = deriveTemplate(typeA,
    true,
    [1.1, 3, 0, 1],
    [0, 0, 0, 10]
);
/**
 * BOSS 雪怪王
 */
let bossTypeAlphaYeti = deriveTemplate(typeAEX2,
    true,
    [0.7, 3, 0.4, 1],
    [0, 0, 0, 20]
);
/**
 * BOSS 末影龙
 */
let bossTypeDragon = deriveTemplate(bossType2,
    true,
    [1, 1, 0.8, 1],
    [0, 0, 0, 0]
);
/**
 * BOSS 盖亚
 */
let bossTypeGaia = deriveTemplate(bossType2,
    true,
    [1, 1.25, 1, 1],
    [0, 0, 0, 10]
);

/**·
 * 末影人模板
 */
let typeEnderman = deriveTemplate(typeC,
    false,
    [1.0, 1.0, 1.0, 1.0],
    [0, 0, 0, 0]
);

typeEnderman["2_3"][0] = typeEnderman["2_3"][0] * 0.95
typeEnderman["2_3"][2] = typeEnderman["2_3"][2] * 0.75

/**·
 * 鱼雷模板
 */
let typeGuardian = deriveTemplate(typeA,
    false,
    [0.5, 1.0, 1.0, 1.0],
    [0, 0, 0, 0]
);
/**·
 * 宇宙水晶模板
 */
let typeCosmicCrystal = deriveTemplate(typeA,
    false,
    [1.0, 0.1, 0.0, 1.0],
    [0, 0, 0, 0]
);


// 攻击， 生命， 护甲，魔抗
let additionalStageScale = {
    "0_1": [1, 1, 1, 1],

    "1_1": [1, 1, 1, 1],
    "1_2": [1, 1, 1, 1],
    "1_3": [1, 1, 1, 1],
    "1_4": [1, 1, 1, 1],

    "2_1": [1, 1.0, 1, 1],
    "2_2": [1, 0.95, 1, 1],
    "2_3": [0.9, 0.85, 1, 1],

    "3_1": [1, 0.95, 1, 1],
    "3_2": [1, 1.0, 1, 1],
    "3_3": [1, 1.1, 1, 1],

    "4_1": [0.9, 1.25, 1, 1],
    "4_2": [0.9, 1.4, 1, 1]
}

let hpFloat = 0.15;
let atkFloat = 0.025;
let armorFloat = 0.05;
/**
 * 维度对应的难度等级
 */
let dimensionStages = new Map([
    ["tofucraft:tofu_world", "0_1"],

    ["sdbf:deep_realm_level_1", "1_1"],

    ["twilightforest:twilight_forest", "1_2"],
    ["aether:the_aether", "1_2"],
    ["ad_astra:moon", "1_2"],

    ["minecraft:the_nether", "1_3"],

    ["ad_astra:mars", "1_4"],

    ["sdbf:deep_realm_level_2", "2_1"],
    ["ad_astra:venus", "2_1"],
    ["ad_astra:mercury", "2_1"],

    ["midnight:the_midnight", "2_2"],
    ["undergarden:undergarden", "2_2"],

    ["minecraft:the_end", "2_3"],

    ["sdbf:asteroid_belt", "3_1"],

    ["the_bumblezone:the_bumblezone", "3_2"],

    ["slashblade_sendims:saturn_ring", "3_3"],
    ["sdbf:inside_the_end", "3_3"],
    ["minecraft:overworld", "0_1"], // Special

    ["sgjourney:abydos", "3_3"],
    ["sgjourney:athos", "3_3"],
    ["sgjourney:cavum_tenebrae", "3_3"],
    ["sgjourney:chulak", "3_3"],
    ["sgjourney:destiny", "3_3"],
    ["sgjourney:lantea", "3_3"],
    ["sgjourney:rima", "3_3"],
    ["sgjourney:tollan", "3_3"],
    ["sgjourney:unitas", "3_3"],

    ["titan_moon:titan", "4_1"],
    ["ad_astra:glacio", "4_1"],

    ["deeprealm_4th:fourth_layer", "4_2"]

]);

/**
 * 阶段顺序：档位偏移按这个顺序插值
 */
let stageOrder = ["0_1", "1_1", "1_2", "1_3", "1_4", "2_1", "2_2", "2_3", "3_1", "3_2", "3_3", "4_1", "4_2"];

// 按 stageOrder 排列。普通怪的魔抗在模板中定义，首领和精英的魔抗、癫火抗性独立计算。
// 第五列保留旧版癫火抵抗的计算基准，避免魔抗调整同时改动癫火。
let eliteMagic = [15, 20, 30, 35, 40, 50, 55, 60, 65, 70, 75, 80, 85];
let bossMagic =  [20, 25, 35, 40, 45, 55, 60, 65, 70, 75, 80, 85, 90];
let majorMagic = [25, 30, 40, 45, 50, 60, 65, 70, 75, 80, 85, 90, 90];
let frenzyBase = [0, 0, 10, 10, 20, 35, 35, 40, 45, 45, 50, 50, 55];
let frenzyEX1 =  [0, 10, 10, 20, 35, 35, 40, 45, 45, 50, 50, 55, 55];
let frenzyEX2 =  [5, 10, 15, 25, 35, 35, 45, 45, 50, 50, 55, 55, 60];
let setBossDefense = (template, curve, frenzy, extra) => {
    stageOrder.forEach((stage, i) => {
        template[stage][3] = curve[i];
        template[stage][4] = frenzy[i] + extra;
    });
};
setBossDefense(typeAE, eliteMagic, frenzyBase, 20);
setBossDefense(bossType1W, eliteMagic, frenzyBase, 10);
setBossDefense(bossType1, bossMagic, frenzyBase, 20);
setBossDefense(bossType2, majorMagic, frenzyBase, 25);
setBossDefense(bossType3, majorMagic, frenzyBase, 30);
setBossDefense(bossType4, majorMagic, frenzyBase, 35);
setBossDefense(bossType1EX1, bossMagic, frenzyEX1, 20);
setBossDefense(bossType2EX2, majorMagic, frenzyEX2, 25);
setBossDefense(bossTypeHydra, majorMagic, frenzyEX2, 5);
setBossDefense(bossTypeHydraA, majorMagic, frenzyBase, 10);
setBossDefense(bossTypeAlphaYeti, majorMagic, frenzyEX2, 25);
setBossDefense(bossTypeDragon, majorMagic, frenzyBase, 25);
setBossDefense(bossTypeGaia, majorMagic, frenzyBase, 35);
// 终战专用模板。深四的普通怪上调到 450 甲，终战群体和分身按 390 甲处理。
bossType4["4_2"][2] = 390;
let enemyMagicOverrides = {
    'cataclysm:the_leviathan': 60, 'block_factorys_bosses:kraken': 55,
    'elder_bosses:malenia': 65, 'minecraft:ender_dragon': 70, 'cataclysm:ender_guardian': 70,
    'cataclysm:scylla': 75, 'block_factorys_bosses:sandworm': 85,
    'dog:devourer_head': 90, 'dog:devourer_segment': 90, 'dog:devourer_tail': 90,
    'titan_moon:native_ice_worm': 85, 'elder_bosses:mounted_trial': 90,
    'elder_bosses:promised_consort': 90, 'elder_bosses:promised_consort_clone': 90
};

/**
 * 维度特殊规则：
 * stageID / normalDifficulty / activateDifficulty：玩家有该阶段时用 activateDifficulty，否则用 normalDifficulty（只有主世界用）。
 * confluenceHardmodeDifficulty：Confluence 进入困难模式后，该维度新生成的怪难度最低按这一档算（Confluence 接入 P4a）。
 */
let dimensionSpecialRule = new Map([
    ["minecraft:overworld", {
        stageID: OVERWORLD_STAGE,
        normalDifficulty: "0_1",
        activateDifficulty: "3_3",
        confluenceHardmodeDifficulty: "1_3"
    }],
    ["tofucraft:tofu_world", { confluenceHardmodeDifficulty: "1_3" }],
    ["sdbf:deep_realm_level_1", { confluenceHardmodeDifficulty: "1_3" }],
    ["twilightforest:twilight_forest", { confluenceHardmodeDifficulty: "1_3" }],
    ["aether:the_aether", { confluenceHardmodeDifficulty: "1_3" }],
    ["ad_astra:moon", { confluenceHardmodeDifficulty: "1_3" }]
]);

