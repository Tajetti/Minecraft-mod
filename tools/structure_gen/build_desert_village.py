"""Generates data/primordial/structures/desert_village.nbt (+ an HTML preview).

Vila do deserto, a partir da imagem de referência:
  - casas de terracota com beiral de tijolo e telhado de grama em dois degraus
    (arbustos secos em cima, vaso-chaminé soltando fumaça); a maior tem um
    toldo xadrez sobre um quintal de mureta de arenito.
  - praça de ladrilhos avermelhados, bancos de arenito, 4 pilares, fogueira
    com caveiras no centro.
  - 2 torres de arenito com mirante de madeira, uma plataforma elevada com
    feno e barris embaixo, um prédio de arenito com pérgola de lona listrada
    e uma barraca listrada.
  - curral com lhama e galinhas, oásis com palmeiras e cana, cactos e
    arbustos secos espalhados pela areia.

Convenção de altura igual à vila da selva: y=0 é a camada do chão. No jogo:
    /place template primordial:desert_village ~ ~-1 ~

Run: python3 build_desert_village.py
"""
import math
import os
import random

from myth import put_myth_book
from preview import write_preview
from structure_builder import StructureBuilder, byte
from village_common import (
    add_spear_racks,
    CAMPFIRE, DIRS, ROT_FOR_DOOR, SLAB, Local, connect_fences, container_loot, stairs,
)

HERE = os.path.dirname(__file__)
OUTPUT = os.path.join(HERE, "..", "..", "src", "main", "resources", "data", "primordial",
                      "structures", "desert_village.nbt")
PREVIEW = os.path.join(HERE, "previews", "desert_village.html")

SEED = 11

LOOT = {
    "natureza": [
        ("minecraft:cactus", (1, 4), None), ("minecraft:sand", (4, 12), None),
        ("minecraft:dead_bush", (1, 3), None), ("minecraft:sandstone", (2, 8), None),
        ("minecraft:sugar_cane", (2, 6), None), ("minecraft:jungle_log", (1, 4), None),
    ],
    "comida": [
        ("minecraft:bread", (2, 5), None), ("minecraft:cooked_rabbit", (1, 3), None),
        ("minecraft:rabbit", (1, 3), None), ("minecraft:wheat", (2, 6), None),
        ("minecraft:beetroot", (2, 5), None), ("minecraft:melon_slice", (2, 6), None),
        ("minecraft:dried_kelp", (3, 8), None), ("minecraft:hay_block", (1, 2), None),
    ],
    "corantes": [
        ("minecraft:yellow_dye", (1, 4), None), ("minecraft:orange_dye", (1, 4), None),
        ("minecraft:red_dye", (1, 4), None), ("minecraft:green_dye", (1, 4), None),
        ("minecraft:brown_dye", (1, 4), None), ("minecraft:rabbit_hide", (1, 4), None),
        ("minecraft:bone", (1, 4), None), ("minecraft:feather", (2, 6), None),
    ],
    "ritual": [
        ("minecraft:red_banner", (1, 1), None), ("minecraft:yellow_banner", (1, 1), None),
        ("minecraft:red_wool", (1, 4), None), ("minecraft:yellow_wool", (1, 4), None),
        ("minecraft:white_wool", (1, 4), None), ("minecraft:candle", (1, 3), None),
        ("minecraft:lantern", (1, 2), None),
    ],
    "decoracao": [
        ("minecraft:decorated_pot", (1, 1), None), ("minecraft:flower_pot", (1, 2), None),
        ("minecraft:item_frame", (1, 2), None), ("minecraft:torch", (2, 8), None),
        ("minecraft:flint", (1, 4), None), ("minecraft:flint_and_steel", (1, 1), None),
    ],
    "viagem": [
        ("minecraft:lead", (1, 2), None), ("minecraft:saddle", (1, 1), None),
        ("minecraft:water_bucket", (1, 1), None), ("minecraft:compass", (1, 1), None),
        ("minecraft:map", (1, 2), None), ("minecraft:bow", (1, 1), None),
        ("minecraft:arrow", (4, 12), None),
        ("minecraft:potion", (1, 1), {"Potion": "minecraft:fire_resistance"}),
    ],
    "reliquia": [
        ("minecraft:music_disc_cat", (1, 1), None), ("minecraft:arms_up_pottery_sherd", (1, 1), None),
        ("minecraft:archer_pottery_sherd", (1, 1), None), ("minecraft:prize_pottery_sherd", (1, 1), None),
        ("minecraft:skull_pottery_sherd", (1, 1), None), ("minecraft:emerald", (1, 3), None),
        ("minecraft:gold_nugget", (2, 7), None), ("minecraft:gold_ingot", (1, 2), None),
    ],
}

