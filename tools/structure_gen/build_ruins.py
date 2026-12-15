"""Generates the 5 small ruins (data/primordial/structures/ruin_*.nbt) and one HTML preview with
all of them side by side, copied from the Gemini reference image:

  1. ruin_menhir_circle      ring of carved standing stones around a stone altar with a skull
  2. ruin_bone_pile          mound of dirt and bone blocks with skulls, a fallen totem in front
  3. ruin_abandoned_campfire unlit campfire on stones, log benches, barrels, drying rack, fur rug
  4. ruin_hunter_camp        wattle-and-daub hut with a half-collapsed thatch roof, spear rack
  5. ruin_cave_painting      rocky cliff face with cave paintings, unlit campfire and a skull

Only the ground cells the ruin needs are part of the template (dirt patches, stone floor), so the
natural terrain shows around it. Same height convention as the villages: y=0 is the ground layer.
In game: /place template primordial:ruin_menhir_circle ~ ~-1 ~

Run: python3 build_ruins.py
"""
import math
import os
import random

from preview import write_preview
from structure_builder import StructureBuilder
from village_common import SLAB, SOLID_HINTS, connect_fences, container_loot, stairs

HERE = os.path.dirname(__file__)
STRUCTURES = os.path.join(HERE, "..", "..", "src", "main", "resources", "data", "primordial", "structures")
PREVIEW = os.path.join(HERE, "previews", "ruins.html")
SEED = 61
P = "primordial:"

UNLIT_CAMPFIRE = {"facing": "north", "lit": "false", "signal_fire": "false", "waterlogged": "false"}
DIRT = ["minecraft:coarse_dirt", "minecraft:coarse_dirt", "minecraft:rooted_dirt", "minecraft:podzol",
        "minecraft:gravel"]

LOOT = {
    "caca": [("minecraft:leather", (1, 4), None), ("minecraft:rabbit_hide", (1, 3), None),
             ("minecraft:bone", (2, 6), None), ("minecraft:feather", (2, 6), None),
             ("minecraft:string", (1, 4), None)],
    "comida": [("minecraft:cooked_beef", (1, 3), None), ("minecraft:cooked_mutton", (1, 3), None),
               ("minecraft:bread", (1, 3), None), ("minecraft:sweet_berries", (2, 6), None)],
    "ferramenta": [("minecraft:flint", (2, 5), None), ("minecraft:stone_axe", (1, 1), None),
                   ("minecraft:bow", (1, 1), None), ("minecraft:arrow", (3, 10), None),
                   ("minecraft:lead", (1, 1), None)],
}
HUNTER_CHEST = [("caca", 2), ("comida", 1), ("ferramenta", 2)]


class Shift:
    """Adds an x offset to every call, to lay the 5 ruins side by side in the preview."""

    def __init__(self, s, dx):
        self.s, self.dx = s, dx

    def add(self, x, y, z, *a, **k):
        self.s.add(x + self.dx, y, z, *a, **k)

    def remove(self, x, y, z):
        self.s.remove(x + self.dx, y, z)

    def has_block(self, x, y, z):
        return self.s.has_block(x + self.dx, y, z)

    def get_block(self, x, y, z):
        return self.s.get_block(x + self.dx, y, z)

    def add_entity(self, x, y, z, *a, **k):
        self.s.add_entity(x + self.dx, y, z, *a, **k)


def facing_towards(x, z, tx=0, tz=0):
    dx, dz = tx - x, tz - z
    if abs(dx) >= abs(dz):
        return "east" if dx > 0 else "west"
    return "south" if dz > 0 else "north"


def ground_patch(s, rng, cells, density=0.7, plants=0.25):
    """Dirt/gravel cells on the ground layer, some with a fern or grass tuft on top."""
    for x, z in cells:
        if s.has_block(x, 0, z) or rng.random() > density:
            continue
        block = rng.choice(DIRT)
        s.add(x, 0, z, block, {"snowy": "false"} if block == "minecraft:podzol" else None)
        if block != "minecraft:gravel" and not s.has_block(x, 1, z) and rng.random() < plants:
            s.add(x, 1, z, rng.choice(["minecraft:fern", "minecraft:grass"]))


