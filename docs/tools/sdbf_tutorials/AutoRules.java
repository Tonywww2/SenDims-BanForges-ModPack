package com.tonywww.sdbftutorials;

import com.google.gson.Gson;
import mods.flammpfeil.slashblade.item.ItemSlashBlade;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.*;
import net.minecraft.world.item.enchantment.EnchantmentHelper;
import net.minecraftforge.registries.ForgeRegistries;
import net.tracen.umapyoi.api.UmapyoiAPI;
import org.confluence.mod.common.attachment.ExtraInventory;
import org.confluence.mod.common.attachment.PlayerPiggyBankContainer;
import top.theillusivec4.curios.api.CuriosApi;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.util.*;

/** Wire indices are zero-based. Save keys are always namespaced lesson/scene IDs. */
final class AutoRules {
    record Entry(int index, String target, boolean ponder, boolean attached, int[] related,
                 String[] items, String[] zh, String[] en) {
        ResourceLocation id() { return Objects.requireNonNull(ResourceLocation.tryParse(target)); }
    }
    static final Entry[] ALL;
    static final Map<String,Integer> BY_ID = new HashMap<>(), ITEMS = new HashMap<>();
    static {
        try (var in = new InputStreamReader(Objects.requireNonNull(AutoRules.class
                .getResourceAsStream("/assets/sdbf_tutorials/auto.json")), StandardCharsets.UTF_8)) {
            ALL = new Gson().fromJson(in, Entry[].class);
            for (int i = 0; i < ALL.length; i++) {
                Entry e = ALL[i];
                if (i != e.index || BY_ID.put(e.target, i) != null) throw new IllegalStateException(e.target);
                for (String item : e.items)
                    if (ITEMS.put(item, i) != null) throw new IllegalStateException(item);
            }
        } catch (IOException e) { throw new UncheckedIOException(e); }
    }
    static boolean valid(int i) { return i >= 0 && i < ALL.length; }
    static int index(ResourceLocation id) { return id == null ? -1 : BY_ID.getOrDefault(id.toString(), -1); }
    static String id(ItemStack s) {
        return s.isEmpty() ? "" : String.valueOf(ForgeRegistries.ITEMS.getKey(s.getItem()));
    }
    static boolean tagged(ItemStack s, String tag) {
        return s.getTags().anyMatch(t -> t.location().toString().equals(tag));
    }
    static boolean hammer(ItemStack s) {
        if (!id(s).equals("tetra:modular_double") || !s.hasTag()) return false;
        var n = s.getTag();
        return n.getString("double/head_left").contains("hammer") || n.getString("double/head_right").contains("hammer")
            || n.getString("double/head_left_material").contains("hammer") || n.getString("double/head_right_material").contains("hammer");
    }
    static boolean blade(ItemStack s) {
        return !s.isEmpty() && s.getCapability(ItemSlashBlade.BLADESTATE).isPresent();
    }
    static int item(ItemStack s) {
        if (s.isEmpty()) return -1;
        String k = id(s);
        Integer simple = ITEMS.get(k);
        if (simple != null) return simple;
        var tag = s.getTag();
        String key = switch (k) {
            case "midnight:rift_placer" -> tag != null && tag.getBoolean("sdbf.midnight") ? "@active" : "@rift";
            case "slashblade_sendims:structure_quill" -> tag != null && !tag.getString("targetStructure").isBlank() ? "@quill" : "";
            case "minecraft:filled_map" -> tag != null && "sdbf:deep_realm_1/dungeon".equals(
                tag.getCompound("sbsdQuillTarget").getString("structure")) ? "@dungeon" : "";
            case "kubejs:star_chart_fragment" -> tag != null && "titan_moon:titan".equals(tag.getString("dimension")) ? "@titan" : "";
            case "tetra:modular_double" -> hammer(s) ? "@hammer" : "";
            default -> "";
        };
        if (!key.isEmpty()) return ITEMS.get(key);
        if (k.startsWith("slashblade_sendims:estus_flask_")) return ITEMS.get("@estus");
        if (k.startsWith("kubejs:castle_rune_shard_")) return ITEMS.get("@shard");
        if (k.startsWith("sophisticatedstorage:")) {
            if (k.endsWith(":chest") || k.endsWith("_chest")) return ITEMS.get("@chest");
            if (k.endsWith(":barrel") || k.endsWith("_barrel")) return ITEMS.get("@barrel");
        }
        if (k.startsWith("confluence:") && (k.endsWith("_fishing_pole") || k.endsWith("_fishing_rod")
                || k.endsWith("_fishing_hook"))) return ITEMS.get("@pole");
        if ((k.startsWith("terra_curio:") || k.startsWith("confluence:")) && tagged(s,"curios:accessory")) return ITEMS.get("@curio");
        if ((s.is(Items.ENCHANTED_BOOK) || s.getItem() instanceof ArmorItem) && s.hasTag()
            && EnchantmentHelper.getEnchantments(s).keySet().stream().anyMatch(e ->
                "ad_astra_giselle_addon:space_breathing".equals(String.valueOf(ForgeRegistries.ENCHANTMENTS.getKey(e)))))
            return ITEMS.get("@oxygen");
        var state = s.getCapability(ItemSlashBlade.BLADESTATE).orElse(null);
        if (state != null) {
            String name = s.getItem() instanceof ItemSlashBlade sword ? Objects.toString(sword.getBladeId(s),"")
                : Objects.toString(state.getTranslationKey(),"");
            if (name.equals("item.slashblade_sendims.cf_terra_blade") || name.equals("slashblade_sendims:cf_terra_blade")) return ITEMS.get("@terra");
            if (k.equals("slashblade:slashblade") && (name.equals("slashblade:slashblade") || name.equals("item.slashblade.slashblade"))) return ITEMS.get("@nameless");
        }
        return tagged(s, "umapyoi:uma_ticket") ? ITEMS.get("#umapyoi:uma_ticket") : -1;
    }

