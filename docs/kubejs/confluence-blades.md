# 汇流系列

还原泰拉瑞亚的「永夜刃 → 泰拉刃」升级树，外加几把有代表性的剑，共 15 把。刀名用泰拉瑞亚的官方译名加「」。设计稿见项目文档《Confluence-P9-汇流系列拔刀剑设计》，2026-12-09 实装（P9a–P9d）。

- 刀 ID 都是 `slashblade_sendims:cf_*`，刀定义在 `kubejs/data/slashblade_sendims/slashblade/named_blades/`，刀名在 `kubejs/assets/slashblade_sendims/lang/zh_cn.json`。
- SE、SA 在特供模组里，按注册名和反射调用 Confluence 武器自己的实现，不编译依赖 Confluence；Confluence 不在或方法对不上时，相关效果停用并记一次日志。
- SE 不继承（泰拉瑞亚的规则）：每把刀只有自己的一个 SE，升级后前一把的 SE 不保留。

## 刀定义

| 刀 | ID | 阶段 | 获取 | 攻击 | 耐久 | 默认附魔 | SA | SE |
|---|---|---|---|---:|---:|---|---|---|
| 「星怒」 | `cf_starfury` | 0.1 | 天岛宝箱；天空匣、天蓝匣 | 4 | 70 | — | 坠地米字斩 | 星坠 |
| 「魔光剑」 | `cf_lights_bane` | 1.1 | 合成 | 6 | 80 | 锋利 I | 暗轮 | 魔光 |
| 「血腥屠刀」 | `cf_blood_butcherer` | 1.1 | 合成 | 6 | 80 | 锋利 I | 尸横遍野 | 血屠 |
| 「草剑」 | `cf_blade_of_grass` | 1.1 | 合成 | 6 | 80 | 锋利 I | 波刀龙胆 | 毒刺 |
| 「村正」 | `cf_muramasa` | 1.1 | 地牢上锁的金箱子；金锁盒 | 7 | 100 | 锋利 II | 燕返 | 蓝刃 |
| 「养蜂人」 | `cf_bee_keeper` | 1.1 | 蜂王宝藏袋 | 6 | 80 | 锋利 I | 烈风幻影剑 | 蜂群 |
| 「陨石光剑」 | `cf_phaseblade` | 1.2 | 合成 | 9.5 | 100 | 锋利 II | 旋刃 | — |
| 「火山」 | `cf_volcano` | 1.3 | 合成 | 12 | 120 | 锋利 II、火焰附加 II | 烈火再燃 | 爆炎 |
| 「永夜刃」 | `cf_nights_edge` | 1.3 | 合成 | 14.5 | 150 | 锋利 III | 永夜斩 | 永夜 |
| 「毁灭刃」 | `cf_breaker_blade` | 1.3 | 血肉墙、血肉山宝藏袋 | 14 | 150 | 锋利 III | 坠地米字斩 | 破敌 |
| 「晶光刃」 | `cf_phasesaber` | 2.1 | 合成 | 20 | 200 | 锋利 IV | 十文字斩 | 晶光 |
| 「断钢剑」 | `cf_excalibur` | 2.1 | 合成 | 21 | 200 | 锋利 IV | 圣光裂斩 | 圣光 |
| 「真永夜刃」 | `cf_true_nights_edge` | 2.1 | 合成 | 24 | 250 | 锋利 V | 真·永夜斩 | 永夜光束 |
| 「真断钢剑」 | `cf_true_excalibur` | 2.2 | 合成 | 26.5 | 250 | 锋利 V | 圣光裂斩 | 真·圣光 |
| 「泰拉刃」 | `cf_terra_blade` | 2.3 | 合成 | 40 | 300 | 锋利 V、抢夺 III | 泰拉光刃 | 泰拉之光 |

全部为妖刀。0.x、1.x 的攻击和 SA 按 2026-12-25 的早期刀曲线调过，见 [拔刀剑清单](slashblade-list.md) 末尾；真断钢剑的攻击和三把 2.1 刀的锻造要求按 2026-12-26 的 [阶段与造价规则](../development/拔刀剑基础攻击-阶段与造价-2026-12-26.md) 调过；其余攻击、耐久是初值。

## 升级树

