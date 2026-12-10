// Confluence 接入 P4e：提炼机只从箱子获得，去掉钓鱼宝匣（木匣、珍珠木匣）里的提炼机。
LootJS.modifiers(event => {
    event.addLootTableModifier("confluence:gameplay/crate/wooden_crate", "confluence:gameplay/crate/pearlwood_crate")
        .removeLoot("confluence:extractinator");
});
