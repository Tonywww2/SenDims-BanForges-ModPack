# 整合包开发约定

除非用户明确要求新建独立模组，所有新增的 Forge 代码都写在现有的 `SlashBlade-SenDims` 工程中，随 `slashblade_sendims` 一起构建。结构注册、事件处理和 Mixin 也遵循此约定。


## 补丁实现

优先在现有 `SlashBlade-SenDims` 工程中修改源码、使用 Forge 事件或 Mixin，尽量不使用 HotAI。只有明确说明常规方案不可行的原因时才考虑 HotAI，例如确实需要修改接口类且 Mixin 无法安全实现。使用前记录目标类、模组版本、必要性和移除条件，避免与已有 Mixin 重复修改同一逻辑。
