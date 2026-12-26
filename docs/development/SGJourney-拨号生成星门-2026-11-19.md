# SGJourney：拨号时生成星门

初版 2026-11-19，最近验证于 2026-12-25。当前环境为 Stargate Journey 0.6.56、Minecraft 1.20.1、Forge 47.4.28、特供模组 slashblade_sendims 1.2.2。

## 目标

找到主世界第一座星门之前，玩家在其他维度找不到星门。星图维度（月球、火星、金星、水星、小行星带、里末地、土星环）和末地不再自然生成星门；有人用已有的星门拨这些维度的地址时，才在目标维度建一座。土卫六和比邻星（glacio）保留自然生成的星门。

## 自然生成的变化

`kubejs/data/sgjourney/tags/worldgen/biome/has_structure/stargate_pedestal/stargate_pedestal_biomes.json` 只保留 `#titan_moon:is_titan`。移除了月球、火星、金星、水星、小行星带、里末地和土星环的群系，通用基座 `sgjourney:stargate/milky_way/pedestal/stargate_pedestal` 不再在这些维度生成。

- 比邻星用 SGJourney 自带的 `stargate_pedestal_glacio`，不受影响。
- 末地和下界的星门标签此前已被清空。
- 只影响之后生成的候选区块；已有存档里已经生成的星门保留。群系标签在服务端启动时读取，需要完整重启。

## 拨号时的处理

特供模组在 `compat/sgjourney/StargateAutoGen` 监听 SGJourney 的 `StargateEvent.Dial`，只在装了 SGJourney 时注册。编译期依赖为 `libs/sgjourney-1.20.1-0.6.55.jar`，用到的接口与 0.6.56 相同。`StargateEvent.getStargate()` 的返回类型已移到 `net.povstalec.sgjourney.api.stargate.Stargate`。使用旧包名编译的监听器会在执行拨号时触发 `NoSuchMethodError`。门环方块的同名三参数方法不受此项变化影响。

满足以下条件才生成：

1. 真正拨出（`Dialing.Action.EXECUTE`），或自动拨号器拨号前的能量模拟（`SIMULATE_ENOUGH_ENERGY`）。这次模拟成功后，自动拨号器才会真正拨号。普通模拟（`SIMULATE`）不处理；拨号方不是刷怪用的星门。
2. 7 位或 8 位地址，用与 `Dialing` 相同的方法解析出目标恒星系，且不是本恒星系。
3. 星门网络里该恒星系没有星门。先按拨号顺序检查已登记的星门：方块已经不存在的（例如删除过该维度的区域文件）移出网络，遇到第一座可用的就停止。受阻挡的星门仍算存在，不另建。随后对恒星系的每个维度调用一次 `StargateNetwork.findStargatesInLevel`，有尚未登记的自然星门就直接使用。
4. 恒星系里有可用维度：服务器上存在、在星门网络内、路径不以 `_orbit` 结尾、不在排除列表里。取第一个。

监听器不取消事件。星门建好并登记后，原模组继续查找目标并检查能量等连接条件。起点能量不足时，目标星门也可能已经生成，补充能量后可再次拨号。

移出失效星门时，日志会记录：

```text
Stargate auto-generation: removed missing Stargate <九位地址> from solar system <恒星系>
```

比邻星自带的星门是冰封变体，生成时就处于受阻挡状态。清开之前，拨号会提示「目标星门受到阻挡」。

## 区块重新加载后的 DHD

SGJourney 0.6.55 和 0.6.56 有一个影响所有星门的问题：星门所在区块在服务器运行期间卸载再加载，星门仍缓存着旧的 DHD 对象。重新加载的 DHD 因此把星门当成已被占用，输入符号和拨号都提示「DHD 未连接星门」，直到有别处拨入、重置星门或重启服务端。拨号生成的星门离玩家很远，区块更容易卸载，因此更常遇到。

特供模组的 `mixin/sgjourney/ReloadedDhdMixin` 让 DHD 把「缓存着同一位置旧 DHD」的星门也算作可用，重新接上原来的星门。

上游已在 `development` 分支（0.6.57）改了这部分缓存，尚未发布。更新到 0.6.57 时：

- 删除 `ReloadedDhdMixin`。
- `StargateNetwork.findStargatesInLevel` 的返回类型有变化，特供模组要用新版重新编译。没有重新编译时，拨号生成会失效并在日志中报错，不会崩溃。

## 拨号提示

SGJourney 接通时没有文字，失败时只在 DHD 旁 5 格内显示 3 秒动作栏；没有 DHD 的星门（红石、接口拨号）成功和失败都不显示。特供模组在聊天栏补上提示，发给同一维度、距星门中心 24 格内的玩家：

| 时机 | 文字 |
| --- | --- |
| 目标恒星系没有已登记的星门，查找或建造开始之前 | `§b[星门]§r 正在唤醒所拨恒星系的星门，服务器可能会停顿十几秒。` |
| 接通 | `§a[星门]§r 已接通，数秒后开启，请勿站在星门正前方。` |
| 失败 | `§c[星门]§r 拨号失败：<SGJourney 给出的原因>` |
| 拨号途中抛出异常，或 SGJourney 返回未知错误 | `§c[星门]§r 拨号出错，详情已写入服务器日志。` |

