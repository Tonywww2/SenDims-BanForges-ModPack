// 叶绿、丛林、夜明档的方块不被爆炸破坏，也不掉落（docs/development/挖掘等级重设计-2026-12-09.md）。
// 标签 sdbf:explosion_proof 在 block_tags.js 里定义。
LevelEvents.afterExplosion(event => {
    event.getAffectedBlocks().forEach(block => {
        if (block.hasTag('sdbf:explosion_proof')) event.removeAffectedBlock(block)
    })
})
