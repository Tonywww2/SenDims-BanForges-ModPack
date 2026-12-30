// 跟随原有的中央、侧室奖励一起领取。背包不足时，SenDims 保留整份奖励供下次领取。
let MEGA_CORE_MATERIALS = {
    well: 'kubejs:echo_resonator',
    port: 'kubejs:avionics',
    tide: 'kubejs:tidal_abacus',
    rain: 'kubejs:isotope_capsule',
    wax: 'kubejs:crown_metal',
    ring: 'kubejs:twin_ring_core',
    dock: 'kubejs:stillwater_core'
};

// 望舒空港支线 ID 对应 [搜索点，终场队长] 的节点下标，从 0 开始。
let MEGA_PORT_MATERIAL_NODES = {
    t1_crescent: [1, 5],
    t2_link_restart: [4, 5],
    tower_blind_sector: [3, 4],
    freight_twin_shops: [3, 6],
    assembly_engine_swap: [4, 6],
    works_flame_trench: [3, 4],
    rescue_overhaul: [3, 6],
    power_oxygen_plant: [3, 4]
};

SBSDEvents.megaMaterial(event => {
    let site = String(event.site);
    let encounter = String(event.encounter);
    if (encounter == 'core' || encounter == 'bonus') {
        let material = MEGA_CORE_MATERIALS[site];
        if (material) event.addLoot(Item.of(material, site == 'dock' && encounter == 'core' ? 2 : 1));
        return;
    }

    if (site != 'port') return;
    let nodes = MEGA_PORT_MATERIAL_NODES[String(event.route)];
    if (!nodes) return;
    if (encounter == 'search' && event.slot == nodes[0]) event.addLoot(Item.of('kubejs:cabin_panel', 2));
    if (encounter == 'captain' && event.slot == nodes[1]) event.addLoot(Item.of('kubejs:gimbal'));
});
