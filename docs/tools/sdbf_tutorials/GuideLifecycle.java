package com.tonywww.sdbftutorials.mixin;

import com.tonywww.sdbftutorials.AutoServer;
import com.mojang.brigadier.context.CommandContext;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.arguments.ResourceLocationArgument;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;
import com.tonywww.slashblade_sendims.guide.GuideServer;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.*;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Mixin(value = GuideServer.class, remap = false)
public abstract class GuideLifecycle {
    @Inject(method = "cmdOpen", at = @At("HEAD"))
    private static void sdbf$manual(CommandContext<CommandSourceStack> ctx, CallbackInfoReturnable<Integer> cir) {
        if (ctx.getSource().getEntity() instanceof ServerPlayer p)
            AutoServer.manual(p,ResourceLocationArgument.getId(ctx,"guide"));
    }
    @Inject(method = "onRequest", at = @At("HEAD"), cancellable = true)
    private static void sdbf$singleEntry(ServerPlayer p, ResourceLocation id, CallbackInfo ci) {
        // The same workbench/has_item predicate now goes through the shared client scheduler.
        if ("slashblade_sendims:tetra_blade".equals(id.toString())) ci.cancel();
    }
    @Inject(method = "reset", at = @At("RETURN"))
    private static void sdbf$reset(ServerPlayer p, ResourceLocation id, CallbackInfo ci) {
        AutoServer.reset(p,id);
    }
    @Inject(method = "onProgress", at = @At("RETURN"))
    private static void sdbf$changed(ServerPlayer p, ResourceLocation id, int step, int status, boolean replay, CallbackInfo ci) {
        if (status == 2 || status == 3) AutoServer.progress(p,id,replay);
    }
}
