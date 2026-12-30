"""Offline perspective renders of a deep-one dungeon exported from the live save.

Run with CPython/NumPy on Windows. From the instance directory, build with
New-Item -ItemType Directory -Force .codex-tmp/deep1-gate-verify
g++ -std=c++17 -O3 -shared -fopenmp -ffast-math docs/tools/deep1_gallery/entrance.cpp -o .codex-tmp/deep1-gate-verify/entrance.dll
The input NPZ contains uint16 blocks[y,z,x], ids, states, gate, x0, z0.
Camera coordinates are offsets from the geometric centre of the gate's block bounds.
Textures are read directly from the installed JARs. Lighting is computed offline.
"""
import argparse
import ctypes as ct
from functools import lru_cache
import json
import os
from pathlib import Path
import shutil
import struct
import zipfile
import zlib
import numpy as np

ROOT = Path(__file__).resolve().parents[3]
WORK = ROOT / '.codex-tmp/deep1-gate-verify'
IMAGES = ROOT / 'docs/relics/previews/deep1-gate'
CAMERAS = [
    (-18.5, 4, -33, 0, -1, 0, 95, 1.28),
    (13, 13, 57, 0, -4, 0, 79, 1.29),
    (0.1, -1, -13, 0.1, -8, 1, 90, 1.18),
]


