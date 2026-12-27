// 玩家侧的减伤、SE 触发、女巫抗性和全局 bypass 标签都沿用各自原有规则。
// 分类只决定怪物受到的魔抗倍率和本次护甲结算。优先级为真伤、元素、魔法。
ServerEvents.tags('damage_type', event => {
    event.add('sdbf:true_damage', 'slashblade_sendims:true_damage');
    event.add('sdbf:magic_damage', [
        'minecraft:magic', 'minecraft:indirect_magic',
        'confluence_magic_lib:magical_projectile', 'confluence_magic_lib:polar_mark',
        'apotheosis:psychic'
    ]);
    // 仅限装备附加伤害，不包含环境火焰、岩浆和冻伤。
    event.add('sdbf:elemental_damage', [
        'attributeslib:fire_damage', 'attributeslib:cold_damage', 'attributeslib:detonation'
    ]);
});