def scatter_bones(s, cells):
    """Loose bones on free ground cells, each turned a different way."""
    turns = ["north", "east", "south", "west"]
    for i, (x, z) in enumerate(cells):
        if not s.has_block(x, 1, z):
            s.add(x, 1, z, P + "loose_bone", {"facing": turns[i % 4]})


def disc(r):
    return [(x, z) for x in range(-r, r + 1) for z in range(-r, r + 1) if math.hypot(x, z) <= r + 0.3]


# ----------------------------------------------------------------- 1. menhir circle

def add_menhir_circle(s, rng):
    symbols = [P + "carved_stone_sun", P + "carved_stone_moon", P + "carved_stone_fire",
               P + "carved_stone_thunder", P + "carved_stone_sun"]
    plain = [P + "carved_stone", P + "carved_stone_cracked", P + "carved_stone_mossy"]
    stones = [(-4, -1, 3), (-1, -4, 3), (3, -4, 3), (5, 0, 2), (2, 4, 3)]
    for (x, z, h), symbol in zip(stones, symbols):
        s.add(x, 1, z, rng.choice(plain))
        s.add(x, 2, z, symbol, {"facing": facing_towards(x, z)})
        if h >= 3:
            s.add(x, 3, z, rng.choice(plain[1:]))
    # the fallen stone, lying on its side
    for x in (-4, -3):
        s.add(x, 1, 3, rng.choice(plain[1:]))
    s.add(-2, 1, 3, P + "carved_stone_moon", {"facing": "east"})
    # altar
    s.add(0, 1, 0, "minecraft:smooth_stone_slab", {"type": "double", "waterlogged": "false"})
    s.add(1, 1, 0, "minecraft:smooth_stone_slab", SLAB)
    s.add(0, 2, 0, "minecraft:skeleton_skull", {"rotation": "6"})
    scatter_bones(s, [(-1, 1), (2, -1), (1, 2)])
    ground_patch(s, rng, disc(6), density=0.55)


# ----------------------------------------------------------------- 2. bone pile

def add_bone_pile(s, rng):
    mound = [(1, 2.6, ["minecraft:rooted_dirt", "minecraft:coarse_dirt", "minecraft:bone_block",
                       "minecraft:mossy_cobblestone"]),
             (2, 1.8, ["minecraft:rooted_dirt", "minecraft:bone_block", "minecraft:bone_block"]),
             (3, 0.9, ["minecraft:bone_block", "minecraft:rooted_dirt"])]
    for y, r, blocks in mound:
        for x in range(-3, 4):
            for z in range(-4, 3):
                if math.hypot(x, z + 1) <= r + rng.uniform(-0.3, 0.3):
                    b = rng.choice(blocks)
                    s.add(x, y, z, b, {"axis": "y"} if b == "minecraft:bone_block" else None)
    s.add(0, 4, -1, "minecraft:skeleton_skull", {"rotation": "8"})
    s.add(-2, 2, 0, "minecraft:skeleton_skull", {"rotation": "10"})
    # standing winged totem in front of the mound: two poles and the winged storm-bird head on top
    s.add(1, 1, 3, P + "totem_pole", {"axis": "y"})
    s.add(1, 2, 3, P + "totem_pole", {"axis": "y"})
    s.add(1, 3, 3, P + "winged_totem", {"facing": "south"})
    # a skeleton tied to a cross behind the mound, raised on a dark oak log (3 blocks tall in all)
    s.add(-4, 1, -4, "minecraft:dark_oak_log", {"axis": "y"})
    s.add(-4, 2, -4, P + "skeleton_cross", {"facing": "south"})
    scatter_bones(s, [(-1, 5), (3, 1), (-4, 1), (3, -4), (4, 4), (-2, 3)])
    for x, z in ((-1, 5), (3, 5), (-4, 2)):
        s.add(x, 0, z, "minecraft:gravel")
    ground_patch(s, rng, disc(5), density=0.6)