```mermaid
flowchart LR
  lb["魔光剑"] --> ne["永夜刃"]
  bb["血腥屠刀"] -.二选一.-> ne
  bg["草剑"] --> ne
  mu["村正"] --> ne
  vo["火山"] --> ne
  ne --> tne["真永夜刃"]
  ex["断钢剑"] --> tex["真断钢剑"]
  tne --> tb["泰拉刃"]
  tex --> tb
  pb["陨石光剑"] --> ps["晶光刃"]
  tb -.研究.-> note["「泰拉刃」研究笔记"]
  note --> tm["泰拉魔剑（原大地之刃）"]
```

星怒、养蜂人、毁灭刃不在升级树里。

## 配方

都是拔刀剑升级配方（`event.recipes.slashblade.slashblade_shaped_recipe`），在工作台合成。B 指不限名称的拔刀剑；杀敌、耀魂、锻造是对前置刀的要求。

| 刀 | 脚本 | 配方 ID | 排列 | 材料 | 前置刀与要求 |
|---|---|---|---|---|---|
| 魔光剑 | `s2_deep_realm_1.js` | `sdbf:cf_lights_bane_s2` | `SMS` `MBM` `SMS` | M 魔矿锭 ×4，S 暗影鳞片 ×4 | B：100／5000／5 |
| 血腥屠刀 | `s2_deep_realm_1.js` | `sdbf:cf_blood_butcherer_s2` | 同上 | M 猩红矿锭 ×4，S 组织样本 ×4 | B：100／5000／5 |
| 草剑 | `s2_deep_realm_1.js` | `sdbf:cf_blade_of_grass_s2` | `SJS` `JBJ` `SJS` | J 丛林孢子 ×4，S 毒刺 ×4 | B：100／5000／5 |
| 陨石光剑 | `s2_moon.js` | `sdbf:cf_phaseblade_s2` | `MJM` `MBM` `MMM` | M 陨铁锭 ×7，J 翡翠 ×1 | B：200／10000／10 |
| 火山 | `s2_nether.js` | `sdbf:cf_volcano_s2` | `HHH` `HBH` `HHH` | H 狱石矿锭 ×8 | B：300／10000／10 |
| 永夜刃 | `s2_nether.js` | `sdbf:cf_nights_edge_lights_bane_s2`、`…_blood_butcherer_s2` | `ALA` `GPM` `AVA` | A 狱石矿锭 ×4，P 耀魂铁锭 | L 魔光剑或血腥屠刀、G 草剑、M 村正、V 火山，各 300／10000／10 |
| 晶光刃 | `s3_deep_realm_2.js` | `sdbf:cf_phasesaber_s3` | `CCC` `CBC` `CCC` | C 水晶碎块 ×8 | B 陨石光剑：1000／10000／25 |
| 断钢剑 | `s3_deep_realm_2.js` | `sdbf:cf_excalibur_s3` | `HSH` `HBH` `HSH` | H 神圣锭 ×6，S 耀魂宝珠 ×2 | B：1000／15000／25 |
| 真永夜刃 | `s3_deep_realm_2.js` | `sdbf:cf_true_nights_edge_s3` | `MSM` `NBN` `MSM` | M 力量之魂 ×4，S 视域之魂 ×2，N 暗影之魂 ×2（代替恐惧之魂） | B 永夜刃：1500／20000／25 |
| 真断钢剑 | `s3_undergarden.js` | `sdbf:cf_true_excalibur_s3` | `CSC` `CBC` `CSC` | C 叶绿锭 ×6，S 耀魂宝珠 ×2 | B 断钢剑：2000／30000／25 |
| 泰拉刃 | `s3_the_end.js` | `sdbf:cf_terra_blade_s3` | `DSD` `NPE` `DSD` | D 龙鳞 ×4（代替断裂英雄剑），S 耀魂宝珠 ×4 | N 真永夜刃、E 真断钢剑，各 3000／30000／35；P 任意拔刀剑，锻造 10 |

## 泰拉魔剑与研究笔记

- 植物魔法系的 `slashblade_addon:terra_blade` 改名「泰拉魔剑」（原「大地之刃」），覆盖语言键在 `kubejs/assets/slashblade_addon/lang/zh_cn.json`。原有的攻击、SA、SE 保留，另加泰拉刃的 SE「泰拉之光」（`kubejs/data/slashblade_addon/slashblade/named_blades/terra_blade.json`）。已经做出来的不补 SE。
- 「泰拉刃」研究笔记 `kubejs:terra_blade_research`：在 LastSmith 研究台放入泰拉刃（杀敌 2000／耀魂 30000／锻造 35）、名刀之卷、耀魂宝珠，刀本体保留（配方 `sdbf:cf_terra_blade_research_s3`）。物品注册在 `kubejs/startup_scripts/confluence_blades.js`。
- 泰拉魔剑的配方 `sdbf:terra_blade_s3` 在原来的空格里加入研究笔记：`ZCO` `NBG` `Q X`。
- 泰拉魔剑仍是天顶·伪「魔剑」的研究刀之一（[天顶系列](zenith-series.md)）。

