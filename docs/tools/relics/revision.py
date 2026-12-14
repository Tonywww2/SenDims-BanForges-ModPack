"""Second expedition. Stable structure IDs resolve to versioned pieces on new terrain."""
from craft import MOON,MARS,terrain_edges
import temples, works, fringes, terminals, streets

TERRACES={
    'moon_port':MOON,'habitat':MOON,'field_lab':MOON,'farm':MOON,'oil':MOON,
    'mars_port':MARS,'polar':MARS,'brine':MARS,
    'mist':'ad_astra:venus_stone','mirror':'ad_astra:mercury_stone',
    'mill':'coarse_dirt','echo':'end_stone','parallax':'end_stone'
}

def revise(key,m,variant):
    if key in ('cloud','deep'):m=temples.hanging(key)
    elif key=='menril':m=temples.waterside(m)
    elif key=='gallery':m=works.mine(m,variant)
    elif key=='culture':m=works.greenhouse(m)
    elif key in ('oil','acid','brine'):m=works.extraction(m,key)
    elif key=='mill':m=works.sawmill(m)
    elif key in ('assay','ecology'):m=works.island_study(m,key)
    elif key=='data':m=works.empty_hall(m)
    elif key=='kiln':m=works.furnace(m)
    elif key in ('mist','mirror','winch'):m=works.fieldwork(m,key)
    elif key in ('echo','parallax'):m=fringes.observatory(key)
    elif key=='hive':m=fringes.apiary()
    elif key in ('moon_port','mars_port'):m=terminals.terminal(m,key=='mars_port')
    elif key in ('ring_port','reactor'):m=terminals.orbitals(m,key=='reactor')
    elif key in ('habitat','farm','field_lab','polar'):m=streets.borough(m,key)
    elif key=='fallout':m=streets.vault(m)
    elif key=='ring_habitat':m=streets.orbital_gardens(m)
    else:raise ValueError(key)
    if key in TERRACES:terrain_edges(m,TERRACES[key])
    m.clear_lids()
    return m

def anchors(m,site,origin=(0,0,0)):
    if site in ('surface','end'):
        return getattr(m,'landings',[])
    if site=='deep_mine':
        # Probe the outermost pier in each occupied 10×10 area, including the rail spurs
        # which can fall between the corners of a regular grid.
        positions={}
        for p,t in sorted(m.nbt.items()):
            if not str(t.get('metadata','')).startswith('down/'):continue
            x,y,z=p
            k=(x//10,z//10)
            a,b=positions.get(k,(0,0))
            if x*x+z*z>a*a+b*b:positions[k]=(x,z)
        return [[x,0,z] for x,z in positions.values()]
    if site in ('deep_cave','deep_temple','nether','hive'):
        # A wall may overlap a shelf, but even the last corner of a lab needs ground below it.
        # The legacy templates are saved in positive coordinates, relative to their own origins.
        return sorted([a-b for a,b in zip(p,origin)] for p,t in m.nbt.items()
                      if str(t.get('metadata','')).startswith('down/'))
    if site=='tree':
        if max(x for x,y,z in m.blocks)>45:
            return [[0,44,-52],[-50,19,0],[50,19,0],[0,18,-12],[0,11,52]]
        return [[0,11,0]]
    if site not in ('deep_roof','under','cloud','belt'):return []
    match='down/' if site=='belt' else 'up/'
    refs=sorted([a-b for a,b in zip(p,origin)] for p,t in m.nbt.items() if str(t.get('metadata','')).startswith(match))
    if not refs:raise ValueError('No anchor positions '+site)
    if site in ('deep_roof','cloud','under'):
        # Track the deepest point of each distinct roof instead of assuming a flat floor.
        extremities={}
        for p,(b,_) in m.blocks.items():
            x,y,z=[a-d for a,d in zip(p,origin)]
            if y>=-5 or b in ('air','minecraft:air','structure_block','structure_void'):continue
            k=(x//16,z//16)
            if k not in extremities or y<extremities[k][1]:extremities[k]=[x,y,z]
        refs.extend(sorted(extremities.values()))
    return refs
