// priority: 2000

// ---- Java Std ----
let $Double = Java.loadClass("java.lang.Double");
let $UUID = Java.loadClass("java.util.UUID");
let $HashSet = Java.loadClass("java.util.HashSet");
let $StringArgumentType = Java.loadClass("com.mojang.brigadier.arguments.StringArgumentType");

// ---- Minecraft ----
let $CompoundTag = Java.loadClass("net.minecraft.nbt.CompoundTag");
let $TagKey = Java.loadClass("net.minecraft.tags.TagKey");
let $Registries = Java.loadClass("net.minecraft.core.registries.Registries");
let $SpawnEggItem = Java.loadClass("net.minecraft.world.item.SpawnEggItem");
let $AttributeModifier = Java.loadClass("net.minecraft.world.entity.ai.attributes.AttributeModifier");
let $AttributeModifierOperation = Java.loadClass("net.minecraft.world.entity.ai.attributes.AttributeModifier$Operation");
let $ClickEvent = Java.loadClass("net.minecraft.network.chat.ClickEvent");
let $ClickEventAction = Java.loadClass("net.minecraft.network.chat.ClickEvent$Action");

// ---- Forge ----
let $ForgeMod = Java.loadClass("net.minecraftforge.common.ForgeMod");
let $ForgeRegistries = Java.loadClass("net.minecraftforge.registries.ForgeRegistries");
let $RegistryManager = Java.loadClass("net.minecraftforge.registries.RegistryManager");
let $LivingHurtEvent = Java.loadClass("net.minecraftforge.event.entity.living.LivingHurtEvent");
let $LivingTickEvent = Java.loadClass("net.minecraftforge.event.entity.living.LivingEvent$LivingTickEvent");
let $PlayerNameFormatEvent = Java.loadClass("net.minecraftforge.event.entity.player.PlayerEvent$NameFormat");
let $PortalSpawnEvent = Java.loadClass("net.minecraftforge.event.level.BlockEvent$PortalSpawnEvent");
let $ItemStackedOnOtherEvent = Java.loadClass("net.minecraftforge.event.ItemStackedOnOtherEvent");
let $ModularItemDamageEvent = Java.loadClass("se.mickelus.tetra.event.ModularItemDamageEvent");

// ---- SlashBlade ----
let $ItemSlashBlade = Java.loadClass("mods.flammpfeil.slashblade.item.ItemSlashBlade");
let $SlashBladeDefinition = Java.loadClass("mods.flammpfeil.slashblade.registry.slashblade.SlashBladeDefinition");
let $SlashBladeRegistryEvent = Java.loadClass("mods.flammpfeil.slashblade.event.SlashBladeRegistryEvent");
let $PerformSlashArtEvent = Java.loadClass("mods.flammpfeil.slashblade.event.SlashBladeEvent$PerformSlashArtEvent");

// ---- SlashBlade Sendims ----
let $StructureQuill = Java.loadClass("com.tonywww.slashblade_sendims.items.StructureQuill");
let $SDUtils = Java.loadClass("com.tonywww.slashblade_sendims.utils.SlashBladeUtil");
let $SuperSlashArtsReleaseEvent = Java.loadClass("com.tonywww.slashblade_sendims.events.SuperSlashArtsReleaseEvent");
let $RecipeRemovalHelper = Java.loadClass("com.tonywww.slashblade_sendims.api.RecipeRemovalHelper");

// ---- GeoTetraArmor ----
let $ModularArmorItem = Java.loadClass("ovo.yiran.geotetraarmor.items.ModularArmorItem");

// ---- Umapyoi ----
let $UmaSoulUtils = Java.loadClass("net.tracen.umapyoi.utils.UmaSoulUtils");
let $UmapyoiAPI = Java.loadClass("net.tracen.umapyoi.api.UmapyoiAPI");

// ---- Undergarden ----
let $UGBlocks = Java.loadClass("quek.undergarden.registry.UGBlocks");
let $UGSoundEvents = Java.loadClass("quek.undergarden.registry.UGSoundEvents");

// ---- Curios ----
let $CuriosApi = Java.loadClass("top.theillusivec4.curios.api.CuriosApi");
let $CuriosHelper = $CuriosApi.getCuriosHelper();

// ---- Chisel ----
let $ChiselGroupLookup = Java.loadClass("com.periut.chisel.block.ChiselGroupLookup");

// ---- Apotheosis / Placebo ----
let $GemRegistry = Java.loadClass("dev.shadowsoffire.apotheosis.adventure.socket.gem.GemRegistry");
let $IDimensional = Java.loadClass("dev.shadowsoffire.placebo.reload.WeightedDynamicRegistry").IDimensional;
let $IStaged = Java.loadClass("dev.shadowsoffire.apotheosis.adventure.compat.GameStagesCompat").IStaged;

// ---- Distributed Server Classes ----
let $BloodJade = Java.loadClass("com.tonywww.slashblade_sendims.items.BloodJade");
let $TargetingConditions = Java.loadClass("net.minecraft.world.entity.ai.targeting.TargetingConditions");
let $TheHarbingerEntity = Java.loadClass("com.github.L_Ender.cataclysm.entity.AnimationMonster.BossMonsters.The_Harbinger_Entity");
let $GlobalPos = Java.loadClass("net.minecraft.core.GlobalPos");
let $EntityTravelToDimensionEvent = Java.loadClass("net.minecraftforge.event.entity.EntityTravelToDimensionEvent");
let $SGJourneyUniverse = Java.loadClass("net.povstalec.sgjourney.common.data.Universe");
let $SGJourneyConversion = Java.loadClass("net.povstalec.sgjourney.common.misc.Conversion");
let $SlashArtsRegistry = Java.loadClass("mods.flammpfeil.slashblade.registry.SlashArtsRegistry");

let print = any => console.log(any)

let GEM_TICKET_DIM_PATH = "sdbf.gt.dim";

let numToInt = (num) => {
    return new $Double(num).intValue();
}

let sqRecipe = (event, structure, material, type, stage) => {
    // print(structure);
    if (type == 0) {
        event.shapeless($StructureQuill.forStructure(structure), ['minecraft:map', material])
            .id("sdbf:sq_" + structure.replace(":", "_") + "_" + stage);
    } else if (type == 1) {
        event.shaped($StructureQuill.forStructure(structure), [
            'AAA',
            'ABA',
            'AAA'
        ], {
            A: material,
            B: 'minecraft:map'
        }).id("sdbf:sq_" + structure.replace(":", "_") + "_" + stage);
    }
};

let getBladeStack = (registryAccess, bladeKey) => $SDUtils.getBladeItemStack(registryAccess, bladeKey)

let hasCurios = (player, id) => {
    let curiosAll = $CuriosHelper.getEquippedCurios(player).resolve().get()
    // player.tell(curiosAll)
    for (let i = 0; i < curiosAll.getSlots(); i++) {
        let curiosItem = curiosAll.getStackInSlot(i);
        if (!curiosItem.isEmpty()) {
            if (curiosItem.getItem().id === id) {
                return true;
            }
        }
    }
    return false
}

let executeCommands = (player, command) => {
    command = command.trim();
    if (command !== "") {
        Utils.server.runCommandSilent(`execute as ${player.username} run ${command}`);
    }
}
