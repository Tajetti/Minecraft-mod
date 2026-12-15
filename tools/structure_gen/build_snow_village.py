"""Generates data/primordial/structures/snow_village.nbt (+ an HTML preview).

Vila da neve (estilo viking), a partir da imagem de referência:
  - casa comprida de troncos de pinheiro com telhado de duas águas em degraus,
    "chifres" cruzados nas pontas e chaminé de pedra; casa redonda com telhado
    cônico em degraus e vigas cruzadas; galpão de palha.
  - praça com fogueira num aro de pedra, bancos de tronco, totens, lanternas em
    postes e varais de secar peixe e pele.
  - deck de madeira elevado com tapetes de pele que vira um píer num lago meio
    congelado, com 2 barcos.
  - paliçada de troncos pontudos no fundo com 2 torres de vigia, curral com
    abrigo (ovelhas e cabra), cercadinho de raposas da neve, barraca de
    mercado, cantinho do ferreiro e pinheiros nevados.
  - neve em cima de telhados, bancos, deck e árvores.

Convenção de altura igual às outras vilas: y=0 é a camada do chão. No jogo:
    /place template primordial:snow_village ~ ~-1 ~

Run: python3 build_snow_village.py
"""
import math
import os
import random

from myth import put_myth_book
from preview import write_preview
from structure_builder import StructureBuilder, byte
from village_common import add_spear_racks, CAMPFIRE, ROT_FOR_DOOR, SLAB, Local, connect_fences, container_loot, stairs

HERE = os.path.dirname(__file__)
OUTPUT = os.path.join(HERE, "..", "..", "src", "main", "resources", "data", "primordial",
                      "structures", "snow_village.nbt")
PREVIEW = os.path.join(HERE, "previews", "snow_village.html")

SEED = 23

# for check_village.py: the pier posts stand in the lake on purpose
CHECK_ALLOWED_OVERLAPS = {("add_pier", "add_lake")}

LOOT = {
    "natureza": [
        ("minecraft:spruce_log", (2, 6), None), ("minecraft:snowball", (4, 12), None),
        ("minecraft:ice", (1, 3), None), ("minecraft:spruce_sapling", (1, 3), None),
        ("minecraft:fern", (1, 4), None), ("minecraft:sweet_berries", (3, 8), None),
    ],
    "comida": [
        ("minecraft:cod", (1, 4), None), ("minecraft:salmon", (1, 4), None),
        ("minecraft:cooked_cod", (1, 3), None), ("minecraft:cooked_salmon", (1, 3), None),
        ("minecraft:cooked_mutton", (1, 3), None), ("minecraft:bread", (2, 5), None),
        ("minecraft:beetroot_soup", (1, 1), None), ("minecraft:rabbit_stew", (1, 1), None),
    ],
    "peles": [
        ("minecraft:leather", (1, 4), None), ("minecraft:rabbit_hide", (1, 4), None),
        ("minecraft:white_wool", (1, 4), None), ("minecraft:bone", (1, 4), None),
        ("minecraft:feather", (2, 6), None), ("minecraft:string", (2, 6), None),
    ],
    "ritual": [
        ("minecraft:white_banner", (1, 1), None), ("minecraft:light_blue_banner", (1, 1), None),
        ("minecraft:candle", (1, 3), None), ("minecraft:lantern", (1, 2), None),
        ("minecraft:soul_lantern", (1, 1), None),
        ("minecraft:goat_horn", (1, 1), {"instrument": "minecraft:ponder_goat_horn"}),
    ],
    "decoracao": [
        ("minecraft:torch", (2, 8), None), ("minecraft:campfire", (1, 1), None),
        ("minecraft:item_frame", (1, 2), None), ("minecraft:flower_pot", (1, 2), None),
        ("minecraft:flint", (1, 4), None), ("minecraft:flint_and_steel", (1, 1), None),
    ],
    "viagem": [
        ("minecraft:fishing_rod", (1, 1), None), ("minecraft:spruce_boat", (1, 1), None),
        ("minecraft:lead", (1, 2), None), ("minecraft:compass", (1, 1), None),
        ("minecraft:map", (1, 2), None), ("minecraft:leather_boots", (1, 1), None),
        ("minecraft:bow", (1, 1), None), ("minecraft:arrow", (4, 12), None),
    ],
    "reliquia": [
        ("minecraft:music_disc_strad", (1, 1), None), ("minecraft:howl_pottery_sherd", (1, 1), None),
        ("minecraft:shelter_pottery_sherd", (1, 1), None), ("minecraft:danger_pottery_sherd", (1, 1), None),
        ("minecraft:emerald", (1, 3), None), ("minecraft:iron_nugget", (2, 7), None),
        ("minecraft:gold_nugget", (2, 7), None),
    ],
}

