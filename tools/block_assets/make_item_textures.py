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
    "ochre_powder": ({"o": (70, 28, 10), "r": (168, 64, 26), "a": (204, 104, 38), "y": (232, 160, 72),
                      "d": (120, 44, 18)}, [
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        ".......oo.......",
        "......oyao......",
        ".....oaayro.....",
        "....oayarrao....",
        "...oarayarrro...",
        "..oraarrardrro..",
        "..orrdrrrrrdro..",
        "...oorrddrroo...",
        ".....oooooo.....",
        "................",
    ]),
    "totem_stone_shard": ({"o": (40, 38, 44), "s": (120, 114, 108), "l": (156, 150, 142), "d": (88, 84, 80),
                           "y": (246, 200, 60), "b": (130, 230, 250), "r": (240, 110, 40), "w": (236, 236, 255)}, [
        "................",
        "........oo......",
        ".......olso.....",
        "......olssdo....",
        ".....olsysdo....",
        ".....olsyysdo...",
        "....olssysbdo...",
        "....olsdsbbsdo..",
        "...olssdssbsdo..",
        "...olsrssdsddo..",
        "..olsrrsswsdo...",
        "..osssrswwsdo...",
        "..odsssdsssdo...",
        "...oddddddoo....",
        "....oooooo......",
        "................",
    ]),
    "flint_spear": ({"o": (30, 30, 34), "k": (66, 70, 80), "l": (150, 156, 168), "m": (100, 104, 116),
                     "c": (186, 168, 110), "C": (140, 124, 78), "h": (150, 112, 64), "d": (92, 64, 34)}, [
        "............ooo.",
        "...........oklmo",
        "..........okmlko",
        "..........omlkoo",
        ".........ocCooo.",
        "........dcCc....",
        ".......dhcC.....",
        "......dhd.......",
        ".....dhd........",
        "....dhd.........",
        "...dhd..........",
        "..dhd...........",
        ".dhd............",
        "dhd.............",
        "hd..............",
        "d...............",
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


def ochre_ore_overlay():
    """Ochre spots drawn over the vanilla stone / deepslate texture (transparent elsewhere)."""
    rows = [
        "................",
        "..aa............",
        ".ayra.......dd..",
        "..rrd......drad.",
        "...d.......arya.",
        "............dd..",
        "......aa........",
        ".....ayra.......",
        ".....rard.......",
        "......dd........",
        ".............a..",
        ".dd.........ayr.",
        "drad.........rd.",
        "arya............",
        ".dd.......aa....",
        "..........rd....",
    ]
    colors = {"a": (204, 104, 38), "y": (236, 168, 80), "r": (168, 64, 26), "d": (110, 40, 16)}
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch != ".":
                img.putpixel((x, y), colors[ch] + (255,))
    img.save(os.path.join(OUT, "..", "block", "ochre_ore_overlay.png"))


def war_paint_effect_icon():
    """18x18 icon of War Paint: three ochre stripes like paint across a face."""
    img = Image.new("RGBA", (18, 18), (0, 0, 0, 0))
    stripes = [(3, (204, 104, 38)), (8, (168, 64, 26)), (13, (232, 160, 72))]
    for top, color in stripes:
        for y in range(top, top + 3):
            for x in range(2, 16):
                wave = (x // 3) % 2
                if y - top == 0 and wave:
                    continue
                img.putpixel((x, y + (1 if wave else 0)), color + (255,))
                if y - top == 2:
                    img.putpixel((x, min(17, y + 1 + (1 if wave else 0))), (90, 34, 12, 255))
    img.save(os.path.join(OUT, "..", "mob_effect", "war_paint.png"))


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
    ochre_ore_overlay()
    war_paint_effect_icon()
    print("wrote", ", ".join(ICONS), ", gui/thirst.png and mob_effect/thirst.png")


if __name__ == "__main__":
    main()
