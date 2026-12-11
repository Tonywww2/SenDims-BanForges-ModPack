// priority: 100
ServerEvents.highPriorityData(event => {
    let twilightBoss = (id, gearSet, size) => {
        let boss = bossMaterialBuilder(event, id, "twilight")
            .setWeight(75).setQuality(2).setSize(size ? size[0] : 1, size ? size[1] : 1)
            .addValidGearSet(gearSet).addDimension("twilightforest:twilight_forest")
            .setMinRarity("uncommon").setMaxRarity("rare");
        boss.forRarity("uncommon")
            .setEnchantChance(0.35)
            .setEnchantmentLevels([4, 2, 2, 4])
            .addEffect("minecraft:fire_resistance", 1.0)
            .addAttributeRange("minecraft:generic.max_health", "MULTIPLY_TOTAL", 0.1,
                10, 0.05)
            .addAttributeRange("minecraft:generic.attack_damage", "ADDITION", 1,
                10, 0.1)
            .addAttributeRange("minecraft:generic.movement_speed", "MULTIPLY_TOTAL", 0.1,
                10, 0.01)
            .addAttribute("minecraft:generic.knockback_resistance", "ADDITION", 0.7);
        boss.forRarity("rare")
            .setEnchantChance(0.45)
            .setEnchantmentLevels([8, 4, 4, 8])
            .addEffect("minecraft:fire_resistance", 1.0)
            .addAttributeRange("minecraft:generic.max_health", "MULTIPLY_TOTAL", 0.2,
                10, 0.05)
            .addAttributeRange("minecraft:generic.attack_damage", "ADDITION", 2,
                10, 0.1)
            .addAttributeRange("minecraft:generic.movement_speed", "MULTIPLY_TOTAL", 0.15,
                10, 0.01)
            .addAttribute("minecraft:generic.knockback_resistance", "ADDITION", 0.8);
        boss.build();
    };

    twilightBoss("twilightforest:death_tome", "#twilight");
    twilightBoss("minecraft:zombie", "#twilight");
    twilightBoss("minecraft:skeleton", "#twilight");
    twilightBoss("minecraft:spider", "#twilight");
    twilightBoss("twilightforest:minotaur", "#twilight");
    twilightBoss("twilightforest:yeti", "#twilight");
    twilightBoss("twilightforest:towerwood_borer", "#twilight");
    twilightBoss("twilightforest:carminite_broodling", "#twilight");
    twilightBoss("twilightforest:fire_beetle", "#twilight");
    twilightBoss("twilightforest:slime_beetle", "#twilight");
    twilightBoss("twilightforest:pinch_beetle", "#twilight");
    twilightBoss("twilightforest:redcap", "#twilight");
    twilightBoss("twilightforest:hostile_wolf", "#twilight");
    twilightBoss("twilightforest:hedge_spider", "#twilight");
    twilightBoss("twilightforest:death_tome", "#twilight");
    twilightBoss("twilightforest:wraith", "#twilight");
    twilightBoss("twilightforest:swarm_spider", "#twilight");
    twilightBoss("twilightforest:mist_wolf", "#twilight");

    twilightBoss("twilightforest:minotaur", "#twilight_2");
    twilightBoss("twilightforest:maze_slime", "#twilight_2");
    twilightBoss("twilightforest:giant_miner", "#twilight_2");
    twilightBoss("twilightforest:armored_giant", "#twilight_2");
    twilightBoss("twilightforest:winter_wolf", "#twilight_2");
    twilightBoss("twilightforest:troll", "#twilight_2");
    twilightBoss("twilightforest:adherent", "#twilight");
    twilightBoss("twilightforest:harbinger_cube", "#twilight_2");

    twilightBoss("twilightforest:ice_crystal", "#twilight_2");
    twilightBoss("twilightforest:snow_guardian", "#twilight_2");
    twilightBoss("twilightforest:stable_ice_core", "#twilight_2_bow");
    twilightBoss("twilightforest:unstable_ice_core", "#twilight_2_bow");
    // 2026-12-10：汇流首领只用在地面上活动、不会飞也不会瞬移的生物（docs/development/汇流首领-2026-12-10.md）
    twilightBoss("confluence:werewolf", "#twilight", [0.9, 2.2]);
    twilightBoss("confluence:zombie", "#twilight");
    twilightBoss("confluence:raincoat_zombie", "#twilight");
    twilightBoss("confluence:gnome", "#twilight");
    twilightBoss("confluence:nymph", "#twilight");
    twilightBoss("confluence:wooden_mimic", "#twilight");

})