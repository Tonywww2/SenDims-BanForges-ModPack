"""Build two orthographic views directly from the exported Y/Z/X block volume.

Requires Python 3, numpy, opencv-python and MinGW g++ with OpenMP and objdump.
Run at pack root:
    python docs/tools/deep1_gallery/cutaway.py --volume path/to/volume-final.npz
The section is a subtraction mask. It never fills, relocates or adds voxels.
Colours are for mineral identification. Block ID, not block state, defines a
voxel's colour. Shell, gate, helical well and surrounding caves share a grid.
"""
import argparse
import math
from pathlib import Path
import struct
import subprocess
import tempfile

import cv2
import numpy as np

cv2.setNumThreads(2)


def material(block):
    name = block.split(':')[-1]
    if name in ('air', 'cave_air', 'void_air', 'light', 'structure_void', 'barrier'):
        return 0, 0, 0, 0
    if 'sulfuric_acid' in name:
        return 191, 211, 86, 2
    if 'blue_brick' in name or 'dungeon' in name:
        if 'enchanted' in name:
            return 82, 135, 181, 1
        if 'cracked' in name:
            return 57, 95, 133, 1
        return 82, 135, 185, 1
    if 'soul_' in name or 'crystal' in name or 'sea_lantern' in name:
        return 84, 231, 239, 3
    if any(word in name for word in ('torch','lantern','magma','lava','flame','candle','glowstone')):
        return 255, 185, 75, 3
    if any(word in name for word in ('golden','gold_block','chest','copper_block')):
        return 239, 167, 65, 4
    if 'ore' in name:
        return 105, 111, 118, 0
    if 'water' in name:
        return 48, 146, 181, 2
    if 'ice' in name:
        return 127, 195, 217, 0
    if 'terracotta' in name:
        colors = {'light_blue':(115,144,161), 'blue':(72,92,131), 'pink':(183,117,113),
                  'yellow':(203,154,80), 'lime':(131,146,75), 'orange':(184,108,68),
                  'red':(157,78,65),'purple':(123,82,118)}
        return *colors.get(name.removesuffix('_terracotta'),(154,103,85)), 0
    if 'deepslate_tile' in name or 'polished_deepslate' in name:
        return 87, 105, 121, 1
    for key,color in {
        'blackstone':(66,80,92), 'deepslate':(93,109,116), 'bedrock':(50,60,72),
        'gravel':(125,119,118),'coal':(51,51,58), 'calcite':(170,171,159),
        'dirt':(128,96,73),'tuff':(93,101,96), 'spike':(147,157,171),
        'leaves':(77,137,88),'grass':(97,142,74),'moss':(89,135,85),
        'log':(109,86,62),'planks':(167,114,70),'crimstone':(149,61,72),
        'pearl':(176,176,162),'ebon':(82,68,112),'amethyst':(170,117,218),
    }.items():
        if key in name:
            return *color, 0
    return 114,122,127,0


