// 1.2.15 的刀保存 sword 路径，其中六把还存在更早的 zenith 路径。资源重载时统一解析到当前材质。
ClientEvents.highPriorityAssets(event => {
    let assets = Java.loadClass('com.tonywww.slashblade_sendims.client.confluence.ConfluenceClientAssets');
    let aliases = {
        bee_keeper: '',
        blade_of_grass: '',
        blood_butcherer_standalone: 'blood_butcherer',
        breaker_blade: '',
        excalibur: 'excalibur',
        green_phaseblade_item: '',
        green_phasesaber_item: '',
        lights_bane_standalone: 'lights_bane',
        muramasa: '',
        nights_edge: '',
        starfury: '',
        terra_blade: 'true_terra_blade',
        true_excalibur: 'true_excalibur',
        true_nights_edge: 'true_nights_edge',
        volcano: ''
    };
    Object.keys(aliases).forEach(current => assets.blade(event.generator, aliases[current], current));
});
