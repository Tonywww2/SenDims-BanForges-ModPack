// 下面这些 modifyResult 回调必须定义在脚本顶层，不要写回 ServerEvents.recipes 的回调内部。
// 原因：配方会长期持有这些回调；写在内部的箭头函数会连同外层作用域里的 event 一起被持有，
// 整个配方事件对象（实测约 50 MB）在加载完成后就无法释放。需要用到外层变量时，用下面 saSphereConvertModifyResult 那样的工厂函数传进来。
let starChartModifyResult = (grid, result) => {
    let targetDimension = '';

    for (let slot = 0; slot < 9; slot++) {
        let fragment = grid.get(slot);
        let dimension = fragment.nbt ? String(fragment.nbt.getString('dimension')) : '';
        if (!dimension) return Item.of('minecraft:air');

        if (!targetDimension) {
            targetDimension = dimension;
        } else if (dimension !== targetDimension) {
            return Item.of('minecraft:air');
        }
    }

    result.getOrCreateTag().putString('dimension', targetDimension);
    return result;
};

let jadeToSoulModifyResult = (grid, result) => {
    let bloodJade = grid.find('slashblade_sendims:blood_jade');
    if (bloodJade && bloodJade.nbt) {
        let count = Math.floor(bloodJade.nbt.getInt('sbsd.bj.kill_count') / 15);
        count = Math.max(1, Math.min(56, count));
        return Item.of('slashblade:proudsoul_tiny', count);
    }

    return result;
};

let jadeToMarrowModifyResult = (grid, result) => {
    let bloodJade = grid.find('slashblade_sendims:blood_jade');
    if (!bloodJade || !bloodJade.nbt) return Item.of('minecraft:air');
    let kills = bloodJade.nbt.getInt('sbsd.bj.kill_count');
    if (kills <= 0) return Item.of('minecraft:air');
    let marrow = Item.of('slashblade_sendims:blood_marrow');
    marrow.getOrCreateTag().putInt('sbsd.bm.proud_soul', Math.min(200000, kills * 10));
    return marrow;
};

// 合并多个同种物品：把格子里的计数相加写进产物，都没有记录时不出产物
let mergeCountModifyResult = (itemId, nbtKey) => (grid, result) => {
    let total = 0;
    grid.findAll(itemId).forEach(stack => {
        if (stack.nbt) total += stack.nbt.getInt(nbtKey);
    });
    if (total <= 0) return Item.of('minecraft:air');
    result.getOrCreateTag().putInt(nbtKey, Math.min(2147483647, total));
    return result;
};

let principleCopySasModifyResult = (grid, result) => {
    let principle = grid.find('slashblade_sendims:principle_of_sword_arts');
    if (principle && principle.nbt &&
        principle.nbt.principle_of_sword_arts && principle.nbt.principle_of_sword_arts.item_list) {
        result.getOrCreateTag().item_list = principle.nbt.principle_of_sword_arts.item_list;
    }

    return result;
};

let saSphereConvertModifyResult = to => (grid, result) => {
    let sphere = grid.find('slashblade:proudsoul_sphere');
    if (!sphere || !sphere.nbt) return result;
    let converted = sphere.copy();
    converted.setCount(1);
    converted.getOrCreateTag().putString('SpecialAttackType', to);
    return converted;
};

