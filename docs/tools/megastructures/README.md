# 巨构资源与 Sendims 接口

[六座巨构外区、地形与套件](../../relics/expanse.md) · [离线图册](../../relics/expanse-atlas.html)

下文普通房尺寸为中央拼图。外区使用 48 格中心距，按[外区制作约定](EXPANSE.md)导出。

七个 site 为 well、port、tide、rain、wax、ring、dock，依次对应晶井、空港、门瑞欧寺、隔离院、育王宫、停堆站、冰封船坞。设计稿见 [关卡](../../relics/megastructures-v1.md)和[保护方案 A](../../relics/mega-protection-review.md)。

## 构件

平面 X 东、Z 南。模型坐标以中心地板为 (0,0,0)，脚在 Y1。普通房 23×23，局部 Y 为 −1…12。双层折梯仍为 23×23，出入口层差 16。中心专房 49×49，局部 Y 为 −1…30。四面中心保留宽 5 高 5 的可开洞区。入场平台向外至少延伸 5 格。室内不写入大量空气，放置时仅清理本区块与房间的交集，外景保留天然空隙。

房间脚本导出 ROOMS、LABELS、build(kind,variant) 与 arena(boss)。方块使用 ../relics/blocks.py 的 Model。楼梯、连桥、外壳、布景与初始陈设由公共构建器协调。按 30 格中心距预留通路，房间之间的接口使用 Minecraft 拼图方块和模板池。先离线筛选可走的连接图，运行时按种子抽取变体、旋转、房间、连接件和敌群。连接图不承载建筑实体。

## 导出与维护

从整合包根目录运行。目标目录可单独指定。完整的遗址生成器也会在最后调用本目录的导出器，重新应用各维度的共享池权重和月球空港 ID。

```powershell
python -B docs/tools/megastructures/assemble.py --out .codex-tmp/mega-export
python -B docs/tools/megastructures/assemble.py --out .codex-tmp/mega-export --only rooms port
```

- `plans.py` 定义尺寸、楼层、房数、候选权重、首领和路线约束。普通与挑战各有三类拓扑。导出前校验连通性、唯一入口与核心、换层和分支，重复路线会阻止导出。
- `assemble.py` 输出 `kubejs/data/sdbf` 下的结构、结构池、模板池、战利品和 NBT，以及结构名称。局部更新只合并相应文件和翻译键。共用语言文件还存有其他模块的翻译。
- `shell.py` 切分外景。每个房型分别维护室内与外景脚本。月球的 `port.py` 和 `terminal.py` 只负责中央关卡，航站区和飞行区在 Sendims 中逐区块生成。修改机场总图时参阅[坐标表](../../relics/wangshu.md)。
- 保持普通遗址的选址与标识。深一将培养所的 7 份拆成普通 6 与巨构 1，原地标使用原来的抽签区间。旧 AE 实验室保持独立。空港沿用 `sdbf:relics/moon_port`。新增巨构走 `sdbf:mega/<site>`。

- 七座巨构的结构定义都使用 `generation_frequency` 控制生成频率。当前值为 `0.5`，按世界种子、巨构类型和起始区块保留约一半候选点。设为 `1` 或省略该字段可恢复原频率，设为 `0` 则停止生成。调整时请同步修改 `assemble.py` 中的导出值。
- `chance` 只控制挑战布局的概率。普通遗迹仍使用原有的共用选址网格。月球空港的场区与枢纽共用一次筛选结果。

## 运行时

六座巨构的大厅桶由 `workshop.py` 定义，空港各区由 `airfreight.py` 定义。需要按队伍任务进度判定的加工材料由 SenDims 的 MegaRewardProgress 与 MegaRewards 在领取时处理。调整时分别核对[补给与刀材](../../relics/mega-implementation.md#六座巨构的补给与刀材)和[空港五档物资](../../relics/wangshu.md#luggage)。

源码位于 SlashBlade-SenDims 的 `com.tonywww.slashblade_sendims.worldgen.mega`，必要的注入集中在 `mixin.mega`。修改设施时同步检查入口朝向、保护范围、奖励上限与加载边界。

| 模块 | 职责 |
|---|---|
| `MegaStructure`、`MegaSiting` | 候选避让、维度高度、落地条件与起点 |
| `MegaLayout`、`MegaPiece` | 按种子选图和模板，用实际拼图口拼接并裁剪到当前区块 |
| `MegaClearance` | 首次生成时纠正侵入育王宫与船坞的天然蜂巢和冰，保留模板内的装饰 |
| `MegaRoom`、`MegaIndex`、`MegaRun` | 记录有效房间边界，按区块查找，按实例保存机关、准入与结算状态 |
| `MegaProtection*` | 处理入场、非法传送、破坏、流体与容器交互，不加载远处入口 |
| `MegaEvents`、`MegaFittings` | 触发机关与近场反馈，按房间和实例区分主目标、捷径、终场与可选目标 |
| `MegaCombat*`、`MegaBoss` | 一次性战斗点、首领与守卫名单，避免远程激活敌群 |
| `MegaReward*` | 对照可用材料及现有任务进度发奖，同一实例结算去重 |
| `airport` | 按相对坐标建设月球场区，使用与换乘枢纽相同的种子与候选网格 |
| `airport.MoonWeathering` | 通过 64 格索引画撞击坑、射纹、划痕和尘堆，避让室内、交通及目标周边 |
| `airport.FlightRoute`、`airport.Missions*` | 定义 12 个分区的 68 条支线，按邻近目标绘制地灯和嵌地标记 |
| `Airfield`、`AirfieldWaves`、`FlightSignals` | 玩家接近时检查楼层、视线和交战状态，调用公共战斗点并给出无文字反馈 |

地图、定位与客户端资源均使用数据包已有标识。详见[实现与测试记录](../../relics/mega-implementation.md)。

### 望舒空港的坐标和执行顺序

场区中心是起点区块的 (8, 8)。`PortTile` 的 Y 以地坪方块 Y=104 为零，`FlightRoute.node(x, y, z, radius, mode)` 使用支撑方块的相对高度。文档[查阅表](../../relics/wangshu-adventures.md)给出玩家脚部的世界高度，即 105 + y。中庭的拼图口与场区的地灯使用不同的判定逻辑。

每区块先画建筑、设备和铺装，再画废弃痕迹，然后在已有地面上绘制支线标记，最后定位物资箱。撞击坑使用显式空气保留挖空体积。撞击碎岩用月球圆石，普通填土中保留天然月岩，避免矿脉或灵魂土改写坑面。门槛积尘与卷门使用同一位置的种子判定。分块计算只查询本区块的方块缓存。检查相邻坐标时，先确认其位于同一缓存范围。

环境箱在 Sendims 的 `Stores*.java` 以地面坐标登记，`PortStores` 根据 `FlightRoute.Mode` 追加目标箱。开口位置要在本区块内可站立，并避开地灯和线路。中庭的预留空间由 `PortCrates` 按模板名称和旋转落位，与普通房型脚本一同维护。生成时只设置原版箱子的表名与种子。首次取物由原版容器结算。六类五档的 30 张附加表由 `airfreight.py` 生成，路径为 `sdbf:chests/mega/port/<类别>/<1–5>`。再次执行上面的 `--only rooms port` 即可同步表和房型。

首个及中间目标可自由排序，最后一个目标须为围攻或精英战。存档以空港中心和路线在 `FlightRoute.routes()` 中的序号区分实例，路线内按槽位保存进度。调整顺序会改变对应关系。新建支线时同步更新分区说明与坐标，并检查首个接战点、上下层干扰、宽体敌人的落脚通道及最终结算。
