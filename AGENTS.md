# 整合包开发约定

除非用户明确要求新建独立模组，所有新增的 Forge 代码都写在现有的 `SlashBlade-SenDims` 工程中，随 `slashblade_sendims` 一起构建。结构注册、事件处理和 Mixin 也遵循此约定。


## 补丁实现

优先在现有 `SlashBlade-SenDims` 工程中修改源码、使用 Forge 事件或 Mixin，尽量不使用 HotAI。只有明确说明常规方案不可行的原因时才考虑 HotAI，例如确实需要修改接口类且 Mixin 无法安全实现。使用前记录目标类、模组版本、必要性和移除条件，避免与已有 Mixin 重复修改同一逻辑。

## 客户端实机测试

使用 JET（Just Enough Threads）时，必须等本次进档的 JEI 后台初始化完成，才能开始测试，包括合并快测。当前版本以本次 `Starting JEI...` 之后 `justenoughthreads-start` 线程输出的 `Starting JEI took … seconds` 为完成标志。重新进档或重新初始化后要重新确认。进世界、画面可操作和固定延时均不能作为完成依据。未确认完成时不启动测试，不采集性能数据。
