package com.tonywww.sdbftutorials;

import com.tonywww.slashblade_sendims.guide.*;
import net.minecraft.commands.Commands;
import net.minecraft.core.registries.Registries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.event.RegisterCommandsEvent;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.event.entity.player.PlayerEvent;
import net.minecraftforge.event.entity.player.PlayerInteractEvent;
import net.minecraftforge.event.level.BlockEvent;
import net.minecraftforge.eventbus.api.EventPriority;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.DistExecutor;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.network.*;
import net.minecraftforge.network.simple.SimpleChannel;
import net.minecraftforge.registries.ForgeRegistries;
import net.minecraftforge.common.capabilities.ForgeCapabilities;
import java.util.*;
import static com.tonywww.sdbftutorials.AutoRules.*;

/** No command text, player selector, step or completion status is accepted from the client. */
@Mod.EventBusSubscriber(modid = Tutorials.ID)
public final class AutoServer {
    static final int BASE = 0, CHANGE = 1, ACTION = 2, STATUS = 3, CARD = 4, ACTIVE = 5, WAITING = 6,
        REJECT = 7, VISITED = 8, DONE = 9, LANDMARK = 10;
    static final int OFFER = 0, USE = 1, EXPAND = 2, LATER = 3;
    static final int AUTO = 0, TIPS = 1, MANUAL = 2;
    static final String PREFIX = "sdbf_tutorials.auto.";
    static final String[] MODES = {"auto", "tips", "manual"};
    private static SimpleChannel network;
    record Frame(int kind, int n, Set<Integer> values) {}
    record Request(int kind, int n) {}
    static void register(SimpleChannel channel) {
        network = channel;
        channel.registerMessage(1, Frame.class, (m,b) -> {
            b.writeVarInt(m.kind); b.writeVarInt(m.n);
            b.writeVarIntArray(m.values.stream().mapToInt(Integer::intValue).toArray());
        }, b -> {
            int kind = b.readVarInt(), n = b.readVarInt();
            Set<Integer> values = new HashSet<>();
            for (int v : b.readVarIntArray(512)) values.add(v);
            return new Frame(kind,n,values);
        }, (m,c) -> {
            c.get().enqueueWork(() -> DistExecutor.unsafeRunWhenOn(Dist.CLIENT, () -> () -> AutoClient.receive(m)));
            c.get().setPacketHandled(true);
        }, Optional.of(NetworkDirection.PLAY_TO_CLIENT));
        channel.registerMessage(2, Request.class, (m,b) -> { b.writeVarInt(m.kind); b.writeVarInt(m.n); },
            b -> new Request(b.readVarInt(), b.readVarInt()), (m,c) -> {
                ServerPlayer player = c.get().getSender();
                if (player != null) c.get().enqueueWork(() -> request(player, m));
                c.get().setPacketHandled(true);
            }, Optional.of(NetworkDirection.PLAY_TO_SERVER));
    }
    static void send(int kind, int n) { network.sendToServer(new Request(kind, n)); }
    private static void push(ServerPlayer p, int kind, int n, Set<Integer> values) {
        network.send(PacketDistributor.PLAYER.with(() -> p), new Frame(kind, n, values));
    }
    private static void push(ServerPlayer p, int kind, int n) { push(p, kind, n, Set.of()); }
    private static final class Session {
        Set<Integer> ready = Set.of();
        int changed = -1, lastScan = -100, lastRequest = -10, lastAction = -1, lastIndex = -1;
        int mode, offered = -1, until;
        boolean launching;
        long chunk = Long.MIN_VALUE;
        ResourceLocation dimension;
    }
    private static final Map<UUID, Session> PLAYERS = new HashMap<>();
    private static Session get(ServerPlayer p) { return PLAYERS.get(p.getUUID()); }
    private static CompoundTag child(CompoundTag tag, String key) {
        if (!tag.contains(key, 10)) tag.put(key, new CompoundTag());
        return tag.getCompound(key);
    }
    private static CompoundTag data(ServerPlayer p) {
        return child(child(p.getPersistentData(), Player.PERSISTED_NBT_TAG), "sdbf_auto");
    }
    private static Set<Integer> keys(CompoundTag tag) {
        Set<Integer> ids = new HashSet<>();
        for (String k : tag.getAllKeys()) if (BY_ID.containsKey(k)) ids.add(BY_ID.get(k));
        return ids;
    }
    private static void status(ServerPlayer p, Session s) {
        var d = data(p);
        s.mode = d.getInt("mode");
        var seen = keys(d.getCompound("hint"));
        Set<Integer> done = new HashSet<>();
        for (Entry e : ALL) if (!e.ponder() && GuideProgress.finished(p, e.id())) done.add(e.index());
        push(p, STATUS, s.mode, seen);
        push(p, DONE, -1, done);
        push(p, WAITING, -1, keys(d.getCompound("later")));
        push(p, VISITED, -1, keys(d.getCompound("visited")));
        push(p, ACTIVE, BY_ID.getOrDefault(d.getString("auto"), -1));
    }
    private static void init(ServerPlayer p) {
        Session s = new Session();
        PLAYERS.put(p.getUUID(), s);
        status(p, s);
        s.ready = scan(p);
        s.changed = p.getInventory().getTimesChanged();
        s.lastScan = p.tickCount;
        push(p, BASE, 0, s.ready);
    }
    @SubscribeEvent(priority = EventPriority.LOWEST)
    public static void login(PlayerEvent.PlayerLoggedInEvent e) {
        if (e.getEntity() instanceof ServerPlayer p) init(p);
    }
    @SubscribeEvent
    public static void respawn(PlayerEvent.PlayerRespawnEvent e) {
        if (e.getEntity() instanceof ServerPlayer p) init(p);
    }
    @SubscribeEvent
    public static void dimension(PlayerEvent.PlayerChangedDimensionEvent e) {
        if (e.getEntity() instanceof ServerPlayer p && e.getTo().location().toString().equals("sdbf:deep_realm_level_1"))
            action(p,85);
    }
    @SubscribeEvent
    public static void logout(PlayerEvent.PlayerLoggedOutEvent e) {
        if (e.getEntity() instanceof ServerPlayer p) PLAYERS.remove(p.getUUID());
    }
    private static boolean eligible(ServerPlayer p, Session s) {
        return s != null && s.mode != MANUAL && p.isAlive() && !p.isSpectator() && !p.isCreative();
    }
    @SubscribeEvent
    public static void tick(TickEvent.PlayerTickEvent e) {
        if (e.phase != TickEvent.Phase.END || !(e.player instanceof ServerPlayer p)) return;
        Session s = get(p);
        if (s == null || !p.isAlive() || !p.containerMenu.getCarried().isEmpty()) return;
        if (eligible(p,s) && p.tickCount % 20 == 0) location(p,s);
        int changed = p.getInventory().getTimesChanged(), age = p.tickCount - s.lastScan;
        // Also sample in-place NBT/capability changes and equipped Curios.
        if (age >= 0 && age < (changed == s.changed ? 20 : 4)) return;
        s.lastScan = p.tickCount;
        s.changed = changed;
        Set<Integer> ready = scan(p);
        if (!ready.equals(s.ready)) {
            s.ready = ready;
            push(p, eligible(p,s) ? CHANGE : BASE, 0, ready);
        }
    }
    private static boolean progress(ServerPlayer p, String path) {
        var adv = p.server.getAdvancements().getAdvancement(new ResourceLocation("twilightforest","progress_"+path));
        return adv != null && p.getAdvancements().getOrStartProgress(adv).isDone();
    }
    // Only read the structure references already present in the player's current chunk.
    private static void location(ServerPlayer p, Session s) {
        var dim = p.level().dimension().location();
        long chunk = p.chunkPosition().toLong();
        if (s.chunk == chunk && dim.equals(s.dimension)) return;
        s.chunk = chunk; s.dimension = dim;
        if (!dim.toString().equals("twilightforest:twilight_forest") && !dim.toString().equals("sdbf:deep_realm_level_1")) return;
        var structures = p.level().registryAccess().registryOrThrow(Registries.STRUCTURE);
        for (var structure : p.level().getChunkAt(p.blockPosition()).getAllReferences().keySet()) {
            int n = switch (String.valueOf(structures.getKey(structure))) {
                case "sdbf:deep_realm_1/dungeon" -> 94;
                case "twilightforest:naga_courtyard" -> progress(p,"hydra") && !progress(p,"naga") ? 96 : -1;
                case "twilightforest:lich_tower" -> progress(p,"ur_ghast") && !progress(p,"lich") ? 97 : -1;
                case "twilightforest:labyrinth" -> s.ready.contains(MAZE) && !progress(p,"labyrinth") ? 99 : -1;
                case "twilightforest:final_castle" -> 103;
                default -> -1;
            };
            if (n >= 0 && !GuideProgress.finished(p,ALL[n].id())) push(p,LANDMARK,n);
        }
    }
    private static boolean hasGas(PlayerInteractEvent.RightClickBlock event) {
        var machine = event.getLevel().getBlockEntity(event.getPos());
        if (machine == null) return false;
        return machine.getCapability(ForgeCapabilities.FLUID_HANDLER).map(tanks -> {
            for (int i=0; i<tanks.getTanks(); i++)
                if ("pneumaticcraft:lpg".equals(String.valueOf(ForgeRegistries.FLUIDS.getKey(tanks.getFluidInTank(i).getFluid()))))
                    return true;
            return false;
        }).orElse(false);
    }
    static void action(ServerPlayer p, int i) {
        Session s = get(p);
        if (!valid(i) || !eligible(p,s) || s.lastIndex == i && p.tickCount - s.lastAction < 10) return;
        s.lastIndex = i;
        s.lastAction = p.tickCount;
        push(p, ACTION, i);
    }
    @SubscribeEvent(priority = EventPriority.LOWEST)
    public static void placed(BlockEvent.EntityPlaceEvent e) {
        if (e.getEntity() instanceof ServerPlayer p && !e.getLevel().isClientSide())
            action(p, item(new ItemStack(e.getPlacedBlock().getBlock())));
    }
    @SubscribeEvent(priority = EventPriority.LOWEST)
    public static void block(PlayerInteractEvent.RightClickBlock e) {
        if (!(e.getEntity() instanceof ServerPlayer p)) return;
        var block = e.getLevel().getBlockState(e.getPos()).getBlock();
        String name = String.valueOf(ForgeRegistries.BLOCKS.getKey(block));
        int n = switch (name) {
            case "pneumaticcraft:thermopneumatic_processing_plant", "pneumaticcraft:fluid_mixer" ->
                get(p) != null && (get(p).ready.contains(LPG) || hasGas(e)) ? 158 : -1;
            case "sgjourney:milky_way_stargate", "sgjourney:milky_way_dhd" -> 137;
            case "integratedterminals:part_terminal_storage" -> 23;
            case "minecraft:crying_obsidian" -> 2;
            case "confluence:demon_altar", "confluence:crimson_altar", "confluence:shadow_orb", "confluence:crimson_heart" -> 88;
            default -> item(new ItemStack(block));
        };
        action(p, n);
    }
    @SubscribeEvent(priority = EventPriority.LOWEST)
    public static void use(PlayerInteractEvent.RightClickItem e) {
        if (e.getEntity() instanceof ServerPlayer p) action(p, item(e.getItemStack()));
    }

