from blocks import PROJECT
from sanctuaries import *
from outposts import *
from loot import supply,refresh
from legacy import refit
from routes import routes
from districts import districts
from colonies import campus,suspended,ring_homes,expand_belt
from monuments import airport,courtyard,dockyard,emit
from revision import revise,anchors
from heritage import conservation
from treewalk import treewalk
from quarries import quarries
from equipment import install as install_equipment
import sys

def biomes(domain,ids):
    return [domain+':'+s for s in ids.split()]
DEEP='#sdbf:in_deep_realm_1'
DEEP_GROUP='deep_realm_1/sites'
DEEP_SPACING=17
DEEP_NEW={'gallery','culture','deep','acid'}

def deep_sites():
    # One weighted draw with vanilla retries for unsuitable terrain. Keep each
    # structure ID intact for quests, maps and /locate, including the old lab.
    weights={
        'sdbf:relics/gallery':18, 'sdbf:relics/culture':7,
        'sdbf:relics/deep':6, 'sdbf:relics/acid':7,
        'sdbf:ae_lab':6, 'sdbf:apron_1':14, 'sdbf:broken_wither':7,
        'sdbf:deep_realm_1/amethyst_altar':12, 'sdbf:deep_realm_1/amethyst_geode':13,
        'sdbf:deep_realm_1/deep_dark_temple':48, 'sdbf:deep_realm_1/dinosaur':10,
        'sdbf:deep_realm_1/knuckle_trap':12, 'sdbf:deep_realm_1/sulfide_huts':9,
        'cavernous:dungeon':10, 'cavernous:husk_spawner':10,
        'cavernous:stone_village':9, 'cavernous:lush_village':9,
        'cavernous:sandstone_temple':10, 'cavernous:thermal_plant':9,
        'confluence:queen_bee_hive':12, 'cataclysm:ancient_factory':2,
        'dungeons_arise:plague_asylum':3,
    }
    write(DATA/f'worldgen/structure_set/{DEEP_GROUP}.json',dict(
        structures=[dict(structure=k,weight=v) for k,v in weights.items()],
        placement=dict(type='minecraft:random_spread',spacing=DEEP_SPACING,
                       separation=14,salt=121226010,
                       exclusion_zone=dict(other_set='sdbf:deep_realm_1/dungeon',chunk_count=16))))
MOON=['ad_astra:lunar_wastelands']
MOON_SCALE=8
MARS=biomes('ad_astra','martian_canyon_creek martian_polar_caps martian_wastelands')
CLOUD='#aether:is_aether'
TREE='#sdbf:world_tree_sea'
RING=biomes('slashblade_sendims','outer_sparse_ring transition_wall_ring base_ring high_density_ring inner_sparse_ring inner_fading_ring')
WOODLAND=biomes('twilightforest','forest dense_forest enchanted_forest firefly_forest mushroom_forest dense_mushroom_forest snowy_forest oak_savannah spooky_forest')
UNDER=sorted({b['biome'] for b in json.loads((PROJECT/'kubejs/data/undergarden/dimension/undergarden.json').read_text())['generator']['biome_source']['biomes']})
records=[]
SETTLEMENTS={'habitat','field_lab','farm','polar','fallout','ring_habitat'}
old_rows={}
# Check nearby start cells without loading another chunk. Leave the original sets and their
# salts intact. A site can decline its own placement, never modify a neighbour's template.
def lunar_buffers(tower,dungeon,village):
    return [('ad_astra:lunar_tower',tower),('ad_astra:moon_dungeon',dungeon),('ad_astra:lunarian_village',village)]

def martian_buffers(radius):
    return [('ad_astra:mars_temple',radius),('dungeons_arise:major_structures',radius)]

