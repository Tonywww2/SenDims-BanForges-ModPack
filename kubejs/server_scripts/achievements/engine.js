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
let achievementPlayerState = (server, uuid) => {
    let state = achievementCompound(achievementCompound(server.persistentData, achievementProgressKey), String(uuid));
    // 第三版删去了证章这一步。旧版同一步内已完成的目标按 ID 保存，无需调整。
    if (state.getInt('routeVersion') === 2) {
        let step = state.getInt('routeStep');
        let failure = String(state.getString('routeFailure'));
        if (step === 0 && (failure === '提前完成「进入豆腐世界」' || failure === '在主世界获得深境证章的维度条件未满足')) {
            state.remove('routeFailure');
            state.putInt('routeStep', state.getBoolean('visitedTofu') ? 1 : 0);
        } else if (step > 0) {
            state.putInt('routeStep', step - 1);
        }
        state.putInt('routeVersion', 3);
    }
    return state;
};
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
