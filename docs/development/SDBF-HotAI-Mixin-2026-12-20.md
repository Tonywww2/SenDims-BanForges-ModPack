# SenDims 整合包补丁迁移清单

## 范围

本次检查了 83 个 `.badiff` 和 1 个替换类。现版有 82 个目标，另有两个目标已从汇流的内嵌模组移除。旧加载器与补丁已从运行目录移出。客户端与服务端使用同一个 `slashblade_sendims-1.2.2.jar`，不再安装 HotAI。

- 现版目标中的 79 项由 SenDims 的 Mixin 接管。另有 3 项原本作用于 SenDims 自身，分别合入精炼 Mixin、光影下的拔刀剑渲染和 OBJ 数值解析代码。
- 旧 `AbstractTerraNPC` 的专服字段清理保留目标存在检查。现版没有该类，没有执行该注入。当前 TerraCurio 也没有旧 `ModularBowItemMixin`，因此撤掉原来针对该注入的补丁。
- 目标数和 Mixin 数不同。祭坛与保险箱共用一份实现，部分修复需要辅助访问器，SlashBladeTetra 分成客户端和专服两条路径。
- 原本直接修补其他模组 Mixin 类的功能，尽量改为注入最终目标。涉及字段布局、移除方法、调用作用域、其他模组已合并方法的处理由 `SenDimsMixinConfigPlugin` 调用 `PackMixinHooks` 在 Mixin 的前后阶段完成。这里仍有 ASM 树级操作。没有额外加载器或运行时差分文件。

## 构建和维护

所有实现均在 `SlashBlade-SenDims`。普通源代码和 Mixin 配置插件在 `src/main`。需要和整合包发行版的 SRG 签名对应的代码在 `src/pack/java/com/tonywww/slashblade_sendims`，由 `pack-mixins.gradle` 编译并写入同一份 JAR。注册位置为 `src/main/resources/slashblade_sendims.mixins.json` 的 `mixins`、`client` 两组。表中的 `port.` 路径相对于 `com.tonywww.slashblade_sendims.mixin`。

构建需要完整客户端的模组和 PrismLauncher 的 Forge 47.4.28 库，默认使用本机 SenDimsBanForges 实例。其他环境可传入 `-PsdbfPackDir=<实例的 minecraft 目录>` 和 `-PsdbfPrismDir=<PrismLauncher 根目录>`。专服通过现有 AllTheLeaks 携带的 MixinSquared 取消 SlashBladeTetra 引用客户端类型的注入。升级这两个模组时请复查 `META-INF/services/com.bawnorton.mixinsquared.api.MixinCanceller` 和独立服务端启动。

本次使用 JDK 17 和 Gradle 离线构建，沿用本地 SlashBlade、Productive Bees 和 Ponder 缓存。游戏用 JDK 21。客户端用不含 HotAI 和 SimpleLogin 的临时实例进入世界，主动加载了 80 个目标类。78 个迁移 Mixin 在客户端应用，余下一个为专服路径，一个因缺少目标类而跳过。独立服务端用打包工具在回环地址启动，应用了 52 个迁移 Mixin。日志确认原配方注入已取消，`SbtDedicatedIngredientMixin` 已应用。服务器就绪后执行 `list` 和 `stop`，正常退出。验证覆盖了加载、进世界和专服启动，未逐个跑完全部玩法分支。

客户端日志中，ALI 提示未识别 `JewelOrder` 交易类型，JEI 的弱引用集合替换会触发 Mixin 对 `@Mutable @Final` 的写入提示。两项未阻断启动，交易展示需在游戏中进一步核对。

## 安装和回滚

已安装 pr_261219 的玩家和服主可使用 [累积更新包](../releases/SDBF-Update-2026-12-20.zip)，不要再叠加旧补丁包。安装器在覆盖前校验文件并备份到 `.sdbf-backups`。回滚时先退出游戏或关服，再将同一批备份里的 SenDims、脚本、加载器和旧补丁一并恢复。开发实例的迁移前备份在 [before.zip](../archive/mixin-port-20261220/before.zip)。

## 验证记录

- [客户端 Mixin 加载记录](../archive/mixin-port-20261220/client-loaded.log) 和 [独立服务端 Mixin 加载记录](../archive/mixin-port-20261220/server-loaded.log)
- [双端预检](../archive/mixin-port-20261220/final-preflight.log) 和 [构建与归档校验摘要](../archive/mixin-port-20261220/verified.json)
- 运行目录、累积更新包、客户端隔离实例与服务端附件中的 JAR 使用相同的 SHA-256 值 `475e64165975d30a4678d0ea0e746bae8b7db1f980dbc546aeb30c08dee1000d`。

