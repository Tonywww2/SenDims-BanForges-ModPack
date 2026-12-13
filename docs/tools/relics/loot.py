from blocks import *
LOOT=DATA/'loot_tables/chests'
def uniform(low,high):
    return {'type':'minecraft:uniform','min':low,'max':high}
def item(name,high=1,low=1,weight=1):
    e={'type':'minecraft:item','name':ident(name),'weight':weight}
    if high>1:e['functions']=[dict(function='minecraft:set_count',count=uniform(low,high))]
    return e
def pool(*entries,rolls=1):
    return dict(rolls=rolls,entries=list(entries))
def rewards(stage):
    # Explicit core gems also work on the first open by a hopper (no player in the context).
    materials=['common','uncommon','rare','epic','mythic']
    gems=['ballast','guardian','slipstream','breach','combatant','lunar','solar','splendor']
    pools=[pool(item('slashblade:proudsoul',stage+1)),pool(
        item('apotheosis:'+materials[stage-1]+'_material',2,1,4),
        item('apotheosis:'+materials[stage]+'_material')),
        pool({'type':'apotheosis:random_gem','weight':1,'quality':0,
              'gems':['apotheosis:core/'+name for name in gems[:stage+4]],
              'min_rarity':'common','max_rarity':materials[stage-1]})]
    for p,key in zip(pools,['soul','salvage','gem']):p['name']='sdbf:relics/'+key
    return pools
def supply(name,stage,stock):
    entries=[item(s,4 if ':' not in s else 2,weight=3 if i<2 else 1) for i,s in enumerate(stock.split())]
    pools=[pool(*entries,rolls=uniform(2,4)),*rewards(stage)]
    if name=='mill':
        entry=item('tetra:scroll_rolled')
        entry['functions']=[dict(function='tetra:scroll',key='wood_expertise',intricate=False,material=1,
            ribbon='728b48',glyphs=[1,3,2,1],effects=['tetra:treatise/expertise/wood'])]
        pools.append(pool(entry))
    write(LOOT/'relics'/f'{name}.json',dict(type='minecraft:chest',pools=pools))
def refresh():
    for group,tier in [('world_tree',2),('world_tree_dungeons',2),('asteroid_belt',3)]:
        for path in (LOOT/group).glob('*.json'):
            if path.stem=='steel_soul_bundle':continue
            t=json.loads(path.read_text(encoding='utf8'))
            t['pools']=[p for p in t['pools'] if not p.get('name','').startswith('sdbf:relics/')]
            t['pools']+=rewards(tier)
            write(path,t)
    for name,stock in dict(amethyst_geode='amethyst_shard calcite amethyst_block spyglass',
            deep_dark_temple='bone charcoal book candle sculk',dinosaur='bone calcite bone_meal brush',
            knuckle_trap='magma_block gold_nugget bone flint',sulfide_huts='glow_berries glass_bottle moss_block glow_lichen').items():
        write(DATA/f'loot_tables/deep_realm_1/structures/{name}.json',dict(type='minecraft:chest',
            pools=[pool(*[item(i,1 if i in ('brush','echo_shard','spyglass') else 4) for i in stock.split()],rolls=uniform(2,3)),*rewards(1)]))
    for name,stock in dict(lab='redstone iron_ingot glass copper_ingot paper ae2:certus_quartz_crystal',
            apron='coal bread iron_nugget bucket',wither='bone soul_sand charcoal redstone',
            altar='amethyst_shard copper_ingot glow_ink_sac').items():supply(name,1,stock)