    // Internal readiness flags are never valid start requests.
    static final int TABLE = 201, HOUSING = 202, BLADE = 204, PEARL = 205, CRYSTAL = 206,
        ANVIL = 207, WORK = 210, UR = 211, MAZE = 212, BEE = 213, LPG = 214, STAR = 215,
        COINS = 216, SOUL = 217, TROPHY = 220, HAMMER = 223, BUILT = 224;
    static final class Inventory {
        final Set<Integer> ready = new HashSet<>();
        final Map<String,Integer> counts = new HashMap<>();
        final Set<String> tags = new HashSet<>();
        final List<ItemStack> certificates = new ArrayList<>();
        void add(ItemStack s) {
            if (s == null || s.isEmpty()) return;
            int i = item(s);
            if (i >= 0) ready.add(i);
            String k = id(s);
            counts.merge(k, s.getCount(), Integer::sum);
            if (k.equals("slashblade_sendims:deeprealm_certificate")) certificates.add(s);
            if (k.equals("the_bumblezone:honey_compass") && s.hasTag() &&
                    s.getTag().getString("TargetStructureTag").contains("sanctum")) ready.add(ITEMS.get("@sanctum"));
            if (hammer(s)) ready.add(HAMMER);
            if (blade(s)) ready.add(BLADE);
            if (k.endsWith("_bed") || k.endsWith("_chair")) ready.add(HOUSING);
            if (k.startsWith("twilightforest:") && k.endsWith("_trophy")) ready.add(TROPHY);
            if (k.startsWith("riichi_mahjong_forge:yaku_generator_") || k.equals("riichi_mahjong_forge:mahjong_table_new")) ready.add(TABLE);
            s.getTags().forEach(t -> {
                var loc = t.location();
                if (loc.getNamespace().equals("slashblade_sendims") && loc.getPath().startsWith("drc_")) tags.add(loc.getPath());
                if (loc.getNamespace().equals("slashblade") && loc.getPath().equals("proudsouls")) ready.add(ANVIL);
                if (loc.getNamespace().equals("slashbladetetra") && loc.getPath().equals("replacement")) ready.add(WORK);
            });
        }
        boolean has(String k) { return counts.containsKey(k); }
        int count(String k) { return counts.getOrDefault(k, 0); }
        void mark(int i, boolean value) { if (value) ready.add(i); }
        Set<Integer> finish(Player p) {
            mark(3, has("minecraft:bamboo") || has("minecraft:iron_ingot"));
            mark(BUILT, has("tetra:basic_workbench"));
            mark(4, ready.contains(HAMMER) && has("minecraft:crafting_table") && !ready.contains(BUILT));
            mark(19, has("tofucraft:blocktofukinu") || has("tofucraft:blocktofumomen"));
            mark(22, ready.contains(30) && has("biomemakeover:cracked_bricks"));
            mark(24, has("minecraft:barrel") && has("minecraft:redstone_torch"));
            mark(25, has("minecraft:chest") && has("minecraft:redstone_torch"));
            var soul = UmapyoiAPI.getUmaSoul(p);
            mark(SOUL, has("umapyoi:uma_soul") || soul != null && !soul.isEmpty());
            mark(36, ready.contains(SOUL) && ready.contains(BLADE));
            mark(PEARL, has("slashblade:proudsoul_sphere"));
            mark(CRYSTAL, has("slashblade:proudsoul_crystal"));
            long money = PlayerPiggyBankContainer.of(p).getTotalMoney() + count("confluence:copper_coin")
                + 100L * count("confluence:silver_coin") + 10000L * count("confluence:gold_coin")
                + 1000000L * count("confluence:platinum_coin");
            mark(COINS, money >= 5000);
            for (var s : certificates) {
                var n = s.getTagElement("deeprealm");
                int r = n == null ? 0 : n.getInt("rank");
                int hp = n == null ? 0 : n.getInt("health_progress") / 64;
                int dmg = n == null ? 0 : n.getInt("damage_rate_progress") / 64;
                mark(70, tags.contains("drc_rank_material_" + (r+1)) ||
                    hp <= r && tags.contains("drc_health_material_" + hp) ||
                    dmg <= r && tags.contains("drc_damage_material_" + dmg));
            }
            mark(UR, has("twilightforest:ur_ghast_trophy"));
            mark(MAZE, has("twilightforest:mazebreaker_pickaxe"));
            mark(BEE, has("minecraft:honeycomb") || has("minecraft:beehive") || ready.contains(127) || ready.contains(129));
            mark(113, count("aether:sentry_stone") >= 9 && has("integrateddynamics:variable"));
            mark(132, has("thermal:iron_dust") && has("nuclearcraft:charcoal_dust"));
            mark(134, has("confluence:raw_meteorite"));
            mark(137, has("sgjourney:milky_way_dhd") && ready.contains(136));
            mark(STAR, has("deeprealm_4th:base_container"));
            mark(144, ready.contains(STAR) && has("elder_bosses:rune_fragment"));
            mark(146, ready.contains(STAR) && has("deeprealm_4th:projection_frame"));
            mark(LPG, has("pneumaticcraft:lpg_bucket"));
            mark(163, ready.contains(TABLE) && has("riichi_mahjong_forge:tile_dragon_white"));
            return ready;
        }
    }
    static Set<Integer> scan(Player p) {
        Inventory result = new Inventory();
        var inv = p.getInventory();
        for (int n = 0; n < inv.getContainerSize(); n++) result.add(inv.getItem(n));
        ExtraInventory.of(p).getAllCoins().forEach(result::add);
        CuriosApi.getCuriosInventory(p).ifPresent(h -> {
            var worn = h.getEquippedCurios();
            for (int i = 0; i < worn.getSlots(); i++) result.add(worn.getStackInSlot(i));
        });
        return result.finish(p);
    }
}
