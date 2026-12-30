// priority: 55
// 此处维护成就、FTB 节点位置和通天路的顺序。更新后运行 docs/tools/sdbf_achievements/sync_chapter.py。
// 普通条件可使用 travel、item、boss、craft 或 signal；通关组合条件使用 victory。
// 修改通天路的步骤顺序或目标时更新 routeVersion，迁移旧路线进度前保持定义 ID 稳定。
let sdbfAchievementDefinitions = {
  "routeVersion": 3,
  "route": [
    [{"kind":"travel","target":"tofucraft:tofu_world","label":"进入豆腐世界"}],
    [{"kind":"item","target":"tofucraft:tofu_upgrade_smithing_template","label":"获得钻石豆腐锻造模板"}],
    [{"kind":"travel","target":"sdbf:deep_realm_level_1","label":"进入深境一层"}],
    [{"kind":"boss","target":"cataclysm:the_harbinger","label":"击败先驱者","dimensions":["sdbf:deep_realm_level_1"]}, {"kind":"boss","target":"confluence:skeletron","label":"击败骷髅王","dimensions":["sdbf:deep_realm_level_1"]}],
    [{"kind":"travel","target":"twilightforest:twilight_forest","label":"进入暮色森林"}],
    [{"kind":"boss","target":"twilightforest:snow_queen","label":"击败冰雪女王","dimensions":["twilightforest:twilight_forest"]}],
    [{"kind":"travel","target":"aether:the_aether","label":"进入天境"}],
    [{"kind":"boss","target":"aether:valkyrie_queen","label":"击败女武神女王","dimensions":["aether:the_aether"]}, {"kind":"boss","target":"aether:slider","label":"击败滑行魔石","dimensions":["aether:the_aether"]}, {"kind":"boss","target":"aether:sun_spirit","label":"击败烈阳巨灵","dimensions":["aether:the_aether"]}, {"kind":"item","target":"deep_aether:stratus_ingot","label":"获得云母钢"}],
    [{"kind":"travel","target":"ad_astra:moon","label":"进入月球"}],
    [{"kind":"item","target":"ad_astra:moon_globe","label":"获得月球仪"}],
    [{"kind":"travel","target":"minecraft:the_nether","label":"进入下界"}],
    [{"kind":"boss","target":"minecraft:wither","label":"击败凋零","dimensions":["minecraft:the_nether"]}, {"kind":"boss","target":"netherman:azazel","label":"击败阿萨泻勒","dimensions":["minecraft:the_nether"]}, {"kind":"item","target":"confluence:pwnhammer","label":"击败血肉墙或血肉山（获得神锤）"}],
    [{"kind":"travel","target":"ad_astra:mars","label":"进入火星"}],
    [{"kind":"item","target":"ad_astra:tier_3_rocket","label":"获得三阶火箭"}],
    [{"kind":"travel","target":"sdbf:deep_realm_level_2","label":"进入深境二层"}],
    [{"kind":"boss","target":"cataclysm:the_leviathan","label":"击败利维坦","dimensions":["sdbf:deep_realm_level_2"]}, {"kind":"boss","target":"block_factorys_bosses:kraken","label":"击败克拉肯","dimensions":["sdbf:deep_realm_level_2"]}],
    [{"kind":"travel","target":"ad_astra:venus","label":"进入金星"}],
    [{"kind":"item","target":"ad_astra:calorite_ingot","label":"获得耐热金属"}],
    [{"kind":"travel","target":"midnight:the_midnight","label":"进入午夜"}],
    [{"kind":"boss","target":"block_factorys_bosses:infernal_dragon","label":"击败龙塔的龙","dimensions":["midnight:the_midnight"]}, {"kind":"boss","target":"elder_bosses:malenia","label":"击败米凯拉的利刃，马莲妮娅","dimensions":["midnight:the_midnight"]}],
    [{"kind":"travel","target":"undergarden:undergarden","label":"进入深园"}],
    [{"kind":"boss","target":"final_samurai:samurai","label":"击败武士X","dimensions":["undergarden:undergarden"]}, {"kind":"boss","target":"undergarden:forgotten_guardian","label":"击败遗忆守卫","dimensions":["undergarden:undergarden"]}, {"kind":"boss","target":"nuclearcraft:feral_ghoul_boss","label":"击败荒原之主","dimensions":["undergarden:undergarden"]}],
    [{"kind":"travel","target":"minecraft:the_end","label":"进入末地"}],
    [{"kind":"boss","target":"minecraft:ender_dragon","label":"击败末影龙","dimensions":["minecraft:the_end"]}],
    [{"kind":"boss","target":"cataclysm:ender_guardian","label":"击败末影守卫","dimensions":["minecraft:the_end","sdbf:inside_the_end"]}],
    [{"kind":"travel","target":"the_bumblezone:the_bumblezone","label":"进入黄蜂领域"}],
    [{"kind":"signal","target":"queen_essence","label":"完成蜜蜂女王试炼并获得蜜蜂精华","dimensions":["the_bumblezone:the_bumblezone"]}],
    [{"kind":"signal","target":"anchor_unlocked","label":"使用锚之碎片解锁主世界"}],
    [{"kind":"travel","target":"slashblade_sendims:saturn_ring","label":"进入土星环"}],
    [{"kind":"boss","target":"block_factorys_bosses:sandworm","label":"击败沙虫","dimensions":["slashblade_sendims:saturn_ring"]}],
    [{"kind":"travel","target":"sgjourney:abydos","label":"进入阿比多斯"}],
    [{"kind":"travel","target":"titan_moon:titan","label":"进入土卫六"}],
    [{"kind":"boss","target":"dog:devourer_head","label":"击败神明吞噬者","dimensions":["titan_moon:titan"]}],
    [{"kind":"travel","target":"deeprealm_4th:fourth_layer","label":"进入深境四层"}],
    [{"kind":"boss","target":"elder_bosses:promised_consort","label":"击败米凯拉的王，拉塔恩","dimensions":["deeprealm_4th:fourth_layer"]}]
  ],
  "achievements": [
    {"id":"rest_at_last","title":"迟来的安息","description":"在深境四层击败米凯拉的王，拉塔恩。","icon":"elder_bosses:god_and_lord_remembrance","position":[6,0],"criteria":{"kind":"victory"}},
    {"id":"a_thousand_worlds","title":"千界万锻","description":"以 N0 或更高的主轴难度击败拉塔恩。","icon":"slashblade_sendims:deeprealm_certificate","position":[8.5,0],"criteria":{"kind":"victory","noOtto":true,"minLevel":0}},
    {"id":"against_the_edge","title":"逆锋而上","description":"首次进入豆腐世界前，以 N+5 或更高难度锁定主轴，随后击败拉塔恩。","icon":"kubejs:difficulty_locker","position":[11,0],"criteria":{"kind":"victory","noOtto":true,"minLevel":5,"earlyLock":true}},
    {"id":"unretreating","title":"百战不退","description":"首次进入豆腐世界前，以 N+10 或更高难度锁定主轴，随后击败拉塔恩。","icon":"kubejs:difficulty_locker","position":[13.5,0],"criteria":{"kind":"victory","noOtto":true,"minLevel":10,"earlyLock":true}},
    {"id":"unbroken","title":"万劫不折","description":"首次进入豆腐世界前，以 N+15 或更高难度锁定主轴，随后击败拉塔恩。","icon":"kubejs:difficulty_locker","position":[16,0],"criteria":{"kind":"victory","noOtto":true,"minLevel":15,"earlyLock":true}},
    {"id":"living_legend","title":"活着的传奇","description":"首次进入豆腐世界前，以 N+18 或更高难度锁定主轴，随后击败拉塔恩。","icon":"kubejs:difficulty_locker","position":[18.5,0],"criteria":{"kind":"victory","noOtto":true,"minLevel":18,"earlyLock":true}},
    {"id":"hardcore","title":"极限模式","description":"在首次击败拉塔恩之前，个人死亡次数为零。","icon":"minecraft:totem_of_undying","position":[8.5,2.5],"criteria":{"kind":"victory","noOtto":true,"noDeaths":true}},
    {"id":"path_to_heaven","title":"通天路","description":"严格按照清单的顺序推进主线。同一步内的目标可以按任意顺序完成。","icon":"kubejs:anchor_shard","position":[11,2.5],"criteria":{"kind":"victory","noOtto":true,"route":true}},
    {"id":"touch_the_zenith","title":"触及天顶","description":"亲手制作任意一把伪·天顶剑。","icon":"kubejs:zenith_scroll_magic","position":[6,5],"criteria":{"kind":"craft","outputs":["slashblade:slashblade"],"targets":["sdbf:zenith/blade/magic","sdbf:zenith/blade/black_crown","sdbf:zenith/blade/divine_might","sdbf:zenith/blade/kingship","sdbf:zenith/blade/dark_curse"]}},
    {"id":"true_zenith","title":"登峰造极","description":"亲手制作任意一把真天顶剑。","icon":"slashblade:slashblade","position":[8.5,5],"criteria":{"kind":"craft","outputs":["slashblade:slashblade"],"targets":["sdbf:zenith/blade/final"]}},
    {"id":"ignite_the_sun","title":"点燃太阳","description":"搭建完整的聚变反应堆并启动聚变发电。","icon":"nuclearcraft:fusion_core","position":[13.5,5],"criteria":{"kind":"signal","target":"fusion_running"}},
    {"id":"light_the_black_hole","title":"点亮黑洞","description":"搭建完整的黑洞仓并成功生成黑洞。","icon":"nuclearcraft:chamber_terminal","position":[16,5],"criteria":{"kind":"signal","target":"black_hole_created"}},
    {"id":"perfect_convergence","title":"完美归墟","description":"在深境四层的「万流归墟」终战中参与输出，完成两项继承挑战并通关（月相挑战需亲自完成）。首次达成获得星界勋章。","icon":"slashblade_sendims:astral_medal","position":[7.5,-18.2],"criteria":{"kind":"signal","target":"perfect_convergence"}}
  ]
};
