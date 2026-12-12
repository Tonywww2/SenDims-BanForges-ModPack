"""Check the four predeclared sites in two closed test worlds. Fail on missing FULL chunks."""
import argparse
from collections import Counter
import json
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'runtime_memory/world_speed'))
from worlds import SITES, aligned, load_chunk
from analyze_worlds import digest

TARGETS = {'confluence:' + key for key in ('marble_cave', 'granite_cave', 'shimmer_lake', 'crimson_cave')}


def inspect_pair(worlds, x, z, radius):
    totals = Counter()
    extra = []
    targets = []
    changed = Counter()
    for cx in range(x // 16 - radius, x // 16 + radius + 1):
        for cz in range(z // 16 - radius, z // 16 + radius + 1):
            chunks = [load_chunk(path, cx, cz) for path in worlds]
            if any(str(c['Status']) not in ('full', 'minecraft:full') for c in chunks):
                raise ValueError((cx, cz, 'Missing full chunk'))
            totals['full_pairs'] += 1
            a, b = [{str(k): v for k, v in c['structures']['starts'].items()
                     if str(v.get('id', 'INVALID')) != 'INVALID'} for c in chunks]
            totals['baseline_starts'] += len(a)
            totals['patched_starts'] += len(b)
            if a.keys() != b.keys():
                extra.append(dict(chunk=[cx, cz], only_baseline=sorted(a.keys() - b.keys()),
                                  only_patched=sorted(b.keys() - a.keys())))
            for name in sorted(TARGETS & a.keys() & b.keys()):
                va, vb = a[name], b[name]
                targets.append(dict(chunk=[cx, cz], id=name, baseline_parts=len(va['Children']),
                                    patched_parts=len(vb['Children']),
                                    matching_children=digest(va['Children']) == digest(vb['Children']),
                                    matching_start=digest(va) == digest(vb)))
            for key, size, bits in [('block_states', 4096, 4), ('biomes', 64, 1)]:
                parts = [{int(sec['Y']): sec[key] for sec in c['sections'] if key in sec} for c in chunks]
                if not parts[0] or parts[0].keys() != parts[1].keys():
                    raise ValueError((cx, cz, 'Missing section', key))
                count = 0
                for y in parts[0]:
                    names, (left, right) = aligned([p[y] for p in parts], size, bits)
                    delta = left != right
                    if not delta.any():
                        continue
                    count += int(np.count_nonzero(delta))
                    if key == 'block_states':
                        sources = [json.loads(n)['Name'] for n in names]
                        for (u, v), total in Counter(zip(left[delta], right[delta])).items():
                            if sources[u].startswith('confluence:') or sources[v].startswith('confluence:'):
                                changed[sources[u], sources[v]] += total
                totals[key + '_different'] += count
                totals[key + '_affected_chunks'] += int(count > 0)
    return dict(totals=totals, changed_starts=extra, same_target_ids=targets,
                confluence_state_changes=[[u, v, n] for (u, v), n in changed.most_common()])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('baseline', type=Path)
    parser.add_argument('patched', type=Path)
    args = parser.parse_args()
    results = {}
    for site, settings in SITES.items():
        results[site] = inspect_pair([args.baseline, args.patched], *settings)
        print('Compared ' + site, file=sys.stderr, flush=True)
    print(json.dumps(results, indent=2))
