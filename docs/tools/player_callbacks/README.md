# Confluence 玩家动画重载回调

适配 ConfluenceOtherworld 1.2.14（261210）内嵌的 Confluence Magic Lib 1.3.3。补丁仅改动 `PlayerGeoAnimatable`，不替换模组 JAR。

## 原因与修复

单人堆快照显示 `PlayerGeoAnimatable.reloadCallbacks` 的静态列表经闭包、`WithParticle`、`player` 留住已替换的本地玩家。原版每次创建玩家动画时登记一次捕获自身的回调，该回调只做 `vanillaModel = null`。原清理仅在客户端退出连接时进行，跨维度复制玩家不会清除此列表。

构造器改为登记一份不捕获玩家的共享回调。它按创建顺序保存弱引用，在登记和重载时压缩已失效项。活跃玩家仍通过 `AbstractClientPlayerMixin.confluence$animatable` 持有自己的动画实例。资源重载时逐个调用原始的 `lambda$new$0`，不改变控制器、动画状态或粒子归属。原有登出处理清空公共列表后，下一次创建画面中的玩家会重新登记并建立新的弱引用列表。第三方回调不被补丁清除。

## 构建与回退

从整合包根目录调用脚本。按实际位置替换脚本目录和测试输出目录。

```powershell
& '<脚本目录>\Build-And-Verify.ps1' -BuildRoot '.codex-tmp\player-callbacks-check' -PrismLibraries "$env:APPDATA\PrismLauncher\libraries"
```

脚本还支持 `-MinecraftRoot` 与 `-JavaBin`。输出位置为 `<BuildRoot>/release/hotai/org/confluence/lib/api/animation/third_person/PlayerGeoAnimatable.badiff`，为避免覆盖旧结果，请使用尚无 release 目录的构建路径。也可用 `-OutputDirectory` 直接指定新输出目录，这种用法不附加 release 子目录。

构建会检查嵌套类原始 SHA-256，确认新方法和构造器之外的字节码保持不变，再校验 ASM 和 HotAI 两轮转换。行为测试加载 HotAI 还原类与真实 `WithParticle` 子类，用测试桩模拟游戏依赖，覆盖普通玩家和粒子玩家、第三方回调、资源重复重载、失效弱项清理、断线重进和粒子实体归属。失效项测试通过主动清除弱引用确保可复现，实际回收请看游戏内快照。

仅部署上述 badiff。游戏内应验证跨维度、重生、重连、多人动画、粒子及资源重载，退出后移除该文件即可回退。若更新嵌套库，重新校验原类和调用方式后再部署。