NAMED_RELICS = {
    "amuleto": ("minecraft:iron_nugget", "Amuleto do Inverno"),
    "mapa": ("minecraft:map", "Mapa do Lago Gelado"),
    "chave": ("minecraft:tripwire_hook", "Chave da Paliçada"),
}

HOUSE_CHEST = [("natureza", 1), ("comida", 2), ("peles", 1), ("ritual", 1), ("decoracao", 1),
               ("viagem", 1), ("reliquia", 1)]
MARKET_CHEST = [("comida", 2), ("peles", 2), ("viagem", 2), ("reliquia", 1)]
BARREL = [("comida", 2), ("natureza", 1)]

SPRUCE_LEAVES = {"distance": "1", "persistent": "true", "waterlogged": "false"}
CHEST_PROPS = {"type": "single", "waterlogged": "false"}
LANTERN_UP = {"hanging": "false", "waterlogged": "false"}
LANTERN_HANG = {"hanging": "true", "waterlogged": "false"}


def loot(rng, block_entity_id, recipe, named_relic=None):
    return container_loot(rng, block_entity_id, recipe, LOOT, NAMED_RELICS, named_relic)


def barrel(rng):
    return loot(rng, "minecraft:barrel", BARREL)


def door(L, x, z, facing="south"):
    for y, half in ((1, "lower"), (2, "upper")):
        L.add(x, y, z, "minecraft:spruce_door",
              {"facing": facing, "half": half, "hinge": "left", "open": "false", "powered": "false"})


def add_longhouse(s, cx, cz, door_side, rng):
    """Viking longhouse: door on the gable end (local -z), log walls, stepped log roof
    with crossed 'horns' at both gable tips and a stone chimney on one side."""
    L = Local(s, cx, cz, ROT_FOR_DOOR[door_side])
    hx, hz, wall_h = 3, 6, 4

    for dx in range(-hx, hx + 1):
        for dz in range(-hz, hz + 1):
            edge = abs(dx) == hx or abs(dz) == hz
            L.add(dx, 0, dz, "minecraft:cobblestone" if edge else "minecraft:spruce_planks")
            if not edge:
                continue
            for y in range(1, wall_h + 1):
                if abs(dx) == hx and abs(dz) == hz:
                    L.add(dx, y, dz, "minecraft:spruce_log", {"axis": "y"})
                elif y == wall_h:
                    L.add(dx, y, dz, "minecraft:stripped_spruce_log", {"axis": "z" if abs(dx) == hx else "x"})
                else:
                    L.add(dx, y, dz, "minecraft:spruce_planks")

    door(L, 0, -hz)
    for side in (-1, 1):
        for y in (1, 2):
            L.add(side, y, -hz, "minecraft:stripped_spruce_log", {"axis": "y"})
        L.add(2 * side, 3, -hz - 1, "minecraft:spruce_fence")
        L.add(2 * side, 2, -hz - 1, "minecraft:lantern", LANTERN_HANG)
    for wx, wz in ((-hx, -3), (-hx, 3), (hx, -3), (hx, 3)):
        L.remove(wx, 2, wz)

    # stepped roof of horizontal logs, double thick so there is no gap at the steps
    roof_y = wall_h + 1
    steps = hx + 1
    for k in range(steps + 1):
        xx = steps - k
        y = roof_y + k
        for dz in range(-hz - 1, hz + 2):
            for sx in ((xx, -xx) if xx else (0,)):
                L.add(sx, y, dz, "minecraft:stripped_spruce_log", {"axis": "z"})
                if k > 0:
                    L.add(sx, y - 1, dz, "minecraft:stripped_spruce_log", {"axis": "z"})
        for gz in (-hz, hz):  # gable walls
            for gx in range(-xx + 1, xx):
                L.add(gx, y, gz, "minecraft:spruce_planks")
    ridge_y = roof_y + steps
    for gz in (-hz - 1, hz + 1):  # crossed horns at both tips
        L.add(-1, ridge_y + 1, gz, "minecraft:stripped_spruce_log", {"axis": "y"})
        L.add(1, ridge_y + 1, gz, "minecraft:stripped_spruce_log", {"axis": "y"})
        L.add(-2, ridge_y + 2, gz, "minecraft:stripped_spruce_log", {"axis": "y"})
        L.add(2, ridge_y + 2, gz, "minecraft:stripped_spruce_log", {"axis": "y"})

    # chimney against the side wall, through the eave, smoking above the roof
    for y in range(1, ridge_y + 1):
        L.add(-hx - 1, y, 1, "minecraft:mossy_cobblestone" if y % 3 == 0 else "minecraft:cobblestone")
    L.add(-hx - 1, ridge_y + 1, 1, "minecraft:campfire", CAMPFIRE)

    # inside: long hearth, beds at the back, benches along the walls
    L.add(0, 1, 0, "minecraft:campfire", CAMPFIRE)
    for bx in (-2, 2):
        L.add(bx, 1, hz - 1, "minecraft:brown_bed", {"facing": "south", "part": "head", "occupied": "false"})
        L.add(bx, 1, hz - 2, "minecraft:brown_bed", {"facing": "south", "part": "foot", "occupied": "false"})
    L.add(0, 1, hz - 1, "minecraft:chest", dict(CHEST_PROPS, facing="north"),
          block_entity=loot(rng, "minecraft:chest", HOUSE_CHEST, "amuleto"))
    L.add(-2, 1, -hz + 1, "minecraft:barrel", {"facing": "up", "open": "false"}, block_entity=barrel(rng))
    L.add(2, 1, -hz + 1, "minecraft:barrel", {"facing": "up", "open": "false"}, block_entity=barrel(rng))
    for dz in (-2, -1, 1, 2):
        L.add(-2, 1, dz, "minecraft:spruce_stairs", stairs("west"))
        L.add(2, 1, dz, "minecraft:spruce_stairs", stairs("east"))
    for dz in (-3, 3):
        L.add(0, 1, dz, "primordial:fur_rug")
    for dz in (-3, 3):
        L.add(0, ridge_y - 1, dz, "minecraft:lantern", LANTERN_HANG)


