"""Shared structural bays, clipped at real Jigsaw seams. No new worldgen footprint."""
from importlib import import_module

from assemble import Model, emit

# Relative to each furnished room. The last five rows replace its exterior wall.
# The next three rows and the common centreline are owned by the seven-row socket.
SIDE, START, FACE, MID = 15, 16, 20, 24
BACK = {'north': 'south', 'south': 'north', 'east': 'west', 'west': 'east'}
AIR = {'air', 'minecraft:air', 'structure_void', 'minecraft:structure_void'}


def turn(state):
    """Reverse the opposite half including directional trim, without mirroring its handedness."""
    block, attrs = state
    return block, tuple(sorted((BACK.get(key, key), BACK.get(value, value)) for key, value in attrs))


def section(site, zone):
    model = Model()
    import_module('hall_' + site).build(model, zone)
    if model.nbt:
        raise ValueError((site, zone, 'block entity in shared structure'))
    wing, bay = Model(), Model()
    for (x, y, z), state in model.blocks.items():
        if not (-SIDE <= x <= SIDE and 0 <= z <= MID and -3 <= y <= 20):
            raise ValueError((site, zone, 'bay out of bounds', x, y, z))
        if z < START and (y < 14 or state[0] in AIR):
            raise ValueError((site, zone, 'roof enters furnishings', x, y, z))
        if state[0] in AIR:
            continue
        if z <= FACE:
            wing.blocks[x, y, z] = state
        elif z == MID:
            if model.blocks.get((-x, y, z)) != turn(state):
                raise ValueError((site, zone, 'asymmetric centreline', x, y, z, state))
            bay.blocks[x, y, 0] = state
        else:
            bay.blocks[x, y, z-MID] = state
            bay.blocks[-x, y, MID-z] = turn(state)

    def solid(x, y, z):
        return model.blocks.get((x, y, z), ('air', ()))[0] not in AIR

    for z in range(START, MID + 1):
        for x in range(-SIDE, SIDE + 1):
            if not solid(x, 0, z) or not any(solid(x, y, z) for y in range(9, 21)):
                raise ValueError((site, zone, 'missing deck or roof', x, z))
            clear = 7 if abs(x) <= 7 else 3 if z == START and abs(x) <= 9 else 0
            if any(solid(x, y, z) for y in range(1, clear + 1)):
                raise ValueError((site, zone, 'blocked common hall', x, z))
    if not any(z <= 4 for x, y, z in wing.blocks):
        raise ValueError((site, zone, 'roof has no central support run'))
    return wing, bay


def export_halls(directory, site, zones, joint):
    for zone in sorted(zones):
        wing, bay = section(site, zone)
        joint(bay, site, (0, 1, -3), 'north', False)
        joint(bay, site, (0, 1, 3), 'south', False)
        emit(directory / f'wing_{zone}.nbt', wing, (-SIDE, -3, 0), (SIDE, 20, FACE))
        emit(directory / f'bay_{zone}.nbt', bay, (-SIDE, -3, -3), (SIDE, 20, 3))
