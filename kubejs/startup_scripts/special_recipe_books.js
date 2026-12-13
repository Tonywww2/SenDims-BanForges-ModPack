// Machine, research and altar recipes cannot be placed in a vanilla crafting grid.
// Forge uses UNKNOWN for non-book recipes. Keep their actual serializers and JEI displays intact.
if (Platform.isClientEnvironment()) {
  let Categories = Java.loadClass('net.minecraft.client.RecipeBookCategories')
  let Forge = Java.loadClass('net.minecraftforge.registries.ForgeRegistries')
  let RL = Java.loadClass('net.minecraft.resources.ResourceLocation')
  ForgeModEvents.onEvent('net.minecraftforge.client.event.RegisterRecipeBookCategoriesEvent', event => {
    let separate = ['last_smith:research', 'deep_aether:poison_recipe', 'cataclysm:weapon_fusion', 'ae2:charger']
    separate.forEach(id => {
      let type = Forge.RECIPE_TYPES.getValue(new RL(id))
      if (type != null) event.registerRecipeCategoryFinder(type, recipe => Categories.UNKNOWN)
    })
    // This type is an anonymous singleton without a Forge registry name.
    if (Platform.isLoaded('riichi_mahjong_forge')) {
      let Altar = Java.loadClass('com.riichimahjongforge.mahjongaltar.MahjongAltarRecipe')
      event.registerRecipeCategoryFinder(Altar.TYPE, recipe => Categories.UNKNOWN)
    }
  })
}
