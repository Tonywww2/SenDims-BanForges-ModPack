# VulkanMod Forge 0.8 工厂性能测试

**本轮没有测到 VulkanMod 的帧率收益。** 在无光影、1920 × 1080、后台运行的精简副本中，与 Emberbium 相比，VulkanMod 在 17 对相同场景和轮次中全部较慢。排除空手后的 14 对窗口，VulkanMod 平均 149.4 FPS，Emberbium 平均 192.6 FPS，前者低 22.4%。这些数字仅反映本机当前运行条件下的渲染速度，画面一致性不作为本轮筛选条件。没有测试 Photon 移植后的性能。

[逐项移除清单](SDBF-VulkanMod-2026-12-14-removed.csv) · [全部三个完整批次的窗口数据](SDBF-VulkanMod-2026-12-14.csv) · [复算程序](../archive/fps-vulkan-20261214/verify.py)

## 同负载配对

| 场景 | 配对数 | VulkanMod FPS | Emberbium FPS | VulkanMod 差值 | VulkanMod P95 | Emberbium P95 |
|---|---:|---:|---:|---:|---:|---:|
| 空手 | 3 | 370.0 | 457.5 | -19.1% | 8.92 ms | 3.52 ms |
| 第一人称持刀 | 3 | 157.8 | 208.6 | -24.3% | 12.91 ms | 7.84 ms |
| 第三人称持刀 | 2 | 168.2 | 198.5 | -15.2% | 12.52 ms | 8.07 ms |
| 第三人称挥刀 | 3 | 167.2 | 205.5 | -18.6% | 12.73 ms | 8.08 ms |
| 四刀架 | 3 | 132.4 | 174.3 | -24.0% | 14.08 ms | 8.87 ms |
| 四刀架转动 | 3 | 127.6 | 178.3 | -28.5% | 14.40 ms | 8.89 ms |

表中差值以 Emberbium 为分母。每种场景取合格窗口的等权平均，P95 是各窗口 P95 的均值，越低越好。14 对非空手窗口的平均 P95 从 Emberbium 的 8.37 ms 增至 VulkanMod 的 13.39 ms。仅按两组的平均 FPS 折算，VulkanMod 要追平这批非空手窗口的 Emberbium 均值，需要提高约 29% 的吞吐量。

- 两个后端各跑完 18 个窗口。V16 的第二次第三人称持刀采样有 18/61 刻处于前台，故与 GL16 同一轮一并排除。其余 17 对均为 0/61 前台，合计 22,174 帧。没有拿前台 V14 与后台对照混算。按窗口核对 FrameTimer 与渲染刻间隔，两种计数的 FPS 差异都低于 0.5%。
- 所有有效窗口均满足尺寸、手持物、刀架数、时长、焦点状态和计数一致性检查，整机 CPU 负载采样均低于 50%。平均整机 CPU 负载为 VulkanMod 18.3%、Emberbium 25.3%。每个后端只完成一次匹配运行，采样时间短而且存在后台负载差异。结果不能直接外推到前台游玩、整包或其他硬件。
- 两个存档的工厂区域包含相同坐标和类型的 1,017 个科技方块，包括 550 个 AE 节点、168 台加工机器、255 个热力能量管道和 44 个供能方块。末次检查均有 550 个供电节点、672 个存储元件、20 个生物和 6 把刀。AE 活跃节点分别为 455 和 450，脚本均完成 2,571 次机器维护循环，向网络插入、提取各 161,024 件物品。详见 [V16 区块数据](../archive/fps-vulkan-20261214/v16/world-audit.json)和 [GL16 区块数据](../archive/fps-vulkan-20261214/gl16/world-audit.json)。
- 四刀架场景中，JFR 渲染线程采样分别有 215/287 和 117/152 落在 OBJ 模型绘制调用链。VulkanMod 栈顶经常出现 BufferBuilder 与 Face.putVertex，Emberbium 栈顶常见 ThreadLocal 访问。采样占比不能直接当作每帧耗时占比，也没有测出 Vulkan API 本身的独立开销。见 [V16 栈](../archive/fps-vulkan-20261214/v16-stacks.zip)和 [GL16 栈](../archive/fps-vulkan-20261214/gl16-stacks.zip)。
- 本轮已按要求停止渲染错误排查。V16 的能量管道、状态图标和粒子存在显示差异，结果保留。V17 在启动期间终止，没有计入。两组均有移除模组后留下的配方、标签和世界生成引用错误。V14 和 V16 在采样结束后退出时记录了 KubeJS 任务被拒绝，两次均保留了完整测量数据。

### 另一次前台运行

V14 保留 SenDims 和核电工艺，手持天顶·裂空，18 段合计 8,580 帧。空手 452.8 FPS，第一人称持刀 122.4，第三人称持刀 112.6，挥刀 126.1，四刀架 60.4，四刀架转动 63.8。该组没有相同配置的前台 OpenGL 对照，不能单独用来判断后端差距。