BUFFERS={
    'mill':[('confluence:ice_thorn',3)],
    'oil':[('relics/lunar_bases',6),*lunar_buffers(3,3,4)],
    'moon_port':lunar_buffers(8,8,8),
    **{key:lunar_buffers(5,6,6) for key in ('habitat','field_lab','farm')},
    'brine':[('relics/polar',6),*martian_buffers(4)],
    'polar':martian_buffers(6),'mars_port':martian_buffers(8),
    'data':[('world_tree/water',3),('world_tree/land',2)],
    'ring_habitat':[('relics/reactor',8)],
    'winch':[('asteroid_bases',4)]
}
def register(key,title,site,scope,spacing,tier,stock,models,group=None):
    if old_rows and key not in SETTLEMENTS:
        records.append(old_rows[key])
        return
    mid='relics/'+key
    ids=[]
    for v,m in enumerate(models):
        # Existing starts keep loading the original single-piece templates.
        m=revise(key,m,v)
        name=f'relics/ii/{key}'+(f'_{v}' if len(models)>1 else '')
        anchor,size,parts=emit(m,name)
        ties=anchors(m,site)
        if ties:parts['ties']=ties
        if key=='mill':parts['landmark_clearance']=6
        if key in ('ecology','assay'):parts['bottom_clearance']=12
        if key in BUFFERS:
            parts['buffers']=[dict(set=k if ':' in k else 'sdbf:'+k,radius=r) for k,r in BUFFERS[key]]
        if ids and anchor!=deck:raise ValueError('deck mismatch')
        deck=anchor
        ids.append('sdbf:'+name)
    supply(key,tier,stock)
    write(DATA/f'worldgen/structure/{mid}.json',dict(type='slashblade_sendims:relic_site',site=site,deck=deck,
        templates=ids,**parts,step='top_layer_modification',biomes=scope,spawn_overrides={},terrain_adaptation='none'))
    boxes=[b['LootTable'] for b in m.nbt.values() if 'LootTable' in b]
    guards=[str(b['metadata'])[6:] for b in m.nbt.values() if str(b.get('metadata','')).startswith('guard/')]
    records.append(dict(key=key,title=title,id='sdbf:'+mid,group=group or key,site=site,spacing=spacing,
        size=size,boxes=len(boxes),guards=guards,templates=ids,stock=stock,tier=tier))
    records[-1]['pieces']=1+len(parts.get('wings',[]))
    if hasattr(m,'berths'):records[-1]['berths']=m.berths
    print(key,size,len(boxes),len(guards),flush=True)

