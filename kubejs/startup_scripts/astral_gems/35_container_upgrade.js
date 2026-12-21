// priority: 1590
// 星界躯体升级为星界卢恩／星界框架（组合锻造，配方见 server_scripts/recipes/astral_gems.js）。
// 躯体里的填充物随之迁入新容器：整体平移到新布局里最贴合的位置，保持相对摆放；
// 落在关闭格上的就近放进空的开放格；仍放不下的写入模组自带的 Overflow，格子空出后由模组自动取回。
; (() => {
  let A = global.sdbfAstral;
  if (!A || !A.apiReady) return;
  let Upgrade = Java.loadClass('com.tonywww.slashblade_sendims.kubejs.AstralContainerUpgrade');
  let U = new Upgrade(JSON.stringify(A.containers));
  AstralDataPredicates.register('sdbf:astral_upgradable_body', stack => A.itemId(stack) === A.containers.base.id);
  let ready = ctx => U.accepts(ctx.source('body'), ctx.template());
  let failure = '星界躯体数据无效。';
  AstralTransforms.register('sdbf:astral_container_upgrade', ready,
    ctx => { try { return AstralTransforms.previewItem(U.upgrade(ctx.source('body'), ctx.template())); } catch (error) { return AstralTransforms.failedPreview(failure); } },
    ctx => { try { return AstralTransforms.producedItem(U.upgrade(ctx.source('body'), ctx.template())); } catch (error) { return AstralTransforms.failedProduce(failure); } });
})();
