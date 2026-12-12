// 1.2.13 的旧刀会把 TextureName 保存在物品里。旧路径只在客户端读取时解析，避免改写玩家物品。
ClientEvents.highPriorityAssets(event => {
    const aliases = {
        lights_bane: 'lights_bane_standalone',
        blood_butcherer: 'blood_butcherer_standalone',
        excalibur: 'excalibur',
        true_nights_edge: 'true_nights_edge',
        true_excalibur: 'true_excalibur',
        true_terra_blade: 'terra_blade'
    };
    Object.keys(aliases).forEach(legacy => {
        const from = ResourceLocation.parse('confluence:textures/item/projectile/zenith/' + legacy + '.png');
        const to = ResourceLocation.parse('confluence:textures/item/sword/' + aliases[legacy] + '.png');
        event.generator.add(from, () => {
            const stream = Client.getResourceManager().open(to);
            try {
                return stream.readAllBytes();
            } finally {
                stream.close();
            }
        });
    });
});