def add_roundhouse(s, cx, cz, door_side, rng):
    """Round log hut with a stepped conical roof, crossed poles on top and a chimney."""
    L = Local(s, cx, cz, ROT_FOR_DOOR[door_side])
    r, wall_h = 4, 3
    for dx in range(-r, r + 1):
        for dz in range(-r, r + 1):
            d = round(math.hypot(dx, dz))
            if d < r:
                L.add(dx, 0, dz, "minecraft:spruce_planks")
            elif d == r:
                L.add(dx, 0, dz, "minecraft:cobblestone")
                for y in range(1, wall_h + 1):
                    L.add(dx, y, dz, "minecraft:spruce_log", {"axis": "y"})
    door(L, 0, -r)
    for side in (-1, 1):
        L.add(2 * side, 3, -r - 1, "minecraft:spruce_fence")
        L.add(2 * side, 2, -r - 1, "minecraft:lantern", LANTERN_HANG)
    L.remove(r, 2, 0)
    L.remove(-r, 2, 0)

    roof_y = wall_h + 1
    radii = [r + 1, r, r - 1, r - 2, r - 3]
    for i, rr in enumerate(radii):
        y = roof_y + i
        for dx in range(-rr, rr + 1):
            for dz in range(-rr, rr + 1):
                d = math.hypot(dx, dz)
                if d <= rr + 0.5 and (d > rr - 1.5 or rr <= 1):
                    L.add(dx, y, dz, "minecraft:spruce_planks")
    top = roof_y + len(radii)
    for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        L.add(a, top, b, "minecraft:stripped_spruce_log", {"axis": "y"})
        L.add(2 * a, top + 1, 2 * b, "minecraft:stripped_spruce_log", {"axis": "y"})

    for y in range(1, top):
        L.add(3, y, 3, "minecraft:cobblestone")
    L.add(3, top, 3, "minecraft:campfire", CAMPFIRE)

    L.add(-2, 1, 2, "minecraft:red_bed", {"facing": "south", "part": "head", "occupied": "false"})
    L.add(-2, 1, 1, "minecraft:red_bed", {"facing": "south", "part": "foot", "occupied": "false"})
    L.add(2, 1, 1, "minecraft:chest", dict(CHEST_PROPS, facing="west"),
          block_entity=loot(rng, "minecraft:chest", HOUSE_CHEST, "chave"))
    L.add(0, 1, 3, "minecraft:barrel", {"facing": "up", "open": "false"}, block_entity=barrel(rng))
    L.add(0, 1, 0, "primordial:fur_rug")
    L.add(1, 1, 0, "primordial:fur_rug")
    L.add(0, top - 2, 0, "minecraft:lantern", LANTERN_HANG)