NAMED_RELICS = {
    "amuleto": ("minecraft:gold_nugget", "Amuleto das Areias"),
    "mapa": ("minecraft:map", "Mapa do Oásis"),
    "chave": ("minecraft:tripwire_hook", "Chave da Torre"),
}

HOUSE_CHEST = [("natureza", 1), ("comida", 2), ("corantes", 1), ("ritual", 1), ("decoracao", 1),
               ("viagem", 1), ("reliquia", 1)]
MARKET_CHEST = [("comida", 2), ("ritual", 2), ("corantes", 2), ("reliquia", 1)]
BARREL = [("comida", 2), ("natureza", 1)]

LEAVES = {"distance": "1", "persistent": "true", "waterlogged": "false"}


def loot(rng, block_entity_id, recipe, named_relic=None):
    return container_loot(rng, block_entity_id, recipe, LOOT, NAMED_RELICS, named_relic)


def chest(rng, recipe, named_relic=None):
    return loot(rng, "minecraft:chest", recipe, named_relic)


CHEST_PROPS = {"type": "single", "waterlogged": "false"}
# a lone wall block drawn as a thin square post
WALL_POST = {"up": "true", "north": "none", "east": "none", "south": "none", "west": "none", "waterlogged": "false"}


def trapdoor_top(facing="north"):
    return {"facing": facing, "half": "top", "open": "false", "powered": "false", "waterlogged": "false"}


def add_desert_house(s, cx, cz, door_side, hx, hz, rng, chimney, vines=(), named_relic=None):
    """Terracotta house with a brick eave and a two-step grass (sod) roof.
    hx: half-width along the door wall, hz: half-depth; chimney: local (dx, dz) on the upper roof."""
    L = Local(s, cx, cz, ROT_FOR_DOOR[door_side])
    wall_h = 4

    for dx in range(-hx, hx + 1):
        for dz in range(-hz, hz + 1):
            edge = abs(dx) == hx or abs(dz) == hz
            L.add(dx, 0, dz, "minecraft:packed_mud" if edge else "minecraft:smooth_sandstone")
            if edge:
                for y in range(1, wall_h + 1):
                    L.add(dx, y, dz, "minecraft:mud_bricks")

    # door, small windows, lantern hanging from a fence bracket next to the door
    L.add(0, 1, -hz, "minecraft:spruce_door",
          {"facing": "south", "half": "lower", "hinge": "left", "open": "false", "powered": "false"})
    L.add(0, 2, -hz, "minecraft:spruce_door",
          {"facing": "south", "half": "upper", "hinge": "left", "open": "false", "powered": "false"})
    for dx in (-1, 0, 1):
        L.add(dx, 3, -hz, "minecraft:stripped_jungle_log", {"axis": "x"})
    for wx, wz in [(-hx, 0), (hx, 0)] + ([(2, -hz)] if hx >= 3 else []):
        L.remove(wx, 2, wz)
    L.add(-2, 3, -hz - 1, "minecraft:jungle_fence")
    L.add(-2, 2, -hz - 1, "minecraft:lantern", {"hanging": "true", "waterlogged": "false"})

    # roof: lower sod deck with brick eave, upper sod tier with brick edge
    roof_y = wall_h + 1
    _sod_tier(L, roof_y, hx, hz, eave=1)
    _sod_tier(L, roof_y + 1, hx - 1, hz - 1, eave=0)

    # plants on the visible sod
    for dx in range(-hx, hx + 1):
        for dz in range(-hz, hz + 1):
            lower = abs(dx) == hx or abs(dz) == hz
            upper = abs(dx) <= hx - 2 and abs(dz) <= hz - 2
            if (lower or upper) and (dx, dz) != chimney and rng.random() < (0.3 if lower else 0.35):
                plant = rng.choice(["minecraft:dead_bush", "minecraft:dead_bush", "minecraft:grass"])
                L.add(dx, roof_y + (1 if lower else 2), dz, plant)

    # chimney: a hidden campfire with a pot on top, smoke comes out of the pot
    cdx, cdz = chimney
    L.add(cdx, roof_y + 1, cdz, "minecraft:campfire", CAMPFIRE)
    L.add(cdx, roof_y + 2, cdz, "minecraft:decorated_pot", {"facing": "north"})

    for vdx, vdz, attached in vines:
        for y in range(2, wall_h + 1):
            L.add(vdx, y, vdz, "minecraft:vine", {attached: "true"})

    # interior
    L.add(-(hx - 1), 1, hz - 1, "minecraft:red_bed", {"facing": "south", "part": "head", "occupied": "false"})
    L.add(-(hx - 1), 1, hz - 2, "minecraft:red_bed", {"facing": "south", "part": "foot", "occupied": "false"})
    L.add(hx - 1, 1, hz - 1, "minecraft:barrel", {"facing": "up", "open": "false"},
          block_entity=loot(rng, "minecraft:barrel", BARREL))
    L.add(hx - 1, 1, -(hz - 1), "minecraft:chest", dict(CHEST_PROPS, facing="west"),
          block_entity=chest(rng, HOUSE_CHEST, named_relic))
    L.add(-(hx - 1), 1, -(hz - 1), "minecraft:smoker", {"facing": "east", "lit": "false"})
    L.add_if_free(0, 1, 0, "primordial:fur_rug")
    L.add_if_free(0, 1, 1, "primordial:fur_rug")
    L.add(0, wall_h, 0, "minecraft:lantern", {"hanging": "true", "waterlogged": "false"})

    # outside the door, and a wicker basket (composter) at the front corner
    L.add(2, 1, -hz - 1, "minecraft:decorated_pot", {"facing": "north"})
    L.add(-2, 1, -hz - 1, "minecraft:barrel", {"facing": "up", "open": "false"})
    L.add(-hx, 1, -hz - 1, "minecraft:composter", {"level": "3"})


