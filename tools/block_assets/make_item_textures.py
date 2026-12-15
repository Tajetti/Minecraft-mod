"""16x16 item textures drawn pixel by pixel (no AI sheet). Needs Pillow. Run from the repo root:
    python3 tools/block_assets/make_item_textures.py
"""
import os

from PIL import Image

OUT = os.path.join(os.path.dirname(__file__), "..", "..", "src", "main", "resources", "assets",
                   "primordial", "textures", "item")

ICONS = {
    "leaf": ({"o": (34, 80, 28), "g": (76, 140, 48), "l": (112, 176, 70), "v": (52, 108, 36), "s": (96, 70, 40)}, [
        "................",
        "...........oo...",
        ".........oollo..",
        "........olllgo..",
        ".......ollgggo..",
        "......olggvggo..",
        ".....olggvgggo..",
        "....olggvgggo...",
        "....oggvgggo....",
        "...oggvgggo.....",
        "...ogvgggo......",
        "...ovggoo.......",
        "..sooo..........",
        ".s..............",
        "s...............",
        "................",
    ]),
    "broom": ({"h": (150, 112, 64), "d": (96, 68, 36), "r": (88, 58, 30), "g": (70, 128, 44),
               "l": (108, 168, 66), "v": (46, 96, 32)}, [
        "..............dh",
        ".............dhd",
        "............dhd.",
        "...........dhd..",
        "..........dhd...",
        ".........dhd....",
        "........dhd.....",
        ".......dhd......",
        "......dhd.......",
        ".....rrd........",
        "...ggrrg........",
        "..gllgggg.......",
        ".glgggvgg.......",
        "gggvgggg........",
        "gvgggvg.........",
        ".gg.gg..........",
    ]),
    "boiled_water": ({"o": (40, 46, 60), "g": (200, 222, 232), "c": (120, 84, 52), "w": (96, 170, 238),
                      "l": (170, 214, 250), "s": (226, 232, 238)}, [
        "......s.s.......",
        ".......s.s......",
        "......s.s.......",
        "......occo......",
        "......occo......",
        ".......gg.......",
        "......oggo......",
        ".....oggggo.....",
        "....oggggggo....",
        "....owwwwwgo....",
        "....owlwwwwo....",
        "....owwlwwwo....",
        "....owwwwwwo....",
        ".....owwwwo.....",
        "......oooo......",
        "................",
    ]),
    "flint_shard": ({"o": (30, 30, 34), "k": (58, 60, 68), "d": (88, 92, 104), "l": (150, 156, 168)}, [
        "................",
        "................",
        ".......o........",
        "......oko.......",
        ".....okkdo......",
        ".....okddko.....",
        "....okdlddo.....",
        "....okddlddo....",
        "...okdddldko....",
        "...okddddlko....",
        "..okkdddddko....",
        "..okkdddddo.....",
        "...ookkddo......",
        ".....oooo.......",
        "................",
        "................",
    ]),
}


DROP = [
    "....o....",
    "...oBo...",
    "...oBo...",
    "..oBBLo..",
    ".oBBBLLo.",
    ".oBBBBLo.",
    ".oBBBBBo.",
    "..oBBBo..",
    "...ooo...",
]
WATER = {"o": (22, 32, 64), "B": (52, 112, 214), "L": (150, 196, 255)}
EMPTY = (44, 44, 54)


def thirst_icons():
    """HUD water drops (like the food bar shanks): full, half (left half full), empty; 27 x 9."""
    img = Image.new("RGBA", (27, 9), (0, 0, 0, 0))
    for icon in range(3):
        for y, row in enumerate(DROP):
            for x, ch in enumerate(row):
                if ch == ".":
                    continue
                filled = icon == 0 or (icon == 1 and x <= 4)
                color = WATER[ch] if ch == "o" or filled else EMPTY
                img.putpixel((icon * 9 + x, y), color + (255,))
    path = os.path.join(OUT, "..", "gui", "thirst.png")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    img.save(path)


def thirst_effect_icon():
    """18x18 icon of the Thirst effect: a muddy drop with a crack."""
    rows = [
        "........oo........",
        ".......obbo.......",
        ".......obbo.......",
        "......obbbbo......",
        "......obbmbo......",
        ".....obbbmmbo.....",
        ".....obbbbmbo.....",
        "....obbbbbbbbo....",
        "....obbkbbbbbo....",
        "...obbbkkbbbbbo...",
        "...obbbbkbbbbbo...",
        "...obbbbbkbbbbo...",
        "...obbbbbkkbbbo...",
        "...obbbbbbbbbbo...",
        "....obbbbbbbbo....",
        ".....obbbbbbo.....",
        "......oooooo......",
        "..................",
    ]
    colors = {"o": (60, 40, 20), "b": (176, 138, 74), "m": (214, 184, 120), "k": (90, 62, 32)}
    img = Image.new("RGBA", (18, 18), (0, 0, 0, 0))
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch != ".":
                img.putpixel((x, y), colors[ch] + (255,))
    path = os.path.join(OUT, "..", "mob_effect", "thirst.png")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    img.save(path)


def main():
    os.makedirs(OUT, exist_ok=True)
    for name, (palette, rows) in ICONS.items():
        img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
        for y, row in enumerate(rows):
            assert len(row) == 16, (name, y, len(row))
            for x, ch in enumerate(row):
                if ch != ".":
                    img.putpixel((x, y), palette[ch] + (255,))
        img.save(os.path.join(OUT, f"{name}.png"))
    thirst_icons()
    thirst_effect_icon()
    print("wrote", ", ".join(ICONS), ", gui/thirst.png and mob_effect/thirst.png")


if __name__ == "__main__":
    main()