def add_thatch_roof(s, x0, z0, x1, z1, y, tiers=2):
    """Flat hay roof stepping inwards, one tier per level."""
    for t in range(tiers):
        for x in range(x0 + t, x1 - t + 1):
            for z in range(z0 + t, z1 - t + 1):
                s.add(x, y + t, z, "primordial:thatch")


def add_posts(s, cells, height, block="minecraft:spruce_log"):
    for x, z in cells:
        for y in range(1, height + 1):
            s.add(x, y, z, block, {"axis": "y"} if block.endswith("_log") else None)


def add_shed(s, cx, cz, rng):
    """Open workshop shed with a hay roof."""
    add_posts(s, [(cx + dx, cz + dz) for dx in (-2, 2) for dz in (-1, 1)], 2)
    add_thatch_roof(s, cx - 3, cz - 2, cx + 3, cz + 2, 3)
    s.add(cx - 1, 1, cz, "minecraft:crafting_table")
    s.add(cx, 1, cz, "minecraft:smithing_table")
    s.add(cx + 1, 1, cz, "minecraft:barrel", {"facing": "up", "open": "false"}, block_entity=barrel(rng))
    s.add(cx + 1, 2, cz, "minecraft:barrel", {"facing": "up", "open": "false"})


def add_market(s, cx, cz, rng):
    """Open market shelter on posts with a stepped hay roof, goods underneath."""
    add_posts(s, [(cx + dx, cz + dz) for dx in (-3, 3) for dz in (-2, 2)], 2)
    add_thatch_roof(s, cx - 4, cz - 3, cx + 4, cz + 3, 3, tiers=3)
    s.add(cx - 2, 1, cz - 1, "minecraft:chest", dict(CHEST_PROPS, facing="south"),
          block_entity=loot(rng, "minecraft:chest", MARKET_CHEST, "mapa"))
    s.add(cx - 1, 1, cz - 1, "minecraft:barrel", {"facing": "up", "open": "false"}, block_entity=barrel(rng))
    s.add(cx, 1, cz - 1, "minecraft:barrel", {"facing": "up", "open": "false"}, block_entity=barrel(rng))
    s.add(cx + 1, 1, cz - 1, "minecraft:smoker", {"facing": "south", "lit": "false"})
    s.add(cx + 2, 1, cz - 1, "minecraft:hay_block", {"axis": "y"})
    s.add(cx + 2, 2, cz - 1, "minecraft:hay_block", {"axis": "y"})
    s.add(cx - 2, 1, cz + 1, "primordial:fur_rug")
    s.add(cx - 1, 1, cz + 1, "primordial:fur_rug")
    add_sled(s, cx + 1, cz + 1, rng)


def add_sled(s, x, z, rng, y=1):
    s.add(x, y, z, "minecraft:spruce_trapdoor", {"facing": "east", "half": "bottom", "open": "false",
                                                   "powered": "false", "waterlogged": "false"})
    s.add(x + 1, y, z, "minecraft:barrel", {"facing": "up", "open": "false"}, block_entity=barrel(rng))


def add_watchtower(s, cx, cz, ladder_side):
    """Square log tower, outside ladder, fenced lookout and a stepped roof with a lantern."""
    L = Local(s, cx, cz, ROT_FOR_DOOR[ladder_side])
    h, top = 1, 8
    for dx in range(-h, h + 1):
        for dz in range(-h, h + 1):
            L.add(dx, 0, dz, "minecraft:cobblestone")
            for y in range(1, top):
                if abs(dx) == h and abs(dz) == h:
                    L.add(dx, y, dz, "minecraft:spruce_log", {"axis": "y"})
                elif abs(dx) == h or abs(dz) == h:
                    L.add(dx, y, dz, "minecraft:spruce_planks")
    d = h + 1
    for dx in range(-d, d + 1):
        for dz in range(-d, d + 1):
            L.add(dx, top, dz, "minecraft:spruce_planks")
            corner = abs(dx) == d and abs(dz) == d
            if corner:
                for y in range(top + 1, top + 3):
                    L.add(dx, y, dz, "minecraft:spruce_log", {"axis": "y"})
            elif abs(dx) == d or abs(dz) == d:
                if (dx, dz) != (0, -d):
                    L.add(dx, top + 1, dz, "minecraft:spruce_fence")
    for dx, dz in ((-d, -d), (d, -d), (-d, d), (d, d)):
        L.add(dx, top - 1, dz, "minecraft:lantern", LANTERN_HANG)
    # the ladder's last rung takes the place of a floor plank, so you step right onto the lookout
    for y in range(1, top + 1):
        L.add(0, y, -h - 1, "minecraft:ladder", {"facing": "north", "waterlogged": "false"})
    # stepped roof: a full ceiling resting on the corner posts, a ring, then a cap
    for i, rr in enumerate((d + 1, d, d - 1)):
        for dx in range(-rr, rr + 1):
            for dz in range(-rr, rr + 1):
                if i != 1 or abs(dx) == rr or abs(dz) == rr:
                    L.add(dx, top + 3 + i, dz, "minecraft:spruce_planks")
    L.add(0, top + 6, 0, "minecraft:lantern", LANTERN_UP)