## 掉落替换

`kubejs/server_scripts/miscs/confluence_blades_loot.js`（LootJS，`priority: 1`，先于 `confluence_removed_loot.js` 执行，否则这四件会先被移除）：

| Confluence 物品 | 掉落表 | 换成 |
|---|---|---|
| 星怒 | `chests/heaven_islands_chests_*`；`gameplay/crate/sky_crate`、`azure_crate` | 「星怒」 |
| 村正 | `chests/dungeon_golden_chest`、`dungeon_golden_chest_muramasa`；`gameplay/crate/golden_lock_box` | 「村正」 |
| 养蜂人 | `treasure_bag/queen_bee/*` | 「养蜂人」 |
| 毁灭刃 | `treasure_bag/wall_of_flesh/*`、`hill_of_flesh/*` | 「毁灭刃」 |

## SE

特供模组 `se/ConfluenceBladeEffects`（挥刀效果走 DoSlashEvent，命中效果走 HitEvent，只有破敌的增伤用受伤事件），反射桥接在 `compat/confluence/ConfluenceSwordBridge`。A 是玩家的攻击力属性；冷却单位为刻。

| SE | ID | 刀 | 效果 | 每次伤害 | 冷却 | SE 要求等级 |
|---|---|---|---|---|---:|---:|
| 星坠 | `cf_starfall` | 星怒 | 挥刀时上空落星（星怒投射物，每颗最多 2 个目标） | 1.5A | 40 | 15 |
| 魔光 | `cf_demon_light` | 魔光剑 | 挥刀时放出紫色能量斩（魔光剑投射物，最多 2 个） | 1.0A | 26 | 30 |
| 血屠 | `cf_blood_butcher` | 血腥屠刀 | 命中叠一层血腥屠戮（1–5 层，9 秒），每 35 刻造成「等级 + 4」点伤害，等级取 0.26A × 层数 − 4 | 满层约 1.3A | — | 30 |
| 毒刺 | `cf_poison_thorn` | 草剑 | 挥刀放草叶（每片最多 2 个）；命中 25% 中毒 7 秒（草剑原值） | 0.35A | 10 | 30 |
| 蓝刃 | `cf_blue_blade` | 村正 | 命中追加一道村正斩击（村正原值） | 0.5A | 13 | 30 |
| 蜂群 | `cf_bee_swarm` | 养蜂人 | 命中放 1–3 只蜜蜂，目标迷惑 2 秒 | 每只 0.375A | 20 | 30 |
| 爆炎 | `cf_eruption` | 火山 | 命中 50% 点燃；爆炸波及附近 2 个并点燃（火山原值） | 0.75A | 16 | 35 |
| 永夜 | `cf_night_edge` | 永夜刃 | 挥刀时放出永夜刃环斩：圈心在身前，环面跟随这一刀的斩击角度，环上的敌人都会被打到 | 1.0A | 18 | 35 |
| 破敌 | `cf_breaker` | 毁灭刃 | 本体斩击生命不低于 90% 的敌人时 ×2.5（毁灭刃原值） | — | — | 35 |
| 晶光 | `cf_crystal_saber` | 晶光刃 | 挥刀掷出晶光刃，去回各可命中；掷出新的时召回上一把 | 1.0A | 22 | 40 |
| 圣光 | `cf_holy_light` | 断钢剑 | 挥刀射出剑形光束（最多 2 个） | 1.0A | 15 | 40 |
| 永夜光束 | `cf_night_beam` | 真永夜刃 | 命中时射出光束，贯穿最多 3 个 | 1.5A | 20 | 40 |
| 真·圣光 | `cf_true_holy_light` | 真断钢剑 | 挥刀射出更大的光束，贯穿最多 3 个 | 1.5A | 20 | 45 |
| 泰拉之光 | `cf_terra_light` | 泰拉刃、泰拉魔剑 | 挥刀射出泰拉光束，贯穿最多 3 个 | 1.8A | 20 | 50 |