def generate(colonies_only=False):
    records.clear()
    old_rows.clear()
    if colonies_only:
        old_rows.update((r['key'],r) for r in json.loads((DOC/'sites.json').read_text(encoding='utf8')))
    register('gallery','古文明矿道','deep_mine',DEEP,DEEP_SPACING,1,'raw_iron raw_copper coal torch rail',[gallery(),gallery(1)],DEEP_GROUP)
    register('culture','赛特斯石英培养所','deep_cave',DEEP,DEEP_SPACING,1,'ae2:certus_quartz_crystal copper_ingot bone_meal glass',[culture()],DEEP_GROUP)
    register('deep','悬溟观','deep_roof',DEEP,DEEP_SPACING,1,'amethyst_shard paper glow_ink_sac copper_ingot',[shrine('deep')],DEEP_GROUP)
    register('acid','硫酸收集站','deep_acid',DEEP,DEEP_SPACING,1,'coal glass_bottle bucket iron_ingot',[rig('acid')],DEEP_GROUP)
    register('mill','古文明伐木场','surface',WOODLAND,27,1,'twilightforest:canopy_log spruce_log string apple',[logging()])
    register('cloud','栖云观','cloud',CLOUD,29,1,'aether:ambrosium_shard aether:skyroot_planks feather paper',[shrine('cloud')])
    register('ecology','云下物候站','cloud',CLOUD,19,1,'aether:blue_berry aether:skyroot_sapling apple bread feather',[aerial('ecology')],'cloud_stations')
    register('assay','浮岛勘价站','cloud',CLOUD,19,1,'aether:ambrosium_shard aether:holystone aether:zanite_gemstone bread',[aerial('assay')],'cloud_stations')
    register('oil','月面油井','surface',MOON,25*MOON_SCALE,2,'coal iron_ingot bucket ad_astra:moon_stone',[rig('oil')])
    register('moon_port','月面大空港','surface',MOON,59*MOON_SCALE,2,'iron_ingot paper redstone ad_astra:steel_ingot dried_kelp',[airport()])
    for name,title,stock in [('habitat','月面居住区','bread baked_potato white_wool apple'),('field_lab','月面科研基地','glass redstone amethyst_shard ad_astra:moon_stone'),('farm','月面种植基地','potato pumpkin_seeds melon_seeds wheat bone_meal')]:
        register(name,title,'surface',MOON,20*MOON_SCALE,2,stock,[campus(name)],'lunar_bases')
    register('kiln','玄武熔炼窑','nether','#minecraft:is_nether',27,2,'quartz gold_nugget magma_cream basalt charcoal',[outpost('kiln')])
    register('brine','火星卤冰井','surface',MARS,25,2,'ice bucket raw_iron ad_astra:mars_stone',[rig('brine')])
    register('mars_port','赤沙货运港','surface',MARS,50,2,'ad_astra:steel_ingot redstone iron_ingot glass',[airport(True)])
    register('polar','火星冻土站','surface',MARS,23,2,'packed_ice ad_astra:mars_stone charcoal iron_ingot',[campus('polar')])
    register('menril','门瑞欧寺','tree',TREE,22,2,'integrateddynamics:menril_berries integrateddynamics:crystalized_menril_chunk paper lapis_lazuli',[courtyard()])
    register('data','门瑞欧数据中心','tree',TREE,24,2,'redstone copper_ingot integrateddynamics:crystalized_menril_chunk paper',[data_hall()])
    register('mist','金星雾滴塔','surface',biomes('ad_astra','infernal_venus_barrens venus_wastelands'),24,2,'glass_bottle ad_astra:venus_stone iron_ingot quartz',[outpost('mist')])
    register('mirror','水星追光阵列','surface',['ad_astra:mercury_deltas'],24,2,'glass quartz copper_ingot ad_astra:mercury_stone',[outpost('mirror')])
    register('fallout','深园穹下监测基地','under',UNDER,24,3,'undergarden:raw_cloggrum undergarden:gloomgourd_seeds glass_bottle charcoal',[suspended()])
    register('echo','外岛回声仪','end',biomes('minecraft','end_midlands end_highlands end_barrens'),20,3,'chorus_fruit end_stone popped_chorus_fruit obsidian',[outpost('echo')])
    register('winch','采矿绞盘站','belt','#sdbf:has_structure/asteroid_bases',13,3,'raw_iron raw_copper nuclearcraft:boron_ingot coal',[outpost('winch')])
    register('ring_port','环带立体空港','ring',RING,40,3,'ad_astra:steel_ingot ad_astra:desh_ingot packed_ice iron_ingot',[dockyard(False)])
    register('reactor','环带核电站','ring',RING,47,3,'nuclearcraft:boron_ingot nuclearcraft:graphite_ingot nuclearcraft:lead_ingot packed_ice',[dockyard(True)])
    register('hive','蜂粉转运栈','hive','#the_bumblezone:the_bumblezone',20,4,'the_bumblezone:pollen_puff honey_bottle honeycomb the_bumblezone:honey_crystal_shards',[outpost('hive')])
    register('parallax','里末地视差仪','end',biomes('sdbf','inside_the_end/end_midlands inside_the_end/end_highlands inside_the_end/end_barrens'),19,4,'popped_chorus_fruit obsidian purple_stained_glass ender_pearl',[outpost('parallax')])
    register('ring_habitat','环带立体居住站','ring',RING,34,3,'dried_kelp bread white_wool glass ad_astra:steel_ingot',[ring_homes()])
    exclusions={'ring_habitat':('ring_port',8),'lunar_bases':('moon_port',12),'oil':('moon_port',10),'polar':('mars_port',10),
                'brine':('mars_port',9),'data':('menril',6),'reactor':('ring_port',8),
                'cloud_stations':('cloud',3)}
    # Preserve the original 25 random-spread salts when adding new settlement sets.
    groups=sorted(({r['group'] for r in records}-{'ring_habitat',DEEP_GROUP})|DEEP_NEW)+['ring_habitat']
    for index,group in enumerate(groups):
        if group in DEEP_NEW:continue
        rows=[r for r in records if r['group']==group]
        if colonies_only and rows[0]['key'] not in SETTLEMENTS:continue
        spacing=rows[0]['spacing']
        placement=dict(type='minecraft:random_spread',spacing=spacing,separation=spacing//2,salt=121226001+index)
        if group in exclusions:
            other,radius=exclusions[group]
            placement['exclusion_zone']=dict(other_set='sdbf:relics/'+other,chunk_count=radius)
        write(DATA/f'worldgen/structure_set/relics/{group}.json',dict(structures=[
            dict(structure=r['id'],weight=1) for r in rows],placement=placement))
    lang=ROOT/'kubejs/assets/sdbf/lang/zh_cn.json'
    # The pack also keeps unrelated translations in this namespace.
    source=lang if lang.exists() else PROJECT/'kubejs/assets/sdbf/lang/zh_cn.json'
    names=json.loads(source.read_text(encoding='utf8')) if source.exists() else {}
    names.update({'structure.'+r['id'].replace(':','.'):r['title'] for r in records})
    lang.parent.mkdir(parents=True,exist_ok=True)
    lang.write_text(json.dumps(names,indent=4,ensure_ascii=False)+'\n',encoding='utf8')
    write(DOC/'sites.json',records)
    expand_belt()
    if colonies_only:
        install_equipment(SETTLEMENTS)
        return
    deep_sites()
    refresh()
    refit()
    conservation()
    districts()
    treewalk()
    quarries()
    routes()
    install_equipment()
    # Reapply the Jigsaw overlay last. The base pass writes shared structure sets and
    # the historical moon_port identifier, both needed as inputs by the giant variants.
    import subprocess
    subprocess.run([sys.executable,'-B',str(PROJECT/'docs/tools/megastructures/assemble.py'),
                    '--out',str(ROOT)],check=True)
if __name__=='__main__':generate('--colonies' in sys.argv)
