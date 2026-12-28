# VulkanModForge 0.8.5-alpha 在 SDBF 中的客户端兼容问题

测试环境为 Minecraft 1.20.1、Forge 47.4.28、Java 21.0.5。两份崩溃均来自 2026-12-27 的单人游戏，启动日志均记录了 `state=resolved client=true vulkanBackend=true`。以下时间均为游戏日志本地时间。文末附可独立转交的堆栈节选和扫描范围。

**建议优先复测第一人称持刀与植物魔法火花。** 两者均导致游戏退出。Vulkan 后端禁用了渲染扩展的提供方，仍有调用方只判断模组或类是否存在。此时模组存在，原版对象却缺少扩展接口。启动时的 Mixin 检查无法覆盖所有普通方法和反射调用。

| 编号 | 证据 | 触发点 | 结果 |
|---|---|---|---|
| A1 | 16:47 崩溃栈，两个会话均有快捷栏异常 | 拔刀剑与 Accelerated Rendering | 手持渲染退出游戏，快捷栏渲染报错 |
| B1 | 16:32 崩溃栈 | Botania 的普通火花 | 实体渲染退出游戏 |
| C1 | 两次启动日志 | Yes Steve Model 初始化 Oculus 兼容 | 捕获了 Iris 顶点格式初始化失败，游戏继续运行 |
| D1 | 共用 B1 的调用路径 | 多媒体火花、天翼族之冠 | 可能触发同一强转 |
| D2 | 调用链与本包手册资源 | GuideME 绘制含水的 AE2 指南场景 | 可能把同一强转包装成运行时异常 |
| D3 | 调用链、当前配置和 C1 的日志 | CC:Tweaked 显示器首次绘制或刷新 | 可能再次访问初始化失败的 Iris 类 |
| D4 | 调用链与当前配置 | WATUT 联机动态界面 | 可能在读取未初始化的 Iris 配置时空指针 |

D 组仅做静态核验。它们不代表另外发生了四次崩溃。[英文反馈摘要](ISSUE.md)可直接转交作者。日志摘录见 [evidence.txt](evidence.txt)。

## A1　第一人称持刀导致退出

涉及 Slash Blade: Resharped 1.9.68 与 Accelerated Rendering 1.0.17-1.20.1-alpha。原始文件为 `crash-2026-12-27_16.47.04-client.txt`，第 7–29 行。

1. 16:41:56 和 16:42:04，日志先后取消 AR 的 `core.mixins.buffers.VertexConsumerMixin` 和 `BufferBuilderMixin`。
2. 16:42:38，`slashblade.ar.mixins.json` 的 `AcceleratedGroupObject` 仍混入了 `GroupObject`。16:42:55，VulkanMod 的 `AcceleratedRenderingAvailabilityMixin` 已应用。
3. 16:47:01，绘制快捷栏的 `SlashBladeTEISR.renderIcon:162` 触发异常，被 Forge 的 HUD 渲染器捕获。
4. 16:47:02，第一人称绘制又进入同一条路径，这次异常向外传播，客户端退出。

```text
ItemInHandRenderer
  → SlashBladeTEISR.renderBlade:93
  → BladeFirstPersonRender.render:118
  → LayerMainBlade.renderMainBlade:154
  → GroupObject.render → AcceleratedGroupObject.renderFaces
  → VertexConsumerExtension.getAccelerated:9
ClassCastException  BufferBuilder → IAcceleratedVertexConsumer
```

`mods.flammpfeil.slashblade.mixin.client.compat.ar.ARMixinPlugin` 只查 `LoadingModList` 里有没有 `acceleratedrendering`。`AcceleratedGroupObject.renderFaces` 在字节码偏移 1 调用 `getAccelerated`，到偏移 6 才调用 `isEnabled`。只将 AR 的可用性设为 false，仍会先触发强转。堆栈里的 `sdbf$drawGroup` 负责分派绘制，转换发生在拔刀剑自己的 AR 适配中。

**建议**　Vulkan 后端运行且 AR 接口缺失时，跳过 `mods.flammpfeil.slashblade.mixin.client.compat.ar.AcceleratedGroupObject`，保留原始 OBJ 绘制。调用方也可在取加速消费者之前检查实际接口并回落到常规绘制。回归测试应分别覆盖快捷栏图标和第一人称持刀，确认模型仍然可见。

## B1　植物魔法火花导致退出

涉及 Botania 1.20.1-457-FORGE 与 Emberbium 0.3.32-beta.127。原始文件为 `crash-2026-12-27_16.32.56-client.txt`，第 7–12 和 210 行。