## 逐项对应关系

| 原目标类 | 新实现 | 处理方式 |
| --- | --- | --- |
| `baguchan.bagusmob.registry.ModEntityRegistry` | `port.common.ModEntityRegistryMixin` | 已应用 |
| `cn.star.star_optimized.AsyncEventSystem` | `port.common.AsyncEventSystemMixin` | 已应用 |
| `cofh.thermal.core.common.block.entity.device.DeviceTreeExtractorBlockEntity` | `port.common.DeviceTreeExtractorBlockEntityMixin` | 已应用 |
| `cofh.thermal.expansion.common.block.entity.machine.MachineInsolatorBlockEntity` | `port.common.MachineInsolatorBlockEntityMixin` | 已应用 |
| `com.davenonymous.bonsaitrees3.blocks.BonsaiPotBlock` | `port.common.BonsaiPotBlockMixin` | 由 Mixin 插件处理 |
| `com.derenderpatcher.compat.ShaderCompat` | `port.client.ShaderCompatMixin` | 已应用 |
| `com.derenderpatcher.mixins.MixinIrisRenderingPipeline` | `port.client.IrisRenderingPipelineMixin` | 在最终类上应用 |
| `com.elfmcys.yesstevemodel.o0oO0ooOo0o0OOO0oo0Ooooo` | `port.client.YsmVectorMixin` | 已应用 |
| `com.iafenvoy.jupiter.compat.forgeconfigspec.NightConfigHolder` | `port.common.NightConfigHolderMixin` | 已应用 |
| `com.ishland.c2me.base.common.AdaptiveWorldGenController` | `port.server.AdaptiveWorldGenControllerMixin` | 已应用 |
| `com.ishland.c2me.opts.scheduling.mixin.idle_tasks.autosave.enhanced_autosave.MixinThreadedAnvilChunkStorage` | `port.server.ChunkAutoSaveMixin` | 在最终类上应用 |
| `com.locknar.backpacksidegui.client.SideBackpackClient` | `port.client.SideBackpackClientMixin` | 已应用 |
| `com.locknar.backpacksidegui.server.ServerSidePanel` | `port.server.ServerSidePanelMixin` | 已应用 |
| `com.naterbobber.darkerdepths.entities.VoidSoulEntity` | `port.common.VoidSoulEntityMixin` | 已应用 |
| `com.naterbobber.darkerdepths.events.PlayerEvents` | `port.server.PlayerEventsMixin` | 已应用 |
| `com.ninni.species.server.entity.mob.update_4.Flaminco` | `port.common.FlamincoMixin` | 已应用 |
| `com.pandaismyname1.ultraterraforged.world.worldgen.cave.LayerCaves` | `port.server.LayerCavesMixin` | 已应用 |
| `com.riichimahjongforge.gimmicks.EndermanCarriesMahjongTile` | `port.server.EndermanCarriesMahjongTileMixin` | 已应用 |
| `com.riichimahjongforge.mahjongcore.MahjongWinEffects` | `port.common.MahjongWinEffectsMixin` | 已应用 |
| `com.riichimahjongforge.mahjongtable.MahjongTableBlock` | `port.common.MahjongTableBlockMixin` | 已应用 |
| `com.riichimahjongforge.mahjongtable.MahjongTableBlockEntity` | `port.common.MahjongTableBlockEntityMixin` | 已应用 |
| `com.sighs.apricityui.util.LocalStorage` | `port.client.LocalStorageMixin` | 已应用 |
| `com.themahjong.driver.TheMahjongDriver` | `port.common.TheMahjongDriverMixin` | 已应用 |
| `com.themahjong.yaku.WinCalculator` | `port.common.WinCalculatorMixin` | 已应用 |
| `com.tonywww.slashblade_sendims.client.compat.ShaderPackBladeRendering` | `client.compat.ShaderPackBladeRendering` | 合入 SenDims 源码 |
| `com.tonywww.slashblade_sendims.mixin.slashblade.MixinRefineHandler` | `mixin.slashblade.MixinRefineHandler` | 合入原有 Mixin |
| `com.tonywww.slashblade_sendims.startup.ObjMeshData$Tokens` | `startup.ObjMeshData$Tokens` | 合入 SenDims 源码 |
| `com.whisent.kubeloader.impl.mod.ModContentPackProvider` | `port.common.ModContentPackProviderMixin` | 已应用 |
| `com.xinian.tickaccelerate.config.TOMLConfiguration` | `port.common.TOMLConfigurationMixin` | 已应用 |
| `com.yungnickyoung.minecraft.yungscavebiomes.mixin.frosted_caves.AquiferMixin` | `port.server.FrostAquiferMixin` | 在最终类上应用 |
| `com.yungnickyoung.minecraft.yungscavebiomes.mixin.marble_caves.NoiseChunkMixin` | `port.server.NoiseChunkLevelMixin` | 在最终类上应用 |
| `com.yungnickyoung.minecraft.yungscavebiomes.world.NoiseSamplerBiomeHolder` | `port.server.NoiseSamplerBiomeHolderMixin` | 已应用 |
| `de.melanx.skyblockbuilder.EventListener` | `port.server.EventListenerMixin` | 已应用 |
| `dev.architectury.registry.registries.forge.RegistrarManagerImpl$RegistryProviderImpl$EventListener` | `port.common.RegistrarManagerImplRegistryProviderImplEventListenerMixin` | 已应用 |
| `dev.ftb.mods.ftblibrary.sidebar.SidebarButtonManager` | `port.client.SidebarButtonManagerMixin` | 已应用 |
| `dev.latvian.mods.kubejs.thermal.KubeJSThermalPlugin` | `port.common.KubeJSThermalPluginMixin` | 已应用 |
| `dev.shadowsoffire.apotheosis.adventure.compat.GatewaysCompat$BossWaveEntity` | `port.server.GatewaysCompatBossWaveEntityMixin` | 已应用 |
| `dev.shadowsoffire.apotheosis.adventure.socket.SocketingRecipe` | `port.common.SocketingRecipeMixin` | 已应用 |
| `dev.uncandango.alltheleaks.leaks.common.mods.forge.Issue10684` | `port.common.Issue10684Mixin` | 由 Mixin 插件处理 |
| `first.ecopt.EcoptBlockCache` | `port.common.EcoptBlockCacheMixin` | 由 Mixin 插件处理 |
| `first.ecopt.EcoptBlockCache$Table` | `port.common.EcoptBlockCacheTableMixin` | 由 Mixin 插件处理 |
| `me.desht.pneumaticcraft.client.pneumatic_armor.ClientArmorRegistry` | `port.client.ClientArmorRegistryMixin` | 已应用 |
| `mezz.jei.library.plugins.vanilla.anvil.AnvilHelper` | `port.client.AnvilHelperMixin` | 已应用 |
| `mezz.jei.library.plugins.vanilla.grindstone.GrindstoneHelper` | `port.client.GrindstoneHelperMixin` | 已应用 |
| `mezz.jei.library.recipes.RecipeTransferManager` | `port.client.RecipeTransferManagerMixin` | 已应用 |
| `mods.flammpfeil.slashblade.client.renderer.model.obj.WavefrontObject` | `port.client.WavefrontObjectMixin` | 已应用 |
| `mods.flammpfeil.slashblade.compat.playerAnim.VmdAnimation` | `port.client.VmdAnimationMixin` | 已应用 |
| `mods.flammpfeil.slashblade.recipe.RequestDefinition` | `port.common.RequestDefinitionMixin` | 已应用 |
| `net.irisshaders.iris.mixin.vertices.MixinBufferBuilder` | `port.client.BufferPolygonsMixin` | 在最终类上应用 |
| `net.irisshaders.iris.pathways.colorspace.ColorSpaceFragmentConverter` | `port.client.ColorSpaceFragmentConverterMixin` | 已应用 |
| `net.irisshaders.iris.pipeline.IrisRenderingPipeline` | `port.client.IrisRenderingPipelineMixin` | 已应用 |
| `net.irisshaders.iris.shaderpack.ShaderPack` | `port.client.ShaderPackMixin` | 已应用 |
| `net.minecraft.util.profiling.ActiveProfiler` | `port.common.ActiveProfilerMixin` | 已应用 |
| `net.minecraft.world.level.levelgen.structure.templatesystem.StructureTemplate$StructureBlockInfo` | `port.common.StructureTemplateStructureBlockInfoMixin` | 已应用 |
| `net.povstalec.sgjourney.common.blockstates.StargateBlockState` | `port.common.StargateBlockStateMixin` | 已应用 |
| `net.tracen.umapyoi.UmapyoiConfig` | `port.common.UmapyoiConfigMixin` | 已应用 |
| `net.tracen.umapyoi.compat.jei.JEIPlugin` | `port.client.JEIPluginMixin` | 已应用 |
| `net.tracen.umapyoi.events.handler.CommonEvents` | `port.server.CommonEventsMixin` | 已应用 |
| `net.tracen.umapyoi.item.SupportCardItem` | `port.common.SupportCardItemMixin` | 已应用 |
| `net.tracen.umapyoi.item.UmaRaceTicketItem` | `port.common.UmaRaceTicketItemMixin` | 已应用 |
| `net.tracen.umapyoi.villager.VillagerTradeHandler` | `port.server.VillagerTradeHandlerMixin` | 已应用 |
| `net.tracen.umapyoi.villager.itemlisting.RaceTicketItemListing` | `port.server.RaceTicketItemListingMixin` | 已应用 |
| `net.tracen.umapyoi.villager.itemlisting.RandomItemOrderItemListing` | `port.server.RandomItemOrderItemListingMixin` | 已应用 |
| `net.tracen.umapyoi.villager.itemlisting.RandomPriceOrderItemListing` | `port.server.RandomPriceOrderItemListingMixin` | 已应用 |
| `net.tracen.umapyoi.villager.itemlisting.RandomPriceSellItemListing` | `port.server.RandomPriceSellItemListingMixin` | 已应用 |
| `net.tracen.umapyoi.villager.itemlisting.SkillBooksItemListing` | `port.server.SkillBooksItemListingMixin` | 已应用 |
| `net.unusual.block_factorys_bosses.mixins.client.CinematicEntitiesMixin` | `port.client.CinematicRendererMixin` | 在最终类上应用 |
| `net.yiran.sbtetra.core.mixins.slashblade.SlashBladeIngredientMixin` | `port.common.SbtRegistryMixin / port.server.SbtDedicatedIngredientMixin` | 独立服务端由 SbtDedicatedGuard 切换 |
| `org.confluence.lib.api.animation.third_person.PlayerGeoAnimatable` | `port.client.PlayerGeoAnimatableMixin` | 已应用 |
| `org.confluence.mod.client.event.ModClientSetups` | `port.client.ModClientSetupsMixin` | 已应用 |
| `org.confluence.mod.common.block.functional.SafeBlock$BEntity` | `port.common.GeckoBlockEntitiesMixin` | 已应用 |
| `org.confluence.mod.common.block.functional.crafting.AltarBlock$BEntity` | `port.common.GeckoBlockEntitiesMixin` | 已应用 |
| `org.confluence.mod.common.worldgen.structure.CrimsonCaveStructure` | `port.common.CrimsonCaveStructureMixin` | 已应用 |
| `org.confluence.mod.common.worldgen.structure.GraniteCaveStructure` | `port.common.GraniteCaveStructureMixin` | 已应用 |
| `org.confluence.mod.common.worldgen.structure.MarbleCaveStructure` | `port.common.MarbleCaveStructureMixin` | 已应用 |
| `org.confluence.mod.common.worldgen.structure.ShimmerLakeStructure` | `port.common.ShimmerLakeStructureMixin` | 已应用 |
| `org.confluence.terra_curio.mixin.tetra.ModularBowItemMixin` | — | 现版 TerraCurio 无该注入，移除旧补丁 |
| `org.confluence.terraentity.entity.npc.AbstractTerraNPC` | `port.server.TerraNpcMixin` | 现版无目标类，条件跳过 |
| `org.cyclops.cyclopscore.infobook.InfoBookParser` | `port.common.InfoBookParserMixin` | 已应用 |
| `org.violetmoon.quark.content.world.block.MonsterBoxBlock` | `port.common.MonsterBoxBlockMixin` | 已应用 |
| `se.mickelus.tetra.blocks.multischematic.MultiblockSchematicBlock` | `port.server.MultiblockSchematicBlockMixin` | 由 Mixin 插件处理 |
| `se.mickelus.tetra.items.modular.IModularItem` | `port.common.IModularItemMixin` | 已应用 |
| `se.mickelus.tetra.items.modular.impl.shield.ModularShieldItem$1` | `port.client.ModularShieldItem1Mixin` | 已应用 |
| `xaero.common.minimap.write.MinimapWriter` | `port.client.MinimapWriterMixin` | 由 Mixin 插件处理 |
