// priority: -1000

// Remove equipment drops too, including husks that existed before the loot-table change.
// Do not affect player death inventories or manual item drops.
EntityEvents.drops(event => {
    if (event.entity.isPlayer()) return;
    for (let drop of event.getDrops()) {
        if (String(drop.getItem().getId()) === 'artifacts:vampiric_glove') {
            drop.setItem(Item.of('minecraft:air'));
        }
    }
});
