// NuclearCraft renders names for block tags as English before building the tooltip.
ItemEvents.tooltip(event => {
    const names = {
        moderator: '减速器',
        'fission reactor casing': '裂变反应堆外壳',
        electromagnet: '电磁铁',
        amplifier: '放大器'
    };
    const englishTag = /\b(fission reactor casing|moderator|electromagnet|amplifier)s?\b/gi;
    event.addAdvancedToAll((item, advanced, text) => {
        if (!/^nuclearcraft:[a-z0-9_]+_(?:cooler|heat_sink)$/.test(String(item.id))) return;
        for (let i = 0; i < text.size(); i++) {
            let line = text.get(i);
            let original = String(line.getString());
            // The Chinese placement template is unique to this line and leaves other locales alone.
            if (!original.startsWith('放置条件：')) continue;
            let localized = original.replace(englishTag, (_, token) => names[token.toLowerCase()]);
            if (localized !== original) {
                text.set(i, Text.of(localized).setStyle(line.getStyle()));
            }
        }
    });
});
