JEIEvents.hideItems(event => {
    global.soulCrossVariants().forEach(variant => event.hide(variant));
    event.hide('kubejs:linear_quest_book');
    global.confluenceRemovedItems.forEach(id => event.hide(id));
    ['warrior_medal', 'wayfarer_medal', 'warden_medal'].forEach(id => event.hide('deeprealm_4th:' + id));
    event.hide("easy_villagers:farmer");
    event.hide("easy_villagers:iron_farm");
    event.hide('nuclearcraft:analyzer');
    event.hide('ad_astra:etrionic_capacitor');
    event.hide('dustandash:indestructible');
    event.hide('dustandash:rock_solid');
    event.hide('sgjourney:nether_naquadah_ore');

    // event.hide("apotheosis:hellshelf");
    // event.hide("apotheosis:infused_hellshelf");
    // event.hide("apotheosis:blazing_hellshelf");
    // event.hide("apotheosis:glowing_hellshelf");
    // event.hide("apotheosis:seashelf");
    // event.hide("apotheosis:infused_seashelf");
    // event.hide("apotheosis:crystal_seashelf");
    // event.hide("apotheosis:heart_seashelf");
    // event.hide("apotheosis:dormant_deepshelf");
    // event.hide("apotheosis:deepshelf");
    // event.hide("apotheosis:echoing_deepshelf");
    // event.hide("apotheosis:soul_touched_deepshelf");
    // event.hide("apotheosis:echoing_sculkshelf");
    // event.hide("apotheosis:soul_touched_sculkshelf");
    // event.hide("apotheosis:endshelf");
    // event.hide("apotheosis:pearl_endshelf");
    // event.hide("apotheosis:draconic_endshelf");
    // event.hide("apotheosis:beeshelf");
    // event.hide("apotheosis:melonshelf");
    // event.hide("apotheosis:stoneshelf");
    // event.hide("apotheosis:rectifier");
    // event.hide("apotheosis:rectifier_t2");
    // event.hide("apotheosis:rectifier_t3");
    // event.hide("apotheosis:sightshelf");
    // event.hide("apotheosis:sightshelf_t2");
    // event.hide("apotheosis:filtering_shelf");
    // event.hide("apotheosis:treasure_shelf");

    event.hide('artifacts:vampiric_glove');
    event.hide('terra_curio:brain_of_confusion');
    
    event.hide('sophisticatedbackpacks:feeding_upgrade');
    event.hide('sophisticatedbackpacks:advanced_feeding_upgrade');
    event.hide('sophisticatedbackpacks:pump_upgrade');
    event.hide('sophisticatedbackpacks:advanced_pump_upgrade');
    event.hide('sophisticatedbackpacks:xp_pump_upgrade');
    event.hide('sophisticatedbackpacks:alchemy_upgrade');
    event.hide('sophisticatedbackpacks:advanced_alchemy_upgrade');
    event.hide('sophisticatedbackpacks:survival_infinity_upgrade');
    event.hide('sophisticatedbackpacks:infinity_upgrade');
    event.hide('sophisticatedbackpacks:stack_upgrade_omega_tier');
    event.hide('sophisticatedbackpacks:stack_upgrade_tier_4');

    event.hide('cataclysm:blazing_grips');
    event.hide('biomemakeover:altar');
})

JEIEvents.removeCategories(event => {
    // console.log(event.categoryIds) //log a list of all category ids to logs/kubejs/client.txt
    event.remove('tofucraft:harden')
})
