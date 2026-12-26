"""Compile only walkable routing graphs. Minecraft chooses the actual pieces from Jigsaw pools."""
from collections import defaultdict, deque, Counter
from dataclasses import dataclass
from random import Random
from itertools import product
import hashlib


@dataclass(frozen=True)
class Site:
    site: str
    old: str
    divisor: int
    radius: int
    bounds: tuple
    count: tuple
    length: tuple
    boss: tuple
    chance: int
    main: bool
    levels: tuple
    podium: int
    arena: tuple
    ground: int = 0
    tier: int = 2


SITES = {
    s.site:s for s in (
        Site('well','culture',7,80,(76,63,59),(13,18),(7,9),('apoth',),20,False,(2,1,0),0,(0,0),0,1),
        Site('port','moon_port',1,128,(119,100,51),(21,29),(10,13),('cataclysm:the_harbinger',),25,False,(1,0,1,2),1,(0,-60),16),
        Site('tide','menril',4,96,(91,82,71),(17,24),(9,12),('slashblade_sendims:twilight_blade_warden',),45,True,(0,1,2),2,(0,0)),
        Site('rain','fallout',5,88,(83,64,49),(15,21),(8,11),('block_factorys_bosses:underworld_knight',),30,False,(0,1,2),1,(0,0),0,3),
        Site('wax','hive',5,104,(96,88,61),(18,25),(9,12),('confluence:queen_bee',),40,True,(0,1,2),1,(0,0),0,4),
        Site('ring','reactor',3,120,(115,79,97),(20,28),(11,14),('undergarden:forgotten_guardian',),35,False,(0,1,2,3),1,(0,0),0,3),
        Site('dock','',1,112,(108,73,73),(22,30),(11,15),('final_samurai:samurai','cataclysm:ender_guardian'),50,True,(1,0,1,2),1,(0,0),16,4)
    )
}
STEP = ((0,-30),(30,0),(0,30),(-30,0))
# Layouts contain no rooms, furnishings, enemies or loot. Each port is backed by an actual template.
def shift(p,d):
    dx,dz = STEP[d]
    return p[0]+dx, p[1]+dz, p[2]


def inside(s,x,z):
    return abs(x)<=s.bounds[0] and abs(z)<=s.bounds[1] and x*x+z*z<=s.radius*s.radius


def lattice(s):
    points=set()
    ax,az=s.arena
    for x,z in product(range(-105,106,30),repeat=2):
        if abs(x-ax)<30 and abs(z-az)<30:
            continue
        if s.site=='port' and z>-15:continue
        if s.site in ('ring','dock','tide') and abs(x)>75:continue
        if s.site=='ring' and abs(z)>45:continue
        if not inside(s,abs(x)+11,abs(z)+11):continue
        for lev in range(max(s.levels)+1):
            points.add((x,z,lev))
    return points


def entries(s,cells,level):
    gates=[]
    for p in sorted(cells):
        x,z,l=p
        if l!=level:continue
        for d,(dx,dz) in enumerate(STEP):
            if shift(p,d) in cells or dx*x+dz*z<=0:continue
            if any((x+dx*t,z+dz*t,l) in cells for t in range(2,8)):continue
            if arena_dir(s,p) is not None:continue
            if s.site=='dock' and d not in (0,2):continue
            if not inside(s,abs(x)+ (18 if dx else 5),abs(z)+(18 if dz else 5)):continue
            gates.append((p,d))
    return gates


def arena_dir(s,p):
    x,z,lev=p
    if lev!=s.podium:return None
    x-=s.arena[0];z-=s.arena[1]
    if abs(x)==15 and abs(z)==45:return 0 if z>0 else 2
    if abs(x)==45 and abs(z)==15:return 3 if x>0 else 1
    return None


def paths(cells,a,r):
    options=[shift(a,d) for d in range(4) if shift(a,d) in cells]
    r.shuffle(options)
    return options


