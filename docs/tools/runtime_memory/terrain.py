"""Hash terrain of saved Minecraft chunks; invoke after the test world has closed."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'docs/tools/utf_migration'))
from analyze_worlds import load_chunk, unpack_palette


def hash_chunk(chunk):
    status = str(chunk['Status'])
    if status not in ('full', 'minecraft:full'):
        return {'status': status}
    result = {'status': status}
    for kind, size, bits in (('block_states', 4096, 4), ('biomes', 64, 1)):
        digest = sha256()
        count = 0
        for section in sorted(chunk['sections'], key=lambda section: int(section['Y'])):
            if kind not in section:
                continue
            count += 1
            ordered, ids = unpack_palette(section[kind], size, bits)
            # Unused palette entries and palette ordering may differ between saves.
            used, ids = np.unique(ids, return_inverse=True)
            digest.update(json.dumps([int(section['Y']), [ordered[x] for x in used]], separators=(',', ':')).encode())
            digest.update(ids.astype('<u2').tobytes())
        if not count:
            raise ValueError(f'No {kind} present in FULL chunk')
        result[kind] = digest.hexdigest()
    return result


def sample(world, x, z, radius):
    if not (world / 'region').is_dir():
        raise ValueError(f'Missing region directory in {world}')
    result = {}
    for cx in range(x // 16 - radius, x // 16 + radius + 1):
        for cz in range(z // 16 - radius, z // 16 + radius + 1):
            try:
                chunk = load_chunk(world, cx, cz)
            except (FileNotFoundError, ValueError) as exc:
                if not isinstance(exc, FileNotFoundError) and 'Missing saved chunk ' not in str(exc):
                    raise
                result[f'{cx},{cz}'] = {'status': 'absent'}
            else:
                result[f'{cx},{cz}'] = hash_chunk(chunk)
    return result


def compare(left, right):
    if set(left) != set(right):
        raise ValueError('Different sample positions')
    common = {k for k in left if 'block_states' in left[k] and 'block_states' in right[k]}
    return {
        'common_full': len(common),
        'unavailable': sorted(set(left) - common),
        **{f'changed_{kind}': sorted(k for k in common if left[k][kind] != right[k][kind])
           for kind in ['block_states', 'biomes']},
    }


def changed_states(before, after, positions):
    """Summarize aligned block transitions only in chunks with different hashes."""
    flips = Counter()
    missing = []
    same_name = 0
    for pos in positions:
        x, z = map(int, pos.split(','))
        sections = [{int(s['Y']): s['block_states'] for s in load_chunk(world, x, z)['sections']
                     if 'block_states' in s} for world in (before, after)]
        for y in sorted(sections[0].keys() ^ sections[1].keys()):
            missing.append([x, y, z])
        for y in sections[0].keys() & sections[1].keys():
            (a, ia), (b, ib) = (unpack_palette(s[y], 4096, 4) for s in sections)
            names = sorted(set(a) | set(b))
            da, db = [np.array([names.index(item) for item in palette])[ids]
                      for palette, ids in ((a, ia), (b, ib))]
            mask = da != db
            if not mask.any():
                continue
            for (i, j), n in Counter(zip(da[mask].tolist(), db[mask].tolist())).items():
                old, new = (json.loads(names[k])['Name'] for k in (i, j))
                flips[old, new] += n
                if old == new:
                    same_name += n
    return {'differing_blocks_in_common_sections': sum(flips.values()),
            'same_name_changed_properties': same_name, 'unpaired_sections': missing,
            'top_changes': [[a, b, n] for (a, b), n in flips.most_common(15)]}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('world', type=Path)
    parser.add_argument('--x', type=int, default=4128)
    parser.add_argument('--z', type=int, default=1024)
    parser.add_argument('--radius', type=int, default=4)
    base = parser.add_mutually_exclusive_group()
    base.add_argument('--baseline', type=Path, help='JSON file produced by --save in the baseline run')
    base.add_argument('--compare-world', type=Path, help='Closed baseline world. Also count actual block differences.')
    parser.add_argument('--save', type=Path, help='Save this sample. Refuses overwrites.')
    args = parser.parse_args()
    if args.radius < 0:
        parser.error('Radius must be nonnegative')
    current = sample(args.world, args.x, args.z, args.radius)
    out = {'counts': Counter(c['status'] for c in current.values())}
    if args.baseline:
        out.update(compare(json.loads(args.baseline.read_text(encoding='utf-8-sig')), current))
    if args.compare_world:
        previous = sample(args.compare_world, args.x, args.z, args.radius)
        out.update(compare(previous, current))
        out.update(changed_states(args.compare_world, args.world, out['changed_block_states']))
    if args.save:
        with args.save.open('x', encoding='utf-8') as handle:
            json.dump(current, handle, indent=2)
    print(json.dumps(out, indent=2))
