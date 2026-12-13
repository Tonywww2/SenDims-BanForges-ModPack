package sdbf.relics;

import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.level.levelgen.NoiseBasedChunkGenerator;
import net.minecraft.world.level.levelgen.NoiseGeneratorSettings;
import net.minecraft.world.level.levelgen.structure.Structure;
import net.minecraft.world.level.levelgen.structure.StructureType;
import net.minecraft.world.level.levelgen.structure.pieces.StructurePieceType;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.javafmlmod.FMLJavaModLoadingContext;
import net.minecraftforge.registries.DeferredRegister;
import net.minecraftforge.registries.RegistryObject;

@Mod("sdbf_relics")
public final class Relics {
    private static final DeferredRegister<StructureType<?>> TYPES = DeferredRegister.create(Registries.STRUCTURE_TYPE, "sdbf_relics");
    private static final DeferredRegister<StructurePieceType> PIECES = DeferredRegister.create(Registries.STRUCTURE_PIECE, "sdbf_relics");
    static final RegistryObject<StructureType<Relic>> SITE = TYPES.register("site", () -> () -> Relic.CODEC);
    static final RegistryObject<StructurePieceType> PIECE = PIECES.register("ruin", () -> Ruin::new);
    private static final ResourceKey<NoiseGeneratorSettings> DEEP = ResourceKey.create(Registries.NOISE_SETTINGS,
        ResourceLocation.fromNamespaceAndPath("sdbf","deep_realm_level_1"));

    public Relics() {
        var bus = FMLJavaModLoadingContext.get().getModEventBus();
        TYPES.register(bus);
        PIECES.register(bus);
        net.minecraftforge.common.MinecraftForge.EVENT_BUS.addListener(AisleClearance::onLoad);
    }

    public static boolean deepOne(Structure.GenerationContext c) {
        return c.chunkGenerator() instanceof NoiseBasedChunkGenerator n && n.stable(DEEP);
    }
}
