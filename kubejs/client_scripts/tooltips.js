let GEM_TICKET_DIM_PATH = "sdbf.gt.dim";
let LIMIT_DIMENSTION_KEY = "sdbf.use_in";
let STAR_CHART_GALACTIC_ADDRESS_KEY = 'sdbf.sgjourney.galactic_address';
let STAR_CHART_EXTRAGALACTIC_ADDRESS_KEY = 'sdbf.sgjourney.extragalactic_address';

let STAR_CHART_DIMENSION_KEYS = {
    'ad_astra:moon': 'dimension.ad_astra.moon',
    'ad_astra:mars': 'dimension.ad_astra.mars',
    'ad_astra:venus': 'dimension.ad_astra.venus',
    'ad_astra:mercury': 'dimension.ad_astra.mercury',
    'sdbf:asteroid_belt': 'dimension.sdbf.asteroid_belt',
    'sdbf:inside_the_end': 'dimension.sdbf.inside_the_end',
    'slashblade_sendims:saturn_ring': 'dimension.slashblade_sendims.saturn_ring',
    'ad_astra:glacio': 'dimension.ad_astra.glacio',
    'titan_moon:titan': 'dimension.kubejs.titan'
};

let getStarChartDimensionName = (dimension) => {
    let translationKey = STAR_CHART_DIMENSION_KEYS[dimension];
    return translationKey ? Text.translatable(translationKey) : Text.of(dimension);
};


