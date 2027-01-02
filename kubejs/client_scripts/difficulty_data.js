// priority: 100

let localizeDifficultyText = (key, fallback, placeholders) => {
    let component;
    if (placeholders && placeholders.length == 2) component = Text.translatable(key, placeholders[0], placeholders[1]);
    else if (placeholders && placeholders.length == 1) component = Text.translatable(key, placeholders[0]);
    else component = Text.translatable(key);
    let translated = String(component.getString());
    return translated == key ? fallback : translated;
};

let localizeDifficultyConfig = configText => {
    let data = JSON.parse(String(configText));
    data.axes.forEach(axis => {
        let nameKey = `kubejs.difficulty.n_${axis.level}`;
        axis.label = localizeDifficultyText(nameKey, `N${axis.level > 0 ? '+' : ''}${axis.level}`);
        axis.description = localizeDifficultyText(`${nameKey}.desc`, String(axis.description || ''));
    });
    data.confirmationI18n = {};
    let placeholders = { title: ['{level}'], progress: ['{step}', '{total}'], input_hint: ['{word}'] };
    ['title', 'progress', 'continue', 'submit', 'cancel', 'input_hint', 'combat', 'duration', 'high', 'extreme', 'selection_changed'].forEach(id => {
        let key = `kubejs.difficulty.confirm.${id}`;
        data.confirmationI18n[id] = localizeDifficultyText(key, key, placeholders[id]);
    });
    return JSON.stringify(data);
};

let $SdbfDifficultyScreen = Java.loadClass('com.tonywww.slashblade_sendims.client.difficulty.DifficultyScreen');
let $SdbfDangerZones = Java.loadClass('com.tonywww.slashblade_sendims.client.difficulty.DangerZones');
NetworkEvents.dataReceived('sdbf_difficulty_warning', event => $SdbfDangerZones.receive(event.getData()));
NetworkEvents.dataReceived('sdbf_difficulty_duel', event => {
    if (event.player) event.player.persistentData.putBoolean('sdbf.client.ground_duel', event.getData().getBoolean('active'));
});
NetworkEvents.dataReceived('sdbf_difficulty_data', event => {
    let data = event.getData();
    $SdbfDifficultyScreen.open(localizeDifficultyConfig(data.getString('json')), data.getInt('level'),
        data.getBoolean('locked'), String(data.getString('active')));
});
