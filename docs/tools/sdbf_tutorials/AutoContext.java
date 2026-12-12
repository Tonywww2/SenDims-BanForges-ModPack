package com.tonywww.sdbftutorials;

import com.tonywww.slashblade_sendims.api.leader.LeaderApi;
import com.tonywww.slashblade_sendims.client.guide.JeiGuideAdapter;
import dev.ftb.mods.ftblibrary.ui.ScreenWrapper;
import dev.ftb.mods.ftbquests.client.gui.quests.QuestScreen;
import mezz.jei.api.runtime.IJeiRuntime;
import mods.flammpfeil.slashblade.capability.slashblade.ISlashBladeState;
import mods.flammpfeil.slashblade.item.ItemSlashBlade;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.gui.screens.inventory.*;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.core.BlockPos;
import net.minecraft.tags.BlockTags;
import net.minecraft.tags.FluidTags;
import net.minecraft.world.entity.*;
import net.minecraft.world.entity.npc.Villager;
import net.minecraft.world.inventory.*;
import net.minecraft.world.item.*;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.phys.*;
import net.minecraftforge.registries.ForgeRegistries;
import se.mickelus.tetra.blocks.workbench.gui.WorkbenchScreen;
import se.mickelus.tetra.module.schematic.UpgradeSchematic;
import java.lang.reflect.Field;
import java.util.*;
import static com.tonywww.sdbftutorials.AutoRules.*;
import static com.tonywww.sdbftutorials.AutoClient.*;

