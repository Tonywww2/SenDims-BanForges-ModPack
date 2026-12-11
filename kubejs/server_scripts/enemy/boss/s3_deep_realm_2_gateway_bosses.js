// priority: 100
ServerEvents.highPriorityData(event => {
    let deepRealm2Boss = (id, size) => {
        let boss = bossMaterialBuilder(event, id, "deep_realm_2")
            .setWeight(75).setQuality(2).setSize(size ? size[0] : 1, size ? size[1] : 1)
            .addValidGearSet("#the_nether").addDimension("sdbf:deep_realm_level_2")
            .setMinRarity("rare").setMaxRarity("epic");
        boss.forRarity("rare")
            .setEnchantChance(0.5)
            .setEnchantmentLevels([16, 16, 2, 2])
            .addEffect("minecraft:fire_resistance", 1.0)
            .addAttributeRange("minecraft:generic.max_health", "MULTIPLY_TOTAL", 0.1,
                10, 0.015)
            .addAttributeRange("minecraft:generic.attack_damage", "ADDITION", 1,
                10, 0.75)
            .addAttributeRange("minecraft:generic.movement_speed", "MULTIPLY_TOTAL", 0.15,
                10, 0.01)
            .addAttribute("minecraft:generic.knockback_resistance", "ADDITION", 0.85);
        boss.forRarity("epic")
            .setEnchantChance(0.7)
            .setEnchantmentLevels([24, 24, 2, 2])
            .addEffect("minecraft:fire_resistance", 1.0)
            .addAttributeRange("minecraft:generic.max_health", "MULTIPLY_TOTAL", 0.2,
                10, 0.015)
            .addAttributeRange("minecraft:generic.attack_damage", "ADDITION", 2,
                10, 0.75)
            .addAttributeRange("minecraft:generic.movement_speed", "MULTIPLY_TOTAL", 0.2,
                10, 0.015)
            .addAttribute("minecraft:generic.knockback_resistance", "ADDITION", 0.9);
        boss.build();
    };

    // deepRealm2Boss("confluence:pixie");
    deepRealm2Boss("confluence:possessed_armor");
    // deepRealm2Boss("confluence:granite_elemental");
    // 2026-12-10：汇流首领只用在地面上活动、不会飞也不会瞬移的生物（docs/development/汇流首领-2026-12-10.md）
    deepRealm2Boss("confluence:unicorn", [1.4, 2.25]);
    deepRealm2Boss("confluence:luminous_slime");
    deepRealm2Boss("confluence:light_mummy");
    deepRealm2Boss("confluence:light_lamia");
    deepRealm2Boss("confluence:dreamer_ghoul");
    deepRealm2Boss("confluence:armored_skeleton");
})