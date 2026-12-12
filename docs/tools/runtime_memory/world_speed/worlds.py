"""Compare three closed saves from the on/off/on exploration route at identical coordinates."""
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
import argparse
import json
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from compare import HASH, comparison
from terrain import load_chunk, unpack_palette

SITES = {'far': (4128, 1024, 8), 'route': (5152, 1024, 8),
         'far2': (-4096, 4096, 8), 'batch': (16384, 16384, 16)}
LABELS = ('on', 'off', 'on_repeat')
PAIRS = list(combinations(range(3), 2))
MATERIALS = ['minecraft:' + x for x in ('stone', 'deepslate', 'water', 'lava')]


def pair_name(i, j):
    return LABELS[i] + '_vs_' + LABELS[j]


def rivers(path):
    plates = defaultdict(set)
    for x, z, segments, lakes, shape in HASH.findall(path.read_text('utf8', errors='replace')):
        plates[f'{x},{z}'].add((int(segments), int(lakes), shape))
    if not plates:
        raise ValueError('No river network fingerprints in log')
    return plates


def aligned(containers, count, bits):
    # Remap palettes to common state IDs. Unused entries cannot create a difference.
    decoded = [unpack_palette(c, count, bits) for c in containers]
    indices = {}
    arrays = []
    for palette, cells in decoded:
        idx = [indices.setdefault(state, len(indices)) for state in palette]
        arrays.append(np.asarray(idx, dtype=np.uint16)[cells])
    return list(indices), arrays


def site(worlds, x, z, radius):
    starts = Counter()
    totals = Counter()
    differences = {pair: Counter() for pair in PAIRS}
    for cx in range(x // 16 - radius, x // 16 + radius + 1):
        for cz in range(z // 16 - radius, z // 16 + radius + 1):
            chunks = [load_chunk(path, cx, cz) for path in worlds]
            if any(str(c['Status']) not in ('full', 'minecraft:full') for c in chunks):
                raise ValueError(f'Incomplete chunk at {cx}, {cz}')
            totals['common_full'] += 1
            ids = [{str(k) for k, v in c['structures']['starts'].items()
                    if str(v.get('id', 'INVALID')) != 'INVALID'} for c in chunks]
            for name, keys in zip(LABELS, ids):
                starts[name] += len(keys)
            touched = {pair: set() for pair in PAIRS}
            for i, j in PAIRS:
                differences[i, j]['different_start_id_chunks'] += int(ids[i] != ids[j])
            for key, label, count, bits in [('biomes', 'biome', 64, 1), ('block_states', 'block', 4096, 4)]:
                parts = [{int(sec['Y']): sec[key] for sec in c['sections'] if key in sec} for c in chunks]
                if not parts[0] or not parts[0].keys() == parts[1].keys() == parts[2].keys():
                    raise ValueError(f'Missing {key} section at {cx}, {cz}')
                for y in parts[0]:
                    totals[label + '_cells'] += count
                    states, values = aligned([sections[y] for sections in parts], count, bits)
                    changed = {}
                    names = None
                    for i, j in PAIRS:
                        delta = changed[i, j] = values[i] != values[j]
                        n = int(np.count_nonzero(delta))
                        if not n:
                            continue
                        summary = differences[i, j]
                        summary[label + '_cells'] += n
                        touched[i, j].add(label)
                        if key == 'block_states':
                            if names is None:
                                names = [json.loads(v)['Name'] for v in states]
                            for mat in MATERIALS:
                                if mat not in names:
                                    continue
                                is_mat = np.asarray([v == mat for v in names])
                                summary[mat] += int(np.count_nonzero(is_mat[values[i][delta]] != is_mat[values[j][delta]]))
                    totals[label + '_off_only'] += int(np.count_nonzero(changed[0, 1] & ~changed[0, 2]))
            for pair, kinds in touched.items():
                for kind in kinds:
                    differences[pair][kind + '_chunks'] += 1
    return {**totals, 'structure_starts': starts,
            'changes': {pair_name(*k): v for k, v in differences.items()}}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('worlds', type=Path, nargs=3, help='on, off, on_repeat save directories')
    parser.add_argument('--logs', type=Path, nargs=3, help='corresponding game.log files')
    args = parser.parse_args()
    report = {}
    for name, params in SITES.items():
        report[name] = site(args.worlds, *params)
        print('Verified ' + name, file=sys.stderr, flush=True)
    if args.logs:
        data = [rivers(p) for p in args.logs]
        report['rivers'] = {pair_name(i, j): comparison(data[i], data[j]) for i, j in PAIRS}
    print(json.dumps(report, indent=2))
