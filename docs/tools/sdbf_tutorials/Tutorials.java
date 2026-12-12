package com.tonywww.sdbftutorials;

import com.tonywww.slashblade_sendims.api.leader.event.LeaderParriedEvent;
import com.tonywww.slashblade_sendims.guide.GuideProgress;
import mods.flammpfeil.slashblade.event.SlashBladeEvent;
import mods.flammpfeil.slashblade.slasharts.SlashArts;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.eventbus.api.EventPriority;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.DistExecutor;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.network.NetworkDirection;
import net.minecraftforge.network.NetworkRegistry;
import net.minecraftforge.network.PacketDistributor;
import net.minecraftforge.network.simple.SimpleChannel;
import java.util.Optional;

/** The server can report an observed action, never mark a lesson or quest complete. */
@Mod(Tutorials.ID)
@Mod.EventBusSubscriber(modid = Tutorials.ID)
public final class Tutorials {
    public static final String ID = "sdbf_tutorials";
    private static final SimpleChannel CHANNEL = NetworkRegistry.newSimpleChannel(
        new ResourceLocation(ID, "feedback"), () -> "2", "2"::equals, "2"::equals);
    private record Feedback(boolean parry) {}

    public Tutorials() {
        CHANNEL.registerMessage(0, Feedback.class, (msg, buf) -> buf.writeBoolean(msg.parry()),
            buf -> new Feedback(buf.readBoolean()), (msg, ctx) -> {
                ctx.get().enqueueWork(() -> DistExecutor.unsafeRunWhenOn(Dist.CLIENT,
                    () -> () -> Lessons.feedback(msg.parry())));
                ctx.get().setPacketHandled(true);
            }, Optional.of(NetworkDirection.PLAY_TO_CLIENT));
        AutoServer.register(CHANNEL);
    }

    private static void signal(ServerPlayer p, boolean parry) {
        AutoServer.action(p, parry ? 38 : 44);
        ResourceLocation id = GuideProgress.running(p);
        if (id != null && id.getNamespace().equals("sdbf")
            && id.getPath().equals(parry ? "blade_parry" : "blade_arts")) {
            CHANNEL.send(PacketDistributor.PLAYER.with(() -> p), new Feedback(parry));
        }
    }

    @SubscribeEvent
    public static void parried(LeaderParriedEvent event) {
        if (event.getActor() instanceof ServerPlayer p) signal(p, true);
    }

    @SubscribeEvent(priority = EventPriority.LOWEST)
    public static void art(SlashBladeEvent.PerformSlashArtEvent event) {
        if (event.getEntityLiving() instanceof ServerPlayer p && event.getType() != SlashArts.ArtsType.Fail
            && event.getComboState() != null && !"none".equals(event.getComboState().getPath())) signal(p, false);
    }
}
