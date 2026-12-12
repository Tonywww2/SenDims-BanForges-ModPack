# 批次 4、5 教程实现与验收

2026-12-11 · SenDimsBanForges · 已写入实例，单人和联机验收待做

| 批次 | 主题 | 任务 | 实操入口 | 演示入口 | 独立实操 | 步骤 | 新场景 | 分镜 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 4 · 维度、首领与生态 | 12 | 48 | 29 | 28 | 28 | 119 | 22 | 87 |
| 5 · 工业、星海与后期 | 10 | 25 | 22 | 22 | 18 | 92 | 15 | 72 |
| 合计 | 22 | 73 | 51 | 50 | 46 | 211 | 37 | 159 |

19 个章节追加了 101 个入口。生命水晶、下界与基岩破坏者、星门、麻将等任务共用教程。钢锭节点有四个入口，分别对应电炉和制粉两条路线的演示与实操。八个材料或环境提示已并入相应教程，没有独立按钮。DLC3 未纳入。旧正文、图片、动图、前置、任务目标和奖励均保留，全部批次验收前不精简。

## 如何测试

1. 使用同一版本的客户端和服务端资源。实例中已更新 `mods/sdbf_tutorials-1.0.0.jar`，沿用原文件名。独立服务端需同步扩展、引导数据和 FTB 章节，完整重启后再测试。仅重载资源无法更新 Java 类。
2. 用普通玩家打开原 FTB 节点，逐条点击底部的「演示」「实操」。演示能播放、回放和切换视角。实操跟随游戏操作推进。标有「→」的步骤允许右方向键确认，默认 Delete 跳过整份引导。下方逐项表列出了全部命令，可用于定位入口故障。
3. 召唤、耗材、地形破坏和永久进度请在测试存档中验证。教程不代替玩家执行操作，也不发放物品或补写任务进度。手动确认只推进教程。首领召唤最后一步识别使用键，实际刷新、消耗和击杀仍按游戏判定。
4. 每一项分别记录单人和联机结果。若失败，记录任务 ID、语言、缩放、使用物品、步骤、截图和日志。新档、部分完成的旧档、已领取奖励的旧档各抽查一次。

## 通用回归

- [ ] 原文、换行、JEI 链接、前置跳转和图片仍可用。优先抽查带旧交互文本的三个仪式、虫洞示意图、发电机动图和四入口的钢锭。
- [ ] 同一入口重复点击、另一份引导进行中、跳过、完成后回放、退出重连、跨维度和资源重载后均能继续或重新打开。实操不自动领任务奖励。
- [ ] 错误界面、空槽、物品只在背包、材料刚被机器吸走、提前关闭界面、旧档已具备条件都能合理处理。观察自动推进和手动确认的区别。
- [ ] GUI 缩放 2、3、4 及小窗口下核对中文、英文、改键提示、箭头、槽位和字幕。开关光影后回放，留意流体、方块实体、星门和祭坛渲染。
- [ ] 两位同队普通玩家各自打开不同教程，确认互不推进。世界困难模式全服共享，原任务的个人或团队进度及奖励规则不变。
- [ ] 抽查旧批次的豆腐传送、JEI、加工台、AE 终端、招架与 SA，确认新扩展未破坏原有行为。

## 批次 4

