// 1.2.13 的旧刀会把 TextureName 保存在物品里。旧路径只在客户端读取时解析，避免改写玩家物品。
ClientEvents.highPriorityAssets(event => {
    let assets = Java.loadClass('com.tonywww.slashblade_sendims.client.confluence.ConfluenceClientAssets');
    let aliases = {
        lights_bane: 'lights_bane_standalone',
        blood_butcherer: 'blood_butcherer_standalone',
        excalibur: 'excalibur',
        true_nights_edge: 'true_nights_edge',
        true_excalibur: 'true_excalibur',
        true_terra_blade: 'terra_blade'
    };
    Object.keys(aliases).forEach(legacy => assets.blade(event.generator, legacy, aliases[legacy]));
});
