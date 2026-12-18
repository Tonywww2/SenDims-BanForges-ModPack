# GGTU 超分开启后世界只剩天空

2026-12-16，Minecraft 1.20.1，Forge 47.4.28，ForgeGGTU 1.2.4，Emberlens 1.8.13。测试环境为本实例 370 个模组的离线副本，RTX 5080，驱动 621.40。所有场景位于临时世界。未调整正式实例的超分、帧生成或光影配置。

## 复现

正式日志 16:40:13 至 16:40:30 记录了多次渲染目标切换，该时段第一次为 1823 × 980。时域和经典算法的程序均编译成功。16:40:31 的显示线程超时出现在恢复原始比例之后，不能解释超分期间一直看不到地形的现象。

在 1280 × 720 的临时窗口，固定时间、视角与一面石砖墙。读取渲染结束时的主目标，以及世界绘制时保存的 GGTU 中间目标。下面的图像来自游戏内部帧缓冲，不能用来测量显示器呈现率。

| 光影 | 超分 | 帧生成 | 观察 |
| --- | --- | --- | --- |
| Tricked 基础版 | 关闭 | X2 | [方块、手持物和界面正常](../archive/ggtu-facts-20261216/trace/trace-1-base.png) |
| Tricked 基础版 | 时域质量 | X2 | [低分辨率阶段只剩天空](../archive/ggtu-facts-20261216/trace/trace-1-tg-raw.png)，[最终画面仍有 HUD](../archive/ggtu-facts-20261216/trace/trace-1-tg.png) |
| Tricked 基础版 | 时域质量 | 关闭 | [仍然只有天空](../archive/ggtu-facts-20261216/trace/trace-1-t-raw.png) |
| Tricked 基础版 | 经典 | X2 | [仍然只有天空](../archive/ggtu-facts-20261216/trace/trace-1-cg.png) |
| Tricked 基础版 | 原生抗锯齿，比例 1.0 | 关闭 | [仍然只有天空](../archive/ggtu-facts-20261216/trace/trace-1-taa-raw.png) |
| 关闭光影 | 时域质量 | 关闭 | [地形可见](../archive/ggtu-facts-20261216/trace/trace-1-van-t-raw.png) |
| Photon SDBF | 时域质量 | 关闭 | [地形消失](../archive/ggtu-facts-20261216/trace/trace-1-photo-t-raw.png) |
| Tricked SDBF | 时域质量 | X2 | [地形消失](../archive/ggtu-facts-20261216/trace/trace-1-sdbf-tg-raw.png) |

第一轮启动时副本中只有新版 Tricked，用此前归档的原版和当时的选项重新加载，表中使用的均为重载后序号 1 的有效样本。第二轮自制的诊断光影一度引用未声明的 depthtex2，该变体的回退结果已排除，第三轮仅使用 Tricked 已声明的深度采样器。

## 深度追踪

石砖处的标准化采样坐标为 (0.48, 0.54)。[第二轮记录](../archive/ggtu-facts-20261216/depth/latest.log)中，原生渲染在实心方块阶段得到 0.98626，超分开启后为 1.0。单独恢复深度清除值、重新绑定目标、恢复 Iris 主目标标记均无效。让 Iris 在 GGTU 临时目标下重建管线后，[同一画面恢复](../archive/ggtu-facts-20261216/depth/depth-0-onreload-raw.png)，深度为 0.98527。切回原生再开启后又复现。临时跳过天空合成后得到[空画面](../archive/ggtu-facts-20261216/depth/depth-0-nodef-raw.png)，说明在合成天空前就已丢失地形。

## 确认的原因

1. ApricityUI 的 `Client.tick()` 调用 `RenderService.reconcileFabulousChainStencil()`，在主目标尚未启用模板且没有加载遮罩时调用 `enableStencil()`。[主目标代码](../archive/ggtu-facts-20261216/RenderService.txt)和[调用位置](../archive/ggtu-facts-20261216/Client.txt)与运行时观测一致。主目标用同一张 `GL_DEPTH32F_STENCIL8` 纹理存放深度与模板。
2. GGTU 的 [WorldRenderHook](../archive/ggtu-facts-20261216/WorldRenderHook.txt) 在渲染世界前把主目标临时替换为 [GpuCompat.createTarget](../archive/ggtu-facts-20261216/GpuCompat.txt) 创建的 `TextureTarget`，只请求深度，实际内部格式为 `GL_DEPTH_COMPONENT`。即使比例为 100%，也会创建另一套目标。
3. Emberlens 的 [RenderTargets.resizeIfNeeded](../archive/ggtu-facts-20261216/RenderTargets.txt) 检测到了目标切换。[GlFramebuffer.addDepthAttachment](../archive/ggtu-facts-20261216/GlFramebuffer.txt) 对组合格式更新深度和模板两个绑定点，切换到纯深度时只写 `GL_DEPTH_ATTACHMENT`。原先的模板附件仍指向上一张纹理。
4. [第三轮运行记录](../archive/ggtu-facts-20261216/fbo/latest.log)中的 `inspect t` 表明，Tricked 基础版 在该场景有 113 个帧缓冲出现 `d247/s7/36061`，即深度纹理 247、旧模板纹理 7、驱动状态 `GL_FRAMEBUFFER_UNSUPPORTED`。编号只适用于这一轮。窗口原目标和 GGTU 的独立目标各自都完整，问题出在光影用于绘制世界的帧缓冲。实心方块阶段没有正常写入颜色与深度，后续合成只看见天空。HUD 在恢复主目标后绘制，仍然可见。

## 单变量验证

