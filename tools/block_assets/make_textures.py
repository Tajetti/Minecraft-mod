"""Textures drawn by code (no AI sheet needed). Needs Pillow. Run from the repo root:
    python3 tools/block_assets/make_textures.py

  spear_tip.png      knapped flint point: dark blue-gray facets with light chipped edges
  drying_hide.png    the fur rug cut into an animal pelt shape (body + 4 legs), transparent around it
"""
import math
import os
import random

from PIL import Image

OUT = os.path.join(os.path.dirname(__file__), "..", "..", "src", "main", "resources", "assets",
                   "primordial", "textures", "block")


def spear_tip():
    rng = random.Random(7)
    size = 16
    # flint facets: each pixel takes the shade of its nearest "flake" center
    flakes = [(rng.uniform(0, size), rng.uniform(0, size), rng.choice([0, 1, 1, 2, 2, 3])) for _ in range(11)]
    shades = [(52, 55, 64), (68, 72, 82), (88, 93, 104), (118, 124, 134)]
    img = Image.new("RGB", (size, size))
    px = img.load()
    for y in range(size):
        for x in range(size):
            d = sorted((math.hypot(x - fx, y - fy), i) for i, (fx, fy, _) in enumerate(flakes))
            shade = shades[flakes[d[0][1]][2]]
            if d[1][0] - d[0][0] < 0.45:  # flake ridge: light chipped edge
                shade = (150, 156, 166)
            px[x, y] = shade
    img.save(os.path.join(OUT, "spear_tip.png"))


def drying_hide():
    rug = Image.open(os.path.join(OUT, "fur_rug.png")).convert("RGBA")
    w, h = rug.size
    px = rug.load()
    cx, cy = (w - 1) / 2, (h - 1) / 2
    legs = [(w * 0.16, h * 0.14), (w * 0.84, h * 0.14), (w * 0.16, h * 0.86), (w * 0.84, h * 0.86)]
    for y in range(h):
        for x in range(w):
            body = ((x - cx) / (w * 0.34)) ** 2 + ((y - cy) / (h * 0.44)) ** 2 <= 1
            leg = any(math.hypot(x - lx, y - ly) <= w * 0.11 for lx, ly in legs)
            if not (body or leg):
                px[x, y] = (0, 0, 0, 0)
    rug.save(os.path.join(OUT, "drying_hide.png"))


if __name__ == "__main__":
    spear_tip()
    drying_hide()
    print("wrote spear_tip.png and drying_hide.png")
