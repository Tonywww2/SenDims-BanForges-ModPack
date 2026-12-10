let $PersonalAchievementView = Java.loadClass('com.tonywww.slashblade_sendims.client.achievement.PersonalAchievementView');

NetworkEvents.dataReceived('sdbf_achievements', event => {
    let data = event.data;
    data.getAllKeys().forEach(id => {
        let row = data.getCompound(id);
        let key = String(row.getString('detailKey'));
        if (!key) return;

        let detail = Text.translatable(key).getString();
        if (String(detail) !== key) row.putString('detail', detail);
    });
    $PersonalAchievementView.update(data);
});
