// 星界宝石系统的配方：容器、空徽章、加工剂、耀魂精炼、强化剂。移除的配方 ID 写在 remove.js。
// 组合锻造在锻造皮革垫上进行，材料最多 12 组；每种加工剂和强化剂另有更划算的压力室配方。
ServerEvents.recipes(event => {
    let plain = text => {
        let stack = Item.of(text);
        return { item: stack.id, count: stack.count };
    };
    // 不比对 NBT，因此要带一个总是通过的数据条件
    let input = text => ({ stack: plain(text), data_predicate: 'sdbf:any_data', exact_data: false });
    let forging = (id, result, clicks, inputs) => event.custom({
        type: 'deeprealm_4th:combination_forging', result: plain(result), ingredients: inputs.map(input),
        clicks: clicks, cooldown: 5, levels: 0
    }).id('sdbf:astral/' + id);
    let pressure = (id, result, bar, inputs) => event.custom({
        type: 'pneumaticcraft:pressure_chamber', results: [plain(result)], pressure: bar,
        inputs: inputs.map(text => Object.assign({ type: 'pneumaticcraft:stacked_item' }, plain(text)))
    }).id('sdbf:astral/' + id + '_pressure');

    // 容器。升级时躯体里的填充物随之迁入新容器
    event.shaped('deeprealm_4th:base_container', ['AGA', 'GMG', 'AGA'], {
        A: 'minecraft:amethyst_shard', G: 'titan_moon:meteoric_iron_ingot', M: 'deeprealm_4th:star_slurry'
    }).id('sdbf:astral/base_container');
    let upgrade = (kind, inputs) => event.custom({
        type: 'deeprealm_4th:combination_forging', result: plain('kubejs:astral_' + kind),
        ingredients: [Object.assign({ name: 'body' }, input('deeprealm_4th:base_container'))].concat(inputs.map(input)),
        clicks: 6, cooldown: 5, levels: 30, data_transform: 'sdbf:astral_container_upgrade'
    }).id('sdbf:astral/container_' + kind);
    upgrade('rune', [
        '2x elder_bosses:gate_fragment', '4x deeprealm_4th:stabilized_star_slurry', 'slashblade:proudsoul_crystal',
        'elder_bosses:rune_fragment', '8x minecraft:amethyst_block'
    ]);
    upgrade('frame', [
        '2x elder_bosses:gate_fragment', '4x deeprealm_4th:stabilized_star_slurry', 'slashblade:proudsoul_crystal',
        '4x deeprealm_4th:projection_frame', '4x deeprealm_4th:astral_lens', '16x titan_moon:cryo_alloy_ingot'
    ]);

    forging('empty_badge', 'kubejs:astral_gem_badge', 2, [
        'titan_moon:cryo_alloy_ingot', 'titan_moon:azotosome_sheet', 'deeprealm_4th:stabilized_star_slurry',
        'deeprealm_4th:astral_lens'
    ]);

    // 加工剂
    forging('agent_low', '2x kubejs:astral_gem_agent_low', 2, [
        'titan_moon:meteoric_iron_ingot', '16x titan_moon:cryo_carapace', '8x titan_moon:tholin_silk_sac',
        'deeprealm_4th:star_slurry_blank', '2x slashblade:proudsoul'
    ]);
    pressure('agent_low', '3x kubejs:astral_gem_agent_low', 1.5, [
        'titan_moon:meteoric_iron_ingot', '24x titan_moon:cryo_carapace', '16x titan_moon:tholin_silk_sac',
        '2x deeprealm_4th:star_slurry_blank', '4x slashblade:proudsoul'
    ]);
    forging('agent_mid', '2x kubejs:astral_gem_agent_mid', 4, [
        '16x titan_moon:cryo_alloy_ingot', '8x titan_moon:azotosome_sheet', 'titan_moon:polyphosphazene_coenzyme',
        'deeprealm_4th:stabilized_star_slurry', 'deeprealm_4th:astral_lens', 'slashblade:proudsoul_sphere'
    ]);
    pressure('agent_mid', '3x kubejs:astral_gem_agent_mid', 2.5, [
        '24x titan_moon:cryo_alloy_ingot', '16x titan_moon:azotosome_sheet', 'titan_moon:polyphosphazene_coenzyme',
        '2x deeprealm_4th:stabilized_star_slurry', '2x deeprealm_4th:astral_lens', '2x slashblade:proudsoul_sphere'
    ]);
    forging('agent_high', 'kubejs:astral_gem_agent_high', 6, [
        '16x titan_moon:cryo_alloy_ingot', '16x titan_moon:azotosome_sheet', '2x titan_moon:polyphosphazene_coenzyme',
        '2x deeprealm_4th:stabilized_star_slurry', 'deeprealm_4th:astral_lens', '8x titan_moon:tough_neural_gland',
        'elder_bosses:gate_fragment', 'slashblade:proudsoul_crystal'
    ]);
    pressure('agent_high', '2x kubejs:astral_gem_agent_high', 3.5, [
        '24x titan_moon:cryo_alloy_ingot', '24x titan_moon:azotosome_sheet', '3x titan_moon:polyphosphazene_coenzyme',
        '3x deeprealm_4th:stabilized_star_slurry', '2x deeprealm_4th:astral_lens', '16x titan_moon:tough_neural_gland',
        '2x elder_bosses:gate_fragment', '2x slashblade:proudsoul_crystal'
    ]);

    // 耀魂精炼
    forging('soul_ingot', 'slashblade:proudsoul_ingot', 2, [
        '4x slashblade:proudsoul', '2x titan_moon:meteoric_iron_ingot', 'titan_moon:ammonia_salt'
    ]);
    forging('soul_sphere', 'slashblade:proudsoul_sphere', 3, [
        '3x slashblade:proudsoul_ingot', 'titan_moon:polyphosphazene_coenzyme', 'titan_moon:azotosome_sheet'
    ]);
    forging('soul_crystal', 'slashblade:proudsoul_crystal', 4, [
        '3x slashblade:proudsoul_sphere', 'deeprealm_4th:astral_lens', 'deeprealm_4th:stabilized_star_slurry'
    ]);

    // 强化剂
    forging('enhancement_cleanse', '2x kubejs:astral_gem_cleanser', 2, [
        '16x titan_moon:toxic_gland', 'deeprealm_4th:stabilized_star_slurry', 'titan_moon:polyphosphazene_coenzyme',
        'titan_moon:ammonia_salt', 'slashblade:proudsoul_crystal'
    ]);
    pressure('enhancement_cleanse', '8x kubejs:astral_gem_cleanser', 2.5, [
        '48x titan_moon:toxic_gland', '3x deeprealm_4th:stabilized_star_slurry',
        '3x titan_moon:polyphosphazene_coenzyme', '3x titan_moon:ammonia_salt', '4x slashblade:proudsoul_crystal'
    ]);
    forging('enhancement_size', '2x kubejs:astral_gem_shaper', 2, [
        '16x titan_moon:cryo_carapace', '2x titan_moon:meteoric_iron_ingot', 'deeprealm_4th:stabilized_star_slurry',
        'titan_moon:azotosome_sheet', 'slashblade:proudsoul_ingot'
    ]);
    pressure('enhancement_size', '8x kubejs:astral_gem_shaper', 2.5, [
        '48x titan_moon:cryo_carapace', '6x titan_moon:meteoric_iron_ingot', '3x deeprealm_4th:stabilized_star_slurry',
        '3x titan_moon:azotosome_sheet', '4x slashblade:proudsoul_ingot'
    ]);
    forging('enhancement_purity', '2x kubejs:astral_gem_purifier', 2, [
        '8x titan_moon:aero_membrane', 'titan_moon:polyphosphazene_coenzyme', 'deeprealm_4th:stabilized_star_slurry',
        '2x titan_moon:ammonia_salt', 'slashblade:proudsoul_sphere'
    ]);
    pressure('enhancement_purity', '8x kubejs:astral_gem_purifier', 2.5, [
        '24x titan_moon:aero_membrane', '3x titan_moon:polyphosphazene_coenzyme',
        '3x deeprealm_4th:stabilized_star_slurry', '6x titan_moon:ammonia_salt', '4x slashblade:proudsoul_sphere'
    ]);
    forging('enhancement_polish', '2x kubejs:astral_gem_polisher', 2, [
        '16x titan_moon:tholin_silk_sac', 'deeprealm_4th:astral_lens', 'deeprealm_4th:stabilized_star_slurry',
        'titan_moon:silicon_dust', 'slashblade:proudsoul_sphere'
    ]);
    pressure('enhancement_polish', '8x kubejs:astral_gem_polisher', 2.5, [
        '48x titan_moon:tholin_silk_sac', '3x deeprealm_4th:astral_lens', '3x deeprealm_4th:stabilized_star_slurry',
        '3x titan_moon:silicon_dust', '4x slashblade:proudsoul_sphere'
    ]);
});
