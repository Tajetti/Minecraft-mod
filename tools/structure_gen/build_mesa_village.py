"""Generates data/primordial/structures/mesa_village.nbt (+ an HTML preview).

Vila do cânion (mesa), a partir da imagem de referência:
  - 3 casas térreas de paredes misturadas (tijolo de barro, terracota, tijolo,
    pedra), beiral de acácia, telhado de grama com feno em degraus e um varal
    de caveiras no topo; caveiras presas nas fachadas.
  - praça com fogueira num aro de pedra, 4 bancos de tronco, 4 totens de
    terracota e cerâmica branca, tochas em postes; calçadas de granito,
    tijolo e terracota saindo para as casas, bordas de terra grossa.
  - poço coberto com vasos e barris, curral de mureta de tijolo com 2 burros
    e 2 lhamas, cercas de osso e espantalhos de esqueleto.
  - 3 guaritas de madeira com escada, mirante e telhado de acácia em degraus.
  - no fundo: forno de barro fumegando num quintal murado, barraca listrada
    vermelha e branca, oficina escura com pérgola, casinha de terracota com
    ameias brancas e uma barraca de lona branca; rio com 2 cais (baú de pesca).
  - areia vermelha com arbustos secos e cactos.

Convenção de altura igual às outras vilas: y=0 é a camada do chão. No jogo:
    /place template primordial:mesa_village ~ ~-1 ~

Run: python3 build_mesa_village.py
"""
import math
import os
import random

from myth import put_myth_book
from preview import write_preview
from structure_builder import StructureBuilder, byte
from village_common import add_spear_racks, CAMPFIRE, SLAB, SOLID_HINTS, connect_fences, container_loot, stairs

HERE = os.path.dirname(__file__)
OUTPUT = os.path.join(HERE, "..", "..", "src", "main", "resources", "data", "primordial",
                      "structures", "mesa_village.nbt")
PREVIEW = os.path.join(HERE, "previews", "mesa_village.html")

SEED = 53
CENTER, RADIUS = (0, -4), 42          # area covered by red sand

# for check_village.py: the dock posts stand in the river on purpose
CHECK_ALLOWED_OVERLAPS = {("add_dock", "add_river")}

LOOT = {
    "natureza": [
        ("minecraft:red_sand", (4, 12), None), ("minecraft:terracotta", (2, 8), None),
        ("minecraft:cactus", (1, 4), None), ("minecraft:dead_bush", (1, 3), None),
        ("minecraft:clay_ball", (2, 6), None), ("minecraft:dark_oak_log", (1, 4), None),
    ],
    "comida": [
        ("minecraft:bread", (2, 5), None), ("minecraft:cooked_rabbit", (1, 3), None),
        ("minecraft:baked_potato", (2, 5), None), ("minecraft:melon_slice", (2, 6), None),
        ("minecraft:beetroot", (2, 5), None), ("minecraft:cooked_mutton", (1, 3), None),
    ],
    "corantes": [
        ("minecraft:red_dye", (1, 4), None), ("minecraft:orange_dye", (1, 4), None),
        ("minecraft:white_dye", (1, 4), None), ("minecraft:brown_dye", (1, 4), None),
        ("minecraft:bone", (2, 6), None), ("minecraft:leather", (1, 4), None),
    ],
    "ritual": [
        ("minecraft:skeleton_skull", (1, 1), None), ("minecraft:bone_block", (1, 3), None),
        ("minecraft:red_banner", (1, 1), None), ("minecraft:candle", (1, 3), None),
        ("minecraft:lantern", (1, 2), None), ("minecraft:decorated_pot", (1, 1), None),
    ],
    "decoracao": [
        ("minecraft:flower_pot", (1, 2), None), ("minecraft:item_frame", (1, 2), None),
        ("minecraft:torch", (2, 8), None), ("minecraft:flint", (1, 4), None),
        ("minecraft:flint_and_steel", (1, 1), None),
    ],
    "viagem": [
        ("minecraft:saddle", (1, 1), None), ("minecraft:lead", (1, 2), None),
        ("minecraft:compass", (1, 1), None), ("minecraft:map", (1, 2), None),
        ("minecraft:bow", (1, 1), None), ("minecraft:arrow", (4, 12), None),
        ("minecraft:golden_horse_armor", (1, 1), None),
    ],
    "reliquia": [
        ("minecraft:music_disc_chirp", (1, 1), None), ("minecraft:angler_pottery_sherd", (1, 1), None),
        ("minecraft:blade_pottery_sherd", (1, 1), None), ("minecraft:burn_pottery_sherd", (1, 1), None),
        ("minecraft:miner_pottery_sherd", (1, 1), None), ("minecraft:gold_ingot", (1, 3), None),
        ("minecraft:raw_gold", (1, 3), None), ("minecraft:gold_nugget", (2, 7), None),
    ],
}