def read_png(png):
    # Only the first frame is needed for animated block textures.
    i, pixels, palette, alpha = 8, b'', [], []
    while i < len(png):
        size, key = struct.unpack_from('>I4s', png, i)
        s = png[i+8:i+8+size]
        i += size + 12
        if key == b'IHDR':
            w, h, bits, mode, _, _, interlaced = struct.unpack('>IIBBBBB', s)
        elif key == b'IDAT':
            pixels += s
        elif key == b'PLTE':
            palette = [s[j:j+3] for j in range(0, len(s), 3)]
        elif key == b'tRNS':
            alpha = s
    if bits > 8 or interlaced:
        raise ValueError('Unsupported PNG')
    channels = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[mode]
    stride = (w*channels*bits+7)//8
    raw = zlib.decompress(pixels)
    above = bytearray(stride)
    rows = bytearray()
    for y in range(min(w,h)):
        n = y*(1+stride)
        kind = raw[n]
        row = bytearray(raw[n+1:n+1+stride])
        for j in range(stride):
            a = row[j-channels] if j >= channels else 0
            b = above[j]
            c = above[j-channels] if j >= channels else 0
            p = a+b-c
            pa, pb, pc = abs(p-a), abs(p-b), abs(p-c)
            pred = a if pa<=pb and pa<=pc else b if pb<=pc else c
            row[j] = (row[j] + (0, a, b, (a+b)//2, pred)[kind]) & 255
        for x in range(w):
            k = x*channels
            if mode == 3:
                v = (row[x*bits//8] >> (8-bits-(x*bits)%8)) & ((1<<bits)-1)
                rows.extend(palette[v])
                rows.append(alpha[v] if v < len(alpha) else 255)
            elif mode == 6:
                rows.extend(row[k:k+4])
            elif mode == 2:
                rows.extend(row[k:k+3])
                rows.append(255)
            else:
                rows.extend([row[k]]*3 + [row[k+1] if mode == 4 else 255])
        above = row
    img = np.frombuffer(rows,dtype='u1').reshape((-1,w,4))
    return img[np.arange(16)[:,None]*len(img)//16,np.arange(16)*w//16]


def write_png(path, data):
    def chunk(key, payload):
        return struct.pack('>I',len(payload))+key+payload+struct.pack('>I',zlib.crc32(key+payload))
    h,w,_ = data.shape
    header = struct.pack('>IIBBBBB',w,h,8,2,0,0,0)
    pixels = b''.join(b'\0'+row.tobytes() for row in data)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',header)+chunk(b'IDAT',zlib.compress(pixels,6))+chunk(b'IEND',b''))


def textures():
    sources = {}
    files = [next((ROOT.parents[2]/'libraries/net/minecraft/client').glob('1.20.1-*/*extra.jar'))]
    for name in ('ConfluenceOtherworld-*.jar','Darker Depths*.jar','Quark-*.jar'):
        files.extend((ROOT/'mods').glob(name))
    for path in files:
        jar = zipfile.ZipFile(path)
        for entry in jar.namelist():
            if '/textures/block/' in entry and entry.endswith('.png'):
                sources[(entry.split('/')[1],Path(entry).stem)] = (jar,entry)

    @lru_cache(None)
    def load(namespace, name):
        jar, path = sources[namespace,name]
        return read_png(jar.read(path))

    @lru_cache(None)
    def block_tex(block):
        ns,name = block.split(':')
        if name.endswith(('_wall','_slab','_stairs')):
            name=name.rsplit('_',1)[0]
        name={'deepslate_tile':'deepslate_tiles', 'deepslate_brick':'deepslate_bricks',
              'skeleton_skull':'bone_block_side', 'water':'water_still'}.get(name,name)
        def side(suffixes):
            for suffix in suffixes:
                for source in (ns,'minecraft'):
                    if (source,name+suffix) in sources:
                        return load(source,name+suffix)
            return load('minecraft','deepslate')
        return np.stack([side(s) for s in [('_side','','_front'),('_top','','_end','_side'),('_bottom','_top','','_side')]])
    return block_tex


def geometry(name,p):
    if name in ('air','cave_air','void_air','light','structure_void','barrier'):
        return 0,[]
    if name.endswith('_slab') and p.get('type')!='double':
        y=8 if p.get('type')=='top' else 0
        return 2,[(0,y,0,16,y+8,16)]
    if name.endswith('_stairs'):
        y=8 if p.get('half')=='top' else 0
        facing=['north','east','south','west'].index(p.get('facing','north'))
        style=p.get('shape','straight')
        boxes=[(0,y,0,16,y+8,16)]
        for x in (0,8):
            for z in (0,8):
                front=(z==0,x==8,z==8,x==0)[facing]
                left=(x==0,z==0,x==8,z==8)[facing]
                edge=(left==style.endswith('left'))
                if (front and (not style.startswith('outer') or edge)) or (style.startswith('inner') and edge):
                    boxes.append((x,8-y,z,x+8,16-y,z+8))
        return 2,boxes
    if name.endswith('_wall'):
        boxes=[(4,0,4,12,16,12)] if p.get('up')=='true' else []
        for key,(x,z,u,v) in zip(('north','east','south','west'),[(5,0,11,8),(8,5,16,11),(5,8,11,16),(0,5,8,11)]):
            value=p.get(key,'none')
            if value!='none':
                boxes.append((x,0,z,u,16 if value=='tall' else 14,v))
        return 2,boxes or [(4,0,4,12,16,12)]
    if name=='chain':
        return 2,[(7,0,7,9,16,9)]
    if name in ('soul_lantern','lantern'):
        y=1 if p.get('hanging')=='true' else 0
        return 2,[(5,y,5,11,y+7,11),(6,y+7,6,10,y+9,10),(7,y+9,7,9,16,9)]
    if name=='skeleton_skull':
        return 2,[(4,0,4,12,8,12)]
    if name=='glow_lichen':
        boxes=[]
        for axis,keys in enumerate([('west','east'),('down','up'),('north','south')]):
            for sign,k in enumerate(keys):
                if p.get(k)=='true':
                    box=[0,0,0,16,16,16]
                    box[axis+3*(1-sign)]=15.9 if sign else .1
                    boxes.append(tuple(box))
        return 2,boxes
    if name.endswith(('_roots','_plant','_bud','_bush','_cluster')) or name in ('cobweb','vine','grass','fern'):
        return 3,[]
    return 1,[]


def brick_variants(ids, gate, lo):
    """Resolve the gate's weighted brick faces using the saved world coordinates."""
    block='confluence:blue_bricks'
    if block not in ids:
        return
    with zipfile.ZipFile(next((ROOT/'mods').glob('ConfluenceOtherworld-*.jar'))) as jar:
        models=json.loads(jar.read('assets/confluence/blockstates/blue_bricks.json'))['variants']['']
        if not isinstance(models,list) or models[0]['model']!='confluence:block/blue_bricks':
            return
        choices=[]
        for i, model in enumerate(models):
            if i:
                choices.extend([len(ids)]*model.get('weight',1))
                ids.append('confluence:'+model['model'].split('/')[-1])
            else:
                choices.extend([ids.index(block)]*model.get('weight',1))
    for y,z,x in np.argwhere(gate==ids.index(block)):
        wx,wy,wz=int(lo[0]+x),int(lo[1]+y),int(lo[2]+z)
        value=ct.c_int32(wx*3129871).value ^ (wz*116129781) ^ wy
        seed=ct.c_int64(value*value*42317861 + value*11).value >> 16
        # LegacyRandomSource.nextLong() consumes two 32-bit draws.
        seed ^= 0x5deece66d
        for _ in range(2):
            seed=(seed*0x5deece66d+11)&((1<<48)-1)
        index=abs(ct.c_int32(seed>>16).value)%len(choices)
        gate[y,z,x]=choices[index]


def prepare(volume):
    block_tex=textures()
    ids=list(map(str,volume['ids']))
    b=np.ascontiguousarray(volume['blocks'],dtype=np.uint16)
    offset=np.array([int(volume['x0']),0,int(volume['z0'])])
    lo,hi=volume['gate'].reshape(2,3)-offset
    center=(lo+hi+1)/2
    gate=b[lo[1]:hi[1]+1,lo[2]:hi[2]+1,lo[0]:hi[0]+1]
    brick_variants(ids,gate,lo+offset)
    n=len(ids)
    tex=np.zeros((n,3,16,16,4),dtype='u1')
    mat=np.zeros((n,4),dtype='i4')
    shapes=[]
    states=list(volume['states'])
    for i,block in enumerate(ids):
        props=states[i] if i<len(states) else '{}'
        if ':' not in block: continue
        name=block.split(':')[1]
        kind,parts=geometry(name,json.loads(props) if props else {})
        if not kind: continue
        glow=1 if name=='soul_lantern' else 2 if name in ('lantern','glow_lichen','lava') else 0
        mat[i]=[kind,len(shapes),len(parts),glow]
        shapes.extend(parts)
        tex[i]=block_tex(block)
    boxes=np.asarray(shapes,dtype='f4')/16
    lights=np.argwhere(mat[gate,3]==1)[:,[2,0,1]]+lo+.5
    return center,(b,tex,mat,boxes,np.ascontiguousarray(lights,dtype='f4'))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--volume',type=Path,default=IMAGES/'volume.npz')
    parser.add_argument('--dll',type=Path,default=WORK/'entrance.dll')
    parser.add_argument('--out',type=Path,default=IMAGES)
    parser.add_argument('--width',type=int,default=1792)
    parser.add_argument('--aa',type=int,default=3)
    parser.add_argument('--rays',type=int,default=9)
    parser.add_argument('--threads',type=int,default=6)
    parser.add_argument('--camera',type=float,nargs=8,action='append',help='relative eye xyz, relative target xyz, horizontal FOV, exposure')
    args=parser.parse_args()
    if min(args.width,args.aa,args.rays,args.threads)<1:
        parser.error('Image width, sampling counts and thread count must be positive.')
    if shutil.which('g++'):
        dll_dir=os.add_dll_directory(str(Path(shutil.which('g++')).parent))
    dll=ct.CDLL(str(args.dll.resolve()))
    dll.render.restype=None
    dll.render.argtypes=[ct.c_int]*3+[ct.c_void_p]*5+[ct.c_int,ct.c_void_p]+[ct.c_int]*5+[ct.c_void_p]
    with np.load(args.volume) as volume:
        center,data=prepare(volume)
    ny,nz,nx=data[0].shape
    w=args.width
    h=round(w*9/16)
    image=np.empty((h,w,3),dtype='u1')
    for index,c in enumerate(args.camera or CAMERAS,1):
        camera=np.array([*(center+c[:3]),*(center+c[3:6]),c[6],*center,c[7]],dtype='f4')
        dll.render(nx,ny,nz,*(a.ctypes.data for a in data),len(data[4]),camera.ctypes.data,
                   w,h,args.aa,args.rays,args.threads,image.ctypes.data)
        file=args.out/f'entrance-{index}.png'
        write_png(file,image)
        print(file,flush=True)


if __name__=='__main__':
    main()