def walk(s,cells,r,boss,style):
    levels=list(s.levels)
    if s.site=='ring' and style==1: levels.reverse()
    if s.site=='well' and style==2: levels=[2,1,0,1,0]
    if s.site=='wax' and style==2: levels=[0,1,2,1]
    if s.site in ('dock','port') and style==2: levels=[1,2,1,0]
    if boss and s.main and levels[-1]!=s.podium:
        if abs(levels[-1]-s.podium)==1:levels.append(s.podium)
        else:return
    a,gate=r.choice(entries(s,cells,levels[0]))
    # Normal rooms per storey. A folded stair uses an extra pair of cells.
    n=r.randint(*s.length)-int(boss and s.main)
    lengths=[1]*len(levels)
    if n-len(lengths)>=2:
        lengths[0]+=1;lengths[-1]+=1
    for i in range(n-sum(lengths)):
        lengths[r.randrange(len(lengths))]+=1
    plan=[]
    for i,(l,c) in enumerate(zip(levels,lengths)):
        if i:plan.extend([(levels[i-1],True),(l,True)])
        plan.extend([(l,False)]*c)
    visited={a};route=[a];left=145
    def visit(i):
        nonlocal left
        left-=1
        if left<0:return False
        if i==len(plan):
            return not (boss and s.main) or arena_dir(s,route[-1]) is not None
        p=route[-1]
        lev,stair=plan[i]
        opts=[(p[0],p[1],lev)] if lev!=p[2] else paths(cells,p,r)
        if i>=2 and lev==p[2] and route[-2][2]==lev:
            last=route[-2]
            def straight(v):
                return (p[0]*2==last[0]+v[0] and p[1]*2==last[1]+v[1])
            if style!=2:opts.sort(key=straight,reverse=style==0)
        for v in opts:
            if v in visited or v not in cells:continue
            if stair and lev==p[2] and (*v[:2],plan[i+1][0]) in visited:continue
            visited.add(v);route.append(v)
            if visit(i+1):return True
            visited.remove(v);route.pop()
        return False
    if not visit(1):return
    stairs={route[i] for i,k in enumerate(plan) if k[1]}
    return gate,route,stairs


