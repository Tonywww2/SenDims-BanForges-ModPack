// priority: 100
ServerEvents.highPriorityData(event => {
    let netherBoss = (id, is_terra) => {
        let boss = bossMaterialBuilder(event, id, "the_nether")
            .setWeight(75).setQuality(2).setSize(1, 1)
            .addValidGearSet("#the_nether").addDimension("minecraft:the_nether")
            .setMinRarity("rare").setMaxRarity("rare");
        boss.forRarity("rare")
            .setEnchantChance(0.5)
            .setEnchantmentLevels([16, 16, 2, 2])
            .addEffect("minecraft:fire_resistance", 1.0)
            .addAttributeRange("minecraft:generic.max_health", "MULTIPLY_TOTAL", is_terra ? 0 : 0.1,
                is_terra ? 5 : 10, 0.01)
            .addAttributeRange("minecraft:generic.attack_damage", "ADDITION", is_terra ? 0 : 1,
                is_terra ? 5 : 10, 0.5)
            .addAttributeRange("minecraft:generic.movement_speed", "MULTIPLY_TOTAL", is_terra ? 0 : 0.15,
                is_terra ? 5 : 10, 0.01)
            .addAttribute("minecraft:generic.knockback_resistance", "ADDITION", is_terra ? 0 : 0.8);
        boss.build();
    };

    // netherBoss("confluence:hell_bat", true);
    // netherBoss("confluence:crimera", true);
    // netherBoss("confluence:fire_imp", true);
    // netherBoss("confluence:drippler", true);
    // netherBoss("confluence:wandering_eye_fish", true);
    // 2026-12-10：汇流首领只用在地面上活动、不会飞也不会瞬移的生物（docs/development/汇流首领-2026-12-10.md）
    netherBoss("confluence:lava_slime");
    netherBoss("confluence:shadow_mimic");
    netherBoss("confluence:face_monster");
    netherBoss("confluence:herpling");

})