NAMED_RELICS = {
    "amuleto": ("minecraft:gold_nugget", "Amuleto do Cânion"),
    "mapa": ("minecraft:map", "Mapa do Rio Vermelho"),
    "chave": ("minecraft:tripwire_hook", "Chave da Guarita"),
}

HOUSE_CHEST = [("natureza", 1), ("comida", 2), ("corantes", 1), ("ritual", 1), ("decoracao", 1),
               ("viagem", 1), ("reliquia", 1)]
TOWER_CHEST = [("viagem", 3), ("comida", 1), ("reliquia", 1)]
MARKET_CHEST = [("comida", 2), ("corantes", 2), ("ritual", 1), ("reliquia", 1)]
BARREL = [("comida", 2), ("natureza", 1)]

CHEST_PROPS = {"type": "single", "waterlogged": "false"}
LANTERN_HANG = {"hanging": "true", "waterlogged": "false"}
LANTERN_UP = {"hanging": "false", "waterlogged": "false"}
SLAB_TOP = {"type": "top", "waterlogged": "false"}


# ---------------------------------------------------------------- helpers

def pick(rng, weighted):
    """weighted: [(block, weight), ...]"""
    r = rng.random() * sum(w for _, w in weighted)
    for block, w in weighted:
        r -= w
        if r <= 0:
            return block
    return weighted[-1][0]


WALL_LOW = [("minecraft:stone_bricks", 3), ("minecraft:cobblestone", 1), ("minecraft:mud_bricks", 4),
            ("minecraft:packed_mud", 2)]
WALL_MID = [("minecraft:mud_bricks", 5), ("minecraft:terracotta", 2), ("minecraft:bricks", 2),
            ("minecraft:packed_mud", 1)]
WALL_TOP = [("minecraft:terracotta", 4), ("minecraft:mud_bricks", 3), ("minecraft:bricks", 2)]
PAVING = [("minecraft:polished_granite", 7), ("minecraft:bricks", 4), ("minecraft:granite", 3),
          ("minecraft:terracotta", 3), ("minecraft:mud_bricks", 2), ("minecraft:packed_mud", 1)]
DIRT = [("minecraft:coarse_dirt", 5), ("minecraft:packed_mud", 2), ("minecraft:rooted_dirt", 2),
        ("minecraft:gravel", 2)]


def loot(rng, block_entity_id, recipe, named_relic=None):
    return container_loot(rng, block_entity_id, recipe, LOOT, NAMED_RELICS, named_relic)


def barrel(s, x, y, z, rng, filled=True):
    s.add(x, y, z, "minecraft:barrel", {"facing": "up", "open": "false"},
          block_entity=loot(rng, "minecraft:barrel", BARREL) if filled else None)


def chest(s, x, y, z, facing, rng, recipe=HOUSE_CHEST, named_relic=None):
    s.add(x, y, z, "minecraft:chest", dict(CHEST_PROPS, facing=facing),
          block_entity=loot(rng, "minecraft:chest", recipe, named_relic))


def pot(s, x, z, y=1, facing="south"):
    s.add(x, y, z, "minecraft:decorated_pot", {"facing": facing})


def south_door(s, x, z, y=1):
    for dy, half in ((0, "lower"), (1, "upper")):
        s.add(x, y + dy, z, "minecraft:spruce_door",
              {"facing": "north", "half": half, "hinge": "left", "open": "false", "powered": "false"})


def wall_skull(s, x, y, z, facing):
    s.add(x, y, z, "minecraft:skeleton_wall_skull", {"facing": facing})


def stepped_roof(s, cx, cz, y, half, block, stair_block, cap):
    """Square roof that steps in by one each level; stairs on the edges, planks inside."""
    k = 0
    while half - k >= 1:
        r = half - k
        for x in range(cx - r, cx + r + 1):
            for z in range(cz - r, cz + r + 1):
                ex, ez = abs(x - cx) == r, abs(z - cz) == r
                if ex and ez:
                    s.add(x, y + k, z, block)
                elif x == cx + r:
                    s.add(x, y + k, z, stair_block, stairs("west"))
                elif x == cx - r:
                    s.add(x, y + k, z, stair_block, stairs("east"))
                elif z == cz + r:
                    s.add(x, y + k, z, stair_block, stairs("north"))
                elif z == cz - r:
                    s.add(x, y + k, z, stair_block, stairs("south"))
                else:
                    s.add(x, y + k, z, block)
        k += 1
    s.add(cx, y + k, cz, cap, SLAB)


# ---------------------------------------------------------------- buildings