ItemEvents.tooltip(event => {

    event.add('minecraft:arrow', Text.translatable('info.kubejs.material.arrow.1').color(Color.LIME_DYE));
    event.add('minecraft:book', Text.translatable('info.kubejs.material.book.1').color(Color.LIME_DYE));
    event.add('umapyoi:speed_low_item', Text.translatable('info.kubejs.material.lowbook').color(Color.LIME_DYE));
    event.add('umapyoi:speed_mid_item', Text.translatable('info.kubejs.material.midbook').color(Color.LIME_DYE));
    event.add('umapyoi:speed_high_item', Text.translatable('info.kubejs.material.highbook').color(Color.LIME_DYE));

    event.add('slashblade_sendims:blessing_petals', Text.translatable('info.kubejs.blessing_petals'))
    event.add('slashblade_sendims:principle_of_sword_arts', Text.translatable('info.kubejs.principle_of_sword_arts'))


    event.add('slashblade_sendims:the_nectar_quest', Text.translatable('info.kubejs.the_nectar_quest'))
    event.add('slashblade_sendims:the_nectar_quest', Text.translatable('info.kubejs.the_nectar_quest_2'))

    event.add('#slashblade:can_copy_sa', Text.translatable('info.kubejs.slashblade.can_copy_sa').color(Color.AQUA));
    event.add('#slashblade:can_copy_se', Text.translatable('info.kubejs.slashblade.can_copy_se').color(Color.AQUA));

    event.addAdvanced('#slashblade:proudsouls', (item, advanced, text) => {
        // 精炼与附魔能力共用这个值，读取实际值以兼容特供补丁和配置。
        let materialLevel = item.getEnchantmentValue();
        if (materialLevel < 0) {
            return;
        }

        let refineLimit = Math.max(5, materialLevel);
        let limitText = refineLimit === 2147483647
            ? Text.translatable('info.kubejs.slashblade.refine_unlimited')
            : Text.of(String(refineLimit));
        text.add(Text.translatable('info.kubejs.slashblade.refine_material_cap', limitText).color(Color.AQUA));
    });

    event.add("powerful_dummy:dummy_stand", Text.translatable('info.kubejs.dummy_stand').color(Color.AQUA))
    event.add('deeprealm_4th:forging_pad', Text.translatable('info.kubejs.forging_pad').color(Color.AQUA));

    event.add('kubejs:anchor_shard', Text.translatable('info.kubejs.anchor_shard').color(Color.AQUA));
    event.add('kubejs:chaotic_truth', Text.translatable('info.kubejs.chaotic_truth').color(Color.AQUA));
    event.add('kubejs:apoth_boss_remover', Text.translatable('info.kubejs.apoth_boss_remover').color(Color.AQUA));
    event.add('kubejs:apoth_boss_remover', Text.translatable('info.kubejs.apoth_boss_remover.consume').color(Color.GRAY));
    event.add('kubejs:difficulty_selector', Text.translatable('info.kubejs.difficulty_selector').color(Color.AQUA));
    event.add('kubejs:difficulty_locker', Text.translatable('info.kubejs.difficulty_locker').color(Color.RED));

    // 混沌传送杖：[物品, 传送格数, 混沌秒数]，与模组各档参数一致；反噬比例读模组配置
    let chaosBacklash = Math.round(Java.loadClass('com.tonywww.rodofdiscord.config.RodOfDiscordConfig').chaosDamageFraction() * 100);
    [
        ['chaos_rod_10', '12', '4'],
        ['chaos_rod_25', '25', '6'],
        ['chaos_rod_50', '50', '8'],
        ['chaos_rod_100', '100', '15'],
        ['chaos_rod_250', '250', '30'],
        ['chaos_rod_500', '500', '60'],
        ['chaos_rod_1500', '1500', '120']
    ].forEach(rod => event.add(`rodofdiscord:${rod[0]}`, [
        Text.translatable('info.kubejs.chaos_rod.range', rod[1]).color(Color.AQUA),
        Text.translatable('info.kubejs.chaos_rod.safety').color(Color.AQUA),
        Text.translatable('info.kubejs.chaos_rod.chaos', rod[2], `${chaosBacklash}`).color(Color.AQUA)
    ]));

    event.add('tofucraft:blocktofugrilled', Text.translatable('info.kubejs.blocktofugrilled').color(Color.AQUA));
    event.add('ad_astra:moon_stone', Text.translatable('info.kubejs.moon_stone').color(Color.AQUA));
    event.add('ad_astra:moon_cobblestone', Text.translatable('info.kubejs.moon_cobblestone').color(Color.AQUA));
    event.add('ad_astra:etrium_panel', Text.translatable('info.kubejs.etrium_panel').color(Color.AQUA));
    event.add('ad_astra_giselle_addon:oxygen_can', Text.translatable('info.kubejs.oxygen_can_hot_planets').color(Color.RED));
    event.add('thermal:steel_ingot', Text.translatable('info.kubejs.steel_ingot').color(Color.AQUA));
    event.add('kubejs:high_carbon_iron_dust', Text.translatable('info.kubejs.high_carbon_iron_dust').color(Color.AQUA));
    event.add([
        'dustandash:hand_vacuum',
        'dustandash:iron_vacuum'
    ], Text.translatable('info.kubejs.vacuum_resource_source').color(Color.RED));
    event.add('confluence:king_slime_spawn_egg', Text.translatable('info.kubejs.king_slime_spawn_egg').color(Color.AQUA));

    event.add('slashblade_sendims:deeprealm_certificate', Text.translatable('info.kubejs.deeprealm_certificate'));

    event.add([
        'energyblade:forge_energy_blade',
        // 'slashbladetetra:hf'
    ], Text.translatable('info.kubejs.forge_energy_blade').color(Color.AQUA));

    event.add([
        'nuclearcraft:wasteland_earth',
        'nuclearcraft:neutronium_ingot'
    ], Text.translatable('info.kubejs.nc_natural_materials').color(Color.AQUA));

    event.add('nuclearcraft:analyzer', Text.translatable('info.kubejs.banned').color(Color.RED));

    event.add([
        'nuclearcraft:light',
        'nuclearcraft:medium',
        'nuclearcraft:heavy',
        'nuclearcraft:dps'
    ], Text.translatable('info.kubejs.nuclearcraft.apply_rad_prot').color(Color.AQUA));

    event.add([
        'ad_astra:space_helmet',
        'ad_astra:space_suit',
        'ad_astra:space_pants',
        'ad_astra:space_boots',
        'ad_astra:netherite_space_helmet',
        'ad_astra:netherite_space_suit',
        'ad_astra:netherite_space_pants',
        'ad_astra:netherite_space_boots',
        'ad_astra:jet_suit_helmet',
        'ad_astra:jet_suit',
        'ad_astra:jet_suit_pants',
        'ad_astra:jet_suit_boots'
    ], Text.translatable('info.kubejs.ad_astra_space_suit_warning').color(Color.RED));

    event.add([
        'draconicevolution:draconic_sword',
        'draconicevolution:draconic_staff',
        'draconicevolution:draconic_bow',
        'draconicevolution:chaotic_sword',
        'draconicevolution:chaotic_staff',
        'draconicevolution:chaotic_bow',
        'draconicevolution:wyvern_sword',
        'draconicevolution:wyvern_bow'
    ], Text.translatable('info.kubejs.draconic_weapon_warning').color(Color.RED));

    event.add('#kubejs:yakuman_certificates',
        Text.translatable('info.kubejs.yakuman_certificate.obtain').color(Color.GRAY));
    event.add('#kubejs:yakuman_certificates',
        Text.translatable('info.kubejs.yakuman_certificate.material').color(Color.AQUA));

    event.add('kubejs:yakuman_forging_soul',
        Text.translatable('info.kubejs.yakuman_forging_soul').color(Color.AQUA));

    event.addAdvanced('slashblade:proudsoul_sphere', (item, advanced, text) => {
        if (!item.nbt || !item.nbt.contains('item_list', 9)) {
            return;
        }

        text.add(Text.translatable('info.kubejs.proudsoul_sphere.select_sa').color(Color.AQUA));

        let itemList = item.nbt.getList('item_list', 8);
        let slashArtsRegistry = $SlashArtsRegistry.REGISTRY.get();
        for (let i = 0; i < itemList.size(); i++) {
            let saKey = $ResourceLocation.tryParse(itemList.getString(i));
            if (!saKey || !slashArtsRegistry.containsKey(saKey)) {
                continue;
            }

            let slashArt = slashArtsRegistry.getValue(saKey);
            if (slashArt) {
                text.add(Text.of('- ')
                    .append(Text.translatable('slashblade.tooltip.slash_art', slashArt.getDescription()))
                    .color(Color.GRAY));
            }
        }
    })

    event.addAdvanced([
        'slashblade:slashblade',
        'energyblade:forge_energy_blade',
        'slashbladetetra:slashblade',
        'slashbladetetra:hf'
    ], (item, advanced, text) => {
        if (item.nbt && item.nbt.bladeState && item.nbt.bladeState.translationKey) {
            text.add(Text.of(String(item.nbt.bladeState.translationKey).substring(5).replace(".", ":")).color(Color.LIME_DYE));
        }
    })

    event.addAdvanced('kubejs:gem_ticket', (item, advanced, text) => {
        text.add(Text.translatable('info.kubejs.gem_ticket').color(Color.AQUA));
        if (item.nbt && item.nbt.getString(GEM_TICKET_DIM_PATH)) {
            text.add(Text.of(item.nbt.getString(GEM_TICKET_DIM_PATH)).color(Color.WHITE));

        }
    })

    event.addAdvanced('kubejs:star_chart_fragment', (item, advanced, text) => {
        text.add(Text.translatable('info.kubejs.star_chart_fragment.collect').color(Color.GRAY));

        let dimension = item.nbt && item.nbt.getString('dimension');
        if (dimension) {
            text.add(Text.translatable('info.kubejs.star_chart_fragment.dimension',
                getStarChartDimensionName(dimension)).color(Color.AQUA));
        } else {
            text.add(Text.translatable('info.kubejs.star_chart.unbound').color(Color.RED));
        }
    })

    event.addAdvanced('kubejs:star_chart', (item, advanced, text) => {
        let dimension = item.nbt && item.nbt.getString('dimension');
        if (!dimension) {
            text.add(Text.translatable('info.kubejs.star_chart.unbound').color(Color.RED));
            return;
        }

        text.add(Text.translatable(
            'info.kubejs.star_chart.target',
            getStarChartDimensionName(dimension)
        ).color(Color.AQUA));

        let galacticAddress = item.nbt.getString(STAR_CHART_GALACTIC_ADDRESS_KEY);
        let extragalacticAddress = item.nbt.getString(STAR_CHART_EXTRAGALACTIC_ADDRESS_KEY);

        if (galacticAddress) {
            text.add(Text.translatable('info.kubejs.star_chart.galactic_address', galacticAddress).color(Color.GRAY));
        }
        if (extragalacticAddress) {
            text.add(Text.translatable('info.kubejs.star_chart.extragalactic_address', extragalacticAddress).darkPurple());
        }
        if (!galacticAddress && !extragalacticAddress) {
            text.add(Text.translatable('info.kubejs.star_chart.sync_hint').color(Color.YELLOW));
        }
    })

    event.addAdvanced('midnight:rift_placer', (item, advanced, text) => {
        text.add(Text.translatable('info.kubejs.rift_placer.obtain').color(Color.GRAY));

        if (!item.nbt || !item.nbt.getBoolean("sdbf.midnight")) {
            text.add(Text.translatable('info.kubejs.item_unactivated').color(Color.RED));

        } else {
            text.add(Text.translatable('info.kubejs.rift_placer_activated').color(Color.AQUA));
        }
    })

    event.addAdvanced(Ingredient.all, (item, advanced, text) => {
        if (item.nbt && item.nbt.getString(LIMIT_DIMENSTION_KEY)) {
            text.add(Text.translatable("info.kubejs.dimension_limit").append(
                Text.of(item.nbt.getString(LIMIT_DIMENSTION_KEY))
            ).color(Color.WHITE));

        }

        let astralGem = global.sdbfAstral && item.nbt && (
            item.id === global.sdbfAstral.fillerId || item.id === global.sdbfAstral.badgeId ||
            item.nbt.contains(global.sdbfAstral.gemKey, 10)
        );
        if (event.alt && item.nbt && !astralGem) {
            text.add(Text.of('NBT: ').append(Text.prettyPrintNbt(item.nbt)));
        }
    })

    event.addAdvanced('#forge:gems', (item, advanced, text) => {
        let gemInfo = getGemInfo(item);
        if (gemInfo) {
            buildGemTooltip(gemInfo).forEach(line => text.add(line));
        }
    })

    event.add('sdbf:fantasy_bubble', Text.translatable('info.kubejs.fantasy_bubble').color(Color.GRAY));
    event.add('sdbf:chaos_anchor', Text.translatable('info.kubejs.chaos_anchor').color(Color.GRAY));
    event.add('sdbf:dream_cat', Text.translatable('info.kubejs.dream_cat').color(Color.GRAY));
    event.add('sdbf:dream_cat', Text.translatable('info.kubejs.dream_cat_2').color(Color.GRAY));
    event.add('sdbf:stationary_matter', Text.translatable('info.kubejs.stationary_matter').color(Color.GRAY));
    event.add('sdbf:flammable_ingot', Text.translatable('info.kubejs.flammable_ingot').color(Color.GRAY));
    event.add('sdbf:azure_crimson_gem', Text.translatable('info.kubejs.azure_crimson_gem').color(Color.GRAY));
    event.add('sdbf:frenzied_star_core', Text.translatable('info.kubejs.frenzied_star_core').color(Color.GRAY));
    event.add('sdbf:frenzied_star_core', Text.translatable('info.kubejs.frenzied_star_core_2').color(Color.GRAY));
    event.add('sdbf:frenzied_star_core', Text.translatable('info.kubejs.frenzied_star_core_3').color(Color.GRAY));
    event.add('sdbf:frenzied_star_core', Text.translatable('info.kubejs.frenzied_star_core_4').color(Color.GRAY));
    event.add('sdbf:frenzied_star_core', Text.translatable('info.kubejs.frenzied_star_core_5').color(Color.GRAY));
    event.add('sdbf:uma_gem', Text.translatable('info.kubejs.uma_gem').color(Color.GRAY));
    event.add('sdbf:aether_tear', Text.translatable('info.kubejs.aether_tear').color(Color.GRAY));
    event.add('sdbf:endless_chronicle', Text.translatable('info.kubejs.endless_chronicle').color(Color.GRAY));

})
