// priority: 53

let $AchievementPriority = Java.loadClass('net.minecraftforge.eventbus.api.EventPriority');
let $AchievementDimensionChange = Java.loadClass('net.minecraftforge.event.entity.player.PlayerEvent$PlayerChangedDimensionEvent');
let $AchievementCrafted = Java.loadClass('net.minecraftforge.event.entity.player.PlayerEvent$ItemCraftedEvent');
let $AchievementLivingDamage = Java.loadClass('net.minecraftforge.event.entity.living.LivingDamageEvent');
let $AchievementLivingDeath = Java.loadClass('net.minecraftforge.event.entity.living.LivingDeathEvent');
let $AchievementRecipeType = Java.loadClass('net.minecraft.world.item.crafting.RecipeType');
let $AchievementModEvent = Java.loadClass('com.tonywww.slashblade_sendims.api.achievement.AchievementObservationEvent');
let $AchievementHooks = Java.loadClass('com.tonywww.slashblade_sendims.api.achievement.AchievementObservations');
let $AchievementServerStarted = Java.loadClass('net.minecraftforge.event.server.ServerStartedEvent');
let $AchievementIslandEvent = Java.loadClass('com.tonywww.slashblade_sendims.api.achievement.SkyblockTeamObservationEvent');
let $AchievementSkyblockData = Java.loadClass('de.melanx.skyblockbuilder.data.SkyblockSavedData');
let achievementBossesWithFinalEvent = [
    'elder_bosses:promised_consort', 'elder_bosses:malenia', 'netherman:azazel', 'minecraft:ender_dragon'
];
let achievementMachineSignals = ['fusion_running', 'black_hole_created'];
let achievementDamageKey = 'sdbf_achievement_attackers';
let achievementBattleRadiusSquared = 96 * 96;
let achievementCraftCriteria = achievementBook.achievements.filter(definition => definition.criteria.kind === 'craft')
    .map(definition => definition.criteria);

NativeEvents.onEvent($AchievementPriority.LOWEST, false, $AchievementServerStarted, event => {
    achievementInitialIsland(event.server);
});

// SkyblockBuilder 没有在队伍存档里保留模板名。按队伍 UUID 记录，改名、重用队名都不影响。
NativeEvents.onEvent($AchievementIslandEvent, event => {
    let team = event.getTeam();
    if (team.isSpawn()) return;
    let server = event.server;
    let islands = achievementIslands(server);
    let teamId = String(team.getId());
    let template = event.getTemplate();
    if (template) {
        if (String(template.getName()) === 'otto') {
            achievementCompound(islands, 'ottoTeams').putBoolean(teamId, true);
        }
        return;
    }
    if (!islands.getCompound('ottoTeams').getBoolean(teamId)) return;
    let state = achievementPlayerState(server, event.playerId);
    if (state.contains('ottoOrigin')) return;
    state.putString('ottoOrigin', achievementInitialIsland(server) === 'otto' ? 'world' : 'team');
    let player = server.playerList.getPlayer(event.playerId);
    if (achievementRealPlayer(player) && state.contains('routeVersion')) achievementSync(player, state);
});

// 登录时也核对本人与当前、历史队伍的关系，覆盖离线入队和脚本重载。
let achievementCheckIslandHistory = (player, state) => {
    if (state.contains('ottoOrigin')) return;
    let islands = achievementIslands(player.server);
    if (!islands.contains('ottoTeams')) return;
    let teams = islands.getCompound('ottoTeams');
    let meta = $AchievementSkyblockData.get(player.level).getOrCreateMetaInfo(player.uuid);
    if (teams.getBoolean(String(meta.getTeamId()))) state.putString('ottoOrigin', 'team');
    meta.getPreviousTeamIds().forEach(id => {
        if (teams.getBoolean(String(id))) state.putString('ottoOrigin', 'team');
    });
};

// 按玩家 UUID 单独发放。背包已满、死亡待复活、结算时离线，均在下次登录或复活时补发。
let achievementDeliverTrial = (player, state) => {
    if (state.getBoolean('convergencePending') && $AchievementHooks.awardConvergence(player)) {
        state.remove('convergencePending');
    }
    if (!state.getBoolean('astralMedalPending') || state.getBoolean('astralMedalClaimed') || !player.isAlive()) return;
    if (!player.inventory.add(Item.of('slashblade_sendims:astral_medal'))) {
        player.tell(Text.translatable('trial.slashblade_sendims.inventory_full'));
        return;
    }
    state.putBoolean('astralMedalClaimed', true);
    state.remove('astralMedalPending');
};

PlayerEvents.loggedIn(event => {
    let player = event.player;
    if (!achievementRealPlayer(player)) return;
    let state = achievementInitialize(player);
    achievementDeliverTrial(player, state);
    achievementCheckIslandHistory(player, state);
    let dimension = achievementDimension(player);
    if (dimension === 'tofucraft:tofu_world') state.putBoolean('visitedTofu', true);
    achievementSync(player, state);
});

