package com.tonywww.sdbftutorials.mixin;

import com.tonywww.sdbftutorials.AutoServer;
import com.tonywww.slashblade_sendims.guide.GuideNetwork;
import net.minecraft.server.level.ServerPlayer;
import net.minecraftforge.network.PacketDistributor;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.*;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Mixin(value = GuideNetwork.class, remap = false)
public abstract class GuideStart {
    @Inject(method = "send", at = @At("HEAD"), cancellable = true)
    private static void sdbf$resume(ServerPlayer p, Object packet, CallbackInfo ci) {
        if (!(packet instanceof GuideNetwork.Start start)) return;
        var restored = AutoServer.resume(p, start);
        if (restored != start) {
            GuideNetwork.CHANNEL.send(PacketDistributor.PLAYER.with(() -> p), restored);
            ci.cancel();
        }
    }
}
