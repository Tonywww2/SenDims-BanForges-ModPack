// priority: 150
// 攻击， 生命， 护甲
/**
 * 生物对应的模板，按怪物所在区域分组，区域按维度档从低到高排。
 * 一种怪出现在多个区域时放在最早遇到的地方；实际数值按怪物所在维度的档位取，与分在哪组无关。
 * 暮色森林分区表里的怪（twilightRegionTypes）不在这里登记。
 */
let mobTypes = new Map([
    // ===== 主世界：原版。minecraft:overworld，0_1，激活主世界阶段后 3_3 =====
    ["minecraft:zombie", typeA],
    ["minecraft:drowned", typeA],
    ["minecraft:zombie_villager", typeA],
    ["minecraft:husk", typeA],
    ["minecraft:skeleton", typeA],
    ["minecraft:stray", typeC],
    ["minecraft:skeleton_horse", typeA],
    ["minecraft:spider", typeB],
    ["minecraft:cave_spider", typeB],
    ["minecraft:creeper", typeB],
    ["minecraft:enderman", typeEnderman],
    ["minecraft:witch", typeA],
    ["minecraft:slime", typeSlime],
    ["minecraft:silverfish", typeSlime],
    ["minecraft:phantom", typeB],
    ["minecraft:warden", typeCEX2],

    // 灾厄村民
    ["minecraft:pillager", typeA],
    ["minecraft:vindicator", typeA],
    ["minecraft:evoker", typeA],
    ["minecraft:vex", typeSlime],
    ["minecraft:ravager", typeC],
    ["minecraft:illusioner", typeA],

    // 海洋
    ["minecraft:guardian", typeGuardian],
    ["minecraft:elder_guardian", bossType1],

    // 中立与被动
    ["minecraft:iron_golem", typeC],
    ["minecraft:villager", typeA],
    ["minecraft:wandering_trader", typeA],
    ["minecraft:trader_llama", typeA],
    ["minecraft:polar_bear", typeC],
    ["minecraft:wolf", type0],
    ["minecraft:horse", typeA],
    ["minecraft:donkey", typeA],
    ["minecraft:ocelot", typeA],
    ["minecraft:cat", type0],
    ["minecraft:rabbit", type0],
    ["minecraft:bat", type0],
    ["minecraft:pig", type0],
    ["minecraft:sheep", type0],
    ["minecraft:cow", type0],
    ["minecraft:goat", type0],
    ["minecraft:chicken", type0],
    ["minecraft:parrot", type0],
    ["minecraft:fox", type0],
    ["minecraft:panda", typeC],
    ["minecraft:camel", typeC],
    ["minecraft:bee", type0],
    ["minecraft:axolotl", type0],
    ["minecraft:dolphin", typeC],
    ["minecraft:turtle", typeD],
    ["minecraft:cod", type0],
    ["minecraft:salmon", type0],
    ["minecraft:pufferfish", type0],
    ["minecraft:squid", type0],
    ["minecraft:glow_squid", type0],
    ["minecraft:tropical_fish", type0],
    ["minecraft:armor_stand", type0],

    // ===== 主世界：泰拉生物（Confluence 自带的主世界刷怪；深境一层也会刷其中一部分） =====
    // 史莱姆
    ["confluence:blue_slime", typeSlime],
    ["confluence:purple_slime", typeSlime],
    ["confluence:green_slime", typeSlime],
    ["confluence:red_slime", typeSlime],
    ["confluence:yellow_slime", typeSlime],
    ["confluence:black_slime", typeSlime],
    ["confluence:pink_slime", typeSlime],
    ["confluence:green_dumpling_slime", typeSlime],
    ["confluence:golden_slime", typeSlime],
    ["confluence:swamp_slime", typeSlime],
    ["confluence:jungle_slime", typeSlime],
    ["confluence:desert_slime", typeSlime],
    ["confluence:ice_slime", typeSlime],
    ["confluence:tropic_slime", typeSlime],
    ["confluence:spiked_slime", typeSlime],

    // 地表与洞穴
    ["confluence:demon_eye", typeSlime],
    ["confluence:cave_bat", typeB],
    ["confluence:giant_shelly", typeC],
    ["confluence:giant_worm", typeD],
    ["confluence:nymph", typeC],
    ["confluence:flying_fish", typeSlime],
    ["confluence:wraith", typeB],
    ["confluence:harpy", typeB],
    // Confluence 接入 P4d：主世界通用刷怪表里其余的怪（深境一层带主世界标签的 4 个群系也会刷）
    ["confluence:armored_skeleton", typeD],
    ["confluence:rock_golem", typeC],
    ["confluence:giant_bat", typeB],
    ["confluence:werewolf", typeA],
    ["confluence:angler_fish", typeB],
    ["confluence:corrupt_goldfish", typeB],
    ["confluence:vicious_goldfish", typeB],
    ["confluence:blood_jelly", typeSlime],
    ["confluence:fungo_fish", typeSlime],
    ["confluence:fungi_bulb", typeC],
    ["confluence:giant_fungi_bulb", typeC],
    ["confluence:clinger", typeA],
    ["confluence:old_shaking_chest", typeAE],

    // 丛林、沙漠、冰雪
    ["confluence:jungle_bat", typeB],
    ["confluence:snatcher", typeA],
    ["confluence:man_eater", typeB],
    ["confluence:hornet", typeB],
    ["confluence:piranha", typeB],
    // Confluence 接入 P4b：丛林刷怪表里其余的怪
    ["confluence:moss_hornet", typeB],
    ["confluence:jungle_creeper", typeA],
    ["confluence:giant_flying_fox", typeB],
    ["confluence:giant_tortoise", typeC],
    ["confluence:spiked_jungle_slime", typeSlime],
    ["confluence:derpling", typeA],
    ["confluence:wooden_mimic", typeAE],
    ["confluence:golden_mimic", typeAE],
    ["confluence:antlion_swarmer", typeA],
    ["confluence:giant_antlion_swarmer", typeAE],
    ["confluence:tomb_crawler", typeD],
    ["confluence:ice_bat", typeB],
    ["confluence:snow_flinx", typeB],
    ["confluence:undead_viking", typeA],

    // 哥布林军队
    ["confluence:goblin_sorcerer", typeA],
    ["confluence:goblin_archer", typeB],
    ["confluence:goblin_peon", typeD],
    ["confluence:goblin_warrior", typeC],
    ["confluence:goblin_thief", typeB],
    ["confluence:goblin_scout", typeB],
    ["confluence:anger_goblin", typeC],

    // 骷髅
    ["confluence:dark_caster", typeB],
    ["confluence:anger_bones", typeA],
    ["confluence:short_bones", typeB],
    ["confluence:big_bones", typeD],
    ["confluence:big_anger_bones", typeD],
    ["confluence:big_muscle_anger_bones", typeC],
    ["confluence:big_helmet_anger_bones", typeC],
    ["confluence:cursed_skull", typeB],

    // 动物与城镇 NPC
    ["confluence:blue_jay", type0],
    ["confluence:bird", type0],
    ["confluence:bunny", type0],
    ["confluence:cardinal", type0],
    ["confluence:duck", typeA],
    ["confluence:squirrel", type0],
    ["confluence:guide", type0],
    ["confluence:clothier", type0],
    ["confluence:traveling_merchant", type0],
    ["confluence:demolitionist", typeA],
    ["confluence:goblin_tinkerer", type0],

    // ===== 主世界：其他模组 =====
    ["species:wicked", typeC],
    ["species:cliff_hanger", typeB],
    ["species:limpet", typeA],
    ["species:quake", typeD],
    ["species:ghoul", typeC],
    ["species:stackatick", typeA],
    ["species:leaf_hanger", typeA],
    ["quark:forgotten", typeB],
    ["artifacts:mimic", typeAEX1],
    ["strongerwanderer:phantom", typeCEX2],
    ["biomemakeover:ghost", typeA],
    ["bagusmob:tengu", typeB],
    ["bagusmob:ninjar", typeB],
    ["thermal:basalz", typeA],
    ["thermal:blizz", typeA],
    ["thermal:blitz", typeA],

    // 下界人（netherman）：结构只生成在主世界
    ["netherman:believer", typeA],
    ["netherman:totemus_puzzle", typeA],
    ["netherman:piglin_prisoner", typeA],
    ["netherman:believer_villager", typeA],
    ["netherman:welcomer", typeA],
    ["netherman:blacksmith", typeA],
    ["netherman:doctor", typeA],
    ["netherman:statue_entity", typeC],
    ["netherman:bell_guardian", typeC],
    ["netherman:manipulator", typeC],
    ["netherman:guardian", typeD],
    ["netherman:statue_bossunit", typeC],
    ["netherman:gilded_golem", typeAEX1],
    ["netherman:azazel_human", bossType2],
    ["netherman:azazel", bossType2],
    ["netherman:villager_prisoner", type0],
    ["netherman:ghastly", type0],
    ["netherman:trader", type0],

    // 被动
    ["quark:crab", type0],
    ["quark:shiba", type0],
    ["quark:stoneling", type0],
    ["quark:toretoise", typeD],
    ["biomemakeover:helmit_crab", type0],
    ["biomemakeover:scuttler", type0],
    ["biomemakeover:mushroom_trader", type0],
    ["biomemakeover:glowfish", type0],
    ["species:deepfish", type0],

    // 蜜蜂
    ["productivebees:configurable_bee", type0],
    ["productivebees:sweat_bee", type0],
    ["productivebees:digger_bee", type0],
    ["productivebees:mason_bee", type0],
    ["productivebees:green_carpenter_bee", type0],
    ["productivebees:yellow_black_carpenter_bee", type0],
    ["productivebees:bumble_bee", type0],
    ["productivebees:reed_bee", type0],
    ["productivebees:ashy_mining_bee", type0],
    ["productivebees:chocolate_mining_bee", type0],
    ["productivebees:resin_bee", type0],

    // ===== 豆腐世界。tofucraft:tofu_world，0_1 =====
    ["tofucraft:shudofuspider", typeB],
    ["tofucraft:fukumame_thower", typeA],
    ["tofucraft:zundamite", typeB],
    ["tofucraft:tofunian", typeA],
    ["tofucraft:traveler_tofunian", typeA],
    ["tofucraft:tofuslime", typeSlime],
    ["tofucraft:tofucreeper", typeB],
    ["tofucraft:tofuspider", typeB],
    ["tofucraft:tofu_gandlem", bossType1],

    // 被动
    ["tofucraft:tofupig", type0],
    ["tofucraft:tofufish", type0],
    ["tofucraft:tofucow", type0],

    // ===== 深境一层。sdbf:deep_realm_level_1，1_1 =====
    // 孢子、地牢：只在深境一层的群系里刷
    ["confluence:spore_skeleton", typeA],
    ["confluence:spore_zombie", typeA],
    ["confluence:hat_spore_zombie", typeA],
    ["confluence:spore_bat", typeB],
    ["confluence:ghost", typeA],
    ["confluence:dungeon_slime", typeSlime],

    // 洞穴群系（Darker Depths、YUNG's Cave Biomes）
    ["darkerdepths:body_snatcher", typeB],
    ["darkerdepths:void_soul", typeA],
    ["darkerdepths:void_soul_knight", typeAE],
    ["yungscavebiomes:ice_cube", typeSlime],

    // 灾变：远古工厂
    ["cataclysm:the_watcher", type0],
    ["cataclysm:the_prowler", typeAE],
    ["cataclysm:the_harbinger", bossType1],

    // ===== 暮色森林。twilightforest:twilight_forest，1_2。分区表里的 36 种怪见下方 twilightRegionTypes，这里只有动物、终焉城堡的怪和暮刃守卫 =====
    // 终焉城堡（暮色第一段）
    ["twilightforest:death_tome", typeA],
    ["twilightforest:wraith", typeA],
    ["twilightforest:kobold", typeA],
    ["twilightforest:redcap", typeA],
    ["twilightforest:redcap_sapper", typeA],
    ["twilightforest:fire_beetle", typeA],
    ["twilightforest:adherent", typeB],
    ["twilightforest:skeleton_druid", typeB],
    ["twilightforest:harbinger_cube", typeC],
    ["slashblade_sendims:twilight_blade_warden", bossType1],

    // 动物
    ["twilightforest:squirrel", type0],
    ["twilightforest:tiny_bird", type0],
    ["twilightforest:bighorn_sheep", type0],
    ["twilightforest:deer", type0],
    ["twilightforest:dwarf_rabbit", type0],
    ["twilightforest:boar", type0],
    ["twilightforest:raven", type0],
    ["twilightforest:penguin", type0],

    // ===== 天境。aether:the_aether，1_2 =====
    ["aether:aechor_plant", typeB],
    ["aether:blue_swet", typeSlime],
    ["aether:golden_swet", typeSlime],
    ["ancient_aether:festive_swet", typeSlime],
    ["aether_redux:vanilla_swet", typeSlime],
    ["aether:cockatrice", typeB],
    ["aether:fire_minion", typeD],
    ["aether:mimic", typeA],
    ["aether:sentry", typeD],
    ["aether:valkyrie", typeC],
    ["aether:zephyr", typeC],
    ["aether:aerwhale", typeC],
    ["deep_aether:venomite", typeB],
    ["aether:whirlwind", type0],
    ["aether:evil_whirlwind", type0],

    // 首领
    ["aether:valkyrie_queen", bossType1],
    ["aether:slider", bossType2],
    ["aether:sun_spirit", bossType2],
    ["lost_aether_content:aerwhale_king", bossType2],
    ["deep_aether:eots_segment", bossType1],
    ["deep_aether:eots_controller", bossType2],
    ["ancient_aether:fluffalo", bossType1],

    // 被动
    ["aether:sheepuff", type0],
    ["aether:phyg", type0],
    ["aether:moa", type0],
    ["aether:aerbunny", type0],
    ["aether:flying_cow", type0],
    ["deep_aether:aerglow_fish", type0],
    ["deep_aether:quail", type0],

    // ===== 月球。ad_astra:moon，1_2 =====
    ["ad_astra:star_crawler", typeA],
    ["ad_astra:corrupted_lunarian", typeC],
    ["ad_astra:lunarian", type0],
    ["ad_astra:lunarian_wandering_trader", type0],

    // ===== 下界。minecraft:the_nether，1_3 =====
    ["minecraft:piglin", typeA],
    ["minecraft:piglin_brute", typeAEX1],
    ["minecraft:zombified_piglin", typeA],
    ["minecraft:wither_skeleton", typeA],
    ["minecraft:blaze", typeA],
    ["minecraft:ghast", typeA],
    ["minecraft:hoglin", typeC],
    ["minecraft:zoglin", typeAE],
    ["minecraft:magma_cube", typeSlime],
    ["minecraft:strider", type0],
    ["quark:foxhound", typeB],
    ["quark:wraith", typeA],
    ["species:wraptor", type0],

    // 泰拉生物：地狱
    ["confluence:demon", typeA],
    ["confluence:voodoo_demon", typeA],
    ["confluence:fire_imp", typeB],
    ["confluence:hell_bat", typeB],
    ["confluence:lava_slime", typeSlime],

    // 泰拉生物：腐化与猩红（crimera 和三种史莱姆没在刷怪表里找到，按同类放在这里）
    ["confluence:eater_of_souls", typeA],
    ["confluence:devourer", typeA],
    ["confluence:decayeder", typeA],
    ["confluence:face_monster", typeA],
    ["confluence:blood_crawler", typeB],
    ["confluence:bloody_spore", typeB],
    ["confluence:blood_zombie", typeA],
    ["confluence:drippler", typeB],
    ["confluence:wandering_eye_fish", typeA],
    ["confluence:crimera", typeC],
    ["confluence:corrupt_slime", typeSlime],
    ["confluence:crimslime", typeSlime],
    // Confluence 接入 P4a：深境一层腐化、猩红群系刷怪表里其余的怪
    ["confluence:corruptor", typeA],
    ["confluence:herpling", typeA],
    ["confluence:blood_feeder", typeA],
    ["confluence:slimer", typeSlime],
    ["confluence:world_feeder", typeAE],
    ["confluence:corrupt_mimic", typeAE],
    ["confluence:crimson_mimic", typeAE],

    // 灾变：灵魂铁匠铺
    ["cataclysm:netherite_monstrosity", bossType2],
    ["cataclysm:netherite_ministrosity", typeAE],

    // ===== 火星。ad_astra:mars，1_4 =====
    ["ad_astra:martian_raptor", typeC],

    // 方块工厂：冥界竞技场
    ["block_factorys_bosses:soul_skeleton", typeA],
    ["block_factorys_bosses:soul_knight_wither_skeleton", typeD],
    ["block_factorys_bosses:pile_of_bones", typeD],
    ["block_factorys_bosses:underworld_knight", bossType2],

    // ===== 深境二层（世界树之海）。sdbf:deep_realm_level_2，2_1 =====
    ["confluence:arapaima", typeC],
    ["confluence:shark", typeA],
    ["confluence:green_jellyfish", typeSlime],
    ["confluence:blue_jellyfish", typeSlime],
    ["confluence:pink_jellyfish", typeA],
    ["confluence:granite_elemental", typeD],
    ["confluence:pixie", typeB],
    ["confluence:possessed_armor", typeC],
    // 神圣之地（圣化的世界树）
    ["confluence:unicorn", typeA],
    ["confluence:gastropod", typeB],
    ["confluence:chaos_elemental", typeA],
    ["confluence:luminous_slime", typeSlime],
    ["confluence:illuminant_bat", typeB],
    ["confluence:hallowed_mimic", typeAE],
    ["cataclysm:amethyst_crab", typeAE],

    // 灾变：沉没之城
    ["cataclysm:lionfish", type0],
    ["cataclysm:deepling", typeA],
    ["cataclysm:deepling_angler", typeB],
    ["cataclysm:deepling_brute", typeD],
    ["cataclysm:deepling_priest", typeA],
    ["cataclysm:deepling_warlock", typeA],
    ["cataclysm:drowned_host", typeA],
    ["cataclysm:symbiocto", typeB],
    ["cataclysm:coral_golem", typeAE],
    ["cataclysm:coralssus", typeAE],
    ["cataclysm:the_baby_leviathan", typeA],
    ["cataclysm:the_leviathan", bossType2],

    // 方块工厂：海怪船
    ["block_factorys_bosses:crossbow_pirate", typeB],
    ["block_factorys_bosses:pirate_rook", typeA],
    ["block_factorys_bosses:pirate_captain", typeC],
    ["block_factorys_bosses:kraken_tentacle", typeAE],
    ["block_factorys_bosses:kraken", bossType1],

    // ===== 金星、水星。ad_astra:venus、ad_astra:mercury，2_1 =====
    // 金星
    ["ad_astra:pygro", typeA],
    ["ad_astra:pygro_brute", typeAEX1],
    ["ad_astra:zombified_pygro", typeA],
    ["ad_astra:mogler", typeA],
    ["ad_astra:zombified_mogler", typeC],
    ["ad_astra:sulfur_creeper", typeA],

    // 灾变：诅咒金字塔（金星）
    ["cataclysm:koboleton", typeC],
    ["cataclysm:wadjet", typeA],
    ["cataclysm:kobolediator", typeAE],
    ["cataclysm:ancient_remnant", bossType1],

    // 灾变：燃烧竞技场（水星）
    ["cataclysm:ignited_berserker", typeD],
    ["cataclysm:ignited_revenant", typeAE],
    ["cataclysm:ignis", bossType1],

    // ===== 午夜。midnight:the_midnight，2_2 =====
    ["midnight:rifter", typeA],
    ["midnight:nightshade", typeC],
    ["midnight:slink", typeD],
    ["midnight:nightstag", typeD],
    ["midnight:nova", typeB],
    ["midnight:stinger", typeB],
    ["midnight:crystal_bug", typeB],

    // 方块工厂：龙塔
    ["block_factorys_bosses:flaming_skeleton_guard_sword", typeA],
    ["block_factorys_bosses:dragon_guard_sword", typeA],
    ["block_factorys_bosses:flaming_skeleton_guard_fireball", typeB],
    ["block_factorys_bosses:infernal_dragon", bossType1],

    // 上古首领：玛莱妮亚
    ["elder_bosses:malenia", bossType3],

    // ===== 地下花园。undergarden:undergarden，2_2 =====
    ["undergarden:rotbeast", typeC],
    ["undergarden:rotling", typeB],
    ["undergarden:rotwalker", typeA],
    ["undergarden:forgotten", typeD],
    ["undergarden:minion", typeD],
    ["undergarden:sploogie", typeSlime],
    ["undergarden:nargoyle", typeB],
    ["undergarden:muncher", typeA],
    ["undergarden:scintling", typeSlime],
    ["undergarden:stoneborn", typeA],
    ["undergarden:forgotten_guardian", bossType1],
    ["final_samurai:samurai", bossType1EX1],

    // 核废土群系
    ["nuclearcraft:feral_ghoul", typeA],
    ["nuclearcraft:feral_ghoul_boss", typeAE],

    // 被动
    ["undergarden:brute", type0],
    ["undergarden:gwib", type0],
    ["undergarden:gwibling", type0],
    ["undergarden:mog", type0],
    ["undergarden:dweller", type0],

    // ===== 末地。minecraft:the_end，2_3 =====
    ["minecraft:shulker", typeD],
    ["minecraft:endermite", typeSlime],
    ["minecraft:ender_dragon", bossTypeDragon],

    // 灾变：废墟要塞
    ["cataclysm:endermaptera", typeB],
    ["cataclysm:ender_golem", typeAE],
    ["cataclysm:ender_guardian", bossType1],

    // ===== 小行星带。sdbf:asteroid_belt，3_1 =====
    ["confluence:meteor_head", typeD],
    ["confluence:wyvern", typeA],

    // 灾变：卫城
    ["cataclysm:urchinkin", type0],
    ["cataclysm:hippocamtus", typeD],
    ["cataclysm:cindaria", typeC],
    ["cataclysm:clawdian", typeAE],
    ["cataclysm:scylla", bossType1],

    // ===== 蜂巢。the_bumblezone:the_bumblezone，3_2 =====
    ["the_bumblezone:rootmin", typeA],
    ["the_bumblezone:variant_bee", typeA],
    ["the_bumblezone:honey_slime", typeSlime],
    ["the_bumblezone:beehemoth", typeC],
    ["the_bumblezone:cosmic_crystal_entity", typeCosmicCrystal],
    ["the_bumblezone:bee_queen", bossType2EX2],

    // ===== 土星环。slashblade_sendims:saturn_ring，3_3 =====
    ["block_factorys_bosses:sandworm", bossType2],

    // ===== 里末地。sdbf:inside_the_end，3_3 =====
    ["draconicevolution:draconic_guardian", bossTypeDragon],

    // ===== 霜原星。ad_astra:glacio，4_1 =====
    ["ad_astra:glacian_ram", type0],

    // 灾变：冰霜监狱
    ["cataclysm:draugr", typeA],
    ["cataclysm:royal_draugr", typeB],
    ["cataclysm:elite_draugr", typeC],
    ["cataclysm:aptrgangr", typeAE],
    ["cataclysm:maledictus", bossType1],

    // ===== 土卫六。titan_moon:titan，4_1 =====
    ["titan_moon:methane_midge", type0],
    ["titan_moon:aero_jelly", type0],
    ["titan_moon:cryo_scavenger", typeC],
    ["titan_moon:hydrotroph_grazer", type0],
    ["titan_moon:ammonia_stalker", typeA],
    ["titan_moon:corrupted_probe", typeC],
    ["titan_moon:tholin_weaver", typeC],
    ["titan_moon:native_ice_worm", bossType1],

    // ===== 深境四层。deeprealm_4th:fourth_layer，4_2 =====
    ["elder_bosses:promised_consort", bossType4],
    ["elder_bosses:promised_consort_clone", bossType4],
    ["elder_bosses:mounted_trial", bossType3],

    // ===== 召唤出来的首领和怪：按召唤处的维度档 =====
    ["minecraft:wither", bossType2],
    ["botania:pixie", typeA],
    ["botania:doppleganger", bossTypeGaia],

    // 泰拉首领
    ["confluence:king_slime", bossType1],
    ["confluence:eye_of_cthulhu", bossType1],
    ["confluence:eater_of_worlds", bossType2],
    ["confluence:brain_of_cthulhu", bossType1],
    ["confluence:queen_bee", bossType1],
    ["confluence:skeletron", bossType1],
    ["confluence:dungeon_guardian", bossType2EX2],
    ["confluence:deerclops", bossType2],

    // 血肉之墙与它召出的怪
    ["confluence:wall_of_flesh", bossType2],
    ["confluence:hill_of_flesh", bossType2],
    ["confluence:the_hungry", typeB],
    ["confluence:hill_hungry", typeB],
    ["confluence:leech", typeC],

    // 泰拉困难模式首领与首领附属（Confluence 接入 P3）
    ["confluence:queen_slime", bossType1],
    ["confluence:retinazer", bossType1],
    ["confluence:spazmatism", bossType1],
    ["confluence:the_destroyer", bossType2],
    ["confluence:skeletron_prime", bossType2],
    ["confluence:plantera", bossType2],
    ["confluence:empress_of_light", bossType3],
    ["confluence:duke_fishron", bossType3],
    ["confluence:sharkron", typeB],
    ["confluence:lunatic_cultist", bossType2],
    ["confluence:boss_worm_segment", typeAE],
    ["confluence:skeletron_hand", typeAE],
    ["confluence:skeletron_prime_arm", typeAE],
    ["confluence:phantasm_dragon", typeAE],
    ["confluence:servant_of_cthulhu", type0],
    ["confluence:brain_fake", type0],
    ["confluence:the_destroyer_probe", type0],
    ["confluence:plantera_tentacle", type0],
    ["confluence:lunatic_cultist_clone", type0],
    ["confluence:ancient_doom", type0],
    ["confluence:ancient_vision", type0],
    ["confluence:crystal_slime", typeSlime],
    ["confluence:bouncy_slime", typeSlime],
    ["confluence:heavenly_slime", typeSlime],

    // 汇流 1.2.16。地牢后期的装甲骷髅、法师和射手沿用同类职业的档位。
    ["confluence:giant_cursed_skull", typeA],
    ["confluence:rusty_armored_bones_axe", typeD],
    ["confluence:rusty_armored_bones_flail", typeD],
    ["confluence:rusty_armored_bones_sword", typeD],
    ["confluence:rusty_armored_bones_sword_no_armor", typeA],
    ["confluence:blue_armored_bones", typeD],
    ["confluence:blue_armored_bones_mace", typeD],
    ["confluence:blue_armored_bones_no_pants", typeD],
    ["confluence:blue_armored_bones_sword", typeD],
    ["confluence:hell_armored_bones", typeD],
    ["confluence:hell_armored_bones_spike_shield", typeC],
    ["confluence:hell_armored_bones_mace", typeD],
    ["confluence:hell_armored_bones_sword", typeD],
    ["confluence:ragged_caster_open_coat", typeB],
    ["confluence:necromancer_armored", typeA],
    ["confluence:diabolist_white", typeB],
    ["confluence:skeleton_sniper", typeB],
    ["confluence:tactical_skeleton", typeA],
    ["confluence:skeleton_commando", typeB],
    ["confluence:librarian_skeleton", typeB],

    // 血月、钓鱼和雪人军团。军团沿用汇流的事件开关。
    ["confluence:clown", typeC],
    ["confluence:chattering_teeth_bomb", typeB],
    ["confluence:blood_squid", typeA],
    ["confluence:hemogoblin_shark", typeAE],
    ["confluence:dreadnautilus", typeAE],
    ["confluence:snow_balla", typeB],
    ["confluence:mister_stabby", typeA],
    ["confluence:snowman_gangsta", typeB],

    // 精锐劫掠和其他灾厄村民。近战重甲、远程轻甲，皇家护卫和领航者按精英处理。
    ["confluence:mountaineer", typeA],
    ["confluence:mountaineer_golden", typeD],
    ["confluence:mountaineer_diamond", typeC],
    ["confluence:vindicator_golden", typeD],
    ["confluence:vindicator_diamond", typeC],
    ["confluence:pillager_golden", typeB],
    ["confluence:pillager_diamond", typeA],
    ["confluence:usurper", typeA],
    ["confluence:air_raider", typeB],
    ["confluence:iceologer", typeB],
    ["confluence:geomancer", typeB],
    ["confluence:enchanter", typeB],
    ["confluence:raid_illusioner", typeA],
    ["confluence:navigator", typeAE],
    ["confluence:royal_guard", typeAE],
    ["confluence:arch_illager", typeAE],
    ["confluence:senior_witch", typeB],
    ["confluence:shapeshift_witch", typeB],
    ["confluence:demonized_witch", typeA],
    ["confluence:flying_broom", typeB],
    ["confluence:bouncy_witch", typeB],
    ["confluence:berserk_cauldron", typeC],

    // 其他生态、天气和困难模式生物
    ["confluence:wandering_eye", typeA],
    ["confluence:pigron_corruption", typeA],
    ["confluence:pigron_crimson", typeA],
    ["confluence:pigron_hallow", typeA],
    ["confluence:glare", typeB],
    ["confluence:hallow_glare", typeB],
    ["confluence:blast_spirit", typeB],
    ["confluence:ice_melon_golem", typeC],
    ["confluence:parrotera", typeA],
    ["confluence:ebony_lord", typeAE],
    ["confluence:gale", typeA],
    ["confluence:vulture", typeB],
    ["confluence:skeleton_archer", typeB],
    ["confluence:floaty_gross", typeA],
    ["confluence:moth", typeAE],
    ["confluence:anomura_fungus", typeA],
    ["confluence:ichor_sticker", typeB],
    ["confluence:tortured_soul", typeA],
    ["confluence:glider", typeA],
    ["confluence:nightmare", typeB],
    ["confluence:snowper", typeB],
    ["confluence:snow_creeper_golem", typeC],
    ["confluence:rainbow_slime", typeSlime],
    ["confluence:umbrella_slime", typeSlime],
    ["confluence:variant_slime", typeSlime],

    // 城镇 NPC。税收官已有模板。
    ["confluence:liaison", type0],
    ["confluence:pirate", type0],
    ["confluence:princess", type0],
    ["confluence:santa_claus", type0],

    // ===== 汇流其余生物（2026-12-10 补全：汇流的生物都在这张表里，不再按中立模板兜底） =====
    // 汇流其余的怪：均衡
    ["confluence:zombie", typeA],
    ["confluence:raincoat_zombie", typeA],
    ["confluence:slime_zombie", typeA],
    ["confluence:frozen_zombie", typeA],
    ["confluence:pink_frozen_zombie", typeA],
    ["confluence:undead_miner", typeA],
    ["confluence:wall_creeper", typeA],
    ["confluence:black_recluse", typeA],
    ["confluence:sand_poacher", typeA],
    ["confluence:mummy", typeA],
    ["confluence:dark_mummy", typeA],
    ["confluence:blood_mummy", typeA],
    ["confluence:light_mummy", typeA],
    ["confluence:ghoul", typeA],
    ["confluence:tainted_ghoul", typeA],
    ["confluence:vile_ghoul", typeA],
    ["confluence:dreamer_ghoul", typeA],
    ["confluence:base_bones", typeA],
    ["confluence:red_devil", typeA],
    ["confluence:the_groom", typeA],
    ["confluence:the_bride", typeA],
    ["confluence:zombie_merman", typeA],
    ["confluence:sand_shark", typeA],
    ["confluence:bone_biter", typeA],
    ["confluence:flesh_reaver", typeA],
    ["confluence:crystal_thresher", typeA],
    ["confluence:goblin_warlock", typeA],
    ["confluence:pirate_deckhand", typeA],
    ["confluence:pirate_corsair", typeA],
    ["confluence:pirates_curse", typeA],
    ["confluence:brain_scrambler", typeA],
    ["confluence:gray_grunt", typeA],
    ["confluence:gigazapper", typeA],
    ["confluence:gigazapper_af2", typeA],
    // 脆皮
    ["confluence:little_hornet", typeB],
    ["confluence:gnome", typeB],
    ["confluence:ice_elemental", typeB],
    ["confluence:antlion_larva", typeB],
    ["confluence:antlion_charger", typeB],
    ["confluence:dark_lamia", typeB],
    ["confluence:light_lamia", typeB],
    ["confluence:desert_spirit", typeB],
    ["confluence:enchanted_sword_monster", typeB],
    ["confluence:necromancer", typeB],
    ["confluence:diabolist", typeB],
    ["confluence:ragged_caster", typeB],
    ["confluence:dungeon_spirit", typeB],
    ["confluence:lava_bat", typeB],
    ["confluence:corrupt_penguin", typeB],
    ["confluence:vicious_penguin", typeB],
    ["confluence:angry_nimbus", typeB],
    ["confluence:windy_balloon", typeB],
    ["confluence:angry_tumbler", typeB],
    ["confluence:shadowflame_apparition", typeB],
    ["confluence:pirate_deadeye", typeB],
    ["confluence:pirate_crossbower", typeB],
    ["confluence:pirate_parrot", typeB],
    ["confluence:martian_probe", typeB],
    ["confluence:martian_engineer", typeB],
    ["confluence:ray_gunner", typeB],
    ["confluence:visual_neuron", typeB],
    ["confluence:hostile_bunny", typeB],
    ["confluence:explosive_bunny", typeB],
    // 坦克（含固定不动的炮台、植物）
    ["confluence:ice_tortoise", typeC],
    ["confluence:icy_merman", typeC],
    ["confluence:antlion", typeC],
    ["confluence:basilisk", typeC],
    ["confluence:blood_tumors", typeC],
    ["confluence:angry_dandelion", typeC],
    ["confluence:pirate_captain", typeC],
    ["confluence:tesla_turret", typeC],
    ["confluence:scutlix", typeC],
    // 重甲
    ["confluence:digger", typeD],
    ["confluence:crawdad", typeD],
    ["confluence:granite_golem", typeD],
    ["confluence:hoplite", typeD],
    ["confluence:armored_viking", typeD],
    ["confluence:bone_serpent", typeD],
    ["confluence:martian_officer", typeD],
    // 史莱姆
    ["confluence:mother_slime", typeSlime],
    ["confluence:baby_slime", typeSlime],
    ["confluence:slimeling", typeSlime],
    ["confluence:wingless_slimer", typeSlime],
    ["confluence:spiked_ice_slime", typeSlime],
    ["confluence:flesh_slime", typeSlime],
    ["confluence:sweet_slime", typeSlime],
    // 精英：稀有怪、困难模式宝箱怪、大型怪
    ["confluence:tim", typeAE],
    ["confluence:rune_wizard", typeAE],
    ["confluence:doctor_bones", typeAE],
    ["confluence:jungle_mimic", typeAE],
    ["confluence:ice_mimic", typeAE],
    ["confluence:shadow_mimic", typeAE],
    ["confluence:water_bolt_mimic", typeAE],
    ["confluence:paladin", typeAE],
    ["confluence:bone_lee", typeAE],
    ["confluence:wither_bone_serpent", typeAE],
    ["confluence:ice_golem", typeAE],
    ["confluence:martian_walker", typeAE],
    ["confluence:arch_wyvern", typeAE],
    // 首领
    ["confluence:prime_ender_dragon", bossType2],
    // 首领附属、动物、城镇 NPC、随身储物和展示用实体：中立
    ["confluence:plantera_hook", type0],
    ["confluence:clumsy_balloon_slime", type0],
    ["confluence:butterfly", type0],
    ["confluence:grasshopper", type0],
    ["confluence:stinkbug", type0],
    ["confluence:firefly", type0],
    ["confluence:fairy", type0],
    ["confluence:cloud_sheep", type0],
    ["confluence:cluckshroom", type0],
    ["confluence:goldfish", type0],
    ["confluence:dragonfly", type0],
    ["confluence:crab", type0],
    ["confluence:penguin", type0],
    ["confluence:scorpion", type0],
    ["confluence:grubby", type0],
    ["confluence:sluggy", type0],
    ["confluence:buggy", type0],
    ["confluence:mystic_frog", type0],
    ["confluence:worm", type0],
    ["confluence:snail", type0],
    ["confluence:fealing", type0],
    ["confluence:glowing_snail", type0],
    ["confluence:truffle_worm", type0],
    ["confluence:glowing_mooshroom", type0],
    ["confluence:glowing_cluckshroom", type0],
    ["confluence:lightning_bug", type0],
    ["confluence:prismatic_lacewing", type0],
    ["confluence:hell_butterfly", type0],
    ["confluence:magma_snail", type0],
    ["confluence:maggot", type0],
    ["confluence:ladybug", type0],
    ["confluence:merchant", type0],
    ["confluence:nurse", type0],
    ["confluence:arms_dealer", type0],
    ["confluence:dye_trader", type0],
    ["confluence:painter", type0],
    ["confluence:zoologist", type0],
    ["confluence:dryad", type0],
    ["confluence:witch_doctor", type0],
    ["confluence:party_girl", type0],
    ["confluence:angler", type0],
    ["confluence:female_angler", type0],
    ["confluence:stylist", type0],
    ["confluence:mechanic", type0],
    ["confluence:golfer", type0],
    ["confluence:wizard", type0],
    ["confluence:tax_collector", type0],
    ["confluence:truffle", type0],
    ["confluence:steampunker", type0],
    ["confluence:cyborg", type0],
    ["confluence:skeleton_merchant", type0],
    ["confluence:old_man", type0],
    ["confluence:nerdy_slime", type0],
    ["confluence:cool_slime", type0],
    ["confluence:elder_slime", type0],
    ["confluence:clumsy_slime", type0],
    ["confluence:diva_slime", type0],
    ["confluence:surly_slime", type0],
    ["confluence:mystic_slime", type0],
    ["confluence:squire_slime", type0],
    ["confluence:chester", type0],
    ["confluence:piggy_bank", type0],
    ["confluence:bestiary_entry_display", type0],
    ["confluence:rainbow_sheep", type0],

    // ===== 位置未确认：没在本包的刷怪表和结构里找到 =====
    ["species:cruncher", typeA],
    ["species:birt", type0],
    ["bagusmob:hunter_boar", typeA],
    ["bagusmob:burner_hog", typeA],
    ["dog:devourer_head", typeAE],
    ["dog:devourer_segment", typeAE],
    ["dog:devourer_tail", typeAE],

    // 方块工厂雪怪：雪怪藏身处的群系标签为空，结构不生成
    ["block_factorys_bosses:yeti", bossType1],
]);

