// Confluence 接入 P9：汇流系列拔刀剑用到的物品。
// 泰拉刃在 LastSmith 研究台研究后得到研究笔记（刀本体保留），笔记用于「泰拉魔剑」（原「大地之刃」）的配方。
StartupEvents.registry('item', event => {

    event.create('terra_blade_research')
        .rarity('rare')
        .fireResistant()
        .texture('last_smith:item/scroll_double')
        .tag('last_smith:scroll');
});
