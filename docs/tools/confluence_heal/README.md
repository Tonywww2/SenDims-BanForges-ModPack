# 汇流治疗倍率注入

对应 SlashBlade-SenDims 1.1.10。汇流 Forge 1.2.14 将 LivingEntityEvents.heal 改名为 heal$Lowest，保留了事件类型、数值和顺序。三个 @ModifyConstant 使用两个完整方法名，仍要求至少命中一次。活力水晶和红心灯笼的治疗乘数各为 1.05，生命篝火为 1.025。

本实例的特供 JAR 已编入两份更新的 Mixin 类。外部 SlashBlade-SenDims 仓库使用 [源代码补丁](SDBF-Confluence-heal-1.2.14.patch)。重建特供 JAR 前，在对应仓库检查并合并此修改，避免下次构建退回旧选择器。更新时保留新的特供源码改动。

原始特供 JAR 的 SHA-256 为 `40340328c82e9eddbad1654023240b1c8840cbb80d77267b9c13c6c1bcba6e9d`。

本实例修订版的 SHA-256 为 `4cf9e06448b1985d846cbab98cba8f6f46e3b009a3635bf056d970fc407c1880`。两个 JAR 的文件列表相同，解压比对仅 HealBuffBlockMixin.class 和 VitalCrystalMixin.class 有差异。