def _sod_tier(L, y, hx, hz, eave):
    """A flat grass layer whose border is a jungle-wood edge; eave=1 pushes the edge one block out."""
    ex, ez = hx + eave, hz + eave
    for dx in range(-ex, ex + 1):
        for dz in range(-ez, ez + 1):
            on_edge = abs(dx) == ex or abs(dz) == ez
            if not on_edge:
                L.add(dx, y, dz, "minecraft:grass_block", {"snowy": "false"})
            elif abs(dx) == ex and abs(dz) == ez:
                L.add(dx, y, dz, "minecraft:jungle_planks")
            elif dx == ex:
                L.add(dx, y, dz, "minecraft:jungle_stairs", stairs("west"))
            elif dx == -ex:
                L.add(dx, y, dz, "minecraft:jungle_stairs", stairs("east"))
            elif dz == ez:
                L.add(dx, y, dz, "minecraft:jungle_stairs", stairs("north"))
            else:
                L.add(dx, y, dz, "minecraft:jungle_stairs", stairs("south"))


def add_awning_yard(s, x0, x1, z0, z1, gate_x, rng):
    """Low sandstone-walled yard next to a house wall (at x0-1), with a checkered
    cloth awning on posts. Walls on x1, z0 and z1; gate on the z0 side."""
    for x in range(x0, x1 + 1):
        for z in (z0, z1):
            if (x, z) == (gate_x, z0):
                s.add(x, 1, z, "minecraft:acacia_fence_gate",
                      {"facing": "north", "in_wall": "false", "open": "false", "powered": "false"})
            else:
                s.add(x, 1, z, "minecraft:sandstone")
    for z in range(z0, z1 + 1):
        s.add(x1, 1, z, "minecraft:sandstone")

    # the house eave already sits on x0 at y=5, so the cloth starts one block further out;
    # it steps down once away from the house, like a sloped awning
    ax0, ax1, az0, az1 = x0 + 1, x1 - 1, z0 + 1, z1 - 1
    step_x = ax0 + 2
    pattern = ["red", "yellow", "white", "brown"]
    for x in range(ax0, ax1 + 1):
        level = 4 if x < step_x else 3
        for z in range(az0, az1 + 1):
            s.add(x, level, z, "minecraft:spruce_trapdoor", trapdoor_top())
            color = pattern[((x - ax0) // 2 + 2 * ((z - az0) // 2)) % 4]
            s.add(x, level + 1, z, f"minecraft:{color}_carpet")

    # supports: a beam against the house wall under the eave, and posts that go all the
    # way up to the cloth (the post top replaces the trapdoor, the carpet rests on it)
    for z in range(az0, az1 + 1):
        s.add(x0, 4, z, "minecraft:stripped_jungle_log", {"axis": "z"})
    for z in (az0, (az0 + az1) // 2, az1):
        for y in range(1, 5):
            s.add(step_x - 1, y, z, "minecraft:mud_brick_wall", WALL_POST)
        for y in range(1, 4):
            s.add(ax1, y, z, "minecraft:mud_brick_wall", WALL_POST)

    s.add(x0, 1, z1 - 1, "minecraft:crafting_table")
    s.add(x0, 1, z1 - 2, "minecraft:barrel", {"facing": "up", "open": "false"},
          block_entity=loot(rng, "minecraft:barrel", BARREL))
    s.add(x0 + 1, 1, z1 - 1, "minecraft:decorated_pot", {"facing": "north"})
    s.add(x0 + 3, 1, z1 - 2, "minecraft:composter", {"level": "3"})
    s.add(x0 + 4, 1, z0 + 2, "minecraft:potted_cactus")


def add_plaza(s, half=5):
    for x in range(-half, half + 1):
        for z in range(-half, half + 1):
            r = (x * 7 + z * 13) % 10
            block = "minecraft:polished_granite" if r < 5 else ("minecraft:terracotta" if r < 8 else "minecraft:granite")
            s.add(x, 0, z, block)

    # benches on the border, leaving the 5 middle cells of each side open for the roads
    for t in range(-half, half + 1):
        if abs(t) <= 2:
            continue
        for x, z, facing in ((half, t, "east"), (-half, t, "west"), (t, half, "south"), (t, -half, "north")):
            if abs(x) == half and abs(z) == half:
                s.add(x, 1, z, "minecraft:smooth_sandstone")
            else:
                s.add(x, 1, z, "minecraft:smooth_sandstone_stairs", stairs(facing))

    for px in (-3, 3):
        for pz in (-3, 3):
            s.add(px, 1, pz, "minecraft:cut_sandstone")
            s.add(px, 2, pz, "minecraft:cut_sandstone")
            s.add(px, 3, pz, "primordial:totem_sun", {"facing": facing_towards(px, pz)})  # Ohr
            s.add(px, 4, pz, "minecraft:lantern", {"hanging": "false", "waterlogged": "false"})

    s.add(0, 1, 0, "minecraft:campfire", CAMPFIRE)
    for dx, dz, rotation in ((-1, -1, 6), (1, -1, 10), (1, 1, 14), (-1, 1, 2)):
        s.add(dx, 1, dz, "minecraft:skeleton_skull", {"rotation": str(rotation)})
    s.add(2, 1, 4, "minecraft:decorated_pot", {"facing": "south"})
    s.add(-4, 1, 2, "minecraft:decorated_pot", {"facing": "west"})
    s.add(4, 1, -2, "minecraft:decorated_pot", {"facing": "east"})


def facing_towards(x, z, tx=0, tz=0):
    dx, dz = tx - x, tz - z
    if abs(dx) >= abs(dz):
        return "east" if dx > 0 else "west"
    return "south" if dz > 0 else "north"


def add_paths(s, rng, rects):
    """Dirt/mud paths with a few granite tiles mixed in. rects: (x0, z0, x1, z1) inclusive."""
    for x0, z0, x1, z1 in rects:
        for x in range(min(x0, x1), max(x0, x1) + 1):
            for z in range(min(z0, z1), max(z0, z1) + 1):
                if s.has_block(x, 0, z):
                    continue
                r = rng.random()
                if r < 0.45:
                    block = "minecraft:packed_mud"
                elif r < 0.65:
                    block = "minecraft:coarse_dirt"
                elif r < 0.8:
                    block = "minecraft:dirt_path"
                elif r < 0.9:
                    block = "minecraft:polished_granite"
                else:
                    block = "minecraft:terracotta"
                s.add(x, 0, z, block)


def add_tower(s, cx, cz, door_side):
    """Sandstone watchtower with a ladder inside and a wooden lookout on top."""
    L = Local(s, cx, cz, ROT_FOR_DOOR[door_side])
    h = 2
    top = 9
    for dx in range(-h, h + 1):
        for dz in range(-h, h + 1):
            L.add(dx, 0, dz, "minecraft:smooth_sandstone")
            if abs(dx) == h or abs(dz) == h:
                for y in range(1, top):
                    band = y in (4, 8)
                    corner = abs(dx) == h and abs(dz) == h
                    block = "minecraft:cut_sandstone" if band else ("minecraft:sandstone" if corner else "minecraft:smooth_sandstone")
                    L.add(dx, y, dz, block)
    # window slits on the sides, and one above the door; never behind the ladder (back wall)
    for wx, wz, y in ((h, 0, 3), (h, 0, 6), (-h, 0, 3), (-h, 0, 6), (0, -h, 6)):
        L.remove(wx, y, wz)
    L.add(0, 1, -h, "minecraft:spruce_door",
          {"facing": "south", "half": "lower", "hinge": "left", "open": "false", "powered": "false"})
    L.add(0, 2, -h, "minecraft:spruce_door",
          {"facing": "south", "half": "upper", "hinge": "left", "open": "false", "powered": "false"})

    d = h + 1
    for dx in range(-d, d + 1):
        for dz in range(-d, d + 1):
            L.add(dx, top, dz, "minecraft:spruce_planks")
            on_edge = abs(dx) == d or abs(dz) == d
            if on_edge and abs(dx) == d and abs(dz) == d:
                for y in range(top + 1, top + 4):
                    L.add(dx, y, dz, "minecraft:spruce_log", {"axis": "y"})
            elif on_edge:
                L.add(dx, top + 1, dz, "minecraft:spruce_fence")
    for y in range(1, top + 1):
        L.add(0, y, h - 1, "minecraft:ladder", {"facing": "north", "waterlogged": "false"})

    r = d + 1
    for dx in range(-r, r + 1):
        for dz in range(-r, r + 1):
            L.add(dx, top + 4, dz, "minecraft:spruce_slab", SLAB)


def add_lookout(s, cx, cz, front, rng):
    """Raised wooden platform on posts, with hay and barrels stored underneath."""
    L = Local(s, cx, cz, ROT_FOR_DOOR[front])
    h = 3
    deck = 4
    for px in (-h, h):
        for pz in (-h, h):
            for y in range(1, deck + 4):
                L.add(px, y, pz, "minecraft:spruce_log", {"axis": "y"})
    for y in range(1, deck):
        L.add(0, y, -h, "minecraft:spruce_log", {"axis": "y"})
    for dx in range(-h, h + 1):
        for dz in range(-h, h + 1):
            if abs(dx) == h and abs(dz) == h:
                continue
            L.add(dx, deck, dz, "minecraft:spruce_planks")
            if (abs(dx) == h or abs(dz) == h) and (dx, dz) != (0, -h):
                L.add(dx, deck + 1, dz, "minecraft:spruce_fence")
    for y in range(1, deck + 1):
        L.add(0, y, -h - 1, "minecraft:ladder", {"facing": "north", "waterlogged": "false"})
    # pergola roof: slats every other row, closed beams on the two outer edges
    for dx in range(-h - 1, h + 2):
        for dz in range(-h - 1, h + 2):
            if dz % 2 == 0 or abs(dx) == h + 1:
                L.add(dx, deck + 4, dz, "minecraft:spruce_slab", SLAB)

    for dx, dz, height in ((-2, -1, 2), (-2, 0, 1), (-1, 1, 2), (-2, 1, 1), (0, 2, 1), (1, 2, 1)):
        for y in range(1, height + 1):
            L.add(dx, y, dz, "minecraft:hay_block", {"axis": "y"})
    for dx, dz, height in ((2, 1, 2), (2, 2, 1), (1, -2, 1)):
        for y in range(1, height + 1):
            L.add(dx, y, dz, "minecraft:barrel", {"facing": "up", "open": "false"},
                  block_entity=loot(rng, "minecraft:barrel", BARREL) if y == 1 else None)
    L.add(2, 1, -1, "minecraft:decorated_pot", {"facing": "north"})


def add_market(s, cx, cz, front, rng):
    """Sandstone shop with a counter, cloth hangings, a water trough and a striped
    canopy on a pergola over the roof terrace."""
    L = Local(s, cx, cz, ROT_FOR_DOOR[front])
    hx, hz, wall_h = 3, 2, 4
    for dx in range(-hx, hx + 1):
        for dz in range(-hz, hz + 1):
            L.add(dx, 0, dz, "minecraft:smooth_sandstone")
            L.add(dx, wall_h + 1, dz, "minecraft:smooth_sandstone")
            if abs(dx) == hx or abs(dz) == hz:
                corner = abs(dx) == hx and abs(dz) == hz
                for y in range(1, wall_h + 1):
                    L.add(dx, y, dz, "minecraft:cut_sandstone" if corner else "minecraft:smooth_sandstone")
    # shop front: wide opening with a counter
    for dx in (-1, 0, 1):
        L.remove(dx, 2, -hz)
        L.add(dx, 1, -hz, "minecraft:spruce_slab", {"type": "top", "waterlogged": "false"})
    for dx in (-1, 0, 1):
        L.add(dx, 3, -hz, "minecraft:stripped_spruce_log", {"axis": "x"})
    # side door
    L.add(hx, 1, 0, "minecraft:spruce_door",
          {"facing": "west", "half": "lower", "hinge": "left", "open": "false", "powered": "false"})
    L.add(hx, 2, 0, "minecraft:spruce_door",
          {"facing": "west", "half": "upper", "hinge": "left", "open": "false", "powered": "false"})

    for dx, color in ((-2, "red"), (2, "yellow")):
        L.add(dx, 3, -hz - 1, f"minecraft:{color}_wall_banner", {"facing": "north"},
              block_entity={"id": "minecraft:banner", "Patterns": [
                  {"Pattern": "bs", "Color": 4 if color == "red" else 14},
                  {"Pattern": "ts", "Color": 4 if color == "red" else 14},
              ]})
    L.add(-2, 1, -hz - 1, "minecraft:water_cauldron", {"level": "3"})
    L.add(-3, 1, -hz - 1, "minecraft:water_cauldron", {"level": "3"})
    L.add(2, 1, -hz - 1, "minecraft:decorated_pot", {"facing": "north"})
    L.add(3, 1, -hz - 1, "minecraft:hay_block", {"axis": "y"})

    # inside: goods along the back wall; the ladder to the terrace leans on the back wall too
    L.add(-2, 1, 1, "minecraft:chest", dict(CHEST_PROPS, facing="north"),
          block_entity=chest(rng, MARKET_CHEST, "mapa"))
    L.add(-1, 1, 1, "minecraft:barrel", {"facing": "up", "open": "false"},
          block_entity=loot(rng, "minecraft:barrel", BARREL))
    L.add(0, 1, 1, "minecraft:barrel", {"facing": "up", "open": "false"},
          block_entity=loot(rng, "minecraft:barrel", BARREL))
    L.add(1, 1, 1, "minecraft:hay_block", {"axis": "y"})

    # roof terrace: railing, corner posts and the striped canopy
    t = wall_h + 2
    for dx in range(-hx, hx + 1):
        for dz in range(-hz, hz + 1):
            on_edge = abs(dx) == hx or abs(dz) == hz
            corner = abs(dx) == hx and abs(dz) == hz
            if corner:
                for y in range(t, t + 3):
                    L.add(dx, y, dz, "minecraft:spruce_fence")
            elif on_edge:
                L.add(dx, t, dz, "minecraft:spruce_fence")
            L.add(dx, t + 3, dz, "minecraft:red_wool" if (dx + hx) % 2 == 0 else "minecraft:yellow_wool")
    for dx, dz in ((-hx, -1), (-hx, 1), (hx, -1), (1, -hz), (-2, hz), (2, hz)):
        L.add(dx, t + 2, dz, "minecraft:jungle_leaves", LEAVES)
    for y in range(1, wall_h + 2):
        L.add(2, y, hz - 1, "minecraft:ladder", {"facing": "north", "waterlogged": "false"})


def add_stall(s, cx, cz, front, rng):
    """Small market stall: four posts, striped cloth on top, barrels as a counter."""
    L = Local(s, cx, cz, ROT_FOR_DOOR[front])
    for px in (-1, 1):
        for pz in (-1, 1):
            for y in (1, 2):
                L.add(px, y, pz, "minecraft:spruce_fence")
    for dx in range(-2, 3):
        for dz in range(-1, 2):
            L.add(dx, 3, dz, "minecraft:spruce_trapdoor", trapdoor_top())
            L.add(dx, 4, dz, "minecraft:red_carpet" if dx % 2 == 0 else "minecraft:yellow_carpet")
    for px in (-1, 1):
        for pz in (-1, 1):
            L.add(px, 3, pz, "minecraft:spruce_fence")  # post reaches the cloth
    L.add(-1, 1, 0, "minecraft:barrel", {"facing": "up", "open": "false"},
          block_entity=loot(rng, "minecraft:barrel", BARREL))
    L.add(0, 1, 0, "minecraft:spruce_slab", {"type": "top", "waterlogged": "false"})
    L.add(1, 1, 0, "minecraft:barrel", {"facing": "up", "open": "false"},
          block_entity=loot(rng, "minecraft:barrel", BARREL))
    L.add(0, 2, 0, "minecraft:decorated_pot", {"facing": "north"})


def add_pen(s, x0, z0, x1, z1, gate_z):
    """Animal pen: sandstone wall with an acacia fence on top all the way around (too high
    for animals to jump), gate on the west side."""
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if x not in (x0, x1) and z not in (z0, z1):
                continue
            if (x, z) == (x0, gate_z):
                s.add(x, 1, z, "minecraft:acacia_fence_gate",
                      {"facing": "east", "in_wall": "false", "open": "false", "powered": "false"})
                continue
            s.add(x, 1, z, "minecraft:smooth_sandstone")
            s.add(x, 2, z, "minecraft:acacia_fence")
    s.add(x1 - 1, 1, z1 - 1, "minecraft:hay_block", {"axis": "y"})
    s.add(x1 - 1, 1, z0 + 1, "minecraft:water_cauldron", {"level": "3"})


def add_palm(s, x, z, height, lean):
    """Jungle-log trunk (leaning a bit towards `lean`) with a drooping leaf crown."""
    lx, lz = lean
    tx, tz = x, z
    for y in range(1, height + 1):
        if y == height - 1:
            tx, tz = x + lx, z + lz
        s.add(tx, y, tz, "minecraft:jungle_log", {"axis": "y"})
    top = height + 1
    s.add(tx, top, tz, "minecraft:jungle_leaves", LEAVES)
    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        s.add(tx + dx, top, tz + dz, "minecraft:jungle_leaves", LEAVES)
        s.add(tx + 2 * dx, top, tz + 2 * dz, "minecraft:jungle_leaves", LEAVES)
        s.add(tx + 3 * dx, top - 1, tz + 3 * dz, "minecraft:jungle_leaves", LEAVES)
    for dx, dz in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
        s.add(tx + dx, top, tz + dz, "minecraft:jungle_leaves", LEAVES)
        s.add(tx + 2 * dx, top - 1, tz + 2 * dz, "minecraft:jungle_leaves", LEAVES)


def add_oasis(s, cx, cz, rx, rz, rng):
    water = set()
    for x in range(cx - rx - 1, cx + rx + 2):
        for z in range(cz - rz - 1, cz + rz + 2):
            wobble = 0.15 * math.sin(3 * x + z)
            if ((x - cx) / rx) ** 2 + ((z - cz) / rz) ** 2 <= 1 + wobble:
                s.add(x, 0, z, "minecraft:water", {"level": "0"})
                water.add((x, z))
    shore = set()
    for x, z in water:
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if (x + dx, z + dz) not in water:
                shore.add((x + dx, z + dz))
    for x, z in sorted(shore):
        s.add(x, 0, z, "minecraft:sand")
        if rng.random() < 0.3:
            for y in range(1, rng.randint(2, 4)):
                s.add(x, y, z, "minecraft:sugar_cane", {"age": "0"})


def add_cactus(s, x, z, height):
    for y in range(1, height + 1):
        s.add(x, y, z, "minecraft:cactus", {"age": "0"})


def cactus_spot_free(s, x, z):
    """Cactus breaks next to solid blocks: keep its sides (and itself) free."""
    for dx, dz in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
        for y in (1, 2, 3):
            if s.has_block(x + dx, y, z + dz):
                return False
    return True


def fill_sand(s, rng, radius):
    """Sand floor for the whole village, with a ragged edge, then dead bushes and cacti on it."""
    sand_cells = []
    for x in range(-radius - 3, radius + 4):
        for z in range(-radius - 3, radius + 4):
            angle = math.atan2(z, x)
            edge = radius + 1.5 * math.sin(3 * angle) + 1.0 * math.cos(5 * angle + 1)
            if math.hypot(x, z) > edge:
                continue
            if not s.has_block(x, 0, z):
                s.add(x, 0, z, "minecraft:sand")
                sand_cells.append((x, z))
    rng.shuffle(sand_cells)
    bushes = 0
    cacti = 0
    for x, z in sand_cells:
        if s.has_block(x, 1, z):
            continue
        if bushes < 40 and rng.random() < 0.12:
            s.add(x, 1, z, "minecraft:dead_bush")
            bushes += 1
        elif cacti < 11 and math.hypot(x, z) > 10 and rng.random() < 0.05 and cactus_spot_free(s, x, z):
            add_cactus(s, x, z, rng.randint(2, 3))
            cacti += 1


def villager(level=1):
    return {"VillagerData": {"type": "minecraft:desert", "profession": "minecraft:none", "level": level}}


def build():
    rng = random.Random(SEED)
    s = StructureBuilder()

    add_plaza(s)

    # casa grande da frente (com toldo e quintal), casa da direita, casa pequena do oásis
    add_desert_house(s, -7, 16, "north", 4, 3, rng, chimney=(-1, 1), named_relic="amuleto")
    add_awning_yard(s, -2, 4, 13, 19, gate_x=1, rng=rng)
    add_desert_house(s, 16, -6, "west", 3, 3, rng, chimney=(1, 1),
                     vines=((-1, -4, "south"), (3, -4, "south")), named_relic="chave")
    add_desert_house(s, -16, 1, "east", 3, 2, rng, chimney=(1, 0))

    add_lookout(s, -14, -10, "east", rng)
    add_tower(s, -11, -22, "south")
    add_tower(s, 7, -26, "south")
    add_market(s, 0, -16, "south", rng)
    add_stall(s, 8, -14, "south", rng)
    add_pen(s, 11, 5, 17, 11, gate_z=8)

    add_paths(s, rng, [
        # 4 avenidas de 5 blocos saindo da praça
        (-2, 6, 2, 12), (6, -2, 12, 2), (-13, -2, -6, 2), (-2, -12, 2, -6),
        # ligações até as portas
        (-8, 11, -3, 12),                                      # casa grande
        (10, -7, 12, -3),                                      # casa da direita
        (9, 3, 10, 8),                                         # portão do curral
        (-9, -11, -3, -9),                                     # escada da plataforma
        (-9, -19, -7, -12), (-11, -19, -10, -18),              # torre do fundo
        (3, -12, 8, -11), (6, -23, 8, -12),                    # barraca e torre da direita
    ])

    add_oasis(s, -24, 10, 4, 3, rng)
    for x, z, height, lean in ((-29, 6, 6, (1, 0)), (-27, 14, 7, (0, -1)), (-19, 10, 5, (0, 1)), (-22, -3, 6, (-1, 0))):
        add_palm(s, x, z, height, lean)

    s.add(21, 1, 14, "minecraft:hay_block", {"axis": "y"})
    s.add(22, 1, 14, "minecraft:flowering_azalea_leaves", LEAVES)
    add_cactus(s, 22, 4, 3)
    add_cactus(s, -5, 23, 2)

    print('spear racks:', add_spear_racks(s, [(-8, 4, 'east'), (8, -5, 'west'), (-4, -9, 'south')]))
    fill_sand(s, rng, radius=30)
    connect_fences(s)

    s.add_entity(14, 1, 9, "minecraft:llama", {
        "Variant": 0, "Tame": byte(1), "DecorItem": {"id": "minecraft:red_carpet", "Count": byte(1)},
    })
    s.add_entity(13, 1, 7, "minecraft:chicken")
    s.add_entity(15, 1, 10, "minecraft:chicken")
    s.add_entity(2, 1, 2, "minecraft:villager", villager(level=5))
    s.add_entity(0, 1, -10, "minecraft:villager", villager())
    s.add_entity(-9, 1, 3, "minecraft:villager", villager())

    os.makedirs(os.path.dirname(OUTPUT), exist_ok=True)
    os.makedirs(os.path.dirname(PREVIEW), exist_ok=True)
    print("livro do mito no baú em", put_myth_book(s, "desert_village"))
    size = s.write(OUTPUT)
    write_preview(s, PREVIEW, "Vila do deserto", ground="#dbd3a0", tints={
        "grass_block": "#a9a74e", "grass": "#a9a74e", "jungle_leaves": "#8f9a35",
    })
    print(f"wrote {OUTPUT}")
    print(f"wrote {PREVIEW}")
    print(f"size={size[:3]} blocks={size[3]} palette={size[4]} entities={size[5]}")


if __name__ == "__main__":
    build()
