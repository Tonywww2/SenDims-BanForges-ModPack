// 基岩破坏者：在月球或暮色森林对基岩连敲三下，凿穿后坠入下界。
// 每敲一下物品进入短暂冷却（原版冷却，期间 KubeJS 不会触发右键事件）；两下间隔超过 3 秒裂纹消退、重新计数。
let bbAllowDims = Utils.newMap();
bbAllowDims.put("ad_astra:moon", "minecraft:the_nether");
bbAllowDims.put("twilightforest:twilight_forest", "minecraft:the_nether");
// bbAllowDims.add("minecraft:the_nether", "ad_astra:moon");

let moonToNetherKey = "sbdf.moon_to_nether";
let BB_HIT_COOLDOWN = 8;
let BB_RESET_TICKS = 60;
let $BedrockBreach = Java.loadClass('com.tonywww.slashblade_sendims.ritual.BedrockBreach');
let bbBreach = new $BedrockBreach(BB_RESET_TICKS);

let bbTravel = (player, fromDim) => {
    let targetDim = bbAllowDims.get(fromDim);
    let level = player.level;
    if (global.immptEnabled) {
        if (!level.getData().getOrDefault(moonToNetherKey, false)) {
            level.getData().put(moonToNetherKey, true);
            level.runCommandSilent("portal global connect_floor ad_astra:moon minecraft:the_nether");
            level.runCommandSilent("portal global connect_ceil minecraft:the_nether ad_astra:moon");
        }
        return;
    }
    let targetLevel = player.server.getLevel(targetDim);
    if (!bbBreach.travel(player, targetLevel)) return;
    let x = player.x, y = player.y, z = player.z;
    // 抵达下界：绯红孢子与灰烬卷起，平台四角冒出黑曜石碎屑
    let theme = RitualFx.theme('bedrock');
    player.server.scheduleInTicks(1, callback => {
        // 着色器层：黑曜石平台（y - 3）上落下抵达符印，坠落者本人从橙红闪光中淡出
        RitualFx.visual.arrival(targetLevel, x, y - 2, z, 'breach', theme, player);
        RitualFx.particle(targetLevel, 'minecraft:crimson_spore', x, y, z, 2, 1.5, 2, 0.02, 60, null);
        RitualFx.particle(targetLevel, 'minecraft:ash', x, y, z, 2, 1.5, 2, 0.02, 40, null);
        RitualFx.particle(targetLevel, 'minecraft:block minecraft:obsidian', x, y - 2.9, z, 1.6, 0.05, 1.6, 0.05, 30, null);
        RitualFx.particle(targetLevel, RitualFx.dust(theme), x, y - 1.5, z, 1.5, 0.5, 1.5, 0, 20, null);
        RitualFx.sound(targetLevel, 'minecraft:ambient.nether_wastes.mood', x, y, z, 1, 1, null);
        RitualFx.sound(targetLevel, 'minecraft:block.respawn_anchor.set_spawn', x, y - 2, z, 0.6, 0.7, null);
    });
};

let bbHit = (level, pos, player, count) => {
    let cx = pos.x + 0.5, cy = pos.y + 1.0, cz = pos.z + 0.5;
    // 着色器层：基岩顶面的裂隙纹随敲击变长变亮，3 秒不敲随裂纹一起消退
    RitualFx.visual.charge(level, pos, 'breach', RitualFx.theme('bedrock'), BB_RESET_TICKS, count);
    RitualFx.particle(level, 'minecraft:block minecraft:bedrock', cx, cy, cz, 0.3, 0.1, 0.3, 0.15, 12 + count * 6, null);
    RitualFx.sound(level, 'minecraft:block.deepslate.hit', cx, cy, cz, 1, 0.6, null);
    RitualFx.sound(level, 'minecraft:block.anvil.land', cx, cy, cz, 0.35 + count * 0.1, 0.55 - count * 0.05, null);
    if (count >= 2) {
        RitualFx.particle(level, 'minecraft:lava', cx, cy, cz, 0.25, 0.05, 0.25, 0, 3 * count, null);
        RitualFx.particle(level, 'minecraft:flame', cx, cy, cz, 0.3, 0.05, 0.3, 0.01, 6, null);
    }
    RitualFx.actionbar(player, Text.translatable('info.kubejs.bedrock_breaker.crack', String(count)).gold());
};

