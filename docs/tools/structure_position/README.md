# 结构模板坐标复用

适用于 Minecraft 1.20.1、Forge 47.4.28 当前客户端和 HotAI 1.0。补丁针对 `StructureTemplate$StructureBlockInfo` 的构造器，紧挨 `f_74675_` 赋值前共享相同数值的不可变 BlockPos。每个 record、方块状态、NBT 引用、原参数及原有 RETURN 保持原样。没有淘汰结构模板，也没有改动世界生成顺序。

只处理运行时类严格等于 BlockPos 且三个分量都在 0 到 63 之间的坐标。null、子类、MutableBlockPos 和越界值原样通过。构造器本身无法区分模板局部坐标和恰好落在这个范围内的世界坐标，后者也可能共享。坐标的值保持一致，在这一范围内不保证与调用方传来的对象引用相同。位置池独立创建坐标值，不保存调用方对象、世界、状态或 NBT。

按 x、y、z 各 6 位无冲突索引，惰性填入 AtomicReferenceArray，多个线程首次遇到同一个位置时用原子比较交换发布唯一值。最多保留 262,144 个位置。在本机 8 字节引用、24 字节 BlockPos 的样本下，数组约 2 MiB，全部填满后合计约 8 MiB，另有少量对象头。这部分空间跨世界保留。构造器已经收到位置对象，补丁主要减少长期留存，不会免掉调用方原本的临时分配。

## 构建和验证

在此脚本所在目录执行。默认按项目 `docs/tools/<子目录>` 布局定位根目录，可用 `-MinecraftRoot`、`-BuildRoot`、`-JavaBin` 和 `-PrismLibraries` 指定路径。

```powershell
.\Build-And-Verify.ps1
```

成功后输出到构建目录的 `release/hotai/net/minecraft/world/level/levelgen/structure/templatesystem/StructureTemplate$StructureBlockInfo.badiff`。构建不会自动更改游戏。补丁只对与本地 Forge 输入字节码一致的实例使用，独立服务端须单独确认，不能直接用未打 Forge 补丁的 SRG JAR 构建。构建校验输入 SHA-256，当前为 `f5dae3db76aac1d5ccef6bc9b7b6b71004ed6197acc34ab2b15cdb19c080d345`。

离线验证使用原 record 字节码和测试边界类型，覆盖全部 262,144 个坐标、八线程首次创建、极值、越界、子类、null、NBT 与状态引用、record 等值和 HotAI 重启重放。StructureEssentials 的构造器 RETURN 注入读取 state 和 nbt。MoreJS 保留位置字段的 Final 注解，Confluence 增加额外字段，因此只复用位置，不能复用整条 record。

副本验证时保持相同种子、路线、视距和 JVM。检查 HotAI 及 Mixin 加载、结构方块 NBT、拼图放置与旋转、第三方结构生成、首次加载及重新进入。对比相近模板和 StructureBlockInfo 数量下回收后的 BlockPos 数量，并计入位置池引用数组。退出后移走该补丁并恢复部署前同名文件即可回退。