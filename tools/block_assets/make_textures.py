"""Textures drawn by code (no AI sheet needed). Needs Pillow. Run from the repo root:
    python3 tools/block_assets/make_textures.py

  spear_tip.png      knapped flint point: dark blue-gray facets with light chipped edges
  drying_hide.png    the fur rug cut into an animal pelt shape (body + 4 legs), transparent around it
  skull_face.png     front of the skull, Minecraft-skeleton style (square eyes, wide mouth)
  skeleton_bone.png  plain light-gray bone for the skull sides and the limbs
  skeleton_ribs.png  front of the ribcage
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


# vanilla-skeleton-like grays
SK_LIGHT, SK_MID, SK_SHADE, SK_DARK = (206, 206, 206), (184, 184, 184), (150, 150, 150), (40, 40, 40)


def _noise_fill(img, rng, colors, weights):
    px = img.load()
    for y in range(img.size[1]):
        for x in range(img.size[0]):
            px[x, y] = rng.choices(colors, weights)[0]


def skull_face():
    """Front of the skull, in the style of the Minecraft skeleton: square eyes, nose, wide mouth."""
    rng = random.Random(3)
    img = Image.new("RGB", (16, 16))
    _noise_fill(img, rng, [SK_LIGHT, SK_MID], [3, 1])
    px = img.load()
    for x in range(16):
        px[x, 15] = SK_SHADE
    for ex in (3, 10):                          # eyes: 3 x 2 black squares
        for y in (7, 8):
            for x in range(ex, ex + 3):
                px[x, y] = SK_DARK
    for x, y in ((7, 10), (8, 10)):             # nose
        px[x, y] = SK_SHADE
    for x in range(4, 12):                      # mouth: dark row with teeth gaps
        px[x, 12] = SK_DARK
        px[x, 13] = SK_DARK if x in (4, 11) else (SK_LIGHT if x % 2 else SK_DARK)
    img.save(os.path.join(OUT, "skull_face.png"))


def skeleton_bone():
    """Plain bone surface for the skull sides and the limbs."""
    rng = random.Random(4)
    img = Image.new("RGB", (16, 16))
    _noise_fill(img, rng, [SK_LIGHT, SK_MID, SK_SHADE], [5, 3, 1])
    img.save(os.path.join(OUT, "skeleton_bone.png"))


def skeleton_ribs():
    """Front of the ribcage: horizontal ribs and the spine over a dark gap."""
    img = Image.new("RGB", (16, 16), SK_DARK)
    px = img.load()
    for y in range(16):
        for x in range(16):
            rib = y % 4 in (0, 1)
            spine = x in (7, 8)
            edge = x in (0, 15)
            if rib or spine or edge:
                px[x, y] = SK_LIGHT if (rib and y % 4 == 0) or spine else SK_MID
    img.save(os.path.join(OUT, "skeleton_ribs.png"))


if __name__ == "__main__":
    spear_tip()
    drying_hide()
    skull_face()
    skeleton_bone()
    skeleton_ribs()
    print("wrote spear_tip, drying_hide, skull_face, skeleton_bone and skeleton_ribs")
