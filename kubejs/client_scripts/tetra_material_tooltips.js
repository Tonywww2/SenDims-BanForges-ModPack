let tetraMaterialStageTooltips = [1, 2, 3, 4, 5].map(stage => ({
    tag: `sdbf:tetra_material/stage_${stage}`,
    line: `info.kubejs.tetra_material.stage_${stage}`
}));

ItemEvents.tooltip(event => {
    // Read the current item tags when hovering, after the server has synced them.
    event.addAdvancedToAll((item, advanced, text) => {
        tetraMaterialStageTooltips.forEach(stage => {
            if (item.hasTag(stage.tag)) {
                text.add(Text.translatable(stage.line).color(Color.AQUA));
            }
        });
    });
});
