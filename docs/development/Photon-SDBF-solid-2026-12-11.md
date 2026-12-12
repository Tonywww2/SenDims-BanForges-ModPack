# Photon SDBF 工厂复测与天顶·裂空的顶点写入

12 月 11 日在同一客户端内完成两轮交叉测试。基线沿用[上一轮的第一人称手持与世界发光层加速](Photon-SDBF-world-2026-12-11.md)。本轮只改普通刀身和刀鞘的顶点提交。第三人称背视平均提高 8.3%，转动视角提高 9.9%。第一人称作为对照，均值相差 0.7%，不计作本轮收益。数据只适用于本次测试的模型、光影和工厂负载。

## 结果

A 逐项提交，B 整个顶点一次提交。右侧三列按 A → B 排列，帧时间越低越好。

| 视角 | A 平均 FPS | B 平均 FPS | 变化 | P50 ms | P95 ms | P99 ms |
|---|---:|---:|---:|---:|---:|---:|
| 第三人称背视 | 150.01 | 162.48 | +8.3% | 6.35 → 5.86 | 9.48 → 8.80 | 10.69 → 9.97 |
| 第三人称左右转动 | 145.64 | 160.04 | +9.9% | 6.54 → 5.95 | 9.78 → 8.96 | 11.08 → 10.18 |
| 第一人称正面 | 199.09 | 200.49 | +0.7% | 4.77 → 4.63 | 7.68 → 7.39 | 8.96 → 8.63 |

两轮共 24 段、30,254 帧。背视第一轮和第二轮分别提高 6.9% 和 9.7%，转动分别提高 10.7% 和 9.1%。相邻四对的两种第三人称视角均有提升。第一人称两轮分别为 +4.5%、−3.1%，说明背景负载和长帧会影响单轮均值。仅测了一次独立启动，未做跨硬件或跨存档的普遍性推断。

背视最慢一帧由 14.8 ms 变为 42.1 ms。转动超过 16.67 ms 的帧从 4/4,893 变为 2/5,377。平均帧率与 P99 改善，仍有偶发卡顿。

## 为什么有效

- 之前直接提前绘制整个模型会丢失金属高光。本版保留现有的渲染通道、顶点消费者、绘制顺序与光照。仅在符合条件的模型组内，把位置、颜色、纹理坐标、覆盖贴图、亮度、法线合为一次 VertexConsumer 调用。每组共用变换矩阵和法线临时向量，不再逐顶点读取两个 ThreadLocal。动态切线仍由光影渲染器计算。
- 严格匹配 `photon_v1.4_sdbf.zip`、`slashblade_sendims:model/zenith_final/zenith_final.obj`、已有兼容包装和单独提交的 `blade`、`blade_damaged` 或 `sheath`。自定义透明度、手部、阴影、物品栏图标、混合组及不匹配的模型沿用原路径。若资源包替换同路径 OBJ，仍会命中。手持与发光层继续使用前两轮的独立逻辑。
- JFR 记录的第三人称渲染线程执行样本中，含 Face.putVertex 的调用栈从 738/1,174 降到 0/996。新的整顶点接口仍可进入通用写入路径。含 NormalHelper.computeTangent 的样本从 115/1,174 变为 110/996，切线计算依然值得继续研究。JFR 样本表示 CPU 代码路径，不能直接当作 GPU 耗时或帧率收益。
- 采样窗口中未发现 UTF-WorldGen、C2ME worker、streamsreflowing 这三类后台线程的 JFR 执行样本。新建世界时曾出现的地形生成负载已避开。

## 长帧排查

B3 第一人称末尾连续出现 182.8 与 618.6 ms 两帧，统计保留原值。按计时结束时间反推，对应本地时间约 23:56:06.4 至 23:56:07.2。JFR 未显示覆盖该时段的长 GC 暂停或 ZGC 分配阻塞。服务端线程仍以约 50 ms 的周期等待下一个刻。渲染线程有一个原生样本落在动画精灵插值、纹理图集更新、glTexSubImage2D 这条调用链上。单个样本不能证明整个卡顿由贴图上传引起。

