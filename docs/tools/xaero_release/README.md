# Xaero 小地图临时世界引用释放

适用版本为 Forge 1.20.1、Xaero's Minimap 26.6.0 和 HotAI 1.0。只生成一份 `hotai/xaero/common/minimap/write/MinimapWriter.badiff`。原始模组 JAR 不变。

## 依据和范围

单人测试堆中，XaeroMinimapCore.currentSession 经 WaypointsManager、MinimapProcessor、MinimapWriter 抵达 BiomeBlendCalculator.original，最终指向一个旧 ClientLevel。这个计算器只有一个世界引用槽，每个实例最多直接持有一个世界。其他模组也可能同时持有同一世界。

原版 MinimapWriter.writeChunk 仅在开始整轮扫描时执行 prepare。恢复上次瓦片进度时会跳过这一步。补丁在每次 writeChunk 入口用调用者传入的 Level 和现有 loadingBiomeBlending 设置重新准备计算器，并保留扫描开始时原有的参数刷新。正常返回和异常退出都调用 prepare(null, false)，释放本次扫描的临时引用。原方法的异常处理优先级、返回值和异常对象保持不变。

该版本的 prepare 只写入世界引用和四个混色范围字段。补丁不清空地图瓦片、标点、历史区域、纹理或图像，也不修改 Xaero 世界地图。若新版本在扫描结束后异步读取该计算器，需要重新评估。

## 构建和测试

从整合包根目录运行，脚本不自动部署。若工具所在目录有变化，请调整第一行。

```powershell
$tool = 'docs/tools/xaero_release'
$out = Join-Path $PWD '.codex-tmp/xaero-release-verification'
& "$tool/Build-And-Verify.ps1" -MinecraftRoot $PWD -BuildRoot $out
Get-FileHash "$out/release/hotai/xaero/common/minimap/write/MinimapWriter.badiff"
```

构建会检查两个原始类的 SHA-256、字段和调用形态、ASM 验证以及 HotAI 生成与重启加载的一致性。独立测试夹具运行真实 prepare 方法，检查完整扫描、增量扫描、世界切换、混色开关、异常传播和返回值。小型构建进程的 CPU 和堆限制仅用于控制 badiff 生成成本，不改变游戏启动参数。

当前输出 SHA-256 为 `129635797242d855b2b64f9ea1816d1dde7bb777543a52771be15e17e20b98ad`。升级 Xaero 前先移出该补丁，再检查新实现并重新生成。由于校验在构建时执行，更换 JAR 后旧补丁不会自动重新验证。回滚时只需在游戏退出后移出该 badiff 并重启。

实际客户端复测应覆盖关闭及打开小地图、跨维度返回、增量加载、重载资源和标点保留。静置期间检查 BiomeBlendCalculator.original 的引用路径，另查控制台中的混色异常。独立夹具不覆盖所有第三方 Mixin 或渲染路径。
