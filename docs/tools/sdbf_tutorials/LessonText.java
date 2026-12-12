package com.tonywww.sdbftutorials.mixin;

import com.tonywww.slashblade_sendims.client.guide.GuideDefinition;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraft.client.resources.language.I18n;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

@Mixin(value = GuideDefinition.Text.class, remap = false)
abstract class LessonText {
    // Resolves when SenDims builds a card, never on the render hot path.
    @Inject(method = "resolve", at = @At("RETURN"), cancellable = true)
    private void sdbf$bindings(CallbackInfoReturnable<String> result) {
        String text = com.tonywww.sdbftutorials.AutoClient.opener(result.getReturnValue());
        if (!text.equals(result.getReturnValue())) result.setReturnValue(text);
        if (!text.contains("{bind:")) return;
        for (KeyMapping key : Minecraft.getInstance().options.keyMappings) {
            String token = "{bind:" + key.getName() + "}";
            if (text.contains(token)) {
                String label = key.isUnbound() ? I18n.get(key.getName()) : key.getTranslatedKeyMessage().getString();
                text = text.replace(token, label);
                if (!text.contains("{bind:")) break;
            }
        }
        result.setReturnValue(text.replaceAll("\\{bind:([^}]+)\\}", "$1"));
    }
}