def add_palisade(s, cx, cz, radius, skip, gate_deg, rng):
    """A full ring of sharpened logs (3-4 logs tall with a fence spike on top) around the
    village. It leaves open any cell in `skip` (the lake, the towers) and goes around
    anything already built, so it never cuts through a building. A 3-wide gate with fence
    gates sits at `gate_deg`, flanked by taller posts with lanterns."""
    ring = []
    for step in range(360 * 4):
        deg = step / 4
        a = math.radians(deg)
        cell = (round(cx + radius * math.cos(a)), round(cz + radius * math.sin(a)))
        if not ring or ring[-1][0] != cell:
            ring.append((cell, deg))
    seen = set()
    cells = []
    for cell, deg in ring:
        if cell in seen:
            continue
        seen.add(cell)
        if cell in skip or any(s.has_block(cell[0], y, cell[1]) for y in range(1, 6)):
            continue
        cells.append((cell, deg))

    # The gate is a straight row of 3 fence gates (the ring itself zigzags), with nothing
    # in front of or behind them, a tall post with a lantern on each side and a log lintel
    # on top.
    (gx, gz), gate_at = min(cells, key=lambda cd: abs(cd[1] - gate_deg))
    along_x = abs(math.sin(math.radians(gate_at))) > 0.7
    ax, az = (1, 0) if along_x else (0, 1)
    gate = [(gx + ax * i, gz + az * i) for i in (-1, 0, 1)]
    flanks = [(gx + ax * i, gz + az * i) for i in (-2, 2)]
    clear = {(x + az * j, z + ax * j) for x, z in gate for j in (-1, 0, 1)}

    for (x, z), _ in cells:
        if (x, z) in clear or (x, z) in flanks:
            continue
        height = rng.choice((3, 3, 4))
        for y in range(1, height + 1):
            s.add(x, y, z, "minecraft:stripped_spruce_log" if y == height else "minecraft:spruce_log", {"axis": "y"})
        s.add(x, height + 1, z, "minecraft:spruce_fence")

    for x, z in gate:
        s.add(x, 1, z, "minecraft:spruce_fence_gate",
              {"facing": "south" if along_x else "east", "in_wall": "false", "open": "false", "powered": "false"})
        s.add(x, 4, z, "minecraft:stripped_spruce_log", {"axis": "x" if along_x else "z"})
    for x, z in flanks:
        for y in range(1, 6):
            s.add(x, y, z, "minecraft:stripped_spruce_log" if y == 5 else "minecraft:spruce_log", {"axis": "y"})
        s.add(x, 6, z, "minecraft:lantern", LANTERN_UP)
    return [c for c, _ in cells if c not in clear] + flanks


def add_fire_pit(s):
    for dx in range(-2, 3):
        for dz in range(-2, 3):
            ring = abs(dx) == 2 or abs(dz) == 2
            if ring and not (abs(dx) == 2 and abs(dz) == 2):
                s.add(dx, 1, dz, "minecraft:stone_bricks" if (dx + dz) % 2 else "minecraft:cobblestone")
            elif ring:
                s.add(dx, 1, dz, "minecraft:cobblestone_slab", SLAB)
            s.add(dx, 0, dz, "minecraft:gravel" if not ring else "minecraft:cobblestone")
    s.add(0, 1, 0, "minecraft:campfire", CAMPFIRE)
    for i in (-1, 0, 1):
        s.add(i, 1, -4, "minecraft:spruce_log", {"axis": "x"})
        s.add(i, 1, 4, "minecraft:spruce_log", {"axis": "x"})
        s.add(-4, 1, i, "minecraft:spruce_log", {"axis": "z"})
        s.add(4, 1, i, "minecraft:spruce_log", {"axis": "z"})


