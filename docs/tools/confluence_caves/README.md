# 汇流洞穴生成补丁

适用于 Minecraft 1.20.1、ConfluenceOtherworld 1.2.14-1.20.1-261210、内嵌 Confluence Magic Lib 1.3.3 和 HotAI 1.0。构建时读取本机模组，并核对四个目标类和形状函数库的 SHA-256。只安装四份差量。[旧版 1.2.13 实测结果](../../development/SDBF-confluence-caves-2026-12-11.md) · [安装清单](../runtime_memory/patches.json)

## 生效范围

- 大理石洞和花岗岩洞只替换前两层的无条件椭球写入。花岗岩的第三层薄片、钟乳石、石笋、罐子及随机判定沿用原有代码。
- 微光湖的三次固定半径填充分开去重，保留原来的水位比较与材质选择。
- 猩红洞穴只替换第二个深层洞室。先调用原版汇流的 `ballPos` 完成随机选点，再按原顺序铺设外壳和内部。浅层洞室、随机通道与装饰仍走原方法。
- 每个结构单独创建一块 128³ 位图。以原点为中心逐列标记已处理的 z 区间，处理跨 64 位字边界的区间。按原球面或椭球的浮点公式计算边界，依次处理 x、y、z 和八个镜像位置。仅对同一层内重复写入相同值的位置去重。换层清空位图，超出局部范围的球体走原函数。保留原来的 fastutil 映射、首次插入次序和扩容过程。
- 每次调用的位图数据为 256 KiB。没有跨区块、跨任务或线程本地缓存。没有更改通用形状库和模组 JAR。

## 从游戏目录重建

PowerShell、PrismLauncher 本机依赖和 JDK 21。脚本将构建器编译为 Java 17 字节码。下列命令仅在新建目录内重建和重放。离线分析器单独限制了堆和 CPU 并行度，不更改游戏设置。

```powershell
$stage = Join-Path $env:TEMP ('sdbf-caves-' + [guid]::NewGuid().ToString('N'))
& ./docs/tools/confluence_caves/Build-And-Verify.ps1 -BuildRoot $stage -Pairs 10
& ./docs/tools/confluence_caves/Replay-Minecraft.ps1 -Release (Join-Path $stage 'release') -Pairs 10
python -B -X utf8 docs/tools/runtime_memory/verify.py
```

第一项生成 `release/hotai` 和 `release/replay.csv`。验证结构类签名、写入位置、ASM 栈、非目标方法、HotAI 首次转换和差量重放。测试程序保留原方法创建球心、消耗随机数、执行覆盖写入的指令，在绘制结束处截断。通过适配器对比当前映射、键值迭代次序、首次插入次序摘要和随机数状态。另测重复球心、越界回退、负坐标、预存键、水位及跨字边界。

第二项验证并链接四个完整类，调用独立重放程序，使用本机 `client-1.20.1-20230612.114412-srg.jar` 的 BlockPos、ChunkPos、Mth、WorldgenRandom 和 LegacyRandomSource。生成上下文与装饰资源引用仍使用测试替身。它不打开存档，不执行物理区块写盘。计时记录在 `release/minecraft-replay.csv`。

## 按存档复核

以下命令使用两份关闭后的测试世界目录和按[统一路线](../runtime_memory/world_speed/README.md)采集的记录。`$run` 是其中一次采集目录，`$world` 是对应的副本世界根目录。可选参数 `-SeedWorld` 通过 Python 和 nbtlib 从 level.dat 只读获取种子，不将种子写入结果。固定坐标为微光湖 (1010, 1012) 和大理石洞 (1015, 1016)，强制运行绘制路径，不判断是否会选址。

```powershell
$tools = 'docs/tools/confluence_caves'
& "$tools/Replay-Minecraft.ps1" -Release (Join-Path $stage 'release') -SeedWorld $world
python -B -X utf8 "$tools/compare_saved.py" $baselineWorld $patchedWorld
javac -encoding UTF-8 --release 17 -d $stage "$tools/CaveSamples.java"
java -Xmx164m -cp $stage CaveSamples "$run/jfrend.jfr" "$run/windows.csv"
```

`CaveSamples` 统计 JFR 中指定四个窗口的 C2ME 工作线程执行样本。`structures` 包含四个目标类的全部路径，`helpers` 和 `target_ball8` 是其中的子集，不要把这些列相加。完整世界对照仅覆盖同一路线的 1,956 个区块。

## 升级与回退

关闭游戏后，按清单中 `confluence_caves` 组将需要撤销的结构差量移出 `hotai/org/confluence/mod/common/worldgen/structure`。四个结构互不依赖。升级汇流或其内嵌库前先移出这四份，再针对新版本检查字节码，旧差量不能保证适配。构建阶段的校验不会在每次游戏启动时自动执行。