let bbBreakThrough = (level, pos, player, fromDim, item) => {
    let cx = pos.x + 0.5, cy = pos.y + 1.0, cz = pos.z + 0.5;
    let server = player.server;
    player.mainHandItem.shrink(1);
    player.cooldowns.addCooldown(item, 50);
    // 基岩碎裂只是表现，方块本身保留
    server.scheduleInTicks(3, callback => {
        bbBreach.clearCrack(level, pos);
        RitualFx.particle(level, 'minecraft:block minecraft:bedrock', cx, cy - 0.4, cz, 0.35, 0.35, 0.35, 0.2, 60, null);
        RitualFx.column(level, 'minecraft:flame', cx, cy, cz, 3, 8);
        RitualFx.particle(level, 'minecraft:lava', cx, cy, cz, 0.4, 0.2, 0.4, 0, 12, null);
        RitualFx.particle(level, RitualFx.dust(RitualFx.theme('bedrock')), cx, cy + 0.5, cz, 0.4, 1, 0.4, 0, 20, null);
        RitualFx.sound(level, 'minecraft:entity.generic.explode', cx, cy, cz, 0.5, 0.7, null);
        RitualFx.sound(level, 'minecraft:block.respawn_anchor.deplete', cx, cy, cz, 1, 0.8, null);
        RitualFx.sound(level, 'minecraft:entity.item.break', player.x, player.y, player.z, 0.8, 0.8, player);
        RitualFx.shake(level, cx, cy, cz, 10, 0.15, 12, 8);
        // 着色器层：裂隙炸开、光柱冲出；坠落者屏幕下坠旋涡（开启沉浸传送门时不传送，仍用原来的黑暗）
        let theme = RitualFx.theme('bedrock');
        RitualFx.visual.release(level, pos, 'breach', theme, player);
        if (global.immptEnabled || !RitualFx.visual.warp(player, 'breach', theme, 10)) RitualFx.darkness(player, 30);
    });
    server.scheduleInTicks(13, callback => {
        if (player.hasDisconnected() || !player.isAlive()) return;
        if (RitualFx.dimOf(player.level) !== fromDim) return;
        bbTravel(player, fromDim);
    });
};

BlockEvents.rightClicked("minecraft:bedrock", event => {
    if (String(event.hand).toUpperCase() !== 'MAIN_HAND') return;
    if (String(event.item.getId()) !== "kubejs:bedrock_breaker") return;
    let { level, player } = event;
    let pos = event.block.pos;
    let item = event.item.getItem();
    let fromDim = RitualFx.dimOf(level);

    if (!bbAllowDims.containsKey(fromDim)) {
        RitualFx.particle(level, 'minecraft:electric_spark', pos.x + 0.5, pos.y + 1.0, pos.z + 0.5, 0.2, 0.05, 0.2, 0.1, 8, null);
        RitualFx.sound(level, 'minecraft:block.anvil.land', pos.x + 0.5, pos.y + 1.0, pos.z + 0.5, 0.3, 1.6, null);
        RitualFx.actionbar(player, Text.translatable('info.kubejs.bedrock_breaker.no_path').gray());
        player.cooldowns.addCooldown(item, BB_HIT_COOLDOWN);
        return event.cancel();
    }

    let count = bbBreach.strike(player, pos);
    player.swing();
    bbHit(level, pos, player, count);
    if (count < 3) {
        player.cooldowns.addCooldown(item, BB_HIT_COOLDOWN);
        let uuid = player.uuid;
        player.server.scheduleInTicks(BB_RESET_TICKS + 1, callback => bbBreach.expire(uuid));
    } else {
        bbBreakThrough(level, pos, player, fromDim, item);
    }
    event.cancel();
});