def add_totem(s, x, z):
    for y in (1, 2, 3):
        s.add(x, y, z, "primordial:totem_pole", {"axis": "y"})
    s.add(x, 4, z, "primordial:totem_moon", {"facing": facing_towards(x, z)})  # Mahra
    s.add(x, 5, z, "minecraft:skeleton_skull", {"rotation": "0"})


def facing_towards(x, z, tx=0, tz=0):
    dx, dz = tx - x, tz - z
    if abs(dx) >= abs(dz):
        return "east" if dx > 0 else "west"
    return "south" if dz > 0 else "north"


def add_lantern_post(s, x, z):
    s.add(x, 1, z, "minecraft:spruce_fence")
    s.add(x, 2, z, "minecraft:spruce_fence")
    s.add(x, 3, z, "minecraft:lantern", LANTERN_UP)


def add_drying_rack(s, x, z, along_x=True):
    """Three drying racks in a row with hides stretched on them."""
    cells = [(x - 1, z), (x, z), (x + 1, z)] if along_x else [(x, z - 1), (x, z), (x, z + 1)]
    for cx, cz in cells:
        s.add(cx, 1, cz, "primordial:drying_rack", {"facing": "south" if along_x else "east"})


def add_deck(s, x0, z0, x1, z1, rng):
    """Raised plank boardwalk with log posts, steps and fur rugs."""
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            s.add(x, 1, z, "minecraft:spruce_planks")
    for x in range(x0, x1 + 1, 4):
        for z in (z0, z1):
            s.add(x, 1, z, "minecraft:spruce_log", {"axis": "y"})
            s.add(x, 2, z, "minecraft:spruce_log", {"axis": "y"})
    for z in (z0, z1):
        s.add(x1, 1, z, "minecraft:spruce_log", {"axis": "y"})
        s.add(x1, 2, z, "minecraft:spruce_log", {"axis": "y"})
    for z in range(z0 + 2, z0 + 5):
        s.add(x0 - 1, 1, z, "minecraft:spruce_stairs", stairs("east"))
    for x in range(x0 + 2, x0 + 5):
        s.add(x, 1, z0 - 1, "minecraft:spruce_stairs", stairs("south"))
    for x in range(x0 + 5, x1 - 1):
        if x % 4:
            s.add(x, 2, z1, "minecraft:spruce_fence")
    # fur rug (brown with a white border) and a patterned rug (red/brown/white)
    for dx in range(4):
        for dz in range(3):
            border = dx in (0, 3) or dz in (0, 2)
            s.add(x0 + 2 + dx, 2, z0 + 2 + dz, "primordial:fur_rug")
    for dx in range(4):
        for dz in range(3):
            color = ["red", "brown", "white"][(dx + dz) % 3]
            s.add(x0 + 7 + dx, 2, z0 + 2 + dz, f"minecraft:{color}_carpet")


def add_lake(s, cx, cz, rx, rz, rng):
    water = set()
    for x in range(cx - rx - 1, cx + rx + 2):
        for z in range(cz - rz - 1, cz + rz + 2):
            d = ((x - cx) / rx) ** 2 + ((z - cz) / rz) ** 2
            if d <= 1 + 0.12 * math.sin(2 * x + z):
                frozen = d > 0.55 and rng.random() < 0.55
                s.add(x, 0, z, "minecraft:ice" if frozen else "minecraft:water", None if frozen else {"level": "0"})
                water.add((x, z))
    return water


def add_pier(s, x0, x1, z0, z1):
    """Plank pier over the lake with log posts, and a chest of fishing gear at its end."""
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            s.add(x, 1, z, "minecraft:spruce_planks")
    for x in range(x0 + 2, x1 + 1, 3):
        for z in (z0 - 1, z1 + 1):
            for y in (0, 1, 2):
                s.add(x, y, z, "minecraft:spruce_log", {"axis": "y"})
    s.add(x1, 2, z0, "minecraft:chest", dict(CHEST_PROPS, facing="west"), block_entity={
        "id": "minecraft:chest", "Items": [
            {"Slot": byte(0), "id": "minecraft:fishing_rod", "Count": byte(1)},
            {"Slot": byte(1), "id": "minecraft:fishing_rod", "Count": byte(1)},
            {"Slot": byte(2), "id": "minecraft:fishing_rod", "Count": byte(1)},
        ]})


