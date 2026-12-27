// priority: 10
// 与望舒空港共用满级马娘因子生成规则。两类箱子的概率和奖池分别维护。
let MEGA_BLUE_FACTORS = ['speed', 'stamina', 'strength', 'guts', 'wisdom'];
let MEGA_RED_FACTORS = ['physique', 'telent', 'memory', 'actions'];
let MEGA_WHITE_FACTORS = ['speed', 'stamina', 'strength', 'guts', 'wisdom', 'telent', 'actions'];

let megaPickFactors = (names, count) => {
    let rest = names.slice();
    let picked = [];
    while (picked.length < count) picked.push(rest.splice(Math.floor(Math.random() * rest.length), 1)[0]);
    return picked;
};

// 马娘的意志：随机一种满级蓝因子、一种满级红因子、三种不重复的满级白因子
let megaUmaWill = stack => stack.withNBT({
    name: 'umapyoi:common_uma',
    factors: [
        { factor: `umapyoi:${megaPickFactors(MEGA_BLUE_FACTORS, 1)[0]}_factor`, level: NBT.i(5) },
        { factor: `umapyoi:${megaPickFactors(MEGA_RED_FACTORS, 1)[0]}_factor`, level: NBT.i(3) }
    ].concat(megaPickFactors(MEGA_WHITE_FACTORS, 3)
        .map(name => ({ factor: `umapyoi:white_${name}_factor`, level: NBT.i(5) })))
});

// 六座巨构的大厅补给。只认表名，不读取玩家、任务、装备或开箱方式。
// 同一行的数量是一份。每个常规候选权重 4，役满之证整组和船坞限定各占 1。
let MEGA_HALL_STOCK = {
    well: [
        '4x slashblade:proudsoul_ingot', 'slashblade:proudsoul_sphere',
        'ae2:cell_component_16k', 'appflux:core_4k',
        'terra_curio:goblin_tech', 'terra_curio:gps'
    ],
    tide: [
        '2x slashblade:proudsoul_sphere', '2x last_smith:sakura_sphere',
        '6x last_smith:sakura_steel_ingot', 'ae2:cell_component_64k',
        'terra_curio:fish_finder', 'slashblade_sendims:principle_of_sword_arts'
    ],
    rain: [
        'slashblade:proudsoul_crystal', '3x slashblade:proudsoul_sphere',
        '3x kubejs:charged_soul_filter', 'appflux:core_16k',
        'confluence:charm_of_myths', 'terra_curio:ankh_charm'
    ],
    wax: [
        '2x slashblade:proudsoul_crystal', '4x last_smith:sakura_sphere',
        '3x productivebees:draconic_chunk', '6x kubejs:condensed_proudsoul_cake',
        'productivebees:upgrade_simulator', 'productivebees:upgrade_productivity_2'
    ],
    ring: [
        '3x slashblade:proudsoul_crystal', '4x kubejs:compressed_proudsoul_cake',
        '4x pneumaticcraft:speed_upgrade', 'appflux:core_64k',
        'ae2:cell_component_256k', 'slashblade_sendims:principle_of_sword_arts'
    ],
    dock: [
        '4x slashblade:proudsoul_crystal', '6x kubejs:compressed_proudsoul_cake',
        'ae2:cell_component_256k', 'appflux:core_256k',
        'terra_curio:frostspark_boots', 'terra_curio:arctic_diving_gear'
    ]
};

LootJS.modifiers(event => {
    Object.keys(MEGA_HALL_STOCK).forEach(site => {
        let tickets = [];
        MEGA_HALL_STOCK[site].concat(['apotheosis:mythic_material', 'umapyoi:uma_factor_item'])
            .forEach(id => tickets.push(id, id, id, id));
        if (['wax', 'ring', 'dock'].includes(site)) tickets.push('#kubejs:yakuman_certificates');
        if (site == 'dock') tickets.push('slashblade:proudsoul_trapezohedron');

        event.addLootTableModifier(`sdbf:chests/mega/${site}/supply`)
            .randomChance(0.02)
            .apply(ctx => {
                let random = ctx.getRandom();
                let draws = 1 + random.nextInt(2);
                let pool = tickets;
                for (let i = 0; i < draws; i++) {
                    let pick = pool[random.nextInt(pool.length)];
                    ctx.addLoot(LootEntry.of(pick == 'umapyoi:uma_factor_item'
                        ? megaUmaWill(Item.of(pick)) : pick));
                    // 删去本项的全部权重再抽第二份，不修改共享数组。
                    if (i + 1 < draws) pool = pool.filter(id => id != pick);
                }
            });
    });
});