/**
 * 暮色森林的怪按新流程分区（docs/development/暮色森林敌人与首领数值模板-2026-11-18.md）。
 * 暮色是 1.2 + 1.3 的维度：前半段在 1.2，后半段是 1.3（EX 模板的定位）。
 * [模板, 档位偏移]：偏移 1 等于高一档（1_2 → 1_3，即 EX1），非整数在两档之间插值。
 * 表里的怪在所有维度都按这张表：模板用这里的，档位取当地维度档再加偏移（星门星球、试炼之门里也一样）。
 * 它们不在 mobTypes 里登记；没列出的暮色怪（动物、终焉城堡的怪、暮刃守卫）按 mobTypes。
 */
let twilightRegionTypes = new Map([
    // 段 2：荆棘高地、巨魔洞穴、云上城堡
    ["twilightforest:troll", [typeC, 1 / 5]],
    ["twilightforest:giant_miner", [typeA, 2 / 5]],
    ["twilightforest:armored_giant", [typeA, 2 / 5]],
    // 段 3：普通群系、沼泽、迷宫
    ["twilightforest:pinch_beetle", [typeB, 1 / 4]],
    ["twilightforest:slime_beetle", [typeC, 1 / 4]],
    ["twilightforest:king_spider", [bossType1W, 1 / 4]],
    ["twilightforest:minotaur", [typeA, 1 / 4]],
    ["twilightforest:maze_slime", [typeSlime, 1 / 4]],
    ["twilightforest:minoshroom", [bossType1, 1 / 4]],
    
    ["twilightforest:hostile_wolf", [typeB, 1 / 3]],
    ["twilightforest:mist_wolf", [typeB, 1 / 3]],
    ["twilightforest:swarm_spider", [typeB, 1 / 3]],
    ["twilightforest:hedge_spider", [typeB, 1 / 3]],
    ["twilightforest:mosquito_swarm", [typeB, 1 / 3]],
    // 段 4、5：火焰沼泽、娜迦庭院
    ["twilightforest:hydra", [bossTypeHydraA, 1 / 2]],
    ["twilightforest:naga", [bossType1, 1 / 2]],
    // 段 6：黑暗森林、骑士要塞
    ["twilightforest:helmet_crab", [typeB, 1 / 2]],
    ["twilightforest:blockchain_goblin", [typeA, 1 / 2]],
    ["twilightforest:lower_goblin_knight", [typeD, 1 / 2]],
    ["twilightforest:upper_goblin_knight", [typeB, 1 / 2]],
    ["twilightforest:knight_phantom", [bossType1W, 1 / 2]],
    // 段 7：幽冥高塔
    ["twilightforest:towerwood_borer", [typeB, 2 / 3]],
    ["twilightforest:carminite_broodling", [typeB, 2 / 3]],
    ["twilightforest:carminite_ghastling", [typeB, 2 / 3]],
    ["twilightforest:carminite_ghastguard", [typeB, 2 / 3]],
    ["twilightforest:carminite_golem", [typeC, 2 / 3]],
    ["twilightforest:ur_ghast", [bossType2, 2 / 3]],
    // 段 8：巫妖塔。偏移 1 即 EX1，进入 1.3 部分（打完可经暮色去下界）
    ["twilightforest:lich", [bossType2, 1]],
    // 段 9、10：积雪森林、冰川、极光宫殿，暮色里 1.3 的上沿（EX2）
    ["twilightforest:yeti", [typeAEX2, 0]],
    ["twilightforest:winter_wolf", [typeB, 1.2]],
    // Confluence 接入 P4b：小雪怪刷在积雪森林，和冬狼同档（表里的设定在所有维度生效）
    ["confluence:snow_flinx", [typeB, 1.2]],
    ["twilightforest:alpha_yeti", [bossType1, 1.1]],
    ["twilightforest:snow_guardian", [typeAEX2, 0]],
    ["twilightforest:stable_ice_core", [typeAEX2, 0]],
    ["twilightforest:unstable_ice_core", [typeB, 1.2]],
    ["twilightforest:ice_crystal", [typeB, 1.2]],
    ["twilightforest:snow_queen", [bossType2, 1.2]]
]);

/**
 * 黑名单
 */
let entityBlackList = new Set([
    "powerful_dummy:test_dummy",
]);

ServerEvents.tags("entity_type", event => {
    let addBoss = (type, e) => {
        if (type.isBoss) {
            event.add("sdbf:bosses", e);
            event.add("enderio:soul_vial_blacklist", e);
        }
    };
    mobTypes.forEach((type, e) => addBoss(type, e));
    twilightRegionTypes.forEach((entry, e) => addBoss(entry[0], e));
});