def add_house(s, cx, cz, hx, hz, rng, named_relic=None):
    """One-storey house, door on the south side. Mixed-block walls, acacia eave, grass roof
    with stepped hay on top and a little rack of skulls."""
    top = 4
    for x in range(cx - hx, cx + hx + 1):
        for z in range(cz - hz, cz + hz + 1):
            edge = abs(x - cx) == hx or abs(z - cz) == hz
            s.add(x, 0, z, "minecraft:stone_bricks" if edge else "minecraft:terracotta")
            if edge:
                s.add(x, 1, z, pick(rng, WALL_LOW))
                for y in (2, 3):
                    s.add(x, y, z, pick(rng, WALL_MID))
                s.add(x, top, z, pick(rng, WALL_TOP))

    front = cz + hz
    south_door(s, cx, front)
    s.add(cx, 3, front, "minecraft:stripped_dark_oak_log", {"axis": "x"})
    for x, z in ((cx - 2, front), (cx + hx, cz), (cx - hx, cz), (cx + 2, cz - hz)):
        s.remove(x, 2, z)
    s.add(cx - 1, 3, front + 1, "minecraft:dark_oak_fence")
    s.add(cx - 1, 2, front + 1, "minecraft:lantern", LANTERN_HANG)
    wall_skull(s, cx - 2, 3, front + 1, "south")
    wall_skull(s, cx + 2, 3, front + 1, "south")
    wall_skull(s, cx + hx + 1, 3, cz - 1, "east")
    wall_skull(s, cx - hx - 1, 3, cz + 1, "west")

    # roof: acacia eave all around, grass deck, two hay steps, skull rack
    deck = top + 1
    e = hx + 1
    ez = hz + 1
    for x in range(cx - e, cx + e + 1):
        for z in range(cz - ez, cz + ez + 1):
            dx, dz = abs(x - cx), abs(z - cz)
            if dx == e and dz == ez:
                s.add(x, deck, z, "minecraft:acacia_planks")
            elif x == cx + e:
                s.add(x, deck, z, "minecraft:acacia_stairs", stairs("west"))
            elif x == cx - e:
                s.add(x, deck, z, "minecraft:acacia_stairs", stairs("east"))
            elif z == cz + ez:
                s.add(x, deck, z, "minecraft:acacia_stairs", stairs("north"))
            elif z == cz - ez:
                s.add(x, deck, z, "minecraft:acacia_stairs", stairs("south"))
            elif dx == hx or dz == hz:
                s.add(x, deck, z, "minecraft:acacia_planks")
            else:
                s.add(x, deck, z, "minecraft:grass_block", {"snowy": "false"})
    for x in range(cx - hx + 1, cx + hx):
        for z in range(cz - hz + 1, cz + hz):
            dx, dz = abs(x - cx), abs(z - cz)
            if dx <= hx - 2 and dz <= hz - 1:
                s.add(x, deck + 1, z, "primordial:thatch")
                if dx <= hx - 3 and dz <= hz - 2:
                    s.add(x, deck + 2, z, "primordial:thatch")
            elif rng.random() < 0.3:
                s.add(x, deck + 1, z, rng.choice(["minecraft:dead_bush", "minecraft:grass"]))
    rack_y = deck + (3 if hx >= 3 and hz >= 2 else 2)
    for dx in (-1, 0, 1):
        s.add(cx + dx, rack_y, cz, "minecraft:dark_oak_fence")
        s.add(cx + dx, rack_y + 1, cz, "minecraft:skeleton_skull", {"rotation": "0"})
    for dx in (-1, 1):
        s.add(cx + dx, rack_y, cz - 1, "minecraft:dark_oak_fence")

    # interior
    s.add(cx - hx + 1, 1, cz - hz + 1, "minecraft:red_bed", {"facing": "north", "part": "head", "occupied": "false"})
    s.add(cx - hx + 1, 1, cz - hz + 2, "minecraft:red_bed", {"facing": "north", "part": "foot", "occupied": "false"})
    chest(s, cx + hx - 1, 1, cz - hz + 1, "west", rng, named_relic=named_relic)
    barrel(s, cx + hx - 1, 1, cz + hz - 1, rng)
    s.add(cx - hx + 1, 1, cz + hz - 1, "minecraft:smoker", {"facing": "east", "lit": "false"})
    for dx in (-1, 0, 1):
        s.add(cx + dx, 1, cz, "primordial:fur_rug")
    s.add(cx, top, cz, "minecraft:lantern", LANTERN_HANG)

    # outside
    barrel(s, cx + hx + 1, 1, cz + hz, rng, filled=False)
    pot(s, cx + 2, front + 1)


