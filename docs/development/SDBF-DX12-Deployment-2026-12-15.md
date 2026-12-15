# SDBF 正式实例 DX12 接入记录

2026-12-15　SenDimsBanForges，Minecraft 1.20.1，Forge 47.4.28

## 后续变更

2026-12-15 已移出 APIRender 4.1.1r，恢复原生 OpenGL 和 Forge 早期窗口。本文以下内容记录此前的 DX12 实验，当前状态见 [GGTU 部署与验证](SDBF-OpenGL-FrameGen-2026-12-15.md#正式实例部署)。

## 历史接入内容

- 正式实例目前有 370 个模组。加入 APIRender 4.1.1r，模组 ID 为 `dx12gl`。原版 Carbon 1.20.1.11 已开启掉落物实例化，保留其 GUI 和物理掉落设置。未安装 VulkanMod。
- `dx12gl/config.properties` 采用[性能测试最后一轮](SDBF-DX12-Carbon-2026-12-14.md)的 DX12 设置，开启异步与光影兼容，预提交上限为 2，关闭插帧和超分。
- `config/fml.toml` 中关闭 Forge 的早期窗口以配合图形库初始化。原先关闭的光影在 `config/oculus.properties` 中已打开，选用原有的 Photon SDBF。保留原分辨率、视距、帧率和后台限帧选项。
- `config/slashblade_sendims.toml` 中启用 `slashbladeBatches`，保留 `slashbladeObjSubmission`。SenDims 包含 Modern UI 字形、刀架与手持模型、Photon 深度与颜色、Sketch Render 兼容和 Carbon 实例绘制及实体提交顺序调整。
- 服务端打包按 ID 排除 dx12gl。客户端打包只带上 DX12 配置文件，跳过引擎生成的原生库、缓存和日志。已验证现有客户端配置文件枚举和 APIRender 的服务端排除规则。未生成或发布分发包。

## 合并与构建

SenDims 维持 1.2.1。构建产物与原实例有内容差异。以原实例 JAR 为底，核对 SenDims 工程基线与完成构建的实验版，仅替换能匹配基线的 9 个类，新增 21 个类。合并 12 个客户端 Mixin 及其映射。保留原包独有的 193 个文件条目，包含 31 个类，涵盖教程、场景和刀光拖尾。汇流两个治疗 Mixin 继续保留正式版的双目标匹配。

后续单独运行工程构建时需留意教程与拖尾差异。直接拿当前工程输出覆盖正式实例会丢失上述条目。已保存[正式合并版](../archive/dx12-deploy-20261215/slashblade_sendims-1.2.1.jar)、[合并清单](../archive/dx12-deploy-20261215/merge.json)、[打包规则改动摘要](../archive/dx12-deploy-20261215/packaging.json) 和[本轮使用的合并脚本](../archive/dx12-deploy-20261215/merge.py)。脚本限定了本轮输入摘要与部署前的文件布局。

| 组件 | SHA-256 |
|---|---|
| 合并版 SenDims | `d059d1292dc20ff5df7e997cd6fe515045d2b5fb915dbb904d10719668af8d50` |
| APIRender | `998654cd4fc5ce4b016343e37a0cb50653d7d7e9c2b9abaffd29916145c53547` |
| Photon SDBF | `fff25ed634db8d388022235e76cd9f01a624fcfcf24e987e1176d9188fd6d752` |

## 验证

独立副本使用正式配置和同一组合并产物，自动进入离线测试世界、加载 Photon，观察 0、8、46、256 个掉落物、刀架和光影重载，正常退出。未打开玩家存档。两处旧测试存档的注册表和星门 UUID 日志在上一轮也存在。未发现 Mixin 应用失败、实例化不可用或 D3D12 着色器编译失败。此轮为功能验证，保留原有的后台限帧，未重测 FPS。

- 46 个掉落物显示 70 个实例，256 个显示 280 个实例，均为 9 次绘制。重载后仍为 280 个实例、9 次绘制。刀架场景的 OBJ 合批日志有 99 次命中。
- [固定区域测量](../archive/dx12-deploy-20261215/check/luma.csv)中，角色头发的 RGB 均值在无掉落物时约 211.2，256 个时约 211.1，重载后约 211.2。未复现持续发黑。
- [游戏日志](../archive/dx12-deploy-20261215/check/latest.log) · [DX12 日志](../archive/dx12-deploy-20261215/check/dx12gl_d3d12.log) · [刀架场景](../archive/dx12-deploy-20261215/check/check-on-rack1.png) · [重载后画面](../archive/dx12-deploy-20261215/check/check-reload.png)

正式实例替换前确认没有对应游戏进程。已核对 9 个文件的部署后摘要，并核对 7 个原文件的备份。备份位于整合包根目录的 `.sdbf-backups/dx12-carbon-20261215/`。其中 [manifest.json](../../.sdbf-backups/dx12-carbon-20261215/manifest.json) 记录路径和部署前后摘要。新增的两项为 APIRender JAR 和 DX12 配置。

## 2026-12-15 主菜单和 Lightspeed 显示修复

SenDims 1.2.1 更新后的 SHA-256 为 `71d125e1fe1f295ceea9ef21868ca92b56a7f29b7b0f829453d1e3627254ad17`。上一节的摘要和还原清单对应第一次接入 DX12 时的版本。本次仅更新 SenDims，备份见[本次清单](../../.sdbf-backups/dx12-menu-20261215/manifest.json)。

在未载入世界时，APIRender 4.1.1r 的 DX12 路径会让界面前景被深度测试挡住。游戏已创建主页的 14 个控件，Lightspeed 配置页也已有 5 个按钮。清理深度时显式指定 [0.0](../archive/dx12-menu-20261215/depth/depth-depth0.png) 能复现只剩背景的现象，改为 [1.0](../archive/dx12-menu-20261215/depth/depth-depthNormal.png) 后前景恢复。

- SenDims 在 `ScreenEvent.Render.Pre` 检查客户端尚未加载世界且当前渲染器为 dx12gl Direct3D 12，此时按 1.0 清理深度缓冲。保留颜色缓冲、原有控件和深度测试。
- 远古天境主页将 Forge 信息放在右侧，Lightspeed 启动耗时改用左下角空行。配置页滚动提示移到正文裁剪区域下方。未修改提示的触发条件或 Java 参数。
- [源码增量](../archive/dx12-menu-20261215/menu.patch)通过[离线构建](../archive/dx12-menu-20261215/build.log)。[合并版](../archive/dx12-menu-20261215/slashblade_sendims-1.2.1.jar)以正式实例原 JAR 为基础，仅新增 3 个类并更新 Mixin 列表和映射，保留正式实例特有的 193 个条目。详见[合并范围](../archive/dx12-menu-20261215/merge.json)。

使用同一合并版在 370 个模组 JAR 的隔离副本内验证。未启用 Agent 时检查 [Lightspeed 配置页](../archive/dx12-menu-20261215/confirm/confirm-advice.png)。使用 Prism 的 Lightspeed Agent 参数时检查 [854 × 480 主页](../archive/dx12-menu-20261215/prism/prism-title.png)、[1920 × 1080 主页](../archive/dx12-menu-20261215/prism/prism-full.png)、[选项](../archive/dx12-menu-20261215/prism/prism-options.png)与[返回后的主页](../archive/dx12-menu-20261215/prism/prism-return.png)。[完整日志](../archive/dx12-menu-20261215/prism/latest.log)记录 Agent 已加载。此次只验证显示效果，未进行启动测速或世界内帧率对比。

## 2026-12-15 容器背景、缺字和传送门粒子崩溃

正式实例仅替换了 `mods/slashblade_sendims-1.2.1.jar`。新 SHA-256 为 `95db69446ee68afb68e9349fefd8abbbb309bd161f3e60257bb1980cb43bdd54`。[备份清单](../../.sdbf-backups/dx12-container-20261215/manifest.json)记录了上一版和本版的摘要。[源码增量](../archive/dx12-container-20261215/final/client.patch)在 SlashBlade-SenDims 中[离线构建通过](../archive/dx12-container-20261215/final/build.log)。从原包合并 5 个类及客户端 Mixin 列表，保留构建产物中缺少的 193 个原包条目，详见[合并记录](../archive/dx12-container-20261215/final/merge.json)。

### 打开容器时世界消失

相同机位下，[原始场景](../archive/dx12-container-20261215/base/base-world.png)在[打开背包后](../archive/dx12-container-20261215/base/base-bag.png)只剩天空。关闭背景模糊后仍能复现。单独将下一帧的深度清除值恢复为 1.0 就能[恢复场景](../archive/dx12-container-20261215/grow/grow-depth.png)。现在仅在 dx12gl 已加载世界且有界面打开时，于渲染帧开始恢复该值。保留背景模糊和原本的深度测试。已使用 Photon 验证[背包](../archive/dx12-container-20261215/combo/combo-bag.png)、[工作台](../archive/dx12-container-20261215/combo/combo-craft.png)和[再次打开背包](../archive/dx12-container-20261215/combo/combo-repeat.png)。

### ModernUI 偶发缺字

[独立采样程序](../archive/dx12-container-20261215/AtlasDirty.java)用着色器检查图集扩容后连续局部上传的结果。[DX12](../archive/dx12-container-20261215/dx-dirty.txt) 的 test0 和 test2 中，三个旧采样点都变为透明，新采样点仍正常。test1 和 test3 用绑定纹理回读再上传的方式保留旧像素，第二次扩容后仍与[原生 OpenGL](../archive/dx12-container-20261215/gl-dirty.txt)一致。临时内存仅在 dx12gl 的 RGBA 图集扩容时分配，使用后立即释放。

游戏内分别在 1280 × 720 和 1920 × 1080 下分批绘制 8,460 个汉字，触发 2 次和 3 次扩容。每组 7 张截图的固定文字区域像素一致，见[缩放 2](../archive/dx12-container-20261215/verify/panel.json)和[缩放 3](../archive/dx12-container-20261215/combo/panel.json)。[真断钢剑提示](../archive/dx12-container-20261215/combo/combo-bladeAgain.png)字体显示完整。旧包在游戏内未稳定复现用户截图中的同一组缺字，独立采样验证覆盖了图集复制后丢失旧像素的路径。

### 15:15:31 客户端崩溃

Gateways to Eternity 4.2.6 的 [GatewayParticle.render](../archive/dx12-container-20261215/final/GatewayParticle.txt) 将顶点接收器强转为 BufferBuilder。汇流内置的 OpalLight 1.3.2 在彩光下传入 ColoredVertexConsumer，触发 ClassCastException。现在仅对该包装器使用原始构建器开启绘制，顶点仍经彩光包装器提交。普通粒子沿用原实现。

在隔离主世界使用汇流蓝、绿火把与真实 GatewayParticle 测试。两轮均命中彩光包装器，分别完成 50 对普通和彩光绘制，测试错误数为 0，客户端正常退出。未加载原崩溃存档或改动服务端。

| 隔离配置 | 创建的传送门粒子 | 记录 |
| --- | ---: | --- |
| DX12、Photon，370 个 JAR | 318 | [日志](../archive/dx12-container-20261215/combo/latest.log) |
| 原生 OpenGL、关闭光影，369 个 JAR，仅在副本移除 APIRender | 316 | [日志](../archive/dx12-container-20261215/native/latest.log) |
