// Confluence 接入 P2：从所有战利品表（含宝藏袋、宝匣、箱子、敌怪掉落、钓鱼）里去掉主包移除的 Confluence 物品。
LootJS.modifiers(event => {
    let removed = new Set(global.confluenceRemovedItems);
    event.addLootTableModifier(/.*/)
        .removeLoot(ItemFilter.custom(stack => removed.has(String(stack.getId()))));
});
