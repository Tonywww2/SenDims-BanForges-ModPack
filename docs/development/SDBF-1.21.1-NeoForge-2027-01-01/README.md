# 千界万锻升级调查　1.20.1 Forge → 1.21.1 NeoForge

**2027-01-01 UTC · 静态调查**　当前实例为 1.20.1 / Forge 47.4.28。主包仓库 HEAD 为 `5146d93c`，SlashBlade-SenDims 为 `abe1772`。统计取自工作区，包括未提交文件。复核起点为 [2026-11-28 的原始巡检表](../SDBF-1.21.1-CurseForge巡检.tsv)。

**结论**　建议启动隔离测试，保留正式包的 1.20.1 分支。Tetra 7 和重锋 2 已有同版桥接，先用五个文件验证完整模块刀流程。决定整包能否迁移的关键是专服与刀状态、17 个 Tetra 周边项目、热力产线和几个主线引用。此轮未运行客户端、专服或旧存档，也没有把候选文件装进实例。

| 表 | 用法 |
| --- | --- |
| [当前主包，375 项](当前主包.tsv) | 按项目核对旧文件和当前文件、NeoForge 候选与发布日期。筛选「本轮补齐」可看四个新增目标版本。 |
| [缺口与替代，82 项](缺口与替代.tsv) | 按「迁移分类」筛出移植、源码、替代和可先复查的旧补丁。每项附处理建议。 |
| [目标 JAR 声明，26 份](JAR依赖核对.tsv) | 逐件列出实际 modId、版本范围、内嵌文件、链接及 SHA-256。 |
| [上游数据差异，810 条](上游数据差异.tsv) | 筛选「两版 JSON 对比 = 变化」且「本包同路径文件」非空，得到 86 处优先合并点。 |
| [刀条件核对，262 处](刀条件核对.tsv) | 回到 JS 源文件和行号。258 处有新版 request 候选，其他 4 处需单独处理。 |

## 迁移方向更新

- **SJAP Adder 由 SenDims 自研。** 目标版不再等待 Adder 发布。以现有 32 份名刀定义为清单，重做数值、模型与特效，连同 SA、SE、配方、任务和旧 Mixin 一起核对。SJAP 本体仍按 2.0.1 评估。
- **午夜由原创维度替代。** 目标版移除 The Midnight。新维度保留相近的探索定位，另定群系、结构、生物和材料。深三手搓和热力加工都需要三种材料来源。现有 1.20.1 实例维持原状。
- **热力仍在选型。** [热力替代专项调查](热力替代调查.md) 对比了私有移植、GitHub 分支、兼容层和公开替代品。优先试验通用机械：焓能学与 Mekanism。详见 [49 处配方](热力配方对照.tsv)、[161 条旧引用](热力引用对照.tsv)、[21 份结构模板](热力结构引用.tsv) 和 [候选 JAR](热力候选JAR.tsv)。

## 一、恢复旧表与更新结果

按 `mods/` 顶层启用的 JAR 计数，排除停用文件、内嵌依赖和独立 DLC。旧 374 项里，365 项仍能对应当前项目，其中 273 个文件名相同、92 个换过文件。9 个旧项目退出顶层，新增 10 个，合计 375 项。退出顶层包括 HotAI、JEI SlashBlade、JEI Bookmark Group、Mine Team、Pick Up Notifier、SlashBlade Useful Addon、Terra Entity、TerraCurio、UIQuest。部分功能已合并或改变供给方式，不能由文件名消失推断玩法消失。

**原 CurseForge 项目同时带 1.21.1 和 NeoForge 文件标签的有 293/375，约 78.1%。** 平台标注为 257 Release、29 Beta、7 Alpha。旧表为 290/374。扣掉退出的 7 项命中，加上在用项目新增的 4 项、全新项目中的 6 项，得到 293。其余在用项目中 97 项首选链接变化，186 项沿用原链接。文件覆盖率不能换算成完成进度或启动成功率。

