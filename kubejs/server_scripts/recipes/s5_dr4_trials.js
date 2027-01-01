ServerEvents.recipes(event => {
    let pearl = branch => Item.of('gateways:gate_pearl', `{gateway:"gateways:sdbf_dr4_${branch}_trial"}`);
    let keys = {
        arid: 'cataclysm:ancient_metal_ingot',
        infernal: 'thermal:basalz_rod',
        woodland: 'twilightforest:knightmetal_ingot',
        oceanic: 'minecraft:heart_of_the_sea'
    };
    Object.keys(keys).forEach(branch => {
        event.shaped(pearl(branch), ['ABA', 'CDC', 'ABA'], {
            A: 'deeprealm_4th:star_slurry_blank', B: 'deeprealm_4th:astral_lens',
            C: keys[branch], D: 'slashblade:proudsoul_crystal'
        }).id(`sdbf:sdbf_dr4_${branch}_trial_s5`);
    });
    let seals = ['arid', 'infernal', 'woodland', 'oceanic'].map(id => `slashblade_sendims:${id}_star_seal`);
    event.shaped(pearl('convergence'), ['ABA', 'CDE', 'AFA'], {
        A: 'deeprealm_4th:stabilized_star_slurry', D: 'slashblade:proudsoul_trapezohedron',
        B: seals[0], C: seals[1], E: seals[2], F: seals[3]
    }).keepIngredient(seals[0]).keepIngredient(seals[1]).keepIngredient(seals[2]).keepIngredient(seals[3]).id('sdbf:sdbf_dr4_convergence_trial_s5');
});
