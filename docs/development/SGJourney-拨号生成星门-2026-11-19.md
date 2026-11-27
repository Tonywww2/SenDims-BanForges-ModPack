# SGJourney：拨号时生成星门

日期：2026-11-19。环境：Stargate Journey 0.6.52，Minecraft 1.20.1，Forge 47.4.x，特供模组 slashblade_sendims 1.1.4。

## 目标

找到主世界第一座星门之前，玩家在其他维度找不到星门。星图维度（月球、火星、金星、水星、小行星带、里末地、土星环）和末地不再自然生成星门；有人用已有的星门拨这些维度的地址时，才在目标维度建一座。土卫六和比邻星（glacio）保留自然生成的星门。

## 自然生成的变化

`kubejs/data/sgjourney/tags/worldgen/biome/has_structure/stargate_pedestal/stargate_pedestal_biomes.json` 只保留 `#titan_moon:is_titan`。移除了月球、火星、金星、水星、小行星带、里末地和土星环的群系，通用基座 `sgjourney:stargate/milky_way/pedestal/stargate_pedestal` 不再在这些维度生成。

- 比邻星用 SGJourney 自带的 `stargate_pedestal_glacio`，不受影响。
- 末地和下界的星门标签此前已被清空。
- 只影响之后生成的候选区块；已有存档里已经生成的星门保留。群系标签在服务端启动时读取，需要完整重启。

## 拨号时的处理

特供模组在 `compat/sgjourney/StargateAutoGen` 监听 SGJourney 的 `StargateEvent.Dial`（拨号流程开头触发）。只在装了 SGJourney 时注册；SGJourney 只作为编译期依赖（`libs/Stargate.Journey-1.20.1-0.6.52.jar`）。

满足以下条件才生成：

1. 真正拨出（`Dialing.Action.EXECUTE`），不是自动拨号器的模拟；拨号方不是刷怪用的星门。
2. 7 位或 8 位地址，用与 `Dialing` 相同的方法解析出目标恒星系，且不是本恒星系。
3. 星门网络里该恒星系没有星门。先对恒星系的每个维度调用一次 `StargateNetwork.findStargatesInLevel`，有尚未登记的自然星门就直接使用。
4. 恒星系里有可用维度：服务器上存在、在星门网络内、路径不以 `_orbit` 结尾、不在排除列表里。取第一个。

不取消事件。星门建好并登记后，原模组的拨号流程照常查找并连接，第一次拨号就能接通。

## 选址

- 以维度原点为中心，在环带上按固定方向（由世界种子和维度决定）每 32 格取一个候选点，环间距 16 格。默认环带 48–256 格；末地 1100–1600 格（外岛，避开主岛和末影龙）。
- 先用区块生成器的基础地形列预测地面，不生成区块：中心和四角都有干燥地面，且高差不超过 3 格的候选进入复核。有顶维度在空腔里找地面。
- 复核时加载候选点所在区块，用实际方块检查 3×3 个采样点：高差不超过 4 格，范围外扩 1 格内没有流体，不和已有结构重叠。地面取中位数。
- 都不合格时，取预测高差最小的候选（小行星这类曲面）；完全没有地面时，在内环起点按半个逻辑高度放一座浮空基座。
- 基座模板带空气方块，会清空地板以上的空间；地板下方离地面 10 格以内的空隙用基座地板的方块补齐；触到外壳的流体换成实心方块。

## 放置与登记

模板池按维度查找 `sdbf:stargate/autogen/<维度命名空间>/<维度路径>`（前缀可在配置中修改）；找不到时用 SGJourney 的通用基座，只属于飞马座的恒星系用飞马座星门。

放置后按 SGJourney 结构的流程处理方块实体：`generateInStructure`；星门设为本地原点符号、主星门、受保护；DHD 受保护；随后调用 `onLoad()`，星门立即入网（与 `findStargatesInLevel` 对自然星门的处理一致）。日志会记录：

```text
Stargate auto-generation: solar system <恒星系> has a new Stargate in <维度> at <坐标>
```

## 主题基座

由通用基座 `stargate_pedestal_1` 替换方块得到，形状不变，星门底座的覆盖方块一并替换。模板在 `kubejs/data/sdbf/structures/stargate/autogen/`，模板池在 `kubejs/data/sdbf/worldgen/template_pool/stargate/autogen/`。

| 维度 | 模板 | 石砖 → | 裂纹石砖 → | 石砖楼梯 → | 石砖台阶 → |
| --- | --- | --- | --- | --- | --- |
| `ad_astra:moon` | `moon` | `ad_astra:moon_stone_bricks` | `ad_astra:cracked_moon_stone_bricks` | `ad_astra:moon_stone_brick_stairs` | `ad_astra:moon_stone_brick_slab` |
| `ad_astra:mars` | `mars` | `ad_astra:mars_stone_bricks` | `ad_astra:cracked_mars_stone_bricks` | `ad_astra:mars_stone_brick_stairs` | `ad_astra:mars_stone_brick_slab` |
| `ad_astra:venus` | `venus` | `ad_astra:venus_sandstone_bricks` | `ad_astra:cracked_venus_sandstone_bricks` | `ad_astra:venus_sandstone_brick_stairs` | `ad_astra:venus_sandstone_brick_slab` |
| `ad_astra:mercury` | `mercury` | `ad_astra:mercury_stone_bricks` | `ad_astra:cracked_mercury_stone_bricks` | `ad_astra:mercury_stone_brick_stairs` | `ad_astra:mercury_stone_brick_slab` |
| `sdbf:asteroid_belt` | `asteroid_belt` | `kubejs:asteroid_rock` | `kubejs:carbon_rich_asteroid_rock` | `minecraft:polished_deepslate_stairs` | `minecraft:polished_deepslate_slab` |
| `sdbf:inside_the_end` | `inside_the_end` | `minecraft:end_stone_bricks` | `minecraft:end_stone` | `minecraft:end_stone_brick_stairs` | `minecraft:end_stone_brick_slab` |
| `slashblade_sendims:saturn_ring` | `saturn_ring` | `slashblade_sendims:saturn_stone` | `slashblade_sendims:saturn_sandstone` | `minecraft:polished_granite_stairs` | `minecraft:polished_granite_slab` |
| `minecraft:the_end` | `the_end` | `minecraft:purpur_block` | `minecraft:purpur_pillar` | `minecraft:purpur_stairs` | `minecraft:purpur_slab` |

小行星岩和土星石没有楼梯与台阶，用颜色接近的原版方块代替。要调整，改模板或增加 `<命名空间>/<路径>.json` 模板池即可，不需要改代码。

## 配置

`slashblade_sendims` 公共配置的 `[stargateAutogen]`：

| 项 | 默认 | 作用 |
| --- | --- | --- |
| `enabled` | `true` | 总开关 |
| `excludedDimensions` | `ae2:spatial_storage`、`sgjourney:destiny` | 不生成星门的维度（`_orbit` 维度始终跳过） |
| `searchRings` | `minecraft:the_end=1100-1600` | 各维度的搜索环带，格式 `<维度>=<最小>-<最大>` |
| `themePoolPrefix` | `sdbf:stargate/autogen/` | 主题模板池前缀 |

## 验证

在新世界里，从主世界星门拨上述维度的地址（星图同步的银河系地址）：

1. 第一次拨号即接通，日志出现上面的生成记录。
2. `/sgjourney stargateNetwork getAllStargates <维度>` 列出一座星门，坐标与日志一致。
3. 星门与 DHD 受保护，基座方块为该维度的主题。
4. 再次拨号不再生成。
