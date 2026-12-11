// priority: 100
ServerEvents.highPriorityData(event => {
    let abBoss = (id, size) => {
        let boss = bossMaterialBuilder(event, id, "asteroid_belt")
            .setWeight(75).setQuality(2).setSize(size ? size[0] : 1, size ? size[1] : 1)
            .addValidGearSet("#moon").addDimension("sdbf:asteroid_belt")
            .setMinRarity("epic").setMaxRarity("mythic");
        boss.forRarity("epic")
            .setEnchantChance(0.7)
            .setEnchantmentLevels([32, 32, 4, 4])
            .addEffect("minecraft:fire_resistance", 1.0)
            .addAttributeRange("minecraft:generic.max_health", "MULTIPLY_TOTAL", 0.1,
                10, 0.015)
            .addAttributeRange("minecraft:generic.attack_damage", "ADDITION", 1,
                10, 0.75)
            .addAttributeRange("minecraft:generic.movement_speed", "MULTIPLY_TOTAL", 0.1,
                10, 0.015)
            .addAttribute("minecraft:generic.knockback_resistance", "ADDITION", 0.9);
        boss.forRarity("mythic")
            .setEnchantChance(0.9)
            .setEnchantmentLevels([48, 48, 12, 12])
            .addEffect("minecraft:fire_resistance", 1.0)
            .addAttributeRange("minecraft:generic.max_health", "MULTIPLY_TOTAL", 0.2,
                10, 0.015)
            .addAttributeRange("minecraft:generic.attack_damage", "ADDITION", 2,
                10, 0.75)
            .addAttributeRange("minecraft:generic.movement_speed", "MULTIPLY_TOTAL", 0.15,
                10, 0.015)
            .addAttribute("minecraft:generic.knockback_resistance", "ADDITION", 1.0);
        boss.build();
    };

    // abBoss('confluence:demon_eye');
    // abBoss('confluence:meteor_head');
    // abBoss('confluence:wandering_eye_fish');
    // abBoss('confluence:wyvern');
    abBoss('minecraft:zombie');
    abBoss('minecraft:skeleton');
    abBoss('minecraft:creeper');
    abBoss('ad_astra:sulfur_creeper');
    abBoss('minecraft:cave_spider');
    abBoss('minecraft:spider');
    // 2026-12-10：汇流首领只用在地面上活动、不会飞也不会瞬移的生物（docs/development/汇流首领-2026-12-10.md）
    abBoss('confluence:martian_officer');
    abBoss('confluence:martian_engineer');
    abBoss('confluence:granite_golem', [1.7, 2.3]);
    abBoss('confluence:rock_golem', [1.5, 2.0]);

})