| 旧表缺项 | 本轮确认 | 影响 |
| --- | --- | --- |
| [Tetra](https://www.curseforge.com/minecraft/mc-mods/tetra/files/10756149) | 7.0.0 Release | 优先验证原有锻造数据，暂时放下更换整个工具系统的方案。 |
| [SlashBladeTetra](https://www.curseforge.com/minecraft/mc-mods/slashbladetetra/files/10776020) | 1.0.18.1-7.0.0-2.2.3-alpha2 | 有原作者桥接，须单独补表达式库。 |
| [Ad Astra: Rocketed](https://www.curseforge.com/minecraft/mc-mods/ad-astra-rocketed/files/10297056) | 1.1.1 Release | 声明依赖 [Ad Astra ≥1.16.26](https://www.curseforge.com/minecraft/mc-mods/ad-astra/files/8874894)。回归 T5–T7 配方、发射与阶段限制。 |
| [Umapyoi Addon Pack](https://www.curseforge.com/minecraft/mc-mods/umapyoi-addon-pack/files/10506164) | 1.1.17 Release | 要求 Umapyoi ≥1.13.0-1.21.1，可配 [1.13.2](https://www.curseforge.com/minecraft/mc-mods/umapyoi/files/10506128) 验证。 |

新增 10 项里，汇流、Botania Shader Compat、Drop-Down Keybindings、GGTU、HPSlib、JEI TofuCraft 有目标文件。其余为 JEI Broken Blade Fix、MesdagPortLib、Simple Login 和 Tetra Insight。

| 原项目未直接命中的 82 项 | 项数 | 下一步 |
| --- | ---: | --- |
| 作者另发 | 4 | [YUNG’s API](https://www.curseforge.com/minecraft/mc-mods/yungs-api-neoforge/files/8894736)、[Traveler’s Titles](https://www.curseforge.com/minecraft/mc-mods/travelers-titles-neoforge/files/6294123)、[TerraBlender](https://www.curseforge.com/minecraft/mc-mods/terrablender-neoforge/files/6054947)、[YSM](https://modrinth.com/mod/yes-steve-model/version/HZWaR0LY)。应按依赖版本选文件。 |
| 替代候选 | 23 | 含同系项目、移植和功能相近方案。原表沿用的线索单列为「旧表待复核」。 |
| 源码线索 | 7 | 天境 Redux 及六个热力相关顶层项目。未计入现成文件。 |
| 复查是否仍需要 | 10 | 先看新依赖树或复现原问题，例如回迁库、旧加载优化、冻结修复。 |
| 已定自研 | 2 | SJAP Adder 在 SenDims 重做，午夜由原创维度替代。 |
| 移植或改流程 | 36 | 可按实际使用量合并处理，17 个 Tetra 相关项目在内。 |

## 二、建议先验证的版本组合

用 Java 21 和干净的 1.21.1 实例。五件套内部声明的共同下限是 **NeoForge 21.1.238**。合入同版汇流后至少 **21.1.265**。建议第一轮就以 [NeoForge 21.1.269](https://maven.neoforged.net/releases/net/neoforged/neoforge/maven-metadata.xml) 为测试候选，便于后续加模块。这个选版仍须试跑。本机现有 `NeoMotionsTest21` 用的是 21.1.255，低于汇流要求。

| 文件 | 已核实的约束 |
| --- | --- |
| [mutil 7.0.1](https://www.curseforge.com/minecraft/mc-mods/mutil/files/10368130) | NeoForge ≥21.1.176。 |
| [Tetra 7.0.0](https://www.curseforge.com/minecraft/mc-mods/tetra/files/10756149) | 2026-12-31 UTC 正式发布。mutil ≥7.0.0，Curios 为可选项。 |
| [SlashBlade Resharped 2.2.3](https://www.curseforge.com/minecraft/mc-mods/slashblade-resharped/files/10413139) | NeoForge ≥21.1.228，实际版本字符串为 `2.2.3-1.21.1`。 |
| [YiRanExpressionLib 1.0.0 universal](https://jitpack.io/com/github/yiran1457/YiRanExpressionLib/1.0.0-universal/YiRanExpressionLib-1.0.0-universal-universal.jar) | 库自身有 NeoForge 声明，要求 ≥21.1.233。两个端都要有该 modId。 |
| [SlashBladeTetra alpha2](https://www.curseforge.com/minecraft/mc-mods/slashbladetetra/files/10776020) | 2026-12-31 16:42 UTC，晚于 alpha。硬依赖上述四项和 NeoForge ≥21.1.238。未内嵌表达式库。 |

本包的 `mods/SlashBladeTetra-1.0.18.1-6.9.0-1.9.68.jar` 内已有 `META-INF/jarjar/YiRanExpressionLib-1.0.0-universal-universal.jar`。它与 [作者构建脚本](https://github.com/yiran1457/SlashBladeTetra/blob/1.21.1-neoforge/build.gradle.kts) 对应的 JitPack 文件 SHA-256 一致，详见 JAR 表。隔离实验可单独使用这个库。不能连旧 Forge 桥接外壳一起放入，也不能在正式打包时假定平台会自动补齐站外依赖。见 [桥接依赖声明](https://github.com/yiran1457/SlashBladeTetra/blob/1.21.1-neoforge/src/main/templates/META-INF/neoforge.mods.toml) 和 [变更记录](https://github.com/yiran1457/SlashBladeTetra/blob/1.21.1-neoforge/gradle/changelog-en.properties)。

第二批加 [sbr_core 1.7.2](https://www.curseforge.com/minecraft/mc-mods/mrqx-s-slashblade-core/files/10734203)、[SJAP 2.0.1](https://www.curseforge.com/minecraft/mc-mods/sjap/files/10443434)、[Legend Relic Lib 1.5.3-fix](https://www.curseforge.com/minecraft/mc-mods/legendreliclib/files/10500542)、[JEI 19.76.1.484](https://www.curseforge.com/minecraft/mc-mods/jei/files/9882346)。桥接的九个 Mixin 目标类在原生组合中均能找到。运行时注入、客户端渲染与专服类加载待验。

## 三、Tetra 与拔刀剑的实际改动

### 上游文件和本包覆盖

逐项解析 Tetra 6.9.0 → 7.0.0、SBT 本包版 → alpha2、重锋 1.9.68 → 2.2.3、SJAP 1.2.16 → 2.0.1 的选定 JSON。以路径对齐，按解析后的 JSON 值比较，忽略排版和对象键顺序。下表最后一列只统计新旧上游有同路径且内容发生变化、本包同时有同路径静态文件的部分。脚本动态生成的文件另算。

| 数据 | 旧版 / 新版 | 同路径内容变化 | 本包同时覆盖 |
| --- | ---: | ---: | ---: |
| Tetra 模块 | 78 / 79 | 70 | 53 |
| Tetra 材料 | 66 / 87 | 44 | 26 |
| Tetra 图纸 | 342 / 365 | 9 | 1 |
| Tetra 强化 | 129 / 160 | 51 | 1 |
| SBT 模块 | 7 / 7 | 4 | 3 |
| SBT 图纸、强化 | 18 / 18 | 0 | 0 |
| 重锋名刀 | 26 / 26 | 0 | 0 |
| SJAP 名刀 | 30 / 29 | 2 | 2 |

先保留本包的材料平衡，逐项合并新版属性和条件。Tetra 自有的 `modules`、`materials`、`schematics`、`improvements` 以及重锋的 `named_blades` 均保留复数形式。避免对整个数据包做全局单数化。

- [刀身](../../../kubejs/data/tetra/modules/slashblade/blade/blade.json)、脆刃和魂刃都用 `sdbf_edge` 上下文及 `forge:entity_reach`。alpha2 模块改成 `minecraft:player.entity_interaction_range`。本包刀身值为 2.5，新版上游样例为 1，应保留本包设计值再验实际距离。桥接的替换规则也由 `predicate.tag` 改为 `predicate.items` 加 `#` 标签。
- [材料生成器](../../../kubejs/server_scripts/tetra/tetra_builder.js) 仍写 `tags/items`，需迁到 `tags/item`。保留 `tetra:materials/...`。逐阶段核对三项主属性、刃部差值、锤等级与挖掘等级，尤其是 `sdbf:chlorophyte`、`sdbf:jungle`、`sdbf:luminite`。
- [注魂脚本](../../../kubejs/server_scripts/tetra/blade_soul.js) 遍历完整 SA 注册表，单独给 `slashblade_sendims:explosive_dawn_ammo` 配 0.5 距离和 30 穿甲。新 [SlashBladeSoulRegistry](https://github.com/yiran1457/SlashBladeTetra/blob/1.21.1-neoforge/src/main/java/net/yiran/sbtetra/module/SlashBladeSoulRegistry.java) 使用重锋自身延迟注册器的条目生成变体和产出。SenDims 的 `registeries/SBSDSlashArtRegistry.java` 独立注册了 32 个 SA。需确认其他模组注册的 SA 都能获得配套图纸与产出。测试原版 SA 与自定义 SA，核对四球注魂、重登和换刀后的加成。
- 210 份包内名刀 JSON 中，34 份在 `last_smith`、32 份在 `sjap_adder`。重锋保留同名目录并不能解决缺失的 SA、SE 与素材。SJAP 新包仍有泰拉刃资源和键名，但缺少旧路径 `terra_blade.json`。本包的 [泰拉刃定义](../../../kubejs/data/slashblade_addon/slashblade/named_blades/terra_blade.json) 还需迁移加载条件，实测 `blistering_terra_swords`、`mana_burst`、`mana_repair`。从 `sdbf:terra_blade_s3` 接到 S4 小行星带、S5 土卫六和天顶配方。

### 17 个周边项目和 DLC3

以下按当前主包的功能分组，原项目索引均未确认 NeoForge 1.21.1 文件。未命中也可能有测试包、独立分支或上游已覆盖的功能。参见 [缺口表](缺口与替代.tsv) 的 Tetra 分组。

| 顺序 | 项目 | 验证重点 |
| --- | --- | --- |
| 先验数值 | Tetra Attribute Rebalancing、Tetra Material Overhaul、TetraModify Core | 伤害、耐久、材料与共享扩展 API。先建立没有附属时的上游基线。 |
| 先验装备 | GeoTetraArmor、Geo Tetra Armor PneumaticCraft、FluxOfTetra、SlashBladeTetra HF | 模块化护甲、气压与能量持久化、高频刀交换。GeoTetraArmor 在本包 38 份数据 JSON 中有命名空间引用。 |
| 再验成长 | DisModuleEnchantment、GrindstoneHoning、TetraExtend Enchant、TetraInherit Enchant、TetraInherit Improvement | 记录拆换、精磨、继承前后属性和消耗，排查重复继承或丢失。 |
| 最后补内容和显示 | ExtraHoloPage、JEI Tetra、Tetra Insight、Tetra Addition、Tetracelium | 分别核对全息卷轴、配方显示、隐藏加成、材料和模块。alpha2 的变更记录移除了 ExtraHoloPage、CialloBlade 和 The Last Smith 旧联动。 |

[DLC3 千机重构](../../../SDBF-DLC3-Tetra/README.md) 另有 85 份 Java 源码和独立的内容包。其 [AE Tetra](https://www.curseforge.com/minecraft/mc-mods/ae-tetra)、[Tetra JS](https://www.curseforge.com/minecraft/mc-mods/tetrajs)、[GeoTetraItem](https://www.curseforge.com/minecraft/mc-mods/geotetraitem) 原项目也未查到匹配文件。先用关闭 DLC 的主包验收，再验证模块化饰品注册、AE 磁盘、槽位同步与重登。三项未计入主包 17 项或 375 个 JAR。

## 四、SlashBlade JS 可以先试原生配方路径

[SlashBlade JS](https://www.curseforge.com/minecraft/mc-mods/slashblade-js/files/all) 当前为 1.1.5，未查到同项目目标文件。主包 23 个脚本有 173 处配方接口调用。新版重锋实物的 `data/slashblade/recipe/` 有 22 个 `slashblade:shaped_blade` 和 3 个 `slashblade:proudsoul` 样例，分别对应本包 169 处有序配方与 4 处耀魂配方，可先试用原生 JSON 或 KubeJS 的自定义配方入口。先核验匹配与输出继承语义，再决定需要保留的 JS 绑定。

- 在 [国士无双配方](../../../kubejs/server_scripts/recipes/mahjong.js) 的 69 行，目标 `request` 可按 `{"name":"slashblade:nameless_lone","kill":2500,"proud_soul":4000,"refine":25}` 试配。该对象放在 `type = slashblade:blade` 的材料内，保留 `items` 和目标刀 `blade`。输出物品使用 `result.id`。参考重锋 `agito.json`、`fox_black.json` 和 `RequestDefinition` 的 Codec。
- 262 个条件构造点中有 258 个给出了 [字段转换草案](刀条件核对.tsv)。其中三处 `scavenger` 按新定义转换。另三处在 `s4_overworld.js:135`、`s5_glacio.js:67`、`zenith.js:919`，需要调用方的参数。最后一处 [小行星带配方](../../../kubejs/server_scripts/recipes/s4_asteroid_belt.js) 第 104 行为 `sdbf:kamuy_fire_s4` 的前置刀「神威·无」要求 `apotheosis:bane_of_illagers`（灾厄村民杀手 X）。目标 1.6.4 留有译名，未找到附魔定义。先决定如何保留这个门槛，切勿直接删除。
- `enchantments` 元素用 `id` 与 `lvl`，`sword_type` 使用数组。另测 `s2_forest.js:94` 的空条件和同文件的断刀、封印组合。多刀继承用 [天顶·裂空](../../../kubejs/server_scripts/recipes/zenith.js) 验证五刀投入后的杀敌、耀魂、锻造和附魔。构造点、脚本调用数与运行时实际配方数分开统计。
- [神化 8.9.1](https://www.curseforge.com/minecraft/mc-mods/apotheosis/files/10463756) 需配 [Apothic Attributes 2.11.0](https://www.curseforge.com/minecraft/mc-mods/apothic-attributes/files/9006294) 与 [Placebo 9.9.4](https://www.curseforge.com/minecraft/mc-mods/placebo/files/9153039)。保留旧玩法还要补 [Apothic Enchanting 1.6.4](https://www.curseforge.com/minecraft/mc-mods/apothic-enchanting/files/9095862) 和 [Apothic Spawners 1.4.1](https://www.curseforge.com/minecraft/mc-mods/apothic-spawners/files/10744833)。已核实 `apothic_enchanting:scavenger`、`apothic_enchanting:life_mending`、`apothic_spawners:capturing` 的数据文件。另查 [刀附魔标签](../../../kubejs/data/tetra/tags/enchantment/additions/slashblade.json) 的 `knowledge` 与目标 `knowledge_of_the_ages`，穿甲检查 `attributeslib:armor_pierce` 到 `apothic_attributes:armor_pierce` 的数值和运算方式。

## 五、跨模组兼容与主线

### 汇流与任务

[汇流 1.2.16](https://www.curseforge.com/minecraft/mc-mods/confluence/files/10650802) 硬需 NeoForge ≥21.1.265、Curios ≥9.6.0+1.21.1 和 GeckoLib ≥4.8.4。建议先配 [Curios 9.6.1](https://www.curseforge.com/minecraft/mc-mods/curios/files/9806453) 和 [GeckoLib 4.9.6](https://www.curseforge.com/minecraft/mc-mods/geckolib/files/9939003)。目标 JAR 内嵌 TerraCurio 1.3.4、TerraFurniture 1.3.0、ParticleStorm 1.8.2 等。避免再放独立旧版饰品库。当前 MesdagPortLib 是向 1.20.1 回迁用的依赖，原生版汇流未声明它。SenDims 中有 66 个汇流相关的 Mixin 声明，需重新验证治疗、洞穴和首领阶段。

[FTB Quests 2101.1.42](https://www.curseforge.com/minecraft/mc-mods/ftb-quests-forge/files/10412788) 要求 Architectury ≥13.0.11、FTB Library ≥2101.1.41、FTB Teams ≥2101.1.9。主包 32 个章节中有 6 个含 `ForgeCaps`。优先测任务物品状态匹配、前置依赖与放置、破坏等附加任务类型。

### 植物魔法有两条路径，AE2 联动必须一起选

| 方案 | 已知约束 | 应验证的内容 |
| --- | --- | --- |
| 官方 [1.21.1 开发快照](https://github.com/VazkiiMods/Botania/actions/runs/50509703797) + [Applied Botanics 1.6.0-alpha.3](https://www.curseforge.com/minecraft/mc-mods/applied-botanics-addon/files/8298277) | 本机 Botania-Shader-Compat 工程记录测过 457-SNAPSHOT 的光影。AppBot 要求 `botania [454-SNAPSHOT,)`、AE2 ≥19.2.17。 | 版本号有机会匹配，仍要验证官方快照的实际接口、供应方式及 AE 魔力网络。 |
| [Revived 3.0.13](https://www.curseforge.com/minecraft/mc-mods/botania-revived/files/10748863) + [Applied Botanical Machinery 1.1.2](https://www.curseforge.com/minecraft/mc-mods/applied-botanical-machinery/files/10039478) | 后者要求 `botania [2.0.1,100)`、[AE2 ≥19.2.18](https://www.curseforge.com/minecraft/mc-mods/applied-energistics-2/files/9676922)、[LibX ≥1.21.1-6.0.15](https://www.curseforge.com/minecraft/mc-mods/libx/files/8813062)。Revived 需 [Patchouli 93+](https://www.curseforge.com/minecraft/mc-mods/patchouli/files/7730942)。 | 先试这组公开文件。复核新增机械、自动化和魔力转移对阶段的影响。LibX 这版为 Alpha。 |

**Revived 3.0.13 与原 AppBot 的版本范围冲突**，Java API 包名也有差异。Applied Botanical Machinery 已声明 `appbot`，不能再叠加原 AppBot。替换后 [tech_1.snbt](../../../config/ftbquests/quests/chapters/tech_1.snbt) 第 3523 行任务 `3F74C682423956CE` 的 `appbot:mana_cell_housing` 应改查 `appliedbotanicalmachinery:mana_cell_housing`。本次只记录建议，未改任务。

### 热力与维度

六个热力相关顶层项目在原 CF 索引均未命中。Devoney8420 有 [CoFHCore](https://github.com/Devoney8420/CoFHCore1.21.1/blob/port/neoforge-1.21.1/gradle.properties)、[Thermal Core](https://github.com/Devoney8420/ThermalCore/blob/port/neoforge-1.21.1/gradle.properties)、[Foundation](https://github.com/Devoney8420/ThermalFoundation/blob/port/neoforge-1.21.1/gradle.properties)、[Expansion](https://github.com/Devoney8420/ThermalExpansion/blob/NeoForge-1.21.1/gradle.properties)、[Cultivation](https://github.com/Devoney8420/ThermalCultivation1.21.1/blob/Neoforge-1.21.1/gradle.properties)、[Dynamics](https://github.com/Devoney8420/ThermalDynamics/blob/port/neoforge-1.21.1/gradle.properties)、[Integration](https://github.com/Devoney8420/ThermalIntegration/blob/NeoForge-1.21.1/gradle.properties) 七个源码工程，开发基线 21.1.267。构建、运行、[上游分发条件](https://github.com/CoFH/ThermalExpansion#you-cannot) 和 KubeJS Thermal、Thermal And Space 配套均待核。暂不把这些分支计作可随包交付的方案。

主包有 37 个 JS、115 个数据 JSON、5 个任务章节直接出现 `thermal:`。再合并 `recipes.thermal.` 入口，共涉及 42 个 JS。11 个 JS 有 23 处 KubeJS Thermal 专用调用，分别是感应炉 14、磨粉机 7、精炼机 1、压缩燃料 1，含动态批量生成。先验证 [钢、熔融耀魂和精炼](../../../kubejs/server_scripts/recipes/general.js) 及 [批量加工](../../../kubejs/server_scripts/recipes/tech/thermal_blasting.js)。若需更换机器，先列出钢、树脂、粉末、流体、能耗及副产物对照，再决定设备替代。

| 检查点 | 本包触发处 | 结论 |
| --- | --- | --- |
| 深一 | [spawn_portal.js 第 44 行](../../../kubejs/server_scripts/custom_spawn/spawn_portal.js) | [Biome Makeover 第三方 1.1.0](https://www.curseforge.com/minecraft/mc-mods/biome-makeover-unofficial-neoforge-port/files/10541349) 保留 `biomemakeover:cracked_bricks` 的方块资源、配方和掉落。实测放置和识别，配 Architectury ≥13.0.11。 |
| S2 天境 | [s2_aether.js 第 19–27 行](../../../kubejs/server_scripts/recipes/s2_aether.js) | `integrateddynamics:cable` 直接用 `ancient_aether:aerogel_glass`。[Ancient Aether](https://www.curseforge.com/minecraft/mc-mods/ancient-aether) 未确认目标文件，需同阶段来源。 |
| 深二 | 同一门脚本第 65 行和 [s2_tetras.js](../../../kubejs/server_scripts/tetra/s2_tetras.js) | [Redux 源码](https://github.com/Zepalesque/The-Aether-Redux/tree/0bf577f9e509ad00faf10aa376a65ca8af53e9b1) 仍有 [sentry_base 配方](https://github.com/Zepalesque/The-Aether-Redux/blob/0bf577f9e509ad00faf10aa376a65ca8af53e9b1/src/generated/resources/data/aether_redux/recipe/sentry_base.json)，尚未确认发行版。门框外还有七种材料，优先查 `blightbunny_fang`、`sentry_chip`、`lightroot_clump`。 |
| 深三 | [s3_deep_realm_3.js 第 7–36 行](../../../kubejs/server_scripts/recipes/s3_deep_realm_3.js) | 炉渣锭的手搓与热力加工都要 [午夜](https://www.curseforge.com/minecraft/mc-mods/the-midnight) 的 `dark_pearl`、`tenebrum_ingot`、`virilux`。三项改由自研维度供给，任务和结构一起重做。 |
| 高阶刀与终局 | [天顶](../../../kubejs/server_scripts/recipes/zenith.js)、[万象合金](../../../kubejs/server_scripts/recipes/s5_omni_alloy.js) | [The Last Smith](https://www.curseforge.com/minecraft/mc-mods/the-last-smith)、[SJAP Adder](https://www.curseforge.com/minecraft/mc-mods/slashblade-japanese-addon-pack-adder) 的原项目仍未确认目标文件。分别在 30、18 个脚本中出现。Adder 由 SenDims 接管，The Last Smith 仍待处理。需要核对名刀、武器技能、盖亚锭、纯净雏菊和 NASA 工作台。 |

## 六、工程量和验证顺序

- `SlashBlade-SenDims` 1.2.5 的 `src/main/java` 有 1,186 个 Java 文件，`src/pack/java` 有 106 个。`slashblade_sendims.mixins.json` 声明 365 个通用、243 个客户端 Mixin。插件会按条件跳过一部分。`pack-mixins.gradle` 直接依赖 Prism 的 47.4.28 运行环境、SRG 名和嵌套库，不能沿用这份编译路径。优先复核 27 个使用 `ItemSlashBlade.BLADESTATE` 的文件、伤害事件和 4 个使用 `SimpleChannel` 的文件。可对照同级工程 `SlashBlade_NeoMotions` 的 `BladePlatform.java`。现用 ReClient 0.3.0 锁重锋 1.9.68，两个工程功能不同。
- 主包有 195 个脚本，34 个用 `Java.loadClass`。40 处 `ServerEvents.highPriorityData` 需对应 [KubeJS 7](https://kubejs.com/wiki/other/major-updates/7.0/) 目标 [2101.7.2-build.381](https://www.curseforge.com/minecraft/mc-mods/kubejs/files/9396059) 的 `generateData` 和明确的生成阶段。先核 `after_mods`、`last` 生成顺序及重载覆盖。刀、宝石、任务展示和匹配按 [NeoForge 数据组件](https://docs.neoforged.net/docs/1.21.1/items/datacomponents/) 逐项转换。
- `kubejs/data` 下有 3,059 份文件涉及原版目录名调整，含结构 2,285、战利品 511、进度 72、配方 54、方块/流体/物品/实体类型标签 137。另有 69 份 `data/<命名空间>/forge/` 文件，需按目标注册机制复核。原版目录与模组自定义目录分开处理，结构文件也要在新世界验证方块状态和方块实体。

| 顺序 | 通过条件 | 失败时先检查 |
| --- | --- | --- |
| 1　原生组合 | 五件套能分别加载客户端与专服。两端完成造刀、换件、交换器存取、注魂、萃魂、重登。 | 缺库、配方候选、专服误载客户端类、物品数据组件。 |
| 2　最小主线 | 白鞘、耀魂、带三项数值门槛的名刀、断刀与封印、五刀天顶按原规则匹配并继承。 | 先比较新版原生行为，再决定是否保留 `SbtDedicatedGuard`、`SbtDedicatedIngredientMixin` 等旧补丁。 |
| 3　特供与材料 | 现有 SenDims 工程验证一个自定义 SA、一个阶段材料、模块刀耐久、伤害和宝石。附魔萃魂保留 1000 击杀底线，预览无实扣，确认只扣一次。 | 核 `MixinEnchantedSoulExtractionSchematic`、`SlashBladeStateMixin`、`BladeDefinitionMigration`，比较普通刀、模块刀和不可破坏刀。 |
| 4　逐段加回 | 新世界走通天境、深一至深四、太空、热力替代工序、任务与终局。最后单独加 DLC3。 | 保存日志、抽查配方和模型缺失，逐段安排客户端与专服复测。旧档兼容仅在独立副本另验。 |

## 调查口径

1. 对照原始 TSV、当前 `META-INF/mods.toml`、Prism `mods/.index` 及文件名。原始表用于识别项目，未复用旧版文件指纹作为新版证据。三个没有可直接读取 ID 的库或加载补丁保留空 ID，未用文件名伪造。旧表与本轮输出分开保存。
2. 使用 [CFWidget](https://api.cfwidget.com/289712) 按 CurseForge 项目编号查询，按文件同时含 `1.21.1` 和 `NeoForge` 两个标签筛选，取上传日期最新的条目，保留其原始发布标签。链接均回到具体项目或文件。补查 Modrinth、作者仓库及部分备用方案。索引可能滞后，未命中仅代表当前证据范围。候选可能是 Alpha、Beta 或有特殊依赖。以 [SBT 索引](https://api.cfwidget.com/1294523) 和 JAR 声明为例，项目页的简略关系不能列全所有必装库。
3. 依赖表记录 25 个从 ForgeCDN 读取的目标文件与当前包里的一个嵌套库，已检查 ZIP 完整性和 SHA-256。其中 21 个是主包原项目候选，另外四个是替代或拆分模块。此表没有递归展开全部依赖。单独补查的第三方 Biome Makeover 未列入这 26 份哈希。
4. 引用数按 `namespace:id` 静态文本命中的文件计，扫描 `kubejs/*_scripts/**/*.js`、`kubejs/data/**/*.json`、`config/ftbquests/quests/chapters/*.snbt`。同一文件只计一次。`thermal_foundation` 另计 `thermal` 命名空间。注释、图标也可能命中，动态拼接、Java 调用、NBT 结构和 Mixin 不在此统计中。零引用仍可能存在运行时硬依赖。
5. 数据差异表覆盖 Tetra 与 SBT 的材料、模块、图纸、强化、等级、联动、动作、替换规则及重锋与 SJAP 名刀。刀条件表只提取现有请求构造器，保留原表达式和位置。未写入可加载配方，未改变正式包、模组源码、配置或存档。
