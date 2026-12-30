// priority: 10
// 星界宝石系统的物品：填充物、徽章、加工剂、强化剂与两种容器。
StartupEvents.registry('item', event => {
    event.create('astral_gem_filler').maxStackSize(1).rarity('epic').modelJson({
        parent: 'minecraft:item/generated',
        textures: { layer0: 'deeprealm_4th:item/magic_gem' },
        // 按宝石编号换成原宝石的模型，编号由 SenDims 写入 sdbf_astral:prototype
        overrides: Object.keys(ASTRAL_GEMS).map(number => ({
            predicate: { 'sdbf_astral:prototype': number / 100 },
            model: ASTRAL_GEMS[number][0].replace(':', ':item/')
        }))
    });
    event.create('astral_gem_badge').maxStackSize(1).rarity('epic').texture('deeprealm_4th:item/warrior_medal');
    ['agent_low', 'agent_mid', 'agent_high', 'cleanser', 'shaper', 'purifier', 'polisher'].forEach(name => {
        event.create('astral_gem_' + name);
    });

    // X 可以放填充物，. 是关闭的格子
    event.createCustom('kubejs:astral_rune', () => AstralContainers.create(6, 6, [
        'XXXXXX',
        'XXXXXX',
        'XXXXXX',
        'XXXXXX',
        'XXXXXX',
        'XXXXXX'
    ]));
    event.createCustom('kubejs:astral_frame', () => AstralContainers.create(10, 8, [
        '....XX....',
        '....XX....',
        'XXXXXXXXXX',
        '...XXXX...',
        '...XXXX...',
        'XXXXXXXXXX',
        '....XX....',
        '....XX....'
    ]));
});

// 深境四层自带的三枚勋章由徽章取代
['warrior_medal', 'wayfarer_medal', 'warden_medal'].forEach(id => AstralFillers.disable('deeprealm_4th:' + id));
