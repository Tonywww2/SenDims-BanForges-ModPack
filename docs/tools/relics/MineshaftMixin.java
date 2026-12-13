package sdbf.relics.mixin;

import net.minecraft.world.level.levelgen.structure.Structure;
import net.minecraft.world.level.levelgen.structure.structures.MineshaftStructure;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;
import sdbf.relics.Relics;
import java.util.Optional;

@Mixin(MineshaftStructure.class)
abstract class MineshaftMixin {
    @Inject(method={"m_214086_", "findGenerationPoint"}, at=@At("HEAD"), cancellable=true, remap=false)
    private void sdbf$dryShafts(Structure.GenerationContext c,
                              CallbackInfoReturnable<Optional<Structure.GenerationStub>> cir) {
        if (Relics.deepOne(c)) cir.setReturnValue(Optional.empty());
    }
}
