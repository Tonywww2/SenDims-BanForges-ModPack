package com.tonywww.sdbftutorials.mixin;

import com.tonywww.slashblade_sendims.client.guide.GuideRuntime;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.gen.Accessor;

@Mixin(value = GuideRuntime.class, remap = false)
public interface StepAccess {
    @Accessor("version")
    static int generation() { throw new AssertionError(); }
    @Accessor("step")
    static int position() { throw new AssertionError(); }
}