def layout(s,r,cells,boss,style):
    answer=walk(s,cells,r,boss,style)
    if not answer:return
    gate,route,stairs=answer
    main=[p for p in route if p not in stairs]
    edges=list(zip(route,route[1:]))
    # Two routes through a wing and a distinct locked return, always on stable floors.
    used=set(route);extra=[];aux=[]
    limit=r.randint(*s.count)-int(boss)
    def append(path):
        for a,b in zip(path,path[1:]):
            if a[2]!=b[2]:stairs.update((a,b))
        for p in path:
            if p not in used:
                (aux if p in stairs else extra).append(p);used.add(p)
        edges.extend(zip(path,path[1:]))
    def cross_storey():
        # Narrow ring layouts have no planar squares. Put a second stair in an unused
        # bay, connecting two independently walkable approaches on adjacent decks.
        result=[]
        reaches={}
        for p in route:
            queue=deque([[p]]);seen={p}
            while queue:
                road=queue.popleft()
                if len(road)>4:continue
                for v in paths(cells,road[-1],r):
                    if v in used or v in seen:continue
                    seen.add(v)
                    part=road+[v];queue.append(part)
                    for other in reaches.get(v[:2],()):
                        if abs(other[-1][2]-v[2])==1 and len(part)+len(other)>=5:
                            result.append(part+other[::-1])
                    reaches.setdefault(v[:2],[]).append(part)
        if not result:return None
        r.shuffle(result)
        result.sort(key=lambda e:len(e)-(route.index(e[0])-route.index(e[-1])))
        return r.choice(result[:3])
    arms=[]
    for i,p in enumerate(route):
        for j in range(i+1,len(route)):
            q=route[j]
            if p[2]!=q[2]:continue
            if p in stairs and q in stairs:continue
            if abs(p[0]-q[0])+abs(p[1]-q[1])==30:
                for t in range(4):
                    u=shift(p,t);v=shift(q,t)
                    if u in cells and v in cells and u not in used and v not in used:
                        arms.append([p,u,v,q])
            if abs(p[0]-q[0])==abs(p[1]-q[1])==30 and j>2+i:
                for mid in ((p[0],q[1],p[2]),(q[0],p[1],p[2])):
                    if mid in cells and mid not in used:arms.append([p,mid,q])
    r.shuffle(arms)
    if style==1:arms.sort(key=lambda a:route.index(a[0])-route.index(a[-1]))
    branch=arms[0] if arms else cross_storey()
    if not branch:return
    append(branch)
    # A shutter with the handle on the far side. No required node may be behind it.
    def shortcuts():
        variants=[]
        for i,p in enumerate(route):
            if p in stairs:continue
            for j in range(i+3,len(route)):
                q=route[j]
                if q in stairs or p[2]!=q[2]:continue
                if q in paths(cells,p,r):
                    variants.append((j-i,[q,p]))
                for u in paths(cells,p,r):
                    if u in used:continue
                    if q in paths(cells,u,r):
                        variants.append((j-i,[q,u,p]))
        return variants
    choices=shortcuts()
    if choices:
        r.shuffle(choices)
        chain=max(choices,key=lambda a:a[0])[1]
        append(chain)
        latch=chain[-2:]
    else:
        # The return can enter the rear of a side gallery and reconnect at the fork.
        branch=[]
        for i,p in enumerate(route):
            if p in stairs:continue
            for j,q in enumerate(route[i+1:],i+1):
                if q in stairs or p[2]!=q[2]:continue
                for d in range(4):
                    u,v=shift(p,d),shift(q,d)
                    if u not in cells or v not in cells or u in used or v in used:continue
                    if abs(u[0]-v[0])+abs(u[1]-v[1])==30:
                        branch.append([q,v,u,p])
        chain=r.choice(branch) if branch else cross_storey()
        if not chain:return
        append(chain);latch=chain[-2:]
    if boss:
        if s.main:approach=main[-1]
        else:
            candidates=[p for p in main[1:-1]+extra if arena_dir(s,p) is not None]
            if not candidates:
                more=[(q,p) for q in sorted(used) if q not in stairs for p in paths(cells,q,r)
                      if p not in used and arena_dir(s,p) is not None]
                if not more:return
                q,approach=r.choice(more);append([q,approach])
            else:approach=r.choice(candidates)
    while len(main)+len(extra)<limit:
        options=[(q,p) for q in sorted(used) for p in paths(cells,q,r)
                 if p not in used and q!=main[-1]]
        if not options:break
        if style==0:
            options.sort(key=lambda t:t[0] in main)
            options=options[:max(1,len(options)//2)]
        p,q=r.choice(options);append([p,q])
        if style==2 or (style==1 and r.random()<.6):
            neighbors=[v for v in paths(cells,q,r) if v in used and v!=p and v!=main[-1]]
            if neighbors:append([q,r.choice(neighbors)])
    if not s.count[0]<=len(main)+len(extra)+int(boss)<=s.count[1]:return
    # Measure the actual walk with the shutter closed, including all crossovers built
    # after the spine. Reject a handle which would save no steps or strand a wing.
    roads=defaultdict(list)
    for p,q in edges:
        if (p,q)==tuple(latch) or (q,p)==tuple(latch):continue
        roads[p].append(q)
        roads[q].append(p)
    queue=deque([main[0]])
    distance={main[0]:0}
    while queue:
        p=queue.popleft()
        for q in roads[p]:
            if q not in distance:
                distance[q]=distance[p]+1
                queue.append(q)
    if len(distance)!=len(used) or distance[main[-1]]<5:return
    if distance[latch[0]]<distance[latch[1]]:latch=latch[::-1]
    if distance[latch[0]]<distance[latch[1]]+3:return
    ports=defaultdict(int)
    def link(p,d):
        assert not ports[p] & 1<<d
        ports[p]|=1<<d
    for p,q in edges:
        if p[2]==q[2]:
            d=STEP.index((q[0]-p[0],q[1]-p[1]))
            link(p,d);link(q,(d+2)%4)
    if boss:link(approach,arena_dir(s,approach))
    roles={main[0]:'E'}
    if not (boss and s.main):roles[main[-1]]='C'
    action=main[2:-2] or main[1:-1]
    roles[r.choice(action)]='S'
    if s.site=='dock':
        second=[p for p in main[1:-1] if p not in roles and p[2]!=next(x[2] for x in roles if roles[x]=='S')]
        if not second:return
        roles[r.choice(second)]='T'
    elif s.site in ('wax','tide','ring'):
        opts=[p for p in extra if p!=latch[0]]
        if not opts:return
        roles[r.choice(opts)]='T'
    ways=[p for p in main[1:] if p not in roles]
    for p in ways:roles[p]='H'
    for i in range(r.randrange(2,4) if len(ways)>=5 else 2):
        candidates=[p for p in ways if roles[p]=='H' and all(roles.get(shift(p,k))!='F' for k in range(4))]
        if candidates:roles[r.choice(candidates)]='F'
    for p in extra:
        if p not in roles:roles[p]='H'
    open_side=[p for p in extra if p not in latch and roles[p]=='H']
    r.shuffle(open_side)
    # The optional arena spends one of the two side-cache rolls.
    for p in open_side[:1 if boss and not s.main else 2]:roles[p]='D'
    if len(open_side)>2:roles[open_side[-1]]='F'
    if not any(roles[p]=='D' for p in extra):return
    for p in stairs:roles[p]='L' if (*p[:2],p[2]+1) in stairs and any(
        a[:2]==b[:2]==p[:2] and p[2]==min(a[2],b[2]) for a,b in edges) else 'U'
    nodes=route+extra+aux
    # The surface concourse and the ice apron are both at level 1. A lower exit
    # would strand the player in the subgrade, even after the grille opens.
    exit_levels=(1,) if s.site in ('port','dock') else sorted(set(s.levels))
    back=[(p,d) for l in exit_levels for p,d in entries(s,cells,l)
          if p in roles and roles[p]=='H' and distance[p]>=4 and not (ports[p] & 1<<d)]
    if back:
        # Prefer a walk-out close to the finale, falling back to an upper gallery.
        rank=lambda v:distance[v[0]]-3*abs(v[0][2]-main[-1][2])
        best=max(map(rank,back))
        back=[v for v in back if rank(v)>=best-1]
    if not back:return
    exit_pos,exit_dir=r.choice(back)
    # The five-character node is role, X index + 4, Z index + 4, height index and NESW mask.
    code=''.join('%s%d%d%d%x'%(roles[p],(p[0]-15)//30+4,(p[1]-15)//30+4,p[2],ports[p]) for p in nodes)
    header='%d%02d%02d%02d%02d%d'%(gate,nodes.index(latch[0]),nodes.index(latch[1]),nodes.index(approach) if boss else 99,
                                 nodes.index(exit_pos) if exit_pos else 99,exit_dir)
    return header+code


def generate(s,count=192):
    cells=lattice(s)
    for boss in (False,True):
        for style in range(3):
            r=Random('sdbf:mega:%s/%s/%d'%(s.site,boss,style))
            output={}
            for _ in range(count*45):
                if len(output)>=count:break
                route=layout(s,r,cells,boss,style)
                if route:output[route]=None
            if len(output)<count:
                raise RuntimeError((s.site,boss,style,len(output)))
            yield from output


if __name__=='__main__':
    import sys
    for arg in sys.argv[1:] or SITES:
        s=SITES[arg]
        routes=list(generate(s))
        print(arg,len(set(routes)),len(lattice(s)),Counter(o[0] for o in routes),
              hashlib.sha256(''.join(routes).encode()).hexdigest()[:12],flush=True)
