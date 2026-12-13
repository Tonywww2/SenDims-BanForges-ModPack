# 拔刀剑 1.9.67 的 Hotai 补丁

适用于 Forge 1.20.1、SlashBlade Resharped 1.9.67、slashblade_sendims 1.1.10 与 Hotai 1.0。补丁不修改 JAR。

| 来源 | Hotai 文件 | 改动 |
| --- | --- | --- |
| [#223](https://github.com/0999312/SlashBlade_Resharped/pull/223) · [4a40227](https://github.com/0999312/SlashBlade_Resharped/commit/4a4022737720d534fc88ba4fb3179abac3fd2457) | `hotai/mods/flammpfeil/slashblade/client/ClientHandler.badiff` | 客户端初始化时通过 `ModLoader.get().postEvent` 依次发布刀渲染层和斩击渲染器的注册事件，让其他模组也能收到。 |
| [#224](https://github.com/0999312/SlashBlade_Resharped/pull/224) · [7029387](https://github.com/0999312/SlashBlade_Resharped/commit/70293872c20c8f343a11bc9191f42cd21fe28826) | `hotai/mods/flammpfeil/slashblade/event/handler/RefineHandler.badiff` | 铁砧锻造按实际修复量减少损耗，最低为零。 |
| SDBF 对 #224 的适配 | `hotai/com/tonywww/slashblade_sendims/mixin/slashblade/MixinRefineHandler.badiff` | SenDims 在方法开头接管锻造并取消原方法。对该分支应用相同公式，保留自定义锻造上限、最大耐久、耀魂和费用逻辑。 |

两条锻造路径均使用 `max(0, damage - materialCost * max(1, level / 2))`，其中除法为整数除法。例如当前损耗为 100、消耗 2 份材料、材料附魔能力为 10 时，结果损耗为 90。原有物品只在下一次有效锻造时按新公式结算。

## 验证记录

在 Forge 47.4.28 的整合包副本中，Hotai 加载了三份差分，客户端进入主菜单。临时监听器在 EventJS 的模组总线上依次收到了 `LayerSlashBladeInitEvent` 和 `SlashEffectRenderConsumerInitEvent`，各一次。

从 Mixin 导出的 `RefineHandler` 中提取原方法和 SenDims 注入方法的损耗计算指令，用整数参数替代物品当前损耗、消耗量和材料附魔能力。每个方法均通过 360 组输入，覆盖修复不足、刚好修满和超额修复。此项验证只覆盖损耗计算，未实际操作游戏内铁砧。

## 构建与升级

在实例根目录运行 `./docs/tools/slashblade_pr223_224/Build-And-Verify.ps1`。脚本依赖 JDK 21、Prism 缓存中的 ASM 9.9.1 和本地 Hotai。可用 `-JavaBin`、`-PrismLibraries` 或 `-BuildRoot` 指定路径。

构建器检查三个原始类的 SHA-256，校验修改后的方法，并使用 Hotai 的转换器验证首次加载和重启后的结果相同。输出位于脚本最后打印的独立 `hotai` 目录。构建本身不会改动正式实例中的补丁。

升级拔刀剑或 SenDims 前，分别复核对应类。上游已合入修复时移除对应的旧差分，仍需修复时先核对新字节码再重新生成。即使拔刀剑已经合入 #224，也要单独检查 SenDims 的接管分支。回退本次改动只需移除表中三份差分并重启，保留其余 Hotai 文件。
