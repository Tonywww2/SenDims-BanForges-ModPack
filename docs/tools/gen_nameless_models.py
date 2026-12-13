"""Build five original low-poly storm greatswords for the Nameless series.

Run from the instance root with Python, Pillow and NumPy. OBJ -X points
toward the tip. The sheath slot carries only the short back sling.
"""

import argparse
import math
from pathlib import Path

import numpy as np

from nameless_stage_models import STAGES, parts
from gen_nameless_textures import texture
from generate_damnation_models import Mesh


ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / "kubejs/assets/sdbf/model/nameless"


def inventory(blade, broken):
    # Keep the tip up-right and the grip down-left in item rendering.
    roll, turn = math.radians(12), math.radians(-135)
    cr, sr, ct, st = math.cos(roll), math.sin(roll), math.cos(turn), math.sin(turn)
    spin = np.array(((ct, -st*cr, st*sr), (st, ct*cr, -ct*sr), (0, sr, cr)))
    blade_points = np.asarray(blade.vertices) @ spin.T
    # The intact and damaged groups retain the intact sword's hand origin.
    lo, hi = blade_points.min(0), blade_points.max(0)
    center = (hi + lo)/2
    scale = 112 / max((hi-lo)[:2])

    def icon(mesh):
        result = Mesh()
        result.add(mesh, lambda p: (spin @ p - center)*scale + (0, 2.5, 13))
        return result

    # SlashBlade still requests both group names, even for a single silhouette.
    sword = icon(blade)
    return {"item_blade": sword, "item_bladens": sword, "item_damaged": icon(broken)}


def model(stage):
    index = STAGES.index(stage)
    groups = parts(index)
    groups.update(inventory(groups["blade"], groups["blade_damaged"]))
    return groups, texture(index)


def write_obj(path, groups):
    lines = ["# Nameless series: original geometry, greatsword, native hand pivot and render groups."]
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
        print(stage, f"blade {len(groups['blade'].faces)} / strap {len(groups['sheath'].faces)} / "
                     f"total {sum(len(mesh.faces) for mesh in groups.values())} triangles")


if __name__ == "__main__":
    main()
