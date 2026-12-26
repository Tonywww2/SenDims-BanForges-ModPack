let $SlashArtCosts = Java.loadClass('com.tonywww.slashblade_sendims.events.SlashArtCosts');
// 普通、超 SA 各自的默认固定消耗与比例，役满系列读取 SenDims 的注册数据。
let saPrices = new $SlashArtCosts(200, 0.2, 400, 0.3);
// id -> 固定值， 百分比
saPrices.set("slashblade:none", 0, 0);

saPrices.set("slashblade:judgement_cut", 100, 0.05);
saPrices.set("slashblade:judgement_cut_slash_air", 150, 0.05);
saPrices.set("slashblade:judgement_cut_slash_just", 200, 0.05);

saPrices.set("slashblade_sendims:chaotic_judgement_cut", 100, 0.05);
saPrices.set("slashblade_sendims:chaotic_judgement_cut_slash_air", 150, 0.05);
saPrices.set("slashblade_sendims:chaotic_judgement_cut_slash_just", 200, 0.05);

saPrices.set("foxextra:voidslashplus", 500, 0.2);

saPrices.set("slashblade:wave_edge_vertical", 200, 0.05);
saPrices.set("slashblade:drive_horizontal", 200, 0.05);
saPrices.set("slashblade:drive_vertical", 200, 0.05);
saPrices.set("slashblade_sendims:wave_edge_ammo", 400, 0.2);

saPrices.set("slashblade:heavens_slash_start", 200, 0.15);

saPrices.set("slashblade:void_slash", 200, 0.1);
saPrices.set("slashblade_sendims:void_slash_ammo", 400, 0.25);

saPrices.set("sjap_adder:illusion_drive", 400, 0.2);

saPrices.set("slashblade:corpse_piler_start", 300, 0.15);

// 神威暂沿用极乌卡 SA；连招注册名与 SA 注册名不同，需显式记录。约 15.4 倍，按分档。
saPrices.set("sjap_adder:terrifying_waves", 500, 0.25);

// 帝斯陀：死裁 7 枚；EX 21 枚，并由原生连招施加 7 秒物品冷却。
saPrices.set("sjap_adder:dead_ball", 400, 0.2);
saPrices.set("sjap_adder:dead_ball_ex", 1000, 0.4);

saPrices.set("slashblade:sakura_end_left", 200, 0.05);
saPrices.set("slashblade:sakura_end_left_air", 200, 0.05);
saPrices.set("slashblade_sendims:sakura_end_ammo", 200, 0.05);

saPrices.set("slashblade_sendims:golden_crux", 400, 0.2);

saPrices.set("slashblade_sendims:nameless_threefold", 300, 0.15);

saPrices.set("slashblade_sendims:caliburn", 350, 0.15);
saPrices.set("slashblade_sendims:excalibur", 600, 0.25);
saPrices.set("slashblade_sendims:malevolent_shrine", 450, 0.2);
saPrices.set("slashblade_sendims:unlimited_void", 450, 0.2);

saPrices.set("slashblade_sendims:true_judgement_cut", 400, 0.35);

saPrices.set("pseudoedge_break_dawn:black_hole", 300, 0.15);

saPrices.set("slashblade:circle_slash", 300, 0.15);

saPrices.set("slashblade:storm_bias_start", 400, 0.1);

saPrices.set("slashblade:piercing", 300, 0.05);
saPrices.set("slashblade:piercing_just", 300, 0.05);

saPrices.set("sjap_adder:explosive_dawn", 300, 0.2);

saPrices.set("sjap_adder:wave_edge_super", 300, 0.2);

saPrices.set("slashblade_addon:spiral_edge", 300, 0.15);

saPrices.set("sjap_adder:super_blood_cut", 300, 0.15);

saPrices.set("slashblade_addon:fire_spiral", 300, 0.1);

saPrices.set("last_smith:odachi_combo_a1", 300, 0.2);

saPrices.set("slashblade_sendims:frenzied_burst", 200, 0.15);

saPrices.set("slashblade_sendims:mahakala", 400, 0.2);

saPrices.set("pseudoedge_break_dawn:dragon_boost", 300, 0.15);

saPrices.set("last_smith:fushigiri_left", 100, 0.15);

saPrices.set("last_smith:sakura_blistering_swords", 200, 0.2);

saPrices.set("slashblade_addon:rapid_blistering_swords", 100, 0.15);

saPrices.set("slashblade_sendims:explosive_dawn_ammo", 600, 0.5);

saPrices.set("slashblade_sendims:golden_crux_ex", 1000, 0.5);

saPrices.set("slashblade_addon:gale_swords", 300, 0.3);

saPrices.set("slashblade_addon:blistering_terra_swords", 600, 0.3);

saPrices.set("slashblade_sendims:chaotic_rapid_blistering_swords", 300, 0.25);

