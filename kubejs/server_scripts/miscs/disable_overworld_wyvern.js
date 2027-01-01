// Confluence's SpaceSpawner checks SpawnPlacements with SPAWNER, even for natural sky spawns.
{
    let placement = Java.loadClass('net.minecraftforge.event.entity.living.MobSpawnEvent$SpawnPlacementCheck');
    let result = Java.loadClass('net.minecraftforge.eventbus.api.Event$Result');
    let priority = Java.loadClass('net.minecraftforge.eventbus.api.EventPriority');
    let spawnType = Java.loadClass('net.minecraft.world.entity.MobSpawnType');
    let wyvern = Java.loadClass('org.confluence.mod.common.init.entity.MonsterEntities').WYVERN.get();

    NativeEvents.onEvent(priority.LOWEST, false, placement, event => {
        if (event.getEntityType() != wyvern) return;
        let reason = event.getSpawnType();
        if (reason != spawnType.NATURAL && reason != spawnType.SPAWNER) return;
        if (String(event.getLevel().getLevel().dimension().location()) != 'minecraft:overworld') return;
        event.setResult(result.DENY);
    });
}
