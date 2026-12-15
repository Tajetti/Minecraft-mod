"""Generates data/primordial/structures/savanna_village.nbt (+ an HTML preview).

Vila da acácia (savana), a partir da imagem de referência:
  - 2 casas de terracota sobre palafitas com varanda, telhado de feno em degraus
    e escada de mão, ligadas por uma ponte suspensa; uma cabana de bambu menor
    também sobre palafitas.
  - torre-árvore: tronco grosso de acácia com 2 plataformas cercadas, telhado e
    a copa achatada em cima.
  - praça com fogueira num aro de pedra, banquinhos, tapetes listrados, 4 totens
    coloridos e um varal de escudos (blocos de alvo).
  - abrigo de cozinha com forno, varal de secagem, caixotes; curral com
    sombreiro e bebedouro (camelo) e curral de cavalos e vaca.
  - bebedouro com juncos e um píer com baú de pesca, 2 cupinzeiros, acácias de
    copa achatada e capim alto.

Convenção de altura igual às outras vilas: y=0 é a camada do chão. No jogo:
    /place template primordial:savanna_village ~ ~-1 ~

Run: python3 build_savanna_village.py
"""
import math
import os
import random

from preview import write_preview
from structure_builder import StructureBuilder, byte
from village_common import CAMPFIRE, ROT_FOR_DOOR, SLAB, Local, connect_fences, container_loot, stairs

HERE = os.path.dirname(__file__)
OUTPUT = os.path.join(HERE, "..", "..", "src", "main", "resources", "data", "primordial",
                      "structures", "savanna_village.nbt")
PREVIEW = os.path.join(HERE, "previews", "savanna_village.html")

SEED = 31

# for check_village.py: the pier posts stand in the pond on purpose
CHECK_ALLOWED_OVERLAPS = {("add_pier", "add_pond")}

LOOT = {
    "natureza": [
        ("minecraft:acacia_log", (2, 6), None), ("minecraft:acacia_sapling", (1, 3), None),
        ("minecraft:wheat_seeds", (2, 6), None), ("minecraft:melon_seeds", (1, 4), None),
        ("minecraft:sugar_cane", (2, 6), None), ("minecraft:clay_ball", (2, 6), None),
    ],
    "comida": [
        ("minecraft:cooked_beef", (1, 4), None), ("minecraft:cooked_mutton", (1, 3), None),
        ("minecraft:bread", (2, 5), None), ("minecraft:melon_slice", (2, 7), None),
        ("minecraft:carrot", (2, 5), None), ("minecraft:potato", (2, 5), None),
        ("minecraft:honey_bottle", (1, 2), None), ("minecraft:cooked_cod", (1, 3), None),
    ],
    "corantes": [
        ("minecraft:red_dye", (1, 4), None), ("minecraft:orange_dye", (1, 4), None),
        ("minecraft:yellow_dye", (1, 4), None), ("minecraft:black_dye", (1, 4), None),
        ("minecraft:green_dye", (1, 4), None), ("minecraft:leather", (1, 4), None),
        ("minecraft:feather", (2, 6), None),
    ],
    "ritual": [
        ("minecraft:orange_banner", (1, 1), None), ("minecraft:red_banner", (1, 1), None),
        ("minecraft:yellow_banner", (1, 1), None), ("minecraft:candle", (1, 3), None),
        ("minecraft:lantern", (1, 2), None), ("minecraft:note_block", (1, 1), None),
    ],
    "decoracao": [
        ("minecraft:decorated_pot", (1, 1), None), ("minecraft:flower_pot", (1, 2), None),
        ("minecraft:item_frame", (1, 2), None), ("minecraft:torch", (2, 8), None),
        ("minecraft:flint", (1, 4), None), ("minecraft:flint_and_steel", (1, 1), None),
    ],
    "viagem": [
        ("minecraft:saddle", (1, 1), None), ("minecraft:lead", (1, 2), None),
        ("minecraft:spyglass", (1, 1), None), ("minecraft:compass", (1, 1), None),
        ("minecraft:map", (1, 2), None), ("minecraft:bow", (1, 1), None),
        ("minecraft:arrow", (4, 12), None),
    ],
    "reliquia": [
        ("minecraft:music_disc_relic", (1, 1), None), ("minecraft:explorer_pottery_sherd", (1, 1), None),
        ("minecraft:friend_pottery_sherd", (1, 1), None), ("minecraft:plenty_pottery_sherd", (1, 1), None),
        ("minecraft:sheaf_pottery_sherd", (1, 1), None), ("minecraft:emerald", (1, 3), None),
        ("minecraft:gold_nugget", (2, 7), None),
    ],
}

