let tetraMaterialStageTooltips = [1, 2, 3, 4, 5].map(stage => ({
    tag: `sdbf:tetra_material/stage_${stage}`,
    line: `info.kubejs.tetra_material.stage_${stage}`
}));

ItemEvents.tooltip(event => {
    [
        '#forge:obsidian',
        'integrateddynamics:crystalized_chorus_chunk',
        'enderio:end_steel_ingot',
        'kubejs:anchor_shard',
        'sdbf:chaos_anchor',
    ].forEach(item => event.add(item, Text.translatable('info.kubejs.tetra_material.enderference').lightPurple()));
    event.add('sdbf:azure_crimson_gem', Text.translatable('info.kubejs.tetra_material.loan').lightPurple());
    event.add('sdbf:uma_gem', Text.translatable('info.kubejs.tetra_material.uma_power').lightPurple());
    event.add('sdbf:endless_chronicle', Text.translatable('info.kubejs.tetra_material.knowledge').lightPurple());

    // Item inputs declared in server_scripts/tetra/special_material.js.
    [
        'sdbf:fantasy_bubble',
        'sdbf:chaos_anchor',
        'sdbf:dream_cat',
        'sdbf:stationary_matter',
        'sdbf:flammable_ingot',
        'sdbf:azure_crimson_gem',
        'sdbf:frenzied_star_core',
        'sdbf:uma_gem',
        'sdbf:aether_tear',
        'sdbf:endless_chronicle',
    ].forEach(item => event.add(item, Text.translatable('info.kubejs.tetra_material.easter_egg')));
    // Read the current item tags when hovering, after the server has synced them.
    event.addAdvancedToAll((item, advanced, text) => {
        tetraMaterialStageTooltips.forEach(stage => {
            if (item.hasTag(stage.tag)) {
                text.add(Text.translatable(stage.line).color(Color.AQUA));
            }
        });
    });
});
