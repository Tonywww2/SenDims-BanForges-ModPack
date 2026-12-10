ServerEvents.tags("block", event => {
    // event.removeAll('aether:aether_portal_blocks')

    event.add('forge:ores', [
        '#c:ores',
        'ad_astra:moon_cheese_ore',
        'aether_redux:veridium_ore',
        'deep_aether:skyjade_ore',
        'tofucraft:tofuslate_tofu_diamond_ore'
    ])

    // event.add('aether:aether_portal_blocks',
    //     'aether:ambrosium_block'
    // )
        
    event.remove('minecraft:needs_stone_tool', 
        'aether:carved_stone'
    )

    // 女武神矿石和以太雕刻石：下界合金档，1.x 只有女武神材料的镐能挖（docs/development/挖掘等级重设计-2026-12-09.md）
    event.add('forge:needs_netherite_tool', [
        'aether:carved_stone',
        'ancient_aether:valkyrum_ore'
    ])

    // 暮色荆棘可以手动破坏，斧子挖得快（docs/development/暮色森林流程重做-调查与设计-2026-11-18.md 6.7）
    event.add('minecraft:mineable/axe', [
        'twilightforest:brown_thorns',
        'twilightforest:green_thorns'
    ])


    // 挖掘等级重设计（docs/development/挖掘等级重设计-2026-12-09.md）
    // 汇流把 4 档以上全部塞进了下界合金档，去掉后按阶段重新归档
    event.remove('forge:needs_netherite_tool', '#confluence:needs_4_level')

    // 下界合金：汇流地牢砖
    event.add('forge:needs_netherite_tool', [
        'confluence:blue_bricks', 'confluence:blue_bricks_slab', 'confluence:blue_bricks_stairs', 'confluence:blue_brick_column', 'confluence:chiseled_blue_bricks',
        'confluence:green_bricks', 'confluence:green_bricks_slab', 'confluence:green_bricks_stairs', 'confluence:green_brick_column', 'confluence:chiseled_green_bricks',
        'confluence:pink_bricks', 'confluence:pink_bricks_slab', 'confluence:pink_bricks_stairs', 'confluence:pink_brick_column', 'confluence:chiseled_pink_bricks'
    ])

    // 叶绿：汇流困难模式矿（2.1–2.2）
    event.add('sdbf:needs_chlorophyte_tool', [
        'confluence:deepslate_cobalt_ore', 'confluence:deepslate_palladium_ore',
        'confluence:deepslate_mythril_ore', 'confluence:deepslate_orichalcum_ore',
        'confluence:deepslate_adamantite_ore', 'confluence:deepslate_titanium_ore',
        'confluence:chlorophyte_ore'
    ])

    // 丛林：核电工艺钍、铀（3.1），汇流丛林蜥蜴神庙
    event.add('sdbf:needs_jungle_tool', [
        'nuclearcraft:thorium_ore', 'nuclearcraft:thorium_deepslate_ore',
        'nuclearcraft:uranium_ore', 'nuclearcraft:uranium_deepslate_ore',
        '#confluence:needs_9_level'
    ])

    // 夜明：夜明块（4.1）
    event.add('sdbf:needs_luminite_tool', [
        'confluence:luminite_block', 'confluence:raw_luminite_block'
    ])

    // 叶绿及以上不被爆炸破坏（server_scripts/mining_tier_explosion.js）
    event.add('sdbf:explosion_proof', [
        '#sdbf:needs_chlorophyte_tool', '#sdbf:needs_jungle_tool', '#sdbf:needs_luminite_tool'
    ])

})