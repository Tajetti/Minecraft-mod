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
    print("wrote", ", ".join(ICONS), "and gui/thirst.png")


if __name__ == "__main__":
    main()
