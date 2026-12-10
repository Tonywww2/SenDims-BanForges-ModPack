// Confluence 接入 P5：黄蜂领域的飞翔之魂，开箱获得（docs/development/Confluence-饰品与掉落-2026-12-09.md）。
// 黄蜂领域里的箱子（任何结构的箱子、木桶等）30% 出 1～3 个；竞技场胜利奖励必得 5～10 个。
LootJS.modifiers(event => {
    event.addLootTypeModifier(LootType.CHEST)
        .anyDimension('the_bumblezone:the_bumblezone')
        .pool(p => {
            p.randomChance(0.3);
            p.addLoot(LootEntry.of('confluence:soul_of_flight')
                .customFunction({ function: 'minecraft:set_count', count: { type: 'minecraft:uniform', min: 1, max: 3 } }));
        });

    event.addLootTableModifier(/^the_bumblezone:gameplay\/rewards\/.*_arena_victory$/)
        .addLoot(LootEntry.of('confluence:soul_of_flight')
            .customFunction({ function: 'minecraft:set_count', count: { type: 'minecraft:uniform', min: 5, max: 10 } }));
});