/** Screen, crosshair and action edges; never searches a loaded chunk or a storage network. */
final class AutoContext {
    private static final Minecraft MC = Minecraft.getInstance();
    private static long lastMove;
    private static boolean sample, town, merchant, special, charging;
    private static int previousArmor;
    private static net.minecraft.client.KeyMapping[] practiceKeys;
    private static final Field JEI = field(JeiGuideAdapter.class,"runtime");
    private static final Field SCHEMATIC = field(WorkbenchScreen.class,"currentSchematic");
    private static Field field(Class<?> cls,String key) {
        for (Class<?> type=cls;type!=null;type=type.getSuperclass()) try {
            var f = type.getDeclaredField(key);
            return f.trySetAccessible() ? f : null;
        } catch (ReflectiveOperationException ignored) {}
        return null;
    }
    private static Object get(Field f, Object o) {
        try { return f == null ? null : f.get(o); }
        catch (IllegalAccessException ignored) { return null; }
    }
    static boolean typing() {
        return MC.screen != null && get(JEI,null) instanceof IJeiRuntime j && j.getIngredientListOverlay().hasKeyboardFocus();
    }
    static void reset() {
        lastMove = Long.MIN_VALUE; previousArmor = -1;
        sample = special = charging = false; town = seen(29); merchant = false;
    }
    static boolean returnRealm(String dim) { return !dim.equals("minecraft:overworld"); }
    static boolean gasScreen(Screen screen) {
        String cls = screen.getClass().getSimpleName();
        return cls.equals("FluidMixerScreen") || cls.equals("ThermopneumaticProcessingPlantScreen");
    }
    private static boolean has(LocalPlayer p, String name) {
        for (var s : p.getInventory().items) if (name.equals(id(s))) return true;
        return false;
    }
    private static boolean sharedSample(LocalPlayer p, ChestMenu chest) {
        for (int n=0;n<chest.getRowCount()*9;n++) {
            ItemStack s = chest.getSlot(n).getItem();
            if (!s.isEmpty() && p.getInventory().contains(s)) return true;
        }
        return false;
    }
    static Set<Integer> current(LocalPlayer p, Screen screen, Screen last) {
        Set<Integer> r = new HashSet<>();
        String dim = p.level().dimension().location().toString();
        if (screen != null) {
            if (screen instanceof InventoryScreen) {
                if (ready.contains(70) && !done.contains(70)) r.add(70);
                else if (sample && !done.contains(17)) r.add(17);
                else if (ready.contains(3) && get(JEI,null) instanceof IJeiRuntime j && j.getIngredientListOverlay().isListDisplayed()) r.add(3);
                if (p.getInventory().armor.stream().filter(s -> !s.isEmpty()).count() >= 3) r.add(50);
            } else if (screen instanceof AbstractContainerScreen<?> container) {
                var menu = container.getMenu();
                if (menu instanceof ChestMenu chest && !done.contains(17)) sample = sharedSample(p,chest);
                if (menu instanceof AnvilMenu && (ready.contains(BLADE) || blade(menu.getSlot(0).getItem())) &&
                    (ready.contains(ANVIL) || tagged(menu.getSlot(1).getItem(),"slashblade:proudsouls"))) r.add(51);
                if (screen instanceof WorkbenchScreen) workbench(p,screen,menu,r);
                if (screen.getClass().getSimpleName().equals("ForgingPadScreen")) {
                    try {
                        Object output = menu.getClass().getMethod("previewOutput").invoke(menu);
                        if (output instanceof ItemStack result) {
                            if (id(result).equals("kubejs:astral_rune")) r.add(144);
                            if (id(result).equals("kubejs:astral_frame")) r.add(146);
                        }
                    } catch (ReflectiveOperationException ignored) {}
                }
            }
            if (screen instanceof ScreenWrapper wrapper && wrapper.getGui() instanceof QuestScreen) r.add(21);
            if (screen.getClass().getName().equals("earth.terrarium.adastra.client.screens.machines.CoalGeneratorScreen")) r.add(155);
            for (Class<?> cls=screen.getClass();cls!=null;cls=cls.getSuperclass()) {
                int n = switch (cls.getSimpleName()) {
                    case "BonsaiPotScreen" -> 7;
                    case "BreederScreen" -> 13;
                    case "PlatformBuildScreen","PlatformBuilderScreen" -> 16;
                    case "ContainerScreenTerminalStorage" -> 23;
                    case "MEStorageScreen" -> 27;
                    case "ResearchTableScreen" -> ready.contains(45) ? 45 : -1;
                    case "HoloGui" -> 78;
                    case "ThreeGoddessScreen" -> 62;
                    case "TrainingFacilityScreen" -> 63;
                    case "SkillLearningScreen" -> 65;
                    case "RetireRegisterScreen" -> 64;
                    case "FactorDecomposeScreen" -> 67;
                    case "GoblinTinkererDialogScreen" -> 79;
                    case "NPCDialogScreen" -> {
                        Object i = get(field(cls,"entityId"),screen);
                        if (i instanceof Integer id) npc(p,p.level().getEntity(id),true,r);
                        yield -1;
                    }
                    case "NPCReforgeScreen" -> ready.contains(72) || !p.containerMenu.slots.isEmpty()
                        && p.containerMenu.getSlot(0).hasItem() ? 73 : -1;
                    case "AnglerDialogScreen" -> 84;
                    case "EtrionicBlastFurnaceScreen" -> 148;
                    case "FuelRefineryScreen" -> 150;
                    case "OxygenLoaderScreen" -> 156;
                    case "InscriberScreen" -> 161;
                    case "ScannerContainerScreen" -> 135;
                    case "MilkyWayDHDScreen" -> 137;
                    case "TargetDeviceScreen" -> 154;
                    case "AstralScreen" -> 142;
                    case "PressureChamberScreen","PressureChamberValveScreen","PressureChamberInterfaceScreen" -> 139;
                    case "ThermopneumaticProcessingPlantScreen","FluidMixerScreen" -> ready.contains(LPG) ? 158 : -1;
                    default -> -1;
                };
                if (n >= 0) r.add(n);
            }
            return r;
        }
        if (dim.equals("sdbf:deep_realm_level_1") && p.onGround() && !seen(85)) r.add(85);
        if (returnRealm(dim) && ready.contains(2) && p.getMainHandItem().is(Items.CRYING_OBSIDIAN)) r.add(2);
        if (dim.equals("ad_astra:moon") && ready.contains(134)) r.add(134);
        if (dim.equals("twilightforest:twilight_forest") && ready.contains(UR)) r.add(97);
        if (town && !merchant && ready.contains(COINS) && !seen(33)) r.add(33);
        if (merchant && p.getMaxHealth() > 20) r.add(34);
        if (town && ready.contains(HOUSING)) {
            String held = id(p.getMainHandItem());
            if (held.endsWith("_bed") || held.endsWith("_chair")) r.add(32);
        }
        int armor = (int)p.getInventory().armor.stream().filter(s -> !s.isEmpty()).count();
        if (previousArmor >= 0 && previousArmor < 4 && armor == 4) offer(50,7);
        previousArmor = armor;
        var hit = MC.hitResult;
        if (hit == null || hit.getType() == HitResult.Type.MISS || p.getMainHandItem().is(Items.DIAMOND)) {
            var eye = p.getEyePosition();
            hit = p.level().clip(new ClipContext(eye,eye.add(p.getLookAngle().scale(5)),
                ClipContext.Block.OUTLINE, ClipContext.Fluid.SOURCE_ONLY,p));
        }
        if (hit instanceof EntityHitResult e) npc(p,e.getEntity(),false,r);
        else if (hit instanceof BlockHitResult b && b.getType() == HitResult.Type.BLOCK) block(p,b.getBlockPos(),dim,r);
        if (p.getVehicle() != null && entity(p.getVehicle()).matches("ad_astra(_rocketed)?:tier_\\d+_rocket")) r.add(152);
        return r;
    }
    private static void workbench(LocalPlayer p, Screen screen, AbstractContainerMenu menu, Set<Integer> r) {
        if (menu.slots.isEmpty()) return;
        ItemStack s = menu.getSlot(0).getItem();
        String key = id(s);
        if (s.getItem() instanceof ArmorItem || key.startsWith("geotetraarmor:")) {
            String part = s.getItem() instanceof ArmorItem armor ? armor.getType().getName()
                : key.substring(key.lastIndexOf('_')+1);
            boolean pneumatic = has(p,"pneumaticcraft:pneumatic_"+part) || key.equals("pneumaticcraft:pneumatic_"+part);
            r.add(pneumatic ? 80 : 76);
            return;
        }
        if (s.isEmpty() && ready.contains(WORK) || tagged(s,"slashbladetetra:replacement")) r.add(5);
        if (key.equals("tofucraft:blocktofuishi")) r.add(20);
        else if (key.equals("tofucraft:blocktofukinu") || key.equals("tofucraft:blocktofumomen")
            || s.isEmpty() && ready.contains(19) && !ready.contains(20)) r.add(19);
        var state = s.getCapability(ItemSlashBlade.BLADESTATE).orElse(null);
        if (state != null || key.equals("slashbladetetra:slashblade")) {
            var n = s.getTag();
            Object selected = get(SCHEMATIC,screen);
            if (n != null && !n.getString("slashblade/soul").isEmpty() && selected instanceof UpgradeSchematic schema
                && schema.getKey().toLowerCase(Locale.ROOT).contains("soulextraction")) {
                r.clear(); r.add(77);
            } else if (state != null && state.getKillCount() >= 1000) {
                r.remove(5); r.add(75);
            }
        }
    }
    private static String entity(Entity e) { return String.valueOf(ForgeRegistries.ENTITY_TYPES.getKey(e.getType())); }
    private static void npc(LocalPlayer p,Entity e,boolean dialog,Set<Integer> r) {
        if (e == null) return;
        if (e instanceof Villager v && v.isAlive() && !v.isSleeping() && !v.isPassenger()) r.add(9);
        String name = entity(e);
        switch (name) {
            case "confluence:guide" -> { if (p.level().dimension() == net.minecraft.world.level.Level.OVERWORLD) { r.add(29); town=true; } }
            case "confluence:merchant" -> { town=merchant=true; if (dialog) r.add(33); }
            case "confluence:nurse" -> { if (dialog) r.add(34); }
            case "confluence:goblin_tinkerer" -> { if (dialog) r.add(79); }
            case "confluence:angler" -> r.add(84);
            case "confluence:old_man" -> { if (dialog || has(p,"confluence:clothier_voodoo_doll")) r.add(87); else r.add(94); }
            default -> {}
        }
        if (e instanceof mods.flammpfeil.slashblade.entity.BladeStandEntity && ready.contains(BLADE)) {
            if (ready.contains(PEARL)) r.add(53);
            if (ready.contains(CRYSTAL)) r.add(55);
        }
        if (e instanceof LivingEntity living && blade(p.getMainHandItem()) && LeaderApi.isLeader(living)) {
            r.add(37);
            if (LeaderApi.isParryable(living) && ready.contains(SOUL)) r.add(38);
        }
    }

