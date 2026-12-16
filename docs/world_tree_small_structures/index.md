# 深境二层：小型结构

## 原生 Boss 刷怪笼（2026-10-05）

小型结构 0–1 个；三类地牢 1–3 个，设计平均约 2 个。直接使用 Apotheosis 默认 Boss 刷怪笼，位置避开窄桥、楼梯与门口，并为较大 Boss 保留净空。[放置清单与验证](C:/Users/Tony/AppData/Roaming/PrismLauncher/instances/SenDimsBanForges/minecraft/docs/world_tree_dungeons/boss_spawners.md)。

## 屋顶、立体布局与水密修复（2026-10-05）

屋顶加厚并加入斗拱；枯心入口扩大屋檐、缩小井道；观察站密封接缝并增加科技外饰。三类地牢均有三层主路线，研究核心增加上层回廊。信息牌由 64 减至 12，移除绳圈；断桥选择低枝并检查叶片净空。

详情与新版预览：[建筑修复记录](C:/Users/Tony/AppData/Roaming/PrismLauncher/instances/SenDimsBanForges/minecraft/docs/world_tree_dungeons/architecture.md)。

## 自然木色与室内装饰更新（2026-10-05）

红色框边活木板/苔活木板已从所有模板移除，改为深褐色古橡木与们瑞欧木板的连贯木框。加入木板嵌条、编织垫、石质边带、苔痕、壁架、盆栽、附墙藤蔓和实验室管线面板；实验室铁板外壳、箱子、英文警句板及战斗参数保留。九类结构自然生成和通行/实际出怪检查通过。

详情与新版剖面：[室内装饰更新](C:/Users/Tony/AppData/Roaming/PrismLauncher/instances/SenDimsBanForges/minecraft/docs/world_tree_dungeons/interiors.md)。

维度 ID：`sdbf:deep_realm_level_2`。

目前保留五类小型结构，每类有完好、残损、茂盛三种变体，共 15 个生效模板。每个结构只有一个战利品箱；圣龛和旧渡口的茂盛变体将箱子放在隐藏研究室内。

实验室外墙、顶板和外侧底板使用 `quark:iron_plate`，保留深色观察窗、铜制采样管、树脂样品罐和研究记录。沉水采样舱在初始生成时密封且干燥；进入时需要先关闭上舱口、用桶排空夹层积水，再开启下舱口。

## 旧版总览

下图保留历史版本的六类结构。断藤桥已移除。现行的树冠瞭望台选址见[选址记录](../relics/siting.md)。

![六类小型结构](C:/Users/Tony/AppData/Roaming/PrismLauncher/instances/SenDimsBanForges/minecraft/docs/world_tree_small_structures/previews/overview.png)

## 单张预览与剖面

这些图直接读取实际生成用的 NBT 和当前安装的方块模型、纹理；属于静态模板模型渲染，不是游戏内光影截图。箱子和流体采用简化显示；警句板模型来自真实资源，英文文字需要在游戏内查看。去顶剖面仅用于检查，实际模板保留屋顶及舱壁。支撑桩在世界生成时继续向下接到真实地形或粗树杈。

### 01 树脂采集站

15 × 17 格，粗根附近的小型采集棚，包含自然渗出树脂槽、沉淀盆、试管台和采样记录。

![树脂采集站](C:/Users/Tony/AppData/Roaming/PrismLauncher/instances/SenDimsBanForges/minecraft/docs/world_tree_small_structures/previews/01_resin_collection_station.png)

### 02 悬枝瞭望亭

13 × 13 格，四角木桩接入真实粗枝，平台设有风向记录、木梯和阁楼旅行物资箱。

![悬枝瞭望亭](C:/Users/Tony/AppData/Roaming/PrismLauncher/instances/SenDimsBanForges/minecraft/docs/world_tree_small_structures/previews/02_canopy_lookout.png)

### 03 根隙圣龛

17 × 21 格，苔石拱、根系、微光祭坛和台阶。部分变体在祭坛后面藏有检修口，可进入地下树脂研究室。

![根隙圣龛](C:/Users/Tony/AppData/Roaming/PrismLauncher/instances/SenDimsBanForges/minecraft/docs/world_tree_small_structures/previews/03_root_shrine.png)

### 04 苇海旧渡口

21 × 27 格，岸侧仓棚、木栈桥和方块搭建的搁浅小舟。部分变体在仓棚下面隐藏研究室和旧运输记录。

![苇海旧渡口](C:/Users/Tony/AppData/Roaming/PrismLauncher/instances/SenDimsBanForges/minecraft/docs/world_tree_small_structures/previews/04_old_reed_landing.png)

### 05 沉水采样舱

15 × 19 格，海底铁板玻璃舱，保留铜制采样管、双层舱口和树脂压力实验记录。不同变体有修补观察窗、损坏外部管线或水生附着植物，舱壁保持密封。

![沉水采样舱](C:/Users/Tony/AppData/Roaming/PrismLauncher/instances/SenDimsBanForges/minecraft/docs/world_tree_small_structures/previews/05_submerged_sampling_capsule.png)

## 战利品

- 旅行箱：食物、照明、箭、线、们瑞欧浆果和少量晶体等。
- 采样箱：树脂桶、空瓶、纸、铜锭、普通空白变量卡和少量材料。
- 水下箱：鱼、海晶碎片、海灯、鳞甲和实验样品等。
- 研究箱：们瑞欧晶体、少量晶体块、红石、青铜和带正文的研究日志。
- 部分箱子抽取破碎的耀魂、`nuclearcraft:steel_ingot` 钢锭、Quark 木炭块或逻辑线缆；碱晶体各种粉末只在研究/水下主题箱中出现。
- 全部新增战利品表均无附魔书。
- 神秘碱晶体：碱晶体样品池权重 **1 / 131**，每次固定 **1 枚**；样品池又只在部分箱子中抽取。其余粉末数量 1–3。此调整作用于新结构的箱子战利品。

## 数据与源码

- 模板：`kubejs/data/sdbf/structures/world_tree/`。
- 结构定义：`kubejs/data/sdbf/worldgen/structure/world_tree/`。
- 稀疏随机分布：`kubejs/data/sdbf/worldgen/structure_set/world_tree/`，地表和冠层间距 17 区块，水域间距 16 区块；候选点仍须通过实际地形、树杈与空间检查。
- 战利品：`kubejs/data/sdbf/loot_tables/chests/world_tree/`。
- 正式源码位于 SlashBlade-SenDims 的 `worldgen/WorldTreeSmallStructure.java`。工位、地面嵌条与模板重建由 [遗址生成器](../tools/relics/generate.py) 维护。

瞭望台会先确定四个实木落脚点，再按整座建筑范围内的树冠高度选定平台。支桩最长向下延伸 32 格。找不到稳固支撑、无遮挡的楼面或足够开阔的视线时会放弃这个候选点。
