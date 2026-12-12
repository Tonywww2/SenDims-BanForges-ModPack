"""Build the Confluence-series SlashBlade meshes from Confluence's own item sprites.

Run from the instance root with Python, numpy and Pillow. Each blade is the
weapon's item sprite extruded pixel by pixel, the same way Minecraft builds a
handheld item model, then turned 45 degrees so the sprite's tip (top right)
points to -X and the grip sits on the native SlashBlade hand pivot (0, 0, 0).
The sprite's lower right side leads a Terraria swing, so it is the cutting edge
and faces +Y, the edge side of the native SlashBlade blade.

The OBJ UVs and the named blade's render.texture use the same Confluence sprite.
The 1.2.14 sword directory includes static *_standalone sprites for the two
animated blades. The former projectile/zenith textures no longer exist.
Sheaths are empty by design. Inventory groups use the vanilla sword pose: pommel
bottom left, tip top right, centred in the slot, 19 pixels across like the other SlashBlade icons.
"""
from __future__ import annotations

import argparse
import io
import json
import math
from pathlib import Path
from zipfile import ZipFile

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
DEFINITIONS = ROOT / 'kubejs/data/slashblade_sendims/slashblade/named_blades'
OUT = ROOT / 'kubejs/assets/sdbf/model/confluence_blades'
JAR_GLOB = 'ConfluenceOtherworld-forge-*.jar'

# blade id: (sprite under assets/confluence/textures/item/, total length, grip fraction from pommel)
BLADES = {
    'cf_starfury': ('sword/starfury', 290, .16),
    'cf_lights_bane': ('sword/lights_bane_standalone', 300, .14),
    'cf_blood_butcherer': ('sword/blood_butcherer_standalone', 310, .12),
    'cf_blade_of_grass': ('sword/blade_of_grass', 310, .12),
    'cf_muramasa': ('sword/muramasa', 300, .12),
    'cf_bee_keeper': ('sword/bee_keeper', 300, .14),
    'cf_phaseblade': ('phaseblade/green_phaseblade_item', 300, .16),
    'cf_volcano': ('sword/volcano', 340, .12),
    'cf_nights_edge': ('sword/nights_edge', 330, .12),
    'cf_breaker_blade': ('sword/breaker_blade', 380, .10),
    'cf_phasesaber': ('phasesaber/green_phasesaber_item', 320, .16),
    'cf_excalibur': ('sword/excalibur', 320, .14),
    'cf_true_nights_edge': ('sword/true_nights_edge', 350, .10),
    'cf_true_excalibur': ('sword/true_excalibur', 350, .14),
    'cf_terra_blade': ('sword/terra_blade', 340, .10),
}
DAMAGED_KEEP = .55  # broken blade keeps this share of the grip-to-tip length
EDGE_UP = np.diag((1.0, -1.0, -1.0))  # half turn about the blade axis: sprite lower right (edge) to +Y
# Inventory icon, measured in game: the icon groups are drawn flat around the slot centre at
# 0.008 slot widths per unit (0.128 slot pixels), +Y up; the item model's gui display transform
# does not reach them.
ICON_SIZE = 19 / .128  # bounding box in model units: 19 slot pixels, about the size of other SlashBlade icons
ICON_DEPTH = 15.42695  # same z as the other SlashBlade icons


class Mesh:
    def __init__(self):
        self.vertices, self.faces, self.uvs, self.normals = [], [], [], []

    def quad(self, corners, uvs, normal):
        """Add a planar quad as two triangles, wound counter-clockwise around normal."""
        corners = [np.asarray(c, float) for c in corners]
        face_normal = np.cross(corners[1] - corners[0], corners[2] - corners[0])
        if np.dot(face_normal, normal) < 0:
            corners, uvs = corners[::-1], uvs[::-1]
        base = len(self.vertices)
        self.vertices.extend(tuple(c) for c in corners)
        for tri in ((0, 1, 2), (0, 2, 3)):
            self.faces.append(tuple(base + i for i in tri))
            self.uvs.append(tuple(uvs[i] for i in tri))
            self.normals.append(tuple(np.asarray(normal, float) / np.linalg.norm(normal)))

    def transformed(self, matrix, offset):
        result = Mesh()
        result.vertices = [tuple(matrix @ np.asarray(v) + offset) for v in self.vertices]
        result.faces, result.uvs = list(self.faces), list(self.uvs)
        result.normals = []
        for n in self.normals:
            m = np.linalg.inv(matrix).T @ np.asarray(n)
            result.normals.append(tuple(m / np.linalg.norm(m)))
        return result


def confluence_jar():
    jars = sorted((ROOT / 'mods').glob(JAR_GLOB))
    if not jars:
        raise SystemExit('Confluence jar not found in mods/')
    return jars[-1]


