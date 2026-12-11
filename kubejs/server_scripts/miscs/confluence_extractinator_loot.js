// Confluence 接入 P4e：提炼机只从箱子获得，去掉钓鱼宝匣（木匣、珍珠木匣）里的提炼机。
LootJS.modifiers(event => {
    event.addLootTableModifier("confluence:gameplay/crate/wooden_crate", "confluence:gameplay/crate/pearlwood_crate")
        .removeLoot("confluence:extractinator");

    // 主世界地下（原版废弃矿井、地牢）和深境一层建筑的箱子，每个箱子 10% 出 1 台。
    event.addLootTableModifier(
        "minecraft:chests/abandoned_mineshaft",
        "minecraft:chests/simple_dungeon",
        "sdbf:deep_realm_1/structures/amethyst_geode",
        "sdbf:deep_realm_1/structures/deep_dark_temple",
        "sdbf:deep_realm_1/structures/dinosaur",
        "sdbf:deep_realm_1/structures/knuckle_trap",
        "sdbf:deep_realm_1/structures/sulfide_huts")
        .randomChance(0.1)
        .addLoot("confluence:extractinator");
});