- 保留原有分辨率和超分算法，只在副本里对冲突的 113 个帧缓冲解绑旧模板。它们全部返回 `GL_FRAMEBUFFER_COMPLETE`（36053），石砖处的深度恢复到 0.98527。[故障时的世界](../archive/ggtu-facts-20261216/fbo/fbo-0-t-raw.png)和[解除旧绑定后](../archive/ggtu-facts-20261216/fbo/fbo-0-detach-raw.png)。
- 关闭超分后重新开启，冲突再次出现。这次只对 GGTU 的世界目标调用 Forge 的 `enableStencil()`。深度和模板绑定同一张纹理后，时域与经典模式都能在 X2 帧生成下恢复。[时域质量](../archive/ggtu-facts-20261216/fbo/fbo-0-aligng.png)和[经典质量](../archive/ggtu-facts-20261216/fbo/fbo-0-aligncg.png)。
- 相同实验在 [Photon SDBF](../archive/ggtu-facts-20261216/fbo/fbo-0-alignp.png) 与 [Tricked SDBF](../archive/ggtu-facts-20261216/fbo/fbo-0-alignsg.png) 的时域质量模式下也恢复了地形。石砖深度分别为 0.98529、0.98530。Tricked SDBF 同时启用 X2 帧生成，[经典质量模式](../archive/ggtu-facts-20261216/fbo/fbo-0-alignscg.png)也能恢复地形。
- 上述操作只验证了全场景消失的原因。与[关闭超分的 Photon](../archive/ggtu-facts-20261216/fbo/fbo-0-photo-off.png)相比，恢复后部分阴影位置和噪点仍有差异。Tricked 的部分截图中玻璃和悦灵的显示也与原生画面有差异。后续需单独检查视口、实体和半透明绘制，暂不把它们归因于同一个问题。

## 修复和复测

修复写在已有的 SlashBlade-SenDims 工程中，随 `slashblade_sendims-1.2.1.jar` 加载。保留超分默认关闭、X2 帧生成和 Tricked SDBF 选择。无需修改光影包或关闭 ApricityUI 的模板功能。

1. `ggtu.WorldRenderHookMixin` 在 GGTU 准备好世界目标、尚未替换主目标时检查模板状态。仅当主目标已有模板而世界目标缺少模板时调用 Forge 的 `enableStencil()`。新建、重建和复用目标都经过此处。已有模板的目标不会再次申请缓冲。
2. `sketchrender.SketchViewportMixin` 修正 Sketch Render 自动恢复视口时选错尺寸的问题。它原本从窗口获取宽高，在绘制实心方块前把视口恢复到 1280 × 720。此时世界目标只有 911 × 513，实体和半透明层又使用了正确尺寸，导致地形被裁切、选框错位、玻璃和悦灵被遮挡。修复后，自动视口跟随当前世界纹理目标的可见尺寸。单独指定尺寸的通道保持原样。仅在 GGTU 和 Sketch Render 都存在时加载这项修复。

### 实机记录

隔离实例使用原有 370 个模组，临时世界采用同一面石砖墙和固定视角。以下复测均已移除早期调查脚本中的手动模板修正与附件解绑操作。

| 阶段 | 结果 | 证据 |
| --- | --- | --- |
| 只修复模板 | 地形恢复，实心方块仍按窗口宽高渲染，玻璃和悦灵被遮挡 | [Tricked 中间画面](../archive/ggtu-fix-20261216/check/check-0-tg-raw.png) · [阶段数据](../archive/ggtu-fix-20261216/check/latest.log) |
| 同时修复视口 | Tricked SDBF、原版 Tricked、Photon SDBF、无光影共 20 次采样。原生和各档超分的石砖深度为 0.98625 至 0.98626，各次采样均无光影回退。画面中的手持物、实体、玻璃和选框对齐 | [Tricked 时域质量与 X2](../archive/ggtu-fix-20261216/viewport/viewport-0-tg.png) · [Photon 时域质量与 X2](../archive/ggtu-fix-20261216/viewport/viewport-0-photo-tg.png) · [阶段数据](../archive/ggtu-fix-20261216/viewport/latest.log) |
| 最终安装包 | 窗口从 1280 × 720 调为 1120 × 700 再恢复。创造背包、关包、转向、月球往返、切换光影及超分开关均正常 | [打开背包](../archive/ggtu-fix-20261216/verify/verify-0-inventory.png) · [月球返回主世界](../archive/ggtu-fix-20261216/verify/verify-0-back.png) · [阶段数据](../archive/ggtu-fix-20261216/verify/latest.log) |

月球的相机朝上，记录的是天空和返回主世界后的画面。在[火星](../archive/ggtu-fix-20261216/verify/verify-1-mars-g.png)可见两侧墙体、地板和手持物。火星的画面中心为两面墙之间的天空，不能用中心深度与主世界的石砖做比较。[第二次返回主世界](../archive/ggtu-fix-20261216/verify/verify-1-back.png)后，石砖、实体和玻璃均正常显示。

适配仅处理渲染目标和自动视口。时域插值的细节、阴影采样噪点和显示器实际呈现帧率不在本次验证范围内。归档的 `switch` 轮次因诊断脚本的朝向读取方法不可用而提前结束，结果未计入，以 `verify` 为准。

[构建记录](../archive/ggtu-fix-20261216/build.log)和[合并清单](../archive/ggtu-fix-20261216/merge.json)保留了版本与校验值。正式包新增两个客户端 Mixin，更新 Mixin 注册文件及加载条件，保留其余 1,616 个条目。原包备份位于 `.sdbf-backups/ggtu-fix-20261216/slashblade_sendims-1.2.1.jar`。
