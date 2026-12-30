// 每座巨构依次注册外区物资、精英材料和核心材料。不加入通用原料标签。
StartupEvents.registry('item', event => {
    let material = (id, rarity) => {
        let key = 'tooltip.kubejs.mega.' + id;
        event.create(id)
            .rarity(rarity)
            .maxStackSize(64)
            .tooltip(Text.translatable(key + '.source').gray())
            .tooltip(Text.translatable(key + '.use').aqua());
    };

    material('hoist_spring', 'common');
    material('sounding_quartz', 'uncommon');
    material('echo_resonator', 'rare');

    material('cabin_panel', 'common');
    material('gimbal', 'uncommon');
    material('avionics', 'rare');

    material('menril_carbon', 'common');
    material('tidal_cell', 'uncommon');
    material('tidal_abacus', 'rare');

    material('lead_filter', 'common');
    material('decay_couple', 'uncommon');
    material('isotope_capsule', 'rare');

    material('gilded_wax', 'common');
    material('wing_reed', 'uncommon');
    material('crown_metal', 'rare');

    material('radiator_fin', 'common');
    material('pressure_accumulator', 'uncommon');
    material('twin_ring_core', 'rare');

    material('keel_plate', 'common');
    material('cryo_vane', 'uncommon');
    material('stillwater_core', 'rare');
});
