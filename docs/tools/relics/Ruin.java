package sdbf.relics;

import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.RandomSource;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.level.ServerLevelAccessor;
import net.minecraft.world.level.block.*;
import net.minecraft.world.level.levelgen.structure.*;
import net.minecraft.world.level.levelgen.structure.pieces.StructurePieceSerializationContext;
import net.minecraft.world.level.levelgen.structure.templatesystem.*;
import net.minecraftforge.event.ForgeEventFactory;

final class Ruin extends TemplateStructurePiece {
    private static StructurePlaceSettings settings(Rotation r) {
        return new StructurePlaceSettings().setRotation(r).setIgnoreEntities(true).setKeepLiquids(false)
            .setKnownShape(true).addProcessor(BlockIgnoreProcessor.STRUCTURE_BLOCK);
    }
    Ruin(StructureTemplateManager manager,ResourceLocation id,BlockPos origin,Rotation r) {
        super(Relics.PIECE.get(),0,manager,id,id.toString(),settings(r),origin);
    }
    Ruin(StructurePieceSerializationContext context, CompoundTag tag) {
        super(Relics.PIECE.get(),tag,context.structureTemplateManager(),
            id -> settings(Rotation.valueOf(tag.getString("Rot"))));
    }
    @Override protected void addAdditionalSaveData(StructurePieceSerializationContext c,CompoundTag tag) {
        super.addAdditionalSaveData(c,tag);
        tag.putString("Rot",getRotation().name());
    }
    @Override protected void handleDataMarker(String marker,BlockPos pos,ServerLevelAccessor level,
                                               RandomSource random,BoundingBox clip) {
        if (!clip.isInside(pos)) return;
        if (marker.startsWith("guard/")) {
            level.setBlock(pos,Blocks.AIR.defaultBlockState(),2);
            if (!level.getBlockState(pos.above()).isAir()) return;
            var kind=BuiltInRegistries.ENTITY_TYPE.getOptional(new ResourceLocation(marker.substring(6)));
            if (kind.isEmpty() || !(kind.get().create(level.getLevel()) instanceof Mob guard)) return;
            guard.moveTo(pos,random.nextFloat()*360,0);
            ForgeEventFactory.onFinalizeSpawn(guard,level,level.getCurrentDifficultyAt(pos),MobSpawnType.STRUCTURE,null,null);
            if (!guard.isSpawnCancelled()) {
                guard.setPersistenceRequired();
                level.addFreshEntityWithPassengers(guard);
            }
            return;
        }
        boolean up=marker.startsWith("up/");
        if (!up && !marker.startsWith("down/")) return;
        var state=BuiltInRegistries.BLOCK.get(new ResourceLocation(marker.substring(marker.indexOf('/')+1))).defaultBlockState();
        for (int step=0;step<=32;step++) {
            var at=up?pos.above(step):pos.below(step);
            if (!clip.isInside(at) || level.isOutsideBuildHeight(at)) return;
            var old=level.getBlockState(at);
            if (!old.isAir() && !old.canBeReplaced() && old.getFluidState().isEmpty()) return;
            level.setBlock(at,state,2);
        }
    }
}
