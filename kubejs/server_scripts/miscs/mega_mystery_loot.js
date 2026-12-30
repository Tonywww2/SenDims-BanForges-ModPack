// priority: 10
// 望舒空港与其他六座巨构共用守卫战利品抽取和马娘因子生成逻辑。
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

// 六座巨构的中央守卫。SenDims 在有效击杀后先核销固定名单，再发放战利品。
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

// 旧大厅与片区宝箱中的四选一饰品，按巨构单独维护。
let MEGA_GUARD_CHARMS = {
    well: ['artifacts:night_vision_goggles', 'artifacts:lucky_scarf', 'confluence:hunting_totem', 'terra_curio:ancient_chisel'],
    tide: ['artifacts:aqua_dashers', 'artifacts:snorkel', 'confluence:nazar', 'terra_curio:frog_leg'],
    rain: ['artifacts:antidote_vessel', 'artifacts:cross_necklace', 'confluence:adhesive_bandage', 'terra_curio:bezoar'],
    wax: ['artifacts:antidote_vessel', 'artifacts:thorn_pendant', 'confluence:medicated_bandage', 'terra_curio:life_form_analyzer'],
    ring: ['artifacts:flame_pendant', 'artifacts:shock_pendant', 'confluence:armor_bracing', 'terra_curio:lava_charm'],
    dock: ['artifacts:snowshoes', 'artifacts:steadfast_spikes', 'confluence:reflective_shades', 'terra_curio:hand_warmer']
};

// 单个证书标签只占一张票。命中标签后再从当前数据包的所有证书中抽一张。
let megaGuardStack = (event, entry) => {
    if (entry == 'umapyoi:uma_factor_item') return megaUmaWill(Item.of(entry));
    if (entry.startsWith('#')) {
        let items = [];
        for (let id of Ingredient.of(entry).itemIds) items.push(String(id));
        return items.length > 0 ? Item.of(items[event.nextInt(items.length)]) : null;
    }
    let parts = entry.split('x ');
    return parts.length == 2 ? Item.of(parts[1], Number(parts[0])) : Item.of(entry);
};

let megaGuardTickets = entries => {
    let tickets = [];
    entries.forEach(id => tickets.push(id, id, id, id));
    return tickets;
};

let megaGuardDraw = (event, tickets) => {
    let draws = 1 + event.nextInt(2);
    let pool = tickets;
    for (let i = 0; i < draws && pool.length > 0; i++) {
        let pick = pool[event.nextInt(pool.length)];
        let stack = megaGuardStack(event, pick);
        if (stack) event.addLoot(stack);
        if (i + 1 < draws) pool = pool.filter(id => id != pick);
    }
};

let MEGA_HALL_TICKETS = {};
Object.keys(MEGA_HALL_STOCK).forEach(site => {
    let tickets = megaGuardTickets(MEGA_HALL_STOCK[site].concat(['apotheosis:mythic_material', 'umapyoi:uma_factor_item']));
    if (['wax', 'ring', 'dock'].includes(site)) tickets.push('#kubejs:yakuman_certificates');
    if (site == 'dock') tickets.push('slashblade:proudsoul_trapezohedron');
    MEGA_HALL_TICKETS[site] = tickets;
});

SBSDEvents.megaGuardLoot(event => {
    let site = String(event.site);
    let charms = MEGA_GUARD_CHARMS[site];
    if (!charms) return;
    let encounter = String(event.encounter);
    let chance;
    if (encounter == 'hall') {
        // 每座中央区前两次正式精英或首领击杀，独立抽取神秘奖励和饰品。
        if (event.nextInt(100) < 2) megaGuardDraw(event, MEGA_HALL_TICKETS[site]);
        chance = 20;
    } else if (encounter == 'elite') {
        chance = 10;
    } else if (encounter == 'vault') {
        // 只计片区终场第二波的队长，按本座实际击杀顺序计算。
        chance = event.rank == 1 ? 100 : event.rank == 3 ? 50 : 25;
    } else return;
    if (event.nextInt(100) < chance) event.addLoot(Item.of(charms[event.nextInt(charms.length)]));
});

// 独立结算正式守卫的专属材料，保留原饰品和神秘奖励的随机序列。
let MEGA_GUARD_MATERIALS = {
    well: 'kubejs:sounding_quartz',
    tide: 'kubejs:tidal_cell',
    rain: 'kubejs:decay_couple',
    wax: 'kubejs:wing_reed',
    ring: 'kubejs:pressure_accumulator',
    dock: 'kubejs:cryo_vane'
};

SBSDEvents.megaMaterial(event => {
    let material = MEGA_GUARD_MATERIALS[String(event.site)];
    if (!material) return;
    let encounter = String(event.encounter);
    if (encounter != 'hall' && encounter != 'elite' && encounter != 'vault') return;

    // SenDims 只派发前两次中央有效击杀。片区按第二波队长的有效击杀顺序计数。
    let guaranteed = encounter == 'hall' || (encounter == 'vault' && (event.rank == 1 || event.rank == 3));
    if (guaranteed || event.nextInt(4) == 0) event.addLoot(Item.of(material));
});
