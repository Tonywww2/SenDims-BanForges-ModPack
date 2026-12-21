// priority: 54

let $AchievementRules = Java.loadClass('com.tonywww.slashblade_sendims.api.achievement.AchievementRules');
let $AchievementTemplateData = Java.loadClass('de.melanx.skyblockbuilder.data.TemplateData');
let achievementBook = sdbfAchievementDefinitions;
let achievementProgressKey = 'sdbf_achievements';
let achievementRules = new $AchievementRules(JSON.stringify(achievementBook));
let achievementObserves = (kind, target, dimension) => achievementRules.observes(kind, target, dimension);

let achievementRealPlayer = player => player && player.isPlayer() && !player.level.isClientSide()
    && global.isRealDifficultyPlayer(player) && !player.isSpectator();
let achievementDimension = player => String(player.level.dimension);
let achievementCompound = (tag, key) => $AchievementRules.child(tag, key);
let achievementPlayerState = (server, uuid) => achievementCompound(
    achievementCompound(server.persistentData, achievementProgressKey), String(uuid)
);
let achievementIslands = server => achievementCompound(server.persistentData, 'sdbf_achievement_islands');
// 管理员可以更改后续建岛模板，世界开局只取第一次加载的选择。
let achievementInitialIsland = server => {
    let islands = achievementIslands(server);
    if (!islands.contains('initialTemplate')) {
        let template = $AchievementTemplateData.get(server.getLevel('minecraft:overworld')).getConfiguredTemplate();
        islands.putString('initialTemplate', String(template.getName()));
    }
    return String(islands.getString('initialTemplate'));
};
let achievementInitialize = player => achievementRules.initialize(
    player, achievementPlayerState(player.server, player.uuid), achievementInitialIsland(player.server)
);
let achievementSync = (player, state) => player.sendData('sdbf_achievements', achievementRules.packet(player, state));
let achievementRecord = (player, kind, target, dimension) => {
    if (!achievementRealPlayer(player)) return;
    let state = achievementInitialize(player);
    if (achievementRules.record(player, state, kind, target, dimension || achievementDimension(player), difficultyRules)) {
        achievementSync(player, state);
    }
};

global.sdbfAchievementDifficultyLocked = (player, level) => {
    if (!achievementRealPlayer(player)) return;
    let state = achievementInitialize(player);
    if (achievementRules.earlyLock(player, state, level)) achievementSync(player, state);
};
global.sdbfAchievementAnchorUnlocked = player => achievementRecord(player, 'signal', 'anchor_unlocked');
