// priority: 20
// 星界宝石的加工与强化。这些物品的配方在 server_scripts/recipes/astral_gems.js。
AstralGems.processing({
    // 每颗宝石最多强化几次
    maxEnhancements: 10,
    // 三维抽取：range 越大，越难接近上限；幸运按 luckBonus × 幸运 ÷ (luckScale + 幸运) 提高成功率
    // negativePower 是负面词条大小的幂次；version 写入宝石数据，改动抽取方式时加 1
    roll: { range: 500, luckScale: 100, luckBonus: 0.001, negativePower: 2, version: 2 },
    // baseSuccess 决定三维；extraAffix 是第 2 到 5 条词条各自出现的概率；positiveAffix 是正面词条的概率；
    // affixPower 是正面词条大小的幂次，越小越容易出高数值
    agents: {
        'kubejs:astral_gem_agent_low': {
            tier: 'low', baseSuccess: 0.95, extraAffix: 0.25, positiveAffix: 0.55, affixPower: 3
        },
        'kubejs:astral_gem_agent_mid': {
            tier: 'mid', baseSuccess: 0.97, extraAffix: 0.50, positiveAffix: 0.70, affixPower: 2
        },
        'kubejs:astral_gem_agent_high': {
            tier: 'high', baseSuccess: 0.98, extraAffix: 0.75, positiveAffix: 0.85, affixPower: 1
        }
    },
    // 强化剂: [三维, 数值]；留空表示移除全部负面词条
    enhancers: {
        'kubejs:astral_gem_cleanser': [],
        'kubejs:astral_gem_shaper': ['size', 10],
        'kubejs:astral_gem_purifier': ['purity', 4],
        'kubejs:astral_gem_polisher': ['polish', 2]
    }
});
