"""Build the approved Nameless series from original low-poly geometry.

Run from the instance root with Python, Pillow, NumPy and SciPy. OBJ -X points
toward the blade tip. The native guard at x=-36 and pommel near x=42
anchor the approximately 255:78 tachi proportions and native hand pivot.
"""

import argparse
import math
from pathlib import Path

import numpy as np

import crownless_model

from nameless_stage_models import DESIGNS, StageModel
from generate_damnation_models import Mesh


ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / "kubejs/assets/sdbf/model/nameless"
STAGES = (*DESIGNS, "king")


def inventory(blade, scabbard, broken):
    # Keep the tip up-right and the grip down-left in item rendering.
    roll, turn = math.radians(12), math.radians(-135)
    cr, sr, ct, st = math.cos(roll), math.sin(roll), math.cos(turn), math.sin(turn)
    spin = np.array(((ct, -st*cr, st*sr), (st, ct*cr, -ct*sr), (0, sr, cr)))
    blade_points = np.asarray(blade.vertices) @ spin.T
    sheath_points = (np.asarray(scabbard.vertices) + (11, -16, -14)) @ spin.T
    projected = np.concatenate((blade_points, sheath_points))
    lo, hi = projected.min(0), projected.max(0)
    center = (hi + lo)/2
    scale = 112 / max((hi-lo)[:2])

    def icon(mesh):
        result = Mesh()
        result.add(mesh, lambda p: (spin @ p - center)*scale + (0, 2.5, 13))
        return result

    return {"item_blade": crossed_icon(blade, scabbard, spin, blade_points),
            "item_bladens": icon(blade),
            "item_damaged": icon(broken)}


def crossed_icon(blade, scabbard, spin, blade_points):
    # Centre each silhouette on its own diagonal. Separate their depth ranges
    # so the intact blade always sits in front where the diagonals cross.
    sheath_spin = np.array(((0, -1, 0), (1, 0, 0), (0, 0, 1))) @ spin
    sheath_points = np.asarray(scabbard.vertices) @ sheath_spin.T
    blade_low, blade_high = blade_points.min(0), blade_points.max(0)
    sheath_low, sheath_high = sheath_points.min(0), sheath_points.max(0)
    blade_center = (blade_low + blade_high) / 2
    sheath_center = (sheath_low + sheath_high) / 2
    blade_center[2] = blade_low[2]
    sheath_center[2] = sheath_high[2] + 3
    span = np.maximum(blade_high - blade_low, sheath_high - sheath_low)
    scale = min(112 / span[0], 102 / span[1])
    offset = (0, 6, 13)
    result = Mesh()
    result.add(scabbard, lambda p: (sheath_spin @ p - sheath_center) * scale + offset)
    result.add(blade, lambda p: (spin @ p - blade_center) * scale + offset)
    return result


def model(stage):
    design = crownless_model if stage == "king" else StageModel(stage)
    groups = design.parts()
    groups.update(inventory(groups["blade"], groups["sheath"], groups["blade_damaged"]))
    return groups, design.texture()


def write_obj(path, groups):
    lines = ["# Nameless series: original geometry, native tachi grip and render groups."]
    count = 0
    texcoords = {}
    faces = []
    for name, mesh in groups.items():
        mesh.validate()
        lines.extend("v " + " ".join(f"{v:.6f}" for v in p) for p in mesh.vertices)
        faces.append(f"g {name}")
        for ids, coordinates in zip(mesh.faces, mesh.uvs):
            corners = []
            for vertex, coord in zip(ids, coordinates):
                key = tuple(round(v, 6) for v in coord)
                index = texcoords.setdefault(key, len(texcoords)+1)
                corners.append(f"{vertex+count+1}/{index}")
            faces.append("f " + " ".join(corners))
        count += len(mesh.vertices)
    lines.extend(f"vt {u:.6f} {v:.6f}" for u, v in texcoords)
    path.write_text("\n".join(lines + faces) + "\n", encoding="ascii", newline="\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=ASSETS)
    parser.add_argument("--stage", choices=STAGES)
    args = parser.parse_args()
    out = args.out
    out.mkdir(parents=True, exist_ok=True)
    for stage in (args.stage,) if args.stage else STAGES:
        groups, atlas = model(stage)
        write_obj(out / f"nameless_{stage}.obj", groups)
        atlas.save(out / f"nameless_{stage}.png", optimize=True)
        print(stage, f"blade {len(groups['blade'].faces)} / sheath {len(groups['sheath'].faces)} / "
                     f"total {sum(len(mesh.faces) for mesh in groups.values())} triangles")


if __name__ == "__main__":
    main()
