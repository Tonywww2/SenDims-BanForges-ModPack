package com.tonywww.sdbftutorials.mixin;

import com.tonywww.sdbftutorials.AutoClient;
import com.tonywww.slashblade_sendims.client.guide.GuideRuntime;
import net.minecraft.Util;
import net.minecraft.resources.ResourceLocation;
import net.minecraftforge.event.TickEvent;
import org.spongepowered.asm.mixin.*;
import org.spongepowered.asm.mixin.injection.*;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Mixin(value = GuideRuntime.class, remap = false)
public abstract class GuidePause {
    @Shadow private static long stepStart;
    @Unique private static long sdbf$paused;
    @Inject(method={"screenKey","key","mouse","screenMouse"}, at=@At("HEAD"), cancellable=true)
    private static void sdbf$ignoreDuringPause(CallbackInfo ci) {
        if (GuideRuntime.active() && AutoClient.frozen()) ci.cancel();
    }
    @Inject(method="onStart", at=@At("RETURN"))
    private static void sdbf$begin(ResourceLocation id, String json, int step, boolean manual, boolean replay, CallbackInfo ci) {
        sdbf$paused = 0;
        AutoClient.started(id,manual,replay);
    }
    @Inject(method="tick", at=@At("HEAD"), cancellable=true)
    private static void sdbf$freeze(TickEvent.ClientTickEvent event, CallbackInfo ci) {
        if (!GuideRuntime.active() || event.phase != TickEvent.Phase.END) return;
        if (AutoClient.frozen()) {
            if (sdbf$paused == 0) sdbf$paused = Util.getMillis();
            ci.cancel();
        } else if (sdbf$paused != 0) {
            stepStart += Util.getMillis() - sdbf$paused;
            sdbf$paused = 0;
        }
    }
}
