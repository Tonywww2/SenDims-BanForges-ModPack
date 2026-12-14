// priority: 54

let $AchievementTag = Java.loadClass('net.minecraft.nbt.CompoundTag');
let $AchievementStats = Java.loadClass('net.minecraft.stats.Stats');
let $AchievementTemplateData = Java.loadClass('de.melanx.skyblockbuilder.data.TemplateData');
let achievementBook = sdbfAchievementDefinitions;
let achievementProgressKey = 'sdbf_achievements';
let achievementRouteGoals = Object.create(null);
let achievementObservedTargets = Object.create(null);

achievementBook.route.forEach((step, index) => {
    step.forEach(goal => {
        achievementRouteGoals[goal.kind + '/' + goal.target] = {
            step: index, target: goal.target, label: goal.label, dimensions: goal.dimensions
        };
    });
});

achievementBook.achievements.forEach(definition => {
    let criteria = definition.criteria;
    let targets = criteria.targets || (criteria.target ? [criteria.target] : []);
    targets.forEach(target => {
        let key = criteria.kind + '/' + target;
        if (!achievementObservedTargets[key]) achievementObservedTargets[key] = [];
        achievementObservedTargets[key].push(criteria);
    });
});

let achievementMatchesDimension = (criteria, dimension) => !criteria.dimensions || criteria.dimensions.includes(dimension);
let achievementObserves = (kind, target, dimension) => {
    let key = kind + '/' + target;
    let routeGoal = achievementRouteGoals[key];
    return (routeGoal && achievementMatchesDimension(routeGoal, dimension)) ||
        (achievementObservedTargets[key] && achievementObservedTargets[key].some(criteria => achievementMatchesDimension(criteria, dimension)));
};

let achievementRealPlayer = player => player && player.isPlayer() && !player.level.isClientSide()
    && global.isRealDifficultyPlayer(player) && !player.isSpectator();
let achievementDimension = player => String(player.level.dimension);
let achievementStat = (player, stat) => player.stats.get($AchievementStats.CUSTOM.get(stat));
let achievementCompound = (tag, key) => {
    if (!tag.contains(key, 10)) tag.put(key, new $AchievementTag());
    return tag.getCompound(key);
};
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
let achievementBlockedByIsland = (state, criteria) => criteria.noOtto && state.contains('ottoOrigin');

let achievementInitialize = player => {
    let state = achievementPlayerState(player.server, player.uuid);
    if (!state.contains('ottoOrigin') && achievementInitialIsland(player.server) === 'otto') {
        state.putString('ottoOrigin', 'world');
    }
    if (!state.contains('routeVersion')) {
        let knownStart = achievementStat(player, $AchievementStats.PLAY_TIME) === 0;
        state.putInt('routeVersion', achievementBook.routeVersion);
        state.putBoolean('knownStart', knownStart);
        if (knownStart && achievementDimension(player) !== 'minecraft:overworld') {
            state.putString('routeFailure', '首次记录时未位于主世界');
        }
    }
    return state;
};

let achievementRouteDetail = state => {
    if (state.getInt('routeVersion') !== achievementBook.routeVersion) return '本轮使用了旧版路线';
    let failure = String(state.getString('routeFailure'));
    if (failure) return '路线失效 · ' + failure;
    let step = state.getInt('routeStep');
    if (step === achievementBook.route.length) return '路线已完成';
    let goals = achievementBook.route[step].filter(goal =>
        !state.getCompound('stepGoals').getBoolean(goal.kind + '/' + goal.target));
    return '第 ' + (step + 1) + ' / ' + achievementBook.route.length + ' 步 · ' + goals.map(goal => goal.label).join('、');
};

let achievementEarlyLockDetail = (state, rank) => {
    if (state.contains('earlyLockLevel')) {
        let level = state.getInt('earlyLockLevel');
        let text = '首次进入豆腐世界前锁定 N' + (level > 0 ? '+' : '') + level;
        if (level < rank) return text + '，未达到要求';
        return text + (state.getBoolean('visitedTofu') ? '，已进入豆腐世界' : '，尚未进入豆腐世界');
    }
    return state.getBoolean('visitedTofu') ? '首次进入豆腐世界前未锁定难度' : '尚未锁定难度';
};

let achievementSync = (player, state) => {
    let packet = new $AchievementTag();
    let awards = state.getCompound('awards');
    achievementBook.achievements.forEach(definition => {
        let row = new $AchievementTag();
        let criteria = definition.criteria;
        row.putLong('earnedAt', awards.getLong(definition.id));
        if (!awards.contains(definition.id) && achievementBlockedByIsland(state, criteria)) {
            row.putString('detail', String(state.getString('ottoOrigin')) === 'world'
                ? '已禁用 · 本世界创建时选择了 otto 空岛'
                : '已禁用 · 曾加入使用 otto 空岛的队伍');
        } else if ((criteria.route || criteria.earlyLock) && !state.getBoolean('knownStart')) {
            row.putString('detailKey', 'info.kubejs.achievement.unverifiable');
            row.putString('detail', '无法验证');
        } else if (criteria.route) {
            row.putString('detail', achievementRouteDetail(state));
        } else if (criteria.earlyLock) {
            row.putString('detail', achievementEarlyLockDetail(state, criteria.minLevel));
        } else if (criteria.noDeaths) {
            row.putString('detail', '死亡次数 · ' + (state.getBoolean('finished')
                ? state.getInt('deathsAtVictory') : achievementStat(player, $AchievementStats.DEATHS)));
        }
        packet.put(definition.id, row);
    });
    player.sendData('sdbf_achievements', packet);
};

