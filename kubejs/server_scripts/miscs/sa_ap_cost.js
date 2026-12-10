let SACostMap = Utils.newMap();
// 役满系列：静态注册一次；天授／九莲灯只报价，成功进入原生 SA 后再消耗充能。
let $YakumanEffects = Java.loadClass("com.tonywww.slashblade_sendims.yakuman.YakumanEffects");
let $YakumanSpec = Java.loadClass("com.tonywww.slashblade_sendims.yakuman.YakumanSpec");
let yakumanArts = $YakumanSpec.values();
for (let i = 0; i < yakumanArts.length; i++) {
    let art = yakumanArts[i];
    SACostMap.put(String(art.id), [art.ap, art.apRatio]);
}
// id -> 固定值， 百分比
SACostMap.put("slashblade:none", [0, 0]);

SACostMap.put("slashblade:judgement_cut", [100, 0.05]);
SACostMap.put("slashblade:judgement_cut_slash_air", [150, 0.05]);
SACostMap.put("slashblade:judgement_cut_slash_just", [200, 0.05]);

SACostMap.put("slashblade_sendims:chaotic_judgement_cut", [100, 0.05]);
SACostMap.put("slashblade_sendims:chaotic_judgement_cut_slash_air", [150, 0.05]);
SACostMap.put("slashblade_sendims:chaotic_judgement_cut_slash_just", [200, 0.05]);

SACostMap.put("foxextra:voidslashplus", [500, 0.2]);

SACostMap.put("slashblade:wave_edge_vertical", [200, 0.05]);
SACostMap.put("slashblade:drive_horizontal", [200, 0.05]);
SACostMap.put("slashblade:drive_vertical", [200, 0.05]);
SACostMap.put("slashblade_sendims:wave_edge_ammo", [400, 0.2]);

SACostMap.put("slashblade:heavens_slash_start", [200, 0.15]);

SACostMap.put("slashblade:void_slash", [200, 0.1]);
SACostMap.put("slashblade_sendims:void_slash_ammo", [400, 0.25]);

SACostMap.put("sjap_adder:illusion_drive", [400, 0.2]);

SACostMap.put("slashblade:corpse_piler_start", [300, 0.15]);

// 神威暂沿用极乌卡 SA；连招注册名与 SA 注册名不同，需显式记录。约 15.4 倍，按分档。
SACostMap.put("sjap_adder:terrifying_waves", [500, 0.25]);

// 帝斯陀：死裁 7 枚；EX 21 枚，并由原生连招施加 7 秒物品冷却。
SACostMap.put("sjap_adder:dead_ball", [400, 0.2]);
SACostMap.put("sjap_adder:dead_ball_ex", [1000, 0.4]);

SACostMap.put("slashblade:sakura_end_left", [200, 0.05]);
SACostMap.put("slashblade:sakura_end_left_air", [200, 0.05]);
SACostMap.put("slashblade_sendims:sakura_end_ammo", [200, 0.05]);

SACostMap.put("slashblade_sendims:golden_crux", [400, 0.2]);

SACostMap.put("slashblade_sendims:nameless_threefold", [300, 0.15]);

SACostMap.put("slashblade_sendims:caliburn", [350, 0.15]);
SACostMap.put("slashblade_sendims:excalibur", [600, 0.25]);
SACostMap.put("slashblade_sendims:malevolent_shrine", [450, 0.2]);

SACostMap.put("slashblade_sendims:true_judgement_cut", [400, 0.35]);

SACostMap.put("pseudoedge_break_dawn:black_hole", [300, 0.15]);

SACostMap.put("slashblade:circle_slash", [300, 0.15]);

SACostMap.put("slashblade:storm_bias_start", [400, 0.1]);

SACostMap.put("slashblade:piercing", [300, 0.05]);
SACostMap.put("slashblade:piercing_just", [300, 0.05]);

SACostMap.put("sjap_adder:explosive_dawn", [300, 0.2]);

SACostMap.put("sjap_adder:wave_edge_super", [300, 0.2]);

SACostMap.put("slashblade_addon:spiral_edge", [300, 0.15]);

SACostMap.put("sjap_adder:super_blood_cut", [300, 0.15]);

SACostMap.put("slashblade_addon:fire_spiral", [300, 0.1]);

SACostMap.put("last_smith:odachi_combo_a1", [300, 0.2]);