def add_guard_tower(s, cx, cz, rng, named_relic=None):
    """Wooden watchtower: four dark oak legs with braces, a ladder in front (south),
    a railed lookout and a stepped acacia roof."""
    deck, roof = 7, 11
    for dx in (-2, 2):
        for dz in (-2, 2):
            for y in range(1, roof):
                s.add(cx + dx, y, cz + dz, "minecraft:dark_oak_log", {"axis": "y"})
            s.add(cx + dx, 0, cz + dz, "minecraft:cobblestone")
    for y in (3,):
        for i in (-1, 0, 1):
            s.add(cx + i, y, cz - 2, "minecraft:dark_oak_fence")
            s.add(cx - 2, y, cz + i, "minecraft:dark_oak_fence")
            s.add(cx + 2, y, cz + i, "minecraft:dark_oak_fence")
    for y in range(1, deck):
        s.add(cx, y, cz + 2, "minecraft:dark_oak_log", {"axis": "y"})
    for y in range(1, deck + 1):
        s.add(cx, y, cz + 3, "minecraft:ladder", {"facing": "south", "waterlogged": "false"})
    for dx in range(-2, 3):
        for dz in range(-2, 3):
            if abs(dx) == 2 and abs(dz) == 2:
                continue
            s.add(cx + dx, deck, cz + dz, "minecraft:spruce_planks")
            if (abs(dx) == 2 or abs(dz) == 2) and (dx, dz) != (0, 2):
                s.add(cx + dx, deck + 1, cz + dz, "minecraft:dark_oak_fence")
    stepped_roof(s, cx, cz, roof, 3, "minecraft:acacia_planks", "minecraft:acacia_stairs", "minecraft:acacia_slab")
    s.add(cx, roof - 1, cz, "minecraft:lantern", LANTERN_HANG)
    chest(s, cx - 1, deck + 1, cz - 1, "south", rng, recipe=TOWER_CHEST, named_relic=named_relic)


def add_fire_pit(s, rng):
    s.add(0, 1, 0, "minecraft:campfire", CAMPFIRE)
    for dx in (-1, 0, 1):
        for dz in (-1, 0, 1):
            s.add(dx, 0, dz, "minecraft:gravel")
            if dx or dz:
                block = rng.choice(["minecraft:cobblestone", "minecraft:andesite", "minecraft:stone_slab",
                                    "minecraft:cobblestone_slab"])
                s.add(dx, 1, dz, block, SLAB if block.endswith("_slab") else None)
    s.add(-2, 1, 1, "minecraft:andesite")
    s.add(2, 1, -1, "minecraft:stone_slab", SLAB)
    # log benches
    for i in (-1, 0, 1):
        s.add(i, 1, -4, "minecraft:jungle_log", {"axis": "x"})
        s.add(i + 1, 1, 4, "minecraft:jungle_log", {"axis": "x"})
        s.add(-4, 1, i + 1, "minecraft:jungle_log", {"axis": "z"})
        s.add(4, 1, i - 1, "minecraft:jungle_log", {"axis": "z"})


def add_totem(s, x, z, height):
    for y in range(1, height + 1):
        s.add(x, y, z, "primordial:totem_pole", {"axis": "y"})
    s.add(x, height + 1, z, "primordial:totem_fire", {"facing": facing_towards(x, z)})  # Brakka


def facing_towards(x, z, tx=0, tz=0):
    dx, dz = tx - x, tz - z
    if abs(dx) >= abs(dz):
        return "east" if dx > 0 else "west"
    return "south" if dz > 0 else "north"


def add_torch_post(s, x, z):
    s.add(x, 1, z, "minecraft:dark_oak_fence")
    s.add(x, 2, z, "minecraft:dark_oak_fence")
    s.add(x, 3, z, "minecraft:torch")


def add_well(s, cx, cz, rng):
    """Brick well with water, four posts and a stepped wooden roof; pots and barrels around."""
    for x in range(cx - 2, cx + 3):
        for z in range(cz - 2, cz + 3):
            edge = abs(x - cx) == 2 or abs(z - cz) == 2
            if edge:
                s.add(x, 0, z, "minecraft:bricks")
                s.add(x, 1, z, pick(rng, [("minecraft:bricks", 3), ("minecraft:red_terracotta", 2),
                                          ("minecraft:granite", 1)]))
            else:
                s.add(x, 0, z, "minecraft:water", {"level": "0"})
                s.add(x, 1, z, "minecraft:water", {"level": "0"})
    for dx in (-2, 2):
        for dz in (-2, 2):
            for y in (2, 3):
                s.add(cx + dx, y, cz + dz, "minecraft:dark_oak_fence")
    stepped_roof(s, cx, cz, 4, 2, "minecraft:spruce_planks", "minecraft:spruce_stairs", "minecraft:spruce_slab")
    for x, z in ((cx - 3, cz - 1), (cx - 3, cz + 1), (cx - 2, cz + 3), (cx - 1, cz + 4), (cx + 1, cz + 3),
                 (cx + 3, cz + 2)):
        pot(s, x, z)
    for x, z, h in ((cx + 3, cz - 1, 2), (cx + 4, cz - 1, 1), (cx + 3, cz, 1), (cx + 4, cz + 1, 1)):
        for y in range(1, h + 1):
            barrel(s, x, y, z, rng, filled=(y == 1))


