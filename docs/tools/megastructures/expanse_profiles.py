"""Compare exterior massing on all satellite grids without starting a game.

Each 41x41 height field records the highest solid block above the deck.
XOR of two stacks of binary slices counts the total vertical displacement.
A different material, name, or quarter turn alone cannot earn a new profile.
"""
from collections import Counter
from functools import lru_cache
from importlib import import_module
from itertools import product

from expanse import AIR, ELEVATION, designs, room_model

WIDTH = 41
AREA = WIDTH * WIDTH


def profile(upper):
    """Pack each column as a unary integer. Four views are enough for Jigsaw."""
    rotations = []
    for _ in range(4):
        bits = bytearray(AREA * 3)  # at most 20 blocks above the floor
        for (x, z), y in upper.items():
            offset = 3 * ((x + 20) + WIDTH * (z + 20))
            bits[offset:offset + 3] = ((1 << y) - 1).to_bytes(3, 'little')
        rotations.append(int.from_bytes(bits, 'little'))
        upper = {(-z, x): y for (x, z), y in upper.items()}
    return rotations


def shell(site, mod, name):
    model = room_model(site, mod, name)
    heights = {}
    for (x, y, z), (block, _) in model.blocks.items():
        if y > 0 and block not in AIR:
            heights[x, z] = max(heights.get((x, z), 0), y)
    return profile(heights)


def neighbors(plans):
    pairs = Counter()
    for plan in plans:
        for (x, z), group in plan.items():
            for pos in ((x + 1, z), (x, z + 1)):
                if pos in plan:
                    pairs[tuple(sorted((group, plan[pos])))] += 1
    return pairs


def compare(plans, pools, profiles):
    """Weight each adjacent pair once, sharing its weight across all candidates.

    This measures the design space, not a seed-dependent spawn probability:
    the live bag draws without replacement and tide can reroute around trees.
    """
    @lru_cache(None)
    def delta(a, b):
        return min((profiles[a][0] ^ side).bit_count() for side in profiles[b])

    distribution = Counter()
    repeats = Counter()
    for (i, j), count in neighbors(plans).items():
        weight = count / (len(pools[i]) * len(pools[j]))
        for a, b in product(pools[i], pools[j]):
            change = delta(a, b)
            distribution[change] += weight
            if change <= AREA:
                repeats[tuple(sorted((a, b)))] += weight
    return distribution, repeats


def inspect(site, top):
    mod = import_module('expanse_' + site)
    pools = [mod.POOLS[k] for k in sorted(mod.POOLS)]
    names = sorted({name for choices in pools for name in choices})
    profiles = {name: shell(site, mod, name) for name in names}
    plans = [{(x, z): group for x, z, _, _, _, group, _, _ in rows}
             for rows, _ in designs(site, mod)]
    dist, pairs = compare(plans, pools, profiles)
    total = sum(dist.values())
    diff = sum(amount * n for amount, n in dist.items()) / total / AREA
    print(f'{site}: {len(set(map(min, profiles.values())))}/{len(names)} profiles, '
          f'{total:.0f} neighbors, mean delta {diff:.2f}, <=1 block {sum(pairs.values()) / total:.2%}')
    for (a, b), n in pairs.most_common(top):
        print(f'  {a} + {b} ({n:.1f})')


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--top', type=int, default=4, help='show the most common similar candidate pairs')
    parser.add_argument('sites', nargs='*')
    args = parser.parse_args()
    for key in args.sites or ELEVATION:
        inspect(key, args.top)
