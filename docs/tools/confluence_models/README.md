# 汇流 1.2.14 的 Forge 物品模型

适用文件为 ConfluenceOtherworld-forge-1.2.14-1.20.1-261210.jar。Forge 1.20.1 的自定义物品模型需要用 `inventory` 变体查找。上游的 `ModClientSetups.asCustomModel` 改用了 `standalone`，第一次测试触发 25 条 ModernFix 模型烘焙失败，包含向导巫毒娃娃、8 种魂、露西斧和 15 种宝藏袋。

生成器只更改这个方法构造 ModelResourceLocation 时的字符串，保留其他独立模型以及 WrappedBakedModel 的实现。编译前锁定输入类的 SHA-256，检查目标唯一性与构造器参数，验证栈以及 HotAI 首次转换和重新加载结果。此补丁仅作用于客户端。

从游戏目录使用以下命令在一个新目录中复现。

```powershell
& .\docs\tools\confluence_models\Build-And-Verify.ps1 -BuildRoot (Join-Path $env:TEMP ('sdbf-inventory-' + [guid]::NewGuid()))
```

统一校验清单在 [patches.json](../runtime_memory/patches.json)。下一版汇流若已恢复 Forge 物品变体，先移走 `hotai/org/confluence/mod/client/event/ModClientSetups.badiff`，然后在新实例核对模型烘焙日志。
