package com.tonywww.sdbftutorials.mixin;

import com.tonywww.sdbftutorials.AutoClient;
import com.tonywww.slashblade_sendims.client.guide.GuideOverlay;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.*;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Mixin(value = GuideOverlay.class, remap = false)
public abstract class HideGuide {
    @Inject(method="draw", at=@At("HEAD"), cancellable=true)
    private static void sdbf$hide(CallbackInfo ci) {
        if (AutoClient.frozen()) ci.cancel();
    }
}
