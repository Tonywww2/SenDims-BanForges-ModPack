// priority: 30
// 星界宝石的全部数值。效率 = 三维相对上限（大小 500、纯度 200、抛光 100）的加权和，主属性占 70%。
AstralGems.balance({
    // 填充物公式的参数，全部规则共用
    rules: {
        producerBase: 1000,     // 产出类的产分，再乘效率
        readerBase: 50,         // 转换类、放大类自带的基础分，再乘效率
        multiplier: 2,          // 转换类、放大类的倍率，再乘效率
        K: 100,                 // “每有 100 分额外 +100%”里的 100
        step: 1.4,              // 每满足一次条件的倍率
        boost: 1.5,             // 满足单个条件（夜晚、晴天、腾空、潜行）的倍率
        bonus: 0.5,             // 随进度提高的加成上限
        target: 0.6,            // 进度的目标值，各规则含义见 overrides
        levelScale: 30,         // 2α 的经验等级刻度
        periodTicks: 1200,      // 12α、12β 的周期，刻
        matchSensitivity: 4,    // 数值接近类加成随差距衰减的速度
        share: 0.25,            // 拆分成两种分数时，第一种的最低占比
        maxShare: 0.75,         // 与最高占比
        lowHealth: 0.3,         // 29α、29γ 的低生命线
        healthWidth: 0.2,       // 29γ 由体质过渡到魔力的生命区间
        powerBase: 1,           // 30β 的指数下限
        powerLimit: 2           // 与上限，随效率趋近
    },
    // 与上面不同的规则，写作 编号:字母
    overrides: {
        '2:alpha': { bonus: 0.35 },
        '8:alpha': { share: 0.5 },
        '10:alpha': { target: 3 },                  // 拔刀剑伤害系数
        '10:beta': { target: 50 },                  // 盔甲穿透
        '18:alpha': { target: 130 },                // 火焰伤害与寒冰伤害之和
        '25:alpha': { target: 130 },                // 火焰伤害
        '25:beta': { target: 130 },                 // 火焰伤害、寒冰伤害各自
        '25:gamma': { target: 0.5 },                // 癫火伤害
        '26:alpha': { target: 1.5 },                // 受到治疗倍率
        '29:beta': { target: 1200 },                // 攻击力
        '29:gamma': { share: 0.1, maxShare: 1 }
    },
    // 徽章加成 = coefficient × ln(1 + 分数 ÷ scoreScale) × 效率修正 × 属性系数；有两条加成时每条再乘 multiFactor
    // 效率修正 = (ln(1 + 效率) ÷ ln(1 + referenceEfficiency)) ^ efficiencyPower
    badge: { coefficient: 0.10, scoreScale: 1000, referenceEfficiency: 0.4, efficiencyPower: 0.5, multiFactor: 0.65 },
    // 属性简称: [属性 ID, multiply 总量乘算或 add 直接相加, 系数]
    attributes: {
        attack_damage: ['minecraft:generic.attack_damage', 'multiply', 1],
        slashblade_damage: ['slashblade:slashblade_damage', 'multiply', 1],
        max_health: ['minecraft:generic.max_health', 'multiply', 1],
        healing_received: ['attributeslib:healing_received', 'multiply', 1],
        experience_gained: ['attributeslib:experience_gained', 'multiply', 1],
        frenzy_damage: ['slashblade_sendims:frenzy_damage', 'add', 1],
        crit_chance: ['attributeslib:crit_chance', 'add', 1],
        crit_damage: ['attributeslib:crit_damage', 'add', 1],
        armor_shred: ['attributeslib:armor_shred', 'add', 0.4],
        armor_pierce: ['attributeslib:armor_pierce', 'add', 240],
        magic_penetration: ['slashblade_sendims:magic_penetration', 'add', 100],
        fire_damage: ['attributeslib:fire_damage', 'add', 1300],
        cold_damage: ['attributeslib:cold_damage', 'add', 1300]
    }
});
