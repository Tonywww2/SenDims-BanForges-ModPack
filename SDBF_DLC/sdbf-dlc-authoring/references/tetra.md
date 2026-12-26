# Tetra 数据

按 Tetra 6.9.0 与主包现有数据整理。内容多时用脚本生成，别手写几百个文件。

## 目录与命名

数据放在 `data/tetra/` 下：有模组时放模组资源，没有时放内容包 `data/`。

| 目录 | 内容 |
| --- | --- |
| `materials/<类别>/<key>.json` | 材料 |
| `modules/<…>.json` | 部件模块与它的变体 |
| `improvements/<…>.json` | 改造，一个文件是一个数组 |
| `schematics/<…>.json` | 工作台原理图 |

- 所有 key 加扩展包前缀，例如 `mypack_ember_steel`。`tetra:` 命名空间是大家共用的，重名会改到主包或 Tetra 自带的内容。
- 主包已经定义成 Tetra 材料的物品不再定义一次，否则装上扩展包后主包材料的数值会变。先查 `kubejs/server_scripts/tetra/`、`kubejs/data/tetra/materials/` 和 Tetra jar。
- 模块数据按数据包叠放合并，同名文件的 `replace` 为 `true` 时整份替换下层。

## 材料

一种材料只认一个物品或一个物品标签。两种写法选一种：

- 少量材料：在 `pack/kubejs/server_scripts/<id>/` 里用主包的 `tetraMaterialBuilder`，写在 `ServerEvents.highPriorityData` 中。字段说明见主包 `docs/development/Tetra材料生成模板.md`。
- 成批材料：生成 JSON。

```json
{
  "key": "mypack_ember_steel",
  "category": "metal",
  "material": { "items": ["my_pack:ember_steel"], "count": 1 },
  "primary": 10, "secondary": 5.1, "tertiary": 6.9,
  "durability": 320, "integrityCost": 4, "integrityGain": 4,
  "magicCapacity": 100, "toolLevel": "sdbf:chlorophyte", "toolEfficiency": 6.0,
  "tints": { "glyph": "b5573a", "texture": "b5573a" },
  "textures": ["metal", "default"],
  "requiredTools": { "hammer_dig": 5 },
  "replace": true
}
```

定数值的步骤：

1. 确定材料所处的子档，在主包 `docs/development/数值设计-阶段数值与Tetra拔刀剑-2026-11-17.md` 查该子档的攻击参考 A 和刀魂系数 w。
2. 硬度 h（`primary`）与密度 d（`secondary`）满足 `2.0h + 0.5d + w(0.5h + 0.5d) ≈ A`，误差不超过 5%。
3. 按类别确认能做哪些部件：metal、wood 能做整把刀，其余类别只能做一部分。
4. 耐久、完整度、魔力容量取主包同阶段同类别材料的中位数。工具等级（`toolLevel`）和加工所需的锤等级（`hammer_dig`）按主包 `docs/development/挖掘等级重设计-2026-12-09.md` 的表取。用构建器时锤等级会自动补齐，写 JSON 时要自己写。
5. 额外属性按部件叠加，同一材料用在四个部件上就加四次。带攻击类属性时，把等效攻击算进 A。

`tints` 用 `scripts/item_tints.py` 从物品贴图取平均色。

## 改造

```json
[
  { "key": "slashblade/mypack_edge/ember", "level": 1, "group": "mypack_edge", "integrity": -2 },
  { "key": "slashblade/mypack_edge/ember", "level": 2, "group": "mypack_edge", "integrity": -2 }
]
```

- 同一个 `group` 里的改造互斥，装上新的会顶掉旧的。要和主包的某类改造互斥，就用主包的组名。
- 模块只接受它自己列出的改造目录。拔刀剑模块认 `slashblade/<部件>/` 和 `slashblade/shared/`，GeoTetraArmor 护甲认 `armor/shared/`。文件要放在对应目录下，否则工作台里没有。
- 每一档写一项，`level` 就是档。

