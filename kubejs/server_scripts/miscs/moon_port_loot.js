// 望舒空港每场战斗只给固定队长一次抽取机会。普通战斗 2%，支线终场和中央终场 3%。
// 外围 193 场普通战斗和 68 场终场合计平均命中 5.9 次，接近旧版整座箱子的产量。
// 役满之证的权重是其他每一项的 25%
let MOON_PORT_MYSTERY_LOOT = [
    'slashblade:proudsoul_sphere',
    '5x slashblade:proudsoul_ingot',
    'apotheosis:mythic_material',
    'umapyoi:uma_factor_item',
    'terra_curio:fish_finder',
    'terra_curio:goblin_tech',
    'terra_curio:rek_3000',
    'terra_curio:gps',
    'ae2:cell_component_64k',
    'appflux:core_16k',
    'productivebees:upgrade_simulator',
    'productivebees:draconic_chunk',
    'slashblade_sendims:principle_of_sword_arts'
];

let MOON_PORT_GUARD_TICKETS = megaGuardTickets(MOON_PORT_MYSTERY_LOOT);
MOON_PORT_GUARD_TICKETS.push('#kubejs:yakuman_certificates');

SBSDEvents.megaGuardLoot(event => {
    if (String(event.site) != 'port') return;
    let encounter = String(event.encounter);
    let chance = encounter == 'finale' ? 3 : encounter == 'combat' ? 2 : 0;
    if (event.nextInt(100) < chance) megaGuardDraw(event, MOON_PORT_GUARD_TICKETS);
});