ServerEvents.recipes(event => {
    event.shapeless('kubejs:difficulty_selector', [
        'minecraft:book',
        'minecraft:moss_block'
    ]).id('sdbf:difficulty_selector')

    event.shapeless('kubejs:difficulty_locker', [
        'kubejs:difficulty_selector'
    ]).id('sdbf:difficulty_locker')

    event.shaped('kubejs:corrupted_crystalotus', [
        'RFR',
        'WCW',
        'RFR'
    ], {
        R: 'minecraft:crimson_roots',
        F: 'minecraft:crimson_fungus',
        W: 'minecraft:nether_wart',
        C: 'midnight:crystalotus'
    }).id('sdbf:corrupted_crystalotus')

    event.shaped('kubejs:capacitor', [
        'R#R',
        '#D#',
        'D#D'
    ], {
        '#': '#ad_astra:steel_plates',
        D: Ingredient.of(['minecraft:diamond', 'kubejs:sounding_quartz']),
        R: 'minecraft:redstone'
    }).id('sdbf:capacitor');

    event.shaped('kubejs:star_chart', [
        'FFF',
        'FFF',
        'FFF'
    ], {
        F: 'kubejs:star_chart_fragment'
    })
        .modifyResult(starChartModifyResult)
        .id('sdbf:star_chart')

    event.shapeless('slashblade:proudsoul_tiny',
        [Item.of('slashblade_sendims:blood_jade')])
        .modifyResult(jadeToSoulModifyResult)
        .id("sdbf:jade_to_soul")


    event.shapeless('slashblade_sendims:blood_marrow',
        ['slashblade_sendims:blood_jade', 'slashblade:proudsoul_tiny'])
        .modifyResult(jadeToMarrowModifyResult)
        .id("sdbf:jade_to_marrow")

    // 血玉、血髓合并：2～9 个放进合成格，杀敌数 / 耀魂数相加
    let addMergeRecipes = (itemId, nbtKey) => {
        for (let count = 2; count <= 9; count++) {
            event.shapeless(itemId, [`${count}x ${itemId}`])
                .modifyResult(mergeCountModifyResult(itemId, nbtKey))
                .id(`sdbf:merge/${itemId.split(':')[1]}_${count}`)
        }
    };
    addMergeRecipes('slashblade_sendims:blood_jade', 'sbsd.bj.kill_count');
    addMergeRecipes('slashblade_sendims:blood_marrow', 'sbsd.bm.proud_soul');

    event.shapeless('slashblade:proudsoul_sphere',
        ['slashblade_sendims:principle_of_sword_arts', 'slashblade:proudsoul_sphere'])
        .keepIngredient('slashblade_sendims:principle_of_sword_arts')
        .modifyResult(principleCopySasModifyResult)
        .id("sdbf:principle_of_sword_arts_copy_sas")

    // SA 宝珠：原版 SA 与对应的弹药 SA 可通过合成互相转换，宝珠上的其他 NBT 保留
    let saAmmoPairs = [
        ['slashblade:void_slash', 'slashblade_sendims:void_slash_ammo'],
        ['slashblade:wave_edge', 'slashblade_sendims:wave_edge_ammo'],
        ['slashblade:sakura_end', 'slashblade_sendims:sakura_end_ammo']
    ]
    let saSphere = sa => Item.of('slashblade:proudsoul_sphere', `{SpecialAttackType:"${sa}"}`)
    let addSaSphereConversion = (from, to, recipeId) => {
        event.shapeless(saSphere(to), [saSphere(from).weakNBT()])
            .modifyResult(saSphereConvertModifyResult(to))
            .id(recipeId)
    }
    saAmmoPairs.forEach(pair => {
        let name = pair[0].split(':')[1]
        addSaSphereConversion(pair[0], pair[1], `sdbf:sa_sphere/${name}_to_ammo`)
        addSaSphereConversion(pair[1], pair[0], `sdbf:sa_sphere/${name}_from_ammo`)
    })

    event.shapeless('slashbladeskin:sheath_design_drawing',
        ['last_smith:scroll_basic', 'minecraft:writable_book', 'slashblade:proudsoul'])
        .id("sdbf:sheath_design_drawing")

    // 地图传送粉：地图传送仪式（结构羽毛笔地图 3000 格以上传送）的消耗品
    event.shapeless('kubejs:map_teleport_powder',
        ['minecraft:ender_pearl', 'slashblade:proudsoul', 'minecraft:glowstone_dust', 'minecraft:redstone'])
        .id('sdbf:map_teleport_powder')

    event.shaped('2x integrateddynamics:logic_director', [
        'ACA',
        'ABA',
        'ACA'
    ], {
        A: 'integrateddynamics:crystalized_chorus_chunk',
        B: 'slashblade:proudsoul_sphere',
        C: 'integrateddynamics:crystalized_menril_chunk'
    }).id('sdbf:logic_director')

    event.shaped('slashbladetetra:modular_exchange', [
        'CAC',
        'ASA',
        'CAC'
    ], {
        A: '#forge:gems/amethyst',
        C: '#forge:gems/certus_quartz',
        S: 'slashblade:proudsoul_sphere'
    }).id('sdbf:modular_exchange')

    event.shaped('draconicevolution:advanced_dislocator', [
        'ACA',
        'BDB',
        'ABA'
    ], {
        A: 'wormhole:portal_stabilizer',
        B: 'wormhole:advanced_target_device',
        C: 'wormhole:advanced_target_cell',
        D: 'wormhole:advanced_energy_cell'
    }).id('sdbf:advanced_dislocator')

    event.shaped('slashblade_sendims:principle_of_sword_arts', [
        'ABE',
        'ACF',
        'ADE'
    ], {
        A: 'akashictome:tome',
        B: 'last_smith:scroll_sakura',
        C: 'last_smith:scroll_blade',
        D: 'last_smith:scroll_basic',
        E: 'last_smith:sakura_sphere',
        F: Item.of('patchouli:guide_book', '{"patchouli:book":"last_smith:smith_guide"}').weakNBT()
    }).id('sdbf:principle_of_sword_arts')

    event.shaped('ae2:mysterious_cube', [
        'DAD',
        'BEC',
        'DAD'
    ], {
        A: 'ae2:charged_certus_quartz_crystal',
        B: 'computercraft:computer_normal',
        C: 'computercraft:disk_drive',
        D: '#forge:plates/steel',
        E: '#forge:obsidian'
    }).id('sdbf:mysterious_cube')

    // s3
    // Placbo 硬编码
    event.shaped('apotheosis:hellshelf', [
        'ESE',
        'ABC',
        'ESE'
    ], {
        E: 'minecraft:nether_bricks',
        B: '#forge:bookshelves',
        A: '#forge:rods/blaze',
        C: Item.of('minecraft:potion', '{Potion:"minecraft:regeneration"}').weakNBT(),
        S: 'slashblade:proudsoul_ingot'
    }).id('apotheosis:hellshelf')

    // s3-4
    // Placbo 硬编码
    event.shaped('apotheosis:seashelf', [
        'ESE',
        'ABC',
        'ESE'
    ], {
        E: 'minecraft:prismarine_bricks',
        B: '#forge:bookshelves',
        A: 'minecraft:pufferfish',
        C: 'minecraft:potion',
        S: 'slashblade:proudsoul_sphere'
    }).id('apotheosis:seashelf')

    // s4
    event.shaped('apotheosis:dormant_deepshelf', [
        'ESE',
        'BBB',
        'ESE'
    ], {
        E: '#apotheosis:deepslate',
        B: 'minecraft:book',
        S: 'kubejs:delta_dust'
    }).id('sdbf:dormant_deepshelf')

    // s4-5
    event.shaped('apotheosis:endshelf', [
        'ESE',
        'IBP',
        'ESE'
    ], {
        E: 'minecraft:end_stone_bricks',
        I: 'apotheosis:infused_breath',
        B: '#forge:bookshelves', // 标签使用 # 前缀 / Tags use the # prefix
        P: 'minecraft:ender_pearl',
        S: 'slashblade:proudsoul_crystal'
    }).id('sdbf:endshelf')

    event.shaped('slashblade_sendims:estus_flask_1', [
        'ABA',
        'BCB',
        'ABA'
    ], {
        A: '#forge:gems/amethyst',
        B: ['aether:ambrosium_shard', '#forge:ingots/ironwood', '#forge:ingots/desh'],
        C: 'slashblade_sendims:estus_flask_0'
    }).id('sdbf:estus_flask_1')

    event.shaped('slashblade_sendims:estus_flask_2', [
        'ABA',
        'BCB',
        'ABA'
    ], {
        A: 'minecraft:netherite_scrap',
        B: ['#forge:ingots/knightmetal', '#forge:gems/carminite', '#forge:ingots/ostrum'],
        C: 'slashblade_sendims:estus_flask_1'
    }).id('sdbf:estus_flask_2')

    event.shaped('slashblade_sendims:estus_flask_3', [
        'ABA',
        'BCB',
        'ABA'
    ], {
        A: ['kubejs:mysterious_alkali_crystal', 'enderio:end_steel_ingot'],
        B: ['kubejs:scoria_ingot', '#forge:ingots/forgotten_metal'],
        C: 'slashblade_sendims:estus_flask_2'
    }).id('sdbf:estus_flask_3')

    event.shaped('slashblade_sendims:estus_flask_4', [
        'ABA',
        'BCB',
        'ABA'
    ], {
        A: ["minecraft:dragon_head", '#forge:ingots/terrasteel'],
        B: ['minecraft:elytra', '#forge:storage_blocks/platinum'],
        C: 'slashblade_sendims:estus_flask_3'
    }).id('sdbf:estus_flask_4')

    event.shaped('slashblade_sendims:estus_flask_5', [
        'ABA',
        'BCB',
        'ABA'
    ], {
        A: ["sgjourney:unity_shard", "titan_moon:meteoric_iron_ingot"],
        B: ["sgjourney:trinium_ingot", "titan_moon:polyphosphazene_coenzyme"],
        C: 'slashblade_sendims:estus_flask_4'
    }).id('sdbf:estus_flask_5')

    event.shaped('slashblade_sendims:estus_flask_6', [
        'ABA',
        'BCB',
        'ABA'
    ], {
        A: ["kubejs:storm_hydrogen_crystal", "kubejs:rainbowshift_entropy"],
        B: ["kubejs:titan-ii_composite_ingot", "elder_bosses:gate_fragment"],
        C: 'slashblade_sendims:estus_flask_5'
    }).id('sdbf:estus_flask_6')

    event.custom({
        "type": "sophisticatedbackpacks:basic_backpack",
        "conditions": [
            {
                "type": "sophisticatedcore:item_enabled",
                "itemRegistryName": "sophisticatedbackpacks:backpack"
            }
        ],
        "key": {
            "C": {
                "item": "quark:crate"
            },
            "L": {
                "tag": "forge:leather"
            },
            "S": {
                "tag": "forge:string"
            }
        },
        "pattern": [
            "SLS",
            "SCS",
            "LLL"
        ],
        "result": {
            "item": "sophisticatedbackpacks:backpack"
        }
    }).id("sdbf:basic_backpack")

    event.custom({
        "type": "sophisticatedbackpacks:backpack_upgrade",
        "conditions": [
            {
                "type": "sophisticatedcore:item_enabled",
                "itemRegistryName": "sophisticatedbackpacks:iron_backpack"
            }
        ],
        "key": {
            "B": {
                "item": "sophisticatedbackpacks:copper_backpack"
            },
            "S": {
                "tag": 'forge:ingots/steel'
            }
        },
        "pattern": [
            "SSS",
            "SBS",
            "SSS"
        ],
        "result": {
            "item": "sophisticatedbackpacks:iron_backpack"
        }
    }).id("sdbf:backpack_c_i")

    event.custom({
        "type": "sophisticatedbackpacks:backpack_upgrade",
        "conditions": [
            {
                "type": "sophisticatedcore:item_enabled",
                "itemRegistryName": "sophisticatedbackpacks:gold_backpack"
            }
        ],
        "key": {
            "B": {
                "item": "sophisticatedbackpacks:iron_backpack"
            },
            "G": {
                "tag": 'forge:storage_blocks/gold'
            },
            "S": {
                "item": 'slashblade:proudsoul_ingot'
            }
        },
        "pattern": [
            "GSG",
            "SBS",
            "GSG"
        ],
        "result": {
            "item": "sophisticatedbackpacks:gold_backpack"
        }
    }).id("sdbf:backpack_i_g")

    event.custom({
        "type": "sophisticatedbackpacks:backpack_upgrade",
        "conditions": [
            {
                "type": "sophisticatedcore:item_enabled",
                "itemRegistryName": "sophisticatedbackpacks:diamond_backpack"
            }
        ],
        "key": {
            "B": {
                "item": "sophisticatedbackpacks:gold_backpack"
            },
            "D": {
                "tag": 'forge:storage_blocks/diamond'
            },
            "S": {
                "item": 'slashblade:proudsoul_sphere'
            }
        },
        "pattern": [
            "DSD",
            "SBS",
            "DSD"
        ],
        "result": {
            "item": "sophisticatedbackpacks:diamond_backpack"
        }
    }).id("sdbf:backpack_g_d")

    event.custom({
        "type": "sophisticatedbackpacks:smithing_backpack_upgrade",
        "addition": {
            "item": 'slashblade:proudsoul_crystal'
        },
        "base": {
            "item": "sophisticatedbackpacks:diamond_backpack"
        },
        "result": {
            "item": "sophisticatedbackpacks:netherite_backpack"
        },
        "template": {
            "item": "minecraft:netherite_upgrade_smithing_template"
        }
    }).id("sdbf:backpack_d_n")

    event.shapeless('kubejs:high_carbon_iron_dust', [
        'thermal:iron_dust',
        'nuclearcraft:charcoal_dust',
        'nuclearcraft:charcoal_dust'
    ]).id('sdbf:high_carbon_iron_dust')

    event.blasting('thermal:steel_ingot', 'kubejs:high_carbon_iron_dust', 0, 600)
        .id('sdbf:steel_ingot_from_high_carbon_iron_dust')

    // 白鞘的普通铁锭路线，保留拔刀剑有序合成的刀身继承。
    event.custom({
        type: 'slashblade:shaped_blade',
        category: 'equipment',
        pattern: ['  L', ' L ', 'BG '],
        key: {
            B: { item: 'slashblade:slashblade_wood' },
            G: { tag: 'forge:ingots/gold' },
            L: { tag: 'forge:ingots/iron' }
        },
        result: { item: 'slashblade:slashblade_white' },
        show_notification: true
    }).id('sdbf:slashblade_white_from_iron')

    event.blasting('slashblade:proudsoul_tiny', [
        'slashblade_sendims:proud_soul_log'
    ], 0, 1200).id("sdbf:proudsoul_tiny_from_log")

    event.recipes.thermal.refinery([
        'slashblade:proudsoul_tiny',
        Fluid.of("minecraft:water", 50),
        Fluid.of("thermal:resin", 50)
    ],
        Fluid.of("kubejs:melted_proudsoul", 250)
    ).id("sdbf:proudsoul_tiny_from_fluid")

    event.recipes.thermal.smelter([
        Item.of('slashblade:proudsoul'),
        Item.of('slashblade:proudsoul_tiny').withChance(0.95)
    ], [
        Item.of('thermal:florb', '{Fluid:{Amount:1000,FluidName:"kubejs:melted_proudsoul"}}').weakNBT(),
        '#forge:rosin',
        'nuclearcraft:dimensional_blend_dust'
    ])
        .energy(16384)
        .id("sdbf:proudsoul_from_smelter")

    // 基础配方
    event.recipes.slashblade.proudsoul_shapeless_recipe('slashblade:proudsoul_ingot', [
        '2x #forge:ingots/steel',
        '4x slashblade:proudsoul',
        '3x minecraft:blaze_powder'
    ]).id('sdbf:proudsoul_ingot')

    event.recipes.slashblade.proudsoul_shapeless_recipe('slashblade:proudsoul_sphere', [
        '2x integrateddynamics:proto_chorus',
        '3x slashblade:proudsoul_ingot',
        '4x nuclearcraft:borax_dust'
    ]).id("sdbf:proudsoul_sphere")

    event.recipes.slashblade.proudsoul_shapeless_recipe('slashblade:proudsoul_crystal', [
        '3x the_bumblezone:glistering_honey_crystal',
        '3x slashblade:proudsoul_sphere',
        '3x productivebees:upgrade_base'
    ]).id("sdbf:proudsoul_crystal")

    event.recipes.slashblade.proudsoul_shapeless_recipe('slashblade:proudsoul_trapezohedron', [
        '6x slashblade:proudsoul_crystal',
        "deeprealm_4th:star_slurry",
        "deeprealm_4th:star_slurry_crystal"
    ]).id("sdbf:proudsoul_trapezohedron")

    // 高效配方
    event.recipes.thermal.smelter('slashblade:proudsoul_ingot', [
        '2x #forge:ingots/steel',
        '3x slashblade:proudsoul',
        '3x minecraft:blaze_powder'
    ])
        .energy(8192)
        .id("sdbf:proudsoul_ingot_acc")

    event.recipes.thermal.smelter('slashblade:proudsoul_sphere', [
        'integrateddynamics:proto_chorus',
        '2x slashblade:proudsoul_ingot',
        '3x nuclearcraft:borax_dust'
    ])
        .energy(8192)
        .id("sdbf:proudsoul_sphere_acc")

    event.recipes.thermal.smelter('2x slashblade:proudsoul_crystal', [
        '5x slashblade:proudsoul_sphere',
        '4x the_bumblezone:glistering_honey_crystal',
        '3x productivebees:upgrade_base'
    ])
        .energy(16384)
        .id("sdbf:proudsoul_crystal_acc")

    event.recipes.thermal.smelter('slashblade:proudsoul_trapezohedron', [
        '5x slashblade:proudsoul_crystal',
        "deeprealm_4th:star_slurry",
        "deeprealm_4th:star_slurry_crystal"
    ])
        .energy(32768)
        .id("sdbf:proudsoul_trapezohedron_acc")

    event.custom({
        type: 'integrateddynamics:crafting_special_energycontainer_combination',
        item: 'integrateddynamics:energy_battery',
        maxCapacity: 128000000
    }).id("sdbf:combine_batteries");

})