PlayerEvents.respawned(event => {
    if (!achievementRealPlayer(event.player)) return;
    let state = achievementInitialize(event.player);
    achievementDeliverTrial(event.player, state);
    achievementSync(event.player, state);
});

NativeEvents.onEvent($AchievementDimensionChange, event => {
    achievementRecord(event.entity, 'travel', String(event.to.location()));
});

PlayerEvents.inventoryChanged(event => {
    let target = String(event.item.id);
    if (target === 'the_bumblezone:essence_of_the_bees') {
        if (!achievementRealPlayer(event.player) || !achievementInitialize(event.player).getBoolean('queenPrize')) return;
        achievementRecord(event.player, 'signal', 'queen_essence');
    } else if (achievementRules.tracks('item/' + target)) {
        achievementRecord(event.player, 'item', target);
    }
});

NativeEvents.onEvent($AchievementCrafted, event => {
    let player = event.entity;
    let output = String(event.crafting.id);
    if (!achievementRealPlayer(player) || !achievementCraftCriteria.some(criteria =>
        !criteria.outputs || criteria.outputs.includes(output))) return;
    let recipe = player.level.recipeManager.getRecipeFor($AchievementRecipeType.CRAFTING, event.inventory, player.level);
    if (!recipe.isPresent()) return;
    let id = String(recipe.get().id);
    if (achievementRules.tracks('craft/' + id)) achievementRecord(player, 'craft', id);
});

NativeEvents.onEvent($AchievementPriority.LOWEST, false, $AchievementLivingDamage, event => {
    let boss = event.entity;
    let key = 'boss/' + String(boss.type);
    if (event.amount <= 0 || !achievementRules.tracks(key)) return;
    if (!achievementObserves('boss', String(boss.type), String(boss.level.dimension))) return;
    let player = event.source.getPlayer();
    if (!achievementRealPlayer(player) || achievementDimension(player) !== String(boss.level.dimension)) return;
    achievementCompound(boss.forgePersistentData, achievementDamageKey).putBoolean(String(player.uuid), true);
});

let achievementCreditBoss = (boss, finisher, participants) => {
    let target = String(boss.type);
    let dimension = String(boss.level.dimension);
    if (!achievementObserves('boss', target, dimension)) return;
    let recorded = boss.forgePersistentData.getCompound(achievementDamageKey);
    boss.level.players.forEach(player => {
        if (!achievementRealPlayer(player) || !player.isAlive() || player.distanceToSqr(boss) > achievementBattleRadiusSquared) return;
        if (recorded.getBoolean(String(player.uuid)) || (finisher && player.uuid.equals(finisher))
            || (participants && participants.contains(player.uuid))) {
            achievementRecord(player, 'boss', target, dimension);
        }
    });
};

NativeEvents.onEvent($AchievementPriority.LOWEST, false, $AchievementLivingDeath, event => {
    let boss = event.entity;
    let target = String(boss.type);
    if (achievementBossesWithFinalEvent.includes(target) || !achievementObserves('boss', target, String(boss.level.dimension))) return;
    let player = event.source.getPlayer();
    if (!achievementRealPlayer(player)) player = boss.getKillCredit();
    achievementCreditBoss(boss, achievementRealPlayer(player) ? player.uuid : null, null);
});

BlockEvents.placed(event => {
    let id = event.block.id;
    if (id !== 'nuclearcraft:fusion_core' && id !== 'nuclearcraft:chamber_terminal') return;
    if (achievementRealPlayer(event.player) && event.block.entity) {
        $AchievementHooks.recordBuilder(event.block.entity, event.player);
    }
});

NativeEvents.onEvent($AchievementModEvent, event => {
    let signal = String(event.signal);
    if (signal === 'boss_victory') {
        achievementCreditBoss(event.boss, event.playerId, event.participants);
        return;
    }
    let player = event.server.playerList.getPlayer(event.playerId);
    if (signal === 'queen_prize') {
        if (achievementRealPlayer(player)) achievementInitialize(player).putBoolean('queenPrize', true);
    } else if (signal === 'anchor_unlocked') {
        achievementRecord(player, 'signal', signal);
    } else if (signal === 'perfect_convergence' || signal === 'convergence_cleared') {
        let state = achievementPlayerState(event.server, event.playerId);
        state.putBoolean('convergencePending', true);
        if (signal === 'perfect_convergence') {
            if (!state.getBoolean('astralMedalClaimed')) state.putBoolean('astralMedalPending', true);
            if (achievementRealPlayer(player)) achievementRecord(player, 'signal', signal);
            else achievementRules.offlineSignal(state, signal);
        }
        if (achievementRealPlayer(player)) achievementDeliverTrial(player, state);
    } else if (achievementMachineSignals.includes(signal)) {
        if (achievementRealPlayer(player)) {
            achievementRecord(player, 'signal', signal);
        } else {
            let state = achievementPlayerState(event.server, event.playerId);
            achievementRules.offlineSignal(state, signal);
        }
    }
});
