# 整合包开发约定

除非用户明确要求新建独立模组，所有新增的 Forge 代码都写在现有的 `SlashBlade-SenDims` 工程中，随 `slashblade_sendims` 一起构建。结构注册、事件处理和 Mixin 也遵循此约定。
