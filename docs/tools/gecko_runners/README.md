# ParticleStorm 与 GeckoLib 重载回调的生命周期修复

> 仅用于旧版回退。汇流 1.2.14 已内嵌 ParticleStorm 1.7.2，上游删除了旧的静态回调列表。当前整合包不再安装下列三份差量。

适配 ConfluenceOtherworld 1.2.13（261123）内嵌的 ParticleStorm 1.6.0、GeckoLib 4.8.6 与 HotAI 1.0。此补丁保留粒子渲染、定位器计算、动画播放和资源重载。三份增量必须一起部署、一起回退。

## 为什么旧世界还活着

单人副本的堆引用路径显示，GeckoLibHelper 的静态 runners 列表强持有回调，回调捕获 AnimatableInstanceCache。缓存的 animatable 引用实体或玩家动画，其中的玩家再指向所属的旧 ClientLevel。前往另一个维度时没有登出，原始的登出清空逻辑尚未执行。

检查内嵌 ParticleStorm JAR 后确认两个客户端 Mixin 都向此列表登记了捕获自身的回调。

- AnimatableInstanceCacheMixin 在构造结束登记，重载时清理已加载的粒子 ID 表和定位器状态表。堆样本中直接观察到这一条路径。
- AnimationControllerMixin 在控制器构造结束登记，重载时将骨骼定位器列表置空。这个入口会把控制器绑定的动画实体带入同一静态表，属于源码结构相同的风险。此处没有将两条路径的占用重复计算。

## 改动范围

两个 Mixin 保留原始 lambda 的完整行为。每个实例的私有 transient 字段强持自己的回调，静态表只为这两类回调登记 WeakReference。实例存活时重载回调也存活。实例及其回调互相引用时，只要外部无强引用，GC 就可以回收两者。其他来源传给公开 addReloadCallback 的普通回调继续由表强持有，不要求外部模组自行存一份。

登记、清理和重载快照均使用原有注册表作为锁。按原顺序在锁外执行强引用快照，回调中新登记的任务在下一次重载中执行。每隔 max(64, 当前表长 / 4) 次实例登记，以及每次重载时，原地压缩列表并去掉已失效的弱引用。没有增加后台线程或每帧扫描。若长时间没有登记或重载，少量弱引用壳可保留至下次清扫，不会阻止对象被回收。保留登出时原有 clearReloadCallbacks 操作，不在切维度时额外清空列表。

ParticleStorm 的 mixins.json 把两个入口都列于 client 组。增量不为独立服务端增加入口，未改变网络包、JVM 或存档。离线测试不能替代实际客户端 Mixin 装配、真实粒子效果及独立服务端的兼容性测试。

## 构建和测试

在整合包根目录运行以下命令，使用本机 JDK 21、Prism 的 ASM 与 fastutil、已安装的 HotAI 和 ConfluenceOtherworld。路径可由 -JavaBin、-PrismLibraries、-MinecraftRoot 和 -BuildRoot 指定。默认构建目录为 `.codex-tmp/gecko-runners-verification`。脚本不会安装增量或重写模组 JAR。

```powershell
.\docs\tools\gecko_runners\Build-And-Verify.ps1
```

构建器校验三个原始类的 SHA-256，检查两处构造器登记调用、ASM 数据流以及 HotAI 首次转换和重启重放的一致性。验证器对重放后的真实 Mixin 回调及注册表方法做隔离加载，只剥离运行它们无需的 Forge 元数据依赖、其他方法和矩阵初始化。已通过活实例的重复清理、控制器骨骼列表清理、失去实例后 GC、普通回调顺序、失效项压缩、登出、回调内登记、2,400 个并发实例及重载测试。

以下三个产物均在构建目录的 `release/hotai/org/mesdag/particlestorm/` 下。保持相对路径，将增量置于游戏根目录的 hotai 树内。不要部署构建过程提取的 ParticleStorm.jar 或临时类文件。升级 Confluence、ParticleStorm 或 GeckoLib 时先移出这三个增量并对新版本重新审查。哈希在构建时检查，不能替代升级审查。

| 文件 | 本次 SHA-256 |
| --- | --- |
| api/geckolib/GeckoLibHelper.badiff | 11cd71be8999cc903015b79b375975c9f0232b0a217753d79b668b53cd4bd7ae |
| mixin/integration/geckolib/AnimatableInstanceCacheMixin.badiff | a1005c23aa7e5890d015c80678bb1109f424340945428a6b4e9194028139b4a3 |
| mixin/integration/geckolib/AnimationControllerMixin.badiff | 87f23766cbe4f9eaa2584b91d5cfa92b35aadcc27c992a6a7fce98fa698d6f02 |

## 游戏验收

检查 HotAI 日志中三个类都完成应用。保持原样加载存档副本，在同一原点和下界间至少往返三轮，静置并统一回收后核对旧世界、旧玩家和动画实体的数量及强引用路径。重载资源前后分别检查带定位器的动画、粒子跟随及退出重进。其余模组仍可能持有不同的旧世界引用，需要独立排查。
