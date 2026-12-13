"""Inlays in the public parts of seven existing cave sites. Keep the imported puzzle geometry."""
from craft import *

HALLS={
    'thermal_plant':('thermal_plant',[6,19],STEEL,BRASS),
    'dungeon/start':('dungeon',[0],TILE,'chiseled_deepslate'),
    'husk_spawner':('husk_spawner',[1,6],'cut_sandstone','jungle_planks'),
    'sandstone_temple':('sandstone_temple',[9],'smooth_sandstone','orange_terracotta'),
    'overgrown_temple':('overgrown_temple',[0,4],'mossy_stone_bricks','chiseled_stone_bricks'),
    'village/lush/start':('lush_village',[0],WOOD,'mud_bricks'),
    'village/stone/start':('stone_village',[0],FLOOR,'polished_deepslate')
}
PAVERS=set('polished_blackstone_bricks polished_deepslate deepslate_bricks jungle_planks mud_bricks packed_mud cut_sandstone mossy_cobblestone cobblestone mossy_stone_bricks moss_block spruce_planks stone_bricks polished_andesite'.split())

def pave(p,out,details):
    key,levels,inlay,trim=details
    t=n.load(p)
    rows={tuple(map(int,row['pos'])):row for row in t['blocks']}
    old=[str(s['Name']).removeprefix('minecraft:') for s in t['palette']]
    blocks={v:old[row['state']] for v,row in rows.items()}
    pal={}
    def change(pos,block_name,props=()):
        row=rows[pos]
        if 'nbt' in row:raise ValueError((key,pos))
        if (block_name,props)not in pal:
            pal[block_name,props]=I(len(t['palette']))
            t['palette'].append(state(block_name,props))
        row['state']=pal[block_name,props]
    # No edits to stairs, joints, redstone supports, fluids or block entities. Preserve all ports.
    def eligible(p):
        x,y,z=p
        if blocks[p] not in PAVERS or y not in levels or 'nbt' in rows[p]:return False
        if any(blocks.get((x,y+i,z))!='air' for i in (1,2)):return False
        for i,j in [(0,0),(1,0),(0,1),(-1,0),(0,-1)]:
            for h in (-1,0,1):
                b=blocks.get((x+i,y+h,z+j),'')
                if any(k in b for k in ('jigsaw','piston','redstone','observer','wire','repeater','suspicious','trapdoor','pressure_plate','tnt','tripwire')):return False
        return True
    w,h,d=map(int,t['size'])
    places=sorted(v for v in blocks if eligible(v))
    for x,y,z in places:
        dx,dz=abs(x-w//2),abs(z-d//2)
        if key=='thermal_plant':
            if (x%11==4 or z%11==7):change((x,y,z),trim if (x+z)%5 in (1,2) else inlay)
            elif (x*53+z*17+y)%53==2:change((x,y,z),RUST)
        elif key=='husk_spawner':
            if x%3==2 and y==1:change((x,y,z),inlay)
            if z%3==0 and y==6:change((x,y,z),trim)
        elif key=='overgrown_temple':
            if (x+z)%7==0 or (x-z)%7==0:change((x,y,z),trim if x%3==0 else inlay)
        elif key=='sandstone_temple':
            if dx+dz in (4,5,8):change((x,y,z),trim if dx+dz==5 else inlay)
        else:
            if max(dx,dz)==3 or dx==dz and dx<3:change((x,y,z),trim if dx==dz else inlay)
    save(out,t)

def quarries():
    # Only the village centres are repaved. Their meeting bells and the
    # original libraries' empty job-site lecterns still belong to villagers.
    cave=DATA.parent/'cavernous'
    for pool,details in HALLS.items():
        p=cave/f'worldgen/template_pool/{pool}.json'
        t=json.loads(p.read_text(encoding='utf8'))
        for member in t['elements']:
            obj=member['element']
            if 'location' not in obj:continue
            old=obj['location'].split(':')[1].removeprefix('relics/ii/caves/')
            new='relics/ii/caves/'+old
            pave(cave/f'structures/{old}.nbt',DATA/f'structures/{new}.nbt',details)
            obj['location']='sdbf:'+new
        write(p,t)
