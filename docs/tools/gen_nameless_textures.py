"""Bake reference art into opaque, edge-padded texture atlases."""

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance
from scipy.ndimage import distance_transform_edt


def section_outline(sections):
    return [(x, top) for x, top, _ in sections] + [
        (x, bottom) for x, _, bottom in reversed(sections)
    ]


def extend_colors(pixels, valid):
    nearest = distance_transform_edt(~valid, return_distances=False, return_indices=True)
    return pixels[tuple(nearest)]


def clean_surface(patch, color_sigma):
    """Even out nearby shades without mixing the metal with inlaid colors."""
    radius = 6
    spatial_sigma = 2.8
    pixels = np.asarray(patch, dtype=np.float32)
    height, width, _ = pixels.shape
    padded = np.pad(pixels, ((radius, radius), (radius, radius), (0, 0)), mode="edge")
    colors = np.zeros_like(pixels)
    weights = np.zeros((height, width), dtype=np.float32)
    for y in range(-radius, radius+1):
        for x in range(-radius, radius+1):
            distance = x*x + y*y
            if distance > radius*radius:
                continue
            neighbor = padded[radius+y:radius+y+height, radius+x:radius+x+width]
            color_distance = np.mean((neighbor-pixels)**2, axis=2)
            weight = np.exp(-distance/(2*spatial_sigma**2) - color_distance/(2*color_sigma**2))
            colors += neighbor * weight[:, :, None]
            weights += weight
    return Image.fromarray(np.round(colors / weights[:, :, None]).astype(np.uint8))


def bake_atlas(reference, patches, size, outlines):
    width, height = size
    atlas = np.zeros((height, width, 3), dtype=np.uint8)
    filled = np.zeros((height, width), dtype=bool)
    with Image.open(reference) as image:
        source = image.convert("RGB")
        for part, (crop, (left, top, right, bottom)) in patches.items():
            patch = source.crop(crop)
            mask = Image.new("1", patch.size)
            silhouette = [(x-crop[0], y-crop[1]) for x, y in outlines[part]]
            ImageDraw.Draw(mask).polygon(silhouette, fill=1)
            # Ignore the antialiased edge of the concept art before resampling.
            interior = distance_transform_edt(np.asarray(mask)) >= 3
            solid = Image.fromarray(extend_colors(np.asarray(patch), interior))
            solid = solid.resize((right-left, bottom-top), Image.Resampling.BOX)
            # Keep the narrower wrap seams and bevel highlights legible.
            color_sigma = 12.0 if part in ("guard", "grip") else 19.0
            solid = clean_surface(solid, color_sigma)
            # Account for normal-based shading of the opaque model material.
            solid = ImageEnhance.Brightness(solid).enhance(1.07)
            atlas[top:bottom, left:right] = np.asarray(solid)
            filled[top:bottom, left:right] = True
    # Use all available gutters for dilation, keeping UV positions unchanged.
    return Image.fromarray(extend_colors(atlas, filled))


def atlas_uv(patch, size, x, y):
    (a,b,c,d),(u,v,r,t) = patch
    return ((u+(x-a)*(r-u)/(c-a))/size[0], 1-(v+(y-b)*(t-v)/(d-b))/size[1])