- [ ] **深境一层**　识别上中下层、返程点。正确维度用结构羽毛笔生成地图，错误维度有失败反馈。未击败骷髅王时先看到竖井风险。
- [ ] **维度入口**　天境萤石加水、深园石砖加催化石。月球和暮色对同一基岩敲三次，试换方块、超时与错误维度。深境二层试缺中心石和完整九石平台，基石在中心上方，变量卡激活。三层试普通及已激活的裂隙放置器。末地对比祝福之花只在包内与实际佩戴。
- [ ] **四类召唤**　白金地牢、武士 X、暮刃守卫逐层对照，每个结构为 19 个有效位置。潜行空手预览不耗材，错放、蓄能中断和成功释放分别测试。守卫仅城堡顶端中央平台，48 格内不能重复。另测腐化晶莲与圣树祈愿石。
- [ ] **早期首领**　两种祭坛、第三颗暗影珠或猩红之心。逐一测试眼球夜间、诱饵腐化、脊椎猩红、憎恶之蜂繁茂洞穴、鹿华积雪森林，以及骷髅王首次诅咒与再战。分别验证自然出现和手动召唤。
- [ ] **困难模式**　确认娃娃长按切换和 6 区块警告在投掷前出现。击败后开袋取神锤，检查全服矿物解锁、困难模式砧、深境二层夜间毁灭者与双眼、哥布林战旗。
- [ ] **生命成长**　两处生命水晶共用 15 颗上限。机械首领前后对比海洋层岸边丛林草，验证生命果前置、每颗 0.5% 和 20 颗上限。
- [ ] **提炼与冶炼**　检查提炼机投料、微光湖扔入物品及困难模式配方、地狱熔炉处理粗狱石矿。
- [ ] **钓鱼**　木竿与进阶竿各试一次，核对鱼饵、抛竿、收线、宝匣。叫醒渔夫并交指定鱼，第二天确认换任务。
- [ ] **暮色路线**　2×2 花池、四色门和钥匙箱、碎片兑换、屋顶仪式、余烬之灯、魔豆登云、巨人镐、迷宫破坏者依次核对。城堡为方位示意。
- [ ] **暮色挑战**　米诺菇食物解锁火焰沼泽、九头蛇后娜迦才生效、蓄力招架与两道幻影刃、奖杯基座与所有骑士、巫妖破盾间隔及积雪森林进度。
- [ ] **黄蜂领域**　背包持有和已佩戴流金滴萃分别试入域。区分蜜蜂精华后蜂蜜茧的圣所指南针、巢室迷宫指南针和王座尖柱指南针。
- [ ] **花旁树苗**　橡树、白桦、樱花分别催熟，核对无蜂巢时提示重试。一次未生成不代表失败。

## 批次 5

- [ ] **电力与钢**　发电机燃料槽和充电槽不可混用，虫洞模组的同名发电机不应通过。电炉断电再供电，铁加煤或木炭。另一条路线加工台制粉，1 铁粉加 2 木炭粉，再进普通高炉。
- [ ] **航天准备**　石油三桶、制氧用水、手动放桶和侧面自动抽入。对比空罐、满罐及太空呼吸头盔穿戴。核对一阶氧气、三阶金星耐火提醒和月面陨铁采集。
- [ ] **虫洞**　无角门框、基础或高级目标单元、保存目的地、写入稳定器、比较维度和坐标、供电通行。先试无坐标及断电状态。
- [ ] **星门与土卫六**　被埋星门附近找王名圈。检查星门和 DHD 分别供能，地址加符号 0 后按红键。SGJourney 0.6.55 手动信号为 1～7 顺时针、8～14 逆时针，选中后 15 再归 0，最后另拨符号 0。旧文方向相反，需实机确认。核对阿比多斯到达和土卫六的星图碎片与六阶火箭两条路线。
- [ ] **AE 压印**　独立供电或 ME 供电，模板加金锭产打印逻辑电路。错模板、材料在背包、堵塞输出时不误过。
- [ ] **随身设备**　能量电池充放电不能代替模式切换。扫描器测试充电、只有范围模块、目标模块、扫描冷却和目标显示。
- [ ] **聚合与灰尘**　按顺序投料，试红石暂停。框架同高，一级正交、二级对角、三级正交距离二。抽掉低级验证失效。正下方第二格信标增产。灰尘源正对木板，试遮挡与等待积灰。
- [ ] **气动加工**　首批土星环合金路线与后续压力室路线分开。中空 3×3×3 试钢锭、压力低于和达到 2.0。热气动 373 K、混合器 2.0 两条路线分别核对产量，最后在装有热力框架的容器冷却至 273 K 或以下。
- [ ] **星界躯体**　在背包用加工剂和纸。锻造前查看 4×5、6×6、10×8 形状。两种升级各有 36 个开放格。用有填充物的躯体分别锻造，检查相对位置、关闭格重排与溢出自动取回。
- [ ] **麻将**　白板在祭坛上方，附近麻将桌和役种发电机分别验证。一级发电机一组对子得红中，2 番或更高得红中之魂。