# ----------------------------------------------------------------- 3. abandoned campfire

def add_abandoned_campfire(s, rng):
    for x, z in disc(2):
        s.add(x, 0, z, rng.choice(["minecraft:cobblestone", "minecraft:mossy_cobblestone",
                                   "minecraft:gravel", "minecraft:andesite"]))
    s.add(0, 1, 0, "minecraft:campfire", UNLIT_CAMPFIRE)
    for x in (-3, -2, -1):
        s.add(x, 1, -3, "minecraft:jungle_log", {"axis": "x"})
        s.add(x, 1, 3, "minecraft:jungle_log", {"axis": "x"})
    for z in (1, 2, 3):
        s.add(3, 1, z, "minecraft:jungle_log", {"axis": "z"})
    for x, y in ((3, 1), (4, 1), (3, 2)):
        s.add(x, y, -3, "minecraft:barrel", {"facing": "up", "open": "false"})
    s.add(-1, 1, -6, P + "drying_rack", {"facing": "south"})
    s.add(0, 1, -6, P + "drying_rack", {"facing": "south"})
    s.add(1, 1, 4, P + "fur_rug")
    s.add(0, 1, 4, P + "fur_rug")
    scatter_bones(s, [(-2, 1), (2, -2)])
    ground_patch(s, rng, disc(6), density=0.45)


# ----------------------------------------------------------------- 4. hunter camp

def add_hunter_camp(s, rng):
    # hut 5x5, door on the south side, walls of wattle and daub with spruce log corners
    for x in range(-2, 3):
        for z in range(-2, 3):
            s.add(x, 0, z, "minecraft:packed_mud")
            edge = abs(x) == 2 or abs(z) == 2
            if not edge:
                continue
            for y in (1, 2, 3, 4):
                corner = abs(x) == 2 and abs(z) == 2
                s.add(x, y, z, "minecraft:spruce_log" if corner else P + "wattle_and_daub",
                      {"axis": "y"} if corner else None)
    s.remove(0, 1, 2)
    s.remove(0, 2, 2)
    s.remove(2, 2, 0)
    # gable thatch roof (ridge along z), with a collapsed hole on the east slope
    for k, x in enumerate((3, 2, 1)):
        y = 4 + k
        for z in range(-3, 4):
            s.add(-x, y, z, P + "thatch_stairs", stairs("east"))
            s.add(x, y, z, P + "thatch_stairs", stairs("west"))
    for z in range(-3, 4):
        s.add(0, 7, z, P + "thatch_slab", SLAB)
    for x, y, z in ((2, 5, 0), (2, 5, 1), (1, 6, 1), (3, 4, 1), (3, 4, 2), (2, 5, 2)):
        s.remove(x, y, z)
    for z in (-2, 2):  # gable ends
        for x in (-1, 0, 1):
            s.add(x, 5, z, P + "wattle_and_daub")
        s.add(0, 6, z, P + "wattle_and_daub")
    # inside
    s.add(0, 1, 0, P + "fur_rug")
    s.add(-1, 1, 0, P + "fur_rug")
    s.add(-1, 1, -1, "minecraft:chest", {"facing": "east", "type": "single", "waterlogged": "false"},
          block_entity=container_loot(rng, "minecraft:chest", HUNTER_CHEST, LOOT))
    s.add(1, 1, -1, "minecraft:barrel", {"facing": "up", "open": "false"})
    # outside: spear racks, a post and a dirt path to the door
    s.add(-3, 1, 4, P + "spear_rack", {"facing": "south"})
    s.add(-2, 1, 4, P + "spear_rack", {"facing": "south"})
    for y in (1, 2):
        s.add(4, y, 1, "minecraft:spruce_fence")
    for z in (3, 4, 5):
        s.add(0, 0, z, "minecraft:coarse_dirt")
        s.add(1, 0, z, "minecraft:dirt_path")
    ground_patch(s, rng, disc(5), density=0.35)


