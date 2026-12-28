# VulkanModForge 0.8.5-alpha leaves SlashBlade and Botania calling disabled renderer extensions

Minecraft 1.20.1, Forge 47.4.28, Java 21.0.5, Windows, SDBF. Both single-player sessions logged `state=resolved client=true vulkanBackend=true`. The two failures below ended separate sessions. The common problem is that a mod ID or class remains present after VulkanMod disables the mixin that implements an interface on a vanilla object.

### A. SlashBlade first-person crash

With Slash Blade: Resharped 1.9.68 and Accelerated Rendering 1.0.17-1.20.1-alpha installed, put a blade on the hotbar, then hold it in first person with blade models enabled. The HUD catches the first error. Rendering the held blade crashes the client.

```text
ClassCastException  BufferBuilder -> IAcceleratedVertexConsumer
VertexConsumerExtension.getAccelerated:9
GroupObject.handler$…$renderFaces
…
LayerMainBlade.renderMainBlade:154
BladeFirstPersonRender.render:118
SlashBladeTEISR.renderBlade:93
```

VulkanMod cancels AR's `VertexConsumerMixin` and `BufferBuilderMixin`. The log confirms that `slashblade.ar.mixins.json` still applies `mods.flammpfeil.slashblade.mixin.client.compat.ar.AcceleratedGroupObject`. Its plugin checks only whether AR is installed. In `renderFaces`, the call to `getAccelerated` at bytecode offset 1 precedes the `isEnabled` check at offset 6. Disabling AR's availability flag alone cannot protect this call. Please gate this integration when the extension is unavailable and allow the regular OBJ renderer to run.

### B. Botania spark crash

With Botania 1.20.1-457-FORGE and Emberbium 0.3.32-beta.127, render a Mana Spark (`botania:spark`).

```text
ClassCastException  SpriteContents -> SpriteContentsExtended
SpriteUtil.markSpriteActive:15
RubidiumHelper.markSpriteActive:11
ForgeClientXplatImpl.markSpriteActive:89
BaseSparkRenderer.render:56
```

The managed `mixin.features.textures=false` setting disables `features.textures.animations.tracking.SpriteContentsMixin`. Emberbium still advertises the `rubidium` compatibility ID. Botania therefore tries to mark the sprite active. Please bypass Sodium sprite tracking when the tracking extension is unavailable. A Corporea Spark and a visible Flügel Tiara wing variant use the same path.

### C. Additional observed error

Yes Steve Model 2.6.5 logged `Failed to setup oculus compat` in both sessions and continued running. With Emberlens 1.8.14 installed, VulkanMod cancels Iris's `MixinVertexFormatElement`. Initializing `IrisVertexFormats` then fails at line 23 with `Multiple vertex elements of the same type other than UVs are not supported`.

### Other regression tests suggested by bytecode inspection

These paths have not been reproduced in-game.

- GuideME 20.1.15 calls the same SpriteUtil method through a method handle. AE2 15.4.12's `example-setups/throw-in-water-automation.md` imports a scene containing water. Test its fluid preview.
- CC:Tweaked 1.116.2 selects its Iris provider by the `oculus` ID. Refresh a monitor with the default BEST/VBO renderer. `IrisTextVertexSinkImpl` reads `IrisVertexFormats.GLYPH` after the failed class initialization in C.
- WATUT 1.2.3 calls `areShadersEnabled` reflectively on the result of `Iris.getIrisConfig()`. VulkanMod cancels the initialization that sets that field. Test a nearby player's dynamic GUI preview with two clients.

Please preserve the normal integrations on the OpenGL backend. See [evidence.txt](evidence.txt) for both stack traces and the exact mixin decisions.
