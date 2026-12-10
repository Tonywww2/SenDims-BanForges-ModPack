// priority: 53

let $AchievementPriority = Java.loadClass('net.minecraftforge.eventbus.api.EventPriority');
let $AchievementDimensionChange = Java.loadClass('net.minecraftforge.event.entity.player.PlayerEvent$PlayerChangedDimensionEvent');
let $AchievementCrafted = Java.loadClass('net.minecraftforge.event.entity.player.PlayerEvent$ItemCraftedEvent');
let $AchievementLivingDamage = Java.loadClass('net.minecraftforge.event.entity.living.LivingDamageEvent');
let $AchievementLivingDeath = Java.loadClass('net.minecraftforge.event.entity.living.LivingDeathEvent');
let $AchievementRecipeType = Java.loadClass('net.minecraft.world.item.crafting.RecipeType');
let $AchievementModEvent = Java.loadClass('com.tonywww.slashblade_sendims.api.achievement.AchievementObservationEvent');
let $AchievementHooks = Java.loadClass('com.tonywww.slashblade_sendims.api.achievement.AchievementObservations');
let achievementBossesWithFinalEvent = [
    'elder_bosses:promised_consort', 'elder_bosses:malenia', 'netherman:azazel', 'minecraft:ender_dragon'
];
let achievementMachineSignals = ['fusion_running', 'black_hole_created'];
let achievementDamageKey = 'sdbf_achievement_attackers';
let achievementBattleRadiusSquared = 96 * 96;
let achievementCraftCriteria = achievementBook.achievements.filter(definition => definition.criteria.kind === 'craft')
    .map(definition => definition.criteria);

PlayerEvents.loggedIn(event => {
    let player = event.player;
    if (!achievementRealPlayer(player)) return;
    let state = achievementInitialize(player);
    let dimension = achievementDimension(player);
    if (dimension === 'tofucraft:tofu_world') state.putBoolean('visitedTofu', true);
    achievementSync(player, state);
});

PlayerEvents.respawned(event => {
    if (achievementRealPlayer(event.player)) achievementSync(event.player, achievementInitialize(event.player));
});

NativeEvents.onEvent($AchievementDimensionChange, event => {
    achievementRecord(event.entity, 'travel', String(event.to.location()));
});

PlayerEvents.inventoryChanged(event => {
    let target = String(event.item.id);
    if (target === 'the_bumblezone:essence_of_the_bees') {
        if (!achievementRealPlayer(event.player) || !achievementInitialize(event.player).getBoolean('queenPrize')) return;
        achievementRecord(event.player, 'signal', 'queen_essence');
    } else if (achievementRouteGoals['item/' + target] || achievementObservedTargets['item/' + target]) {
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
    if (achievementObservedTargets['craft/' + id]) achievementRecord(player, 'craft', id);
});

NativeEvents.onEvent($AchievementPriority.LOWEST, false, $AchievementLivingDamage, event => {
    let boss = event.entity;
    let key = 'boss/' + String(boss.type);
    if (event.amount <= 0 || (!achievementRouteGoals[key] && !achievementObservedTargets[key])) return;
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
    } else if (achievementMachineSignals.includes(signal)) {
        if (achievementRealPlayer(player)) {
            achievementRecord(player, 'signal', signal);
        } else {
            let state = achievementPlayerState(event.server, event.playerId);
            achievementAward(state, criteria => criteria.kind === 'signal' && criteria.target === signal, null);
        }
    }
});