    private static void request(ServerPlayer p, Request m) {
        Session s = get(p);
        if (s == null || !valid(m.n)) return;
        Entry e = ALL[m.n];
        if (m.kind == LATER) {
            if (!e.ponder() && e.id().equals(GuideProgress.running(p))) pause(p,e);
            return;
        }
        if (s.lastRequest == p.tickCount) { push(p, REJECT, m.n); return; }
        s.lastRequest = p.tickCount;
        if (!offer(p,s,m,e)) push(p, REJECT, m.n);
    }
    private static boolean offer(ServerPlayer p, Session s, Request m, Entry e) {
        if (!eligible(p,s) || e.attached() || GuideProgress.running(p) != null
            || !e.ponder() && GuideProgress.finished(p,e.id())) return false;
        if (m.n == 96 && progress(p,"naga") || m.n == 97 && progress(p,"lich")) return false;
        var d = data(p);
        if (m.kind == EXPAND) {
            if (s.offered != m.n || p.tickCount > s.until || e.ponder()) return false;
            s.offered = -1;
            return GuideApi.trigger(p, e.target());
        }
        if (m.kind != USE && m.kind != OFFER) return false;
        if (m.kind != USE && d.getCompound("later").contains(e.target())) return false;
        if (e.ponder() || s.mode == TIPS) {
            var hints = child(d, "hint");
            if (hints.contains(e.target())) return false;
            hints.putBoolean(e.target(),true);
            s.offered = m.n;
            s.until = p.tickCount + 1200;
            push(p,CARD,m.n);
        } else {
            s.launching = true;
            try {
                if (!GuideApi.trigger(p, e.target())) return false;
            } finally { s.launching = false; }
        }
        child(d,"visited").putBoolean(e.target(),true);
        return true;
    }
    private static void pause(ServerPlayer p, Entry e) {
        child(data(p),"later").putInt(e.target(), GuideProgress.step(p,e.id()));
        data(p).remove("auto");
        GuideServer.stop(p);
        push(p,WAITING,e.index());
        p.displayClientMessage(Component.translatable(PREFIX+"saved"),true);
    }

