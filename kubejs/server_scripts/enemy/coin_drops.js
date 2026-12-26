// priority: -10
// 汇流钱币：玩家击杀的敌怪按难度阶段掉落。
// 普通敌怪和精英只认自然刷新、随结构或事件出现的，以及网关里的；刷怪笼、召唤、刷怪蛋、史莱姆分裂出来的都不掉。
// 首领不看刷新方式：暮色、灾变等首领由一次性的召唤方块放出，记录的也是「刷怪笼」。
// 不用 Confluence 自带的敌怪掉钱（confluence-common.toml 的 enemyDropsMoney）：它不看阶段，也不区分刷怪笼。
// 本文件优先级低于 apoth_boss_drop.js，钱币不参与玩家掉落倍率。

let COIN_DROPS = {
    // 每只普通敌怪的平均价值，单位为铜币（100 铜 = 1 银，100 银 = 1 金）；实际在 0.5～1.5 倍之间浮动
    stageValue: {
        '0_1': 50,
        '1_1': 100, '1_2': 200, '1_3': 300, '1_4': 400,
        '2_1': 600, '2_2': 800, '2_3': 1200,
        '3_1': 2000, '3_2': 3000, '3_3': 4000,
        '4_1': 6000, '4_2': 10000
    },
    elite: 4,
    boss: 20,
    spawnTypes: ['NATURAL', 'CHUNK_GENERATION', 'STRUCTURE', 'EVENT', 'PATROL', 'TRIGGERED'],
    // 单独指定倍数，不看刷新方式：吞噬者按头部算一个首领，幻影骑士一次六只；首领的分身、体节和中立的绒毛牛不掉
    special: {
        'dog:devourer_head': 20,
        'twilightforest:knight_phantom': 4,
        'deep_aether:eots_segment': 0,
        'elder_bosses:promised_consort_clone': 0,
        'ancient_aether:fluffalo': 0
    },
    coins: [['confluence:gold_coin', 10000], ['confluence:silver_coin', 100], ['confluence:copper_coin', 1]]
};

let coinMultiplier = entity => {
    let id = String(entity.type);
    let special = COIN_DROPS.special[id];
    if (special !== undefined) return special;
    let template = (twilightRegionTypes.get(id) || [mobTypes.get(id)])[0];
    let elite = template === typeAE || template === bossType1W;
    if (template && template.isBoss && !elite) return COIN_DROPS.boss;
    if (!entity.isMonster()) return 0;
    let counted = COIN_DROPS.spawnTypes.includes(String(entity.getSpawnType()))
        || entity.forgePersistentData.contains('gateways.owner');
    return counted ? (elite ? COIN_DROPS.elite : 1) : 0;
};

EntityEvents.drops(event => {
    let entity = event.entity;
    if (entity.isPlayer()) return;
    let killer = entity.getKillCredit();
    if (!killer || !killer.isPlayer() || killer.isFake()) return;
    let average = COIN_DROPS.stageValue[String(entity.forgePersistentData.getString('sbsd.diff'))] || 0;
    let value = average * coinMultiplier(entity) * (0.5 + Math.random());
    if (value < 1) return;
    // 只掉一堆：用能装下的最大面额，零头按概率进一
    let coin = COIN_DROPS.coins.find(row => value >= row[1]);
    event.addDrop(Item.of(coin[0], Math.floor(value / coin[1] + Math.random())));
});
