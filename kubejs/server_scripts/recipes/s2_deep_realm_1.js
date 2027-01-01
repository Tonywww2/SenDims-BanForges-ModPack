ServerEvents.recipes(event => {

    sqRecipe(event, "sdbf:mega/well", "ae2:certus_quartz_crystal", 0, "s2");
    sqRecipe(event, "sdbf:ae_lab", '#forge:ingots/iron', 0, "s2");
    sqRecipe(event, "cavernous:lush_village", '#minecraft:dirt', 0, "s2");
    sqRecipe(event, "cavernous:stone_village", '#forge:cobblestone', 0, "s2");
    sqRecipe(event, "dungeons_arise:plague_asylum", 'kubejs:capacitor', 0, "s2");
    sqRecipe(event, "sdbf:deep_realm_1/dungeon", 'minecraft:bone', 0, "s2");
    sqRecipe(event, "cataclysm:ancient_factory", "botania:forest_eye", 0, "s2");

    // 一体机按八个固定槽位匹配，六份火药需分别放入六个输入槽。
    event.custom({
        type: 'dustandash:integrate',
        ingredients: [
            { item: 'nuclearcraft:sulfuric_acid_bucket' },
            { item: 'minecraft:seagrass' },
            { item: 'minecraft:gunpowder' },
            { item: 'minecraft:gunpowder' },
            { item: 'minecraft:gunpowder' },
            { item: 'minecraft:gunpowder' },
            { item: 'minecraft:gunpowder' },
            { item: 'minecraft:gunpowder' }
        ],
        level: 0,
        output: { item: 'ad_astra:oil_bucket', count: 1 }
    }).id('sdbf:oil_bucket_from_sulfuric_acid_s2');

    event.shapeless('3x thermal:steel_ingot', [
        'cataclysm:witherite_ingot'
    ]).id("sdbf:steel_ingot_from_witherite_ingot_s2")


    event.shaped(Item.of('gateways:gate_pearl', '{gateway:"gateways:sdbf_dr1_g1"}'), [
        'ABA',
        'BCB',
        'ABA'
    ], {
        A: 'minecraft:bone',
        B: 'minecraft:rotten_flesh',
        C: '#forge:gems/lapis'
    }).id('sdbf:sdbf_dr1_g1_s2')

    event.shaped(Item.of('gateways:gate_pearl', '{gateway:"gateways:sdbf_dr1_g2"}'), [
        'ADA',
        'BCB',
        'ABA'
    ], {
        A: '#forge:ingots/iron',
        B: '#forge:dusts/redstone',
        C: 'cataclysm:mech_eye',
        D: 'cataclysm:witherite_ingot'
    }).id('sdbf:sdbf_dr1_g2_s2')

    event.shaped('integratedterminals:part_terminal_storage', [
        'ABA',
        'BCB',
        'ADA'
    ], {
        A: Ingredient.of(['minecraft:hopper', 'kubejs:hoist_spring']),
        B: '#quark:framed_glasses',
        C: 'cataclysm:mech_eye',
        D: 'cataclysm:witherite_ingot'
    }).id('sdbf:part_terminal_storage_s2')

    // 无名系列：白鞘 → 褪名（深1）
    event.recipes.slashblade.slashblade_shaped_recipe("slashblade:slashblade", [
        "ISP",
        "CBL",
        "PSI"
    ], {
        "B": SlashBladeIngredient.of(
            Item.of("slashblade:slashblade_white").item,
            SlashBladeRequestDefinition.newInstance()
                .killCount(100)
                .proudSoul(2000)
                .refineCount(5)
                .build()
        ),
        "I": '#forge:ingots/iron',
        "S": Ingredient.of(['#forge:ingots/steel', 'kubejs:hoist_spring']),
        "P": 'slashblade:proudsoul',
        "C": '#forge:storage_blocks/raw_gold',
        "L": '#forge:storage_blocks/lapis'
    }, "slashblade:nameless_faded")
        .id("sdbf:nameless_faded_s2")

    event.recipes.slashblade.slashblade_shaped_recipe("slashblade:slashblade", [
        "ESD",
        "RBL",
        "ISG"
    ], {
        "B": SlashBladeIngredient.of(
            SlashBladeRequestDefinition.newInstance()
                .addEnchantment(SBEnchantmentDefinition.of("minecraft:fire_aspect", 1))
                .build()
        ),
        "D": "#forge:storage_blocks/diamond",
        "E": "#forge:storage_blocks/emerald",
        "G": "#forge:storage_blocks/gold",
        "I": "#forge:storage_blocks/iron",
        "L": "#forge:storage_blocks/lapis",
        "R": "#forge:storage_blocks/redstone",
        "S": 'slashblade:proudsoul'
    }, "slashblade:yuzukitukumo")
        .id("sdbf:yuzukitukumo_s2")

    event.recipes.slashblade.slashblade_shaped_recipe("slashblade:slashblade", [
        "SLJ",
        "LBL",
        "JLS"
    ], {
        "B": SlashBladeIngredient.of(
            SlashBladeRequestDefinition.newInstance()
                .proudSoul(10000)
                .refineCount(20)
                .build()
        ),
        "J": "umapyoi:jewel",
        "L": "#forge:dyes/blue",
        "S": 'slashblade:proudsoul'
    }, "blades_derby:uma_hishi")
        .id("sdbf:uma_hishi_s2")

    event.recipes.slashblade.slashblade_shaped_recipe("slashblade:slashblade", [
        "ISI",
        "SBS",
        "ISI"
    ], {
        "I": 'slashblade:proudsoul',
        "S": '#forge:storage_blocks/diamond',
        "B": SlashBladeIngredient.of(
            SlashBladeRequestDefinition.newInstance()
                .name("slashblade:yuzukitukumo") // 要求：付丧 (Yuzukitukumo)
                .killCount(500)                // 要求：1000 击杀 (Kill Count)
                .addEnchantment(SBEnchantmentDefinition.of("minecraft:fire_aspect", 1))
                .build()
        )
    }, "slashblade_addon:yukari")
        .id("sdbf:yukari_s2")

    event.recipes.slashblade.slashblade_shaped_recipe("slashblade:slashblade", [
        " AA",
        "ABA",
        "CA "
    ], {
        "A": 'minecraft:sculk_vein',
        "B": 'minecraft:iron_sword',
        "C": Ingredient.of(['minecraft:sculk_catalyst', 'kubejs:echo_resonator'])
    }, "sjap_adder:break_moon")
        .id("sdbf:break_moon_s2")

    event.custom({
        "type": "sakura:stone_mortar",
        "experience": 0.0,
        "ingredients": [
            { "item": 'minecraft:stone' }
        ],
        "recipeTime": 200,
        "results": [
            { "item": "minecraft:cobblestone" },
            { "count": 2, "item": "sakura:alkaline" }
        ]
    }).id("sdbf:alkaline_s2")

    // 汇流系列拔刀剑：魔光剑
    event.recipes.slashblade.slashblade_shaped_recipe("slashblade:slashblade", [
        "SMS",
        "MBM",
        "SMS"
    ], {
        "M": 'confluence:demonite_ingot',
        "S": 'confluence:shadow_scale',
        "B": SlashBladeIngredient.of(
            SlashBladeRequestDefinition.newInstance()
                .killCount(100)
                .proudSoul(5000)
                .refineCount(5)
                .build()
        )
    }, "slashblade_sendims:cf_lights_bane")
        .id("sdbf:cf_lights_bane_s2")

    // 汇流系列拔刀剑：血腥屠刀
    event.recipes.slashblade.slashblade_shaped_recipe("slashblade:slashblade", [
        "SMS",
        "MBM",
        "SMS"
    ], {
        "M": 'confluence:crimtane_ingot',
        "S": 'confluence:tissue_sample',
        "B": SlashBladeIngredient.of(
            SlashBladeRequestDefinition.newInstance()
                .killCount(100)
                .proudSoul(5000)
                .refineCount(5)
                .build()
        )
    }, "slashblade_sendims:cf_blood_butcherer")
        .id("sdbf:cf_blood_butcherer_s2")

    // 汇流系列拔刀剑：草剑
    event.recipes.slashblade.slashblade_shaped_recipe("slashblade:slashblade", [
        "SJS",
        "JBJ",
        "SJS"
    ], {
        "J": 'confluence:jungle_spore',
        "S": 'confluence:stinger',
        "B": SlashBladeIngredient.of(
            SlashBladeRequestDefinition.newInstance()
                .killCount(100)
                .proudSoul(5000)
                .refineCount(5)
                .build()
        )
    }, "slashblade_sendims:cf_blade_of_grass")
        .id("sdbf:cf_blade_of_grass_s2")

    // 汇流系列拔刀剑：村正（地牢战利品之外的合成途径）
    event.recipes.slashblade.slashblade_shaped_recipe("slashblade:slashblade", [
        "TKT",
        "MBS",
        "TST"
    ], {
        "T": '#forge:ingots/tungsten',
        "K": 'confluence:golden_dungeon_key',
        "M": 'confluence:memory_of_bonebrand',
        "S": 'minecraft:bone',
        "B": SlashBladeIngredient.of(
            SlashBladeRequestDefinition.newInstance()
                .name("slashblade:doutanuki")
                .build()
        )
    }, "slashblade_sendims:cf_muramasa")
        .id("sdbf:cf_muramasa_s2")

})
