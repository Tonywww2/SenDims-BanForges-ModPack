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

    // Item inputs declared in server_scripts/tetra/special_material.js.
    [
        'sdbf:fantasy_bubble',
        'sdbf:chaos_anchor',
        'sdbf:dream_cat',
        'sdbf:stationary_matter',
        'sdbf:flammable_ingot',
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
