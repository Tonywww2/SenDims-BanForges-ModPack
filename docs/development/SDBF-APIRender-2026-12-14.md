# APIRender 与 Vulkan 实机排查

2026 年 12 月 14 日，Windows 11，RTX 5080，i7-13700K，Minecraft 1.20.1，Forge 47.4.28。测试全部在独立副本中进行。

## 结论

目前保留原生 OpenGL 和 Photon SDBF。七次启动包含五次 APIRender Vulkan、一次 APIRender DirectX 12 和一次原生 OpenGL 对照。完整整合包的两次 Vulkan 尝试都在进入可测场景前崩溃。精简组可以跑完，但 Vulkan 在前台漏画角色、生物和刀具，游戏内关闭 Photon 后仍能复现。DX12 能显示这些对象，开启 Photon 时仍缺少地面投影。当前证据无法确认同画质下的性能提升，暂缓移植 Photon。

[OpenGL 对照](../archive/fps-api-20261214/gl1/gl1-rack1.png) · [Vulkan](../archive/fps-api-20261214/av5/av5-rack1.png) · [Vulkan 关光影](../archive/fps-api-20261214/av5/av5-off-rack1.png) · [DX12](../archive/fps-api-20261214/ad1/ad1-rack1.png) · [全部采样窗口](SDBF-APIRender-2026-12-14.csv)

## 测试方法