    private static boolean flowers(LocalPlayer p,BlockPos pos) {
        for (var b : BlockPos.betweenClosed(pos.offset(-1,0,-1),pos.offset(1,1,1)))
            if (p.level().getBlockState(b).is(BlockTags.FLOWERS)) return true;
        return false;
    }
    private static boolean pool(LocalPlayer p, BlockPos pos) {
        for (int x : new int[]{-1,1}) for (int z : new int[]{-1,1}) {
            boolean ok = true, flower = false;
            for (int i=0;i<2;i++) for (int j=0;j<2;j++) {
                BlockPos water = pos.offset(x*i,0,z*j);
                if (!p.level().getFluidState(water).is(FluidTags.WATER)) ok=false;
                if (ok && !flower) flower = flowers(p,water);
            }
            if (ok && flower) return true;
        }
        return false;
    }
    private static void block(LocalPlayer p, BlockPos pos,String dim, Set<Integer> r) {
        var level = p.level();
        var state = level.getBlockState(pos);
        String k = String.valueOf(ForgeRegistries.BLOCKS.getKey(state.getBlock()));
        ItemStack stack = p.getMainHandItem();
        String hand = id(stack);
        boolean preview = stack.isEmpty() && p.isShiftKeyDown();
        switch (k) {
            case "aether:ambrosium_block" -> { if (preview) r.add(0); else if (hand.equals("aether_redux:golden_swet_ball")) r.add(109); }
            case "undergarden:utherium_block" -> { if (preview) r.add(0); else if (hand.equals("undergarden:utherium_crystal")) r.add(122); }
            case "minecraft:moss_block" -> { if (hand.equals("tofucraft:tofustick")) r.add(1); }
            case "minecraft:crying_obsidian" -> { if (returnRealm(dim)) r.add(2); }
            case "minecraft:bricks" -> {
                if (hand.equals("slashblade_sendims:deeprealm_certificate") &&
                    "biomemakeover:cracked_bricks".equals(String.valueOf(ForgeRegistries.BLOCKS.getKey(level.getBlockState(pos.below()).getBlock())))) r.add(22);
            }
            case "minecraft:crafting_table" -> { if (hammer(stack)) r.add(4); }
            case "minecraft:barrel" -> { if (stack.is(Items.REDSTONE_TORCH)) r.add(24); }
            case "minecraft:chest" -> { if (stack.is(Items.REDSTONE_TORCH)) r.add(25); }
            case "minecraft:glowstone" -> {
                if (stack.is(Items.WATER_BUCKET) && (level.getBlockState(pos.above()).is(Blocks.GLOWSTONE)
                    || level.getBlockState(pos.below()).is(Blocks.GLOWSTONE))) r.add(108);
            }
            case "minecraft:oak_sapling","minecraft:birch_sapling","minecraft:cherry_sapling" -> {
                if (stack.is(Items.BONE_MEAL) && ready.contains(BEE) && flowers(p,pos)) r.add(130);
            }
            case "confluence:shimmer" -> r.add(82);
            case "confluence:demon_altar","confluence:crimson_altar","confluence:shadow_orb","confluence:crimson_heart" -> r.add(88);
            case "confluence:meteorite_ore" -> { if (dim.equals("ad_astra:moon")) r.add(134); }
            case "twilightforest:trophy_pedestal" -> { if (ready.contains(TROPHY) && seen(96)) r.add(98); }
            case "twilightforest:huge_stalk","twilightforest:fluffy_cloud","twilightforest:giant_cobblestone" -> r.add(100);
            case "sgjourney:sandstone_cartouche" -> r.add(136);
            case "pneumaticcraft:thermopneumatic_processing_plant","pneumaticcraft:fluid_mixer" -> { if (ready.contains(LPG)) r.add(158); }
            default -> {
                if (k.startsWith("twilightforest:") && k.contains("castle_brick") && dim.equals("twilightforest:twilight_forest")) r.add(103);
            }
        }
        if (ready.contains(19) && !ready.contains(20) && k.equals("tetra:basic_workbench")) r.add(19);
        if (stack.is(Items.DIAMOND) && (pool(p,pos) || pool(p,pos.above()))) r.add(95);
    }
    static void practice(LocalPlayer p) {
        ISlashBladeState s = p.getMainHandItem().getCapability(ItemSlashBlade.BLADESTATE).orElse(null);
        if (s == null) { lastMove = Long.MIN_VALUE; special = charging = false; return; }
        boolean charge = p.isUsingItem() && p.getTicksUsingItem() >= 15 && s.getSlashArtsKey() != null;
        if (charge && !charging) offer(44,7);
        charging = charge;
        boolean move = false;
        if (practiceKeys == null) practiceKeys = Arrays.stream(MC.options.keyMappings)
            .filter(k -> "key.slashblade.special_move".equals(k.getName()) || "key.slashblade.summon_blade".equals(k.getName()))
            .toArray(net.minecraft.client.KeyMapping[]::new);
        for (var key : practiceKeys) if (key.isDown()) { move = true; break; }
        if (move && !special) offer(43,7);
        special = move;
        long stamp = s.getLastActionTime();
        boolean swung = lastMove != Long.MIN_VALUE && stamp != lastMove;
        lastMove = stamp;
        if (!swung || s.getComboSeq() == null) return;
        String combo = s.getComboSeq().getPath();
        if (combo.startsWith("aerial_rave")) offer(47,7);
        else if (combo.startsWith("upperslash") || combo.startsWith("rapid_slash") || combo.startsWith("aerial_cleave")) offer(46,7);
        else if (combo.startsWith("combo_")) {
            if (!done.contains(39)) offer(39,7);
            else if (combo.equals("combo_a2")) offer(40,7);
            else if (done.contains(40) && combo.startsWith("combo_b")) offer(41,7);
            else if (done.contains(40) && combo.equals("combo_c")) offer(42,7);
        }
    }
}