def add_pen(s, x0, z0, x1, z1, gate):
    """Low brick wall (walls are too high for animals to jump), torches on the corners."""
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if x not in (x0, x1) and z not in (z0, z1):
                continue
            if (x, z) == gate:
                s.add(x, 1, z, "minecraft:acacia_fence_gate",
                      {"facing": "south", "in_wall": "true", "open": "false", "powered": "false"})
                continue
            s.add(x, 1, z, "minecraft:brick_wall")
            if x in (x0, x1) and z in (z0, z1):
                s.add(x, 2, z, "minecraft:torch")
    s.add(x0 + 1, 1, z0 + 1, "minecraft:hay_block", {"axis": "y"})
    s.add(x0 + 2, 1, z0 + 1, "minecraft:water_cauldron", {"level": "3"})


def add_bone_fence(s, cells):
    for i, (x, z) in enumerate(cells):
        if i % 3 == 0:
            s.add(x, 1, z, "minecraft:bone_block", {"axis": "y"})
            s.add(x, 2, z, "minecraft:bone_block", {"axis": "y"})
        else:
            s.add(x, 1, z, "minecraft:birch_fence")


def add_scarecrow(s, x, z):
    """Skeleton figure: fence legs, bone torso with fence arms, skull head."""
    s.add(x, 1, z, "minecraft:birch_fence")
    s.add(x, 2, z, "minecraft:bone_block", {"axis": "y"})
    s.add(x - 1, 2, z, "minecraft:birch_fence")
    s.add(x + 1, 2, z, "minecraft:birch_fence")
    s.add(x, 3, z, "minecraft:skeleton_skull", {"rotation": "0"})


def add_kiln_yard(s, cx, cz, rng):
    """Walled yard with a small clay oven hut that has a smoking chimney."""
    x0, x1, z0, z1 = cx - 5, cx + 4, cz - 4, cz + 3
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if (x in (x0, x1) or z in (z0, z1)) and (x, z) not in ((cx, z1), (cx + 1, z1)):
                s.add(x, 1, z, "minecraft:mud_brick_wall")
    for x in range(cx - 2, cx + 1):
        for z in range(cz - 3, cz):
            edge = x in (cx - 2, cx) or z in (cz - 3, cz - 1)
            if edge:
                for y in (1, 2, 3):
                    s.add(x, y, z, pick(rng, [("minecraft:terracotta", 3), ("minecraft:bricks", 1),
                                              ("minecraft:granite", 1)]))
    s.add(cx - 1, 1, cz - 1, "minecraft:furnace", {"facing": "south", "lit": "true"})
    s.add(cx - 1, 2, cz - 1, "minecraft:bricks")
    stepped_roof(s, cx - 1, cz - 2, 4, 1, "minecraft:granite", "minecraft:granite_stairs", "minecraft:granite_slab")
    for y in range(1, 7):
        s.add(cx + 1, y, cz - 3, "minecraft:bricks")
    s.add(cx + 1, 7, cz - 3, "minecraft:campfire", CAMPFIRE)
    s.add(cx + 2, 1, cz - 2, "minecraft:blast_furnace", {"facing": "south", "lit": "false"})
    barrel(s, cx - 4, 1, cz - 3, rng)
    barrel(s, cx - 4, 1, cz - 2, rng, filled=False)
    s.add(cx - 4, 1, cz + 1, "minecraft:crafting_table")
    pot(s, cx + 3, cz + 2)
    pot(s, cx - 4, cz + 2)


def add_canopy_stall(s, x0, z0, x1, z1, colors, rng, goods):
    for x in (x0, x1):
        for z in (z0, z1):
            for y in (1, 2, 3):
                s.add(x, y, z, "minecraft:dark_oak_fence")
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            s.add(x, 4, z, f"minecraft:{colors[(x - x0) % len(colors)]}_wool")
    for kind, x, z in goods:
        if kind == "barrel":
            barrel(s, x, 1, z, rng)
        elif kind == "chest":
            chest(s, x, 1, z, "south", rng, recipe=MARKET_CHEST)
        elif kind == "table":
            s.add(x, 1, z, "minecraft:spruce_slab", SLAB_TOP)
        elif kind == "pot":
            pot(s, x, z)
        elif kind == "hay":
            s.add(x, 1, z, "minecraft:hay_block", {"axis": "y"})