NAMED_RELICS = {
    "amuleto": ("minecraft:emerald", "Amuleto da Savana"),
    "mapa": ("minecraft:map", "Mapa do Bebedouro"),
    "chave": ("minecraft:tripwire_hook", "Chave da Árvore-Torre"),
}

HOUSE_CHEST = [("natureza", 1), ("comida", 2), ("corantes", 1), ("ritual", 1), ("decoracao", 1),
               ("viagem", 1), ("reliquia", 1)]
TOWER_CHEST = [("viagem", 3), ("comida", 1), ("reliquia", 1)]
BARREL = [("comida", 2), ("natureza", 1)]

LEAVES = {"distance": "1", "persistent": "true", "waterlogged": "false"}
CHEST_PROPS = {"type": "single", "waterlogged": "false"}
LANTERN_HANG = {"hanging": "true", "waterlogged": "false"}


def loot(rng, block_entity_id, recipe, named_relic=None):
    return container_loot(rng, block_entity_id, recipe, LOOT, NAMED_RELICS, named_relic)


def barrel(rng):
    return loot(rng, "minecraft:barrel", BARREL)


def ladder(L, x, y, z, facing="north"):
    L.add(x, y, z, "minecraft:ladder", {"facing": facing, "waterlogged": "false"})


def add_hay_pyramid(L, y, half, spike=True):
    """Stepped hay roof: square layers shrinking by one each level, up to a point."""
    k = 0
    while half - k >= 0:
        for dx in range(-(half - k), half - k + 1):
            for dz in range(-(half - k), half - k + 1):
                L.add(dx, y + k, dz, "minecraft:hay_block", {"axis": "y"})
        k += 1
    if spike:
        L.add(0, y + k, 0, "minecraft:hay_block", {"axis": "y"})


