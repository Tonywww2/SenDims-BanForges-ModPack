"""Partition the fixed urban silhouettes independently of the traversable Jigsaw pieces."""
from collections import defaultdict
from importlib import import_module

from blocks import Model

MODULES = {
    'well':('crystal',), 'port':('terminal',), 'tide':('pagoda',),
    'rain':('hospital',), 'wax':('honey',), 'ring':('orbits',), 'dock':('ship',),
}
Y_RANGE = {'well':(-1,57),'port':(-1,49),'tide':(-1,69),'rain':(-1,47),
           'wax':(-1,59),'ring':(-14,80),'dock':(-1,70)}


def pieces(s,model,mode):
    # The outer parts keep natural terrain in their empty spaces. Tight local bounds
    # keep a curved spire from allocating its full potential height in every column.
    groups = defaultdict(Model)
    low,high=Y_RANGE[s.site]
    for pt,key in model.blocks.items():
        name=key[0].split(':')[-1]
        if name in ('air','structure_void'):continue
        x,y,z=pt
        if abs(x)>s.bounds[0] or abs(z)>s.bounds[1] or x*x+z*z>s.radius**2 or not low<=y<=high:
            raise ValueError(('facade bounds',s.site,mode,pt,key))
        if mode!='normal' and abs(x-s.arena[0])<=24 and abs(z-s.arena[1])<=24 and -1<=y-s.podium*16<=30:
            raise ValueError(('arena intersection',s.site,mode,pt,key))
        if name.endswith(('_sign','_banner','_head')) or name in ('spawner','command_block','jigsaw'):
            raise ValueError(('unexpected facade block',pt,key))
        part=groups[(x//32,z//32)]
        part.blocks[pt]=key
        if pt in model.nbt:
            tag=model.nbt[pt]
            if name!='structure_block' or not str(tag.get('metadata','')).startswith(('down/','up/')):
                raise ValueError(('unexpected facade entity',pt,tag))
            part.nbt[pt]=tag
    for index,(_,part) in enumerate(sorted(groups.items())):
        x,y,z=zip(*part.blocks)
        yield index,part,(min(x),min(y),min(z)),(max(x),max(y),max(z))


def export(data,s,emit):
    frames=[]
    for module in MODULES[s.site]:
        models=import_module(module).build()
        if isinstance(models,Model):models={'always':models}
        for use,model in models.items():
            if not model:continue
            if use not in ('normal','challenge','always'):raise ValueError(use)
            for index,part,lo,hi in pieces(s,model,use):
                name=f'frame_{module}_{use}_{index:02d}'
                emit(data/'structures/mega'/s.site/(name+'.nbt'),part,lo,hi)
                frames.append(dict(template=f'sdbf:mega/{s.site}/{name}',min=lo,max=hi,use=use))
    return frames
