// priority: 100
// Confluence 接入 P4e：泰拉材料，数值见 docs/development/Confluence-Tetra材料-2026-12-09.md。
// 红宝石、蓝宝石覆盖 Tetracelium 的同名材料。
ServerEvents.highPriorityData(event => {
    withTetraMaterialStage(1, () => {
        // 钨（1.1.2）
        tetraMaterialBuilder(event, "tungsten").setCategory("metal")
            .setPrimary(2).setSecondary(2).setTertiary(1.1)
            .setDurability(260).setIntegrityCost(1).setIntegrityGain(2)
            .setMagicCapacity(60).setToolLevel(4).setToolEfficiency(5)
            .addAttributes("minecraft:generic.armor", 0.25)
            .setTints("8f9e8a", "c2cfbd")
            .addTexture("metal").addTexture("heavy")
            .setTagMaterial('forge:ingots/tungsten')
            .setRequiredTool("hammer_dig", 1)
            .build();

        // 铂金（1.1.3）
        tetraMaterialBuilder(event, "platinum").setCategory("metal")
            .setPrimary(2.7).setSecondary(2.6).setTertiary(1.3)
            .setDurability(260).setIntegrityCost(1).setIntegrityGain(3)
            .setMagicCapacity(130).setToolLevel(4).setToolEfficiency(7)
            .addAttributes("attributeslib:experience_gained", 0.1)
            .setTints("d9e4ec", "eef3f6")
            .addTexture("shiny").addTexture("metal")
            .addItemMaterial('confluence:platinum_ingot')
            .setRequiredTool("hammer_dig", 1)
            .build();

        // 黄玉（1.1.3）
        tetraMaterialBuilder(event, "topaz").setCategory("gem")
            .setPrimary(2.6).setSecondary(2.7).setTertiary(1.3)
            .setDurability(400).setIntegrityCost(1).setIntegrityGain(3)
            .setMagicCapacity(140).setToolLevel(4).setToolEfficiency(6)
            .addAttributes("attributeslib:crit_damage", 0.025)
            .setTints("e8b923", "ffe08a")
            .addTexture("shiny").addTexture("crude")
            .addItemMaterial('confluence:topaz')
            .setRequiredTool("hammer_dig", 1)
            .build();

        // 蓝宝石（1.1.3）
        tetraMaterialBuilder(event, "sapphire").setCategory("gem")
            .setPrimary(2.5).setSecondary(2.5).setTertiary(1.3)
            .setDurability(400).setIntegrityCost(1).setIntegrityGain(3)
            .setMagicCapacity(150).setToolLevel(4).setToolEfficiency(6)
            .addAttributes("attributeslib:cold_damage", 0.5)
            .setTints("2f5fd0", "7aa2f0")
            .addTexture("shiny").addTexture("crude")
            .setTagMaterial('forge:gems/sapphire')
            .setRequiredTool("hammer_dig", 1)
            .build();

        // 魔矿（1.1.4）
        tetraMaterialBuilder(event, "demonite").setCategory("metal")
            .setPrimary(3).setSecondary(2.8).setTertiary(1.5)
            .setDurability(400).setIntegrityCost(2).setIntegrityGain(4)
            .setMagicCapacity(110).setToolLevel(5).setToolEfficiency(7)
            .addAttributes("minecraft:generic.attack_damage", 0.25)
            .setTints("6a4c93", "8e6fb8")
            .addTexture("metal").addTexture("heavy")
            .addItemMaterial('confluence:demonite_ingot')
            .setRequiredTool("hammer_dig", 1)
            .build();

        // 猩红矿（1.1.4）
        tetraMaterialBuilder(event, "crimtane").setCategory("metal")
            .setPrimary(2.9).setSecondary(3.1).setTertiary(1.6)
            .setDurability(420).setIntegrityCost(2).setIntegrityGain(4)
            .setMagicCapacity(110).setToolLevel(5).setToolEfficiency(7)
            .addAttributes("minecraft:generic.max_health", 1.5)
            .setTints("a52a2a", "c84b4b")
            .addTexture("metal").addTexture("heavy")
            .addItemMaterial('confluence:crimtane_ingot')
            .setRequiredTool("hammer_dig", 1)
            .build();

        // 翡翠（1.1.4）
        tetraMaterialBuilder(event, "jade").setCategory("gem")
            .setPrimary(3).setSecondary(2.9).setTertiary(1.5)
            .setDurability(450).setIntegrityCost(2).setIntegrityGain(4)
            .setMagicCapacity(140).setToolLevel(5).setToolEfficiency(7)
            .addAttributes("attributeslib:experience_gained", 0.1)
            .setTints("2e9e5b", "7fd6a0")
            .addTexture("shiny").addTexture("crude")
            .addItemMaterial('confluence:jade')
            .setRequiredTool("hammer_dig", 1)
            .build();

        // 红宝石（1.1.4）
        tetraMaterialBuilder(event, "ruby").setCategory("gem")
            .setPrimary(2.9).setSecondary(2.6).setTertiary(1.5)
            .setDurability(450).setIntegrityCost(2).setIntegrityGain(4)
            .setMagicCapacity(130).setToolLevel(5).setToolEfficiency(7)
            .addAttributes("attributeslib:fire_damage", 0.5)
            .setTints("d62839", "f2707c")
            .addTexture("shiny").addTexture("crude")
            .setTagMaterial('forge:gems/ruby')
            .setRequiredTool("hammer_dig", 1)
            .build();

        // 琥珀（1.1.4）
        tetraMaterialBuilder(event, "amber").setCategory("gem")
            .setPrimary(2.9).setSecondary(3).setTertiary(1.6)
            .setDurability(380).setIntegrityCost(2).setIntegrityGain(4)
            .setMagicCapacity(150).setToolLevel(5).setToolEfficiency(6)
            .addAttributes("minecraft:generic.knockback_resistance", 0.05)
            .setTints("e08a1e", "f5b85c")
            .addTexture("shiny").addTexture("crude")
            .addItemMaterial('confluence:amber')
            .setRequiredTool("hammer_dig", 1)
            .build();

        // 坚固化石（1.1.4）：强于同期材料，额外特性为护甲和护甲韧性
        tetraMaterialBuilder(event, "sturdy_fossil").setCategory("stone")
            .setPrimary(3.4).setSecondary(3.2).setTertiary(1.6)
            .setDurability(420).setIntegrityCost(2).setIntegrityGain(4)
            .setMagicCapacity(120).setToolLevel(5).setToolEfficiency(7)
            .addAttributes("minecraft:generic.armor", 0.5)
            .addAttributes("minecraft:generic.armor_toughness", 0.5)
            .setTints("c9b98f", "e6dcbc")
            .addTexture("crude").addTexture("grainy")
            .addItemMaterial('confluence:sturdy_fossil')
            .setRequiredTool("hammer_dig", 1)
            .build();

        // 暗影鳞片（1.1.4）
        tetraMaterialBuilder(event, "shadow_scale").setCategory("scale")
            .setPrimary(2.7).setSecondary(3.4).setTertiary(1.6)
            .setDurability(300).setIntegrityCost(1).setIntegrityGain(4)
            .setMagicCapacity(120).setToolLevel(3).setToolEfficiency(5)
            .addAttributes("**minecraft:generic.movement_speed", 0.03)
            .setTints("4b3a6b", "7a64a3")
            .addTexture("shiny").addTexture("crude")
            .addItemMaterial('confluence:shadow_scale')
            .setRequiredTool("hammer_dig", 1)
            .setCountFactor(1)
            .build();

        // 组织样本（1.1.4）
        tetraMaterialBuilder(event, "tissue_sample").setCategory("skin")
            .setPrimary(2.7).setSecondary(3.4).setTertiary(1.6)
            .setDurability(300).setIntegrityCost(1).setIntegrityGain(4)
            .setMagicCapacity(120).setToolLevel(3).setToolEfficiency(5)
            .addAttributes("attributeslib:healing_received", 0.02)
            .setTints("b5474f", "d9878d")
            .addTexture("crude").addTexture("default")
            .addItemMaterial('confluence:tissue_sample')
            .setRequiredTool("hammer_dig", 1)
            .setCountFactor(1)
            .build();
    });

    withTetraMaterialStage(2, () => {
        // 陨石（1.2.4）
        tetraMaterialBuilder(event, "meteorite").setCategory("metal")
            .setPrimary(4.4).setSecondary(4.1).setTertiary(2.2)
            .setDurability(300).setIntegrityCost(3).setIntegrityGain(4)
            .setMagicCapacity(150).setToolLevel(5).setToolEfficiency(6)
            .addAttributes("slashblade_sendims:magic_penetration", 1)
            .setTints("7a3b4a", "b0606f")
            .addTexture("heavy").addTexture("metal")
            .addItemMaterial('confluence:meteorite_ingot')
            .setRequiredTool("hammer_dig", 1)
            .build();

        // 狱石（1.3.2）
        tetraMaterialBuilder(event, "hellstone").setCategory("metal")
            .setPrimary(6.6).setSecondary(5.2).setTertiary(3)
            .setDurability(450).setIntegrityCost(2).setIntegrityGain(6)
            .setMagicCapacity(120).setToolLevel(5).setToolEfficiency(8)
            .addAttributes("attributeslib:fire_damage", 1.6)
            .setTints("c0392b", "f39c12")
            .addTexture("heavy").addTexture("metal")
            .addItemMaterial('confluence:hellstone_ingot')
            .setRequiredTool("hammer_dig", 1)
            .build();
    });

    withTetraMaterialStage(3, () => {
        // 钴（2.1.0）
        tetraMaterialBuilder(event, "cobalt").setCategory("metal")
            .setPrimary(9).setSecondary(9).setTertiary(4)
            .setDurability(340).setIntegrityCost(4).setIntegrityGain(4)
            .setMagicCapacity(100).setToolEfficiency(7)
            .addAttributes("slashblade_sendims:ap_gain_percentage", 0.05)
            .setTints("1f5fbf", "5b8ee6")
            .addTexture("metal").addTexture("shiny")
            .addItemMaterial('confluence:cobalt_ingot')
            .setRequiredTool("hammer_dig", 1)
            .build();

        // 钯金（2.1.0）
        tetraMaterialBuilder(event, "palladium").setCategory("metal")
            .setPrimary(9.2).setSecondary(8.5).setTertiary(4.2)
            .setDurability(360).setIntegrityCost(4).setIntegrityGain(4)
            .setMagicCapacity(110).setToolEfficiency(7)
            .addAttributes("attributeslib:healing_received", 0.02)
            .setTints("e07a3c", "f2a477")
            .addTexture("metal").addTexture("shiny")
            .addItemMaterial('confluence:palladium_ingot')
            .setRequiredTool("hammer_dig", 1)
            .build();

        // 水晶碎块（2.1.0）
        tetraMaterialBuilder(event, "crystal_shards").setCategory("gem")
            .setPrimary(9.5).setSecondary(7.8).setTertiary(4)
            .setDurability(300).setIntegrityCost(3).setIntegrityGain(4)
            .setMagicCapacity(150).setToolEfficiency(6)
            .addAttributes("slashblade_sendims:magic_penetration", 1)
            .setTints("d58cf0", "f2c9ff")
            .addTexture("shiny").addTexture("crude")
            .addItemMaterial('confluence:crystal_shards')
            .setRequiredTool("hammer_dig", 1)
            .build();

        // 光明之魂（2.1.0）
        tetraMaterialBuilder(event, "soul_of_light").setCategory("misc")
            .setPrimary(8.5).setSecondary(10).setTertiary(4.5)
            .setDurability(200).setIntegrityCost(3).setIntegrityGain(5)
            .setMagicCapacity(160).setToolEfficiency(4.5)
            .addAttributes("slashblade_sendims:magic_resistance", 2)
            .setTints("f5a3d8", "ffd6f0")
            .addTexture("shiny").addTexture("default")
            .addItemMaterial('confluence:soul_of_light')
            .setRequiredTool("hammer_dig", 1)
            .build();

        // 暗影之魂（2.1.0）
        tetraMaterialBuilder(event, "soul_of_night").setCategory("misc")
            .setPrimary(8.5).setSecondary(10).setTertiary(4.5)
            .setDurability(200).setIntegrityCost(3).setIntegrityGain(5)
            .setMagicCapacity(160).setToolEfficiency(4.5)
            .addEdgeAttribute("attributeslib:armor_shred", 0.01, 0.02)
            .setTints("6a3fa0", "a27fd0")
            .addTexture("shiny").addTexture("default")
            .addItemMaterial('confluence:soul_of_night')
            .setRequiredTool("hammer_dig", 1)
            .build();

        // 秘银（2.1.1）
        tetraMaterialBuilder(event, "mythril").setCategory("metal")
            .setPrimary(11).setSecondary(11).setTertiary(6)
            .setDurability(380).setIntegrityCost(4).setIntegrityGain(5)
            .setMagicCapacity(130).setToolEfficiency(7)
            .addAttributes("attributeslib:crit_chance", 0.015)
            .setTints("3fa88f", "7fd8c4")
            .addTexture("metal").addTexture("shiny")
            .addItemMaterial('confluence:mythril_ingot')
            .setRequiredTool("hammer_dig", 1)
            .build();

        // 山铜（2.1.1）
        tetraMaterialBuilder(event, "orichalcum").setCategory("metal")
            .setPrimary(11).setSecondary(11).setTertiary(6)
            .setDurability(400).setIntegrityCost(4).setIntegrityGain(5)
            .setMagicCapacity(120).setToolEfficiency(7)
            .addEdgeAttribute("attributeslib:armor_pierce", 1, 2)
            .setTints("d0479a", "f08cc4")
            .addTexture("metal").addTexture("shiny")
            .addItemMaterial('confluence:orichalcum_ingot')
            .setRequiredTool("hammer_dig", 1)
            .build();

        // 精金（2.1.2）
        tetraMaterialBuilder(event, "adamantite").setCategory("metal")
            .setPrimary(13).setSecondary(11).setTertiary(7.5)
            .setDurability(600).setIntegrityCost(5).setIntegrityGain(6)
            .setMagicCapacity(100).setToolEfficiency(8)
            .addAttributes("minecraft:generic.armor", 1)
            .setTints("b0182c", "e04a5e")
            .addTexture("metal").addTexture("heavy")
            .addItemMaterial('confluence:adamantite_ingot')
            .setRequiredTool("hammer_dig", 1)
            .build();

        // 钛金（2.1.2）
        tetraMaterialBuilder(event, "titanium").setCategory("metal")
            .setPrimary(14).setSecondary(9).setTertiary(7)
            .setDurability(560).setIntegrityCost(5).setIntegrityGain(6)
            .setMagicCapacity(120).setToolEfficiency(8)
            .addAttributes("attributeslib:dodge_chance", 0.01)
            .setTints("8a8f99", "c3c8d1")
            .addTexture("metal").addTexture("shiny")
            .addItemMaterial('confluence:titanium_ingot')
            .setRequiredTool("hammer_dig", 1)
            .build();

        // 神圣（2.1.2）
        tetraMaterialBuilder(event, "hallowed").setCategory("metal")
            .setPrimary(13).setSecondary(11).setTertiary(7.5)
            .setDurability(520).setIntegrityCost(5).setIntegrityGain(6)
            .setMagicCapacity(160).setToolEfficiency(8)
            .addAttributes("attributeslib:crit_chance", 0.02)
            .addAttributes("attributeslib:crit_damage", 0.04)
            .setTints("e8c547", "fff1a8")
            .addTexture("metal").addTexture("shiny")
            .addItemMaterial('confluence:hallowed_ingot')
            .setRequiredTool("hammer_dig", 1)
            .setCountFactor(1)
            .build();

        // 力量之魂（2.1.2）
        tetraMaterialBuilder(event, "soul_of_might").setCategory("misc")
            .setPrimary(12).setSecondary(14).setTertiary(7)
            .setDurability(240).setIntegrityCost(4).setIntegrityGain(6)
            .setMagicCapacity(160).setToolEfficiency(4.5)
            .addAttributes("minecraft:generic.attack_damage", 0.5)
            .setTints("3a6fd8", "8ab0f5")
            .addTexture("shiny").addTexture("default")
            .addItemMaterial('confluence:soul_of_might')
            .setRequiredTool("hammer_dig", 1)
            .setCountFactor(1)
            .build();

        // 视域之魂（2.1.2）
        tetraMaterialBuilder(event, "soul_of_sight").setCategory("misc")
            .setPrimary(12).setSecondary(14).setTertiary(7)
            .setDurability(240).setIntegrityCost(4).setIntegrityGain(6)
            .setMagicCapacity(160).setToolEfficiency(4.5)
            .addAttributes("attributeslib:crit_chance", 0.02)
            .setTints("3fbf5a", "8fe6a0")
            .addTexture("shiny").addTexture("default")
            .addItemMaterial('confluence:soul_of_sight')
            .setRequiredTool("hammer_dig", 1)
            .setCountFactor(1)
            .build();

        // 恐惧之魂（2.1.2）
        tetraMaterialBuilder(event, "soul_of_fright").setCategory("misc")
            .setPrimary(12).setSecondary(14).setTertiary(7)
            .setDurability(240).setIntegrityCost(4).setIntegrityGain(6)
            .setMagicCapacity(160).setToolEfficiency(4.5)
            .addAttributes("attributeslib:crit_damage", 0.04)
            .setTints("b93929", "ff8451")
            .addTexture("shiny").addTexture("default")
            .addItemMaterial('confluence:soul_of_fright')
            .setRequiredTool("hammer_dig", 1)
            .setCountFactor(1)
            .build();

        // 叶绿（2.2.2）
        tetraMaterialBuilder(event, "chlorophyte").setCategory("metal")
            .setPrimary(20).setSecondary(15).setTertiary(10)
            .setDurability(700).setIntegrityCost(6).setIntegrityGain(7)
            .setMagicCapacity(150).setToolEfficiency(8)
            .addAttributes("minecraft:generic.max_health", 3)
            .addEdgeAttribute("attributeslib:armor_pierce", 1.5, 3)
            .setTints("4caf50", "9be89e")
            .addTexture("metal").addTexture("heavy")
            .addItemMaterial('confluence:chlorophyte_ingot')
            .setRequiredTool("hammer_dig", 1)
            .build();
    });

    withTetraMaterialStage(4, () => {
        // 飞翔之魂（3.1.1）
        tetraMaterialBuilder(event, "soul_of_flight").setCategory("misc")
            .setPrimary(27).setSecondary(27).setTertiary(15)
            .setDurability(260).setIntegrityCost(5).setIntegrityGain(8)
            .setMagicCapacity(140).setToolEfficiency(4)
            .addAttributes("**minecraft:generic.movement_speed", 0.05)
            .setTints("6fc3e8", "b8e6f7")
            .addTexture("shiny").addTexture("default")
            .addItemMaterial('confluence:soul_of_flight')
            .setRequiredTool("hammer_dig", 1)
            .build();
    });
});