def add_stilt_house(s, cx, cz, door_side, rng, half=3, walls="minecraft:terracotta",
                    named_relic=None, deck_extra=2):
    """House on stilts: wraparound deck with a railing at y=4, walls on top, stepped hay
    roof with an acacia eave, and a ladder from the ground up to the deck (local -z side)."""
    L = Local(s, cx, cz, ROT_FOR_DOOR[door_side])
    floor = 4
    d = half + deck_extra
    for dx in range(-d, d + 1):
        for dz in range(-d, d + 1):
            L.add(dx, floor, dz, "minecraft:acacia_planks")
            if abs(dx) == d or abs(dz) == d:
                if (dx, dz) != (0, -d):
                    L.add(dx, floor + 1, dz, "minecraft:acacia_fence")
    for px in (-d, 0, d):
        for pz in (-d, 0, d):
            if (px, pz) == (0, 0):
                continue
            for y in range(1, floor):
                L.add(px, y, pz, "minecraft:acacia_log", {"axis": "y"})
    for dx in (-half, half):
        for dz in (-half, half):
            for y in range(1, floor):
                L.add(dx, y, dz, "minecraft:acacia_log", {"axis": "y"})

    wall_top = floor + 4
    for dx in range(-half, half + 1):
        for dz in range(-half, half + 1):
            if abs(dx) != half and abs(dz) != half:
                continue
            for y in range(floor + 1, wall_top + 1):
                corner = abs(dx) == half and abs(dz) == half
                if corner:
                    L.add(dx, y, dz, "minecraft:acacia_log", {"axis": "y"})
                elif y == wall_top:
                    L.add(dx, y, dz, "minecraft:stripped_acacia_log", {"axis": "z" if abs(dx) == half else "x"})
                else:
                    L.add(dx, y, dz, walls)
    for y, half_name in ((floor + 1, "lower"), (floor + 2, "upper")):
        L.add(0, y, -half, "minecraft:acacia_door",
              {"facing": "south", "half": half_name, "hinge": "left", "open": "false", "powered": "false"})
    for wx, wz in ((-half, 0), (half, 0), (0, half)):
        L.remove(wx, floor + 2, wz)

    # acacia eave then the hay pyramid
    e = half + 1
    for dx in range(-e, e + 1):
        for dz in range(-e, e + 1):
            if abs(dx) != e and abs(dz) != e:
                continue
            if abs(dx) == e and abs(dz) == e:
                L.add(dx, wall_top + 1, dz, "minecraft:acacia_planks")
            elif dx == e:
                L.add(dx, wall_top + 1, dz, "minecraft:acacia_stairs", stairs("west"))
            elif dx == -e:
                L.add(dx, wall_top + 1, dz, "minecraft:acacia_stairs", stairs("east"))
            elif dz == e:
                L.add(dx, wall_top + 1, dz, "minecraft:acacia_stairs", stairs("north"))
            else:
                L.add(dx, wall_top + 1, dz, "minecraft:acacia_stairs", stairs("south"))
    add_hay_pyramid(L, wall_top + 1, half)

    # wooden staircase from the ground up to the deck gap, solid planks under each step
    for y in range(1, floor):
        L.add(0, y, -d, "minecraft:acacia_log", {"axis": "y"})
    for i in range(floor):
        y, z = floor - i, -d - 1 - i
        L.add(0, y, z, "minecraft:acacia_stairs", stairs("south"))
        for yy in range(1, y):
            L.add(0, yy, z, "minecraft:acacia_planks")

    # interior
    L.add(-(half - 1), floor + 1, half - 1, "minecraft:orange_bed", {"facing": "south", "part": "head", "occupied": "false"})
    L.add(-(half - 1), floor + 1, half - 2, "minecraft:orange_bed", {"facing": "south", "part": "foot", "occupied": "false"})
    L.add(half - 1, floor + 1, half - 1, "minecraft:chest", dict(CHEST_PROPS, facing="west"),
          block_entity=loot(rng, "minecraft:chest", HOUSE_CHEST, named_relic))
    if half >= 3:
        L.add(half - 1, floor + 1, -(half - 1), "minecraft:barrel", {"facing": "up", "open": "false"},
              block_entity=barrel(rng))
    L.add(0, wall_top, 0, "minecraft:lantern", LANTERN_HANG)
    L.add(0, floor + 1, 0, "minecraft:yellow_carpet")
    # a pot on the deck next to the door (only where the deck is wide enough)
    if half + 1 < d:
        L.add(2, floor + 1, -half - 1, "minecraft:decorated_pot", {"facing": "north"})
    return L