saPrices.set("sjap_adder:cold_drive", 500, 0.25);

saPrices.set("sjap_adder:burning_dance", 600, 0.2);

saPrices.set("slashblade_addon:lighting_swords", 400, 0.2);

saPrices.set("foxextra:thrust_ex", 200, 0.05);

saPrices.set("slashblade:regression_start", 200, 0.01);

saPrices.set("last_smith:iai_cross_slash", 150, 0.01);

saPrices.set("slashblade:quick_draw_attack", 300, 0.2);

saPrices.set("slashblade:thermal_wave_start", 400, 0.2);

saPrices.set("slashblade:blazing_rekindle_start", 100, 0.005);
saPrices.set("slashblade:ice_thunder_sword_start", 150, 0.005);

saPrices.set("sjap_adder:whirling_sword", 200, 0.15);

saPrices.set("pseudoedge_break_dawn:kingblade", 200, 0.15);

saPrices.set("sjap_adder:sakura_drive_left", 300, 0.15);

saPrices.set("slashblade:waterfowl_dance_start", 400, 0.25);

saPrices.set("slashblade_addon:water_drive", 200, 0.15);

saPrices.set("slashblade:gap_moon_shadow_start", 50, 0.01);

saPrices.set("slashblade:swallow_return_start", 100, 0.1);

// 未配置 SA 的消耗：按单目标总倍率分档（<1.5 → 100/2%，1.5–3 → 150/5%，3–6 → 200/10%，6–10 → 300/15%，10–15 → 400/20%，15–20 → 500/25%，20–30 → 600/30%，≥30 → 800/40%）。
// 周身大范围或长距离穿透比例 +5%，强增益升一档，自损降一档，纯冲刺按 thrust_ex。
saPrices.set("slashblade:ground_pound_start", 150, 0.1);
saPrices.set("slashblade:cross_slash_start", 150, 0.05);
saPrices.set("slashblade:cross_wave_slash_start", 200, 0.15);
saPrices.set("slashblade:seppuku_start", 100, 0.02);
saPrices.set("redtassel:xdrive", 500, 0.25);
saPrices.set("foxextra:sakura_end_left_ex", 400, 0.2);
saPrices.set("pseudoedge_break_dawn:thrusteex", 200, 0.05);
saPrices.set("pseudoedge_break_dawn:black_slash", 150, 0.05);
saPrices.set("pseudoedge_break_dawn:thrustslash", 200, 0.1);
saPrices.set("pseudoedge_break_dawn:thrustslash_ex", 150, 0.1);
saPrices.set("sjap_adder:sakura_wave_edge_left", 600, 0.3);
saPrices.set("sjap_adder:lighting_swordsex", 100, 0);
saPrices.set("sjap_adder:for_life", 200, 0.1);
saPrices.set("sjap_adder:for_life_dive", 300, 0.15);
saPrices.set("sjap_adder:rainbow_drive", 100, 0.02);
saPrices.set("sjap_adder:dark_cut", 200, 0.15);
saPrices.set("sjap_adder:dark_cut_ex", 500, 0.3);
saPrices.set("sjap_adder:xross_thunder", 200, 0.15);
saPrices.set("sjap_adder:fire_dance", 400, 0.25);
saPrices.set("sjap_adder:the_x_slash_l", 500, 0.3);
saPrices.set("slashblade_sendims:unendurable_frenzy", 150, 0.1);

// 早期刀的新剑技，按上面的分档。
saPrices.set("slashblade_sendims:sculk_echo", 200, 0.1);
saPrices.set("slashblade_sendims:five_petal_plum", 150, 0.05);
saPrices.set("slashblade_sendims:yuzuki_drive", 200, 0.05);
saPrices.set("slashblade_sendims:faded_twofold", 150, 0.05);
saPrices.set("slashblade_sendims:ginkgo_fall", 200, 0.1);
saPrices.set("slashblade_sendims:orochi_bite", 200, 0.1);
saPrices.set("slashblade_sendims:ghost_wail", 200, 0.15);
saPrices.set("slashblade_sendims:crow_feathers", 200, 0.1);
saPrices.set("slashblade_sendims:gathering_clouds", 300, 0.15);
saPrices.set("slashblade_sendims:fox_fire", 200, 0.1);
saPrices.set("slashblade_sendims:evolution", 200, 0.1);
saPrices.set("slashblade_sendims:cf_night_slash", 200, 0.15);
saPrices.set("slashblade_sendims:cf_true_night_slash", 300, 0.2);
saPrices.set("slashblade_sendims:cf_holy_rend", 200, 0.15);
saPrices.set("slashblade_sendims:cf_terra_beam", 300, 0.2);

NativeEvents.onEvent($PerformSlashArtEvent, event => saPrices.onArt(event));
NativeEvents.onEvent($SuperSlashArtsReleaseEvent, event => saPrices.onSuper(event));
