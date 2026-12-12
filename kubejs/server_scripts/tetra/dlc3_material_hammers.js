// 按 DLC3 的 material_traits.json 分阶段。仅列出扩展自己的材料（dlc、registered）。
// 合并 requiredTools，保留扩展的材质、属性和工具等级。键名省略共同的 dlc3_ 前缀。
ServerEvents.highPriorityData(event => {
    if (!Platform.isLoaded("sdbf_dlc3_tetra")) return;

    let requireHammer = (tier, category, keys) => {
        keys.forEach(key => {
            event.addJson("tetra:materials/" + category + "/dlc3_" + key + ".json", {
                replace: false,
                requiredTools: { hammer_dig: tetraHammerRequirements[tier] }
            });
        });
    };

    // DLC3 1.1
    requireHammer(4, "bone", ["bone_block"]);
    requireHammer(4, "dlc3_socket", ["bronze_gear", "capacitor", "gunpowder"]);
    requireHammer(4, "metal", ["steel_gear"]);
    requireHammer(4, "rod", ["lightning_rod", "paper_core_rod"]);
    requireHammer(4, "skin", ["rotten_flesh"]);
    requireHammer(4, "wood", ["scorched_planks"]);

    // DLC3 1.2
    requireHammer(5, "dlc3_socket", [
        "aurora_block", "cold_aercloud", "fiery_blood",
        "hydra_chop", "utheric_shard", "utherium_crystal"
    ]);
    requireHammer(5, "gem", ["blue_ice", "ice"]);
    requireHammer(5, "rod", ["skyroot_stick"]);
    requireHammer(5, "skin", ["raw_meef"]);
    requireHammer(5, "stone", ["wasteland_earth"]);
    requireHammer(5, "wood", ["dark_planks", "skyroot_planks", "twilight_oak_planks"]);

    // DLC3 1.3
    requireHammer(6, "dlc3_socket", ["ghast_tear", "monstrous_horn", "quartz"]);
    requireHammer(6, "stone", ["nether_brick"]);

    // DLC3 2.x
    requireHammer(8, "bone", ["brute_tusk", "dragon_bone", "koboleton_bone", "kraken_tooth"]);
    requireHammer(8, "dlc3_socket", [
        "crystalotus", "double_layer_capacitor", "dying_ember",
        "forgotten_nugget", "froststeel_nugget", "prismarine_crystals",
        "regalium_crystal", "rifter_flesh", "rot_goddess_remembrance"
    ]);
    requireHammer(8, "gem", ["corrupted_crystalotus", "dark_pearl", "prismarine_shard"]);
    requireHammer(8, "scale", ["amethyst_crab_shell", "dragon_scale"]);
    requireHammer(8, "skin", ["blessed_amethyst_crab_meat"]);
    requireHammer(8, "stone", ["depthrock", "shiverstone"]);
    requireHammer(8, "wood", ["grongle_planks", "smogstem_planks", "wigglewood_planks"]);

    // DLC3 3.x
    requireHammer(9, "dlc3_socket", [
        "blue_corundum_cluster", "chaos_shard", "compressed_iron_gear",
        "essence_calming", "essence_life", "essence_radiance",
        "irradiated_saturn_dust", "nautilus_shell", "niobium_titanium_electromagnet",
        "pollen_puff", "saturn_regolith", "sulfur_sand"
    ]);
    requireHammer(9, "fibre", ["essence_raging"]);
    requireHammer(9, "gem", [
        "black_corundum_cluster", "green_corundum_cluster", "heart_of_the_sea",
        "indigo_corundum_cluster", "orange_corundum_cluster", "red_corundum_cluster",
        "violet_corundum_cluster", "white_corundum_cluster", "yellow_corundum_cluster"
    ]);
    requireHammer(9, "metal", [
        "azure_neodymium_ingot", "draconium_core", "forsaken_bronze_scrap",
        "gaia_ingot", "scarlet_neodymium_ingot", "thorium_ingot"
    ]);
    requireHammer(9, "stone", ["asteroid_rock", "reinforced_stone", "saturn_cobblestone"]);
    requireHammer(9, "wood", ["ancient_planks"]);

    // DLC3 4.x
    requireHammer(10, "dlc3_socket", [
        "astral_gem_badge", "astral_gem_cleanser", "astral_rune",
        "condensed_acetylene", "cryo_carapace", "depleted_battery",
        "god_and_lord_remembrance", "hydrogen_capsule", "mimetic_star_slurry",
        "polyphosphazene_coenzyme", "precision_components", "rune_fragment",
        "star_source"
    ]);
    requireHammer(10, "fibre", ["aero_membrane", "condensed_acetylene"]);
    requireHammer(10, "gem", ["great_rune_arc", "omni_nuclear_30", "stabilized_star_slurry"]);
    requireHammer(10, "metal", ["astral_frame", "black_steel_ingot", "cursium_ingot"]);
    requireHammer(10, "skin", ["cosmic_worm", "toxic_gland"]);
    requireHammer(10, "stone", ["hardened_tholin", "permafrost", "root_relief_stone"]);
});
