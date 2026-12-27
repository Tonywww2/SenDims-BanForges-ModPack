// priority: 100
// 按脚本重载一次性传递表格。模板按引用去重，运行时不再从 Rhino 逐个读取怪物属性。
let $MobScaling = Java.loadClass('com.tonywww.slashblade_sendims.kubejs.MobScaling');
let buildMobScaling = () => {
    let templates = [type0];
    let data = {
        order: stageOrder, attack: atkFloat, health: hpFloat, armor: armorFloat,
        eliteMagic: eliteMagic, magicOverrides: enemyMagicOverrides,
        scale: additionalStageScale, templates: templates, encounters: buildEnemyEncounters(),
        mobs: [], excluded: [], dimensions: {}, special: {}
    };
    let add = (id, template, offset, twilight) => {
        let index = templates.indexOf(template);
        if (index < 0) index = templates.push(template) - 1;
        data.mobs.push([id, index, offset, twilight]);
    };
    mobTypes.forEach((template, id) => add(id, template, 0, false));
    twilightRegionTypes.forEach((row, id) => add(id, row[0], row[1], true));
    entityBlackList.forEach(id => data.excluded.push(id));
    dimensionStages.forEach((stage, dim) => data.dimensions[dim] = stage);
    dimensionSpecialRule.forEach((rule, dim) => data.special[dim] = rule);
    return new $MobScaling(JSON.stringify(data));
};
let mobScaling = buildMobScaling();

EntityEvents.spawned('minecraft:ender_dragon', event => {
    event.entity.setAttributeBaseValue('minecraft:generic.knockback_resistance', 1.0);
});

EntityEvents.spawned(event => {
    if (mobScaling.spawn(event.entity, difficultyRules)) event.cancel();
});

global.reapplyDefaultDifficultyOnPlayerHit = (entity, player) => {
    if (player) mobScaling.hit(entity, player, difficultyRules);
};