## 实现与核对依据

- 扩展源码在 [sdbf_tutorials](../tools/sdbf_tutorials/)，场景由 `scenes.py` 调用 `routes.py` 生成。客户端条件集中在 `Lessons.java`。未改动 SenDims 主模组。
- [入口基线](./FTB教程批次4-5-入口基线.json) 保存原说明、原节点摘要值与入口命令。已按摘要值还原核对 73 个节点，FTB 解析器已读入 19 个章节。安装包的资源、双语字幕、场景绑定、坐标和自定义条件已核对。三组仪式、岗哨平台、聚合框架和两种升级盘面已按游戏脚本逐格比对。
- 使用 SenDims 的 GuideDefinition 离线解析了 46 份引导、211 个步骤，含电力炼钢、制粉炼钢、压力室三处钢锭标签。确认 Thermal Integration、Ad Astra 和 NuclearCraft 提供的钢锭在各自模组的 `forge:ingots/steel` 标签中。离线解析未启动 Forge 联机通道，仍需在游戏中检查数据包加载后的标签、实际进行中的引导和跨端同步。
- 逐行核对了下表 101 条入口与实际任务命令。回归核对了批次 2、3 的 66 个节点、79 个入口。实例安装包 SHA-256 为 `2e2b9509f620dc9199096c6d67bdfb270fccef6bd848a25f4a11b924a883fccf`。
- 以下表格每个入口单独一行。单人、联机两栏需在游戏中填写。若命令能打开但点击失败，先核对原任务的富文本链接。

## 逐入口记录

### 批次 4 入口