- 第一条由 `StargateAutoGen` 在 `ensureStargate` 之前发出。其余由 `mixin/sgjourney/StargateDialNoticeMixin` 在 `AbstractStargateEntity.engageStargate(boolean, Dialing.Action)` 得到结果后发出，DHD、红石和接口拨号都经过这个方法。
- 发送在 `compat/sgjourney/StargateDialNotice`，语言键前缀为 `message.slashblade_sendims.stargate.`。
- 自动拨号器的模拟只会触发第一条。手动断开连接不提示。
- 拨号途中的异常原本会被 Forge 丢弃（DHD）或让服务端崩溃（红石）。现在会重置拨号的星门，并在日志中记录：

```text
Stargate at <坐标> in <维度> failed to dial <地址>
```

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

### 未连接星门的 UUID

未连接的星门应省略 `ConnectionID`。SGJourney 0.6.55 会把该字段中的字符串解析成 UUID，旧占位值 `sgjourney:empty` 会触发 `Unable to load Stargate Connection UUID`。八份自定义基座已经移除这个字段。

2026-12-15 将 SGJourney 0.6.55 自带的 26 份受影响模板以原资源路径放入 `kubejs/data/sgjourney/structures/stargate/`，涵盖 23 份银河系、2 份经典和 1 份飞马座星门。每份模板仅删除一个值为 `sgjourney:empty` 的 `ConnectionID` 字符串，解压后的其余字节与原文件相同。其他字段中的同名占位值按原样保留。已有存档和模组 JAR 均未修改。

更新 SGJourney 时按[覆盖文件清单和哈希](../archive/sgjourney-uuid-20261215/overrides.json)检查上游模板。上游已修复的模板移除对应覆盖文件。仍有占位值的模板应以新版资源为基础重新生成，避免旧文件遮盖上游改动。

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

2026-12-15 在独立实例中触发实际的 Forge 拨号事件。月球八位地址和火星七位地址在模拟、首次执行、重复执行后，目标恒星系的星门数量依次为 0、1、1。两座星门均位于星球表面维度。空载起点随后拨火星返回能量不足，目标门数量仍为 1。详见[拨号事件日志](../archive/sgjourney-0655-20261215/dial/latest.log)。

另在新测试世界给主世界起点充入 5,000,000 FE。火星星门数为 0 时调用 `Dialing.dialStargate`，首次拨号生成 1 座目标门并返回 `connection_established.interstellar`。经过 50、195、325 个游戏刻时，起点的连接 ID 相同，`connected` 和 `open` 均为真。此次验证到虫洞开启，未测试玩家穿越。详见[供能拨号日志](../archive/sgjourney-0655-20261215/powered/latest.log)。

门环硬度 HotAI 补丁保持不变。使用 0.6.55 的硬度和门环查找字节码、模拟的 Minecraft 和 Forge 接口完成了 [10 项结构检查和 3882 项行为检查](../archive/sgjourney-0655-20261215/hardness.log)。

在隔离世界中用 `/place template` 逐一放置 26 份覆盖模板，星门方块全部匹配且连接 ID 均为空。主世界至火星的虫洞在放置前后保持开启，三次读取到的连接 UUID 一致。整轮[游戏日志](../archive/sgjourney-uuid-20261215/natural/latest.log)未出现无效星门连接 UUID 错误。

2026-12-25 在独立的 Forge 47.4.28 服务端（Stargate Journey 0.6.56、Ad Astra、主包数据包）复测：

- 首次拨月球、火星、金星、水星、末地和下界都能建门并接通，300 至 500 个游戏刻后仍保持连接；重复拨号和重启后再拨也正常。
- 删除月球的区域文件后拨号，修改前一直提示「无法抵达目标星门」；修改后移除失效记录、重建星门并接通。
- 月球星门所在区块卸载再加载后，修改前 DHD 提示「DHD 未连接星门」；修改后可以输入全部符号并拨通火星。
- 自动拨号器首次拨金星，修改前提示「所拨恒星系没有星门」；修改后建门并接通。

同日在整包服务端（pr_261224 全部模组）验证拨号提示：

- 首次拨 `undergarden:undergarden`，「正在唤醒」在约 10 秒的停顿之前发出，建门后显示「已接通」。
- 拨 `ad_astra:glacio` 显示目标星门受到阻挡，拨 `sgjourney:athos` 显示能量不足。没有 DHD 的星门显示同样的文字。
- 人为让拨号抛出异常，显示「拨号出错」，日志有记录，随后再拨恢复正常。
- 离星门 40 格的玩家收不到提示。

### 手动复测

在新世界里，从主世界星门拨上述维度的地址（星图同步的银河系地址）：

1. 第一次拨号即接通，日志出现上面的生成记录。
2. `/sgjourney stargateNetwork getAllStargates <维度>` 列出一座星门，坐标与日志一致。
3. 星门与 DHD 受保护，基座方块为该维度的主题。
4. 再次拨号不再生成。
5. 离开星门直到区块卸载，再回来用同一座 DHD 拨号，仍能拨出。
