# 开发文档与辅助工具

整合包的设计文档、调查记录、预览素材与离线辅助脚本统一存放在本目录。

## 目录索引

| 目录 | 内容 |
| --- | --- |
| [kubejs](kubejs/) | KubeJS 结构说明、拔刀剑目录、天顶及役刀设计、配方路线与材料清单 |
| [development](development/) | 星界宝石设计与 API、模组调查、修复说明和 Tetra 材料模板 |
| [tools](tools/) | 绘图、模型生成、配方文档生成和离线验证工具 |
| [tools/legacy](tools/legacy/) | 旧版处理工具及未接入游戏的调试片段 |
| [assets](assets/) | 零散辅助图片，包括根目录迁入的 `checkerboard.png` |
| [model-audit](model-audit/report.md) | 拔刀剑模型面数与贴图审计 |
| [model-previews](model-previews/) | 模型预览素材 |
| [asteroid_belt](asteroid_belt/index.md) | 小行星带设计与预览 |
| [relics](relics/index.md) | 古文明遗址、巨构图录、生成规则和各阶段回收物 |
| [world_tree_ecology](world_tree_ecology/index.md) | 世界树生态、珊瑚及性能记录 |
| [world_tree_dungeons](world_tree_dungeons/index.md) | 世界树地牢、建筑细节与路线 |
| [world_tree_small_structures](world_tree_small_structures/index.md) | 世界树小型结构 |
| [archive](archive/README.md) | 历次调查、验证快照与临时工作目录 |
| [maintenance](maintenance/ai-artifact-relocation-2026-10-22.json) | 本次整理的原路径、归档路径及校验记录 |

## 常用文档

- [AI 问答知识包构建与离线检索](tools/ai_builder/README.md) · [设计与验收](development/AI_KNOWLEDGE_DESIGN.md)

- [Tetra 挖掘等级、锤子等级与加工要求](development/挖掘等级重设计-2026-12-09.md)
- [Flywheel 方块重写与静态阴影缓存：优化计划](development/SDBF-Flywheel方块与静态阴影缓存-优化计划-2026-12-31.md)