SACostMap.put("slashblade_sendims:frenzied_burst", [200, 0.15]);

SACostMap.put("slashblade_sendims:mahakala", [400, 0.2]);

SACostMap.put("pseudoedge_break_dawn:dragon_boost", [300, 0.15]);

SACostMap.put("last_smith:fushigiri_left", [100, 0.15]);

SACostMap.put("last_smith:sakura_blistering_swords", [200, 0.2]);

SACostMap.put("slashblade_addon:rapid_blistering_swords", [100, 0.15]);

SACostMap.put("slashblade_sendims:explosive_dawn_ammo", [600, 0.5]);

SACostMap.put("slashblade_sendims:golden_crux_ex", [1000, 0.5]);

SACostMap.put("slashblade_addon:gale_swords", [300, 0.3]);

SACostMap.put("slashblade_addon:blistering_terra_swords", [600, 0.3]);

SACostMap.put("slashblade_sendims:chaotic_rapid_blistering_swords", [300, 0.25]);

SACostMap.put("sjap_adder:cold_drive", [500, 0.25]);

SACostMap.put("sjap_adder:burning_dance", [600, 0.2]);

SACostMap.put("slashblade_addon:lighting_swords", [400, 0.2]);

SACostMap.put("foxextra:thrust_ex", [200, 0.05]);

SACostMap.put("slashblade:regression_start", [200, 0.01]);

SACostMap.put("last_smith:iai_cross_slash", [150, 0.01]);

SACostMap.put("slashblade:quick_draw_attack", [300, 0.2]);

SACostMap.put("slashblade:thermal_wave_start", [400, 0.2]);

SACostMap.put("slashblade:blazing_rekindle_start", [100, 0.005]);
SACostMap.put("slashblade:ice_thunder_sword_start", [150, 0.005]);

SACostMap.put("sjap_adder:whirling_sword", [200, 0.15]);

SACostMap.put("pseudoedge_break_dawn:kingblade", [200, 0.15]);

SACostMap.put("sjap_adder:sakura_drive_left", [300, 0.15]);

SACostMap.put("slashblade:waterfowl_dance_start", [400, 0.25]);

SACostMap.put("slashblade_addon:water_drive", [200, 0.15]);

SACostMap.put("slashblade:gap_moon_shadow_start", [50, 0.01]);

SACostMap.put("slashblade:swallow_return_start", [100, 0.1]);

// 未配置 SA 的消耗：按单目标总倍率分档（<1.5 → 100/2%，1.5–3 → 150/5%，3–6 → 200/10%，6–10 → 300/15%，10–15 → 400/20%，15–20 → 500/25%，20–30 → 600/30%，≥30 → 800/40%）。
// 周身大范围或长距离穿透比例 +5%，强增益升一档，自损降一档，纯冲刺按 thrust_ex。
SACostMap.put("slashblade:ground_pound_start", [150, 0.1]);
SACostMap.put("slashblade:cross_slash_start", [150, 0.05]);
SACostMap.put("slashblade:cross_wave_slash_start", [200, 0.15]);
SACostMap.put("slashblade:seppuku_start", [100, 0.02]);
SACostMap.put("redtassel:xdrive", [500, 0.25]);
SACostMap.put("foxextra:sakura_end_left_ex", [400, 0.2]);
SACostMap.put("pseudoedge_break_dawn:thrusteex", [200, 0.05]);
SACostMap.put("pseudoedge_break_dawn:black_slash", [150, 0.05]);
SACostMap.put("pseudoedge_break_dawn:thrustslash", [200, 0.1]);
SACostMap.put("pseudoedge_break_dawn:thrustslash_ex", [150, 0.1]);
SACostMap.put("sjap_adder:sakura_wave_edge_left", [600, 0.3]);
SACostMap.put("sjap_adder:lighting_swordsex", [100, 0]);
SACostMap.put("sjap_adder:for_life", [200, 0.1]);
SACostMap.put("sjap_adder:for_life_dive", [300, 0.15]);
SACostMap.put("sjap_adder:rainbow_drive", [100, 0.02]);
SACostMap.put("sjap_adder:dark_cut", [200, 0.15]);
SACostMap.put("sjap_adder:dark_cut_ex", [500, 0.3]);
SACostMap.put("sjap_adder:xross_thunder", [200, 0.15]);
SACostMap.put("sjap_adder:fire_dance", [400, 0.25]);
SACostMap.put("sjap_adder:the_x_slash_l", [500, 0.3]);
SACostMap.put("slashblade_sendims:unendurable_frenzy", [150, 0.1]);
SACostMap.put("slashblade_sendims:cf_night_slash", [200, 0.15]);
SACostMap.put("slashblade_sendims:cf_true_night_slash", [300, 0.2]);
SACostMap.put("slashblade_sendims:cf_holy_rend", [200, 0.15]);
SACostMap.put("slashblade_sendims:cf_terra_beam", [300, 0.2]);