def add_workshop(s, cx, cz, rng):
    """Dark brick workshop with a dark oak pergola in front (south)."""
    hx, hz, top = 4, 3, 4
    dark = [("minecraft:bricks", 4), ("minecraft:mud_bricks", 3), ("minecraft:packed_mud", 2),
            ("minecraft:stone_bricks", 2)]
    for x in range(cx - hx, cx + hx + 1):
        for z in range(cz - hz, cz + hz + 1):
            edge = abs(x - cx) == hx or abs(z - cz) == hz
            s.add(x, 0, z, "minecraft:stone_bricks" if edge else "minecraft:packed_mud")
            if edge:
                for y in range(1, top + 1):
                    s.add(x, y, z, pick(rng, dark))
            s.add(x, top + 1, z, "minecraft:mud_bricks" if edge else "minecraft:packed_mud")
            if edge and (x + z) % 2 == 0:
                s.add(x, top + 2, z, "minecraft:mud_brick_slab", SLAB)
    front = cz + hz
    south_door(s, cx, front)
    for x in (cx - 2, cx + 2):
        s.remove(x, 2, front)
    # pergola
    for x in (cx - 3, cx + 3):
        for y in range(1, top + 1):
            s.add(x, y, front + 3, "minecraft:dark_oak_log", {"axis": "y"})
    for x in range(cx - 3, cx + 4):
        s.add(x, top, front + 3, "minecraft:dark_oak_log", {"axis": "x"})
        for z in (front + 1, front + 2):
            if x % 2 == 0:
                s.add(x, top, z, "minecraft:dark_oak_slab", SLAB_TOP)
    s.add(cx - 2, 1, front + 1, "minecraft:anvil", {"facing": "north"})
    s.add(cx + 2, 1, front + 1, "minecraft:grindstone", {"face": "floor", "facing": "north"})
    barrel(s, cx + 3, 1, front + 1, rng)
    # inside
    s.add(cx - 3, 1, cz - 2, "minecraft:smithing_table")
    s.add(cx - 2, 1, cz - 2, "minecraft:blast_furnace", {"facing": "south", "lit": "false"})
    chest(s, cx + 3, 1, cz - 2, "west", rng)
    s.add(cx + 3, 1, cz + 1, "minecraft:red_bed", {"facing": "north", "part": "head", "occupied": "false"})
    s.add(cx + 3, 1, cz + 2, "minecraft:red_bed", {"facing": "north", "part": "foot", "occupied": "false"})
    s.add(cx, top, cz, "minecraft:lantern", LANTERN_HANG)


def add_white_house(s, cx, cz, rng):
    """Small terracotta house with white merlons and a little white chimney on the roof."""
    hx, hz, top = 3, 2, 4
    for x in range(cx - hx, cx + hx + 1):
        for z in range(cz - hz, cz + hz + 1):
            edge = abs(x - cx) == hx or abs(z - cz) == hz
            s.add(x, 0, z, "minecraft:stone_bricks" if edge else "minecraft:terracotta")
            if edge:
                s.add(x, 1, z, pick(rng, WALL_LOW))
                for y in range(2, top + 1):
                    s.add(x, y, z, pick(rng, WALL_MID))
            s.add(x, top + 1, z, "minecraft:terracotta")
            if edge and (abs(x - cx) == hx and abs(z - cz) == hz or (x - cx) % 3 == 0 and abs(z - cz) == hz):
                s.add(x, top + 2, z, "minecraft:white_terracotta")
    for y in (6, 7):
        s.add(cx + 1, y, cz - 1, "minecraft:white_terracotta")
        s.add(cx - 1, y, cz, "minecraft:white_terracotta")
    south_door(s, cx, cz + hz)
    s.remove(cx - 2, 2, cz + hz)
    s.remove(cx + hx, 2, cz)
    wall_skull(s, cx + 2, 3, cz + hz + 1, "south")
    s.add(cx - 2, 1, cz - 1, "minecraft:red_bed", {"facing": "north", "part": "head", "occupied": "false"})
    s.add(cx - 2, 1, cz, "minecraft:red_bed", {"facing": "north", "part": "foot", "occupied": "false"})
    barrel(s, cx + 2, 1, cz - 1, rng)
    s.add(cx, top, cz, "minecraft:lantern", LANTERN_HANG)


# ---------------------------------------------------------------- river & ground

RIVER = [(2, -42), (16, -32), (28, -24), (44, -12)]


def river_center_z(x):
    for (xa, za), (xb, zb) in zip(RIVER, RIVER[1:]):
        if xa <= x <= xb:
            return za + (zb - za) * (x - xa) / (xb - xa)
    return None


def inside_ground(x, z, margin=0):
    return math.hypot(x - CENTER[0], z - CENTER[1]) <= RADIUS - 2.5 - margin


def add_river(s, rng, half_width=3):
    water = set()
    for x in range(RIVER[0][0], RIVER[-1][0] + 1):
        c = river_center_z(x)
        for z in range(round(c - half_width), round(c + half_width) + 1):
            if inside_ground(x, z, margin=1):
                s.add(x, 0, z, "minecraft:water", {"level": "0"})
                water.add((x, z))
    for x, z in sorted(water):
        if (x, z + 1) not in water and inside_ground(x, z + 1) and rng.random() < 0.25:
            for y in range(1, rng.randint(2, 4)):
                s.add(x, y, z + 1, "minecraft:sugar_cane", {"age": "0"})
            s.add(x, 0, z + 1, "minecraft:red_sand")
    return water