def render(exe, args, view):
    with np.load(args.volume) as source:
        ids = source['ids']
        palette = np.array([(0,0,0,0)]+[material(str(i)) for i in ids], np.uint8)
        blocks = source['blocks']
        ny,nz,nx = blocks.shape
        blocks += 1
        air = ~palette.any(axis=1)
        for plane in blocks:
            plane[air[plane]] = 0
        x0,z0 = int(source['x0']),int(source['z0'])
        x1,y1,z1,x2,y2,z2 = map(int,source['gate'])
    # The well is centred on the structure start, while the gate is asymmetric.
    cx = round(((x1+x2)/2-8)/16)*16+8-x0
    cz = round(((z1+z2)/2-8)/16)*16+8-z0
    yy = y1+3
    z,x = np.ogrid[:nz,:nx]
    yaw,pitch = (33,17) if view=='cutaway' else (-18,18)
    if args.yaw is not None:
        yaw = args.yaw
    if args.pitch is not None:
        pitch = args.pitch
    az = math.radians(yaw)
    dx,dz = (x-cx)*np.sign(math.sin(az)),(z-cz)*np.sign(math.cos(az))
    radius = np.sqrt(dx*dx+dz*dz)
    # Remove the cave ceiling; keep the complete gate and a clear rim around it.
    gate = (x>=x1-x0)&(x<=x2-x0)&(z>=z1-z0)&(z<=z2-z0)
    top = np.where(gate,y2+2,yy+args.cap)
    # The generated shaft bends. Follow the air column through the cap with
    # a local stepped section rather than slicing through the wrong wall.
    reach = np.clip((36.-radius)/18.,0,1)
    cut = (dx>=0) & (dz>=0)
    for y,plane in enumerate(blocks):
        remove = (y>top)
        if view=='cutaway':
            section = cut
            if 95<=y<y1:
                hollow = np.argwhere(plane[cz-14:cz+15,cx-14:cx+15]==0)-14
                if 5<=len(hollow)<=84:
                    sz,sx = hollow.mean(axis=0)
                    section = ((dx>=reach*(np.sign(math.sin(az))*sx-.85)) &
                               (dz>=reach*(np.sign(math.cos(az))*sz-.85)))
            remove |= section & (~gate if y>=y1 else True)
        plane[remove & (plane!=0)]=32768
    width=args.width
    height=round(width*.625)
    aa=1 if args.preview else 2
    info=struct.pack('<7i2f',nx,ny,nz,len(palette),width*aa,height*aa,
                     int(not args.preview),az,math.radians(pitch))
    with tempfile.TemporaryFile(dir=exe.parent) as stream:
        stream.write(info)
        stream.write(palette.data)
        stream.write(blocks.data)
        stream.seek(0)
        del blocks,plane
        pixels=subprocess.check_output([str(exe)],stdin=stream)
        image=np.frombuffer(pixels,dtype=np.uint8).reshape(height*aa,width*aa,3)
    if aa>1:
        image=cv2.resize(image,(width,height),interpolation=cv2.INTER_AREA)
    args.out.mkdir(parents=True,exist_ok=True)
    path=args.out/(view+'.png')
    path.write_bytes(cv2.imencode('.png',image,[cv2.IMWRITE_PNG_COMPRESSION,6])[1])
    print(path,flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--volume',type=Path,default=Path('docs/relics/previews/deep1-gate/volume.npz'))
    parser.add_argument('--out',type=Path,default=Path('docs/relics/previews/deep1-gate'))
    parser.add_argument('--view',choices=['cutaway','exterior','both'],default='both')
    parser.add_argument('--width',type=int,default=2400)
    parser.add_argument('--preview',action='store_true')
    parser.add_argument('--yaw',type=float)
    parser.add_argument('--pitch',type=float)
    parser.add_argument('--cap',type=int,default=8,
                        help='Top clipping plane relative to the gate ground level (gate is spared)')
    args=parser.parse_args()
    with tempfile.TemporaryDirectory(prefix='deep1-cutaway-') as temp:
        exe=Path(temp)/'cutaway.exe'
        subprocess.run(['g++','-std=c++17','-O2','-fopenmp','-static',
                        str(Path(__file__).with_suffix('.cpp')),'-o',str(exe)],check=True)
        imports=subprocess.check_output(['objdump.exe','-p',str(exe)],text=True,errors='replace')
        dlls=[line.split('DLL Name:',1)[1].strip() for line in imports.splitlines() if 'DLL Name:' in line]
        print('cutaway.exe imports', ', '.join(dlls),flush=True)
        if not dlls or any(name.lower().startswith(('libgcc','libstdc++','libwinpthread','libgomp'))
                           for name in dlls):
            raise RuntimeError('Expected a static MinGW and OpenMP runtime before launching the renderer')
        for view in (['cutaway','exterior'] if args.view=='both' else [args.view]):
            render(exe,args,view)
