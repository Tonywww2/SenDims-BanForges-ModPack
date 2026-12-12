package com.tonywww.sdbftutorials;

import com.tonywww.sdbftutorials.mixin.StepAccess;
import com.tonywww.slashblade_sendims.client.guide.GuideRuntime;
import net.createmod.catnip.gui.ScreenOpener;
import net.createmod.ponder.foundation.ui.AbstractPonderScreen;
import net.createmod.ponder.foundation.ui.PonderUI;
import net.minecraft.client.Minecraft;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.EditBox;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.client.event.*;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.*;
import net.minecraftforge.fml.common.Mod;
import org.lwjgl.glfw.GLFW;
import java.util.*;
import static com.tonywww.sdbftutorials.AutoRules.*;
import static com.tonywww.sdbftutorials.AutoServer.*;

@Mod.EventBusSubscriber(modid = Tutorials.ID, value = Dist.CLIENT)
public final class AutoClient {
    private static final KeyMapping OPEN = new KeyMapping(PREFIX+"open", GLFW.GLFW_KEY_HOME, PREFIX+"category");
    private static final KeyMapping PAUSE = new KeyMapping(PREFIX+"later", GLFW.GLFW_KEY_END, PREFIX+"category");
    @Mod.EventBusSubscriber(modid = Tutorials.ID, value = Dist.CLIENT, bus = Mod.EventBusSubscriber.Bus.MOD)
    public static final class Keys {
        @SubscribeEvent public static void keys(RegisterKeyMappingsEvent e) { e.register(OPEN); e.register(PAUSE); }
    }
    static final Set<Integer> ready = new HashSet<>(), done = new HashSet<>(), visited = new HashSet<>();
    private static final Set<Integer> hints = new HashSet<>(), waiting = new HashSet<>();
    private static final Map<Integer, Candidate> pending = new HashMap<>();
    private static Set<Integer> context = Set.of();
    private record Candidate(int n, int priority, int at) {}
    private static int time, next, unsafe, requested = -1, deadline, card = -1, life, active = -1,
        automatic = -1, version, idle, mode = MANUAL, held = -1, selected = -1;
    private static boolean replay, initialized;
    private static Screen lastScreen;
    private static final Minecraft MC = Minecraft.getInstance();
    private static void replace(Set<Integer> target, Set<Integer> values) {
        target.clear(); target.addAll(values);
    }
    static void receive(Frame m) {
        int n = m.n();
        switch (m.kind()) {
            case STATUS -> {
                mode = n; replace(hints,m.values());
                pending.clear(); card = requested = -1;
            }
            case ACTIVE -> automatic = n;
            case BASE -> {
                replace(ready,m.values());
                selected = held = -1; initialized = true;
                context = Set.of(); AutoContext.reset();
            }
            case CHANGE -> {
                for (int i : m.values()) if (!ready.contains(i) && valid(i)
                    && i != 3 && i != 19 && i != 70 && i != 134) {
                    int weight = switch (i) {
                        case 6 -> 5;
                        case 35,36,58 -> 1;
                        case 119 -> ready.contains(118) && !waiting.contains(119) ? 7 : 2;
                        case 60,62,63,64,65,67,128 -> 3;
                        default -> 2;
                    };
                    offer(i,weight);
                }
                replace(ready,m.values());
            }
            case ACTION -> offer(n,8);
            case LANDMARK -> { if (!waiting.contains(n)) offer(n,7); }
            case CARD -> {
                hints.add(n); visited.add(n);
                card = n; life = 160; requested = -1; next = time + 900;
                pending.clear();
            }
            case REJECT -> { if (requested == n) requested = -1; }
            case WAITING -> {
                if (n < 0) replace(waiting,m.values());
                else { waiting.add(n); pending.clear(); next = time + 900; }
            }
            case DONE -> {
                if (n < 0) replace(done,m.values());
                else { done.add(n); waiting.remove(n); pending.clear(); }
            }
            case VISITED -> replace(visited,m.values());
        }
    }
    @SubscribeEvent
    public static void logout(ClientPlayerNetworkEvent.LoggingOut e) {
        ready.clear(); visited.clear(); done.clear(); hints.clear(); waiting.clear(); pending.clear();
        time = next = unsafe = idle = 0;
        automatic = active = requested = card = selected = held = -1;
        context = Set.of(); initialized = false; mode = MANUAL; lastScreen = null;
        AutoContext.reset();
    }
    public static void started(ResourceLocation id, boolean manual, boolean playing) {
        active = index(id);
        replay = playing;
        if (manual || playing) automatic = -1;
        if (valid(active)) {
            waiting.remove(active);
            if (!playing) visited.add(active);
        }
        idle = time; version = StepAccess.generation();
        card = requested = -1; pending.clear();
        next = time + 900;
    }
    private static boolean suppressed(int n) {
        return !valid(n) || ALL[n].attached() || done.contains(n)
            || (ALL[n].ponder() || mode == TIPS) && hints.contains(n);
    }
    // 1–5 inventory, 6 deliberate selection, 7 observed activity, 8 use/place, 9 matching screen.
    static void offer(int n, int priority) {
        if (mode == MANUAL || suppressed(n) || waiting.contains(n) && priority < 6) return;
        if (GuideRuntime.active() || card >= 0 || requested >= 0) {
            if (n == active && priority >= 6) idle = time;
            return;
        }
        if (time < next && priority < 6) return;
        Candidate prev = pending.get(n);
        if (prev == null || prev.priority < priority) pending.put(n,new Candidate(n,priority,time));
    }
    static boolean seen(int n) { return done.contains(n) || visited.contains(n); }
    private static boolean validHere(int n, LocalPlayer p) {
        String dim = p.level().dimension().location().toString();
        return switch(n) {
            case 2 -> AutoContext.returnRealm(dim);
            case 4 -> !ready.contains(BUILT) && !seen(5);
            case 6 -> dim.equals("minecraft:overworld") && !seen(85) && !seen(30) && !ready.contains(30);
            case 22 -> dim.equals("minecraft:overworld") && !visited.contains(85);
            case 85 -> dim.equals("sdbf:deep_realm_level_1");
            case 97,100 -> dim.equals("twilightforest:twilight_forest");
            case 134 -> dim.equals("ad_astra:moon");
            case 118 -> !ready.contains(119);
            default -> true;
        };
    }
    private static void choose(LocalPlayer p) {
        if (requested >= 0 && time >= deadline) requested = -1;
        if (pending.isEmpty() || requested >= 0 || card >= 0 || GuideRuntime.active()) return;
        Candidate best = null;
        int score = -1;
        var it = pending.values().iterator();
        while (it.hasNext()) {
            Candidate c = it.next();
            int n = c.n;
            if (suppressed(n) || !validHere(n,p) || c.priority < 6 && !ready.contains(n)
                || c.priority == 6 && n != held || c.priority == 9 && !context.contains(n)
                || time - c.at > 1200 && c.priority < 8) { it.remove(); continue; }
            if (MC.screen != null && !context.contains(n) && !(n == 158 && AutoContext.gasScreen(MC.screen))) continue;
            if (n == 85 && !p.onGround()) continue;
            int weight = c.priority;
            if (weight < 6 && n == held) weight = Math.max(weight,4);
            if (weight > score || weight == score && (best == null || c.at > best.at || c.at == best.at && n < best.n)) {
                best = c; score = weight;
            }
        }
        if (best == null || time - best.at < (best.priority == 9 ? 5 : 10)) return;
        pending.clear();
        requested = best.n; deadline = time + 100;
        send(best.priority >= 6 ? USE : OFFER,best.n);
    }
    static boolean unsafe() {
        var p = MC.player;
        return p == null || !p.isAlive() || p.isSleeping() || p.isFallFlying() || p.fallDistance > 2.5
            || p.hurtTime > 0 || time < unsafe || MC.screen instanceof net.minecraft.client.gui.screens.ChatScreen;
    }
    public static boolean frozen() {
        return MC.screen instanceof AbstractPonderScreen || automatic >= 0 && automatic == active && unsafe();
    }
    @SubscribeEvent
    public static void attack(net.minecraftforge.event.entity.player.AttackEntityEvent e) {
        if (e.getEntity() == MC.player) unsafe = time + 100;
    }
    @SubscribeEvent
    public static void tick(TickEvent.ClientTickEvent e) {
        if (e.phase != TickEvent.Phase.END || MC.player == null || MC.level == null || MC.isPaused()) return;
        time++;
        LocalPlayer p = MC.player;
        if (!GuideRuntime.active()) active = -1;
        if (p.hurtTime > 0) unsafe = time + 100;
        if (frozen()) { idle++; return; }
        if (card >= 0 && !unsafe() && --life <= 0) card = -1;
        if (!initialized || p.isCreative() || p.isSpectator() || mode == MANUAL) {
            pending.clear(); return;
        }
        boolean changed = lastScreen != MC.screen;
        if (changed || time % 5 == 0) {
            Set<Integer> now = AutoContext.current(p,MC.screen,lastScreen);
            for (int i : now) if (!context.contains(i) || changed && MC.screen != null)
                offer(i, MC.screen == null ? 7 : 9);
            context = now;
            lastScreen = MC.screen;
        }
        if (MC.screen == null) {
            int slot = p.getInventory().selected;
            if (slot != selected || time % 10 == 0) {
                int current = item(p.getMainHandItem());
                if (selected >= 0 && selected != slot && current != held) offer(current,6);
                selected = slot; held = current;
            }
            AutoContext.practice(p);
        } else selected = -1;
        if (GuideRuntime.active()) {
            pending.clear();
            if (automatic == active && valid(active) && !replay) {
                int v = StepAccess.generation();
                if (version != v || context.contains(active) && MC.screen != null || held == active && p.isUsingItem()) idle = time;
                version = v;
                if (time - idle >= 400) { send(LATER,active); idle = time; }
            }
            return;
        }
        if (!unsafe() && p.containerMenu.getCarried().isEmpty() && MC.isWindowActive() && !AutoContext.typing()) choose(p);
    }