let achievementAward = (state, criteria, player) => {
    let awards = achievementCompound(state, 'awards');
    let awarded = [];
    achievementBook.achievements.forEach(definition => {
        if (awards.contains(definition.id) || achievementBlockedByIsland(state, definition.criteria)
            || !criteria(definition.criteria, definition)) return;
        awards.putLong(definition.id, Date.now());
        awarded.push(definition.title);
    });
    if (awarded.length && player) player.tell(Text.of('获得成就 · ' + awarded.join('、')).gold());
    return awarded.length > 0;
};

let achievementRecordRoute = (state, kind, target, dimension) => {
    let key = kind + '/' + target;
    let goal = achievementRouteGoals[key];
    let step = state.getInt('routeStep');
    if (!goal || !state.getBoolean('knownStart') || state.contains('routeFailure')
        || state.getInt('routeVersion') !== achievementBook.routeVersion || goal.step < step) return false;
    if (goal.dimensions && !goal.dimensions.includes(dimension)) {
        if (kind !== 'item') return false;
        state.putString('routeFailure', goal.label + '的维度条件未满足');
        return true;
    }
    if (goal.step > step) {
        state.putString('routeFailure', '提前完成「' + goal.label + '」');
        return true;
    }
    let stepGoals = achievementCompound(state, 'stepGoals');
    if (stepGoals.getBoolean(key)) return false;
    stepGoals.putBoolean(key, true);
    if (achievementBook.route[step].every(entry => stepGoals.getBoolean(entry.kind + '/' + entry.target))) {
        state.putInt('routeStep', step + 1);
        state.remove('stepGoals');
    }
    return true;
};

let achievementFinish = (player, state) => {
    if (state.getBoolean('finished')) return false;
    let difficulty = global.getPlayerDifficulty(player).level;
    let deaths = achievementStat(player, $AchievementStats.DEATHS);
    state.putBoolean('finished', true);
    state.putInt('levelAtVictory', difficulty);
    state.putInt('deathsAtVictory', deaths);
    achievementAward(state, criteria => {
        if (criteria.kind !== 'victory') return false;
        if (criteria.noDeaths && deaths !== 0) return false;
        if (criteria.route && (state.getInt('routeVersion') !== achievementBook.routeVersion || state.contains('routeFailure')
            || state.getInt('routeStep') !== achievementBook.route.length)) return false;
        if (criteria.earlyLock) {
            return state.getBoolean('knownStart') && state.getBoolean('visitedTofu') && state.contains('earlyLockLevel')
                && state.getInt('earlyLockLevel') >= criteria.minLevel && difficulty >= criteria.minLevel
                && player.stages.has('sdbf_difficulty_locked');
        }
        return criteria.minLevel === undefined || difficulty >= criteria.minLevel;
    }, player);
    return true;
};

let achievementRecord = (player, kind, target, dimension) => {
    if (!achievementRealPlayer(player)) return;
    let state = achievementInitialize(player);
    if (dimension === undefined) dimension = achievementDimension(player);
    let changed = achievementRecordRoute(state, kind, target, dimension);
    if (kind === 'travel' && target === 'tofucraft:tofu_world' && !state.getBoolean('visitedTofu')) {
        state.putBoolean('visitedTofu', true);
        changed = true;
    }
    if (kind === 'boss' && target === 'elder_bosses:promised_consort' && dimension === 'deeprealm_4th:fourth_layer') {
        changed = achievementFinish(player, state) || changed;
    }
    let criteriaForTarget = achievementObservedTargets[kind + '/' + target];
    if (criteriaForTarget) {
        changed = achievementAward(state, criteria => criteriaForTarget.includes(criteria)
            && achievementMatchesDimension(criteria, dimension), player) || changed;
    }
    if (changed) achievementSync(player, state);
};

global.sdbfAchievementDifficultyLocked = (player, level) => {
    if (!achievementRealPlayer(player)) return;
    let state = achievementInitialize(player);
    if (!state.getBoolean('knownStart') || state.getBoolean('visitedTofu')
        || achievementDimension(player) === 'tofucraft:tofu_world' || state.contains('earlyLockLevel')) return;
    state.putInt('earlyLockLevel', level);
    achievementSync(player, state);
};

global.sdbfAchievementAnchorUnlocked = player => achievementRecord(player, 'signal', 'anchor_unlocked');
