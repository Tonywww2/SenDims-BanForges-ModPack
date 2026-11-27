// 气动工艺热源：给整合包里自然生成的冷热方块加上热属性（pneumaticcraft:heat_properties），机器类方块不在这里适配。
// 原版火、营火、岩浆块、冰雪、火把，以及 Quark 永冻石、植物魔法烈焰网等由气动工艺自带；所有流体按自身温度自动生效，都不在这里重复。
// temperature：温度（K，环境约 300 K）；resistance：热阻，越小传热越快；capacity：热容，被抽走或加入这么多热量后转化。
// cold：冷却（热量被抽完）后变成的方块；hot：加热（冷量用完）后变成的方块或流体。每个条目都有转化，不做无限热源或冷源。
// 配方 ID：sdbf:heat_properties/<命名空间>/<方块>。
ServerEvents.recipes(event => {
    let sources = [
        // 热源
        { block: 'minecraft:soul_fire', temperature: 1700, resistance: 1000, capacity: 1000, cold: { block: 'minecraft:air' } },
        { block: 'midnight:umbraflame', temperature: 1700, resistance: 1000, capacity: 1000, cold: { block: 'minecraft:air' } },
        { block: 'twilightforest:fire_jet', temperature: 1000, resistance: 500, capacity: 15000, cold: { block: 'twilightforest:smoker' } },
        { block: 'regions_unexplored:brimwood_log_magma', temperature: 1100, resistance: 500, capacity: 5000, cold: { block: 'regions_unexplored:brimwood_log' } },
        { block: 'regions_unexplored:ash_vent', temperature: 900, resistance: 500, capacity: 10000, cold: { block: 'minecraft:basalt' } },
        { block: 'darkerdepths:geyser', temperature: 800, resistance: 500, capacity: 15000, cold: { block: 'darkerdepths:aridrock' } },
        { block: 'ad_astra:infernal_spire_block', temperature: 750, resistance: 500, capacity: 10000, cold: { block: 'ad_astra:venus_stone' } },
        { block: 'undergarden:smog_vent', temperature: 600, resistance: 500, capacity: 10000, cold: { block: 'undergarden:depthrock' } },
        // 冷源
        { block: 'minecraft:powder_snow', temperature: 268, resistance: 300, capacity: 1000, hot: { block: 'minecraft:snow' } },
        { block: 'ad_astra:permafrost', temperature: 223, resistance: 500, capacity: 5000, hot: { block: 'minecraft:dirt' } },
        { block: 'aether:icestone', temperature: 243, resistance: 300, capacity: 8000, hot: { block: 'aether:holystone' } },
        { block: 'ancient_aether:wynd_ice', temperature: 258, resistance: 300, capacity: 6000, hot: { fluid: 'minecraft:water' } },
        { block: 'yungscavebiomes:ice_sheet', temperature: 263, resistance: 300, capacity: 250, hot: { block: 'minecraft:air' } },
        { block: 'yungscavebiomes:icicle', temperature: 263, resistance: 300, capacity: 250, hot: { block: 'minecraft:air' } },
        { block: 'regions_unexplored:icicle', temperature: 263, resistance: 300, capacity: 250, hot: { block: 'minecraft:air' } },
        // 土卫六：碎冰化成冰、寒冰化成蓝冰、甲烷浮冰化成液态甲烷，转化后的方块和流体仍是冷源
        { block: 'titan_moon:crushed_ice', temperature: 150, resistance: 300, capacity: 3000, hot: { block: 'minecraft:ice' } },
        { block: 'titan_moon:cryo_ice', temperature: 120, resistance: 200, capacity: 12000, hot: { block: 'minecraft:blue_ice' } },
        { block: 'titan_moon:packed_methane_ice', temperature: 90, resistance: 200, capacity: 8000, hot: { fluid: 'titan_moon:liquid_methane' } },
        { block: 'titan_moon:methane_ice_bloom', temperature: 90, resistance: 300, capacity: 500, hot: { block: 'minecraft:air' } },
        { block: 'titan_moon:cryovolcanic_geyser', temperature: 180, resistance: 200, capacity: 30000, hot: { block: 'titan_moon:titan_stone' } }
    ];

    sources.forEach(source => {
        let recipe = {
            type: 'pneumaticcraft:heat_properties',
            block: source.block,
            temperature: source.temperature,
            thermalResistance: source.resistance,
            heatCapacity: source.capacity
        };
        if (source.hot) recipe.transformHot = source.hot;
        if (source.cold) recipe.transformCold = source.cold;
        event.custom(recipe).id(`sdbf:heat_properties/${source.block.replace(':', '/')}`);
    });
});