# ----------------------------------------------------------------- 5. cave painting wall

def add_cave_painting(s, rng):
    rock = [P + "cave_stone", P + "cave_stone", P + "cave_stone_mossy", P + "cave_stone_cracked",
            "minecraft:cobblestone", "minecraft:mossy_cobblestone"]
    # cliff body: 7 wide, 3 deep, 5 tall, a lower step on the left, an overhang on top
    for x in range(-3, 4):
        height = 4 if x == -3 else 5
        for z in range(-3, 0):
            s.add(x, 0, z, "minecraft:stone")
            for y in range(1, height + 1):
                s.add(x, y, z, rng.choice(rock))
            s.add(x, height + 1, z, "minecraft:grass_block", {"snowy": "false"})
            if rng.random() < 0.35:
                s.add(x, height + 2, z, rng.choice(["minecraft:grass", "minecraft:fern"]))
    for x in (-1, 0, 1, 2):
        s.add(x, 5, 0, rng.choice(rock[:3]))
    # paintings on the front face (south)
    for x, y, name in ((-1, 3, "mammoth"), (0, 3, "hunter"), (2, 4, "sun"), (1, 2, "moon"), (-2, 2, "skaal")):
        s.add(x, y, -1, P + "cave_painting_" + name, {"facing": "south"})
    # a niche with a skull on the right
    s.remove(3, 2, -1)
    s.add(3, 2, -1, "minecraft:skeleton_skull", {"rotation": "0"})
    # campfire in front
    s.add(1, 1, 2, "minecraft:campfire", UNLIT_CAMPFIRE)
    s.add(2, 1, 3, "minecraft:skeleton_skull", {"rotation": "6"})
    scatter_bones(s, [(0, 3), (3, 2), (-2, 2)])
    for x, z in ((-2, 1), (-1, 1), (0, 1), (1, 1), (2, 1), (3, 1), (0, 2), (2, 2), (1, 3)):
        s.add(x, 0, z, rng.choice(["minecraft:coarse_dirt", "minecraft:gravel", "minecraft:cobblestone"]))
    ground_patch(s, rng, [(x, z) for x, z in disc(5) if z >= 0], density=0.5)


RUINS = [
    ("ruin_menhir_circle", add_menhir_circle),
    ("ruin_bone_pile", add_bone_pile),
    ("ruin_abandoned_campfire", add_abandoned_campfire),
    ("ruin_hunter_camp", add_hunter_camp),
    ("ruin_cave_painting", add_cave_painting),
]
FENCE_HINTS = SOLID_HINTS + ("cave_stone", "carved_stone", "wattle")


def build():
    # all five side by side, only for the preview (and for check_village.py)
    preview = StructureBuilder()
    for i, (name, fn) in enumerate(RUINS):
        fn(Shift(preview, i * 16), random.Random(SEED + i))
    connect_fences(preview, FENCE_HINTS)

    os.makedirs(STRUCTURES, exist_ok=True)
    for i, (name, fn) in enumerate(RUINS):
        s = StructureBuilder()
        fn(s, random.Random(SEED + i))
        connect_fences(s, FENCE_HINTS)
        size = s.write(os.path.join(STRUCTURES, f"{name}.nbt"))
        print(f"{name}: size={size[:3]} blocks={size[3]}")

    os.makedirs(os.path.dirname(PREVIEW), exist_ok=True)
    write_preview(preview, PREVIEW, "Ruínas", ground="#6f9a45")
    print(f"wrote {PREVIEW}")


if __name__ == "__main__":
    build()