## 原理图

```json
{
  "localizationKey": "my_pack/ember_edge_2",
  "slots": ["slashblade/blade"],
  "materialSlotCount": 2,
  "displayType": "improvement",
  "glyph": { "textureX": 95, "textureY": 32 },
  "preview": "applicable",
  "requirement": { "type": "tetra:improvement", "improvement": "slashblade/mypack_edge/ember", "level": 1 },
  "outcomes": [
    { "materialSlot": 0, "material": { "items": ["my_pack:ember_steel"], "count": 1 },
      "requiredTools": { "hammer_dig": 2 }, "improvements": { "slashblade/mypack_edge/ember": 2 } },
    { "materialSlot": 1, "material": { "items": ["minecraft:blaze_powder"], "count": 2 } }
  ]
}
```

- 材料格最多 3 个，每一格都必须放料。每格有自己的结果项，各自匹配、各自生效，所以一种配方写成一张原理图。
- 逐级升级时，每一级要求正好装着上一级。`"level": 1` 是精确匹配，不是「不低于」，要范围时写 `{ "min": 1, "max": 3 }`。第一级用 `tetra:not` 排除已经装过的情况。
- `tetra:module` 只检查正在加工的那个模块，查不到同一把刀的其他部件。
- 装部件的原理图用 `moduleKey` 与 `moduleVariant`，`displayType` 写 `major`。
- `requiredTools` 的锤等级按用料所在的材料档取，最高写 7。部分图纸会在材料要求上再加 3 级，写高了玩家做不出来。
- 打磨类加 `"hone": true`，要先攒够打磨进度。

## 语言键

| 键 | 内容 |
| --- | --- |
| `tetra.material.<key>`、`….prefix` | 材料名、作为前缀时的写法 |
| `tetra.module.<模块>.name`、`.description` | 模块名称与说明 |
| `tetra.module.<模块>.item_name` | 用这个模块作底座的物品显示的名称 |
| `tetra.variant.<变体 key>` | 部件变体名 |
| `tetra.improvement.<改造 key>.name`、`.description` | 改造名称与说明，各档共用 |
| `tetra.slot.<模块槽>` | 工作台里的部位名 |
| `tetra/schematic/<localizationKey>.name`、`.description`、`.slot1`–`.slot3` | 原理图名称、说明、每格用料 |

## 模块化物品

用 Tetra 模块拼成的物品，名称和贴图都来自模块。没有模块的实例在创造栏和 JEI 里是空的，只看得到说明。注册时要做两件事：

1. **写默认模块。** Java 注册的物品重写 `getDefaultInstance`，返回装好默认模块的成品。用 KubeJS 注册的（例如附带 Tetra JS）加 `.setDefaultNbt({...})`，每个模块槽写两项：`"<模块槽>": "<模块 key>"`、`"<模块 key>_material": "<变体 key>"`。
2. **写名称。** Tetra 不读 `item.*`，名称写在必装底座的 `tetra.module.<底座>.item_name`。

配方产物和 JEI 说明页都取默认实例，默认模块只写一份：

```js
event.shapeless(Item.getItem('my_pack:charm').getDefaultInstance(), [/* 用料 */]).id('my_pack:charm')
```

`/give` 和 `Item.of('id')` 得到的仍是空物品，与 Tetra 自带的剑、镐相同。

## 数值怎样合并

- 物品的效果等级是各模块的小数相加后再四舍五入，单个模块写 0.5 也有意义。
- 属性名前缀：无前缀为加法，`*` 为基础乘算，`**` 为最终乘算。
- 改造说明只写机制，数值由界面显示，改数值时就不用同步改文字。

## 检查

`check_dlc.py` 会核对材料格数量、每格是否有结果项、名称是否齐全。进游戏后再看：

- 原理图出现在正确的部位，锤等级和用料正确，逐级升级的上下级衔接正确。
- 换掉部件后，依赖旧材料的改造不再生效。
- 完整度不会变成负数。
