# 光影管线的阴影纹理保留与资源释放

构建器校验输入类的 SHA-256，生成两组客户端 HotAI 增量。DE Render Patcher 1.3.0 的回调修复与 Emberlens 1.8.14 的管线修复各有两个文件。后者独立于 DE，适用于所有通过这版 Emberlens 渲染的光影包。

## Emberlens 阴影纹理

启用彩色光照时，Photon 在阴影阶段写入 `voxel_img`。当 `shadowInterval=2` 时，Emberlens 每隔一帧跳过阴影绘制，但光照扩散仍逐帧运行。`writtenOnlyByShadowPass` 原来把退格字符放在纹理名两侧，无法识别仅在阴影阶段写入的纹理，导致光照扩散在跳帧时读到全空的体素图。

`PatchColorSpace.patchShadowImagePattern` 把字符串拼接模板的两个退格字符改为正则词边界。沿用 Emberlens 原有的纹理分类和清理流程，只在跳过阴影时保留阴影专用纹理。下一次实际绘制阴影时仍清空并重建。此修复和下方的资源释放共用 `IrisRenderingPipeline.badiff`，更新时应一起构建。见[逐帧 GPU 对照](../../archive/photon-flicker-20261219/results.md)。

## Emberlens 色彩转换

`ColorSpaceFragmentConverter.process()` 在 sRGB 直接返回，原构造流程仍会申请全分辨率 RGBA8 纹理、帧缓冲和着色器程序。管线销毁时没有释放这组对象。`PatchColorSpace.java` 在原有清理和字段更新完毕后，遇到 sRGB 直接返回。切换回 Display P3 等模式时照常创建资源。

转换器实现 `AutoCloseable`，关闭时复用当前版本 `rebuildProgram(0, 0, SRGB)` 的清理路径，多次关闭不会重复释放。管线在最终合成程序销毁后关闭支持该接口的转换器。自行处理色彩的光影包使用的空实现不受影响。无需虚报 `supportsColorCorrection`，也不改变用户的色彩空间。

## DE Render Patcher 回调

DE Render Patcher 的 `MixinIrisRenderingPipeline` 在创建光影管线时调用 `ShaderCompat.registerPipelineWriteTarget(this, this::derenderpatcher$bindPipelineWriteTarget)`。静态 `PIPELINE_WRITE_TARGET_BINDERS` 是 WeakHashMap。表中的值一直强引用捕获同一个管线实例的回调，因此键无法自然回收。Emberlens 自身的 `PipelineManager.destroyPipeline` 只会清理自己的管线表。

字节码显示，管线的 `customUniforms.inputHolder.inputVariables` 持有多个 CachedUniform，其中 `bedrockLevel` 等参数的 Supplier 由 `IrisExclusiveUniforms$WorldInfoUniforms.addWorldInfoUniforms` 创建，捕获了初始化时的 ClientLevel。原 12 月 11 日单人测试中，跨维度六次后仍能看到 7 个管线、7 个 CustomUniforms、7 个输入容器、49 个 WorldInfoUniforms 闭包及 7 个客户端世界。

补丁在 `IrisRenderingPipeline.destroy()V` 入口注入实例回调，调用同模组的 `ShaderCompat.sdbf$releasePipelineWriteTarget(Object)`。该方法仅对当前实例执行一次 `Map.remove`。其余管线仍有各自的强回调，原有 GL 资源销毁顺序和帧缓冲区绑定逻辑保持不变。

## 构建和验证

在整合包根目录运行下列命令，输出目录必须是新目录。

```powershell
& '.\docs\tools\pipeline_release\Build-PipelineRelease.ps1' -OutputDirectory '.codex-tmp\pipeline-release-check'
```

脚本使用本机 Java 21 编译为 Java 17 字节码。可通过 `-JavaBin`、`-MinecraftRoot`、`-Libraries` 指定 JDK、整合包目录和 PrismLauncher 的 libraries 目录。

1. 检查 DE Render Patcher 的两个目标类以及 Emberlens 的管线类，校验销毁入口。
2. 用 ASM 校验两个注入方法，确认其余原始字节码保持不变。分别运行 HotAI BytecodeTransformer 和 DiffTransformer，比较首次转换和重启后生成的完整字节码。
3. 在图形桩环境加载实际还原的补丁类，复用注册和绑定方法。模拟七个管线，逐个销毁其中六个并重复调用清理，验证唯一活跃管线仍可在透明阶段前后完成绑定，最后销毁它后回调表归零。

部署时按目标模组选取对应的一对文件。构建脚本只写暂存目录。

DE Render Patcher 回调

- `hotai/com/derenderpatcher/compat/ShaderCompat.badiff`
- `hotai/com/derenderpatcher/mixins/MixinIrisRenderingPipeline.badiff`

Emberlens 阴影纹理与色彩转换

- `hotai/net/irisshaders/iris/pathways/colorspace/ColorSpaceFragmentConverter.badiff`
- `hotai/net/irisshaders/iris/pipeline/IrisRenderingPipeline.badiff`

## 游戏内验收与回退

重启客户端并核对两条 `Hotai/Patched class` 记录。在同一地图按 sRGB、Display P3、重载 Display P3、sRGB 的顺序测试。枚举全分辨率 GL_RGBA8，数量应依次为 N、N+1、N+1、N。更新 Emberlens 时先成对移除它的两个增量并重新验证兼容性。

图形桩不执行真实 Mixin 合并或 OpenGL 渲染。应使用同一份世界副本，开启 Photon，完成三次主世界和下界往返，再退出到标题。检查正常显示、客户端日志、DE 装备渲染和回收后的管线、世界、玩家数量。需要核实其他独立引用链时，查看旧对象到 GC Roots 的强引用。

卸载或更新 DE Render Patcher 时，同时移除它的两个回调差异文件并重新验证。单独保留 Mixin 补丁而没有 ShaderCompat 补丁会使销毁方法无法链接。
