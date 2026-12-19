"""Masks sampled by the foliage, footpath and shoreline shaders."""

import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import distance_transform_edt


def canopy(d):
    ar = np.zeros((1024, 1024), dtype=np.float32)
    for x, y, z, h, k, theta in d["trees"]:
        if h < 2.25:
            continue
        xp = (x + 570 - 0.105 * h) * 0.853333
        yp = (z + 625 - 0.16 * h) * 0.853333
        r = (0.28 if k != 1 else 0.22) * h
        i0 = max(0, int(xp - r - 0.5))
        i1 = min(1024, int(xp + r + 1.5))
        j0 = max(0, int(yp - r - 0.5))
        j1 = min(1024, int(yp + r + 1.5))
        if i1 <= i0 or j1 <= j0:
            continue
        yy, xx = np.ogrid[j0:j1, i0:i1]
        v = ((xx + 0.5 - xp) ** 2 + (yy + 0.5 - yp) ** 2) / (r * r)
        ar[j0:j1, i0:i1] += np.maximum(0, 1 - v) ** 0.63
    return np.round((1 - np.exp(-ar * 1.2)) * 255).astype("uint8")


def bank(d):
    mask = Image.new("L", (384, 512))
    for ring in d["lakes"]:
        ImageDraw.Draw(mask).polygon([(x + 12, z + 780) for x, z in ring], fill=255)
    return np.minimum(distance_transform_edt(np.asarray(mask)) * 23, 255).astype("uint8")


def refresh(d):
    for name, m in (("bank", bank(d)), ("crown", canopy(d))):
        Image.fromarray(m).save("textures/" + name + ".png")
