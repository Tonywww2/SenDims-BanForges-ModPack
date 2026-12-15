# SDBF 的 DX12 兼容性修复

2026-12-14 · Minecraft 1.20.1 · Forge 47.4.28 · RTX 5080 · APIRender 4.1.1r · Emberlens 1.8.13 · Carbon 1.20.1.11

**这轮在 SenDims 修复了地面投影缺失、两种着色器编译失败、Carbon 掉落物提交报错和 AE 驱动器指示灯缺色。** 两个正式对照组都使用整合包原有的 Photon SDBF 压缩包。在原生 OpenGL 下验证了 Carbon 仍能初始化。正式实例未装 APIRender，未替换模组、配置、光影或存档。

[实验构建](../archive/dxcompat-20261214/slashblade_sendims-1.2.1.jar) · [本轮增量补丁](SDBF-DX12-Compatibility-2026-12-14.patch) · [构建记录](../archive/dxcompat-20261214/build.log) · [上轮改动](SDBF-OBJ-Batches-2026-12-14.md)

## 实测对照

| 机位与版本 | 地面投影区平均亮度 | 旁边同材质亮度 | 相对暗度 |
|---|---:|---:|---:|
| [修复前 DX12](../archive/fps-mesh-20261214/d4/d4-opt-rack1.png) | 161.71 | 160.16 | −0.96% |
| [修复后 DX12](../archive/dxcompat-20261214/fix2/fix2-opt-rack1.png) | 111.4 | 158.91 | 29.9% |
| [同一构建原生 OpenGL](../archive/dxcompat-20261214/native2/native2-opt-rack1.png) | 111.01 | 158.43 | 29.93% |

在 1920 × 1080 截图中对比左侧刀架投影下方和相邻砖面的两个 96 × 39 区域。亮度为 (54R + 183G + 19B) / 256，相对暗度为 1 减去投影区与参考区的平均亮度之比。负值表示采样区略亮。两组没有刀架的第三人称截图都在 −1% 附近。此处只能判断该区域的投影是否恢复，无法代表全图相似度。见[像素统计](../archive/dxcompat-20261214/shadows.csv)。

| 其他检查 | DX12 | 原生 OpenGL |
|---|---|---|
| 五色标题与 HUD | [文字与底色](../archive/dxcompat-20261214/fix2/fix2-colors.png) | [文字与底色](../archive/dxcompat-20261214/native2/native2-colors.png) |
| 第三人称手持 | [手持](../archive/dxcompat-20261214/fix2/fix2-opt-third1.png) | [手持](../archive/dxcompat-20261214/native2/native2-opt-third1.png) |
| 掉落物与刀架 | [八种掉落物](../archive/dxcompat-20261214/fix2/fix2-opt-drops1.png) · [重载后四刀架](../archive/dxcompat-20261214/fix2/fix2-reload.png) | [八种掉落物](../archive/dxcompat-20261214/native2/native2-opt-drops1.png) · [重载后四刀架](../archive/dxcompat-20261214/native2/native2-reload.png) |

## 实现与证据

- **Emberlens 深度复制**。调试图中阴影贴图有几何数据，直接改为手动比较深度依然缺投影。[场景深度探针](../archive/dxcompat-20261214/lab/lab-v3.png)把 depthtex0、depthtex1、depthtex2 映射到红绿蓝。后两份拷贝为零。临时让延迟光照改读主深度后，[投影出现](../archive/dxcompat-20261214/lab/lab-v4.png)。最终修复限定在 DX12 且支持 glCopyImageSubData 的 RenderTargets。第一次复制以及尺寸改变后的首次复制跳过重新定义纹理的 glCopyTexImage2D，使用已分配且匹配的深度纹理和正常逐帧复制路径。保留不含手部及半透明内容的独立快照，不改 Photon 光照算法。[同样的深度探针](../archive/dxcompat-20261214/sync/sync-v9.png)在修复后能从三个通道读出几何深度。
- **Scannable 与龙之研究**。在 GlStateManager 上传源码时检查特定函数和调用。Scannable 采用 GLSL 核心采样函数。龙之研究能量核心的 shieldEffect 用 alpha 传递丢弃条件，由 main 执行 discard，保证转换后的 HLSL 非空返回值函数覆盖全部分支。[旧日志](../archive/fps-mesh-20261214/d4/dx12gl_d3d12.log)中的 texture2D 解析失败和非 void 返回路径错误在[修复后日志](../archive/dxcompat-20261214/fix2/dx12gl_d3d12.log)中均未再出现。此项验证到着色器编译，未单独操作扫描器或激活能量核心。
- **Carbon 掉落物**。测试程序可编译和链接，桥接层仍返回零个附加着色器，读回源码为空，程序接口也缺失。见[探针日志](../archive/dxcompat-20261214/lab/latest.log)的 `[COMPAT]` 记录。每次 Iris 管线建立后只检查一次。若无法查询附加着色器，提前让 Iris 接管本管线的掉落物，避免积累批次后报错。代价是放弃这条路径的 Carbon GPU 实例化。重新加载光影后再次检测。正式对照中 [DX12](../archive/dxcompat-20261214/fix2/latest.log) 走回退，[原生 OpenGL](../archive/dxcompat-20261214/native2/latest.log) 保持 GPU item instancing ready。
- **AE 驱动器指示灯**。在同步提交的诊断组里，给基础几何加深度偏移未解决缺色。固定绿色可以显示灯的几何体。改用 Iris 的兼容管线顶点色后亮灯，改回显式 vaColor 后又丢色，再改为 gl_Color 时再次亮灯。见[第一次修正](../archive/dxcompat-20261214/sync/sync-v6.png)、[回到原始](../archive/dxcompat-20261214/sync/sync-v7.png)、[第二次修正](../archive/dxcompat-20261214/sync/sync-v10.png)。最终只在读取 Photon 的 `program/gbuffers_basic.vsh` 时对兼容分支替换顶点颜色输入。未加入测试用深度偏移或固定颜色，核心模式线框仍使用 vaColor。
- **范围**。新增代码仅位于现有 SlashBlade-SenDims 的客户端。Mixin 插件在 APIRender 缺席时跳过新注入，运行时再匹配 dx12gl 和 Direct3D 12。增量补丁以本轮开始前的 SenDims 工作树为基础，构建包含[上轮](SDBF-OBJ-Batches-2026-12-14.md)的文字、剔除和拔刀剑优化。未引入独立模组。