    private static int related() {
        if (!valid(active) || !GuideRuntime.active()) return -1;
        for (int n : ALL[active].related()) if (ALL[n].ponder()) return n;
        return -1;
    }
    public static String opener(String text) {
        if (active != 155 || automatic != active || replay || StepAccess.position() != 0 || MC.screen != null) return text;
        if ("打开 Ad Astra 的燃煤发电机。".equals(text)) return "把 Ad Astra 燃煤发电机放到机器旁，右键打开。备一块煤或木炭。";
        if ("Open the Ad Astra Coal Generator.".equals(text)) return "Place the Ad Astra Coal Generator next to your machine and open it. Bring coal or charcoal.";
        return text;
    }
    private static boolean key(int key, int scan) {
        if (MC.screen instanceof AbstractPonderScreen || MC.screen instanceof net.minecraft.client.gui.screens.ChatScreen
                || MC.screen != null && MC.screen.getFocused() instanceof EditBox || AutoContext.typing()) return false;
        if (PAUSE.matches(key,scan)) {
            if (card >= 0) { card = -1; return true; }
            if (valid(active) && !replay && GuideRuntime.active()) { send(LATER,active); return true; }
        }
        if (OPEN.matches(key,scan)) {
            int n = card >= 0 ? card : related();
            if (!valid(n)) return false;
            if (ALL[n].ponder()) {
                var ui = PonderUI.of(ALL[n].id());
                if (ui != null) ScreenOpener.open(ui);
            } else send(EXPAND,n);
            card = -1;
            return true;
        }
        return false;
    }
    @SubscribeEvent
    public static void key(InputEvent.Key e) {
        if (MC.screen == null && e.getAction() == GLFW.GLFW_PRESS) key(e.getKey(),e.getScanCode());
    }
    @SubscribeEvent(priority = EventPriority.HIGH)
    public static void screenKey(ScreenEvent.KeyPressed.Pre e) {
        if (key(e.getKeyCode(),e.getScanCode())) e.setCanceled(true);
    }
    @SubscribeEvent(priority = EventPriority.LOWEST)
    public static void hud(RenderGuiEvent.Post e) { if (MC.screen == null) draw(e.getGuiGraphics()); }
    @SubscribeEvent(priority = EventPriority.LOWEST)
    public static void screen(ScreenEvent.Render.Post e) { draw(e.getGuiGraphics()); }
    private static String action(KeyMapping k,String name) {
        return "[" + k.getTranslatedKeyMessage().getString() + "] " + Component.translatable(PREFIX+name).getString();
    }
    private static void draw(GuiGraphics g) {
        if (MC.options.hideGui || unsafe() || frozen()) return;
        boolean notification = card >= 0 && !GuideRuntime.active();
        if (!notification && (!GuideRuntime.active() || !valid(active))) return;
        int scene = related();
        boolean town = active == 29 && !done.contains(31) && StepAccess.position() == 0;
        String footer = notification ? action(OPEN,"expand") : scene >= 0 ? action(OPEN,"scene") : "";
        if (!replay || notification) footer += (footer.isEmpty() ? "" : "   ") + action(PAUSE,"pause");
        if (footer.isEmpty()) return;
        var font = MC.font;
        int width = Math.min(232,g.guiWidth()-20);
        String title = "", body = "";
        if (notification) {
            String[] copy = MC.getLanguageManager().getSelected().startsWith("zh") ? ALL[card].zh() : ALL[card].en();
            title = copy[0]; body = copy[1];
        } else if (town) body = Component.translatable(PREFIX+"town").getString();
        else width = Math.min(width, font.width(footer)+14);
        var lines = font.split(Component.literal(body),width-14);
        int h = 17 + (title.isEmpty() ? 0 : 13) + lines.size()*11;
        int left = g.guiWidth()-width-7;
        int top = notification ? 10 : g.guiHeight()-h-6;
        g.pose().pushPose();
        g.pose().translate(0,0,510);
        g.fill(left,top,left+width,top+h,0xe0101926);
        g.fill(left,top,left+2,top+h,0xff69daca);
        int y = top+4;
        if (!title.isEmpty()) {
            g.drawString(font,font.plainSubstrByWidth(title,width-14),left+7,y,0xfffde6a2,false);
            y += 13;
        }
        for (var line : lines) { g.drawString(font,line,left+7,y,0xfff3f6fb,false); y += 11; }
        g.drawString(font,font.plainSubstrByWidth(footer,width-14),left+7,y+1,0xff87e5dc,false);
        if (notification) g.fill(left,top+h-1,left+width*life/160,top+h,0xff69daca);
        g.pose().popPose();
    }
}
