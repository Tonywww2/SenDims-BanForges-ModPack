// priority: -100
// 等普通配方、删除清单和万象合金工序登记完，再给高炉独占的原料补感应炉路线。
ServerEvents.recipes(event => {
    let charcoal = 'minecraft:charcoal'
    let charcoalCount = 8
    let energy = 16384 // 本包感应炉能耗倍率为 16，未升级时每次 262144 FE
    let furnace = new Set()
    let blasting = new Map()
    let conflicts = new Set()
    let smelters = []

    let collect = recipe => {
        let type = String(recipe.getType())
        if (type === 'thermal:smelter' || type === 'thermal:smelter_recycle') {
            // 两个类型共用无序输入表，改变数量或交换输入槽都不能避免覆盖。
            if (recipe.hasInput(charcoal)) smelters.push(recipe)
            return
        }
        if (type !== 'minecraft:smelting' && type !== 'minecraft:blasting') return
        if (type === 'minecraft:blasting' && recipe.json && recipe.json.has('kubejs:stage')) return

        // 读取 KubeJS 当前配方组件。一个标签中的不同物品可能只有部分可用普通炉烧制。
        let source = recipe.get('ingredient')
        let product = recipe.get('result')
        if (!source || !product || product.item.isEmpty()) return
        let ingredient = source.ingredient
        let result = product.item
        for (let item of ingredient.itemIds) {
            let input = String(item)
            // Forge 给空标签的显示占位物不能成为实际原料。
            if (input === 'minecraft:barrier' || input === charcoal) continue
            if (!ingredient.test(Item.of(input))) continue
            if (type === 'minecraft:smelting') {
                furnace.add(input)
                continue
            }
            if (blasting.has(input)) {
                let previous = blasting.get(input)
                if (!previous.equalsIgnoringCount(result) || previous.count !== result.count) conflicts.add(input)
            } else {
                blasting.set(input, result)
            }
        }
    }

    // forEachRecipe 跳过已删除的原配方，但不遍历这一轮脚本新增的高碳铁粉、魂木和万象合金。
    for (let type of ['minecraft:smelting', 'minecraft:blasting', 'thermal:smelter', 'thermal:smelter_recycle']) {
        event.forEachRecipe({ type: type }, collect)
    }
    for (let recipe of event.addedRecipes) {
        if (!recipe.removed) collect(recipe)
    }

    // 配方事件发生在原版标签绑定之前，Ingredient 会读取本轮重载的标签。
    let ingots = Ingredient.of('#forge:ingots')
    let rawMaterials = Ingredient.of(['#forge:dusts', '#forge:ores', '#forge:raw_materials'])
    blasting.forEach((result, input) => {
        if (furnace.has(input) || conflicts.has(input)) return
        if (smelters.some(recipe => recipe.hasInput(input))) return

        // 热力可自动为这些高炉原料生成单料冶炼。登记双料会使原有的单料路线失效。
        if (ingots.test(result) && rawMaterials.test(Item.of(input))) return

        let id = `sdbf:thermal_blasting/${input.replace(':', '/')}`
        if (event.containsRecipe({ id: id })) return
        event.recipes.thermal.smelter(result.copy(), [input, `${charcoalCount}x ${charcoal}`])
            .energy(energy)
            .id(id)
    })
})
