# SDBF 原生 OpenGL 帧生成测试

2026-12-15 · Minecraft 1.20.1 · Forge 47.4.28 · Windows 11 · RTX 5080 · NVIDIA 621.40

## 正式实例部署

2026-12-15 后续部署已完成。370 个模组中以 ForgeGGTU 1.2.4 替换 APIRender 4.1.1r，保留 GPUTape、Carbon、Accelerated Rendering 和 Photon SDBF。Forge 早期窗口已恢复。首次启动默认关闭帧生成、超分和额外帧率面板，GGTU 不会自动调整光影预设、后处理或抗锯齿。

进入 [选项页底部的 GGTU 设置](../archive/ggtu-install-20261215/check/check-settings.png)，把“帧生成”由“否”调为“x2”即可开启，改回“否”即可关闭。G、U 已分配给其他模组，两个新增快捷键默认未绑定，可在按键控制中自行设定。

- SenDims 保持 1.2.1。移除 11 个 DX12 专用 Mixin、4 个辅助类及相应注册和映射。保留 OpenGL 也适用的传送门粒子修复、Lightspeed 提示位置修复、拔刀剑 OBJ 提交和合批。正式版独有的 193 个条目均原样保留。[构建日志](../archive/ggtu-install-20261215/build.log)和[合并记录](../archive/ggtu-install-20261215/merge.json)列出了产物与差异。
- 在隔离副本验证 [关闭](../archive/ggtu-install-20261215/check/check-off.png)、[2 倍](../archive/ggtu-install-20261215/check/check-x2.png)、[创造背包](../archive/ggtu-install-20261215/check/check-bag.png)、[返回世界](../archive/ggtu-install-20261215/check/check-back.png)及[再次关闭](../archive/ggtu-install-20261215/check/check-reoff.png)。[运行日志](../archive/ggtu-install-20261215/check/latest.log)显示 2 倍稳定后生成帧数与真实帧数相同，关闭后归零。本次仅验证功能，未复测屏幕呈现率。正式实例全部 JAR 与这次验证的副本逐文件校验一致。
- 服务端排除 GGTU 和其配置。客户端打包时重置为关闭，并去掉测试机显卡信息。已匹配并验证 [CurseForge 文件 10033670](https://www.curseforge.com/minecraft/mc-mods/ggtu/files/10033670)。变更前的源码、模组及配置位于整合包根目录 `.sdbf-backups/apirender-before-ggtu-20261215/`。

## 初测结论

原包 APIRender 的 OpenGL 路径未激活 DLSS、XeSS 或 XeSS 帧生成。对测试窗口所在的 144 Hz 屏幕，建议默认关闭插帧，在持续低于刷新率的重负载场景按需选择 GGTU 2 倍。3 倍消耗更多真实帧，超过刷新率的计数无法转化为同等数量的完整显示帧。以下为部署前在隔离副本中进行的对比测试。

## 测试条件

在隔离副本中启动离线客户端，复用同一份世界模板和场景脚本。第三人称，玩家持刀，快捷栏共 6 把刀，4 个刀架，20 个生物，550 个通电的 AE 节点，672 个存储单元，机器和网络持续收发物品。[场景脚本](../archive/dx12-upscale-20261215/ggtu/server.js)和[运行记录](../archive/dx12-upscale-20261215/ggtu/summary.txt)保留了供电、流量与实体统计。

- Photon `photon_v1.4_sdbf.zip`，1920 × 1080 窗口，视距 12，模拟距离 8，关闭垂直同步，游戏帧率上限设为 260。原包的 APIRender 对照还测了关闭光影。各模组与光影版本可用 [SHA-256 清单](../archive/dx12-upscale-20261215/tested.sha256)核对。
- 每次加载后预热，帧生成测试每档取约 7.7 秒。转视角时围绕正前方左右摆动 33°。每个档位都有切换后的稳定期，截图安排在取样开始前。世界仍在运行，前后负载不同，只在同一客户端的相邻档位内比较。
- 世界帧率按连续两次世界渲染间的时间计算，GGTU 第一轮用 RenderTick 近似，第二轮同步核对世界渲染事件。P95 是其中第 95 百分位的帧间隔，越低越好。模组计数或客户端输出循环不代表显示器实际显示的帧数。Windows 拒绝了本次 PresentMon 的 ETW 跟踪请求，未测得屏幕呈现率、输入延迟或端到端帧间隔。
- [帧生成汇总](../archive/dx12-upscale-20261215/framegen.csv)由[统计脚本](../archive/dx12-upscale-20261215/framegen.py)生成。[全量计时](../archive/dx12-upscale-20261215/timings.csv)含失败、异常画面及短窗口，不能直接用其 FPS 计算增益。

## GGTU

[GGTU 1.2.4](https://modrinth.com/mod/ggtu/version/n9K43vEy) 只开帧生成，关闭超分、自动停用和按刷新率锁帧，质量设为 QUALITY。第一轮在副本移出 APIRender 和 GPUTape，放入 GGTU，共 369 个 JAR。

[FramePresentHook](../archive/dx12-upscale-20261215/FramePresentHook.txt) 在生成与提交路径中记录插帧数量，[FrameGenStats](../archive/dx12-upscale-20261215/FrameGenStats.txt) 会扣除追帧跳过的帧，还会将插帧加进游戏的 FPS 计数。这里用 RenderTick 间隔计算游戏帧率，另取每档 7 次模组读数求额外帧和合计的均值。两个窗口没有完全对齐，不能把不同列直接相加。

| 第一轮 | 游戏 FPS | P95 毫秒 | 模组额外帧/秒 | 模组合计帧/秒 |
|---|---:|---:|---:|---:|
| 静止，关闭 | 140.7 | 10.71 | 0 | 141.4 |
| 静止，2 倍 | 120.2 | 12.19 | 119.4 | 238.9 |
| 静止，3 倍 | 118.3 | 12.19 | 232.0 | 348.1 |
| 转视角，关闭 | 120.2 | 11.72 | 0 | 122.4 |
| 转视角，2 倍 | 115.4 | 11.88 | 118.0 | 236.0 |
| 转视角，3 倍 | 105.7 | 12.78 | 211.4 | 317.1 |
| 静止，再次关闭 | 161.2 | 9.11 | 0 | 160.7 |

[2 倍档截图](../archive/dx12-upscale-20261215/ggtu/ggtu-double1.png)可检查地形、机器和 HUD，但游戏主缓冲截图没有捕获 GGTU 后续异步输出的中间帧，无法评定刀光、粒子或 HUD 的动态重影。静止时关闭档前后相差 20.5 FPS，不能仅凭第一轮判断精确的性能代价。

### 第二轮保留 GPUTape

与[正式包清单](../archive/dx12-upscale-20261215/baseline/mods.txt)相比，[复测清单](../archive/dx12-upscale-20261215/ggtutape/mods.txt)只用 GGTU 替换了 APIRender。测试顺序为关闭、2 倍、关闭、3 倍、关闭、2 倍、关闭。七段均在转视角，取样前先转动 2.5 秒。世界渲染完成事件和 RenderTick 计数在各次采样时一致。[日志](../archive/dx12-upscale-20261215/ggtutape/latest.log)确认游戏窗口使用 144 Hz 显示器，模组启用了独立 OpenGL 呈现线程。

| 对照与设置 | 世界 FPS | 世界 P95 毫秒 | 模组额外帧/秒 | 模组合计帧/秒 | 世界 FPS 变化 |
|---|---:|---:|---:|---:|---:|
| 两次 2 倍测试前后的四段关闭档均值 | 123.25 | 11.56 | 0 | 123.5 | — |
| 2 倍，两次均值 | 110.6 | 12.57 | 110.5 | 221.0 | −10.3% |
| 3 倍前后的两段关闭档均值 | 124.7 | 11.46 | 0 | 125.2 | — |
| 3 倍，一次 | 108.0 | 12.70 | 215.6 | 323.3 | −13.4% |

均值按每段数据等权计算，P95 列取各段 P95 的均值。2 倍与 3 倍的模组合计分别增加约 79% 和 158%，这些百分比仅适用于模组计数。真实渲染变慢，无法据此推断操作延迟改善。

- [关闭](../archive/dx12-upscale-20261215/ggtutape/ggtutape-nativeA2.png)、[2 倍](../archive/dx12-upscale-20261215/ggtutape/ggtutape-doubleC2.png)、[3 倍](../archive/dx12-upscale-20261215/ggtutape/ggtutape-tripleB2.png)的样本中能看到地面和机器外壳。
- 2 倍下[打开创造背包](../archive/dx12-upscale-20261215/ggtutape/ggtutape-doubleBag.png)后，背景模糊且仍可见，物品提示有文字。[关闭背包](../archive/dx12-upscale-20261215/ggtutape/ggtutape-doubleBack.png)后世界正常。这个检查仅覆盖一次创造背包开关，未覆盖所有容器、拔刀剑连段或长时间游玩。

## Purescale

[Purescale Normal 1.3.5](https://modrinth.com/mod/purescale/version/5ndI0hzU) 使用 Classic 路径。副本移出 APIRender 与 GPUTape，关闭超分、真实帧上限和动态分辨率，保留帧间隔控制。分别统计客户端 RenderTick、世界 AFTER_LEVEL 和相机事件。后两项每档都一致，且与模组日志中的生成比例相符。[测试脚本](../archive/dx12-upscale-20261215/purescale/startup.js)与[原始日志](../archive/dx12-upscale-20261215/purescale/latest.log)可复核。

| 场景 | 世界 FPS | 世界 P95 毫秒 | 客户端循环/秒 |
|---|---:|---:|---:|
| 静止，关闭 | 136.3 | 10.72 | 136.3 |
| 静止，重投影 2 倍 | 70.2 | 17.80 | 140.4 |
| 静止，重投影 3 倍 | 47.2 | 24.60 | 141.7 |
| 转视角，关闭 | 121.0 | 11.73 | 121.0 |
| 转视角，重投影 2 倍 | 59.6 | 20.10 | 119.2 |
| 转视角，重投影 3 倍 | 39.5 | 27.90 | 118.6 |
| 转视角，光流 2 倍 | 59.7 | 19.98 | 119.5 |
| 静止，再次关闭 | 160.2 | 9.10 | 160.1 |

[重投影生成帧](../archive/dx12-upscale-20261215/purescale/purescale-triple2-generated.png)与[光流生成帧](../archive/dx12-upscale-20261215/purescale/purescale-flow2-generated.png)能看到机器、地面与 HUD。转视角时，插帧的客户端循环频率和关闭档相近，真实世界更新明显变慢。这组设置不适合本包默认开启。

## APIRender 4.1.1r 的 OpenGL 路径

原包保留 370 个 JAR。[原始配置](../archive/dx12-upscale-20261215/initial-config.properties)的 `enabled=false` 对应原生 OpenGL。即使配置仍保留 `api=dx12`、`upscale=dlss`、`framegen=xess`，也无法据此断定相应功能正在运行。

独立调用包内原生库，测了关闭、DLSS、XeSS、单开 XeSS-FG、DLSS 配 XeSS-FG、XeSS 配 XeSS-FG 六组。首次加载和再次应用后全部为 `upscaleActive=0`、`FGactive=0`、`lowSize=0`。[测试代码](../archive/dx12-upscale-20261215/OpenGLStats.java)和[原包组合返回值](../archive/dx12-upscale-20261215/probe-current.txt)保留了选择值与活动值。

完整客户端另测[原配置](../archive/dx12-upscale-20261215/opengl/modules.tsv)、[全关](../archive/dx12-upscale-20261215/baseline/modules.tsv)、[单开 XeSS](../archive/dx12-upscale-20261215/xess/modules.tsv)。共 216 次模块采样，未看到对应 DLSS、XeSS 或 XeSS-FG 运行库加载，APIRender 日志也显示 `render=0 present=0 native=0`。三组均有大面积地面和机器外壳缺失，[全关且开光影](../archive/dx12-upscale-20261215/baseline/baseline-photon.png)和[全关且关光影](../archive/dx12-upscale-20261215/baseline/baseline-plain.png)也能复现。剔除这些组的帧率结果。当前实验未单独定位缺失地形的根因。

## 其他实现的有效性

### MC-DLSSFG

[MC-DLSSFG 0.1.0-alpha+opengl](https://github.com/Tunanodra/MC-DLSSFG) 在隔离副本替换 APIRender，移出 GPUTape。游戏使用 OpenGL，模组启用 Vulkan 互操作。已初始化 Streamline，[模块采样](../archive/dx12-upscale-20261215/mcfg/modules.tsv)包含 `nvngx_dlssg.dll`。

- 2 倍与 3 倍档转视角时，真实渲染分别为 113.0 和 115.0 FPS。启动时开启了帧生成，随后切到关闭档时 `present=true` 仍在，无法作为干净的关闭基准。
- [64 次状态采样](../archive/dx12-upscale-20261215/mcfg/summary.txt)均为 `status=0`、`presented=1`。按 [NVIDIA Streamline 定义](https://github.com/NVIDIA-RTX/Streamline/blob/main/include/sl_dlss_g.h#L873-L875)，该字段是自上次查询以来的呈现数，模组也会读取它。[模组实现](../archive/dx12-upscale-20261215/mc-DLSSGRuntime.txt)在差分无效时把实帧乘以设定倍数。面板读数无法证实实际翻倍，本轮也无法据此判定零插帧。
- 额外开启 1.5 倍超分，内部 1280 × 720，输出 1920 × 1080。在 2 倍帧生成设置下，[DLSS 画面](../archive/dx12-upscale-20261215/mcfg/mcfg-dlss1.png)可见完整场景，静止实帧 129.5 FPS，同进程同设置的[原分辨率](../archive/dx12-upscale-20261215/mcfg/mcfg-double1.png)为 124.4 FPS，单次差约 4%。[XeSS 画面](../archive/dx12-upscale-20261215/mcfg/mcfg-xess1.png)仅保留 HUD，世界发白，成绩作废。

### Super Resolution

[Super Resolution 0.9.3-alpha.2](https://modrinth.com/mod/superresolution/version/hWRg19ci) 的 [Forge 报错](../archive/dx12-upscale-20261215/superres/latest.log)明确将 `gpu_tape` 标为不兼容。在测试副本移出 GPUTape 后能进世界，保留默认 `skip_init_vulkan=true`，开启未适配光影支持。DLSS 与 XeSS 的四次选择均返回 [chosen=false](../archive/dx12-upscale-20261215/sr/summary.txt)。基础包未提供可用帧生成实现。本轮没有验证额外安装 Wisteria 或改变互操作设置后的效果。