def add_dock(s, x, water, fishing_chest=False):
    """Two-plank dock going north from the south bank into the river."""
    zs = max(z for (wx, z) in water if wx == x)  # southmost water cell in this column
    for dx in (0, 1):
        for z in range(zs - 3, zs + 2):
            s.add(x + dx, 1, z, "minecraft:spruce_planks")
    for dx in (-1, 2):
        for y in (0, 1, 2):
            s.add(x + dx, y, zs - 3, "minecraft:spruce_log", {"axis": "y"})
    if fishing_chest:
        s.add(x, 2, zs - 3, "minecraft:chest", dict(CHEST_PROPS, facing="south"), block_entity={
            "id": "minecraft:chest", "Items": [
                {"Slot": byte(i), "id": "minecraft:fishing_rod", "Count": byte(1)} for i in range(3)]})


def add_paths(s, rng, rects):
    """Paving of granite, brick and terracotta, with ragged dirt edges."""
    cells = set()
    for x0, z0, x1, z1 in rects:
        for x in range(min(x0, x1), max(x0, x1) + 1):
            for z in range(min(z0, z1), max(z0, z1) + 1):
                cells.add((x, z))
    for x, z in sorted(cells):
        if not s.has_block(x, 0, z):
            s.add(x, 0, z, pick(rng, PAVING))
    for x, z in sorted(cells):
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (x + dx, z + dz)
            if n not in cells and not s.has_block(n[0], 0, n[1]) and rng.random() < 0.55:
                s.add(n[0], 0, n[1], pick(rng, DIRT))


def add_dirt_patches(s, rng, patches):
    """Irregular patches of coarse dirt, gravel and packed mud on the sand."""
    for cx, cz, r in patches:
        for x in range(cx - r - 2, cx + r + 3):
            for z in range(cz - r - 2, cz + r + 3):
                d = math.hypot(x - cx, z - cz) + 1.6 * math.sin(1.7 * x + 0.9 * z)
                if d <= r and not s.has_block(x, 0, z) and rng.random() < 0.85:
                    s.add(x, 0, z, pick(rng, DIRT))


def add_cactus(s, x, z, height):
    for y in range(1, height + 1):
        s.add(x, y, z, "minecraft:cactus", {"age": "0"})


def cactus_spot_free(s, x, z):
    for dx, dz in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
        for y in (1, 2, 3):
            if s.has_block(x + dx, y, z + dz):
                return False
        if (dx, dz) == (0, 0):
            below = s.get_block(x, 0, z)
            if below and below[0] not in ("minecraft:red_sand",):
                return False
    return True


def fill_red_sand(s, rng):
    cells = []
    cx, cz = CENTER
    for x in range(cx - RADIUS - 3, cx + RADIUS + 4):
        for z in range(cz - RADIUS - 3, cz + RADIUS + 4):
            angle = math.atan2(z - cz, x - cx)
            edge = RADIUS + 1.5 * math.sin(3 * angle) + 1.0 * math.cos(5 * angle + 1)
            if math.hypot(x - cx, z - cz) <= edge and not s.has_block(x, 0, z):
                s.add(x, 0, z, "minecraft:red_sand")
                cells.append((x, z))
    rng.shuffle(cells)
    bushes = cacti = 0
    for x, z in cells:
        if s.has_block(x, 1, z):
            continue
        if cacti < 14 and math.hypot(x, z) > 12 and rng.random() < 0.02 and cactus_spot_free(s, x, z):
            add_cactus(s, x, z, rng.randint(2, 3))
            cacti += 1
        elif bushes < 90 and rng.random() < 0.07:
            s.add(x, 1, z, "minecraft:dead_bush")
            bushes += 1


def connect_walls(s):
    """Set wall connection properties from their neighbors, like the game would."""
    offsets = {"north": (0, -1), "south": (0, 1), "east": (1, 0), "west": (-1, 0)}
    for x, y, z in s.positions():
        name, _ = s.get_block(x, y, z)
        if not name.endswith("_wall"):
            continue
        props = {"waterlogged": "false"}
        linked = []
        for direction, (dx, dz) in offsets.items():
            n = s.get_block(x + dx, y, z + dz)
            ok = bool(n) and (n[0].endswith("_wall") or n[0].endswith("_fence_gate")
                              or any(h in n[0] for h in SOLID_HINTS))
            props[direction] = "low" if ok else "none"
            if ok:
                linked.append(direction)
        straight = sorted(linked) in (["east", "west"], ["north", "south"])
        props["up"] = "false" if straight and not s.has_block(x, y + 1, z) else "true"
        s.add(x, y, z, name, props)


def villager(level=1):
    return {"VillagerData": {"type": "minecraft:desert", "profession": "minecraft:none", "level": level}}


# ---------------------------------------------------------------- layout

