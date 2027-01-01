// Confluence 接入 P4a：深境里的邪恶之地、神圣之地掉魂。
// 常规世界下，Confluence 只在 y < 0 的洞穴里掉魂，深境一层、二层从 y 0 开始，按维度和群系补足。
// 不要挖掘和天顶世界自带不限高度的掉魂判定（20% / 专家及以上 36%），只让原生逻辑掷一次。
// Confluence 进入困难模式后，在深境一层的腐化、猩红群系击杀敌怪，20% 掉暗影之魂；
// 在深境二层的神圣之地击杀敌怪，20% 掉光明之魂（神圣之地群系加进 confluence:the_hallow 标签后自动生效）。
// 和 Confluence 一样：只算敌怪，不要求玩家击杀；首领、普通史莱姆等 confluence:do_not_drops_evil_soul 里的怪不掉。
let $EvilSoulEnemy = Java.loadClass('net.minecraft.world.entity.monster.Enemy');
let $EvilSoulSeeds = Java.loadClass('com.tonywww.slashblade_sendims.seed.SeedRules');
let $EvilSoulTagKey = Java.loadClass('net.minecraft.tags.TagKey');
let $EvilSoulRegistries = Java.loadClass('net.minecraft.core.registries.Registries');
let $EvilSoulResourceLocation = Java.loadClass('net.minecraft.resources.ResourceLocation');
let $EvilSoulModUtils = null;
try {
    $EvilSoulModUtils = Java.loadClass('org.confluence.mod.util.ModUtils');
} catch (e) {
    $EvilSoulModUtils = null;
}

let EVIL_SOUL_CHANCE = 0.2;
let EVIL_SOUL_EXCLUDED = $EvilSoulTagKey.create($EvilSoulRegistries.ENTITY_TYPE,
    new $EvilSoulResourceLocation('confluence', 'do_not_drops_evil_soul'));

let evilSoulHardmode = () => {
    if (!$EvilSoulModUtils) return false;
    try {
        return !!$EvilSoulModUtils.isHardmode();
    } catch (e) {
        return false;
    }
};

let canDropEvilSoul = entity => entity instanceof $EvilSoulEnemy
    && !entity.getEntityType().is(EVIL_SOUL_EXCLUDED)
    && evilSoulHardmode()
    && !$EvilSoulSeeds.underground(entity.level)
    && !$EvilSoulSeeds.zenith(entity.level);

LootJS.modifiers(event => {
    event.addLootTypeModifier(LootType.ENTITY)
        .anyDimension(['sdbf:deep_realm_level_1'])
        .anyBiome('#confluence:the_corruption', '#confluence:the_crimson')
        .pool(p => {
            p.entityPredicate(entity => canDropEvilSoul(entity));
            p.randomChance(EVIL_SOUL_CHANCE);
            p.addLoot('confluence:soul_of_night');
        });

    event.addLootTypeModifier(LootType.ENTITY)
        .anyDimension(['sdbf:deep_realm_level_2'])
        .anyBiome('#confluence:the_hallow')
        .pool(p => {
            p.entityPredicate(entity => canDropEvilSoul(entity));
            p.randomChance(EVIL_SOUL_CHANCE);
            p.addLoot('confluence:soul_of_light');
        });
});
