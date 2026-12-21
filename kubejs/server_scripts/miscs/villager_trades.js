MoreJSEvents.villagerTrades(event => {
    let profession = "nuclearcraft:nuclear_scientist";
    let levels = [1, 5];

    event.removeVanillaTrades([profession], levels);
    event.removeModdedTrades([profession], levels);
});