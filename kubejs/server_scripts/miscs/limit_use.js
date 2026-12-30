let LIMIT_DIMENSTION_KEY = "sdbf.use_in";

let GLOBAL_BAN_LIST = new $HashSet();

GLOBAL_BAN_LIST.add('confluence:king_slime_spawn_egg');

// 按物品 ID 限制可用维度（Confluence 接入 P3）：召唤物与事件物品；右键使用和放置时检查
let LIMIT_ITEM_DIMENSIONS = {
    'confluence:suspicious_looking_eye': ['sdbf:deep_realm_level_1', 'minecraft:overworld'],
    'confluence:worm_food': ['sdbf:deep_realm_level_1'],
    'confluence:bloody_spine': ['sdbf:deep_realm_level_1'],
    'confluence:abeemination': ['sdbf:deep_realm_level_1'],
    'confluence:clothier_voodoo_doll': ['sdbf:deep_realm_level_1'],
    'confluence:slime_crown': ['ad_astra:moon'],
    'confluence:deer_thing': ['twilightforest:twilight_forest'],
    'confluence:gelatin_crystal': ['sdbf:deep_realm_level_2'],
    'confluence:goblin_battle_standard': ['sdbf:deep_realm_level_2'],
    'confluence:earthshaker_device': ['sdbf:deep_realm_level_2'],
    'confluence:dual_flash_lighthouse': ['sdbf:deep_realm_level_2'],
    'confluence:phantom_base_station': ['sdbf:deep_realm_level_2'],
    'confluence:the_destroyer_spawn_egg': ['sdbf:deep_realm_level_2'],
    'confluence:retinazer_spawn_egg': ['sdbf:deep_realm_level_2'],
    'confluence:spazmatism_spawn_egg': ['sdbf:deep_realm_level_2'],
    'confluence:skeletron_prime_spawn_egg': ['sdbf:deep_realm_level_2'],
    'confluence:empress_of_light_spawn_egg': ['minecraft:overworld']
};

let limitUseDimension = (event) => {
    let item = event.getItem();

    if (GLOBAL_BAN_LIST.contains(String(item.getId()))) {
        let player = event.player;

        player.addItemCooldown(item, 20);
        player.tell(
            Text.translatable("info.kubejs.banned"));
        event.cancel(true);
        return;
    }

    let allowedDimensions = LIMIT_ITEM_DIMENSIONS[String(item.getId())];
    if (allowedDimensions) {
        let currentDimension = String(event.getLevel().getDimension());
        if (allowedDimensions.indexOf(currentDimension) < 0) {
            let player = event.player;

            player.addItemCooldown(item, 20);
            player.tell(
                Text.translatable("info.kubejs.dimension_limit").append(
                    Text.of(allowedDimensions.join(", "))
                ).color(Color.WHITE));
            event.cancel(true);
            return;
        }
    }

    if (!item.hasNBT()) return;

    let tag = item.getNbt();

    if (!tag.contains(LIMIT_DIMENSTION_KEY)) return;

    let targetDim = tag.getString(LIMIT_DIMENSTION_KEY);
    let level = event.getLevel();

    if (level.dimensionKey != targetDim) {
        let player = event.player;

        player.addItemCooldown(item, 20);
        player.tell(
            Text.translatable("info.kubejs.dimension_limit").append(
                Text.of(targetDim)
            ).color(Color.WHITE));
        event.cancel(true);
        return;
    }
}

let addDimensionLimitToItem = (stack, dimension) => {
    stack.getOrCreateTag().putString(LIMIT_DIMENSTION_KEY, dimension);
}

ItemEvents.rightClicked(event => {
    if (event.item && !event.item.isEmpty()) {
        limitUseDimension(event);
    }

})

BlockEvents.rightClicked(event => {
    // 旧存档放下的召唤装置也会自行蓄力。这里给手动交互提示，蓄力由 SenDims 限制。
    let dimensions = LIMIT_ITEM_DIMENSIONS[String(event.block.id)];
    if (dimensions && dimensions.indexOf(String(event.getLevel().getDimension())) < 0) {
        event.player.tell(Text.translatable("info.kubejs.dimension_limit")
            .append(Text.of(dimensions.join(", "))).color(Color.WHITE));
        event.cancel(true);
        return;
    }
    if (event.item && !event.item.isEmpty()) {
        limitUseDimension(event);
    }
})
