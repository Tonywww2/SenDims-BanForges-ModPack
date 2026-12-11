// priority: 100
ServerEvents.highPriorityData(event => {
    let aetherBoss = (id) => {
        let boss = bossMaterialBuilder(event, id, "aether")
            .setWeight(75).setQuality(2).setSize(1, 1)
            .addValidGearSet("#aether").addDimension("aether:the_aether")
            .setMinRarity("uncommon").setMaxRarity("rare");
        boss.forRarity("uncommon")
            .setEnchantChance(0.55)
            .setEnchantmentLevels([4, 2, 2, 4])
            .addEffect("minecraft:fire_resistance", 1.0)
            .addAttributeRange("minecraft:generic.max_health", "MULTIPLY_TOTAL", 0.15,
                10, 0.01)
            .addAttributeRange("minecraft:generic.attack_damage", "ADDITION", 1,
                10, 0.1)
            .addAttributeRange("minecraft:generic.movement_speed", "MULTIPLY_TOTAL", 0.1,
                10, 0.01)
            .addAttribute("minecraft:generic.knockback_resistance", "ADDITION", 0.7);
        boss.forRarity("rare")
            .setEnchantChance(0.65)
            .setEnchantmentLevels([6, 4, 4, 6])
            .addEffect("minecraft:fire_resistance", 1.0)
            .addAttributeRange("minecraft:generic.max_health", "MULTIPLY_TOTAL", 0.2,
                10, 0.01)
            .addAttributeRange("minecraft:generic.attack_damage", "ADDITION", 2,
                10, 0.1)
            .addAttributeRange("minecraft:generic.movement_speed", "MULTIPLY_TOTAL", 0.15,
                10, 0.01)
            .addAttribute("minecraft:generic.knockback_resistance", "ADDITION", 0.8);
        boss.build();
    };

    aetherBoss("aether:aechor_plant");
    aetherBoss("aether:blue_swet");
    aetherBoss("aether:cockatrice");
    aetherBoss("aether:fire_minion");
    aetherBoss("aether:golden_swet");
    aetherBoss("aether:mimic");
    aetherBoss("aether:sentry");
    aetherBoss("aether:valkyrie");
    aetherBoss("aether:zephyr");
    aetherBoss("deep_aether:venomite");
    aetherBoss("aether_redux:vanilla_swet");
    // 2026-12-10：汇流首领只用在地面上活动、不会飞也不会瞬移的生物（docs/development/汇流首领-2026-12-10.md）
    aetherBoss("confluence:golden_slime");
    aetherBoss("confluence:pink_slime");
    aetherBoss("confluence:angry_tumbler");

})