- 使用 [APIRender 4.1.1r Forge 发行版](https://www.curseforge.com/minecraft/mc-mods/apirender/files/10247170)，SHA-256 为 `998654cd4fc5ce4b016343e37a0cb50653d7d7e9c2b9abaffd29916145c53547`。APIRender 在 LWJGL 下翻译现有 OpenGL 调用。它和 [VulkanMod 0.8](https://www.curseforge.com/minecraft/mc-mods/vulkanmod-unofficial-forge-port/files/9289384) 是两条不同的渲染路径，测试中不共存。
- GraalVM Java 21、9 GiB 最大堆、ZGC，关闭 Forge 早期窗口。1920 × 1080，视距 10，模拟距离 8，关闭垂直同步和游戏内限帧。使用原包 Photon SDBF 的自定义预设，阴影分辨率 1024。保留原有 KubeJS、SenDims、HotAI 及内容模组，移出的渲染组件逐组列出。
- APIRender 设置 `presentcap=0`、`skiphidden=false`、`framegen=false`、`upscale=off`、`async=true`、`maxahead=2`、`shadercompat=true`、`modfixes=false`。[项目说明](https://www.curseforge.com/minecraft/mc-mods/apirender) 提醒默认节能设置可能让游戏计数高于实际绘制数量。测试没有启用插帧。
- Java 侧的 OpenGL 渲染器字符串在 Vulkan 下仍显示 Direct3D 12。通过解包比对加载的 DLL 哈希、原生后端初始化日志以及提交计数来核实实际 API。Vulkan 版本的 DLL SHA-256 为 `ba0bc60f1101664749468cf26d6e384e6b43469a472fb1ef3bf7436a28c354f7`。目录名和日志文件名 `dx12gl_d3d12.log` 也不能单独作为后端判断依据。
- 相同初始存档分别重建工厂，目标为 168 台机器和供能设施、550 个供电 AE 节点、672 个存储元件、20 个生物。脚本循环补料、清理产物并向 AE 存取资源。非空手窗口保留 6 把快捷栏刀具，选中天顶·伪「神威」。服务器能确认世界和网络存在，机器逐台是否持续运转没有逐帧核验。
- 使用 FrameTimer 中的逐帧耗时，计时约 3.05 秒，预先等待约 1.3 秒。使用游戏内截图核对工厂、人物、刀具、地面和 HUD。逐段检查光影开关、前台状态与分辨率。JFR 的整机 CPU 负载每段通常只有 2 至 3 个采样，作为粗略参考。Windows 拒绝 PresentMon 的 ETW 会话，未获得显示器实际收帧数据。驱动记录为整卡使用量，包含其他应用。


## 已定位的问题

1. **AV1，完整整合包，Vulkan，报告 GL 4.6。** [崩溃栈](../archive/fps-api-20261214/av1/crash-2026-12-14_17.32.36-client.txt) 指向 ModernUI 3.12.0.1 的 Arc3D。GL 4.2 或支持 `ARB_internalformat_query` 时，`GLCaps_GL` 使用纹理格式查询建立支持的采样数。当结果为空，`GLCaps.getRenderTargetSampleCount` 第 1107 行对空数组取第一个元素导致崩溃。尚未独立验证所有内部格式的返回值。
2. **AV2，完整整合包，Vulkan，报告 GL 3.3。** 这条兼容路径通过了 ModernUI 初始化，原生后端确认在 RTX 5080 上运行。Emberlens 创建世界管线时，`deferred4_a` 所需的计算着色器不可用，自动关闭光影。随后 Sketch Render 的 `PersistentReadSSBO` 调用 GL 4.4 的 `glBufferStorage` 导致 [JVM 致命错误](../archive/fps-api-20261214/av2-console.txt)。因此直接降低报告版本不能解决完整整合包问题。
3. **AV3，Vulkan，GL 4.6，只移出 ModernUI。** 进世界并加载了 Photon，四刀架场景可见天空、HUD 和一把刀，缺失地面、人物、工厂和刀架。[原生日志](../archive/fps-api-20261214/av3/dx12gl_d3d12.log) 包括 `_flw_instances` 采样类型不支持、SSBO 绑定缺失、图像拷贝因类型或格式不同而跳过。Carbon 报告 Iris 实例渲染不可用后回退。17:44:15.517 的原生计数显示 244,509 次绘制被跳过，计数单位为绘制调用，不能当成丢帧数。以上现象同时出现，未逐项确定因果。曾尝试切换到关闭光影，日志随后显示 Photon 被重新加载，标签为 off 的 6 段实际均开启光影。另有一个 empty3 窗口实际关了光影。该次 24 段均未全程前台，全部排除。


4. **AV4，Vulkan，GL 4.6，精简组。** 在 AV3 基础上移走 Sketch Render 和 Accelerated Rendering，把 Flywheel 设为 `flywheel:off`。三项同时改变，不能单独归因。[截图](../archive/fps-api-20261214/av4/av4-rack1.png) 中工厂和地面恢复，人物在预热时出现，随后在第三人称和刀架场景消失，地面缺少投影，快捷栏图标也不完整。原生日志仍提示 SSBO 绑定和复制问题。该轮前期整机可用物理内存一度约 0.6 GiB，启动耗时异常，接近隔离客户端的超时上限时主动结束，保留 5 段后台样本。
5. **AD1，DirectX 12，GL 4.6，精简组。** 确认原生 DLL 匹配 DirectX 12，日志确认 RTX 5080 上以 1920 × 1080 运行。[开 Photon](../archive/fps-api-20261214/ad1/ad1-rack1.png) 时人物、生物、快捷栏、机组、刀刃和发光组可见，刀架和机组的地面投影缺失。关闭 Photon 后[常规圆形实体阴影可见](../archive/fps-api-20261214/ad1/ad1-off-rack1.png)。[日志](../archive/fps-api-20261214/ad1/dx12gl_d3d12.log) 出现 `texture2D` 翻译失败和 `shieldEffect` 返回路径不完整。龙之研究的 `energy_core.fsh` 和 `test.fsh` 均含同名函数，无法凭函数名确定具体程序。部分后台 FXC 二次编译失败可能仍有 DXC 结果可用，未将它们全部视为丢失绘制。
6. **GL1，原生 OpenGL，精简组。** 移出 APIRender，保留其他条件。确认客户端报告 NVIDIA OpenGL，未加载 APIRender。相同场景的[刀架和机组投影](../archive/fps-api-20261214/gl1/gl1-rack1.png) 均可见。正式实例 369 个模组的[上轮截图](../archive/fps-render-20261214/actual-rack1.png) 同样保留投影。精简组不等同于用户正式使用的配置。
7. **AV5，Vulkan，GL 4.6，精简组前台复测。** [DLL 校验](../archive/fps-api-20261214/av5/api-dll.json)和[原生日志](../archive/fps-api-20261214/av5/dx12gl_d3d12.log)确认使用 RTX 5080 上的 Vulkan 1.4.357，1920 × 1080。30 段全部为 61/61 前台采样。[预热](../archive/fps-api-20261214/av5/av5-warm.png)能看到角色，随后[第三人称持刀](../archive/fps-api-20261214/av5/av5-third1.png)和[四刀架](../archive/fps-api-20261214/av5/av5-rack1.png)漏画角色、生物和多个快捷栏图标。18:15:52 从游戏内关闭 Photon 并重载，后续 15 段均确认关闭。[关闭后](../archive/fps-api-20261214/av5/av5-off-rack1.png)依旧缺少角色、生物和部分刀具，可对比[同机位原生画面](../archive/fps-api-20261214/gl1/gl1-off-rack1.png)。[游戏日志](../archive/fps-api-20261214/av5/latest.log)末次核验仍有 20 个生物、6 把快捷栏刀具和 550 个供电节点。原生层记录了 SSBO 绑定 1 缺少缓冲，另有两种图像拷贝因格式或类型差异被跳过。尚无证据把某个具体对象的缺失归因到其中某一条日志。

### 画面核对

用同一机位的首张四刀架截图复核。光影开启时，左侧刀架地面区域的暗像素占比，GL1 为 12.36%，AV5 和 AD1 均为 0%。快捷栏局部蓝色像素占比，GL1 为 11.06%，AV5 为 1.00%，AD1 为 10.97%。这些数值用于辅助识别投影和图标差异，不能直接换算成物体数量。

在 1920 × 1080 截图上按横纵间隔 2 像素采样。地面范围 x=420…684、y=824…886，暗像素按 0.2126R + 0.7152G + 0.0722B < 96 计。快捷栏范围 x=697…1015、y=1020…1072，蓝色按 B > 115 且 B − R > 50 计。截图在每种场景第一次进入的第 12 刻采集，计时从第 26 刻开始，无法逐帧验证所有重复窗口。

## 独立 VulkanMod 0.8

沿用[前一轮六次启动的日志](SDBF-FPS-2026-12-14.md)，本轮重新下载同一 Forge 发行包做字节码核对，没有再次重复这六次启动。[调用核对结果](../archive/fps-api-20261214/vulkanmod-ccl.json) 显示，`GlFunctionRegistry` 为 `glCreateShader`、`glCompileShader` 等调用注册了 `registerUnsupported`。CodeChickenLib 4.4.0.528 的 `CCShaderInstance.compileProgram` 直接调用这两个接口，正好对应之前的原生崩溃点。切换受支持的 Flywheel 版本不会补齐这些接口。

即使解决了启动，[0.8 的公开光影 API](https://github.com/imjonasyt-byte/VulkanForge/blob/3237ad46e33dcb387fda4fc4e7f8431c4b3642da/docs/addons/shader-loader.md#L62) 也缺少 Photon 需要的自定义渲染阶段、深度、计算和阴影路由。本轮跑出画面的是 APIRender 翻译路径。

## 帧时

五次进入世界的测试共保留 119 段、68,847 条 FrameTimer 记录，含诊断用的无效样本。下表仅列完成全流程的三组。GL1 与 AV5 全程前台，AD1 全程后台，仅用于检查 DX12 自身表现。三组分别有 366、367、367 个模组文件，差异为 APIRender。GL1、AV5、AD1 的末次 AE 活跃节点数分别为 443、455、457，均有 550 个供电节点。不同运行之间机器状态和后台负载有波动。

每格给出 **游戏内平均 FPS / P95 帧时毫秒（窗口数）**。先由每段的平均帧时求 FPS，并取排序后下标 ⌊0.95 × (帧数 − 1)⌋ 的值作为该段 P95，再对有效窗口等权平均。筛掉光影状态、分辨率、手持物或焦点不符的窗口。另用整机 CPU 负载低于 50% 作为诊断筛选条件，减少并行任务的干扰，因此剔除 GL1 一段、AV5 两段、AD1 两段。该阈值是本轮分析选择，CSV 保留原始窗口及标记。破折号表示无合格窗口。

| 光影 | 场景 | GL1 原生 OpenGL 前台 | AV5 Vulkan 前台 | AD1 DX12 后台 |
|---|---|---:|---:|---:|
| Photon | 空手 | 236.7 / 7.04 (1) | 358.7 / 5.55 (2) | 361.3 / 5.49 (2) |
| Photon | 第一人称持刀 | 107.0 / 12.83 (3) | 128.9 / 11.35 (3) | 137.3 / 10.61 (3) |
| Photon | 第三人称持刀 | 138.9 / 10.69 (3) | 160.1 / 9.56 (2) | 187.3 / 8.68 (3) |
| Photon | 第三人称挥刀 | 140.9 / 10.55 (3) | 150.0 / 10.24 (3) | 177.9 / 9.17 (3) |
| Photon | 四刀架 | 108.4 / 13.10 (3) | 119.9 / 12.41 (3) | 130.4 / 11.31 (3) |
| Photon | 四刀架转动 | 105.8 / 13.11 (1) | — | 110.5 / 14.73 (1) |
| 关闭 | 空手 | 298.2 / 6.16 (2) | 567.6 / 2.36 (2) | 491.3 / 3.27 (2) |
| 关闭 | 第一人称持刀 | 149.7 / 9.94 (3) | 165.5 / 9.16 (3) | 158.3 / 9.69 (2) |
| 关闭 | 第三人称持刀 | 176.0 / 9.00 (3) | 201.4 / 8.00 (3) | 224.3 / 7.46 (3) |
| 关闭 | 第三人称挥刀 | 189.3 / 8.35 (3) | 197.4 / 8.22 (3) | 225.9 / 7.48 (2) |
| 关闭 | 四刀架 | 153.6 / 9.70 (3) | 173.6 / 8.88 (3) | 185.2 / 8.38 (3) |
| 关闭 | 四刀架转动 | 141.5 / 10.59 (1) | 162.5 / 9.74 (1) | 174.4 / 9.25 (1) |

两个前台组按场景和轮次配对后，开 Photon 的第一人称持刀为 107.0 与 128.9 FPS（三对），第三人称持刀为 145.8 与 160.1 FPS（两对），挥刀为 140.95 与 150.00 FPS（三对），四刀架为 108.4 与 119.9 FPS（三对）。第三人称持刀配对时同时剔除 GL1 的第一段，所以与上表按各组分别筛选的均值不同。四刀架首轮 GL1 为 108.17，AV5 为 96.28 FPS，后两轮方向相反。样本时间短且画面缺失，无法由这些计数推算玩家实际能获得的增幅。

### 整卡监控

| 组别 | 光影 | 整卡使用率中位数 | 整卡已用显存中位数 | 样本数 |
|---|---|---:|---:|---:|
| GL1 | Photon | 26% | 3751 MiB | 19 |
| GL1 | 关闭 | 14% | 3390.5 MiB | 22 |
| AV5 | Photon | 30% | 3788 MiB | 19 |
| AV5 | 关闭 | 13% | 3484 MiB | 21 |
| AD1 | Photon | 25.5% | 4369.5 MiB | 22 |
| AD1 | 关闭 | 14% | 4009 MiB | 17 |

只取时间戳位于上表有效窗口内的驱动采样，每约两秒一条。数据包含其他进程的使用量，缺少独立进程的显存统计。原生 Vulkan 日志中部分 GPU 计时显示零次读取，无法据此估算实际 GPU 帧时。整卡记录见 [GL1](../archive/fps-api-20261214/gl1/gpu.csv)、[AV5](../archive/fps-api-20261214/av5/gpu.csv)、[AD1](../archive/fps-api-20261214/ad1/gpu.csv)。

## 后续排查顺序

1. 先用精简组从启动时就禁用光影，在第三人称和第一人称之间切换，再对比预热与刀架画面。此次只测了运行中关闭光影，尚未排除残留状态。
2. 如冷启动仍漏画，先缩小到原版实体、物品图标和刀具三个独立场景，检查缓冲绑定和拷贝路径。若仅热切换后异常，优先检查着色器重载后的资源绑定。对 DX12 先查阴影通道。
3. 修复或绕开 ModernUI 和 Sketch Render 的启动问题后，逐一恢复精简组移出的组件与 Flywheel。只有完整场景能稳定显示，再做多次交替前台测试并核对实际呈现帧数。

## 复算与归档

[复算脚本](../archive/fps-api-20261214/summarize.py)读取同目录下的 ZIP 和 CSV，校验帧数、FPS、P95、P99、光影状态并输出表格。原始帧时见 [AV3](../archive/fps-api-20261214/av3-data.zip)、[AV4](../archive/fps-api-20261214/av4-data.zip)、[GL1](../archive/fps-api-20261214/gl1-data.zip)、[AV5](../archive/fps-api-20261214/av5-data.zip)、[AD1](../archive/fps-api-20261214/ad1-data.zip)。测试用的[客户端脚本](../archive/fps-api-20261214/av5/client.js)、[场景脚本](../archive/fps-api-20261214/av5/server.js)和[后端设置](../archive/fps-api-20261214/av5/requested.properties)均在本地归档中，未安装到正式实例。
