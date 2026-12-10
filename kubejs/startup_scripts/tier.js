// Java classes for startup scripts belong in utils.js.

// 挖掘等级：原版六档（木、金、石、铁、钻石、下界合金）之上加叶绿、丛林、夜明三档。
// 三档排在 Tetra 满级锻锤之后，Tetra 等级表里的顺序因此固定（kubejs/data/tetra/tiers/sdbf.json）。
// 设计见 docs/development/挖掘等级重设计-2026-12-09.md
SBSDEvents.registerTier(event => {
    // 叶绿：2.x 材料
    event.registerTier(5,
         "sdbf:needs_chlorophyte_tool", "confluence:chlorophyte_ingot", ["tetra:maxed_forge_hammer"],
          "sdbf:chlorophyte")

    // 丛林：3.x 材料
    event.registerTier(6,
         "sdbf:needs_jungle_tool", "confluence:lihzahrd_bricks", ["sdbf:chlorophyte"],
          "sdbf:jungle")

    // 夜明：4.x 材料
    event.registerTier(7,
         "sdbf:needs_luminite_tool", "confluence:luminite_ingot", ["sdbf:jungle"],
          "sdbf:luminite")
})
