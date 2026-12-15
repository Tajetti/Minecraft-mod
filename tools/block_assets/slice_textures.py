"""Slices an AI-generated 4x3 texture sheet into 32x32 block textures.

Needs Pillow (pip install pillow). Run from the repo root:
    python3 tools/block_assets/slice_textures.py tools/block_assets/source/sheet_01.webp

Writes src/main/resources/assets/primordial/textures/block/<name>.png
"""
import os
import sys

from PIL import Image

SIZE = 32
OUT = os.path.join(os.path.dirname(__file__), "..", "..", "src", "main", "resources", "assets",
                   "primordial", "textures", "block")

# sheet_01 order, left to right, top to bottom
NAMES = ["cave_painting_mammoth", "cave_painting_hunter", "cave_painting_sun", "cave_painting_moon",
         "cave_painting_skaal", "carved_stone", "carved_stone_sun", "carved_stone_moon",
         "carved_stone_fire", "carved_stone_thunder", "thatch_top", "thatch_side"]


def to_pixel_art(tile):
    small = tile.resize((SIZE, SIZE), Image.BOX)
    return small.quantize(colors=20, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).convert("RGB")


def main(sheet_path):
    sheet = Image.open(sheet_path).convert("RGB")
    tw, th = sheet.size[0] // 4, sheet.size[1] // 3
    os.makedirs(OUT, exist_ok=True)
    tiles = {}
    for i, name in enumerate(NAMES):
        row, col = divmod(i, 4)
        tile = sheet.crop((col * tw, row * th, (col + 1) * tw, (row + 1) * th))
        tiles[name] = tile.resize((SIZE, SIZE), Image.BOX)
        to_pixel_art(tile).save(os.path.join(OUT, f"{name}.png"))

    # plain cave stone: each drawing sits in a different spot of the 5 painting tiles, so for every
    # pixel the candidate closest to the overall rock color is rock, not paint
    paintings = [tiles[n].load() for n in NAMES if n.startswith("cave_painting")]
    allpx = sorted((p[x, y] for p in paintings for x in range(SIZE) for y in range(SIZE)), key=sum)
    rock = allpx[len(allpx) // 2]
    dist = lambda c: sum((a - b) ** 2 for a, b in zip(c, rock))
    stone = Image.new("RGB", (SIZE, SIZE))
    sp = stone.load()
    for y in range(SIZE):
        for x in range(SIZE):
            sp[x, y] = min((p[x, y] for p in paintings), key=dist)
    stone.quantize(colors=20, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).convert("RGB") \
        .save(os.path.join(OUT, "cave_stone.png"))
    print(f"wrote {len(NAMES) + 1} textures to {os.path.normpath(OUT)}")


if __name__ == "__main__":
    main(sys.argv[1])
