# JEI 配方转移的容器负缓存

适用于 JEI 1.20.1 Forge 15.74.0.228 和 HotAI 1.0。生成器核对 RecipeTransferManager 原始 class 的 SHA-256、目标字段及读写点。JEI 更新后先撤下旧补丁，再重新审查和验证。

## 修复范围

单人切维度的堆快照显示，JEI 运行时经 RecipeTransferManager.unsupportedContainers 的 HashSet 持有 InventoryMenu，后者继续引用旧玩家和旧世界。当前版本只在容器 getMenuType 抛出 UnsupportedOperationException 后执行 Set.add，后续查询命中时直接返回 null。

补丁只替换构造器中这一次集合创建，使用实例现有 Guava 31.1 的 MapMaker.weakKeys().makeMap() 和 JDK Collections.newSetFromMap。活跃容器仍由界面或玩家持有，负缓存继续按同一对象命中。菜单关闭且其余强引用消失后，集合只保留弱键，值为布尔标记。两个不同菜单即使有相同 ID、类型、hashCode 或自定义 equals 也分别查询。这个身份语义是相对原 HashSet 的有意变化。配方处理器查找、监听器、菜单逻辑、游戏堆大小和 JEI JAR 均未改动。

## 复现

在实例根目录执行 Build-And-Verify.ps1。参数与 docs/tools/ecopt_cache 相同。默认输出位于 .codex-tmp/jei-transfer-verification/release/hotai/mezz/jei/library/recipes/RecipeTransferManager.badiff。只复制该文件到同名 hotai 相对路径，重启客户端生效。回退时只撤下该文件并重启。

测试将真实补丁经 HotAI 首次转换、持久化和重启恢复，并用 ASM 检查全部方法。执行测试时保留补丁后的构造器和 getMenuType 方法，把 Minecraft 菜单和菜单类型替换为测试桩。验证同一活动菜单仅首次抛异常、支持转移的菜单仍按原逻辑查询、不同实例即使 equals 相等也互不污染、其它异常透传、旧菜单关联对象可回收。离线测试不能代替真实界面的配方转移检查。

游戏内验证应覆盖原版背包、工作台、支持自动填充的模组机器和不支持的容器。反复打开、关闭、切维度并返回，检查同一旧玩家的强引用路径是否消失。其它模块可能还会持有该玩家，不能只依据此补丁断言旧世界已全部释放。
