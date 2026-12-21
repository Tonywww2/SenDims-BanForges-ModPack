// priority: 300
let $WorldAccess = Java.loadClass('com.tonywww.slashblade_sendims.events.WorldAccess');
let PLAYER_Y = $WorldAccess.SPAWN_Y;
let OVERWORLD_STAGE = $WorldAccess.STAGE;
let TARGET_DIM = 'minecraft:overworld';

let getLevelSpawnPoint = level => {
    let data = level.getLevelData();
    return [data.getXSpawn(), data.getYSpawn(), data.getZSpawn()];
};

PlayerEvents.loggedIn(event => {
    if (!event.player.isFake()) event.player.tell('Wellcome! ');
});

ItemEvents.rightClicked('kubejs:anchor_shard', event => {
    let player = event.player;

    if (!player || (player.isFake && player.isFake())) return;
    if (player.getOffHandItem() == 'minecraft:quartz') {
        player.stages.remove(OVERWORLD_STAGE);
        player.tell(Text.of("???").obfuscated());
        return;
    }

    if (player.stages.has(OVERWORLD_STAGE)) return;

    let item = event.item;

    player.stages.add(OVERWORLD_STAGE);
    player.cooldowns.addCooldown(item, 20);
    player.tell(Text.translatable("info.kubejs.overworld_allowed").aqua());

    item.shrink(1);
    if (global.sdbfAchievementAnchorUnlocked) global.sdbfAchievementAnchorUnlocked(player);

})

BlockEvents.rightClicked('minecraft:beacon', event => {
    if (event.item != 'botania:gaia_ingot') return;
    if (event.level.dimensionKey == TARGET_DIM && event.player.stages.has(OVERWORLD_STAGE)) return;

    event.player.tell(Text.translatable('info.kubejs.gaia_ritual_disallowed'));
    event.cancel();
});
