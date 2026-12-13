"""Re-fit existing multi-piece districts without changing their portals, membranes or puzzle markers."""
from blocks import *
from collections import Counter

# Material used for wayfinding in deck inlays, workshop under the exhibit and its sample.
STATIONS={
    'research':('cyan_terracotta','lectern','amethyst_block'),
    'mining':('yellow_terracotta','stonecutter','raw_iron_block'),
    'habitation':('green_terracotta','crafting_table','melon'),
    'canopy_village':(WOOD,'loom','hay_block'),
    'hollow_heart_corridors':(RUST,'smithing_table',BEAM),
    'sunken_root_observatory':(BLUE,'cartography_table','prismarine'),
    'broken_vine_bridge':('spruce_planks','crafting_table','spruce_planks'),
    'canopy_lookout':('spruce_planks','cartography_table','bookshelf'),
    'old_reed_landing':('stripped_spruce_wood','loom','hay_block'),
    'resin_collection_station':(BLUE,'crafting_table','integrateddynamics:crystalized_menril_block'),
    'root_shrine':('chiseled_stone_bricks','chiseled_stone_bricks','moss_block'),
    'submerged_sampling_capsule':(BLUE,'cartography_table','prismarine')
}
FLOORS={STEEL,WOOD,'biomemakeover:ancient_oak_planks','twilightforest:underbrick','twilightforest:mossy_underbrick',
        'ad_astra:iron_panel','chisel:tiles_small/white_concrete',BLUE}
def decorate(path):
    t=n.load(path)
    if t.get('SDBF_Refit'):return
    key=path.parent.name
    trim,bench,sample=STATIONS[key]
    rows={tuple(map(int,b['pos'])):b for b in t['blocks']}
    def current(p):
        return str(t['palette'][rows[p]['state']]['Name']) if p in rows else ''
    cache={}
    def change(p,name):
        if name not in cache:
            cache[name]=I(len(t['palette']))
            t['palette'].append(state(name,()))
        rows[p]['state']=cache[name]
    for pos,b in rows.items():
        tag=b.get('nbt',{})
        if 'SpawnData' in tag:
            # Small squads in already cramped rooms; preserve the authored loadouts and scaling.
            tag['SpawnCount']=n.Short(2 if key!='canopy_village' else 3)
            tag['MaxNearbyEntities']=n.Short(6)
            tag['RequiredPlayerRange']=n.Short(12)
        if 'LootTable' not in tag or current(pos)!='minecraft:chest':continue
        x,y,z=pos
        # Tie the equipment bench to a wall, outside a three-block-wide central lane.
        w,h,d=map(int,t['size'])
        candidates=[]
        for u in range(max(1,x-6),min(w-1,x+7)):
            for v in range(max(1,z-6),min(d-1,z+7)):
                if current((u,y-1,v)) not in FLOORS:continue
                if min(abs(w//2-u),abs(d//2-v))<2:continue
                if not all(current((u,y+k,v))=='minecraft:air' for k in (0,1)):continue
                if not 2<abs(u-x)+abs(v-z)<8:continue
                adjacent=[current((u+i,y,v+j)) for i,j in [(1,0),(-1,0),(0,1),(0,-1)]]
                if adjacent.count('minecraft:air')>=3 and any(s in FLOORS or s in [BEAM,'ad_astra:steel_plating'] for s in adjacent):
                    candidates.append((u,v))
        if candidates:
            u,v=candidates[0]
            change((u,y,v),bench)
            change((u,y+1,v),sample)
        for u in range(x-5,x+6):
            for v in range(z-5,z+6):
                q=(u,y-1,v)
                if (u==x or v==z or max(abs(u-x),abs(v-z))==2) and current(q) in FLOORS:
                    change(q,trim)
    t['SDBF_Refit']=I(1)
    save(path,t)

def districts():
    for pattern in ('asteroid_belt/*/core*.nbt','world_tree_dungeons/*/core_*.nbt','world_tree/*/*.nbt'):
        for path in (DATA/'structures').glob(pattern):decorate(path)
    for path in (DATA/'worldgen/structure').glob('*/*.json'):
        if path.parent.name not in ('world_tree','world_tree_dungeons','asteroid_belt'):continue
        doc=json.loads(path.read_text())
        key=path.stem
        mobs={'research_base':['ad_astra:star_crawler'],'mining_base':['ad_astra:star_crawler','stray'],
              'habitation_base':['ad_astra:corrupted_lunarian'],'sunken_root_observatory':['drowned'],
              'canopy_village':['spider','skeleton'],'hollow_heart_corridors':['cave_spider','zombie'],
              'resin_collection_station':['spider'],'canopy_lookout':['skeleton'],'broken_vine_bridge':['spider'],
              'root_shrine':['husk'],'old_reed_landing':['drowned'],'submerged_sampling_capsule':['drowned']}[key]
        doc['spawn_overrides']={'monster':{'bounding_box':'piece','spawns':[
            dict(type=ident(mob),weight=5,minCount=1,maxCount=2) for mob in mobs]}}
        write(path,doc)
    for name,spacing in {'asteroid_bases':30,'world_tree/land':17,'world_tree/crown':17,'world_tree/water':16,
                         'world_tree_dungeons/canopy_village':30,'world_tree_dungeons/hollow_heart_corridors':39,
                         'world_tree_dungeons/sunken_root_observatory':42}.items():
        path=DATA/f'worldgen/structure_set/{name}.json'
        doc=json.loads(path.read_text())
        doc['placement']['spacing']=spacing
        if name=='asteroid_bases':
            for entry in doc['structures']:
                entry['weight']=3 if entry['structure'].endswith('mining_base') else 1
        write(path,doc)