let defaultCost = [200, 0.2];
let superSlashArtCost = [400, 0.3];

/**
 * 
 * @param {Internal.LivingEntity | Internal.Player} entity 
 * @param {Internal.LivingEvent} event 
 * @param {number} cost 
 * @param {number} cost_persentage 
 * @returns {boolean}
 */
let consumeAPForSA = (entity, event, cost, cost_persentage) => {
    if (cost == 0 && cost_persentage == 0) return true;

    if (entity.isPlayer() && entity.isCreative()) return true;

    let attributeInstance = entity.getAttribute("slashblade_sendims:ap_reduce_amount");
    if (attributeInstance) {
        cost = Math.max(0, cost - attributeInstance.getValue());
    }

    let soul = $UmapyoiAPI.getUmaSoul(entity);
    if (!soul || soul.isEmpty()) {
        entity.tell(Text.translatable("text.slashblade_sendims.no_ap"));
        event.setCanceled(true);
        return false;
    }

    let currentAP = $UmaSoulUtils.getActionPoint(soul);
    let maxAP = $UmaSoulUtils.getMaxActionPoint(soul);
    let total_cost = (cost + (maxAP * cost_persentage)) * $YakumanEffects.apMultiplier(entity);

    let hasEnoughAP = currentAP >= total_cost;

    if (!hasEnoughAP && total_cost > 0) {
        let mainHandItem = entity.getMainHandItem();
        if (mainHandItem && !mainHandItem.isEmpty()) {
            entity.addItemCooldown(mainHandItem, 20);
        }
        entity.tell(Text.translatable("text.slashblade_sendims.no_ap"));
        event.setCanceled(true);
        return false;
    } else {
        // entity.tell(total_cost)
        $UmaSoulUtils.addActionPoint(soul, -total_cost);
        return true;
    }
}

NativeEvents.onEvent($PerformSlashArtEvent, event => {
    let entity = event.getEntityLiving();
    if (!entity.isPlayer()) return;

    let saId = String(event.getComboState());
    let costs = defaultCost;

    if (!SACostMap.containsKey(saId)) {
        console.log(`玩家 ${entity.username} 正在释放的 SA [${saId}] 没有被配置消耗！请向制作组反馈这个SA！`);
        entity.tell(
            Text.of(`玩家 ${entity.username} 正在释放的 SA [`)
                .append(Text.of(saId).underlined().clickCopy(saId))
                .append(Text.of(`] 没有被配置消耗！请向制作组反馈这个SA！`))
        );
    } else {
        costs = SACostMap.get(saId);
    }

    let cost = costs[0];
    let cost_persentage = costs[1];

    consumeAPForSA(entity, event, cost, cost_persentage);
});

NativeEvents.onEvent($SuperSlashArtsReleaseEvent, event => {
    let player = event.getPlayer();

    // 原生超 SA 直接进入连招，不再触发 PerformSlashArtEvent。
    let mainHandItem = player.getMainHandItem();
    let state = mainHandItem.item instanceof $ItemSlashBlade ? $SDUtils.getState(mainHandItem) : null;
    let saKey = state ? String(state.getSlashArtsKey()) : "";
    let usesConfiguredSuperCost = saKey == "slashblade_sendims:nameless_threefold"
        || saKey == "slashblade_sendims:caliburn"
        || saKey == "slashblade_sendims:excalibur"
        || saKey == "slashblade_sendims:malevolent_shrine"
        || saKey == "sjap_adder:dead_ball"
        || saKey == "sjap_adder:dead_ball_ex"
        || (saKey.startsWith("slashblade_sendims:yakuman_") && SACostMap.containsKey(saKey));
    let costs = usesConfiguredSuperCost
        ? SACostMap.get(saKey)
        : superSlashArtCost;
    let cost = costs[0];
    let cost_persentage = costs[1];

    consumeAPForSA(player, event, cost, cost_persentage);

})

