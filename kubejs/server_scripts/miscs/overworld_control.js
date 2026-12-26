// priority: 300
let $WorldAccess = Java.loadClass('com.tonywww.slashblade_sendims.events.WorldAccess');
// 仅供敌人属性表引用阶段 ID。主世界屏障及锚之碎片交互由 SenDims 处理。
let OVERWORLD_STAGE = $WorldAccess.STAGE;

// 独立的返程传送门仍通往主世界公共出生点上空。
let PLAYER_Y = $WorldAccess.SPAWN_Y;
let getLevelSpawnPoint = level => {
    let data = level.getLevelData();
    return [data.getXSpawn(), data.getYSpawn(), data.getZSpawn()];
};

PlayerEvents.loggedIn(event => {
    if (!event.player.isFake()) event.player.tell('Wellcome! ');
});