16:30:13，VulkanMod 管理的 `mixin.features.textures=false` 关闭了 `features.textures.animations.tracking.SpriteContentsMixin`。Emberbium 的 `META-INF/mods.toml` 仍注册了兼容用的 `rubidium` 0.7.1。Botania 只检查这个 ID，16:32:51 绘制 `botania:spark` 时进入以下路径。

```text
BaseSparkRenderer.render:56
  → ForgeClientXplatImpl.markSpriteActive:89
  → RubidiumHelper.markSpriteActive:11
  → me.jellysquid.mods.sodium.client.render.texture.SpriteUtil.markSpriteActive:15
ClassCastException  SpriteContents → SpriteContentsExtended
```

**建议**　先在缺少贴图扩展时跳过 Sodium 的活跃标记，保持正常贴图绘制。处理公共入口时还需核对 `markSpriteActiveForFrame` 和 `hasAnimation`。单独补上扩展接口仍有隐患。若 `sodium$hasAnimation()` 返回 true，原方法还会访问 `GlobalChunkBuildContext`，它依赖同样被禁用的 `MinecraftAccessor`。

外部兼容补丁应留意 `RendererMixinGate`。直接以 Emberbium 渲染类为目标，或在混入方法里直接引用已被取消的扩展接口，都可能再次被拦截。可以在实际调用入口处理，能力检查放在普通辅助类中。只要实际后端回到 OpenGL，就应保留可用的贴图追踪。

## C1　YSM 初始化 Oculus 兼容失败

涉及 Yes Steve Model 2.6.5 和 Emberlens 1.8.14，后者注册为 `oculus`。16:31:12 与 16:42:45 均出现 `Failed to setup oculus compat`。VulkanMod 取消了 `net.irisshaders.iris.mixin.vertices.MixinVertexFormatElement`，YSM 仍访问了 `IrisVertexFormats.ENTITY`。

```text
ExceptionInInitializerError
  IllegalStateException  Multiple vertex elements of the same type other than UVs are not supported
  VertexFormatElement.<init>:23
  IrisVertexFormats.<clinit>:23
```

YSM 捕获了异常，客户端继续运行。该类在本次类加载器中已初始化失败，后续主动使用它的代码还能收到 `NoClassDefFoundError`。建议后端不可用时跳过 YSM 的 Oculus 初始化，另行验证 D3。单独消除 YSM 的报错无法保证其他调用方安全。

## D　建议作者补测的场景

### D1　植物魔法的另外两个入口

- 渲染 `botania:corporea_spark`。多媒体火花与普通火花共用 `BaseSparkRenderer.render`，在渲染图标前就会标记贴图。
- 佩戴 `botania:flight_tiara`，选用有可见翅膀的变体，在第三人称观察。`FlugelTiaraItem$Renderer.doRender:417` 也调用了 B1 中的活跃标记。

### D2　GuideME 20.1.15 与 AE2 15.4.12

打开 AE2 指南中的 `example-setups/throw-in-water-automation.md` 或 `example-setups/advanced-certus-farm.md`，滚动到三维场景。两页都引入 `assets/assemblies/throw_in_water.snbt`，结构内确实有水源方块。

`guideme.scene.GuidebookLevelRenderer.renderBlocks:173` 在绘制流体后，分别于 `markFluidSpritesActive:224/227` 标记静止与流动贴图。`guideme.scene.SodiumCompat` 按类名查找 `SpriteUtil.markSpriteActive`，类存在就能获得方法句柄。调用失败会在第 40 行包装为 `RuntimeException` 抛出。建议仅跳过不可用的标记，继续绘制场景。只修 Botania 会漏掉此处。

### D3　CC:Tweaked 1.116.2 的显示器

连接普通或高级显示器，让计算机持续改变显示内容，观察首次渲染及后续刷新。当前 `monitor_renderer = "BEST"`，该版本的 `bestRenderer()` 选择 VBO。

`dan200.computercraft.client.integration.IrisShaderMod.get()` 仅检查 `oculus` 已加载。当前 Iris API 次版本为 2，`getQuadEmitter` 会进入 Iris 分支。`MonitorBlockEntityRenderer.renderToBuffer` 最终调用 `IrisApiV0Impl.createTextVertexSink`，随后 `IrisTextVertexSinkImpl.<clinit>:14` 读取 C1 中的 `IrisVertexFormats.GLYPH`。建议在 Iris 顶点格式不可用时让服务提供者返回空选项，使用 CC 自带文本写入器。

### D4　WATUT 1.2.3 的联机动态界面

两名玩家靠近，其中一人打开箱子或背包，另一人观察动态 GUI。当前客户端允许显示其他玩家的非聊天界面，整合包附带的服务端配置也允许动态预览。实际服务器可以另行关闭。

