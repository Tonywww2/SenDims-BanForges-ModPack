// priority: 100
ServerEvents.highPriorityData(event => {
    let deepRealm1Boss = (id) => {
        let boss = bossMaterialBuilder(event, id, "deep_realm_1")
            .setWeight(75).setQuality(2).setSize(1, 1)
            .addValidGearSet("#none").addDimension("sdbf:deep_realm_level_1")
            .setMinRarity("uncommon").setMaxRarity("rare");
        boss.forRarity("uncommon")
            .setEnchantChance(0.25)
            .setEnchantmentLevels([0, 0, 0, 0])
            .addEffect("minecraft:fire_resistance", 1.0)
            .addAttributeRange("minecraft:generic.max_health", "MULTIPLY_TOTAL", 0.1,
                10, 0.05)
            .addAttributeRange("minecraft:generic.attack_damage", "ADDITION", 1,
                10, 0.1)
            .addAttributeRange("minecraft:generic.movement_speed", "MULTIPLY_TOTAL", 0.05,
                10, 0.01)
            .addAttribute("minecraft:generic.knockback_resistance", "ADDITION", 0.5);
        boss.forRarity("rare")
            .setEnchantChance(0.35)
            .setEnchantmentLevels([0, 0, 0, 0])
            .addEffect("minecraft:fire_resistance", 1.0)
            .addAttributeRange("minecraft:generic.max_health", "MULTIPLY_TOTAL", 0.15,
                10, 0.05)
            .addAttributeRange("minecraft:generic.attack_damage", "ADDITION", 1,
                10, 0.1)
            .addAttributeRange("minecraft:generic.movement_speed", "MULTIPLY_TOTAL", 0.1,
                10, 0.01)
            .addAttribute("minecraft:generic.knockback_resistance", "ADDITION", 0.6);
        boss.build();
    };

    deepRealm1Boss("confluence:blue_slime");
    deepRealm1Boss("confluence:purple_slime");
    deepRealm1Boss("confluence:green_slime");
    deepRealm1Boss("confluence:red_slime");
    deepRealm1Boss("confluence:yellow_slime");
    deepRealm1Boss("confluence:black_slime");
    deepRealm1Boss("confluence:pink_slime");
    deepRealm1Boss("confluence:dungeon_slime");
    deepRealm1Boss("confluence:desert_slime");
    deepRealm1Boss("confluence:green_dumpling_slime");
    deepRealm1Boss("confluence:swamp_slime");
    deepRealm1Boss("confluence:jungle_slime");
    deepRealm1Boss("confluence:golden_slime");
    // deepRealm1Boss("confluence:jungle_bat");
    deepRealm1Boss("confluence:snatcher");
    deepRealm1Boss("confluence:man_eater");
    deepRealm1Boss("confluence:hornet");
    deepRealm1Boss("confluence:ice_slime");
    // deepRealm1Boss("confluence:ice_bat");
    deepRealm1Boss("confluence:lava_slime");
    // deepRealm1Boss("confluence:hell_bat");
    deepRealm1Boss("confluence:crimslime");
    deepRealm1Boss("confluence:corrupt_slime");
    deepRealm1Boss("confluence:tropic_slime");
    // deepRealm1Boss("confluence:demon_eye");
    deepRealm1Boss("confluence:blood_crawler");
    deepRealm1Boss("confluence:bloody_spore");
    deepRealm1Boss("confluence:spore_skeleton");
    deepRealm1Boss("confluence:spore_zombie");
    deepRealm1Boss("confluence:hat_spore_zombie");
    deepRealm1Boss("confluence:decayeder");
    deepRealm1Boss("confluence:devourer");
    deepRealm1Boss("confluence:giant_shelly");
    deepRealm1Boss("confluence:giant_worm");
    deepRealm1Boss("confluence:dark_caster");
    deepRealm1Boss("confluence:undead_viking");
    deepRealm1Boss("confluence:goblin_sorcerer");
    deepRealm1Boss("confluence:goblin_archer");
    deepRealm1Boss("confluence:goblin_peon");
    deepRealm1Boss("confluence:goblin_warrior");
    deepRealm1Boss("confluence:goblin_thief");
    deepRealm1Boss("confluence:goblin_scout");
    deepRealm1Boss("confluence:anger_goblin");
    deepRealm1Boss("confluence:nymph");
    // deepRealm1Boss("confluence:cave_bat");
    // deepRealm1Boss("confluence:spore_bat");
    deepRealm1Boss("confluence:tomb_crawler");
    deepRealm1Boss("confluence:antlion_swarmer");
    deepRealm1Boss("confluence:giant_antlion_swarmer");
    deepRealm1Boss("confluence:harpy");
    // deepRealm1Boss("confluence:demon");
    deepRealm1Boss("confluence:voodoo_demon");
    // deepRealm1Boss("confluence:drippler");
    deepRealm1Boss("confluence:blood_zombie");
    // deepRealm1Boss("confluence:wandering_eye_fish");
    // deepRealm1Boss("confluence:ghost");
    deepRealm1Boss("confluence:crimera");
    // deepRealm1Boss("confluence:eater_of_souls");
    deepRealm1Boss("confluence:face_monster");
    deepRealm1Boss("confluence:fire_imp");
    deepRealm1Boss("confluence:snow_flinx");
    deepRealm1Boss("confluence:anger_bones");
    deepRealm1Boss("confluence:short_bones");
    deepRealm1Boss("confluence:big_bones");
    deepRealm1Boss("confluence:big_anger_bones");
    deepRealm1Boss("confluence:big_muscle_anger_bones");
    deepRealm1Boss("confluence:big_helmet_anger_bones");
    // deepRealm1Boss("confluence:cursed_skull");

})