def add_animal_pen(s, x0, z0, x1, z1, gate, shelter=None):
    gx, gz = gate
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if x not in (x0, x1) and z not in (z0, z1):
                continue
            if (x, z) == (gx, gz):
                facing = "east" if x in (x0, x1) else "north"
                s.add(x, 1, z, "minecraft:spruce_fence_gate",
                      {"facing": facing, "in_wall": "false", "open": "false", "powered": "false"})
            else:
                s.add(x, 1, z, "minecraft:spruce_fence")
    if shelter:
        sx0, sz0, sx1, sz1 = shelter
        add_posts(s, [(sx0, sz1), (sx1, sz1)], 2)
        add_thatch_roof(s, sx0, sz0, sx1, sz1, 3, tiers=1)
        s.add(sx0 + 1, 1, sz0 + 1, "minecraft:hay_block", {"axis": "y"})


def add_smithy_corner(s, x, z):
    s.add(x, 1, z, "minecraft:spruce_log", {"axis": "y"})
    s.add(x, 2, z, "minecraft:spruce_log", {"axis": "y"})
    s.add(x, 3, z, "minecraft:soul_lantern", LANTERN_UP)
    s.add(x - 2, 1, z, "minecraft:grindstone", {"face": "floor", "facing": "north"})
    s.add(x + 2, 1, z, "minecraft:anvil", {"facing": "north"})


def add_spruce(s, x, z, height):
    for y in range(1, height + 1):
        s.add(x, y, z, "minecraft:spruce_log", {"axis": "y"})
    layers = [(3, 2), (4, 1), (5, 2), (6, 1), (7, 1)]
    for y, r in layers:
        if y > height:
            continue
        for dx in range(-r, r + 1):
            for dz in range(-r, r + 1):
                if (dx or dz) and abs(dx) + abs(dz) <= r + (1 if r > 1 else 0):
                    s.add(x + dx, y, z + dz, "minecraft:spruce_leaves", SPRUCE_LEAVES)
    s.add(x, height + 1, z, "minecraft:spruce_leaves", SPRUCE_LEAVES)
    s.add(x, height + 2, z, "minecraft:spruce_leaves", SPRUCE_LEAVES)


def add_paths(s, rng, rects):
    """Trampled snow paths: dirt, podzol and gravel, with some snow left."""
    for x0, z0, x1, z1 in rects:
        for x in range(min(x0, x1), max(x0, x1) + 1):
            for z in range(min(z0, z1), max(z0, z1) + 1):
                if s.has_block(x, 0, z):
                    continue
                r = rng.random()
                if r < 0.3:
                    block = "minecraft:coarse_dirt"
                elif r < 0.5:
                    block = "minecraft:podzol"
                elif r < 0.65:
                    block = "minecraft:gravel"
                elif r < 0.8:
                    block = "minecraft:dirt_path"
                else:
                    continue
                s.add(x, 0, z, block, {"snowy": "false"} if block == "minecraft:podzol" else None)


def fill_snow(s, cx, cz, radius):
    """Snow ground for the whole village, ragged edge."""
    for x in range(cx - radius - 3, cx + radius + 4):
        for z in range(cz - radius - 3, cz + radius + 4):
            angle = math.atan2(z - cz, x - cx)
            edge = radius + 1.5 * math.sin(3 * angle) + 1.0 * math.cos(5 * angle + 1)
            if math.hypot(x - cx, z - cz) <= edge and not s.has_block(x, 0, z):
                s.add(x, 0, z, "minecraft:snow_block")


SNOW_HOLDS = ("planks", "_log", "cobblestone", "stone_bricks", "hay_block", "thatch", "leaves", "barrel", "totem_")


def cover_with_snow(s, rng, deck_cells):
    """A thin snow layer on top of every roof, bench, totem, tree... (anything with a full
    top face that is the highest block of its column), and patches of it on the deck."""
    tops = {}
    for x, y, z in s.positions():
        if y > tops.get((x, z), -1):
            tops[(x, z)] = y
    for (x, z), y in tops.items():
        if y == 0:
            continue
        name, props = s.get_block(x, y, z)
        n = name.split(":")[1]
        full_top = any(h in n for h in SNOW_HOLDS) or (n.endswith("_slab") and props.get("type") == "top")
        if not full_top:
            continue
        if (x, z) in deck_cells and y == 1 and rng.random() > 0.35:
            continue
        s.add(x, y + 1, z, "minecraft:snow", {"layers": "1"})


