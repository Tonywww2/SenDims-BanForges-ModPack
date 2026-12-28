// priority: -100
// DLC3 怪物生命倍率（平衡模型第 1 节；按平衡调整方案第 1.8 节，2026-12-09 作者审定）：
// max(1, (1 + T/2) × 0.9)，乘到主包 enemy/enemy_attributes_patterns.js 的 additionalStageScale 生命一列。攻击、护甲、魔抗不变。
// 本文件与主包脚本同一作用域，在主包脚本之后执行。主包每次加载都会重建这张表，所以每次只乘一次。
// 主包 enemy/enemy_attributes.js 加载时已把表交给 Java，乘完要重建 mobScaling 才生效。
let sdbfDlc3MobHealth = {
    '2_1': 1.03, '2_2': 1.06, '2_3': 1.08,
    '3_1': 1.15, '3_2': 1.19, '3_3': 1.24,
    '4_1': 1.30, '4_2': 1.40
}

Object.keys(sdbfDlc3MobHealth).forEach(stage => {
    additionalStageScale[stage][1] = additionalStageScale[stage][1] * sdbfDlc3MobHealth[stage]
})
mobScaling = buildMobScaling()
console.info('[SDBF DLC3] 怪物生命倍率已乘到 additionalStageScale')
