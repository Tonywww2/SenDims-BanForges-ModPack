package com.tonywww.sdbftutorials.mixin;

import com.tonywww.sdbftutorials.Lessons;
import net.minecraft.core.BlockPos;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Mixin(targets = "com.buuz135.findme.network.PositionResponseMessage", remap = false)
abstract class ContainerMarker {
    @Inject(method = "addParticle", at = @At("RETURN"))
    private void sdbf$found(BlockPos pos, CallbackInfo info) {
        Lessons.foundContainer();
    }
}
