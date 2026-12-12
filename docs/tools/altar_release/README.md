# Confluence 方块实体释放

仅适用于项目内的 ConfluenceOtherworld 1.2.14-1.20.1-261210、GeckoLib 4.8.6 和 HotAI 1.0。补丁只涉及祭坛与保险箱的两个方块实体构造器。

## 证据与修复

同一次跨维度测试的强引用路径里，GeckoLibNetwork 的静态 SYNCED_ANIMATABLES 映射分别通过两个不同的 AltarBlock$BEntity 及其 level 字段指向两个旧 ClientLevel。这个结果只能说明有两条实测路径，不能据此推算整个映射大小或每次切换的净泄漏量。保险箱是本地 Confluence JAR 中发现的同类误注册，属于预防性修复。

两种方块实体都是 GeoBlockEntity，创建每个实体时却都调用 SingletonGeoAnimatable.registerSyncedAnimatable(this)。当前 GeckoLib 会用实例的 identityHashCode 查询或生成类名和递增序号组成的标识，随后把实体强引用放入全局表。再次加载同一方块会产生新实例和新标识。这条路径没有随区块卸载移除条目。

每个补丁只将一次静态注册调用替换为 POP，以相同栈效果丢弃之前压入的 this。保留实例动画缓存、控制器、物品栏、NBT 及方块包。祭坛的 playAnimation 仍调用 GeoBlockEntity.triggerAnim，发送包含 BlockPos 的 BlockEntityAnimTriggerPacket。接收端从当前世界按位置查询方块实体，不经单例映射。没有改动 GeckoLib 或其它单例对象。

## 构建与验证

在脚本所在目录运行，默认按 `docs/tools/<子目录>` 定位整合包根目录，也可通过 `-MinecraftRoot` 和 `-BuildRoot` 显式指定。

```powershell
.\Build-And-Verify.ps1
```

构建检查两个输入类的 SHA-256、GeoBlockEntity 协议、按位置的动画发包接收路径、替换后的 ASM 栈、逆向还原后类字节一致性，以及 HotAI 初次转换和重启重放。脚本只输出到构建目录，不直接部署。使用成功构建的以下文件，以 release 为相对根目录。

- `release/hotai/org/confluence/mod/common/block/functional/crafting/AltarBlock$BEntity.badiff`
- `release/hotai/org/confluence/mod/common/block/functional/SafeBlock$BEntity.badiff`

离线校验不包含实际游戏中的动画和联网。副本验收应在包含多个祭坛的区域往返，检查同一玩家重进、多个玩家观察及对应方块的动画是否正确，测试祭坛合成和保险箱的物品存取、保存与重新加载。回收后检查全局映射是否仍持有这两类对象。其它旧世界路径需要独立处理。回退时正常退出，移走本次两个文件并恢复部署前的同名文件，重新启动。
