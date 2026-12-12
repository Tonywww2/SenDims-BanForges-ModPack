# 单人客户端内存优化与复测

这组补丁适用于本项目当前安装的 Minecraft 1.20.1、Forge 47.4.28、HotAI 1.0。生成器在本机读取对应版本的输入类，项目里只部署 `.badiff` 增量。测试和重建不改 JVM 配置。应用新补丁后需要重启游戏。

## 文件与作用

| 工具目录 | 修改点 | 边界 |
| --- | --- | --- |
| [pipeline_release](../pipeline_release/README.md) | 销毁管线时注销 DE Render Patcher 回调并释放 Emberlens 色彩转换资源。sRGB 省去中间纹理 | 客户端，两组各两个文件 |
| [ecopt_cache](../ecopt_cache/README.md) | 客户端每表改为 512 槽，原有查找和失效校验保留 | 两个文件配套，服务端仍用 1,024 槽 |
| [structure_position](../structure_position/README.md) | 结构记录复用小范围不可变坐标 | 只测试了当前 Forge 客户端及其内置服务端，不适合直接放到其它 Forge 版本或独立服 |
| [ysm_constants](../ysm_constants/README.md) | 三分量表达式共用位值相同的有限 float 常量 | 只覆盖 2.6.5 的已校验类，最多 32,768 槽，不修改模型和动画 |
| [tetra_data_key](../tetra_data_key/DataKeyTemplate.java) | Tetra 缺少有效 ID 时对重复的 SNBT 键做精确比较和复用 | 共 64 槽，超过 4,096 字符或不支持的 Tag 类型仍按原规则生成，无同步写回物品 |
| [obj_decimal](../obj_decimal/README.md) | SenDims 冷解析十进制数时减少字符串和中间数组 | 缓存命中时无需执行，保留原有缓存 |
| [confluence_models](../confluence_models/README.md) | 汇流自定义物品恢复 Forge 的 inventory 变体 | 只改客户端 ModClientSetups.asCustomModel |
| [player_callbacks](../player_callbacks/README.md) | Confluence 重载只访问仍存活的玩家动画 | 切换玩家后旧动画可回收，保留其它回调 |
| [altar_release](../altar_release/README.md) | 取消祭坛、保险箱两类方块实体错误的单例注册 | 仍按方块位置同步，未改 GeckoLib 的全局注册机制 |
| [anvil_release](../anvil_release/README.md) | JEI 为当前玩家按需复用模拟铁砧和砂轮菜单 | 对菜单及玩家均使用弱引用。保留配方和经验计算 |
| [jei_transfer](../jei_transfer/README.md) | JEI 不支持转移的容器按实例弱引用 | 保留当前实例的命中，允许关闭后的容器释放 |
| [confluence_caves](../confluence_caves/README.md) | 汇流的四类地下结构按层消除重复坐标写入 | 单次结构临时记录 256 KiB，原始选点与覆盖次序保留。每个差量可独立移除 |
| [xaero_release](../xaero_release/README.md) | 小地图只在扫描当前区块期间绑定混色所用的世界 | 兼顾增量扫描及异常路径，不触碰地图和标点数据 |

Tetra 只在缺失标识、存在 NBT 时走补丁分支。对象身份用来选择候选槽位，命中前按原始键顺序、嵌套列表、浮点位、数组内容逐项验证。只在小型 SNBT 重复出现后构建快照，保留不可变的数值与字符串，对可变数组做副本。快照不保留玩家、物品栈和世界。自定义 Tag 子类、深度超过 32 和超长文本跳过快照。高并发冲突可能降低命中率。

## 重建与核对

从游戏目录运行。PowerShell 使用 JDK 21 和 PrismLauncher 本地依赖。脚本在新的临时目录编译、重放和测试所有增量，比较 [patches.json](patches.json) 的 SHA-256。加上 `-CheckInstalled` 会再核对正在使用的文件。默认不会覆盖已安装内容。

```powershell
& .\docs\tools\runtime_memory\Build-And-Verify.ps1 -CheckInstalled
python -B -X utf8 docs/tools/runtime_memory/verify.py
```

只核对已安装的补丁可单独运行第二条。升级任一相关模组时应先移出对应的旧增量。重建时的原始字节码检查不会在玩家每次启动时自动执行。请勿把其他版本的差异文件或生成器编译出来的 class 文件复制进 hotai。

## 复测

在独立副本内使用相同存档、分代 ZGC，最小堆与上限固定 12 GiB，软目标 8 GiB。正式实例的 `options.txt` 改为 `renderDistance:12`，模拟距离保持 8。此前内存验收时密度编译保持默认开启，另一个对照副本关闭了该编译器。随后[三轮速度复测](../../development/SDBF-worldgen-speed-2026-12-11.md)显示关闭时新区加载和预生成都更快，正式的 `config/c2me.toml` 已设为 `densityCompiler = false`。测试时分别控制视距、编译开关和其它补丁，避免把多项变化全部归因于单一开关。