| 章节 | 节点和 ID | 按钮 | 命令 | 单人 | 联机 |
| --- | --- | --- | --- | --- | --- |
| terra_guide | 提炼机 `693E2BF1910E72DF` | 演示 · 提炼机投料 | `/ponder confluence:extractinator` | □ | □ |
| terra_guide | 微光 `5F72300B55FEB8BF` | 演示 · 微光嬗变 | `/ponder confluence:bottomless_shimmer_bucket` | □ | □ |
| terra_guide | 钓鱼 `4754C9363F5D76FC` | 实操 · 鱼饵、渔力与宝匣 | `/sdbfguide open sdbf:terra_fishing` | □ | □ |
| terra_guide | 渔夫 `7917E3F0E7DF40BC` | 实操 · 渔夫的每日委托 | `/sdbfguide open sdbf:angler_daily` | □ | □ |
| deep_1 | 深境一层的结构 `2EADF063117EE157` | 实操 · 深境一层的分层探索 | `/sdbfguide open sdbf:deep_survey` | □ | □ |
| deep_1 | 结构羽毛笔 `64D03E66319AF253` | 实操 · 使用结构羽毛笔 | `/sdbfguide open sdbf:structure_quill` | □ | □ |
| deep_1 | 骷髅王 `5CCEAB83DF5ACE81` | 实操 · 骷髅王与地牢入口 | `/sdbfguide open sdbf:skeletron` | □ | □ |
| deep_1 | 腐化与猩红 `52C6440CF8BCB90D` | 演示 · 两种祭坛与邪恶之源 | `/ponder confluence:demon_altar` | □ | □ |
| deep_1 | 克苏鲁之眼 `0007D3B0C6E51824` | 演示 · 两种祭坛与邪恶之源 | `/ponder confluence:demon_altar` | □ | □ |
| deep_1 | 克苏鲁之眼 `0007D3B0C6E51824` | 实操 · 克苏鲁之眼的召唤条件 | `/sdbfguide open sdbf:summon_eye` | □ | □ |
| deep_1 | 世界吞噬怪 `3F3EDA1660CCA1AB` | 演示 · 两种祭坛与邪恶之源 | `/ponder confluence:demon_altar` | □ | □ |
| deep_1 | 世界吞噬怪 `3F3EDA1660CCA1AB` | 实操 · 世界吞噬怪的召唤条件 | `/sdbfguide open sdbf:summon_worm` | □ | □ |
| deep_1 | 克苏鲁之脑 `7A41294C03BB5885` | 演示 · 两种祭坛与邪恶之源 | `/ponder confluence:demon_altar` | □ | □ |
| deep_1 | 克苏鲁之脑 `7A41294C03BB5885` | 实操 · 克苏鲁之脑的召唤条件 | `/sdbfguide open sdbf:summon_brain` | □ | □ |
| deep_1 | 蜂王 `4912D14D54DE5438` | 实操 · 蜂王的召唤条件 | `/sdbfguide open sdbf:summon_queen_bee` | □ | □ |
| deep_1 | 生命水晶 `4CE41491AFA922DC` | 实操 · 在两处寻找生命水晶 | `/sdbfguide open sdbf:life_crystal` | □ | □ |
| deep_1 | 地牢 `0FBB7596ACF679E6` | 实操 · 从门楼到地牢 | `/sdbfguide open sdbf:deep_dungeon` | □ | □ |
| twilightforest | 暮色森林 `3C1CB82ADF4FBBC1` | 演示 · 花池与落点 | `/ponder minecraft:diamond` | □ | □ |
| twilightforest | 娜迦 `20FDE881446DF8AF` | 实操 · 娜迦的挑战与解锁 | `/sdbfguide open sdbf:twilight_naga` | □ | □ |
| twilightforest | 巫妖 `3AA758300110DA33` | 实操 · 巫妖的挑战与解锁 | `/sdbfguide open sdbf:twilight_lich` | □ | □ |
| twilightforest | 幻影骑士 `6FC69F6C86DA91E0` | 实操 · 幻影骑士的挑战与解锁 | `/sdbfguide open sdbf:twilight_knights` | □ | □ |
| twilightforest | 米诺菇 `2EDA6C0823CAF5BE` | 实操 · 米诺菇的挑战与解锁 | `/sdbfguide open sdbf:twilight_minoshroom` | □ | □ |
| twilightforest | 巨人矿工 `2B54682ADC820C2A` | 实操 · 登云寻找巨人矿工 | `/sdbfguide open sdbf:cloud_miner` | □ | □ |
| twilightforest | 余烬之灯 `6442E0C760FAF02B` | 演示 · 用灯开路 | `/ponder twilightforest:lamp_of_cinders` | □ | □ |
| twilightforest | 终焉城堡 `0744B470A3294C51` | 演示 · 主厅门的方位 | `/ponder kubejs:castle_rune_shard_violet` | □ | □ |
| twilightforest | 终焉城堡 `0744B470A3294C51` | 实操 · 找齐四色符文碎片 | `/sdbfguide open sdbf:castle_keys` | □ | □ |
| twilightforest | 结构召唤仪式：暮刃守卫 `34296A83D4A8142A` | 演示 · 暮刃守卫仪式 | `/ponder kubejs:finale_sigil` | □ | □ |
| twilightforest | 魔豆 `130E888E57C723AC` | 演示 · 种植魔豆 | `/ponder twilightforest:magic_beans` | □ | □ |
| twilightforest | 迷宫破坏者 `1AC43C7A226EA9E4` | 实操 · 解除普通森林与沼泽限制 | `/sdbfguide open sdbf:mazebreaker` | □ | □ |
| twilightforest | 生命水晶 `426840C1DE6DCF94` | 实操 · 在两处寻找生命水晶 | `/sdbfguide open sdbf:life_crystal` | □ | □ |
| twilightforest | 鹿华 `73458A1E4638B8C5` | 实操 · 鹿华的召唤条件 | `/sdbfguide open sdbf:summon_deer` | □ | □ |
| aether | 天境 `0F8DC1AEBBC762C1` | 演示 · 天境门框 | `/ponder aether:cold_aercloud` | □ | □ |
| aether | 结构召唤仪式：白金地牢 `0D2277AA594698BF` | 演示 · 白金地牢仪式 | `/ponder aether:ambrosium_block` | □ | □ |
| nether | 下界 `5251AFEDB9C97974` | 演示 · 基岩破坏者与下界 | `/ponder kubejs:bedrock_breaker` | □ | □ |
| nether | 血肉墙 `1821196043044105` | 演示 · 切换形态与召唤 | `/ponder confluence:guide_voodoo_doll` | □ | □ |
| nether | 基岩破坏者 `0936AB2DCC0172A8` | 演示 · 基岩破坏者与下界 | `/ponder kubejs:bedrock_breaker` | □ | □ |
| nether | 地狱熔炉 `4A8DF460435F5176` | 演示 · 地狱熔炉 | `/ponder confluence:hellforge` | □ | □ |
| deep_2 | 深境二层 `3DA6E818573A9A69` | 演示 · 岗哨平台 | `/ponder aether:sentry_stone` | □ | □ |
| deep_2 | 困难模式 `50617779BC2604F6` | 演示 · 开启困难模式矿物 | `/ponder confluence:pwnhammer` | □ | □ |
| deep_2 | 毁灭者 `08DF13199BEF191B` | 演示 · 开启困难模式矿物 | `/ponder confluence:pwnhammer` | □ | □ |
| deep_2 | 毁灭者 `08DF13199BEF191B` | 实操 · 毁灭者的召唤条件 | `/sdbfguide open sdbf:summon_destroyer` | □ | □ |
| deep_2 | 双子魔眼 `05E1F9DC2178D8C2` | 演示 · 开启困难模式矿物 | `/ponder confluence:pwnhammer` | □ | □ |
| deep_2 | 双子魔眼 `05E1F9DC2178D8C2` | 实操 · 双子魔眼的召唤条件 | `/sdbfguide open sdbf:summon_twins` | □ | □ |
| deep_2 | 哥布林军队 `068361AAA1D9AB0E` | 实操 · 哥布林军队的召唤条件 | `/sdbfguide open sdbf:summon_goblin_army` | □ | □ |
| deep_3 | 深境三层 `2E482B871B147DC6` | 演示 · 激活裂隙 | `/ponder midnight:rift_placer` | □ | □ |
| deep_3 | 深境三层 `2E482B871B147DC6` | 实操 · 确认裂隙已激活 | `/sdbfguide open sdbf:rift_placer` | □ | □ |
| deep_3 | 腐化晶莲 `2A9D15C315A89924` | 演示 · 圣树祈愿石 | `/ponder kubejs:corrupted_crystalotus` | □ | □ |
| undergarden | 深园 `35A8F36675442F8B` | 演示 · 深园门框 | `/ponder undergarden:catalyst` | □ | □ |
| undergarden | 结构召唤仪式：武士X `3CEF98F6DE8C6375` | 演示 · 武士 X 仪式 | `/ponder undergarden:utherium_crystal` | □ | □ |
| undergarden | 生命果 `58160638E10AE220` | 实操 · 从生命水晶到生命果 | `/sdbfguide open sdbf:life_fruit` | □ | □ |
| end_2 | 末地 `0A68F5EE8F25F036` | 演示 · 深境要塞与末地门 | `/ponder slashblade_sendims:blessing_petals` | □ | □ |
| end_2 | 末地 `0A68F5EE8F25F036` | 实操 · 进入末地 | `/sdbfguide open sdbf:enter_end_realm` | □ | □ |
| the_bumblezone | 黄蜂领域 `220AEBF0A8A46F7C` | 演示 · 从蜂巢进入 | `/ponder slashblade_sendims:the_nectar_quest` | □ | □ |
| the_bumblezone | 黄蜂领域 `220AEBF0A8A46F7C` | 实操 · 进入黄蜂领域 | `/sdbfguide open sdbf:enter_bumble` | □ | □ |
| the_bumblezone | 蜜蜂精华 `05F34C96BF68DD64` | 实操 · 永恒圣所的指南针 | `/sdbfguide open sdbf:bee_sanctum` | □ | □ |
| the_bumblezone | 蜂蜜指南针 `19B4A795254F023B` | 实操 · 从巢室迷宫到王座尖柱 | `/sdbfguide open sdbf:bee_compass` | □ | □ |
| bee | 观察：蜂巢 `30B600C449451F58` | 演示 · 花旁催熟树苗 | `/ponder minecraft:bee_nest` | □ | □ |