## 测试条件

- 2026 年 12 月 14 日，Windows 11，i7-13700K，RTX 5080，Minecraft 1.20.1，Forge 47.4.28，GraalVM Java 21，9 GiB 最大堆，ZGC。使用独立游戏目录、离线测试账号、独立存档。正式实例仍有 369 个顶层模组文件。
- [VulkanMod Forge 0.8](https://www.curseforge.com/minecraft/mc-mods/vulkanmod-unofficial-forge-port/files/9289384) 的 SHA-256 为 `c766ecde79068c65f647b65ea578631c9a8e66cb3c0933f9ec6d9fa1ff648f7a`，与上次测试相同。使用默认间接绘制、两帧队列和实体剔除。Flywheel 1.0.5 使用 `flywheel:off`。禁用 Forge 早期窗口。游戏窗口 1920 × 1080，视距 10，模拟距离 8，GUI 比例 3，关闭垂直同步，帧率滑块设为 260（不限帧）。全部关闭光影。
- 用同一模板建立新存档，保留种子，清除测试模板中的旧 Forge 注册表、玩家数据和模组维度记录。保留三个原版维度入口，移出副本中依赖已删模组的整合包世界生成配置，重新放回 UTF 所需的地物等定义。未沿用玩家存档。固定晴天、时间、相机、朝向和工厂坐标。
- 目标负载为 550 个 AE2 节点，672 个存储元件，126 台热力设备、42 台末影接口设备及配套供能方块，20 个生物。服务端循环供料、清理产物并在 AE 网内存取物品。检查供电、存储、物品流量和生物数量，未逐帧核对每台机器的工作状态。非空手场景保留 6 把快捷栏拔刀剑。脚本交替同步斩击连段，刀架放置 4 把同型号手持刀。空手和第一人称持刀用第一人称，其余场景用第三人称。
- 正式计时前预热约 68 秒。每种视角重复 3 次，每次切换先等待约 1.3 秒，从 Minecraft FrameTimer 取随后约 3.05 秒的帧时，另计 RenderTickEvent 次数用于交叉检查。P95 取帧时排序后下标 ⌊0.95 × (n − 1)⌋。各窗口的 FPS 由帧数除以总帧时得到。报告为游戏内计数，未测显示器实际呈现帧数。GPU 使用率和显存采样来自整卡，包含其他进程。

## 启动排查记录

沿用[上次 V1 至 V6 的实测记录](SDBF-FPS-2026-12-14.md)，本次从正式整合包重新复制文件，未沿用上次为定位问题临时改过的汇流文件。下面的每组都在独立目录下建立新存档。

| 组别 | 结果和下一步调整 |
|---|---|
| [V7](../archive/fps-vulkan-20261214/v7-console.txt) | 直接移出汇流、龙之研究及关联库等 18 个文件，越过上轮 CodeChickenLib 崩溃点。整合包贴图别名脚本仍需要汇流原图，在测试副本单独提供 129 个剑和天顶投射物纹理文件。 |
| [V8](../archive/fps-vulkan-20261214/v8-console.txt) | CC: Tweaked 注册显示器着色器时直接调用 GL，JVM 退出。Aether Redux 的风效编译失败。临时移除两项、外设扩展和地图相关组件。 |
| [V9](../archive/fps-vulkan-20261214/v9-console.txt) | 移除汇流使整合包地物、结构和生物群系引用无法解析。回到界面时 ApricityUI 触发原生 GL 崩溃。另有核电工艺后处理管线编译错误和数个着色器回退。 |
| [V10](../archive/fps-vulkan-20261214/v10-console.txt) | 移出核电工艺后 SenDims 引用 NCFluid 失败。这是缺失依赖，不能据此认定 SenDims 本身启动时与 VulkanMod 冲突。 |
| [V11](../archive/fps-vulkan-20261214/v11-console.txt) | 恢复核电工艺并关闭其异常和黑洞特效开关，加载阶段仍会尝试编译后处理。临时隔离世界生成配置时也移除了 UTF 的地物，导致 erode_snow 未绑定，恢复 UTF 的 worldgen 目录。 |
| [V12](../archive/fps-vulkan-20261214/v12-console.txt) | 开始进世界后 Yes Steve Model 加载纹理时因缺少 GL 上下文而崩溃。 |
| [V13](../archive/fps-vulkan-20261214/v13-console.txt) | 天境的成就弹窗 Mixin 无法注入已被 VulkanMod 改写的方法。连带移出依赖天境的扩展。 |
| [V14](../archive/fps-vulkan-20261214/v14/latest.log) | 首次跑完 18 个前台采样窗口。保留 SenDims 与核电工艺。客户端 tick 截图访问未获取的交换链图像时出现下标错误，实际手持为天顶·裂空。仅作诊断。 |
| [V15](../archive/fps-vulkan-20261214/v15/latest.log) | 移出核电工艺、SenDims，按原物品定义建刀。Last Smith 的 CommonEventsHandler.onLoadingBlade 会检查命名空间所属模组是否加载，导致四把刀为空，提前停止。改在渲染刻结束时抓图成功。 |
| [V16](../archive/fps-vulkan-20261214/v16/latest.log) | 在副本中将这四把刀的定义移到 slashblade 命名空间并保留原模型、贴图、译名。关闭依赖移除项的特殊效果，改用拔刀剑本体的注册表和状态接口。用默认人物模型，六把刀和四个刀架全部通过脚本检查。 |
| [GL16](../archive/fps-vulkan-20261214/gl16/latest.log) | 以 Emberbium 替换 VulkanMod 的 OpenGL 对照。 |

### 模组和脚本的变更范围

V14 临时移出 39 个顶层文件，另外加入 VulkanMod。V16 临时移出 41 个原文件，另加入 VulkanMod 和从核电工艺内嵌包中单独提取的 Flywheel 1.0.5，共 330 个顶层文件。GL16 保持相同的 329 个公共文件，另用 Emberbium。两边核对了测试存档初始数据、画质设置和脚本。[V16 模组名单](../archive/fps-vulkan-20261214/v16/mods.txt) · [GL16 模组名单](../archive/fps-vulkan-20261214/gl16/mods.txt) · [逐项说明](SDBF-VulkanMod-2026-12-14-removed.csv)。

精简组还隔离了整合包原有的 KubeJS 脚本和数据，仅恢复测试脚本、6 份刀具定义、UTF 所需配置和测试用资源。仍使用整合包的 HotAI 和原有客户端资源。删去的技能仅影响副本里的测试刀具，场景不包含真实 SA、招架和原有进度逻辑。此组合用于定位渲染性能，不能直接作为玩家游玩配置。

## 逐项移除依据

这 41 项并非全部独立冲突。带启动、界面或进世界崩溃记录的有 10 项，另有 2 项管线错误。回退、连带移除和预防性隔离分开统计。

| 临时移出的文件 | 分类 | 原因 |
|---|---|---|
| `aether-1.20.1-1.5.2-neoforge.jar` | 客户端崩溃 | V13，AdvancementToastMixin 与 VulkanMod 的 AdvancementToastM 同优先级改写同一方法。 |
| `aeroblender-1.20.1-1.0.1-neoforge.jar` | 连带移除 | 依赖 Aether。 |
| `aether_treasure_reforging-1.20.1-1.0.1-neoforge.jar` | 连带移除 | 依赖 Aether。 |
| `ancient_aether-0.9.10.jar` | 连带移除 | 依赖 Aether 和 AeroBlender。 |
| `bossrefactoraether-1.4.4.jar` | 连带移除 | 依赖 Aether。 |
| `deep_aether-1.20.1-1.1.7.jar` | 连带移除 | 依赖 Aether 和 AeroBlender。 |
| `lost_aether_content-1.20.1-1.2.3.jar` | 连带移除 | 依赖 Aether。 |
| `ysm-2.6.5-forge+mc1.20.1-release.jar` | 进世界崩溃 | V12，Yes Steve Model 的原生纹理加载路径报告没有可用的 GL 上下文，JVM 退出。 |
| `slashblade_sendims-1.2.1.jar` | 连带移除 | V10，自动注册依赖核电工艺 NCFluid。另有仪式着色器回退。 |
| `carbon-1.20.1.11.jar` | 启动冲突 | V1，与 VulkanMod 同时改写 ItemRenderer，Mixin 重定向失败。 |
| `ModernUI-Forge-1.20.1-3.12.0.1-universal.jar` | 启动冲突 | V2，Arc3D 初始化时调用 glGetString 导致 JVM 退出。 |
| `PickUpNotifier-v8.0.0-1.20.1-Forge.jar` | 启动冲突 | V3，创建透明缓冲时重入交换链重建，BUFFER_INSTANCE 为空。 |
| `ConfluenceOtherworld-forge-1.2.14-1.20.1-261210.jar` | 启动冲突 | V4、V5，内置 Magic Lib 的动态光照初始化、uniform 查询均用到 GL。 |
| `BrandonsCore-1.20.1-3.2.1.302-universal.jar` | 启动冲突 | V6，注册自定义着色器时进入 CodeChickenLib 编译路径。 |
| `CodeChickenLib-1.20.1-4.4.0.528-universal.jar` | 启动冲突 | V6，CCShaderInstance 直接调用 glCreateShader 导致 JVM 退出。 |
| `cc-tweaked-1.20.1-forge-1.116.2.jar` | 启动冲突 | V8，显示器 MonitorTextureBufferShader 调用 glGetUniformBlockIndex 导致 JVM 退出。 |
| `ApricityUI-forge-1.20.1-1.3.2.jar` | 界面崩溃 | V9，RenderService.clearDepthBuffer 调用 glGetBoolean 导致 JVM 退出。 |
| `aether-redux-2.0.19-1.20.1-neoforge.jar` | 管线错误 | V8，rendertype_breeze_wind 找不到 light.glsl，内置管线编译也失败。 |
| `NuclearCraft-1.20.1-1.2.40.jar` | 管线错误 | V9，nuke、black_hole 后处理管线编译失败。保留其内置 Flywheel 1.0.5 供兼容层使用。 |
| `Draconic-Evolution-1.20.1-3.1.2.621-universal.jar` | 连带移除 | 依赖 BrandonsCore 和 CodeChickenLib。 |
| `Advanced Dislocator Modify-1.20.1-1.0.0.jar` | 连带移除 | 依赖 Draconic Evolution。 |
| `derenderpatcher-1.20.1-1.3.0-forge.jar` | 连带移除 | 依赖龙之研究、两项前置及 Oculus。 |
| `toms-peripherals-1.20.1-1.3.1.jar` | 连带移除 | 依赖 CC: Tweaked。 |
| `chloride-FORGE-mc1.20.1-v2.0.1.jar` | 连带移除 | 依赖 Embeddium 接口。 |
| `flerovium-forge-1.20.1-1.2.19-all.jar` | 连带移除 | 依赖 Embeddium 接口。 |
| `Scannable JEI Compat-1.20.1-1.0.0.jar` | 连带移除 | 扫描器的 JEI 兼容组件。 |
| `ftbxaerocompat-forge-1.4.0-1.20.1.jar` | 连带移除 | 依赖 Xaero 世界地图。 |
| `XaeroPlus-2.37.3+forge-1.20.1-WM1.47.0-MM26.6.0.jar` | 连带移除 | 依赖 Xaero 世界地图。 |
| `XaeroZoomout-Forge-1.20-1.1.0.jar` | 连带移除 | 随地图移出。 |
| `emberbium-0.3.32-beta.127-mc1.20.1.jar` | 替换渲染器 | VulkanMod 接管区块渲染。 |
| `emberlens-mc1.20.1-1.8.13.jar` | 替换渲染器 | 原有光影加载器依赖 Embeddium 接口。所有测试关闭光影。 |
| `sketch_render-1.20.1-0.1.0a.jar` | 渲染路径隔离 | 使用 OpenGL 间接绘制和 SSBO。 |
| `acceleratedrendering-1.0.17-1.20.1-alpha.jar` | 渲染路径隔离 | 使用 OpenGL 加速路径。 |
| `ImmediatelyFast-Forge-1.5.5+1.20.4.jar` | 预防性隔离 | 避免额外批处理和缓冲改写。 |
| `GPUTape-1.18x-1.21x-1.0.5.1-forge.jar` | 预防性隔离 | 避免其他 GPU 调度改动。 |
| `vanillin-forge-1.20.1-1.1.3.jar` | 依赖版本选择 | V5，避免载入 VulkanMod 不支持的 Flywheel 1.0.4。 |
| `xaerominimap-forge-1.20.1-26.6.0.jar` | 预防性隔离 | 地图渲染含直接 GL 调用，未在本轮复现崩溃。 |
| `xaeroworldmap-forge-1.20.1-1.47.0.jar` | 预防性隔离 | 地图使用 GL 帧缓冲等调用，未在本轮复现崩溃。 |
| `scannable-MC1.20.1-forge-1.7.12+18ccb75.jar` | 着色器回退 | V9，scan_effect 编译失败后回退。 |
| `midnight-1.20.1-0.6.7.jar` | 着色器回退 | V9，rendertype_rift 编译失败后回退。 |
| `certain_questing_additions-forge-1.2.1.0+mc1.20.1.jar` | 着色器回退 | V9，custom_background 解析失败后回退。 |

## 数据归档

[前台 V14](../archive/fps-vulkan-20261214/v14-data.zip) · [VulkanMod V16](../archive/fps-vulkan-20261214/v16-data.zip) · [Emberbium GL16](../archive/fps-vulkan-20261214/gl16-data.zip) · [测试刀具定义](../archive/fps-vulkan-20261214/probe-declarations.zip) · [客户端脚本](../archive/fps-vulkan-20261214/v16/client.js) · [场景脚本](../archive/fps-vulkan-20261214/v16/server.js)

归档中的 verify.py 可直接使用 Python 3.11 以上版本复核有效窗口和结果。CSV 的 paired 字段标记进入对照表的窗口。