- [UTF 与 C2MEF 实施报告及 11/08 补丁合并](development/SDBF-UTF与C2MEF实施阶段报告-2026-11-09.md)
- [双端打包指南](tools/server_pack/README.md) · [服务端打包规范](development/SDBF-服务端打包规范.md)
- [服务端物品丢失与麻将崩溃修复（2026-10-24）](development/SDBF-服务端严重问题修复-2026-10-24.md)
- [麻将整场结束后卡住修复（v2）](development/SDBF-麻将整场结束卡住修复-2026-10-24.md)
- [麻将扳手与模型点击设置入口修复（v3）](development/SDBF-麻将设置入口修复-2026-10-24.md)
- [麻将大三元、国士无双等役满成就修复](development/SDBF-麻将役满成就修复-2026-10-24.md)
- [FluxOfTetra 作者反馈文档](development/FluxOfTetra-作者反馈-能量反序列化递归与物品丢失.md)
- [FluxOfTetra HotAI 重复补丁启动故障](development/SDBF-FluxOfTetra-HotAI重复补丁-2026-10-24.md)
- [星门与 Tetra 挖掘崩溃 HotAI 修复](development/SDBF-星门-Tetra-挖掘崩溃修复-2026-10-28.md)
- [禁用 Darker Depths 水晶西瓜充能](development/DarkerDepths-禁用水晶西瓜充能-2026-10-29.md)
- [马娘之魂受伤心情判定的百分比门槛](development/Umapyoi-受伤心情百分比门槛-2026-10-29.md)
- [神话首领传送门的随机维度限制](development/Apotheosis-传送门随机首领维度限制-2026-10-29.md)
- [楚拉克无法拨入的调查记录](development/SGJourney-楚拉克无星门调查-2026-10-30.md)
- [特供模组的出血机制](development/特供模组-出血机制-2026-10-30.md)
- [出血规则调整与更新文件](development/特供模组-出血调整-2026-10-30.md)
- [受伤减伤顺序：护甲前与护甲后（含神话模组）](development/伤害减免顺序-护甲前后-2026-10-30.md)
- [TerraCurio 护甲穿透重复计算修复](development/SenDims-TerraCurio护甲穿透重复修复-2026-10-30.md)
- [TerraCurio 饰品数值调整（蠕虫围巾、冰冻海龟壳、十字项链）](development/TerraCurio-饰品数值调整-2026-10-30.md)
- [Chloride 与 JEI 15.74 的覆盖层兼容修复（HotAI）](development/Chloride-JEI覆盖层HotAI修复-2026-10-30.md)
- [仿铸：坚固守护改为造成击退与魔法抗性（SenDims 新属性）](development/仿铸坚固守护-造成击退属性-2026-10-31.md)
- [SenDims 行动力恢复调整与结构羽毛笔修复](development/SenDims-行动力恢复与结构羽毛笔修复-2026-11-01.md)
- [SGJourney：土卫六与楚拉克找不到星门](development/SGJourney-土卫六与楚拉克星门生成-2026-11-02.md)
- [SA 斩击统一为原生群伤，石中剑/湖中剑剑气上下各 6 格](development/SenDims-SA斩击改为原生群伤与圣剑剑气高度-2026-11-04.md)
- [末地与小行星带神话首领门](kubejs/gateways-end-asteroid-bosses.md)
- [土卫六神话首领与三种传送门珍珠](kubejs/titan-bosses-and-gateways.md)
- [土卫六与深四：传送门奖励、八类首领及宝石池](kubejs/titan-deep4-gateways-gems-2026-11-02.md)
- [Tetra 采掘适配、普通氧气罐提示与树枝状结晶繁殖](kubejs/tetra-mining-oxygen-crystal-2026-11-02.md)
- [难度翻译匹配与分级选择确认](kubejs/difficulty-confirmation-2026-11-02.md)
- [难度系统 N0、N-3～N-7 物品补给子修正与 N-6 以上开关](kubejs/difficulty-supplies-2026-11-04.md)
- [AUI 难度确认输入崩溃修复](development/AUI-难度确认输入崩溃修复-2026-11-02.md)
- [JET / ModernUI 后台字体异常：交接给 JET Agent](development/JET-ModernUI后台字体异常-交接给JETAgent-2026-11-02.md)
- [SkyblockBuilder 客户端闪电崩溃 HotAI 修复](development/SkyblockBuilder-客户端闪电崩溃-HotAI-2026-11-02.md)
- [Thermal 树脂提取机扫描优化（HotAI）](development/Thermal-树脂提取机性能优化-2026-11-02.md)
- [刀名与刀 ID 对照](kubejs/slashblade-list.md)
- [天顶系列设计](kubejs/zenith-series.md)
- [役刀配方依赖图](kubejs/yakuman-recipes.mmd)
- [役刀定义与路线数据](kubejs/yakuman-series.json)
- [万象合金路线设计](kubejs/recipe-research/omni-alloy-route.md)
- [万象合金交互预览](kubejs/recipe-research/omni-alloy-route-preview.html)
- [万象合金专用材料贴图](development/万象合金专用材料贴图-2026-11-03.md)
- [Tetra 龙翼图纸预览崩溃](development/Tetra-龙翼图纸预览崩溃-2026-11-03.md)
- [仪式与基岩破坏者特效设计](development/仪式与基岩破坏者特效设计-2026-11-03.md)
- [星界宝石设计表](development/宝石设计表.md)
- [星界宝石实装与测试说明](development/星界宝石系统-实装与测试说明.md)
- [阶段数值与 Tetra 拔刀剑材料设计](development/数值设计-阶段数值与Tetra拔刀剑-2026-11-17.md)
- [马娘村民交易与 JEI 交易显示](development/马娘村民交易与JEI显示-2026-11-17.md)
- [异格材料设计草案](development/异格材料设计草案-2026-11-17.md)
- [暮色森林流程重做：调查与设计](development/暮色森林流程重做-调查与设计-2026-11-18.md)
- [终焉城堡内容设计：箱子、敌人、掉落与召唤仪式](development/终焉城堡内容设计-2026-11-18.md)
- [暮色森林新流程：数值交接](development/暮色森林新流程-数值交接-2026-11-18.md)
- [暮色森林敌人与首领数值模板](development/暮色森林敌人与首领数值模板-2026-11-18.md)
- [世界树之海实现说明](world_tree_sea_implementation.md)

## 工具入口

以下命令从整合包根目录运行。生成器仍按其原用途更新对应游戏资源，文档和临时输出写入 `docs`。

```text
python -X utf8 docs/tools/validate_omni_alloy.py
python -X utf8 docs/tools/draw_omni_alloy_textures.py
python -X utf8 docs/tools/validate_omni_alloy_textures.py
node docs/tools/test_omni_alloy.cjs
node docs/tools/test_ritual_fx.cjs
python -X utf8 docs/tools/collect_recipe_types.py
python -X utf8 docs/tools/build_recipe_route_design.py
python -X utf8 docs/tools/build_omni_alloy_preview.py
```

根目录原有的 Python 工具现位于 [GIF 帧处理工具](tools/halve_gif_frames.py) 和 [NBT 方块替换工具](tools/replace_nbt_blocks.py)。

Java 堆内存增长采样：启动游戏并进入世界后，双击 [Start-HeapCapture.cmd](tools/heap_growth/Start-HeapCapture.cmd)。先选 `1` 采集低占用基线，继续游玩，内存增长后选 `2`；完整堆快照会暂停游戏并请求一次 GC。两阶段样本按同一 Java 进程保存到 `docs/archive/heap-samples/`，用于比较存活对象和引用关系。也可直接运行 PowerShell 脚本，使用 `-Mode Status` 查看占用，或使用 `-HistogramOnly` 仅采集小型类直方图。完整操作和参数见 [采样说明](tools/heap_growth/README.md)。

## 存放约定

- 新增设计、报告及离线脚本放在上述对应子目录；调查缓存和临时输出放入 `docs/archive/`。
- 游戏加载的 KubeJS 脚本、资源与数据包按原加载结构存放；`AGENTS.md` 和工具配置按其约定位置存放。
- `local/` 中的模组配置、地图数据和自动导出 API 文档由游戏维护。
- `dev_docs/` 中保留原有表格、源画稿、手工提示词和游戏内 Lua 程序；已整理的设计文档和辅助脚本见本索引。