- SE 的强度按阶段目标定（SE 占 B 系普攻伤害的比例：前期 10%，1.3 为 12%、永夜刃 15%，2.1 为 18%、真永夜刃 20%，2.2 为 20%，2.3 为 25%），推算见设计稿 6.2 节。
- 四种剑形光束（`se/ConfluenceBladeBeams`）：Confluence 没有这四件物品，按它的剑投射物配置格式组装，实体用附魔剑的 `confluence:enchanted_sword`，外观显示对应的原型刀（圣光、圣光裂斩为断钢剑，真·圣光为真断钢剑，永夜光束、真·永夜斩收尾为真永夜刃，泰拉之光、泰拉光刃为泰拉刃），与放出光束的刀无关。光束以满亮度绘制，外加一层放大 12% 的发光外壳。
- 血腥屠戮是无来源的魔法伤害，靠它打死的不计入杀敌数。

## SA

特供模组 `sa/ConfluenceBladeArts`，连招在 `SBSDComboRegistry` 的 `CF_*`（动作沿用波刀龙胆的 400–459 帧）。伤害是初值。

| SA | ID | 刀 | 效果 |
|---|---|---|---|
| 永夜斩 | `cf_night_slash` | 永夜刃 | 连续三道永夜刃环斩，每道 1.5A；角度依次 −40°、40°、0°（两道斜斩交叉，最后一道水平） |
| 真·永夜斩 | `cf_true_night_slash` | 真永夜刃 | 永夜斩之后再射出一道巨大的光束，3A，贯穿最多 8 个 |
| 圣光裂斩 | `cf_holy_rend` | 断钢剑、真断钢剑 | 三道剑形光束，每道 1.5A，贯穿最多 5 个 |
| 泰拉光刃 | `cf_terra_beam` | 泰拉刃 | 四道泰拉光束各 1.2A（贯穿最多 3 个），最后一道 3A（贯穿最多 8 个） |

## 模型与刀特效

- 模型 `kubejs/assets/sdbf/model/confluence_blades/cf_*.obj`，由 `docs/tools/generate_confluence_blade_models.py` 生成：取 Confluence 的物品贴图，按物品模型的方式逐像素挤出厚度，转 45° 让刀尖朝 −X，握持点在原点（拔刀剑原版的握刀位置）。贴图右下侧是泰拉瑞亚挥剑时的前缘，即刃口，翻到 +Y 一侧，与拔刀剑原版刀的刃口同侧。物品栏图标是原版剑的摆法：刀柄左下、刀尖右上，居中，大小 19 像素，与其他拔刀剑图标一致。刀长和握持点在脚本开头的表里，调整时改表重跑。
- 刀定义的 `render.texture` 直接引用汇流资源，不复制 PNG。汇流 1.2.14 中，魔光剑、血腥屠刀用 `sword/*_standalone.png` 静态图，断钢剑、真永夜刃、真断钢剑和泰拉刃用 `sword/` 下的同名物品图。陨石光剑、晶光刃仍用 `*_item.png`。这组刀没有刀鞘。
- 已有物品会在 `TextureName` 中保留旧路径。`kubejs/client_scripts/confluence_blade_textures.js` 为上面六把刀的旧 `projectile/zenith/` 路径提供客户端别名，其中 `true_terra_blade.png` 对应新版 `sword/terra_blade.png`。无需改写存档。
- 升级汇流后，在实例根目录运行 `python docs/tools/generate_confluence_blade_models.py --check`，只读检查 15 份刀定义和 OBJ 是否匹配当前 JAR。即使路径不变，轮廓变化也会使模型出现缺口，1.2.14 的村正和永夜刃就是这种情况。确认贴图路径、刀定义和旧路径别名后，去掉 `--check` 重新生成模型。
- 刀特效：特供模组的 `blade_vfx/blades.json` 加了 14 把（星怒是 0.1 初期刀，不加），风格依次为 shadow、blood、life、water、life、tech、flame、shadow、steel（1.x，档位 1），prism、holy、cursed、holy、jade（2.x，档位 2），颜色用各刀的召唤剑颜色。

## 任务

- 「拔刀剑」章节下方的「汇流系列」小节：说明任务和 15 把刀、研究笔记的任务，按升级树连线（永夜刃任意一个前置完成即解锁），末尾链接到小行星带的泰拉魔剑任务。
- 各阶段章节放了这些任务的链接：起始空岛（星怒）、深境一层（魔光剑、血腥屠刀、草剑、村正、养蜂人）、月球（陨石光剑）、下界（火山、永夜刃、毁灭刃）、深境二层（晶光刃、断钢剑、真永夜刃）、深园（真断钢剑）、末地（泰拉刃、研究笔记）。
- 任务不给奖励。
