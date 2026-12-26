// priority: 1900

// 扩展包接口。扩展包（KubeLoader 内容包）的服务端脚本通过 SDBF.* 调用，用法见 SDBF_DLC/DLC_README.md。
// 这些方法调用时才去找整合包本体脚本里的对象（配方黑名单、SA 消耗表、难度系统等），
// 所以要在本体脚本加载完之后调用：内容包在 contentpack.json 里声明排在 kubejs 之后，就可以直接在脚本顶层调用；
// 没有声明的内容包先后不固定，和整合包本体的脚本一样，只能在事件回调里调用。
let SDBF = {
    // 接口版本。新增方法时加一，扩展包可以据此判断能用哪些方法。
    apiVersion: 2,

    modInstalled: (modId) => {
        return Platform.getMods().containsKey(modId);
    },
    getRecipeHelper: () => $RecipeRemovalHelper,

    // 移除整合包本体用 KubeJS 添加的配方，参数是一个配方 ID 或 ID 数组。
    // 只能写在 ServerEvents.recipes 里：配方事件开始前名单会清空，写在脚本顶层不起作用。
    removeRecipes: ids => {
        (Array.isArray(ids) ? ids : [ids]).forEach(id => $RecipeRemovalHelper.addRemovedIdStr(String(id)));
    },

    // 拔刀剑 SA 的行动力消耗：固定值 + 行动力上限的比例（0.2 表示 20%）。没登记的 SA 按 200 + 20% 计算。
    setSaApCost: (saId, fixed, ratio) => {
        saPrices.set(String(saId), Number(fixed), Number(ratio));
    },
    // 返回 { fixed, ratio }；没登记时返回 null。
    getSaApCost: saId => {
        let cost = saPrices.price(String(saId));
        return cost ? { fixed: Number(cost.fixed()), ratio: Number(cost.ratio()) } : null;
    },

    // 禁止右键使用某个物品（例如会破坏流程的刷怪蛋）。
    banItemUse: itemId => {
        GLOBAL_BAN_LIST.add(String(itemId));
    },
    // 让物品只能在指定维度右键使用，返回同一个物品堆，适合用在奖励、补给物品上。
    limitItemToDimension: (stack, dimension) => {
        addDimensionLimitToItem(stack, String(dimension));
        return stack;
    },

    difficulty: {
        // 追加难度子修正项，字段与 miscs/difficulty_data.js 的 modifiers 相同。成功返回 true；
        // N-6 及以下的子修正在 configs.js 中关闭时跳过并返回 false；ID 重复、分类或难度不存在时报错。
        addSubModifier: definition => addDifficultySubModifier(definition),
        addSubModifiers: definitions => definitions.map(definition => addDifficultySubModifier(definition)),
        // 玩家当前选择的难度等级（N-7 ~ N+18 中的数字）。
        getLevel: player => getPlayerDifficulty(player).level,
        // 玩家是否选择了某个子修正，用于 effect.type 为 'custom' 的子修正自行实现效果。
        hasSubModifier: (player, id) => player.stages.has(`${DIFFICULTY_SUB_STAGE_PREFIX}${id}`),
        // 实体周围 64 格内（同维度）玩家的最高难度等级，没有玩家时为 N0；适合给扩展包的怪物按难度调整。
        getNearbyLevel: entity => global.getHighestNearbyDifficulty(entity).level
    }
};

// 内容包与本体脚本的作用域分开，只共用上一层。把 SDBF 放到那一层，内容包才能直接写 SDBF.*。
this.__parent__.SDBF = SDBF;
