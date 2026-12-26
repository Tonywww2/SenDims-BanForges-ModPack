// Confluence 接入 P2：从所有战利品表（含宝藏袋、宝匣、箱子、敌怪掉落、钓鱼）里去掉主包移除的 Confluence 物品，以及战利品表写死的已移除附魔的附魔书。
// 附魔移除清单见 config/quark-common.toml 的 "Enchantments To Begone"。
LootJS.modifiers(event => {
    let removed = new Set(global.confluenceRemovedItems);
    let begone = Java.loadClass('org.violetmoon.quark.content.experimental.module.EnchantmentsBegoneModule').enchantmentsToBegone;
    event.addLootTableModifier(/.*/)
        .removeLoot(ItemFilter.custom(stack => {
            let id = String(stack.getId());
            return removed.has(id) || (id === 'minecraft:enchanted_book' && Object.keys(stack.enchantments).some(key => begone.contains(key)));
        }));
});