def villager(level=1):
    return {"VillagerData": {"type": "minecraft:snow", "profession": "minecraft:none", "level": level}}


def build():
    rng = random.Random(SEED)
    s = StructureBuilder()

    add_fire_pit(s)
    add_totem(s, -3, -6)
    add_totem(s, 3, -6)
    add_totem(s, 6, 2)
    for x, z in ((-7, -4), (-7, 4), (-3, -8), (3, -8), (8, -1), (-2, 7)):
        add_lantern_post(s, x, z)
    add_drying_rack(s, -6, 3, along_x=True)
    add_drying_rack(s, 7, -4, along_x=True)

    add_longhouse(s, -17, -2, "east", rng)
    add_roundhouse(s, 0, -19, "south", rng)
    add_shed(s, -8, -11, rng)
    add_market(s, 11, -11, rng)

    tower_left, tower_right = (-26, 7), (10, -29)
    add_watchtower(s, *tower_left, "east")
    add_watchtower(s, *tower_right, "south")

    add_animal_pen(s, -20, 7, -12, 13, gate=(-12, 10), shelter=(-20, 7, -17, 10))
    add_animal_pen(s, -6, 13, -1, 17, gate=(-3, 13))
    s.add(-3, 1, 15, "minecraft:soul_campfire", CAMPFIRE)

    deck = (4, 6, 15, 12)
    add_deck(s, *deck, rng)
    add_sled(s, 12, 7, rng, y=2)  # on top of the deck planks
    lake = add_lake(s, 24, 9, 8, 6, rng)
    add_pier(s, 16, 22, 9, 10)
    add_smithy_corner(s, 8, 15)

    # palisade all around, open over the lake, with the gate at the front (south); it runs
    # right up to the towers (it goes around their base), whose ladders face the inside
    add_palisade(s, -3, -6, 26, set(lake), gate_deg=75, rng=rng)

    for x, z, h in ((-24, 18, 8), (-10, 24, 7), (16, 22, 8), (30, -10, 7), (-34, -8, 8), (-14, -34, 7), (22, -24, 8)):
        add_spruce(s, x, z, h)

    add_paths(s, rng, [
        (-7, -7, 7, 7),                                         # praça pisoteada
        (-10, -3, -7, -1),                                      # casa comprida
        (-1, -14, 1, -8),                                       # casa redonda
        (5, -8, 8, -5),                                         # mercado
        (-8, -8, -6, -6),                                       # galpão
        (-11, 6, -7, 11), (-8, 5, -6, 8),                       # curral
        (-4, 8, -2, 12),                                        # raposas
        (3, 5, 5, 10),                                          # deck
        (2, 13, 5, 19),                                         # portão da paliçada
    ])
    print('spear racks:', add_spear_racks(s, [(-10, 5, 'east'), (8, 5, 'west'), (-5, -9, 'south')]))
    fill_snow(s, -1, -5, 34)
    connect_fences(s)
    deck_cells = {(x, z) for x in range(deck[0], deck[2] + 1) for z in range(deck[1], deck[3] + 1)}
    cover_with_snow(s, rng, deck_cells)

    s.add_entity(2, 1, 3, "minecraft:villager", villager(level=5))
    s.add_entity(-9, 1, -2, "minecraft:villager", villager())
    s.add_entity(10, 1, -8, "minecraft:villager", villager())
    s.add_entity(-18, 1, 12, "minecraft:sheep", {"Color": byte(0)})
    s.add_entity(-14, 1, 12, "minecraft:sheep", {"Color": byte(8)})
    s.add_entity(-15, 1, 9, "minecraft:goat")
    s.add_entity(-5, 1, 14, "minecraft:fox", {"Type": "snow"})
    s.add_entity(-2, 1, 16, "minecraft:fox", {"Type": "snow"})

    os.makedirs(os.path.dirname(OUTPUT), exist_ok=True)
    os.makedirs(os.path.dirname(PREVIEW), exist_ok=True)
    print("livro do mito no baú em", put_myth_book(s, "snow_village"))
    size = s.write(OUTPUT)
    write_preview(s, PREVIEW, "Vila da neve", ground="#eef3f6")
    print(f"wrote {OUTPUT}")
    print(f"wrote {PREVIEW}")
    print(f"size={size[:3]} blocks={size[3]} palette={size[4]} entities={size[5]}")


if __name__ == "__main__":
    build()