## 仍有差异

- 同机位下，DX12 的 AE 驱动器顶部区域在颜色修复前为 0 个黄绿色像素，最终组在刀架场景检测到 134 个，重载后为 157 个，原生组分别为 97 和 101 个。指示灯颜色已经可见，受在线驱动器数量、闪烁、遮挡和抗锯齿影响，像素数量不等于设备数量。
- 左右刀架上沿的白色高光仍有差异。固定区域白色像素在最终 DX12 组为 0，重载后为 0，在原生组为 813 和 849。关闭异步提交后也能复现，尚未定位根因。刀架模型采用煤块贴图，不强制添加白色自发光。见[颜色统计](../archive/dxcompat-20261214/lights.csv)。
- 重载后的刀架地面投影在 DX12 下相对暗度为 30.0%，原生组为 29.85%。DX12 的 HUD 显卡占用显示 0%，不能作为实际利用率。

## 测试环境和边界

本轮离线测试在独立实例内完成。游戏使用 GraalVM JDK 21，构建使用 JDK 17。两组都使用 369 个整合包模组，DX12 组仅额外启用 APIRender。其配置启用异步提交和着色器兼容，未使用插帧、超分或额外模组补丁。实际加载的是 [D3D12 DLL](../archive/dxcompat-20261214/fix1/api-dll.json)。两组均独立建场、预热并采集空手、第一人称持刀、第三人称持刀、四刀架、转视角、挥刀、八种掉落物，最后移除测试掉落物、重新放置四个刀架并重载 Iris 并正常退出。

两组各有 550 个供电的 AE 节点和 672 个存储元件，末次取样时 DX12 有 455 个在线节点，原生组有 451 个。各组在末次取样时都已向网络存入和取出各 80,896 个物品。使用 42 台磨粉机、42 台熔炉、42 台锯木机、42 台 SAG 磨粉机、20 台斯特林发电机，20 个生物，快捷栏放置六把刀。保留了机器的存档状态和帧时记录。两组都有七个约三秒的采样窗口，每个场景只跑一遍。最终 DX12 组全部失焦，7 个窗口均为 0/61 前台刻，30 FPS 为后台限帧。该组仅用于兼容性验证，不能据此比较速度。

[DX12 帧时](../archive/dxcompat-20261214/fix2-frames.csv) · [OpenGL 帧时](../archive/dxcompat-20261214/native2-frames.csv) · [DX12 机器存档摘录](../archive/dxcompat-20261214/fix2-machine-nbt.zip) · [OpenGL 机器存档摘录](../archive/dxcompat-20261214/native2-machine-nbt.zip)

本轮保留旧注册项和配方书、Emberbium 注入检测、JEI 慢调用等日志。未做完整资源包热重载、窗口缩放、跨维度、多人、其他显卡或长期游玩验证。中间组 depth 的旧注入点导致启动崩溃，已改为最终的着色器上传入口，后续构建均能进图。probe、lab 和 sync 仅用于定位，不能用作正式对照。

在[归档目录](../archive/dxcompat-20261214/)运行 `python verify-compat.py` 可核对两组日志、帧记录与文件摘要。运行 `python shadows.py fix1 native fix2 native2` 和 `python lights.py probe lab sync fix1 native fix2 native2` 可连同上一轮截图复算投影和颜色统计。完整临时客户端、JFR 及 APIRender 安装文件不随实验构建分发。

| 文件 | SHA-256 |
|---|---|
| 实验版 SenDims 1.2.1 | `0e795e946fc26a87ca0a82d28bf9530465d93fc63943c1c9b04ac0901400a9f3` |
| 正式实例 SenDims 1.2.1 | `17444ac5d727bfa06314e131e455af661e6e9c19b3569ad6a1b9667890e8df83` |
| Photon SDBF | `fff25ed634db8d388022235e76cd9f01a624fcfcf24e987e1176d9188fd6d752` |
| APIRender 4.1.1r | `998654cd4fc5ce4b016343e37a0cb50653d7d7e9c2b9abaffd29916145c53547` |