def load_sprite(jar, sprite):
    name = f'assets/confluence/textures/item/{sprite}.png'
    data = (jar / name).read_bytes() if jar.is_dir() else ZipFile(jar).read(name)
    image = Image.open(io.BytesIO(data)).convert('RGBA')
    width, height = image.size
    frame = image.crop((0, 0, width, width)) if height > width else image
    return np.asarray(frame), width, height


def build(sprite, length, grip, keep=1.0):
    pixels, width, height = sprite
    opaque = pixels[:, :, 3] >= 128
    ys, xs = np.nonzero(opaque)
    d = np.array((1.0, -1.0)) / math.sqrt(2)     # bottom-left to top-right in image space
    n = np.array((1.0, 1.0)) / math.sqrt(2)
    centers = np.stack((xs + .5, ys + .5), 1)
    s = centers @ d
    s_min, s_max = s.min() - .5, s.max() + .5
    k = length / (s_max - s_min)
    s_grip = s_min + grip * (s_max - s_min)
    t_mid = (centers @ n).mean()
    depth = min(max(k, 6.0), 12.0) / 2
    limit = s_grip + keep * (s_max - s_grip) if keep < 1 else math.inf

    def to_model(x, y, z):
        p = np.array((x, y))
        return np.array((-(p @ d - s_grip) * k, -(p @ n - t_mid) * k, z))

    def uv(x, y):
        return (x / width, 1 - y / height)

    grid_y, grid_x = np.mgrid[0:opaque.shape[0], 0:opaque.shape[1]]
    keep_mask = opaque & ((grid_x + .5) * d[0] + (grid_y + .5) * d[1] <= limit)
    mesh = Mesh()
    rows, cols = keep_mask.shape
    # Front and back faces: greedy runs per row keep the triangle count low.
    for y in range(rows):
        x = 0
        while x < cols:
            if not keep_mask[y, x]:
                x += 1
                continue
            start = x
            while x < cols and keep_mask[y, x]:
                x += 1
            for z, normal in ((depth, (0, 0, 1)), (-depth, (0, 0, -1))):
                corners = [to_model(start, y, z), to_model(x, y, z), to_model(x, y + 1, z), to_model(start, y + 1, z)]
                uvs = [uv(start, y), uv(x, y), uv(x, y + 1), uv(start, y + 1)]
                mesh.quad(corners, uvs, normal)
    # Side walls wherever an opaque pixel meets a transparent one.
    for y in range(rows):
        for x in range(cols):
            if not keep_mask[y, x]:
                continue
            for dx, dy, a, b in ((0, -1, (x, y), (x + 1, y)), (0, 1, (x, y + 1), (x + 1, y + 1)),
                                 (-1, 0, (x, y), (x, y + 1)), (1, 0, (x + 1, y), (x + 1, y + 1))):
                nx, ny = x + dx, y + dy
                if 0 <= nx < cols and 0 <= ny < rows and keep_mask[ny, nx]:
                    continue
                corners = [to_model(*a, depth), to_model(*b, depth), to_model(*b, -depth), to_model(*a, -depth)]
                outward = to_model(x + .5 + dx, y + .5 + dy, 0) - to_model(x + .5, y + .5, 0)
                uvs = [uv(x + .25, y + .25), uv(x + .75, y + .25), uv(x + .75, y + .75), uv(x + .25, y + .75)]
                mesh.quad(corners, uvs, outward)
    return mesh.transformed(EDGE_UP, np.zeros(3))


def icon(mesh):
    """Vanilla sword pose in the inventory: pommel bottom left, tip top right at 45 degrees, centred.

    The held mesh is turned in its own plane (the sprite keeps its front face to +Z), its depth
    is flattened to +-2, and it is scaled so its bounding box is ICON_SIZE wide, centred on the slot.
    """
    turn = math.radians(45.0) - math.pi  # the held tip points to -X
    rotation = np.array([[math.cos(turn), -math.sin(turn), 0],
                         [math.sin(turn), math.cos(turn), 0], [0, 0, 1]])
    rotated = np.asarray(mesh.vertices) @ rotation.T
    low, high = rotated.min(0), rotated.max(0)
    center = (low + high) / 2
    depth_scale = 2.0 / max(abs(low[2] - center[2]), abs(high[2] - center[2]))
    scale = ICON_SIZE / (high - low)[:2].max()
    matrix = np.diag((scale, scale, depth_scale)) @ rotation
    offset = np.array((0.0, 0.0, ICON_DEPTH)) - np.diag((scale, scale, depth_scale)) @ center
    return mesh.transformed(matrix, offset)


