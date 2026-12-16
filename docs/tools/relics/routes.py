"""Local changes for imported sites on the Deep One and World Tree routes."""
from blocks import *
from loot import rewards
from zipfile import ZipFile

def hull(pack,element,ship):
    # A ship can start at either end. The second half follows the *embedded*
    # jigsaw pool, so both hull templates must point back to our local pool.
    name=element['location'].removeprefix('dungeons_arise:')
    source=pack.read(f'data/dungeons_arise/structures/{name}.nbt')
    tag=n.File.parse(io.BytesIO(gzip.decompress(source)))
    joint=f'dungeons_arise:aquatic/{ship}/{ship}_main'
    links=[b['nbt'] for b in tag['blocks'] if b.get('nbt',{}).get('pool')==joint]
    if len(links)!=1:
        raise ValueError(f'{name} has {len(links)} hull joints')
    links[0]['pool']=S('sdbf:relics/'+ship)
    target='relics/ii/hulls/'+name
    save(DATA/f'structures/{target}.nbt',tag)
    element['location']='sdbf:'+target

def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))
def weather(rules):
    return dict(processor_type='minecraft:rule',rules=[
        dict(location_predicate=dict(predicate_type='minecraft:always_true'),
             input_predicate=dict(predicate_type='minecraft:random_block_match',block=ident(before),probability=p),
             output_state=dict(Name=ident(after))) for before,after,p in rules])
def crew(path,mobs):
    t=read(path)
    t.setdefault('spawn_overrides',{})['monster']=dict(bounding_box='piece',spawns=[
        dict(type=ident(mob),weight=weight,minCount=1,maxCount=2) for mob,weight in mobs])
    write(path,t)
def cache(path,tier,stock):
    t=read(path)
    t['pools']=[p for p in t['pools'] if not p.get('name','').startswith('sdbf:relics/')]
    t['pools']+=[dict(name='sdbf:relics/local',rolls=1,entries=[dict(type='minecraft:item',name=ident(k)) for k in stock])]
    t['pools']+=rewards(tier)
    write(path,t)
def routes():
    # Only the SDBF aliases point at these hull pools. Original IDs and all spawner pools stay intact.
    with ZipFile(next((PROJECT/'mods').glob('DungeonsArise-*.jar'))) as pack:
        for index,(ship,spacing,changes,mobs) in enumerate([
            ('illager_corsair',48,[('spruce_planks',WOOD,.36),('purple_wool','cyan_wool',1.),
                ('purple_terracotta','cyan_terracotta',1.),('white_wool','light_blue_wool',.86)],[('pillager',5),('vindicator',1)]),
            ('illager_galley',50,[('oak_planks',WOOD,.23),('purple_wool','yellow_wool',1.),
                ('white_wool','green_wool',.91)],[('vindicator',4),('pillager',2)]),
            ('undead_pirate_ship',64,[('spruce_planks',RUST,.09),('red_wool','light_blue_wool',.8),
                ('black_wool','gray_wool',.14),('black_terracotta','dark_prismarine',.42)],[('drowned',6),('skeleton',2)])
        ]):
            base='sdbf:relics/'+ship
            t=json.loads(pack.read(f'data/dungeons_arise/worldgen/template_pool/aquatic/{ship}/{ship}_main.json'))
            t['name']=base
            for entry in t['elements']:
                e=entry['element']
                hull(pack,e,ship)
                if e.get('processors')=='minecraft:empty':e['processors']=base
            write(DATA/f'worldgen/template_pool/relics/{ship}.json',t)
            processors=[weather(changes)]
            if ship=='illager_galley':
                processors.append(dict(processor_type='slashblade_sendims:station_rotation'))
            write(DATA/f'worldgen/processor_list/relics/{ship}.json',dict(processors=processors))
            f=DATA/f'worldgen/structure/{ship}.json'
            doc=read(f)
            doc['start_pool']=base
            write(f,doc)
            crew(f,mobs)
            f=DATA/('worldgen/structure_set/'+['tree_structure_1','tree_structure_2','tree_structures_3'][index]+'.json')
            doc=read(f)
            doc['placement']['spacing']=spacing
            doc['placement']['exclusion_zone']=dict(other_set='sdbf:relics/menril',chunk_count=8)
            write(f,doc)
            cache(DATA.parent/f'dungeons_arise/loot_tables/chests/{ship}/{ship}_treasure.json',2,
                  ['integrateddynamics:menril_berries','integrateddynamics:crystalized_menril_chunk','paper'])
    cave=DATA.parent/'cavernous'
    for key,spacing,rules,enemy,table,stock in [
        ('thermal_plant',31,[('cracked_stone_bricks',RUST,.45),('smooth_stone',STEEL,.28)],'husk','thermal_plant/treasure_room',['coal','raw_iron']),
        ('dungeon',17,[('cobblestone','cobbled_deepslate',.37)],'confluence:short_bones','dungeon/main_room',['bone','coal']),
        ('husk_spawner',19,[('mud_bricks','packed_mud',.20)],'husk','husk_spawner/barrel',['sandstone','clay_ball']),
        ('sandstone_temple',23,[('red_wool','orange_terracotta',.5),('raw_gold_block','cut_sandstone',.8)],'silverfish','sandstone_temple/treasure_room',['gold_nugget','clay_ball']),
        ('overgrown_temple',22,[('cracked_stone_bricks','mossy_stone_bricks',.35),('raw_gold_block','moss_block',.8)],'spider','overgrown_temple/special_barrel',['glow_berries','vine']),
        ('lush_village',26,[('mossy_stone_bricks','mud_bricks',.22)],None,'village/library',['paper','glow_berries']),
        ('stone_village',26,[('cobblestone','polished_deepslate',.16)],None,'village/toolsmith',['flint','raw_iron'])
    ]:
        f=cave/f'worldgen/processor_list/{key}.json'
        t=read(f)
        rule=weather(rules)
        if rule not in t['processors']:
            t['processors'].append(rule)
            write(f,t)
        if enemy:crew(cave/f'worldgen/structure/{key}.json',[(enemy,5)])
        f=cave/f'worldgen/structure_set/{key}.json'
        t=read(f)
        t['placement']['spacing']=spacing
        write(f,t)
        cache(cave/f'loot_tables/{table}.json',1,stock)
if __name__=='__main__':routes()