### 批次 5 入口

| 章节 | 节点和 ID | 按钮 | 命令 | 单人 | 联机 |
| --- | --- | --- | --- | --- | --- |
| deep_1 | 钢的另一个来源 `6D59E62FF5432802` | 演示 · 加工台制粉炼钢 | `/ponder kubejs:high_carbon_iron_dust` | □ | □ |
| deep_1 | 钢的另一个来源 `6D59E62FF5432802` | 实操 · 加工台制粉炼钢 | `/sdbfguide open sdbf:powder_steel` | □ | □ |
| moon | 陨铁锭 `1F8AEE05DB050C58` | 演示 · 月面陨石坑 | `/ponder confluence:meteorite_ingot` | □ | □ |
| moon | 陨铁锭 `1F8AEE05DB050C58` | 实操 · 月面陨铁 | `/sdbfguide open sdbf:lunar_meteorite` | □ | □ |
| nether | 扫描器 `1AD9019A80B12C4E` | 实操 · 扫描器的充电与扫描 | `/sdbfguide open sdbf:scanner` | □ | □ |
| overworld | 观察：银河星门 `4BABF9CAFF0F35FB` | 演示 · 石碑和星门拨号 | `/ponder sgjourney:sandstone_cartouche` | □ | □ |
| overworld | 观察：银河星门 `4BABF9CAFF0F35FB` | 实操 · 从王名圈到阿比多斯 | `/sdbfguide open sdbf:abydos` | □ | □ |
| overworld | 阿比多斯 `6925E412FDC9E153` | 演示 · 石碑和星门拨号 | `/ponder sgjourney:sandstone_cartouche` | □ | □ |
| overworld | 阿比多斯 `6925E412FDC9E153` | 实操 · 从王名圈到阿比多斯 | `/sdbfguide open sdbf:abydos` | □ | □ |
| overworld | 星门：拨号 `0465001EA9A838C3` | 演示 · 石碑和星门拨号 | `/ponder sgjourney:sandstone_cartouche` | □ | □ |
| overworld | 星门：拨号 `0465001EA9A838C3` | 实操 · 从王名圈到阿比多斯 | `/sdbfguide open sdbf:abydos` | □ | □ |
| saturn_ring | 压缩铁锭 `6E5EFB146C17C916` | 演示 · 压缩铁与压力室 | `/ponder pneumaticcraft:ingot_iron_compressed` | □ | □ |
| saturn_ring | 压缩铁锭 `6E5EFB146C17C916` | 实操 · 压力室加工压缩铁 | `/sdbfguide open sdbf:pressure_steel` | □ | □ |
| titan | 土卫六 `37CF7606A44B5357` | 实操 · 前往土卫六的两条路线 | `/sdbfguide open sdbf:titan_routes` | □ | □ |
| deep_4 | 星界躯体 `0DCACD0AACE10A1E` | 演示 · 从宝石到填充物 | `/ponder deeprealm_4th:base_container` | □ | □ |
| deep_4 | 星界躯体 `0DCACD0AACE10A1E` | 实操 · 加工宝石与装入躯体 | `/sdbfguide open sdbf:astral_body` | □ | □ |
| deep_4 | 星界卢恩 `07C0937F6FDE318B` | 演示 · 6×6 星界卢恩 | `/ponder kubejs:astral_rune` | □ | □ |
| deep_4 | 星界卢恩 `07C0937F6FDE318B` | 实操 · 锻造星界卢恩 | `/sdbfguide open sdbf:forge_astral_rune` | □ | □ |
| deep_4 | 星界框架 `5DAF8DD2570465F3` | 演示 · 双长轴星界框架 | `/ponder kubejs:astral_frame` | □ | □ |
| deep_4 | 星界框架 `5DAF8DD2570465F3` | 实操 · 锻造星界框架 | `/sdbfguide open sdbf:forge_astral_frame` | □ | □ |
| tech_1 | 电力高炉 `15D102DE2394A495` | 演示 · 发电与电炉炼钢 | `/ponder ad_astra:coal_generator` | □ | □ |
| tech_1 | 电力高炉 `15D102DE2394A495` | 实操 · 电力高炉炼钢 | `/sdbfguide open sdbf:electric_steel` | □ | □ |
| tech_1 | 钢锭 `2F9AAEA563550E3F` | 演示 · 发电与电炉炼钢 | `/ponder ad_astra:coal_generator` | □ | □ |
| tech_1 | 钢锭 `2F9AAEA563550E3F` | 演示 · 加工台制粉炼钢 | `/ponder kubejs:high_carbon_iron_dust` | □ | □ |
| tech_1 | 钢锭 `2F9AAEA563550E3F` | 实操 · 电力高炉炼钢 | `/sdbfguide open sdbf:electric_steel` | □ | □ |
| tech_1 | 钢锭 `2F9AAEA563550E3F` | 实操 · 加工台制粉炼钢 | `/sdbfguide open sdbf:powder_steel` | □ | □ |
| tech_1 | 燃油精炼机 `606961105725FF7C` | 演示 · 石油与火箭燃料 | `/ponder ad_astra:fuel_refinery` | □ | □ |
| tech_1 | 燃油精炼机 `606961105725FF7C` | 实操 · 精炼一次发射的燃料 | `/sdbfguide open sdbf:rocket_fuel` | □ | □ |
| tech_1 | 附魔书（太空呼吸） `293BC8386BEEE985` | 演示 · 水、氧气与氧气罐 | `/ponder ad_astra:oxygen_loader` | □ | □ |
| tech_1 | 附魔书（太空呼吸） `293BC8386BEEE985` | 实操 · 发射前的呼吸与耐火检查 | `/sdbfguide open sdbf:space_breathing` | □ | □ |
| tech_1 | 传送门稳定器 `4A6CCBA361F14167` | 演示 · 虫洞门框与目标 | `/ponder wormhole:portal_stabilizer` | □ | □ |
| tech_1 | 传送门稳定器 `4A6CCBA361F14167` | 实操 · 记录并写入传送坐标 | `/sdbfguide open sdbf:wormhole_coords` | □ | □ |
| tech_1 | 燃煤发电机 `3BA3C4A36599BD29` | 演示 · 发电与电炉炼钢 | `/ponder ad_astra:coal_generator` | □ | □ |
| tech_1 | 燃煤发电机 `3BA3C4A36599BD29` | 实操 · 发电与充电槽 | `/sdbfguide open sdbf:coal_power` | □ | □ |
| tech_1 | 氧气装载机 `7FDE4062BD2DC285` | 演示 · 水、氧气与氧气罐 | `/ponder ad_astra:oxygen_loader` | □ | □ |
| tech_1 | 氧气装载机 `7FDE4062BD2DC285` | 实操 · 给氧气罐充氧 | `/sdbfguide open sdbf:oxygen_loader` | □ | □ |
| tech_1 | 塑料片 `04B58CD173EB1C47` | 演示 · 两条塑料路线 | `/ponder pneumaticcraft:plastic` | □ | □ |
| tech_1 | 塑料片 `04B58CD173EB1C47` | 实操 · 从 LPG 到塑料片 | `/sdbfguide open sdbf:lpg_plastic` | □ | □ |
| tech_1 | 聚合方块 `79292C56C8BD4C69` | 演示 · 聚合方块的三级框架 | `/ponder dustandash:integrated_block` | □ | □ |
| tech_1 | 灰尘源 `6F45CA42A93272AE` | 演示 · 灰尘源下方的落点 | `/ponder dustandash:dust_source` | □ | □ |
| storage | 压印器 `2C5FD8E929D9EFE2` | 实操 · 压印器的输入与输出 | `/sdbfguide open sdbf:inscriber` | □ | □ |
| storage | 能量电池 `4DD041FA7A7FC14D` | 实操 · 切换能量电池模式 | `/sdbfguide open sdbf:portable_power` | □ | □ |
| mahjong | 麻将祭坛 `7AA96C81895C53E0` | 演示 · 麻将祭坛与番数 | `/ponder riichi_mahjong_forge:mahjong_altar` | □ | □ |
| mahjong | 中 `032ECFB41D48A71C` | 演示 · 麻将祭坛与番数 | `/ponder riichi_mahjong_forge:mahjong_altar` | □ | □ |