    /** Called from the common send hook, including FTB open and reconnect. */
    public static GuideNetwork.Start resume(ServerPlayer p, GuideNetwork.Start start) {
        int n = index(start.id());
        if (!valid(n) || start.replay()) return start;
        String key = start.id().toString();
        var d = data(p);
        Session s = get(p);
        if (s != null && s.launching) d.putString("auto", key);
        else if (start.manual() || !key.equals(d.getString("auto"))) d.remove("auto");
        if (s != null) push(p,ACTIVE,key.equals(d.getString("auto")) ? n : -1);
        var paused = d.getCompound("later");
        if (!paused.contains(key)) return start;
        int step = Math.max(0, paused.getInt(key));
        paused.remove(key);
        var definition = GuideData.get(start.id());
        step = definition == null ? 0 : Math.min(step, Math.max(0, definition.steps() - 1));
        GuideProgress.set(p, start.id(), GuideProgress.RUNNING, step);
        return new GuideNetwork.Start(start.id(),start.json(),step,start.manual(),false);
    }
    public static void progress(ServerPlayer p, ResourceLocation id, boolean replay) {
        if (replay || !valid(index(id)) || !GuideProgress.finished(p,id)) return;
        if (id.toString().equals(data(p).getString("auto"))) data(p).remove("auto");
        push(p,DONE,index(id));
    }
    public static void manual(ServerPlayer p, ResourceLocation target) {
        var entry = GuideData.get(target);
        var current = GuideProgress.running(p);
        if (entry != null && entry.playerOpen() && valid(index(current)) && !target.equals(current)
                && current.toString().equals(data(p).getString("auto"))) pause(p,ALL[index(current)]);
    }
    public static void reset(ServerPlayer p, ResourceLocation id) {
        var d = data(p);
        for (String k : List.of("later","hint","visited")) {
            if (id == null) d.remove(k);
            else d.getCompound(k).remove(id.toString());
        }
        if (id == null || id.toString().equals(d.getString("auto"))) d.remove("auto");
        if (get(p) != null) status(p,get(p));
    }
    @SubscribeEvent
    public static void commands(RegisterCommandsEvent e) {
        var root = Commands.literal("sdbftutorial").requires(c -> c.getEntity() instanceof ServerPlayer);
        var mode = Commands.literal("mode");
        for (int i=0; i<MODES.length; i++) {
            final int value = i;
            mode.then(Commands.literal(MODES[i]).executes(c -> {
                ServerPlayer p = c.getSource().getPlayerOrException();
                Session s = get(p);
                if (s == null) return 0;
                int current = index(GuideProgress.running(p));
                if (value != AUTO && valid(current) && ALL[current].target().equals(data(p).getString("auto")))
                    pause(p,ALL[current]);
                data(p).putInt("mode",value);
                status(p,s);
                push(p,BASE,0,s.ready);
                p.sendSystemMessage(Component.translatable(PREFIX+"mode",Component.translatable(PREFIX+MODES[value])));
                return 1;
            }));
        }
        e.getDispatcher().register(root.then(mode).then(Commands.literal("later").executes(c -> {
            ServerPlayer p = c.getSource().getPlayerOrException();
            int n = index(GuideProgress.running(p));
            if (!valid(n)) return 0;
            pause(p,ALL[n]);
            return 1;
        })));
    }
}
