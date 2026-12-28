// 裂隙珍珠（裂隙挑战文档第 1 节），用 Tetra JS 注册。核心、稳定器、探针三个模块，坚冰之炬占探针位；
// 模块、原理图与超频由 tools/design_model/export.py 导出到模组的 Tetra 数据，开启、计时与结算由模组处理。
StartupEvents.registry('item', event => {
    event.create('sdbf_dlc3_tetra:rift_pearl', 'TetraJS:BaseModularItem')
        .tjs$addMajorSlot('rift_pearl/core', 3, -1, true)
        .tjs$addMajorSlot('rift_pearl/stabilizer', -13, -1, false)
        .tjs$addMajorSlot('rift_pearl/probe', 3, 19, false)
        .tjs$isCanHone(false)
        .maxStackSize(1)
        // 默认带 I 阶核心：创造栏与 JEI 显示的、合成产出的都是它
        .setDefaultNbt({
            'rift_pearl/core': 'rift_pearl/core',
            'rift_pearl/core_material': 'rift_core/core_1'
        })
})