def add_bridge(s, x, z0, z1, y=4):
    """Raised plank walkway along z between two decks, railing on both sides, posts below."""
    for z in range(z0, z1 + 1):
        s.add(x, y, z, "minecraft:acacia_planks")
        for side in (-1, 1):
            s.add(x + side, y, z, "minecraft:acacia_planks")
            s.add(x + side, y + 1, z, "minecraft:acacia_fence")
    for side in (-1, 1):
        for yy in range(1, y):
            s.add(x + side, yy, (z0 + z1) // 2, "minecraft:acacia_log", {"axis": "y"})
    # open the deck railings where the bridge arrives
    s.remove(x, y + 1, z0 - 1)
    s.remove(x, y + 1, z1 + 1)


def add_tree_tower(s, cx, cz, rng):
    """Lookout built around a thick acacia trunk: two railed platforms, a roof and a flat
    canopy on top. Ladders lean on the trunk."""
    trunk = [(cx, cz), (cx + 1, cz), (cx, cz + 1), (cx + 1, cz + 1)]
    top = 16
    for x, z in trunk:
        for y in range(1, top + 1):
            s.add(x, y, z, "minecraft:acacia_log", {"axis": "y"})

    def platform(y, x0, x1, z0, z1, posts_to):
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                if (x, z) in trunk:
                    continue
                s.add(x, y, z, "minecraft:acacia_planks")
                if x in (x0, x1) or z in (z0, z1):
                    s.add(x, y + 1, z, "minecraft:acacia_fence")
        for x in (x0, x1):
            for z in (z0, z1):
                for yy in range(posts_to[0], posts_to[1] + 1):
                    s.add(x, yy, z, "minecraft:acacia_log", {"axis": "y"})

    platform(6, cx - 3, cx + 4, cz - 3, cz + 4, (1, 5))
    platform(11, cx - 2, cx + 3, cz - 2, cz + 3, (7, 13))
    for x in range(cx - 3, cx + 5):
        for z in range(cz - 3, cz + 5):
            if (x, z) in trunk:
                continue
            edge = x in (cx - 3, cx + 4) or z in (cz - 3, cz + 4)
            s.add(x, 14, z, "minecraft:acacia_stairs" if edge else "minecraft:acacia_planks",
                  _edge_stairs(x, z, cx - 3, cx + 4, cz - 3, cz + 4) if edge else None)

    # canopy: a wide flat disk and a smaller one above it
    ccx, ccz = cx + 0.5, cz + 0.5
    for layer_y, radius in ((top + 1, 5.5), (top + 2, 3.5)):
        for x in range(cx - 6, cx + 8):
            for z in range(cz - 6, cz + 8):
                if math.hypot(x - ccx, z - ccz) <= radius:
                    s.add(x, layer_y, z, "minecraft:acacia_leaves", LEAVES)

    # ladders on the east face of the trunk: ground -> platform 1 -> platform 2
    for y in range(1, 7):
        s.add(cx + 2, y, cz, "minecraft:ladder", {"facing": "east", "waterlogged": "false"})
    for y in range(7, 12):
        s.add(cx + 2, y, cz + 1, "minecraft:ladder", {"facing": "east", "waterlogged": "false"})
    s.add(cx - 1, 12, cz - 1, "minecraft:chest", dict(CHEST_PROPS, facing="south"),
          block_entity=loot(rng, "minecraft:chest", TOWER_CHEST, "mapa"))
    s.add(cx + 4, 13, cz + 4, "minecraft:lantern", LANTERN_HANG)
    s.add(cx - 3, 13, cz - 3, "minecraft:lantern", LANTERN_HANG)


def _edge_stairs(x, z, x0, x1, z0, z1):
    if x == x0 and z not in (z0, z1):
        return stairs("east")
    if x == x1 and z not in (z0, z1):
        return stairs("west")
    if z == z0:
        return stairs("south")
    return stairs("north")


def add_plaza(s, rng):
    for dx in (-1, 0, 1):
        for dz in (-1, 0, 1):
            s.add(dx, 0, dz, "minecraft:coarse_dirt")
            if dx or dz:
                s.add(dx, 1, dz, "minecraft:cobblestone_slab", SLAB)
    s.add(0, 1, 0, "minecraft:campfire", CAMPFIRE)
    for x, z in ((3, 1), (3, -1), (-3, 1), (-3, -1), (1, 3), (-1, 3), (1, -3), (-1, -3)):
        s.add(x, 1, z, "minecraft:stripped_acacia_log", {"axis": "y"})

    # striped rugs on the four sides
    stripes = ["red", "yellow", "black", "orange", "red"]
    for ox, oz, along_x in ((0, -6, True), (0, 6, True), (-6, 0, False), (6, 0, False)):
        for i in range(-2, 3):
            for j in (0, 1):
                x, z = (ox + i, oz + j) if along_x else (ox + j, oz + i)
                s.add(x, 1, z, f"minecraft:{stripes[i + 2]}_carpet")

    for x, z in ((-5, -5), (5, -5), (-5, 5), (5, 5)):
        add_totem(s, x, z)

    # shield rack: two posts, a bar and round "shields" (target blocks) hanging from it
    for z in (-2, 2):
        for y in (1, 2, 3):
            s.add(-9, y, z, "minecraft:acacia_fence")
    for z in (-1, 0, 1):
        s.add(-9, 3, z, "minecraft:acacia_fence")
        s.add(-9, 2, z, "minecraft:target", {"power": "0"})


def add_totem(s, x, z):
    blocks = [("minecraft:acacia_log", {"axis": "y"}), ("minecraft:red_glazed_terracotta", {"facing": "south"}),
              ("minecraft:yellow_glazed_terracotta", {"facing": "south"}),
              ("minecraft:green_glazed_terracotta", {"facing": "south"}),
              ("minecraft:black_glazed_terracotta", {"facing": "south"}),
              ("minecraft:stripped_acacia_log", {"axis": "y"})]
    for y, (name, props) in enumerate(blocks, start=1):
        s.add(x, y, z, name, props)


def add_kitchen(s, cx, cz, rng):
    """Open cooking shelter: posts and a flat plank roof, a brick oven and workbenches."""
    for x in (cx - 3, cx + 3):
        for z in (cz - 2, cz + 2):
            for y in (1, 2, 3):
                s.add(x, y, z, "minecraft:acacia_log", {"axis": "y"})
    for x in range(cx - 4, cx + 5):
        for z in range(cz - 3, cz + 4):
            s.add(x, 4, z, "minecraft:acacia_slab", SLAB)
    s.add(cx - 2, 1, cz - 1, "minecraft:bricks")
    s.add(cx - 2, 2, cz - 1, "minecraft:brick_slab", SLAB)
    s.add(cx - 1, 1, cz - 1, "minecraft:furnace", {"facing": "south", "lit": "false"})
    s.add(cx, 1, cz - 1, "minecraft:smoker", {"facing": "south", "lit": "false"})
    s.add(cx + 1, 1, cz - 1, "minecraft:crafting_table")
    s.add(cx + 2, 1, cz - 1, "minecraft:barrel", {"facing": "up", "open": "false"}, block_entity=barrel(rng))
    s.add(cx - 2, 1, cz + 1, "minecraft:water_cauldron", {"level": "3"})
    s.add(cx + 2, 1, cz + 1, "minecraft:decorated_pot", {"facing": "south"})


def add_drying_rack(s, x, z):
    for xx in (x - 1, x + 1):
        for y in (1, 2, 3):
            s.add(xx, y, z, "minecraft:acacia_fence")
    s.add(x, 3, z, "minecraft:acacia_fence")
    s.add(x, 2, z, "minecraft:acacia_trapdoor", {"facing": "south", "half": "top", "open": "true",
                                                   "powered": "false", "waterlogged": "false"})
    s.add(x + 2, 1, z + 1, "minecraft:hay_block", {"axis": "y"})


def add_pen(s, x0, z0, x1, z1, gate):
    gx, gz = gate
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if x not in (x0, x1) and z not in (z0, z1):
                continue
            if (x, z) == (gx, gz):
                s.add(x, 1, z, "minecraft:acacia_fence_gate",
                      {"facing": "east" if x in (x0, x1) else "north", "in_wall": "false", "open": "false",
                       "powered": "false"})
            else:
                s.add(x, 1, z, "minecraft:acacia_fence")


def add_shade(s, x0, z0, x1, z1):
    """Pergola: four posts and a slatted roof (every other row) with closed edges."""
    for x in (x0 + 1, x1 - 1):
        for z in (z0 + 1, z1 - 1):
            for y in (1, 2, 3):
                s.add(x, y, z, "minecraft:acacia_log", {"axis": "y"})
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if z % 2 == 0 or x in (x0, x1):
                s.add(x, 4, z, "minecraft:acacia_slab", SLAB)


def add_pond(s, cx, cz, rx, rz, rng):
    water = set()
    for x in range(cx - rx - 1, cx + rx + 2):
        for z in range(cz - rz - 1, cz + rz + 2):
            if ((x - cx) / rx) ** 2 + ((z - cz) / rz) ** 2 <= 1 + 0.12 * math.sin(2 * x + z):
                s.add(x, 0, z, "minecraft:water", {"level": "0"})
                water.add((x, z))
    shore = set()
    for x, z in water:
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if (x + dx, z + dz) not in water:
                shore.add((x + dx, z + dz))
    for x, z in sorted(shore):
        if s.has_block(x, 0, z):
            continue
        if rng.random() < 0.4:
            s.add(x, 0, z, "minecraft:mud")
        else:
            s.add(x, 0, z, "minecraft:grass_block", {"snowy": "false"})
        if rng.random() < 0.3:
            for y in range(1, rng.randint(2, 4)):
                s.add(x, y, z, "minecraft:sugar_cane", {"age": "0"})
    return water


def add_pier(s, x0, x1, z0, z1):
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            s.add(x, 1, z, "minecraft:acacia_planks")
    for x in (x0 + 1, x1):
        for z in (z0 - 1, z1 + 1):
            for y in (0, 1, 2):
                s.add(x, y, z, "minecraft:acacia_log", {"axis": "y"})
    s.add(x1, 2, z0, "minecraft:chest", dict(CHEST_PROPS, facing="west"), block_entity={
        "id": "minecraft:chest", "Items": [
            {"Slot": byte(i), "id": "minecraft:fishing_rod", "Count": byte(1)} for i in range(3)
        ]})


def add_termite_mound(s, x, z, rng):
    for y, radius in ((1, 1.6), (2, 1.2), (3, 0.8), (4, 0.3)):
        for dx in range(-2, 3):
            for dz in range(-2, 3):
                if math.hypot(dx, dz) <= radius + rng.uniform(-0.2, 0.3):
                    block = rng.choice(["minecraft:terracotta", "minecraft:terracotta",
                                        "minecraft:brown_terracotta", "minecraft:red_terracotta"])
                    s.add(x + dx, y, z + dz, block)
    s.add(x, 5, z, "minecraft:terracotta")


def add_acacia(s, x, z, height, lean, rng):
    """Acacia: straight trunk, a short diagonal lean, then two flat leaf disks."""
    lx, lz = lean
    tx, tz = x, z
    for y in range(1, height + 1):
        if y > height - 2:
            tx, tz = tx + lx, tz + lz
        s.add(tx, y, tz, "minecraft:acacia_log", {"axis": "y"})
    for layer_y, radius in ((height + 1, 3.6), (height + 2, 2.2)):
        for dx in range(-4, 5):
            for dz in range(-4, 5):
                if math.hypot(dx, dz) <= radius + rng.uniform(-0.3, 0.3):
                    if not s.has_block(tx + dx, layer_y, tz + dz):
                        s.add(tx + dx, layer_y, tz + dz, "minecraft:acacia_leaves", LEAVES)


def add_paths(s, rng, rects):
    """Dirt roads: coarse dirt, dirt path and rooted dirt."""
    for x0, z0, x1, z1 in rects:
        for x in range(min(x0, x1), max(x0, x1) + 1):
            for z in range(min(z0, z1), max(z0, z1) + 1):
                if s.has_block(x, 0, z):
                    continue
                r = rng.random()
                block = ("minecraft:coarse_dirt" if r < 0.4 else "minecraft:dirt_path" if r < 0.75
                         else "minecraft:rooted_dirt" if r < 0.9 else "minecraft:packed_mud")
                s.add(x, 0, z, block)


def fill_grass(s, rng, cx, cz, radius):
    """Savanna grass ground with a ragged edge, sprinkled with short and tall grass."""
    cells = []
    for x in range(cx - radius - 3, cx + radius + 4):
        for z in range(cz - radius - 3, cz + radius + 4):
            angle = math.atan2(z - cz, x - cx)
            edge = radius + 1.5 * math.sin(3 * angle) + 1.0 * math.cos(5 * angle + 1)
            if math.hypot(x - cx, z - cz) <= edge and not s.has_block(x, 0, z):
                s.add(x, 0, z, "minecraft:grass_block", {"snowy": "false"})
                cells.append((x, z))
    for x, z in cells:
        if s.has_block(x, 1, z) or s.has_block(x, 2, z):
            continue
        r = rng.random()
        if r < 0.16:
            s.add(x, 1, z, "minecraft:grass")
        elif r < 0.24:
            s.add(x, 1, z, "minecraft:tall_grass", {"half": "lower"})
            s.add(x, 2, z, "minecraft:tall_grass", {"half": "upper"})


def villager(level=1):
    return {"VillagerData": {"type": "minecraft:savanna", "profession": "minecraft:none", "level": level}}


def build():
    rng = random.Random(SEED)
    s = StructureBuilder()

    add_plaza(s, rng)

    add_stilt_house(s, -20, 3, "east", rng, named_relic="amuleto")
    add_stilt_house(s, -20, -10, "east", rng, named_relic="chave")
    add_bridge(s, -20, -4, -3)
    add_stilt_house(s, 10, -20, "south", rng, half=2, walls="minecraft:bamboo_planks", deck_extra=1)
    add_tree_tower(s, -10, -22, rng)
    add_kitchen(s, 0, -11, rng)
    add_drying_rack(s, 9, -7)
    for x, z, h in ((5, 8, 2), (6, 8, 1), (7, 9, 1)):
        for y in range(1, h + 1):
            s.add(x, y, z, "minecraft:barrel", {"facing": "up", "open": "false"},
                  block_entity=barrel(rng) if y == 1 else None)

    add_pen(s, -14, 11, -5, 18, gate=(-5, 14))
    add_shade(s, -14, 11, -8, 16)
    for x in (-12, -11, -10):
        s.add(x, 0, 14, "minecraft:water", {"level": "0"})
    add_pen(s, 15, -10, 22, -3, gate=(15, -6))

    pond = add_pond(s, 18, 7, 5, 4, rng)
    add_pier(s, 12, 16, 7, 8)
    add_termite_mound(s, 6, 13, rng)
    add_termite_mound(s, 26, 12, rng)

    for x, z, h, lean in ((-20, 18, 5, (1, 0)), (-30, -6, 6, (0, 1)), (-2, -31, 5, (1, 0)),
                          (24, -18, 6, (-1, 0)), (29, 1, 5, (0, -1)), (14, 22, 5, (0, 1)), (-28, -22, 6, (1, 1))):
        add_acacia(s, x, z, h, lean, rng)

    add_paths(s, rng, [
        (-8, -8, 8, 8),                                         # praça
        (-13, -2, -9, 2), (-13, -11, -12, 4),                   # casas das palafitas
        (-10, 3, -9, 3), (-10, -10, -9, -10),                   # pé das escadas das casas
        (-2, -9, 2, -8),                                        # cozinha
        (-7, -22, -5, -9),                                      # torre-árvore
        (8, -14, 10, -6),                                       # cabana de bambu
        (6, -7, 14, -5),                                        # curral dos cavalos
        (6, 5, 11, 9),                                          # píer
        (-4, 8, -3, 14),                                        # curral do camelo
    ])
    fill_grass(s, rng, 0, -4, 34)
    connect_fences(s)

    s.add_entity(2, 1, 3, "minecraft:villager", villager(level=5))
    s.add_entity(-11, 1, 0, "minecraft:villager", villager())
    s.add_entity(8, 1, -10, "minecraft:villager", villager())
    s.add_entity(-7, 1, 13, "minecraft:camel")
    s.add_entity(18, 1, -8, "minecraft:horse", {"Variant": 3, "Tame": byte(1)})
    s.add_entity(20, 1, -5, "minecraft:horse", {"Variant": 1028, "Tame": byte(1)})
    s.add_entity(17, 1, -4, "minecraft:cow")

    os.makedirs(os.path.dirname(OUTPUT), exist_ok=True)
    os.makedirs(os.path.dirname(PREVIEW), exist_ok=True)
    size = s.write(OUTPUT)
    write_preview(s, PREVIEW, "Vila da acácia", ground="#a9a457", tints={
        "grass_block": "#a9a457", "grass": "#b9b45e", "tall_grass": "#b9b45e", "acacia_leaves": "#9aa33a",
    })
    print(f"wrote {OUTPUT}")
    print(f"wrote {PREVIEW}")
    print(f"size={size[:3]} blocks={size[3]} palette={size[4]} entities={size[5]}")


if __name__ == "__main__":
    build()
