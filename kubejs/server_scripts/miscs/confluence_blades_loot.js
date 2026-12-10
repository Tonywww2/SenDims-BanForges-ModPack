// priority: 1
// Confluence 接入 P9：汇流系列拔刀剑的掉落。在 Confluence 原来掉落同名武器的位置换成对应的拔刀剑。
// 这四件武器在 P2 被列入移除清单，替换要在 confluence_removed_loot.js 之前执行（priority 更高），否则会先被移除。
LootJS.modifiers(event => {
    let blade = id => getBladeStack(Utils.server.registryAccess(), id);

    // 星怒：天岛宝箱、天空匣、天蓝匣
    event.addLootTableModifier(/^confluence:(chests\/heaven_islands_chests_\d+|gameplay\/crate\/(sky|azure)_crate)$/)
        .modifyLoot('confluence:starfury', stack => blade('slashblade_sendims:cf_starfury'));

    // 村正：地牢的上锁金箱、钓鱼得到的金锁盒
    event.addLootTableModifier(/^confluence:(chests\/dungeon_golden_chest(_muramasa)?|gameplay\/crate\/golden_lock_box)$/)
        .modifyLoot('confluence:muramasa', stack => blade('slashblade_sendims:cf_muramasa'));

    // 养蜂人：蜂王宝藏袋
    event.addLootTableModifier(/^confluence:treasure_bag\/queen_bee\/.+$/)
        .modifyLoot('confluence:bee_keeper', stack => blade('slashblade_sendims:cf_bee_keeper'));

    // 毁灭刃：血肉墙、血肉山宝藏袋
    event.addLootTableModifier(/^confluence:treasure_bag\/(wall|hill)_of_flesh\/.+$/)
        .modifyLoot('confluence:breaker_blade', stack => blade('slashblade_sendims:cf_breaker_blade'));
});
