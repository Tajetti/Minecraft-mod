"""Cuts AI-generated item icons (grid sheet on a flat magenta background) into 32x32 item textures
with a transparent background. Needs Pillow. Run from the repo root:
    python3 tools/block_assets/slice_items.py tools/block_assets/source/items_01.webp
"""
import os
import sys

from PIL import Image

SIZE = 32
OUT = os.path.join(os.path.dirname(__file__), "..", "..", "src", "main", "resources", "assets",
                   "primordial", "textures", "item")
# sheet -> (columns, rows, names left to right, top to bottom; None = empty tile)
SHEETS = {
    "items_01": (2, 2, ["totem_stone_sun", "totem_stone_moon", "totem_stone_heat", "totem_stone_thunder"]),
    "items_02": (4, 2, ["flint_knife", "plant_fiber", "plant_cord", "flint_axe",
                        "flint_pickaxe", "flint_shovel", "fire_starter", None]),
}


def is_background(r, g, b):
    # pure magenta and the pinkish anti-aliased fringe around the item
    return r > 120 and b > 120 and r - g > 60 and b - g > 60


# items drawn turned the wrong way: mirrored across the handle's diagonal (the handle stays put)
TRANSFORMS = {"flint_axe": Image.Transpose.TRANSVERSE}


def cut(tile):
    t = tile.convert("RGBA")
    px = t.load()
    for y in range(t.size[1]):
        for x in range(t.size[0]):
            r, g, b, _ = px[x, y]
            if is_background(r, g, b):
                px[x, y] = (0, 0, 0, 0)
                continue
            # despill: edge pixels blended with the magenta background get a purple tint; the magenta
            # part is what red and blue have in common above green, so take it out of both
            spill = min(r, b) - g
            if spill > 0:
                px[x, y] = (r - spill, g, b - spill, 255)
    return t.crop(t.getbbox())


def to_icon(item):
    inner = SIZE - 2
    w, h = item.size
    k = inner / max(w, h)
    small = item.resize((max(1, round(w * k)), max(1, round(h * k))), Image.BOX)
    px = small.load()
    for y in range(small.size[1]):
        for x in range(small.size[0]):
            r, g, b, a = px[x, y]
            px[x, y] = (r, g, b, 255) if a >= 140 and not is_background(r, g, b) else (0, 0, 0, 0)
    canvas = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    canvas.alpha_composite(small, ((SIZE - small.size[0]) // 2, (SIZE - small.size[1]) // 2))
    rgb = canvas.convert("RGB").quantize(colors=24, method=Image.Quantize.MEDIANCUT,
                                         dither=Image.Dither.NONE).convert("RGB")
    out = Image.new("RGBA", (SIZE, SIZE))
    op, cp, ap = out.load(), rgb.load(), canvas.load()
    for y in range(SIZE):
        for x in range(SIZE):
            op[x, y] = cp[x, y] + (ap[x, y][3],)
    return out


def main(path):
    sheet_id = os.path.splitext(os.path.basename(path))[0]
    cols, rows, names = SHEETS[sheet_id]
    sheet = Image.open(path).convert("RGB")
    tw, th = sheet.size[0] // cols, sheet.size[1] // rows
    os.makedirs(OUT, exist_ok=True)
    for i, name in enumerate(names):
        if name is None:
            continue
        row, col = divmod(i, cols)
        icon = to_icon(cut(sheet.crop((col * tw, row * th, (col + 1) * tw, (row + 1) * th))))
        if name in TRANSFORMS:
            icon = icon.transpose(TRANSFORMS[name])
        icon.save(os.path.join(OUT, f"{name}.png"))
    print(f"wrote {len([n for n in names if n])} item textures to {os.path.normpath(OUT)}")


if __name__ == "__main__":
    main(sys.argv[1])