1. 用相同备份还原起点。确认新区地形尚未生成。每个测试启动前只恢复测试副本，保持已安装资源、模型集合和 shader 选项一致。
2. 等待 JEI 加载完成并空闲。使用原点（2062, 308, 16）、新区（4128, 210, 1024）、下界（245, 85, 12）和原点。重复下界与原点往返，共三次。等待世界保存和卸载。以相同方法采集存活对象直方图，单独统计主动采样前的分配等待。
3. 查看日志中的 HotAI 补丁应用记录。磁盘缓存命中时某些类可以完全不加载。另查 LinkageError、Mixin 失败、模型回退和光影管线销毁。各阶段对照 ClientLevel、LocalPlayer、客户端区块缓存、IrisRenderingPipeline 及 WorldInfoUniforms 闭包，不能用内存平均值代替。
4. 使用现有的[双快照工具](../heap_growth/README.md)和[离线引用查找器](../heap_growth/roots/README.md)检查仍留存的旧世界。完整堆转储可能含玩家数据，仅在本机分析。

`verify.py --run <目录>` 读取本地的 `game.log` 或 `console.txt`、`gc.log` 和每个阶段命名为 `*-histo.txt` 的完整类直方图。缺少 HotAI 日志会显示在 unobserved。该字段要与实际加载路径一起看。

对于本次固定的 12 GiB 路线，附加 `--check-route` 可以核对堆大小、JEI 条目发布、补丁应用、六次光影销毁、完整保存和关键运行时错误。需提供 base、far、back1、back2、back3 和 last 六次直方图，起点和末次要求只有一个客户端世界、玩家、客户端区块缓存和光影管线。若有对应的 `*-after.txt` 和 `*-nmt.txt`，同时输出堆用量和 NMT 的提交值。验收要求与本 pack 的 Photon 配置和测试脚本绑定。

### 生成开关对照

`compare.py` 默认以每轮的 far 控制请求为起点取 54 秒。输入目录应包含游戏日志、GC 日志、每秒的 data.jsonl、vm.csv 和可选的 all.tsv。GC 日志应开启时间和 uptime。进程样本须包含 now（Unix 时间，秒）、ctl.action 和 server（action、x、y、z）。JFR 提取表每行以制表符依次给出毫秒时间戳、样本权重、线程名、类名和首个非 JDK 栈帧。可用 `--base-start`、`--test-start` 和 `--seconds` 改变窗口。堆和视距对照要先看启动日志，不能仅从配置反推实际值。

```powershell
python -B -X utf8 docs/tools/runtime_memory/compare.py $baselineDir $candidateDir
python -B -X utf8 docs/tools/runtime_memory/terrain.py $baselineWorld --save $baselineJson
python -B -X utf8 docs/tools/runtime_memory/terrain.py $candidateWorld --baseline $baselineJson
python -B -X utf8 docs/tools/runtime_memory/terrain.py $candidateWorld --compare-world $baselineWorld
```

只读取已经关闭并保存的副本世界，传入包含 region 的目录。`terrain.py` 依赖 numpy 和 nbtlib。默认检查目标区域 9 × 9 个区块。先剔除未用的调色板索引，再按实际使用的方块状态和群系比较。光照、方块实体和时间戳不在比较范围内。动态植被、流体、随机刻与结构生成顺序都可能产生差异。区块缺失绝不能计作一致。

### JFR 的口径

`ReadSamples.java` 从 JDK 21 的 jdk.ObjectAllocationSample 提取 compare.py 使用的表。只在本机保存原始 JFR 和表，报告仅保留汇总。静置采样使用 `IdleSamples.java`，取最后一次存活对象直方图前 50 到 5 秒的 45 秒区间。需另行确认该区间没有移动及其它手动采样。使用相同的 GC 时间格式及 Uptime，保留启动时刻和时间偏移。

```powershell
$out = Join-Path $PWD '.codex-tmp/jfr-analysis'
New-Item -ItemType Directory -Path $out -Force | Out-Null
javac -d $out docs/tools/runtime_memory/ReadSamples.java docs/tools/runtime_memory/IdleSamples.java
java -Xmx384m -cp $out ReadSamples "$candidateDir/jfrend.jfr" "$candidateDir/all.tsv"
java -Xmx384m -cp $out IdleSamples $baselineDir $candidateDir
```

这些命令启动独立的离线分析程序。JFR 的权重估算的是分配量，不能从存活堆里直接扣除。Tetra 样本只要栈里有 IModularItem 的目标入口、原回退或补丁辅助方法就记一次，已计入总分配。原始堆转储的归因方法见 [Roots](../heap_growth/roots/README.md)。

### 恢复

关闭游戏后，将 [清单](patches.json) 中对应组的文件一起移出 hotai。只移走清单记录且与本次校验值一致的文件。汇流 1.2.14 内嵌的 ParticleStorm 1.7.2 已替换静态回调列表，三份 [旧版回调补丁](../gecko_runners/README.md) 已退出清单。不需要替换模组 JAR 或恢复存档。此前的视距为 16，densityCompiler 的值为字符串 `"default"`。回退单项时只恢复相应的值，不整体覆盖其它游戏设置。

