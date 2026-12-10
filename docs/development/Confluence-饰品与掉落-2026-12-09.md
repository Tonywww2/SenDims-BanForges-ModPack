# Confluence 接入：饰品与掉落（P5）

2026-12-09。Confluence 接入方案 P5 的饰品部分：TerraCurio（TC）掉落、饰品数值、翅膀与飞翔之魂、星力手环与魔力花的配方。

## 1. TC 掉落

- 装了 Confluence 后，TC 内置的 67 个掉落修改器都带「没装 Confluence 才生效」的条件，全部停用。作者决定不恢复，保持停用。
- 主包旧的 35 张 TC 覆盖表（`kubejs/data/terra_curio/loot_tables/with/`）随之失效，作者决定删除。
- 改为覆盖 Confluence 往原版掉落表里加饰品的表（`kubejs/data/confluence/loot_tables/with/`），按主包旧表的规则调整：生物掉落要求玩家亲手击杀（直接伤害来源是玩家）；战斗类饰品沿用主包旧表对同一件饰品的概率，信息类不变。

| 来源 | 饰品 | Confluence 原值 | 调整后 |
| --- | --- | --- | --- |
| 僵尸 | 镣铐 | 2% | 0.1%，玩家亲手击杀 |
| 僵尸猪灵 | 能量棒 | 2% | 1%，玩家亲手击杀 |
| 凋灵骷髅 | 圣水 | 6%，玩家击杀 | 0.5%，玩家亲手击杀 |
| 史莱姆 | 指南针 | 2% | 2%，玩家亲手击杀 |
| 沉船（补给、宝藏）、水下遗迹（大、小） | 海啸瓶、鞋带束头、脚蹼、旗鱼靴、水上漂靴，每箱抽 1 件 | 每箱必出 | 每箱 30% |

- 不变、没有覆盖的：远古守卫者的手钻（必掉，玩家击杀）、沙漠神殿（每箱 30%）、丛林神庙（每箱 25%）、要塞（每箱 25%）。
- Confluence 自己的怪物掉落表（`kubejs/data/confluence/loot_tables/entities/`，62 张）按同一规则调整：怪物的饰品掉落都要求玩家亲手击杀；概率只降不升，旧表没有的战斗类饰品封顶 1%；宝箱怪（每只必出 1 件）只加击杀条件；服装商、向导巫毒娃娃不加限制（巫毒恶魔常死在岩浆里，娃娃是召唤首领必需的），巫毒恶魔的表因此不用覆盖。
  - 李小骷髅黑腰带 8.3% → 0.5%；熔岩蝙蝠岩浆石 2% → 0.5%，地狱蝙蝠 0.67% → 0.5%；黄蜂、苔藓黄蜂牛黄 1% → 0.5%；冰雪陆龟冰冻海龟壳 2% → 1%；地牢里 8 种骷髅类怪的杀怪计数器 1% → 0.5%。
  - 火焰小鬼不再掉黑曜石玫瑰（作者决定）。
  - 其余只加击杀条件，概率不变。

## 2. 饰品

- 全部保留，包括召唤、哨兵、悠悠球、魂系的饰品和配方（作者决定）。
- 数值按主包规则调整（`kubejs/data/terra_curio/data_maps/item/accessories.json`，数据图按组件整体覆盖，属性表要写全）：
  - 规则：单系伤害 +15% → +7%；复仇者的全系 +12% → +6%；徽章的全系 +10% → +5%；天界石一系的 +10% → +3%；暴击、闪避、远程、穿甲用 Apothic 的属性；护甲、生命、召唤与哨兵数量、魔力上限、幸运等不改。

| 饰品 | 调整 |
| --- | --- |
| 天界徽章 | 魔法伤害 15% → 7% |
| 召唤师徽章、大力士甲虫、甲虫莎草纸 | 召唤伤害 15% → 7% |
| 学徒围巾、女猎人圆盾、武僧腰带、侍卫护盾、死灵卷轴 | 召唤伤害 10% → 5% |
| 复仇者徽章 | 魂伤、召唤伤害 12% → 6%（其余已是 6%） |
| 毁灭者徽章 | 魂伤、召唤伤害 10% → 5%（其余已是 5%） |
| 天界石、天界壳、月亮石、太阳石 | 新增 Confluence 的魂伤、召唤伤害，按 3%；召唤击退 0.5 照抄；护甲用 Confluence 的 4（天界石、天界壳、太阳石原为 2）；其余保持主包原值 |
| 腐香囊 | 改用 Confluence 的组成：近战、远程、魔法、魂、召唤伤害各 2.5%，仇恨 −400；保留主包的暴击 5% |

- 帕拉多克斯勋章没有来源，不处理。

## 3. 翅膀与飞翔之魂

- 雏翼（天岛箱子、天空宝匣 2.5%）、鳍翼（渔夫任务）保留（作者决定）。主包的空岛在 Confluence 判定的太空层，空岛钓鱼出天空宝匣，所以 0.1 就可能拿到雏翼。
- 可合成的翅膀：天使、恶魔、仙灵、鸟妖，都要飞翔之魂。
- 飞翔之魂来源：
  - 小行星带的飞龙，每只 10～20 个（Confluence 原有）。
  - 黄蜂领域开箱（`kubejs/server_scripts/miscs/confluence_flight_soul_bumblezone.js`）：维度里所有箱子 30% 出 1～3 个；竞技场胜利奖励必得 5～10 个。

## 4. 星力手环、魔力花

原配方的魔力水晶、魔力药水已在 P2 移除，改为坠落之星 + 瓶装水，覆盖 Confluence 的同名配方（`kubejs/data/confluence/recipes/workshop/`）：

- 星力手环 = 恐慌项链 + 坠落之星 + 瓶装水，仍要求墓地环境。
- 魔力花 = 大自然的恩赐 + 坠落之星 + 瓶装水。
- 坠落之星夜里自然落下，也能用 5 个星星花瓣合成。瓶装水用 Confluence 的瓶子（纯净玻璃合成）装水得到，原版水瓶不算。

## 5. 改动文件

- 新增：`kubejs/data/confluence/loot_tables/with/chests/shipwreck_supply.json`、`shipwreck_treasure.json`、`underwater_ruin_big.json`、`underwater_ruin_small.json`；`kubejs/data/confluence/loot_tables/with/entities/zombie.json`、`zombified_piglin.json`、`wither_skeleton.json`、`slime.json`；`kubejs/server_scripts/miscs/confluence_flight_soul_bumblezone.js`；`kubejs/data/confluence/recipes/workshop/band_of_starpower.json`、`mana_flower.json`。
- 修改：`kubejs/data/terra_curio/data_maps/item/accessories.json`（改 7 件、加 9 件）。
- 新增：`kubejs/data/confluence/loot_tables/entities/` 下 62 个。
- 删除：`kubejs/data/terra_curio/loot_tables/with/` 整个目录（34 个文件，已删除；远程更新时服务端和客户端都要删）。

## 6. 实机检查

- 启动和 `/reload` 没有掉落表、数据图、配方报错。
- 用 `/loot` 或击杀测试：僵尸用箭射死不掉镣铐；沉船箱子不再每箱都有水上饰品。
- 物品提示里天界石护甲 4、召唤师徽章召唤伤害 7%。
- 工坊里能用坠落之星 + 瓶装水做星力手环（墓地）和魔力花。
- 黄蜂领域开箱有时出飞翔之魂。
