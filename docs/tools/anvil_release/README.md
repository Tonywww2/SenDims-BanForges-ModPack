# JEI 的模拟铁砧与砂轮

适用于 Forge 1.20.1 的 JEI 15.74.0.228。安装两个 HotAI 增量后，模拟菜单按当前玩家身份匹配。静态字段以一次 volatile 写入发布玩家与菜单的一对弱引用。调用者在使用期间正常持有菜单，玩家变化或菜单被回收时重新按原构造器创建。clearCache 仍将缓存置空。无玩家时保留原有空值处理。

堆快照中的静态 ANVIL_MENU 直接持有旧玩家，GRINDSTONE_MENU 经过槽位、背包指向同一玩家。只处理其中一处仍会保留该玩家。配方转移的独立路径由 [jei_transfer](../jei_transfer/README.md) 处理。

没有替换 setAnvilMenu、配方计算、砂轮结果或 JustEnoughThreads 的注入目标。弱引用在内存压力较大时可能更常重建菜单。离线夹具检查活菜单复用、玩家变更、清空、回收和无玩家分支，不能替代游戏内经验消耗和配方展示核对。

从整合包根目录运行总[重建脚本](../runtime_memory/README.md)。单独构建可使用下列命令，输出只写入指定的临时目录。

```powershell
& .\docs\tools\anvil_release\Build-And-Verify.ps1 -BuildRoot "$PWD\.codex-tmp\menu-check"
```
