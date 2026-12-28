// 以操作 ID 为准。共用鼠标键、修饰键或字母键的其他操作保持原样。
if (Platform.isClientEnvironment()) {
    // 这些操作保留自定义入口。当前键位由 options.txt 管理，重启时不清空玩家自己的绑定。
    let optionalKeys = [
        // Minecraft
        'key.socialInteractions',
        'key.smoothCamera',
        'key.spectatorOutlines',
        'key.saveToolbarActivator',
        'key.loadToolbarActivator',
        'key.advancements',
        // 集成终端
        'key.integratedterminals.terminal.tab.next',
        'key.integratedterminals.terminal.tab.previous',
        'key.integratedterminals.terminal.craftinggrid.clearplayer',
        'key.integratedterminals.terminal.craftinggrid.clearstorage',
        'key.integratedterminals.terminal.craftinggrid.balance',
        'key.integratedterminals.terminal.portable.open',
        // ModernFix
        'key.modernfix.config',
        // Shrink
        'key.shrink.shrink',
        // 神化
        'key.apotheosis.toggle_radial_mining',
        // 植物魔法
        'key.botania_corporea_request',
        // JEI Copy Recipe JSON
        'jcrj.show.item.info',
        // Powerful Dummy
        'key.powerful_dummy.cleardps',
        // 伤害统计
        'key.damagestats.toggle_overlay',
        // 越肩视角
        'key.shouldersurfing.adjust_camera_left',
        'key.shouldersurfing.adjust_camera_right',
        'key.shouldersurfing.adjust_camera_in',
        'key.shouldersurfing.adjust_camera_out',
        'key.shouldersurfing.adjust_camera_up',
        'key.shouldersurfing.adjust_camera_down',
        'key.shouldersurfing.swap_shoulder',
        'key.shouldersurfing.toggle_first_person',
        'key.shouldersurfing.toggle_third_person_front',
        'key.shouldersurfing.toggle_third_person_back',
        'key.shouldersurfing.free_look',
        'key.shouldersurfing.toggle_camera_coupling',
        'key.shouldersurfing.toggle_x_offset_presets',
        'key.shouldersurfing.toggle_y_offset_presets',
        'key.shouldersurfing.toggle_z_offset_presets',
        'key.shouldersurfing.enter_first_person',
        'key.shouldersurfing.enter_third_person_front',
        'key.shouldersurfing.enter_third_person_back',
        'key.shouldersurfing.enter_shoulder_surfing',
        // Ad Astra
        'key.ad_astra.toggle_suit_flight',
        'key.ad_astra.open_radio',
        // 精妙核心
        'key.sophisticatedcore.sort',
        'key.sophisticatedcore.transfer_to_storage',
        'key.sophisticatedcore.transfer_to_inventory',
        // 精妙背包
        'key.sophisticatedbackpacks.inventory_interaction',
        'key.sophisticatedbackpacks.tool_swap',
        'key.sophisticatedbackpacks.toggle_upgrade_5',
        'key.sophisticatedbackpacks.toggle_upgrade_4',
        'key.sophisticatedbackpacks.toggle_upgrade_3',
        'key.sophisticatedbackpacks.toggle_upgrade_2',
        'key.sophisticatedbackpacks.toggle_upgrade_1',
        // 灾变
        'key.cataclysm.ability',
        'key.cataclysm.helmet_ability',
        'key.cataclysm.chestplate_ability',
        'key.cataclysm.boots_ability',
        // Species
        'key.extend',
        'key.retract',
        'key.species.disguise_action',
        // Chloride
        'chloride.zoom',
        // Ender IO
        'keybinding.enderio.probe_mode',
        // Easy Villagers
        'key.easy_villagers.pick_up',
        // Curios
        'key.curios.open.desc',
        // FramedBlocks
        'framedblocks.key.update_cull',
        'framedblocks.key.wipe_cache',
        // JEI
        'key.jei.toggleWildcardHideIngredient',
        'key.jei.toggleHideIngredient',
        'key.jei.recipeForward',
        'key.jei.cheatOneItemToInventory',
        'key.jei.toggleBookmarkOverlay',
        'key.jei.toggleEditMode',
        'key.jei.copy.recipe.id',
        // YSM
        'key.yes_steve_model.lock_roulette.desc',
        'key.yes_steve_model.open_extra_player_render.desc',
        'key.yes_steve_model.extra_animation.0.desc',
        'key.yes_steve_model.extra_animation.1.desc',
        'key.yes_steve_model.extra_animation.2.desc',
        'key.yes_steve_model.extra_animation.3.desc',
        'key.yes_steve_model.extra_animation.4.desc',
        'key.yes_steve_model.extra_animation.5.desc',
        'key.yes_steve_model.extra_animation.6.desc',
        'key.yes_steve_model.extra_animation.7.desc',
        // 气动工艺
        'pneumaticcraft.helmet.hack',
        'pneumaticcraft.helmet.debugging.drone',
        'pneumaticcraft.boots.kick',
        'pneumaticcraft.chestplate.launcher',
        'pneumaticcraft.boots.jet_boots',
        // CoFH
        'key.cofh.mode_change_increment',
        'key.cofh.mode_change_decrement',
        // Sketch Render
        'sketch_render.key.config',
        // XaeroPlus
        'xaeroplus.keybind.world_map_rotate_here',
        'xaeroplus.keybind.switch_waypoints_to_nether',
        'xaeroplus.keybind.switch_waypoints_to_end',
        'xaeroplus.setting.new_chunks_highlighting',
        'xaeroplus.setting.lava_columns',
        'xaeroplus.setting.spawn_chunks',
        'xaeroplus.setting.player_spawn_chunks',
        'xaeroplus.setting.portals',
        'xaeroplus.keybind.switch_to_end',
        'xaeroplus.setting.old_chunks_highlighting',
        'xaeroplus.setting.palette_new_chunks_highlighting',
        'xaeroplus.setting.region_grid',
        'xaeroplus.keybind.switch_to_overworld',
        'xaeroplus.setting.show_render_distance',
        'xaeroplus.keybind.switch_to_nether',
        'xaeroplus.setting.map_art_grid',
        'xaeroplus.gui.world_map.start_drawing',
        'xaeroplus.keybind.switch_waypoints_to_overworld',
        'xaeroplus.setting.beacons_overlay',
        'xaeroplus.setting.portal_skip_detection',
        // Xaero 小地图
        'gui.xaero_minimap_settings',
        'gui.xaero_minimap_server_profiles',
        'gui.xaero_instant_waypoint',
        'gui.xaero_switch_waypoint_set',
        'gui.xaero_display_all_sets',
        'gui.xaero_reverse_entity_radar',
        'gui.xaero_alternative_list_players',
        'gui.xaero_toggle_tracked_players_on_map',
        'gui.xaero_toggle_tracked_players_in_world',
        'gui.xaero_toggle_pac_chunk_claims',
        // Modern UI
        'key.modernui.openCenter',
        // 汇流
        'key.confluence.activate_set_bonus',
        // 天境
        'key.aether.gravitite_jump_ability.desc',
        'key.aether.invisibility_toggle.desc',
        // Deep Aether
        'key.deep_aether.stratus_dash_ability.desc',
        'key.deep_aether.slider_eye_ability',
        // Aether Redux
        'key.aether_redux.shoot_fireball.desc',
        // Xaero 世界地图
        'gui.xaero_open_settings',
        'gui.xaero_world_map_server_settings',
        'gui.xaero_map_zoom_in',
        'gui.xaero_map_zoom_out',
        'gui.xaero_quick_confirm',
        'gui.xaero_toggle_dimension',
        // FindMe
        'key.findme.pull_one',
        'key.findme.pull_stack',
        // 龙之研究
        'key.draconicevolution.tool_config',
        // Jade
        'key.jade.show_overlay',
        'key.jade.toggle_liquid',
        'key.jade.narrate',
        // Quark
        'quark.emote.no',
        'quark.emote.yes',
        'quark.emote.wave',
        'quark.emote.salute',
        'quark.emote.cheer',
        'quark.emote.clap',
        'quark.emote.think',
        'quark.emote.point',
        'quark.emote.shrug',
        'quark.emote.headbang',
        'quark.emote.weep',
        'quark.emote.facepalm',
        'quark.keybind.patreon_emote.dance',
        'quark.keybind.patreon_emote.tpose',
        'quark.keybind.patreon_emote.dab',
        'quark.keybind.patreon_emote.jet',
        'quark.keybind.patreon_emote.exorcist',
        'quark.keybind.patreon_emote.zombie',
        'quark.keybind.lock_rotation',
        // Observable
        'key.observable.profile',
        // 气动工艺
        'pneumaticcraft.armor.upgrade.run_speed'
    ];

    // 从控制菜单移除。保留原有的翻滚键移除规则。
    let removedKeys = [
        'key.block_factorys_bosses.dodge_roll',
        // Neat
        'neat.keybind.toggle',
        // 神化
        'key.apotheosis.world_tiers_arent_real',
        // GGTU
        'key.resolutionscaler.upscale',
        'key.resolutionscaler.frameGen',
        // Structure Gel
        'info.structure_gel.building_tool.undo',
        'info.structure_gel.building_tool.redo',
        'key.structure_gel.open_building_tool_gui',
        // Iris / Oculus
        'iris.keybind.shaderPackSelection',
        // 立直麻将
        'key.riichi_mahjong_forge.cute_editor',
        // 时装盔甲
        'cos.key.opencosarmorinventory',
        // Placebo
        'placebo.toggleTrails',
        'placebo.toggleWings',
        // Easy Villagers
        'key.easy_villagers.cycle_trades',
        // JEI
        'key.jei.toggleHideIngredientsWhenNotSearching',
        'key.jei.cheatItemStackToInventory',
        'key.jei.cheatItemStack2',
        'key.jei.toggleCheatMode',
        // YSM
        'key.yes_steve_model.debug_animation.desc',
        // LegendRelicLib
        'key.legendreliclib.typemaker',
        'key.legendreliclib.specialkey1',
        'key.legendreliclib.specialkey2',
        'key.legendreliclib.specialkey3',
        'key.legendreliclib.specialkey4',
        'key.legendreliclib.specialkey5',
        // One Enough Item
        'key.oneenoughitem.open_editor',
        // Sketch Render
        'sketch_render.key.debug',
        'sketch_render.key.cull',
        // EntityJS
        'key.mount_jump',
        // XaeroPlus
        'xaeroplus.keybind.world_map_baritone_path_here',
        'xaeroplus.keybind.world_map_baritone_goal_here',
        'xaeroplus.setting.old_biomes_enabled',
        'xaeroplus.keybind.world_map_baritone_elytra_here',
        'xaeroplus.setting.world_tools',
        'xaeroplus.setting.2b2t_highways_enabled',
        // 汇流
        'key.confluence.shoot',
        'key.confluence.aim',
        'key.confluence.inspect',
        'key.confluence.soulcerer.overview',
        'key.confluence.soulcerer.skill_switching',
        'key.confluence.hook',
        'key.confluence.healing',
        'key.confluence.mana',
        // ApricityUI
        'key.apricityui.reload',
        'key.apricityui.dev_tools',
        'key.apricityui.resource_manager',
        // 天境
        'key.aether.open_accessories.desc',
        // Crash Utilities
        'crashutils.openscreen',
        'crashutils.copycontainer',
        'crashutils.slottooltips',
        // FTB Chunks
        'key.ftbchunks.map',
        'key.ftbchunks.toggle_minimap',
        'key.ftbchunks.minimap.zoomIn',
        'key.ftbchunks.minimap.zoomOut',
        'key.ftbchunks.add_waypoint',
        'key.ftbchunks.waypoint_manager',
        // In Control!
        'key.incontrol.debug_mob',
        // Configured
        'key.configured.open_mod_list',
        // McJtyLib
        'key.openManual',
        // Quark
        'quark.keybind.change_hotbar',
        'quark.keybind.narrator_readout',
        'quark.keybind.narrator_full_readout',
        'quark.keybind.variant_selector',
        // SkyGUIs
        'skyguis.key.all_teams_screen',
        // 气动工艺
        'pneumaticcraft.armor.upgrade.ad_astra_giselle_addon.space_fire_proof',
        'pneumaticcraft.armor.upgrade.fall_protection',
        'pneumaticcraft.armor.upgrade.ad_astra_giselle_addon.space_breathing',
        'pneumaticcraft.armor.upgrade.jet_boots.module.hover',
        'pneumaticcraft.armor.upgrade.air_conditioning',
        'pneumaticcraft.armor.upgrade.stomp',
        'pneumaticcraft.armor.upgrade.ad_astra_giselle_addon.acid_rain_proof',
        'pneumaticcraft.armor.upgrade.jet_boots.module.flight_stabilizers',
        'pneumaticcraft.armor.upgrade.block_tracker',
        'pneumaticcraft.armor.upgrade.jump_boost',
        'pneumaticcraft.armor.upgrade.charging',
        'pneumaticcraft.armor.upgrade.coordinate_tracker',
        'pneumaticcraft.armor.upgrade.step_assist',
        'pneumaticcraft.armor.upgrade.entity_tracker',
        'pneumaticcraft.armor.upgrade.block_tracker.module.spawner',
        'pneumaticcraft.armor.upgrade.ender_visor',
        'pneumaticcraft.armor.upgrade.night_vision',
        'pneumaticcraft.armor.upgrade.reach_distance',
        'pneumaticcraft.armor.upgrade.magnet',
        'pneumaticcraft.armor.upgrade.jet_boots',
        'pneumaticcraft.armor.upgrade.block_tracker.module.energy',
        'pneumaticcraft.armor.upgrade.block_tracker.module.fluids',
        'pneumaticcraft.armor.upgrade.block_tracker.module.inventories',
        'pneumaticcraft.armor.upgrade.core_components',
        'pneumaticcraft.armor.upgrade.search',
        'pneumaticcraft.armor.upgrade.elytra',
        'pneumaticcraft.armor.upgrade.ad_astra_giselle_addon.gravity_normalizing',
        'pneumaticcraft.armor.upgrade.block_tracker.module.misc',
        'pneumaticcraft.armor.upgrade.jet_boots.module.smart_hover',
        'pneumaticcraft.armor.upgrade.block_tracker.module.hackables',
        'pneumaticcraft.armor.upgrade.scuba',
        'pneumaticcraft.armor.upgrade.block_tracker.module.end_portal',
        'pneumaticcraft.armor.upgrade.jet_boots.module.builder_mode'
    ];

    // 按原分类合并，在下方单独处理跨分类的操作。只修改菜单分组，不改键码或冲突上下文。
    let categoryGroups = {
        "key.categories.gameplay": 'basic',
        "key.categories.movement": 'basic',
        "key.categories.inventory": 'basic',
        "key.categories.multiplayer": 'basic',
        "key.categories.misc": 'basic',
        "key.categories.creative": 'basic',
        "key.category.slashblade": 'weapon',
        "key.categories.adastra": 'armor',
        "key.categories.cataclysm": 'armor',
        "key.pneumaticcraft.category.main": 'armor',
        "key.aether.category": 'armor',
        "key.pneumaticcraft.category.upgrade_toggles": 'armor',
        "key.categories.rehooked": 'special',
        "key.shrink.category": 'special',
        "key.categories.species": 'special',
        "key.curios.category": 'special',
        "key.category.umapyoi": 'special',
        "CoFH": 'special',
        "key.confluence.gameplay": 'special',
        "key.aether_redux.category": 'special',
        "artifacts.key_category": 'special',
        "key.categories.the_bumblezone": 'special',
        "Draconic Evolution": 'special',
        "key.categories.damagestats": 'info',
        "sdbf_guide.auto.category": 'info',
        "key.categories.sdbf_guide": 'info',
        "key.categories.ponder": 'info',
        "jei.key.category.mouse.hover": 'info',
        "jei.key.category.edit.mode": 'info',
        "jei.key.category.recipe.gui": 'info',
        "jei.key.category.cheat.mode": 'info',
        "jei.key.category.hover.config.button": 'info',
        "jei.key.category.overlays": 'info',
        "jei.key.category.search": 'info',
        "key.categories.datatip": 'info',
        "Item Zoom": 'info',
        "ehp.binding.group": 'info',
        "key.categories.ftbquests": 'info',
        "key.guideme.category": 'info',
        "modmenu.nameTranslation.jade": 'info',
        "key.categories.integratedterminals": 'storage',
        "key.category.sophisticatedcore.main": 'storage',
        "key.category.sophisticatedbackpacks.main": 'storage',
        "tetra.binding.group": 'storage',
        "key.findme.category": 'storage',
        "key.ae2.category": 'storage',
        "quark.gui.keygroup.inv": 'storage',
        "XaeroPlus": 'map',
        "Xaero's Minimap": 'map',
        "Xaero's World Map": 'map',
        "key.categories.ftbteams": 'map',
        "key.categories.ftbchunks": 'map',
        "category.exposure": 'view',
        "Shoulder Surfing": 'view',
        "Chloride": 'view',
        "key.category.yes_steve_model": 'view',
        "quark.gui.keygroup.emote": 'view',
        "key.modernfix": 'debug',
        "iris.keybinds": 'debug',
        "jei.key.category.dev.tools": 'debug',
        "key.categories.powerful_dummy": 'debug',
        "framedblocks.key.categories.framedblocks": 'debug',
        "category.observable.keybinds": 'debug',
        "key.categories.apotheosis": 'other',
        "Botania": 'other',
        "key.categories.traderefresh": 'other',
        "keybinding.enderio.category": 'other',
        "category.easy_villagers": 'other',
        "key.categories.integrateddynamics": 'other',
        "Modern UI": 'other',
        "key.categories.bosses_rise_intro_skipper": 'other',
        "key.categories.apricityui": 'other',
        "key.categories.ftbultimine": 'other',
        "quark.gui.keygroup.misc": 'other'
    };
    let actionGroups = {
        "key.slashblade_sendims.estus_flask": 'special',
        "quark.keybind.autorun": 'basic',
        "key.confluence.activate_set_bonus": 'armor',
        "key.draconicevolution.toggle_flight": 'armor',
        "key.cataclysm.ability": 'special',
        "key.aether.invisibility_toggle.desc": 'special',
        "key.deep_aether.slider_eye_ability": 'special',
        "key.advancements": 'info',
        "key.umapyoi.configure": 'info',
        "iris.keybind.toggleShaders": 'view',
        "key.modernui.zoom": 'view',
        "quark.keybind.camera_mode": 'view',
        "sketch_render.key.config": 'debug',
        "key.ad_astra.open_radio": 'other',
        "key.draconicevolution.place_item": 'other'
    };

    let lateKeyPass = null;
    KeyBindEvents.modify(event => {
        let none = Java.loadClass('net.minecraftforge.client.settings.KeyModifier').NONE;
        let clearKey = mapping => {
            event.modifyKey(mapping, -1);
            event.modifyModifier(mapping, none);
            event.remove(mapping);
        };

        let unbindDefault = mapping => {
            event.modifyKey(mapping, -1);
            if (mapping.getDefaultKeyModifier() == none) return;
            // KeyBindJS 同时修改默认和当前修饰键，保留玩家设置的组合键。
            let modifier = mapping.getKeyModifier();
            event.modifyModifier(mapping, none);
            if (!mapping.isUnbound()) mapping.setKeyModifierAndCode(modifier, mapping.getKey());
        };
        optionalKeys.forEach(id => {
            let mapping = KeyBindUtil.findKeyMappingInAllKeyMapping(id);
            if (mapping) unbindDefault(mapping);
        });
        removedKeys.forEach(id => {
            let mapping = KeyBindUtil.findKeyMappingInAllKeyMapping(id);
            if (mapping) clearKey(mapping);
        });

        // 气动装甲等模组在 KeyBindJS 完成后追加按键。首次打开界面时一次性补处理并分组。
        lateKeyPass = () => {
            let options = Java.loadClass('net.minecraft.client.Minecraft').getInstance().options;
            let visible = [];
            for (let mapping of options.keyMappings) {
                let id = String(mapping.getName());
                if (removedKeys.includes(id)) {
                    clearKey(mapping);
                    continue;
                }
                if (optionalKeys.includes(id)) unbindDefault(mapping);
                // 材料档案只在物品界面内响应 H，原素瓶只在游戏内响应。
                if (id === 'key.tetra_insight.material_dossier') {
                    mapping.setKeyConflictContext(Java.loadClass('net.minecraftforge.client.settings.KeyConflictContext').GUI);
                }
                let group = actionGroups[id] || categoryGroups[String(mapping.getCategory())] || 'other';
                event.modifyCategory(mapping, 'key.categories.sdbf.' + group);
                visible.push(mapping);
            }
            if (visible.length !== options.keyMappings.length) options.keyMappings = visible;
        };
    });

    ForgeEvents.onEvent('net.minecraftforge.client.event.ScreenEvent$Opening', () => {
        if (!lateKeyPass) return;
        let apply = lateKeyPass;
        lateKeyPass = null;
        apply();
    });
}