VulkanMod 的 `OculusMixin` 取消了 `Iris.onEarlyInitialize`，此处原本负责写入 `irisConfig`。`ScreenData$1.m_6505_:52` 调用 `com.corosus.watut.client.screen.RenderHelper.isShadersEnabled:109`，后者只检查反射方法是否存在，随后对 `Iris.getIrisConfig()` 的返回值反射调用实例方法。若返回 null，会抛出未被该处捕获的 `NullPointerException`。建议先判断实例是否存在，缺失时走无光影分支。

## E　其他检查结果

| 编号 | 模组 | 处理意见 |
|---|---|---|
| E1 | Mysterious Mountain Lib 1.7.0 | `AcceleratedBedrockPart.compile` 也先取 AR 消费者再判断开关。本包清单只注册 `mixins.mmlib.json`，两个会话均未发现该 AR 混入生效。仅在开启这项兼容时追踪。 |
| E2 | Flerovium、汇流内嵌的 ThreeDimensionParticle、Shoulder Surfing、Carbon | 前三者对应的物品渲染、贴图计时器或 Iris 混入已被取消。Carbon 查询的是另一包名下的 SpriteUtil，反射失败有回退。 |
| E3 | Iceberg 1.1.25、Sophisticated Storage | Iceberg 的 `CheckedBufferSourceSodium$1.push:61` 有未经保护的顶点写入器转换，当前未证实有活跃调用方传入不支持的消费者。Sophisticated Storage 的对应分支先做类型检查。 |
| E4 | Sketch Render 0.1.0a | `IndirectDrawChunkRenderer.render:125` 尝试转换为 `ShaderChunkRendererExt`。入口依赖 Sodium 的区块渲染器，两个 Vulkan 会话均缺少实际执行证据。 |
| E5 | DeRenderPatcher 1.3.0 | VulkanMod 报告一个未匹配的注入点，涉及 `ShaderInstance.apply` 中的 `DepthColorStorage.disableDepthColor`。没有对应的致命堆栈。 |
| E6 | SenDims 1.2.3 | `WavefrontObjectMixin` 使用 `CoreFeature.isRenderingHand`，没有调用 A1 的强转方法。`ObjGroupBatch$Iris` 对反射访问失败和 `LinkageError` 有回退。 |
| E7 | 其余直接引用 | Bocchium、Chloride、Cull Less Leaves、XaeroPlus 等含选项和界面集成。NuclearCraft 内嵌库、Vanillin、FISM 含渲染事件或光影状态查询。单凭这些引用无法认定会崩溃。 |

VulkanMod 自带的 GL 重定向扫描还列出 8 个类缺少部分签名。完整名称和签名见 [gl-redirect.txt](gl-redirect.txt)。其中包含 macOS 的 CGL 调用和本次未选用的 Flywheel indirect 后端。本次日志实际选用 `flywheel:instancing`。这些记录用于排查覆盖范围，不计入已确认崩溃。

## 扫描范围与附件

对当前 `mods` 目录中的 380 个顶层 JAR 和 270 个内嵌 JAR 条目递归执行两轮 ASM 9.10.1 静态扫描，共读取 156,863 个 class 条目，字节码解析失败为零。按 SHA-256 去重后有 567 个归档。按条目统计时保留了重复库、多版本类和其他加载器的兼容代码。运行时会从中选择部分加载。

核对了混入目标及实现接口、强制转换、调用指令、字段、部分方法句柄及反射字符串，并对照崩溃报告和两次 Vulkan 启动日志。没有逐个进入玩法场景复现。运行时生成的代码、拼接类名、未执行分支和其他驱动环境仍可能有遗漏。清单对应扫描时的安装文件，不能据此断言两个历史会话中的每个 JAR 都逐字节相同。

- [evidence.txt](evidence.txt) 收录两次崩溃的关键堆栈、混入记录和配置摘录，已省去本机路径、玩家信息和世界坐标。
- [mod-summary.csv](mod-summary.csv) 按顶层 JAR 汇总。计数列按外部调用方的方法去重，内嵌库归入宿主。空白仅表示未列入重点分析。
- [call-sites.csv](call-sites.csv) 列出第三方字节码中直接引用渲染组件的指令和源码行号。取消标志为 1 表示对应会话日志明确取消了该调用方混入。0 表示未检出取消记录，不能证明路径已执行。反射调用另见正文。
- [inventory.csv](inventory.csv) 列出所有扫描条目、类数和 SHA-256。附件不含任何模组 JAR 或世界存档。
