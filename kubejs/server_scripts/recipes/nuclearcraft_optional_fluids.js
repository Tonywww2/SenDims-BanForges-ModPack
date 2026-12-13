// NC ships optional Mekanism conversion recipes even when the corresponding fluids aren't installed.
ServerEvents.recipes(event => {
  let fluids = Java.loadClass('net.minecraftforge.registries.ForgeRegistries').FLUIDS
  let RL = Java.loadClass('net.minecraft.resources.ResourceLocation')
  let TagKey = Java.loadClass('net.minecraft.tags.TagKey')
  let Keys = Java.loadClass('net.minecraftforge.registries.ForgeRegistries$Keys')
  ;['fissile_fuel', 'nuclear_waste'].forEach(path => {
    let key = TagKey.create(Keys.FLUIDS, new RL('forge', path))
    if (!fluids.containsKey(new RL('nuclearcraft', path)) && fluids.tags().getTag(key).isEmpty()) {
      event.remove({ id: 'nuclearcraft:centrifuge/' + path })
    }
  })
})
