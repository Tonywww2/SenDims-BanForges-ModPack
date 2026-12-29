
MoreJSEvents.registerPotionBrewing(event => {
    event.removeByPotion('minecraft:turtle_master', null, null);
    event.removeByPotion('apotheosis:resistance', null, null);
    event.removeByPotion('apotheosis:flying', null, null);
    event.removeByPotion('minecraft:potion', null, null);

    event.removeByPotion(null, 'minecraft:turtle_helmet', null);
    event.removeByPotion(null, 'minecraft:shulker_shell', null);
    event.removeByPotion(null, 'minecraft:popped_chorus_fruit', null);

})

// 四种容器与其他药酿共用物品 ID。匹配药酿键，忽略剩余次数和自定义名称。
global.soulCrossVariants = () => {
    let variants = ['brew_vial', 'brew_flask', 'incense_stick', 'blood_pendant'].map(id =>
        Item.of('botania:' + id, {brewKey: 'botania:soul_cross'}).weakNBT()
    );
    variants.push(Item.of('minecraft:suspicious_stew', {
        Effects: [{'forge:effect_id': 'botania:soul_cross'}]
    }).weakNBT());
    return variants;
};

if (Platform.isLoaded('botania')) {
    let effects = Java.loadClass('vazkii.botania.common.brew.BotaniaMobEffects');
    let result = Java.loadClass('net.minecraftforge.eventbus.api.Event$Result');

    // 保留旧物品的注册信息，阻止旧药酿、吊坠、熏香和炖菜重新赋予噬魂。
    ForgeEvents.onEvent('net.minecraftforge.event.entity.living.MobEffectEvent$Applicable', event => {
        if (event.getEffectInstance().getEffect() == effects.soulCross) event.setResult(result.DENY);
    });
    ForgeEvents.onEvent('net.minecraftforge.event.entity.player.PlayerEvent$PlayerLoggedInEvent', event => {
        event.getEntity().removeEffect(effects.soulCross);
    });

    StartupEvents.modifyCreativeTab('botania:botania', event => {
        global.soulCrossVariants().forEach(variant => event.remove(variant));
    });
    StartupEvents.modifyCreativeTab('minecraft:food_and_drinks', event => {
        global.soulCrossVariants().forEach(variant => event.remove(variant));
    });
}
