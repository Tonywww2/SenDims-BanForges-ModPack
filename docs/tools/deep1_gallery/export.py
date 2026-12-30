"""Export a generated Deep One dungeon and its surroundings as a voxel volume for the gallery."""
import argparse
import io
import json
import sys
import zlib
from pathlib import Path

import nbtlib
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'utf_migration'))
from analyze_worlds import load_chunk, unpack_palette


def read_chunk(world, x, z):
    try:
        return load_chunk(world, x, z)
    except RuntimeError as error:
        if 'External Anvil' not in str(error):
            raise
        # Confluence serializes the dungeon's full block map into an external chunk.
        data = (world / 'region' / f'c.{x}.{z}.mcc').read_bytes()
        return nbtlib.File.parse(io.BytesIO(zlib.decompress(data)))


def export(world, cx, cz, output, radius):
    width = 32 * radius
    x0, z0 = (cx - radius) * 16, (cz - radius) * 16
    data = np.zeros((224, width, width), dtype=np.uint16)
    palette = {json.dumps({'Name': 'minecraft:air'}): 0}
    for x in range(0, width, 16):
        for z in range(0, width, 16):
            chunk = read_chunk(world, (x0 + x) // 16, (z0 + z) // 16)
            if chunk['Status'].split(':')[-1] != 'full':
                raise ValueError(f'Chunk {chunk["xPos"]},{chunk["zPos"]} is still at {chunk["Status"]}')
            if x == z == radius * 16:
                pieces = chunk['structures']['starts']['sdbf:deep_realm_1/dungeon']['Children']
                gate, = [list(map(int, part['BB'])) for part in pieces
                         if str(part.get('Template', '')).endswith('_dungeon_gate')]
            for section in chunk['sections']:
                y = int(section['Y']) * 16
                if not 0 <= y < len(data) or 'block_states' not in section:
                    continue
                keys, indices = unpack_palette(section['block_states'], 4096, 4)
                lut = np.array([palette.setdefault(key, len(palette)) for key in keys], dtype=np.uint16)
                data[y:y+16, z:z+16, x:x+16] = lut[indices].reshape(16, 16, 16)
    keys = [json.loads(key) for key in palette]
    ids = np.array([key['Name'] for key in keys])
    states = np.array([json.dumps(key.get('Properties', {})) for key in keys])
    np.savez_compressed(output, blocks=data, ids=ids, states=states, x0=x0, z0=z0, gate=gate)
    print(output, data.shape, len(keys), 'states, gate', gate)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('dimension', type=Path)
    parser.add_argument('start_x', type=int, help='Structure start chunk X')
    parser.add_argument('start_z', type=int, help='Structure start chunk Z')
    parser.add_argument('output', type=Path)
    parser.add_argument('--radius', type=int, default=10)
    args = parser.parse_args()
    export(args.dimension, args.start_x, args.start_z, args.output, args.radius)
