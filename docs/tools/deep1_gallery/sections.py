"""Bake two orthogonal slice atlases from the gallery volume for a local HTML canvas."""
import argparse
import struct
import zlib
from pathlib import Path

import numpy as np


def mineral(name):
    if name in ('minecraft:air', 'minecraft:cave_air', 'minecraft:void_air'):
        return '0C171D'
    if 'sulfuric_acid' in name:
        return 'C4D864'
    if 'water' in name:
        return '3C96AC'
    if 'lava' in name or 'magma' in name:
        return 'F79252'
    if any(k in name for k in ('chest', 'spawner', 'lantern', 'torch')):
        return 'FFCE77'
    if any(k in name for k in ('dungeon', 'blue_brick', 'spike', 'terra_furniture:')):
        return '6DAFE7' if 'enchanted' not in name else '90C5F2'
    if 'blackstone' in name:
        return '334554'
    if 'bedrock' in name:
        return '202D39'
    if 'calcite' in name:
        return 'A5B4B2'
    if 'terracotta' in name or 'dirt' in name:
        return '947768'
    if 'ore' in name:
        return '657784'
    return '526673'


def png(path, pixels, palette):
    def chunk(kind, data):
        return struct.pack('>I', len(data)) + kind + data + struct.pack('>I', zlib.crc32(kind + data))
    h, w = pixels.shape
    header = struct.pack('>IIBBBBB', w, h, 8, 3, 0, 0, 0)
    scan = np.pad(pixels, ((0, 0), (1, 0))).tobytes()
    path.write_bytes(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', header)
                     + chunk(b'PLTE', bytes.fromhex(''.join(palette)))
                     + chunk(b'IDAT', zlib.compress(scan, 7)) + chunk(b'IEND', b''))


def bake(volume, folder):
    with np.load(volume) as v:
        colors = [mineral(s) for s in v['ids']]
        palette = sorted(set(colors))
        blocks = np.array([palette.index(c) for c in colors], np.uint8)[v['blocks']][::-1]
    folder.mkdir(exist_ok=True, parents=True)
    for axis, array in [('z', blocks), ('x', blocks.transpose(0, 2, 1))]:
        # 144 full-height planes around the shaft, 12 tiles per row.
        frames = array[:, 96:240, :].transpose(1, 0, 2).reshape(12, 12, 224, 320)
        png(folder / f'planes-{axis}.png', frames.transpose(0, 2, 1, 3).reshape(2688, 3840), palette)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('volume', type=Path)
    parser.add_argument('folder', type=Path)
    args = parser.parse_args()
    bake(args.volume, args.folder)
