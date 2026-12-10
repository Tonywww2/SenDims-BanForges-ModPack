ServerEvents.recipes(event => {

    sqRecipe(event, "minecraft:bastion_remnant", '#forge:ingots/gold', 1, "s2");
    sqRecipe(event, "minecraft:fortress", 'minecraft:nether_bricks', 1, "s2");

    event.shaped('2x kubejs:bedrock_breaker', [
        ' BA',
        'BCB',
        'AB '
    ], {
        // 暮色一侧用巫妖掉落的任意一种权杖（暮色新流程里巨人是第二个首领，巨人镐来得太早）
        A: ['tetra:metal_scrap', 'twilightforest:twilight_scepter', 'twilightforest:lifedrain_scepter', 'twilightforest:zombie_scepter', 'twilightforest:fortification_scepter'],
        B: ['ad_astra:ice_shard', 'twilightforest:giant_cobblestone'],
        C: 'terra_curio:obsidian_rose'
    }).id('sdbf:bedrock_breaker_s2')

    event.shaped('terra_curio:obsidian_rose', [
        'ADA',
        'BEB',
        ' C '
    ], {
        A: ['ad_astra:ice_shard', 'twilightforest:giant_cobblestone'],
        B: 'minecraft:poppy',
        C: '#forge:obsidian',
        D: 'minecraft:lava_bucket',
        E: ['ad_astra:moon_globe', 'twilightforest:giant_sword'],
    }).keepIngredient('ad_astra:moon_globe')
        .id('sdbf:obsidian_rose_s2')

    event.shaped(Item.of('gateways:gate_pearl', '{gateway:"gateways:sdbf_nether_g1"}'), [
        'ABA',
        'BCB',
        'ABA'
    ], {
        A: 'minecraft:nether_bricks',
        B: '#forge:ingots/gold',
        C: '#forge:storage_blocks/quartz'
    }).id('sdbf:sdbf_nether_g1_s2')

    event.shaped(Item.of('gateways:gate_pearl', '{gateway:"gateways:sdbf_nether_g2"}'), [
        'ABA',
        'BCB',
        'ABA'
    ], {
        A: 'minecraft:nether_bricks',
        B: 'minecraft:magma_cream',
        C: 'minecraft:crying_obsidian'
    }).id('sdbf:sdbf_nether_g2_s2')

    event.shaped(Item.of('gateways:gate_pearl', '{gateway:"gateways:sdbf_nether_g3"}'), [
        'ABA',
        'BCB',
        'ABA'
    ], {
        A: 'minecraft:nether_bricks',
        B: 'apotheosis:gem_dust',
        C: 'minecraft:netherite_scrap'
    }).id('sdbf:sdbf_nether_g3_s2')

    // 无名系列：褪名 → 孤高（下界）
    event.recipes.slashblade.slashblade_shaped_recipe("slashblade:slashblade", [
        "NFS",
        "OBG",
        "SFN"
    ], {
        "B": SlashBladeIngredient.of(
            SlashBladeRequestDefinition.newInstance()
                .name("slashblade:nameless_faded")
                .killCount(750)
                .proudSoul(10000)
                .refineCount(15)
                .build()
        ),
        "N": '#forge:ingots/netherite',
        "F": 'minecraft:blaze_rod',
        "S": 'slashblade:proudsoul_ingot',
        "O": 'minecraft:crying_obsidian',
        "G": '#forge:storage_blocks/gold'
    }, "slashblade:nameless_lone")
        .id("sdbf:nameless_lone_s2")

    event.recipes.slashblade.slashblade_shaped_recipe("slashblade:slashblade", [
        "SNJ",
        "LBD",
        "JDS"
    ], {
        "B": SlashBladeIngredient.of(
            SlashBladeRequestDefinition.newInstance()

                .proudSoul(10000)
                .refineCount(10)
                .build()
        ),
        "D": "#forge:dyes/black",
        "J": "umapyoi:jewel",
        "L": "#forge:dyes/lime",
        "N": '#forge:ingots/netherite',
        "S": "slashblade:proudsoul"
    }, "blades_derby:uma_black")
        .id("sdbf:uma_black_s2");

    event.recipes.slashblade.slashblade_shaped_recipe("slashblade:slashblade", [
        "ADA",
        "BCB",
        "AAA"
    ], {
        "A": "minecraft:diamond_block",
        "B": "minecraft:obsidian",
        "C": SlashBladeIngredient.of(
            SlashBladeRequestDefinition.newInstance()

                .proudSoul(5000)
                .refineCount(10)
                .build()
        ),
        "D": '#forge:ingots/netherite'
    }, "pseudoedge_break_dawn:kingblade")
        .id("sdbf:kingblade_s2");

    event.recipes.slashblade.slashblade_shaped_recipe("slashblade:slashblade", [
        "SIS",
        "SBS",
        "SIS"
    ], {
        "B": SlashBladeIngredient.of(
            SlashBladeRequestDefinition.newInstance()
                .name("pseudoedge_break_dawn:kingblade")
                .proudSoul(5000)
                .refineCount(10)
                .build()
        ),
        "I": '#forge:ingots/netherite',
        "S": "slashblade:proudsoul"
    }, "slashblade_addon:nihil")
        .id("sdbf:nihil_s2");

    event.recipes.slashblade.slashblade_shaped_recipe("slashblade:slashblade", [
        "SIS",
        "NBN",
        "SDS"
    ], {
        "B": SlashBladeIngredient.of(
            SlashBladeRequestDefinition.newInstance()
                .name("slashblade_addon:nihil")
                .killCount(1000)
                .proudSoul(100)
                .refineCount(1)
                .build()
        ),
        "D": "minecraft:diamond_block",
        "I": '#forge:ingots/netherite',
        "N": "minecraft:nether_star",
        "S": "slashblade:proudsoul"
    }, "slashblade_addon:nihilex")
        .id("sdbf:nihilex_s2");

    event.recipes.slashblade.slashblade_shaped_recipe("slashblade:slashblade", [
        "AAA",
        "BCB",
        "FFF"
    ], {
        "A": "minecraft:nether_star",
        "B": "minecraft:nether_brick",
        "C": SlashBladeIngredient.of(
            SlashBladeRequestDefinition.newInstance()

                .killCount(100)
                .proudSoul(20000)
                .refineCount(10)
                .build()
        ),
        "F": "slashblade:proudsoul"
    }, "pseudoedge_break_dawn:xblades")
        .id("sdbf:xblades_s2");

    event.recipes.slashblade.slashblade_shaped_recipe("slashblade:slashblade", [
        "ABF",
        "BCB",
        "DBE"
    ], {
        "A": "slashblade:proudsoul",
        "B": "minecraft:nether_star",
        "C": SlashBladeIngredient.of(
            SlashBladeRequestDefinition.newInstance()
                .name("pseudoedge_break_dawn:xblades")
                .killCount(100)
                .proudSoul(20000)
                .refineCount(10)
                .build()
        ),
        "D": "minecraft:obsidian",
        "E": "slashblade:proudsoul",
        "F": 'confluence:hellstone_ingot'
    }, "pseudoedge_break_dawn:magicblade")
        .id("sdbf:magicblade_s2");

    event.custom({
        "type": "slashblade:shaped_blade",
        "blade": "slashblade:tagayasan",
        "category": "equipment",
        "key": {
            "B": {
                "type": "slashblade:blade",
                "item": "slashblade:slashblade_wood",
                "request": {
                    "enchantments": [
                        {
                            "id": "minecraft:unbreaking"
                        }
                    ],
                    "proud_soul": 2000,
                    "refine": 10
                }
            },
            "D": {
                "item": "minecraft:ender_pearl"
            },
            "E": {
                "item": "minecraft:ender_eye"
            },
            "S": {
                "item": "slashblade:proudsoul_ingot"
            }
        },
        "pattern": [
            "SES",
            "DBD",
            "SES"
        ],
        "result": {
            "item": "slashblade:slashblade"
        },
        "show_notification": true
    }).id("sdbf:tagayasan_s2")

    sqRecipe(event,
        "cataclysm:soul_black_smith",
        "cataclysm:monstrous_eye",
        0,
        "s2");

    sqRecipe(event,
        "netherman:mansion_nether",
        '#forge:ingots/netherite',
        0,
        "s2");

    // 汇流系列拔刀剑：火山
    event.recipes.slashblade.slashblade_shaped_recipe("slashblade:slashblade", [
        "HHH",
        "HBH",
        "HHH"
    ], {
        "H": 'confluence:hellstone_ingot',
        "B": SlashBladeIngredient.of(
            SlashBladeRequestDefinition.newInstance()
                .killCount(300)
                .proudSoul(10000)
                .refineCount(10)
                .build()
        )
    }, "slashblade_sendims:cf_volcano")
        .id("sdbf:cf_volcano_s2")

    // 汇流系列拔刀剑：永夜刃（魔光剑）
    event.recipes.slashblade.slashblade_shaped_recipe("slashblade:slashblade", [
        "ALA",
        "GPM",
        "AVA"
    ], {
        "A": 'confluence:hellstone_ingot',
        "P": 'slashblade:proudsoul_ingot',
        "L": SlashBladeIngredient.of(
            SlashBladeRequestDefinition.newInstance()
                .name("slashblade_sendims:cf_lights_bane")
                .killCount(300)
                .proudSoul(10000)
                .refineCount(10)
                .build()
        ),
        "G": SlashBladeIngredient.of(
            SlashBladeRequestDefinition.newInstance()
                .name("slashblade_sendims:cf_blade_of_grass")
                .killCount(300)
                .proudSoul(10000)
                .refineCount(10)
                .build()
        ),
        "M": SlashBladeIngredient.of(
            SlashBladeRequestDefinition.newInstance()
                .name("slashblade_sendims:cf_muramasa")
                .killCount(300)
                .proudSoul(10000)
                .refineCount(10)
                .build()
        ),
        "V": SlashBladeIngredient.of(
            SlashBladeRequestDefinition.newInstance()
                .name("slashblade_sendims:cf_volcano")
                .killCount(300)
                .proudSoul(10000)
                .refineCount(10)
                .build()
        )
    }, "slashblade_sendims:cf_nights_edge")
        .id("sdbf:cf_nights_edge_lights_bane_s2")

    // 汇流系列拔刀剑：永夜刃（血腥屠刀）
    event.recipes.slashblade.slashblade_shaped_recipe("slashblade:slashblade", [
        "ALA",
        "GPM",
        "AVA"
    ], {
        "A": 'confluence:hellstone_ingot',
        "P": 'slashblade:proudsoul_ingot',
        "L": SlashBladeIngredient.of(
            SlashBladeRequestDefinition.newInstance()
                .name("slashblade_sendims:cf_blood_butcherer")
                .killCount(300)
                .proudSoul(10000)
                .refineCount(10)
                .build()
        ),
        "G": SlashBladeIngredient.of(
            SlashBladeRequestDefinition.newInstance()
                .name("slashblade_sendims:cf_blade_of_grass")
                .killCount(300)
                .proudSoul(10000)
                .refineCount(10)
                .build()
        ),
        "M": SlashBladeIngredient.of(
            SlashBladeRequestDefinition.newInstance()
                .name("slashblade_sendims:cf_muramasa")
                .killCount(300)
                .proudSoul(10000)
                .refineCount(10)
                .build()
        ),
        "V": SlashBladeIngredient.of(
            SlashBladeRequestDefinition.newInstance()
                .name("slashblade_sendims:cf_volcano")
                .killCount(300)
                .proudSoul(10000)
                .refineCount(10)
                .build()
        )
    }, "slashblade_sendims:cf_nights_edge")
        .id("sdbf:cf_nights_edge_blood_butcherer_s2")

})
