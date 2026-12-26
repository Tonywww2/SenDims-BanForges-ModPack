本整合包的扩展包系统已替换为*DLC管理器*。

### 1.1 通过扩展包添加Kubejs脚本

#### 1.1.0 KubeLoader

使用KubeLoader整合扩展包中Kubejs相关内容，可以减少最终打包时的工作量。

https://github.com/WhiseNT/kubeloader/wiki

内容包`server_scripts`里的脚本可以直接使用整合包提供的`SDBF`接口（见 1.1.2、1.1.4、1.1.5）。整合包本体脚本里的其他变量在内容包里看不到。

内容包与整合包本体的加载先后默认不固定。要在脚本顶层使用`SDBF`，在`contentpack.json`里声明在本体之后加载；写在事件回调里的不受影响。

```json
"dependencies": [
    { "type": "required", "source": "pack", "id": "kubejs", "ordering": "after" }
]
```



#### 1.1.1 全新脚本
如果你使用了KubeLoader的格式，则对于全新脚本的命名和格式没有特定要求。但仍然建议遵守一定的规范，以便自身或他人能更轻松的理解脚本中的内容。



#### 1.1.2 修改/移除整合包本体的配方

你可以使用`SDBF.getRecipeHelper()`来使用修改由KubeJS添加的配方的函数。

```java
.addRemovedIdStr(String id); // 向黑名单中添加一个配方 ID
.removeIdStr(String id); // 从黑名单中移除一个配方 ID
.clearAll(); // 清除全部黑名单（不建议使用）
.isRemoved(ResourceLocation id); // 检查一个 ID 是否在移除列表中 
.getRemovedIds(); // 获取黑名单（Set，副本）
```

假如你想移除一个本体的配方：`sdbf:deeprealm_certificate_s1`（深境证章的合成配方）

```javascript
ServerEvents.recipes(event => {
    let rh = SDBF.getRecipeHelper();
    rh.addRemovedIdStr("sdbf:deeprealm_certificate_s1");

})
```

如果你想修改修改这个配方，那么只需要在移除后使用不同的id添加这个配方即可：

```javascript
ServerEvents.recipes(event => {
    let rh = SDBF.getRecipeHelper();
    rh.addRemovedIdStr("sdbf:deeprealm_certificate_s1");
    
    event.shaped('slashblade_sendims:deeprealm_certificate', [
        'CBC',
        'BAB',
        'CBC'
    ], {
        A: "kubejs:bedrock_breaker",
        B: "minecraft:command_block",
        C: "minecraft:bedrock"
    }).id('new_dlc:deeprealm_certificate_new');

})
```



#### 1.1.3 修改整合包本体的其他脚本

推荐使用KubeLoader的KLM功能实现：https://github.com/WhiseNT/kubeloader/wiki/KLM



#### 1.1.4 难度系统子修正项

用`SDBF.difficulty.addSubModifier`往难度界面里追加子修正项。按 1.1.0 声明加载顺序后，直接在脚本顶层调用即可。

```javascript
SDBF.difficulty.addSubModifier({
    id: 'mydlc_max_health',         // 只能用小写字母、数字和下划线，建议以扩展包名开头
    category: 'attribute',          // enemy / attribute / mob_drop / starter_item
    requiredLevel: -3,              // 需要的难度等级，N-7 ~ N+18
    short: '生命',                  // 格子里显示的短名
    name: '生命强化',
    description: '永久获得最大生命值 +4。',
    icon: 'minecraft:golden_apple',
    score: -1,
    effect: { type: 'attribute', attribute: 'minecraft:generic.max_health', operation: 'addition', amount: 4 }
});
```

`effect`的写法：

| type | 字段 | 效果 |
| --- | --- | --- |
| `item` | `item` + `count`（或`nbt`），或`items: [{ item, count, nbt }]`；拔刀剑写`{ blade: '刀ID' }` | 选择时发放物品 |
| `attribute` | `attribute`、`operation`（`addition` / `multiply_base` / `multiply_total`）、`amount`，可选`uuid` | 永久属性修饰符；不写`uuid`时按 ID 生成固定值 |
| `drop` | `bonus` | 玩家击杀实体时的掉落倍率增量 |
| `enemy` | `stat`（`health` / `armor`）、`bonus` | 敌人属性倍率，与主轴加算 |
| `damage_taken` | `bonus` | 玩家受到的伤害倍率，与主轴加算 |
| `custom` | 无 | 没有内置效果，用`SDBF.difficulty.hasSubModifier`自行实现 |

- ID 重复、分类或难度等级不存在时会报错；`configs.js`关闭了 N-6 及以下的子修正时，这些等级的子修正会被跳过（返回`false`）。
- `SDBF.difficulty.addSubModifiers([...])`：一次追加多个。
- `SDBF.difficulty.getLevel(player)`：玩家当前选择的难度等级。
- `SDBF.difficulty.hasSubModifier(player, id)`：玩家是否选择了某个子修正。
- `SDBF.difficulty.getNearbyLevel(entity)`：实体周围 64 格内（同维度）玩家的最高难度等级，没有玩家时为 0。

#### 1.1.5 其他辅助方法

```javascript
SDBF.apiVersion;                                 // 接口版本，当前为 2
SDBF.removeRecipes(['sdbf:xxx', 'sdbf:yyy']);    // 移除本体用 KubeJS 添加的配方，等同于逐个 addRemovedIdStr；只能写在 ServerEvents.recipes 里
SDBF.setSaApCost('mydlc:my_sa', 300, 0.15);      // SA 的行动力消耗：固定 300 + 上限的 15%；未登记的 SA 按 200 + 20%
SDBF.getSaApCost('slashblade:judgement_cut');    // { fixed: 100, ratio: 0.05 }，未登记时为 null
SDBF.banItemUse('mydlc:dangerous_egg');          // 禁止右键使用某个物品
SDBF.limitItemToDimension(stack, 'minecraft:the_end'); // 物品只能在指定维度右键使用，返回同一个物品堆
```



### 1.2 其他文件

TBD



### 2.1 其它信息

### 2.1.1 休谟指数

作为扩展包的作者，你可以向千界万锻开发团队提出**休谟指数测量**申请，开发团队会不定时的为提交了测量申请的扩展包测定**休谟指数**。

一个扩展包的**休谟指数**可能会随时修改。

**休谟指数**于本项目中的含义将不会被明确定义。

**休谟指数**与扩展包的制作质量、内容大小无关。



扩展包休谟指数表：TBD
