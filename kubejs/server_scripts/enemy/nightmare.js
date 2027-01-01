// 汇流的梦魇：进入困难模式后，自然刷新的幻翼都会换成它。这里改失眠强度，并让它像幻翼一样怕白天。
// 幻翼膜掉落在 kubejs/data/confluence/loot_tables/entities/nightmare.json。
// 主世界白天受到火焰伤害时直接移除，与幻翼共用 miscs/damage_scale_events.js 里的规则。

let $NightmareAttributes = Java.loadClass('net.minecraft.world.entity.ai.attributes.Attributes');
let $NightmareRest = Java.loadClass('com.tonywww.slashblade_sendims.seed.SeedSurvival');

let NIGHTMARE = {
    // 目标玩家没睡觉超过 freeDays 天后，每多一天，生命、攻击、护甲各加基础值的 perDay，最多加 cap
    freeDays: 3,
    perDay: 0.15,
    cap: 0.9,
    burnSeconds: 8,
    interval: 10,
    attributes: [$NightmareAttributes.MAX_HEALTH, $NightmareAttributes.ATTACK_DAMAGE, $NightmareAttributes.ARMOR],
    modifierId: $UUID.fromString('6f0c1d52-7d0e-4b8e-9a55-3f1b7c2e9d41'),
    modifierName: 'sdbf_nightmare_insomnia',
    // 汇流自带的失眠加成（每天 +2/3，最多 +200%），旧存档里已有的梦魇身上可能还留着
    originalId: $UUID.fromString('5395beb7-191c-3a7c-9b4a-8c965f06e148'),
    dataKey: 'sdbf_nightmare_scaled'
};

let scaleNightmare = (entity, player) => {
    // 永不睡觉的短歇只折抵新梦魇计算强化时的天数，不改变幻翼判定或原版统计。
    let days = $NightmareRest.nightmareTicks(player, player.stats.timeSinceRest) / 24000;
    let bonus = Math.min(NIGHTMARE.cap, Math.max(0, (days - NIGHTMARE.freeDays) * NIGHTMARE.perDay));
    entity.forgePersistentData.putBoolean(NIGHTMARE.dataKey, true);
    if (bonus <= 0) return;

    let ratio = entity.health / entity.maxHealth;
    NIGHTMARE.attributes.forEach(attribute => {
        let instance = entity.getAttribute(attribute);
        instance.removeModifier(NIGHTMARE.modifierId);
        instance.addPermanentModifier(new $AttributeModifier(NIGHTMARE.modifierId, NIGHTMARE.modifierName,
            bonus, $AttributeModifierOperation.MULTIPLY_BASE));
    });
    entity.health = entity.maxHealth * ratio;
};

// 条件与原版幻翼的日光燃烧一致，只是把每 tick 的随机判定换成定时检查
let isNightmareInSun = entity => entity.level.isDay()
    && entity.getLightLevelDependentMagicValue() > 0.5
    && !entity.isInWaterRainOrBubble()
    && entity.level.canSeeSky(entity.blockPosition());

// 只在有梦魇时才定时检查，不监听 LivingTickEvent（原因见 miscs/ban_dummy.js）。
// 区块卸载、死亡或移除后 isAddedToWorld 为 false，检查自动停止；重新加载时 spawned 会再启动一次。
let watchNightmare = entity => {
    if (!entity.isAddedToWorld() || !entity.isAlive()) return;
    if (!entity.forgePersistentData.getBoolean(NIGHTMARE.dataKey)) {
        let target = entity.target;
        if (target && target.isPlayer()) scaleNightmare(entity, target);
    }
    if (!entity.isOnFire() && isNightmareInSun(entity)) entity.setSecondsOnFire(NIGHTMARE.burnSeconds);
    entity.server.scheduleInTicks(NIGHTMARE.interval, callback => watchNightmare(entity));
};

EntityEvents.spawned('confluence:nightmare', event => {
    let entity = event.entity;
    if (!entity.forgePersistentData.contains(NIGHTMARE.dataKey)) {
        // 标记为已加成，汇流就不会再套用自己的算法
        entity.mergeNbt({ Scaled: true });
        let ratio = entity.health / entity.maxHealth;
        NIGHTMARE.attributes.forEach(attribute => entity.getAttribute(attribute).removeModifier(NIGHTMARE.originalId));
        entity.health = entity.maxHealth * ratio;
        entity.forgePersistentData.putBoolean(NIGHTMARE.dataKey, false);
    }
    entity.server.scheduleInTicks(1, callback => watchNightmare(entity));
});