该时段前约 4.6 秒 ApricityUI 报告持久化失败，反射查找 CompoundTag.putString 时抛出 NoSuchMethodException。两个时间点未重合，现有证据不足以归因。本次保留原有贴图动画、UI 配置和 JVM 参数。后续应先记录纹理上传调用前后的耗时和实际 GPU 等待，再评估是否要改动。

## 测法和覆盖范围

- 隔离单机副本共 375 个模组 JAR。Minecraft 1.20.1、Forge 47.4.28、GraalVM Java 21.0.5、固定 12 GiB 堆、RTX 5080。2560 × 1377，视距 12，模拟距离 8，关闭垂直同步，maxFps=260。保持自动深度预处理。光影文件 SHA-256 为 `46529e8ce260a8f2557bf482d46e465843b3ef8d40390971c9316454b2ef2dbc`。
- 10 次抽查均为 AE 网络 550 个节点供电、442 个活动、672 个存储元件、168 台运行中的机器、20 台工作中的斯特林发电机、20 个生物和 6 把不同的拔刀剑。主手天顶·裂空。AE 在首末检查之间实际写入和取出各 315,904 件。没有模拟大规模递归自动合成。
- Thermal 熔炉、磨粉机、锯木机和 Ender IO SAG 磨粉机各 42 台，逐台确认输入量变化。Thermal 管道连接发电机并有创造能源补充。补料和清空产物由副本脚本完成。圈内包括牛、羊、猪、鸡、村民。抽查时服务器报告的平均刻耗时在 4.45–5.05 ms 之间。
- JEI 加载完成再等 20 秒后，按 A1、B1、B2、A2 和 B3、A3、A4、B4 的顺序测量，每轮后两组反转镜头顺序。两组都安装同一份补丁，A 用 `sdbfDisablePackedVertices` 恢复原写法，仍有选择分支的开销。每段预热 45 tick，固定镜头约 7 秒，±40° 连续转动约 8.4 秒。截图在计时前完成。逐帧时间来自 FrameTimer，每段 FPS 为总帧数除以总秒数，分位数用排序后向下取整的索引，表中为四段统计量的等权平均。
- [选择分支测试](../tools/pipeline_release/TestBladeHand.java)通过 49,152 组条件，每组核对两次分支决策。[顶点测试](../tools/pipeline_release/TestBladeVertices.java)读取模组内的三个 OBJ 组，用实际 GroupObject、Face 和 Emberbium 矩阵公式，与从 HotAI 补丁恢复出的写入方法比较。用测试用的顶点消费者接收数据，185,784 个整顶点与 4,344 个自定义透明度回退顶点逐项一致。该测试验证数据，不覆盖所有运行时混入。
- 游戏内对比日间侧面、背面、夜间侧面和昼夜刀架，护手、刀鞘末端与刀身发光纹理均可见。未覆盖所有招式、破损状态的实际触发、多人及替换模型。

## 构建与回退

[生成器](../tools/pipeline_release/PatchBladeHand.java)把[写入方法](../tools/pipeline_release/BladeVertex.java)编入现有类。测试替身只参与构建，不进入游戏。对当前 SlashBladeResharped 1.9.67、slashblade_sendims 1.1.10、Emberbium 0.3.32-beta.125、Emberlens 1.8.13 和 Accelerated Rendering 1.0.17 验证。更新前需核对所依赖的接口和输入类。

从实例根目录运行[构建脚本](../tools/pipeline_release/Build-BladeHand.ps1)，使用新输出目录。

```powershell
& .\docs\tools\pipeline_release\Build-BladeHand.ps1 -OutputDirectory (Join-Path $env:TEMP ('sdbf-solid-' + [guid]::NewGuid()))
```

只回退本轮时，退出游戏，将本机 `docs/archive/Photon-SDBF-solid-2026-12-11/prior/` 下的两份补丁按相对路径恢复。直接移走它们会同时关闭此前的手持和发光层优化。

- `hotai/com/tonywww/slashblade_sendims/client/compat/ShaderPackBladeRendering.badiff`
- `hotai/mods/flammpfeil/slashblade/client/renderer/model/obj/WavefrontObject.badiff`

[分段帧率与采样数据](Photon-SDBF-solid-2026-12-11.csv) · [负载检查](Photon-SDBF-solid-2026-12-11-load.csv)
