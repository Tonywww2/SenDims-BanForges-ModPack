// 汇流注册表迁移。只重映射已确认对应的实体类型，保留已移除物品的原 ID 和存档数据。
{
  let Priority = Java.loadClass('net.minecraftforge.eventbus.api.EventPriority')
  let Missing = Java.loadClass('net.minecraftforge.registries.MissingMappingsEvent')
  let Forge = Java.loadClass('net.minecraftforge.registries.ForgeRegistries')
  let Keys = Java.loadClass('net.minecraftforge.registries.ForgeRegistries$Keys')
  let RL = Java.loadClass('net.minecraft.resources.ResourceLocation')
  let aliases = {
    arrow: 'base_arrow', bee: 'bee_keeper', geo_sword_projectile: 'geo_sword',
    grass: 'grass_sword', ice_blade_sword: 'ice_blade',
    phaseblade_projectile: 'phaseblade', phasesaber_projectile: 'phasesaber'
  }
  NativeEvents.onEvent(Priority.NORMAL, false, Missing, event => {
    event.getMappings(Keys.ENTITY_TYPES, 'confluence').forEach(mapping => {
      let path = String(mapping.getKey().getPath())
      let next = aliases[path]
      if (typeof next !== 'string') return
      let target = Forge.ENTITY_TYPES.getValue(new RL('confluence', next))
      if (target != null) {
        mapping.remap(target)
        console.info('[SDBF] Remapped confluence:' + path + ' to confluence:' + next)
      }
    })
  })
  // The removed eggs and icon have no reliable replacement. Preserve stacks and custom NBT.
  StartupEvents.registry('item', event => {
    let retained = {
      'confluence:flesh_slime_spawn_egg': '血肉史莱姆刷怪蛋（旧版纪念品）',
      'confluence:phantasm_dragon_spawn_egg': '幻影龙刷怪蛋（旧版纪念品）',
      'terra_curio:icon': '泰拉饰品图标（旧版纪念品）'
    }
    Object.keys(retained).forEach(id => {
      event.create(id).displayName(retained[id]).texture('minecraft:item/paper')
    })
  })
}
