// 望舒空港全部箱子的神秘战利品，规则见 docs/relics/wangshu.md「神秘战利品」。
// 每箱判定一次，按档位 Ⅰ～Ⅴ 取命中率，命中给 1～2 件；中庭补给桶按 Ⅰ 档。
let MOON_PORT_MYSTERY_CHANCES = [0.001, 0.002, 0.004, 0.007, 0.01];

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

LootJS.modifiers(event => {
    let entries = MOON_PORT_MYSTERY_LOOT.map(id => LootEntry.of(id).withWeight(4));
    entries.push(LootEntry.of('#kubejs:yakuman_certificates').withWeight(1));

    MOON_PORT_MYSTERY_CHANCES.forEach((chance, i) => {
        let tables = ['passenger', 'maintenance', 'cargo', 'security', 'science', 'power']
            .map(kind => `sdbf:chests/mega/port/${kind}/${i + 1}`);
        if (i == 0) tables.push('sdbf:chests/mega/port/supply');

        event.addLootTableModifier(tables).pool(p => {
            p.randomChance(chance);
            p.addWeightedLoot([1, 2], true, entries);
            p.modifyLoot('umapyoi:uma_factor_item', megaUmaWill);
        });
    });
});