def build():
    rng = random.Random(SEED)
    s = StructureBuilder()

    # plaza
    add_fire_pit(s, rng)
    for x, z, h in ((-2, 6, 5), (-7, -2, 4), (1, -7, 5), (7, -3, 4)):
        add_totem(s, x, z, h)
    for x, z in ((-7, -5), (6, -6), (8, 1), (-6, 3)):
        add_torch_post(s, x, z)

    # houses: left, right-back, right-front
    add_house(s, -17, 1, 4, 3, rng, named_relic="amuleto")
    add_house(s, 15, -5, 4, 3, rng)
    add_house(s, 20, 6, 4, 3, rng, named_relic="chave")

    # back row
    add_kiln_yard(s, -19, -14, rng)
    add_canopy_stall(s, -12, -16, -8, -13, ["white", "red"], rng,
                     goods=[("barrel", -11, -15), ("table", -10, -15), ("chest", -9, -15), ("hay", -11, -13)])
    add_workshop(s, -2, -22, rng)
    add_guard_tower(s, 7, -24, rng, named_relic="mapa")
    add_canopy_stall(s, 10, -18, 13, -16, ["white", "light_gray"], rng,
                     goods=[("table", 11, -17), ("table", 12, -17), ("pot", 11, -16), ("barrel", 13, -17)])
    add_white_house(s, 18, -22, rng)

    # side towers
    add_guard_tower(s, -31, -9, rng)
    add_guard_tower(s, 33, -11, rng)

    # front
    add_well(s, 0, 16, rng)
    add_pen(s, -23, 13, -14, 19, gate=(-18, 19))
    add_bone_fence(s, [(-26, z) for z in range(4, 14)])
    add_bone_fence(s, [(x, 20) for x in range(13, 21)])
    add_scarecrow(s, -7, 22)
    add_scarecrow(s, -28, 17)
    add_scarecrow(s, 24, 20)

    water = add_river(s, rng)
    add_dock(s, 22, water, fishing_chest=True)
    add_dock(s, 28, water)

    for x, z, h in ((-11, 21, 2), (-24, 6, 3), (27, 15, 3), (-30, 2, 2), (12, 26, 3)):
        if cactus_spot_free(s, x, z):
            add_cactus(s, x, z, h)

    add_paths(s, rng, [
        # square ring around the plaza
        (-8, -8, 8, -6), (-8, 6, 8, 8), (-8, -8, -6, 8), (6, -8, 8, 8),
        (-1, -18, 1, -9),                                     # oficina (norte)
        (-1, 9, 1, 12),                                       # poço (sul)
        (-18, 5, -9, 7),                                      # casa da esquerda
        (9, -1, 15, 1), (14, -1, 16, -1),                     # casa de trás à direita
        (2, 10, 20, 11),                                      # casa da frente à direita
        (-19, -9, -2, -8), (-19, -10, -18, -10),              # quintal do forno
        (-10, -12, -9, -9),                                   # barraca listrada
        (2, -13, 18, -11), (6, -20, 8, -14), (17, -19, 18, -14),  # guarita, barraca branca e casinha
    ])
    print('spear racks:', add_spear_racks(s, [(4, -16, 'south'), (-9, 3, 'east'), (10, 12, 'north')]))
    add_dirt_patches(s, rng, [(0, 16, 7), (-6, 21, 4), (-17, 8, 3), (20, 13, 4), (-12, 10, 3),
                              (12, 14, 3), (-2, -14, 3), (24, -4, 3), (-30, -4, 3)])
    fill_red_sand(s, rng)
    connect_fences(s, SOLID_HINTS + ("bone_block", "stone_bricks", "granite", "packed_mud", "andesite"))
    connect_walls(s)

    for x, z, variant in ((-21, 15, 0), (-16, 17, 0)):
        s.add_entity(x, 1, z, "minecraft:llama", {
            "Variant": variant, "Tame": byte(1), "DecorItem": {"id": "minecraft:blue_carpet", "Count": byte(1)},
        })
    for x, z in ((-20, 17), (-17, 15)):
        s.add_entity(x, 1, z, "minecraft:donkey", {"Tame": byte(1)})
    s.add_entity(2, 1, 2, "minecraft:villager", villager(level=5))
    s.add_entity(-12, 1, 6, "minecraft:villager", villager())
    s.add_entity(5, 1, -12, "minecraft:villager", villager())

    os.makedirs(os.path.dirname(OUTPUT), exist_ok=True)
    os.makedirs(os.path.dirname(PREVIEW), exist_ok=True)
    print("livro do mito no baú em", put_myth_book(s, "mesa_village"))
    size = s.write(OUTPUT)
    write_preview(s, PREVIEW, "Vila do cânion", ground="#be6621", tints={
        "grass_block": "#9c9a4a", "grass": "#9c9a4a",
    })
    print(f"wrote {OUTPUT}")
    print(f"wrote {PREVIEW}")
    print(f"size={size[:3]} blocks={size[3]} palette={size[4]} entities={size[5]}")


if __name__ == "__main__":
    build()
