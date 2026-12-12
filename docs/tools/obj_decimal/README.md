# SenDims OBJ 冷解析分配优化

仅对 `slashblade_sendims-1.1.10.jar` 内已核对的 `ObjMeshData$Tokens.floating(int)` 生成 HotAI 增量。安装时保留 JAR、资源包、模型、磁盘缓存、模组配置和启动参数。HotAI 目标路径为 `hotai/com/tonywww/slashblade_sendims/startup/ObjMeshData$Tokens.badiff`。

## 适用范围

SenDims 会按源文件字节、字符集和格式版本计算磁盘缓存键。`ObjParserBridge` 仅在未命中时调用 OBJ 解析器。现有 `objDiskCache=true` 和 `objCacheMiB=128` 足够，无需更改。2026-12-11 正式实例日志显示 155 个模型、解析 0 次、磁盘命中 156 次。此前空缓存的副本 B 解析 155 次，副本 C 解析 51 次，D 解析 0 次。该补丁主要适用于初次运行、资源包更新及缓存缺失。不要为使用补丁清空有效缓存。

## 数值一致性

上层 `ObjMeshData.parse` 先执行原语法校验。对于去掉负号后长度至多 15 的普通十进制串，在原字符串上累积整数和十进制分母，两者都可精确表示成 double。非零数值位于 float 正规数范围。相邻 float 的中点都能被 double 精确表示，因此只有 double 除法结果恰好位于 float 中点时才可能产生双重舍入差异。通过尾数被截去的 29 位检测这种情况，并回退原有 `Float.parseFloat`。较长数字一律回退，保留负零及原始异常路径。未增加全局缓存、可变共享状态或线程。

## 离线构建及验证

在整合包根目录执行以下命令，依赖本机 JDK 21、Prism 的 ASM、HotAI 1.0 和 SenDims 1.1.10。脚本可以使用 `-JavaBin`、`-PrismLibraries`、`-MinecraftRoot` 与 `-BuildRoot` 指定位置。默认只在临时构建目录产生文件，未自动安装。

```powershell
.\docs\tools\obj_decimal\Build-And-Verify.ps1
```

- 构建器先检查 Tokens 和上层 ObjMeshData 的 SHA-256。源码中的两个签名对应当前 JAR。升级模组后若任一类变化，先移出旧增量，重新审查再构建。构建时的签名检查无法代替升级时的版本管理。
- ASM 静态检查、HotAI 首次转换与读取增量的两轮字节一致性、JVM 完整验证均通过。独立进程分别运行原版和补丁版，校验 100,018 个十进制值与 7 个原始回退案例。
- 按资源路径汇集启用的 JAR 及 KubeJS 覆盖中的 155 个模型（118,060,282 字节）。不模拟额外资源包或实际游戏并发。原版和补丁的顶点、法线、纹理坐标原始浮点位、分组、绘制模式和面索引的总 SHA-256 均为 `8ba8c278c63c924d4ea9e49113e48bc58eee3fb46a31955af214d04e65e1216b`。
- 本机一次单线程无缓存重放中，ThreadMXBean 记录的解析分配从 1,781.69 降至 479.26 MiB，减少约 73.1%。计数覆盖读取内存中的原始字节和解析，不含 ZIP 提取与结果摘要。此数据只反映冷解析期间的累计分配，不能推算游戏工作集、稳定堆、启动耗时或已命中缓存时的收益。

## 部署与回退

脚本成功后，从构建目录的 `release` 下按相对路径部署上述单个 `.badiff`。请勿同时部署临时 `.class`。当前验证的增量 SHA-256 为 `2aa7d60001ad18fa6a1647aab2a9c2613f17226310f4db4d69bae4a339951ffd`。回退时仅移出该增量，重启生效。无需清理 OBJ 缓存。

