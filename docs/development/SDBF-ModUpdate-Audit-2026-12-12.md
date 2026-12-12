# SDBF 八模组升级记录

2026-12-12 · Minecraft 1.20.1 · Forge 47.4.28 · HotAI 1.0

实际安装了 8 个桌面下载包，同时修订特供模组的两个 Mixin 类。正式实例保持 375 个顶层 JAR，HotAI 从 67 份差量变为 65 份，另有 1 个原有 class。所有更新包均校验 ZIP 完整性、Forge 标识、版本以及部署前后 SHA-256。没有写入正式存档、全局 JVM 参数或光影包。

## 逐项结论

| 模组 | 原版 → 新版 | 冲突与修复 |
| --- | --- | --- |
| [汇流来世](https://www.curseforge.com/minecraft/mc-mods/confluence/files/10168196) | 1.2.13 → 1.2.14 | 治疗事件改名，3 处注入需要适配。粒子回调泄漏已由上游修复。洞穴差量已重建。另修复新出现的物品模型变体错误。 |
| [Emberbium](https://github.com/shuttheirprayer/Emberbium/commit/3a6fe9035b022144a02cbda1164e2371026c0caf) | beta.125 → beta.127 | 新版调整网格遍历和共享调色板的写时复制。Radium 自己的 LithiumHashPalette.copy 仍可能丢失缺省值，保留其修复。热力机器的面绘制顺序修复继续生效，Emberlens 的网格注入点保留。 |
| [FTB Chunks](https://www.curseforge.com/minecraft/mc-mods/ftb-chunks-forge/files/10218557) | 2001.3.8 → 2001.3.9 | 地图绘制优化保留了 renderHud 的 minimapTextureId 字段访问。保留维度切换和领地显示，继续跳过重复绘图。上游还更改了与 AE2 共享的 [ChunkMap 返回值注入](https://github.com/FTBTeam/FTB-Chunks/commit/92a42d48a1c8953b862cf3039420c388f95cf425)。侧栏补丁属于 FTB Library。 |
| [Ixeris](https://github.com/decce6/Ixeris/compare/124f06bd5a9530d9af9529d5af885275b8be77b1...125ba271bd35e224e9d39b35884020a13f6eba98) | 4.6.11 → 4.7.0 | 主要为 SDL 和 macOS 相关改动。未找到直接针对 Ixeris 类的本地注入。 |
| [LightSpeedRe](https://github.com/kltyton/LightSpeedRe/releases/tag/2.0.16) | 2.0.15 → 2.0.16 | 资源包、着色器和异步语言加载修复。保留特供模组针对跳过标题界面和服务端启动线程池的收尾处理。 |
| [NuclearCraft](https://github.com/igentuman/NuclearCraft-Neoteric/commit/dedf65bd4c6b9957aace8aa03ae71d312fbff382) | 1.2.39 → 1.2.40 | 原方法改用 handler.getContainer() 返还容器，仍对传入的物品栈操作。保留 FluidCapabilityHandlerItemClickMixin，它在入口接管逻辑，按服务端实际持有的单件物品转移流体。 |
| [Rhenium](https://www.curseforge.com/minecraft/mc-mods/rhenium/files/10158619) | 1.1.0 → 1.1.2 | 修改模板缓存和列表分配。StructureBlockInfo 的访问器读取 NBT，已有 HotAI 复用构造器内的不可变坐标，作用不同。 |
| [XaeroPlus](https://github.com/rfresh2/XaeroPlus/releases/tag/2.37.3) | 2.37.2 → 2.37.3 | 高亮缓存收缩与 MinimapWriter 的临时世界引用释放作用不同。保留后者。配套 World Map 1.47.0、Minimap 26.6.0 不变。 |

## 汇流适配

- [治疗事件改名](https://github.com/Magic-team-jvav/confluence/commit/504ca5d2395194218396864dd61cf001117bd20f) 后，LivingEntityEvents 只有 heal$Lowest。特供模组原配置要求注入成功。HealBuffBlockMixin 和 VitalCrystalMixin 现兼容两个完整方法名，继续分别保留活力水晶 ×1.05、红心灯笼 ×1.05、生命篝火 ×1.025。锋利穿甲仍按整合包设定。已通过 git apply --check、Java 17 目标编译和游戏加载。外部 SlashBlade-SenDims 源码库未写入，[可合并的源码补丁](../tools/confluence_heal/SDBF-Confluence-heal-1.2.14.patch) 供后续特供 JAR 重建使用。
- 核对 [1.2.14 源码](https://github.com/Magic-team-jvav/confluence/commit/e5c7a10b60251afabd9b4e3093fe63de1a510265) 和桌面 JAR。实包内嵌 ParticleStorm 1.7.2、Magic Lib 1.3.3、TerraCurio 1.3.4。[1.7.1](https://github.com/westernat/ParticleStorm/commit/ed550f5ffb67c0c1e19eb19169c25ed431c4ed05) 用重载计数器替代静态回调列表，[1.7.2](https://github.com/westernat/ParticleStorm/commit/18a8d3179bd95108fd2e70efd75bc7f4bd540c94) 增加空值保护。撤下 GeckoLibHelper、AnimatableInstanceCacheMixin、AnimationControllerMixin 三份旧差量。玩家动画、保险箱和祭坛的输入类未变，三份修复均保留。上游的存钱罐读档、JEI 多变体填充与本地 GeckoLib 引用、JEI 负缓存修复分别处理不同问题。
- 洞穴生成器改为校验新输入。大理石洞、花岗岩洞、微光湖的输入类发生变化，重新生成四份差量，猩红洞差量与原来相同。每个结构覆盖 104 项边界检查，另有共 20 条固定种子轨迹和 24 组时间回放。此处没有重新测量完整世界生成吞吐量。
- 首轮出现 25 条汇流模型烘焙失败，涉及向导巫毒娃娃、魂、露西斧和宝藏袋。新 [ModClientSetups 补丁](../tools/confluence_models/README.md) 只恢复 Forge 物品所需的 inventory 变体，二次启动汇流相关失败为 0。其他模组原有的 6 条烘焙失败仍在。

## 复核范围

两次均使用独立副本、临时世界和 Photon 进入游戏。首轮用正式配置的 34 个启动脚本、14 个客户端脚本、148 个服务端脚本，加载阶段无脚本错误。第二轮追加一个仅供测试的探针，加载了核电流体处理器和两个 FTB 界面类。探针的局部变量 type 与环境重名，三条记录语句未完成，另从 Mixin 调试记录确认三个回调参与转换。该探针不在正式实例中。两轮都在进入游戏后结束测试进程，未用玩家存档测跨版本迁移，未手动操作流体槽、领地界面，也未做独立服务端联机测试。

现有日志中的 sidebar_buttons.json 写入拒绝、Emberbium 注入提醒、三个核电流体标签缺失和 prefix_melee_only 的旧条目在升级前已有。此轮未改变相关配置。XaeroPlus 按 GitHub 官方发布文件校验并更新了 Prism 的本地索引，旧 CurseForge 文件编号未沿用，后续在启动器里可能需要重新关联更新源。

## 恢复与文件

[升级前备份](../archive/update-audit-20261212-4d1c/SDBF-pre-update-20261212.zip) 内含此次被替换、撤下的旧文件和 SHA-256 对照清单。恢复时先退出游戏，核对清单中 after 与当前文件相符，仅撤下 before 为空的新增文件，再将备份中原文件按相对位置恢复。避免将两版 JAR 同时置于 mods。备份不含存档。

正式实例 [重建与核对记录](../archive/update-audit-20261212-4d1c/checks.zip) 包括 13 组共 22 份清单内差量的重建、HotAI 回放与已安装哈希比对。拔刀剑手持渲染另通过 98,304 组选路、383,544 个打包顶点与 23,700 个透明度回退顶点比对。以上不代表逐项运行了所有 65 份差量的功能测试。

桌面的八个下载副本均与正式实例哈希一致。桌面超出当前写入权限，自动清理未执行成功。

| 新文件 | SHA-256 |
| --- | --- |
| `ConfluenceOtherworld-forge-1.2.14-1.20.1-261210.jar` | `ae2c52fe61f6722c165cf3dbfd7bf74c59b4046a8ba2e17c3d7ee5387ce13046` |
| `emberbium-0.3.32-beta.127-mc1.20.1.jar` | `7133b7598bba3656f81dad65429638eed2f52c164c21cabde0a176bcdb1d76ff` |
| `ftb-chunks-forge-2001.3.9.jar` | `034f71332ec58a4d3b9fb0a750492aa63ec68e8f0d4f59804d0936cf7c50bbd3` |
| `Ixeris-4.7.0-1.20.1-forge.jar` | `7f9ced053b886d76ed9b0717f1161c8dd7fc0ad68b6af27162dbeb1d0610a418` |
| `lightspeed-1.20.1-2.0.16.jar` | `f0b6e7867fa83f553f72d8a4ced6b162040f225c53fa4f90585fdee6fafa61b9` |
| `NuclearCraft-1.20.1-1.2.40.jar` | `267864ed78b44f8b96091e79116fb8328520ce94fccca8933920affe82363b8a` |
| `rhenium-1.1.2.jar` | `054fb75bd2ff7e36450772a681de7020412aca33d351bace82c2ac8d5bb0dc50` |
| `XaeroPlus-2.37.3+forge-1.20.1-WM1.47.0-MM26.6.0.jar` | `c9853454a2b8acbaf0e9e0dcf32b29937bc964fca3d193d8b91fd50e67b5346e` |