def obj_text(groups, sprite):
    lines = ['# Confluence-series blade: extruded from Confluence item sprite ' + sprite + '.',
             '# Texture is Confluence\'s own file (not copied). Grip pivot: 0 0 0. Tip: -X.',
             '# Empty sheath by design. All native render groups included.']
    vo = to = no = 0
    body = []
    for name, mesh in groups.items():
        body.append('g ' + name)
        body.extend('v ' + ' '.join(f'{c:.6f}' for c in v) for v in mesh.vertices)
        for uv in mesh.uvs:
            body.extend(f'vt {u:.6f} {v:.6f}' for u, v in uv)
        body.extend('vn ' + ' '.join(f'{c:.6f}' for c in nrm) for nrm in mesh.normals)
        for index, ids in enumerate(mesh.faces):
            body.append('f ' + ' '.join(f'{i + vo + 1}/{to + index * 3 + j + 1}/{no + index + 1}'
                                        for j, i in enumerate(ids)))
        vo += len(mesh.vertices)
        to += len(mesh.faces) * 3
        no += len(mesh.faces)
    return '\n'.join(lines + body) + '\n'


def preview(path, meshes, sprites):
    """Front view of every held mesh at one scale, grip marked red, native tachi length in grey."""
    cell_w, cell_h, scale = 260, 120, .7
    sheet = Image.new('RGB', (cell_w * 3, cell_h * 5), (52, 54, 64))
    draw = ImageDraw.Draw(sheet)
    for i, (key, mesh) in enumerate(meshes.items()):
        ox, oy = (i % 3) * cell_w + 220, (i // 3) * cell_h + 60
        draw.line((ox - 291 * scale, oy + 40, ox + 42 * scale, oy + 40), fill=(120, 120, 120), width=2)
        pixels, width, height = sprites[key]
        for face, uv, nrm in zip(mesh.faces, mesh.uvs, mesh.normals):
            if nrm[2] < .9:
                continue
            pts = [(ox + mesh.vertices[f][0] * scale, oy - mesh.vertices[f][1] * scale) for f in face]
            u = sum(c[0] for c in uv) / 3
            v = sum(c[1] for c in uv) / 3
            px = pixels[min(int((1 - v) * height), pixels.shape[0] - 1), min(int(u * width), width - 1)]
            draw.polygon(pts, fill=tuple(int(c) for c in px[:3]))
        draw.ellipse((ox - 3, oy - 3, ox + 3, oy + 3), fill=(255, 40, 40))
        draw.text(((i % 3) * cell_w + 4, (i // 3) * cell_h + 4), key, fill=(255, 255, 255))
    sheet.save(path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, default=OUT)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--preview', type=Path)
    mode.add_argument('--check', action='store_true', help='Verify named blade resources and generated meshes without writing files')
    parser.add_argument('--jar', type=Path, help='Confluence jar or an extracted copy (defaults to mods/)')
    args = parser.parse_args()
    jar = args.jar or confluence_jar()
    errors = []
    if not args.check:
        args.out.mkdir(parents=True, exist_ok=True)
    meshes, sprites = {}, {}
    for key, (sprite, length, grip) in BLADES.items():
        if args.check:
            definition = DEFINITIONS / f'{key}.json'
            if not definition.is_file():
                errors.append(f'{key}: missing named blade definition')
            else:
                render = json.loads(definition.read_text(encoding='utf-8-sig')).get('render', {})
                if render.get('texture') != f'confluence:textures/item/{sprite}.png':
                    errors.append(f'{key}: unexpected render.texture {render.get("texture")}')
                if render.get('model') != f'sdbf:model/confluence_blades/{key}.obj':
                    errors.append(f'{key}: unexpected render.model {render.get("model")}')
        try:
            data = load_sprite(jar, sprite)
        except (KeyError, FileNotFoundError):
            if not args.check:
                raise
            errors.append(f'{key}: missing Confluence sprite {sprite}.png')
            continue
        blade = build(data, length, grip)
        damaged = build(data, length, grip, DAMAGED_KEEP)
        groups = {'blade': blade, 'blade_damaged': damaged, 'sheath': Mesh(),
                  'item_blade': icon(blade), 'item_bladens': icon(blade), 'item_damaged': icon(damaged)}
        output = args.out / f'{key}.obj'
        text = obj_text(groups, sprite)
        if args.check:
            if not output.is_file() or output.read_text(encoding='utf-8') != text:
                errors.append(f'{key}: missing or outdated OBJ for {sprite}.png')
            continue
        output.write_text(text, encoding='utf-8', newline='\n')
        meshes[key] = blade
        sprites[key] = data
        xs = np.asarray(blade.vertices)[:, 0]
        print(key, f'triangles {len(blade.faces)}', f'tip {xs.min():.1f}', f'pommel {xs.max():.1f}')
    if errors:
        raise SystemExit('\n'.join(errors))
    if args.check:
        print(f'Checked {len(BLADES)} Confluence blade definitions and meshes against {jar.name}')
    if args.preview:
        preview(args.preview, meshes, sprites)


if __name__ == '__main__':
    main()
