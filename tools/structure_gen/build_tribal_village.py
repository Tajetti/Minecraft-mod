"""Generates data/primordial/structures/tribal_village.nbt (+ an HTML preview).

Vila tribal no estilo da imagem de referência: casas de terracota com telhado
de feno em degraus (algumas com fogueira-chaminé no topo), praça de terra
misturada com fogueira central, bancos de tronco, totens coloridos, pavilhão
aberto, painel de estandartes e horta cercada.

Convenção de altura: y=0 é a camada do chão (substitui o bloco de grama do
terreno); tudo que fica "em cima do chão" começa em y=1. No jogo, coloque com
    /place template primordial:tribal_village ~ ~-1 ~
em pé num terreno plano.

Run: python3 build_tribal_village.py
"""
import math
import os
import random

from myth import put_myth_book
from preview import write_preview
from structure_builder import StructureBuilder
from village_common import (
    add_spear_racks,
    CAMPFIRE, DIRS, ROT_FOR_DOOR, SLAB, Local, connect_fences, stairs,
    container_loot as _container_loot,
)

HERE = os.path.dirname(__file__)
OUTPUT = os.path.join(HERE, "..", "..", "src", "main", "resources", "data", "primordial",
                      "structures", "tribal_village.nbt")
PREVIEW = os.path.join(HERE, "previews", "tribal_village.html")

SEED = 7

# (item id, (min, max) count, extra item tag or None)
LOOT = {
    "natureza": [
        ("minecraft:jungle_log", (2, 6), None), ("minecraft:oak_log", (2, 6), None),
        ("minecraft:bamboo", (3, 9), None), ("minecraft:vine", (2, 5), None),
        ("minecraft:jungle_leaves", (2, 6), None), ("minecraft:jungle_sapling", (1, 3), None),
    ],
    "comida": [
        ("minecraft:hay_block", (1, 2), None), ("minecraft:cocoa_beans", (2, 6), None),
        ("minecraft:melon_slice", (2, 7), None), ("minecraft:sweet_berries", (3, 8), None),
        ("minecraft:carrot", (2, 5), None), ("minecraft:potato", (2, 5), None),
        ("minecraft:cod", (1, 3), None), ("minecraft:cooked_cod", (1, 3), None),
        ("minecraft:salmon", (1, 3), None), ("minecraft:cooked_salmon", (1, 3), None),
    ],
    "corantes": [
        ("minecraft:yellow_dye", (1, 4), None), ("minecraft:orange_dye", (1, 4), None),
        ("minecraft:red_dye", (1, 4), None), ("minecraft:green_dye", (1, 4), None),
        ("minecraft:brown_dye", (1, 4), None), ("minecraft:feather", (2, 6), None),
        ("minecraft:bone", (1, 4), None), ("minecraft:wheat_seeds", (2, 6), None),
        ("minecraft:clay_ball", (2, 6), None),
    ],
    "ritual": [
        ("minecraft:orange_banner", (1, 1), None), ("minecraft:red_banner", (1, 1), None),
        ("minecraft:orange_wool", (1, 4), None), ("minecraft:brown_wool", (1, 4), None),
        ("minecraft:red_wool", (1, 4), None), ("minecraft:candle", (1, 3), None),
        ("minecraft:lantern", (1, 2), None),
    ],
    "decoracao": [
        ("minecraft:decorated_pot", (1, 1), None), ("minecraft:flower_pot", (1, 2), None),
        ("minecraft:item_frame", (1, 2), None), ("minecraft:jungle_sign", (1, 3), None),
        ("minecraft:torch", (2, 8), None), ("minecraft:charcoal", (1, 5), None),
        ("minecraft:flint", (1, 4), None), ("minecraft:flint_and_steel", (1, 1), None),
    ],
    "pesca": [
        ("minecraft:fishing_rod", (1, 1), None), ("minecraft:jungle_boat", (1, 1), None),
        ("minecraft:oak_sign", (1, 2), None), ("minecraft:water_bucket", (1, 1), None),
        ("minecraft:compass", (1, 1), None), ("minecraft:map", (1, 2), None),
    ],
    "viagem": [
        ("minecraft:lead", (1, 2), None), ("minecraft:scaffolding", (2, 6), None),
        ("minecraft:bow", (1, 1), None), ("minecraft:arrow", (4, 12), None),
        ("minecraft:potion", (1, 1), {"Potion": "minecraft:swiftness"}),
        ("minecraft:bread", (2, 5), None), ("minecraft:cooked_beef", (1, 4), None),
        ("minecraft:dried_kelp", (3, 8), None),
    ],
    "reliquia": [
        ("minecraft:music_disc_far", (1, 1), None), ("minecraft:music_disc_mellohi", (1, 1), None),
        ("minecraft:archer_pottery_sherd", (1, 1), None), ("minecraft:prize_pottery_sherd", (1, 1), None),
        ("minecraft:skull_pottery_sherd", (1, 1), None), ("minecraft:heart_pottery_sherd", (1, 1), None),
        ("minecraft:emerald", (1, 3), None), ("minecraft:gold_nugget", (2, 7), None),
    ],
}

NAMED_RELICS = {
    "amuleto": ("minecraft:emerald", "Amuleto da Selva"),
    "mapa": ("minecraft:map", "Mapa do Rio"),
    "chave": ("minecraft:tripwire_hook", "Chave do Mirante"),
}

# how many items each kind of container draws from each category
HOUSE_CHEST = [("natureza", 1), ("comida", 2), ("corantes", 1), ("ritual", 1), ("decoracao", 1),
               ("viagem", 1), ("reliquia", 1)]
PAVILION_CHEST = [("pesca", 3), ("viagem", 2), ("comida", 1), ("decoracao", 1)]
BARREL = [("comida", 2), ("natureza", 1)]


def container_loot(rng, block_entity_id, recipe, named_relic=None):
    return _container_loot(rng, block_entity_id, recipe, LOOT, NAMED_RELICS, named_relic)


def add_house(s, cx, cz, door_side, hx, hz, roof, rng, named_relic=None):
    """hx: half-width along the door wall, hz: half-depth. roof: 'chimney' or 'pyramid'.
    named_relic: key of NAMED_RELICS to hide in this house's chest."""
    L = Local(s, cx, cz, ROT_FOR_DOOR[door_side])
    wall_h = 3

    for dx in range(-hx, hx + 1):
        for dz in range(-hz, hz + 1):
            edge = abs(dx) == hx or abs(dz) == hz
            L.add(dx, 0, dz, "minecraft:mud_bricks" if edge else "minecraft:spruce_planks")

    for y in range(1, wall_h + 1):
        for dx in range(-hx, hx + 1):
            for dz in range(-hz, hz + 1):
                if abs(dx) != hx and abs(dz) != hz:
                    continue
                if abs(dx) == hx and abs(dz) == hz:
                    L.add(dx, y, dz, "minecraft:spruce_log", {"axis": "y"})
                else:
                    L.add(dx, y, dz, "minecraft:terracotta")

    # top beam ring + ceiling
    beam_y = wall_h + 1
    for dx in range(-hx, hx + 1):
        for dz in range(-hz, hz + 1):
            if abs(dx) == hx and abs(dz) == hz:
                L.add(dx, beam_y, dz, "minecraft:spruce_log", {"axis": "y"})
            elif abs(dx) == hx:
                L.add(dx, beam_y, dz, "minecraft:stripped_spruce_log", {"axis": "z"})
            elif abs(dz) == hz:
                L.add(dx, beam_y, dz, "minecraft:stripped_spruce_log", {"axis": "x"})
            else:
                L.add(dx, beam_y, dz, "minecraft:acacia_planks")

    # acacia eave, one block out, sloping outwards
    ex, ez = hx + 1, hz + 1
    for dx in range(-ex, ex + 1):
        for dz in range(-ez, ez + 1):
            if abs(dx) != ex and abs(dz) != ez:
                continue
            if abs(dx) == ex and abs(dz) == ez:
                L.add(dx, beam_y, dz, "minecraft:acacia_planks")
            elif dx == ex:
                L.add(dx, beam_y, dz, "minecraft:acacia_stairs", stairs("west"))
            elif dx == -ex:
                L.add(dx, beam_y, dz, "minecraft:acacia_stairs", stairs("east"))
            elif dz == ez:
                L.add(dx, beam_y, dz, "minecraft:acacia_stairs", stairs("north"))
            else:
                L.add(dx, beam_y, dz, "minecraft:acacia_stairs", stairs("south"))

    # door with a wooden frame
    L.add(0, 1, -hz, "minecraft:spruce_door",
          {"facing": "south", "half": "lower", "hinge": "left", "open": "false", "powered": "false"})
    L.add(0, 2, -hz, "minecraft:spruce_door",
          {"facing": "south", "half": "upper", "hinge": "left", "open": "false", "powered": "false"})
    for side in (-1, 1):
        L.add(side, 1, -hz, "minecraft:stripped_spruce_log", {"axis": "y"})
        L.add(side, 2, -hz, "minecraft:stripped_spruce_log", {"axis": "y"})
    for dx in (-1, 0, 1):
        L.add(dx, 3, -hz, "minecraft:stripped_spruce_log", {"axis": "x"})

    # windows: wooden bars in the side and back walls
    for wx, wz in [(-hx, 0), (hx, 0), (0, hz)] + ([(-3, -hz), (3, -hz)] if hx >= 4 else []):
        L.add(wx, 2, wz, "minecraft:spruce_fence")

    # roof
    roof_y = beam_y + 1
    if roof == "chimney":
        for k in range(2):
            for dx in range(-(hx - k), hx - k + 1):
                for dz in range(-(hz - k), hz - k + 1):
                    L.add(dx, roof_y + k, dz, "primordial:thatch")
        top = roof_y + 2
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                if dx == 0 and dz == 0:
                    L.add(0, top, 0, "minecraft:campfire", CAMPFIRE)
                else:
                    L.add(dx, top, dz, "minecraft:acacia_slab", SLAB)
    else:
        k = 0
        while hx - k >= 0 and hz - k >= 0:
            for dx in range(-(hx - k), hx - k + 1):
                for dz in range(-(hz - k), hz - k + 1):
                    L.add(dx, roof_y + k, dz, "primordial:thatch")
            k += 1

    # interior
    L.add(-1, 1, hz - 1, "minecraft:red_bed", {"facing": "south", "part": "head", "occupied": "false"})
    L.add(-1, 1, hz - 2, "minecraft:red_bed", {"facing": "south", "part": "foot", "occupied": "false"})
    L.add(hx - 1, 1, hz - 1, "minecraft:barrel", {"facing": "up", "open": "false"},
          block_entity=container_loot(rng, "minecraft:barrel", BARREL))
    L.add(hx - 1, 1, -(hz - 1), "minecraft:chest", {"facing": "west", "type": "single", "waterlogged": "false"},
          block_entity=container_loot(rng, "minecraft:chest", HOUSE_CHEST, named_relic))
    if hx >= 3:
        L.add(-(hx - 1), 1, -(hz - 1), "minecraft:crafting_table")
    L.add_if_free(0, 1, 0, "primordial:fur_rug")
    L.add_if_free(1, 1, 0, "primordial:fur_rug")
    L.add(0, wall_h, 0, "minecraft:lantern", {"hanging": "true", "waterlogged": "false"})

    # outside the door
    L.add(-2, 1, -hz - 1, "minecraft:decorated_pot", {"facing": "north"})
    L.add(2, 1, -hz - 1, "minecraft:barrel", {"facing": "up", "open": "false"})


def add_pavilion(s, cx, cz, front, rng):
    """Open-sided wooden pavilion with a gable roof (market / workshop)."""
    L = Local(s, cx, cz, ROT_FOR_DOOR[front])
    hx, hz = 3, 2
    for px in (-hx, 0, hx):
        for pz in (-hz, hz):
            for y in range(1, 4):
                L.add(px, y, pz, "minecraft:spruce_log", {"axis": "y"})

    k = 0
    while True:
        zl, zh = -(hz + 1) + k, (hz + 1) - k
        if zl > zh:
            break
        y = 4 + k
        for x in range(-(hx + 1), hx + 2):
            if zl == zh:
                L.add(x, y, zl, "minecraft:spruce_planks")
            else:
                L.add(x, y, zl, "minecraft:spruce_stairs", stairs("south"))
                L.add(x, y, zh, "minecraft:spruce_stairs", stairs("north"))
            if k > 0:
                L.add(x, y - 1, zl, "minecraft:spruce_planks")
                L.add(x, y - 1, zh, "minecraft:spruce_planks")
        for gx in (-hx, hx):
            for z in range(zl + 1, zh):
                L.add(gx, y, z, "minecraft:spruce_planks")
        k += 1

    # workshop stuff along the back
    L.add(-2, 1, 1, "minecraft:barrel", {"facing": "up", "open": "false"},
          block_entity=container_loot(rng, "minecraft:barrel", BARREL))
    L.add(-1, 1, 1, "minecraft:chest", {"facing": "north", "type": "single", "waterlogged": "false"},
          block_entity=container_loot(rng, "minecraft:chest", PAVILION_CHEST, "mapa"))
    L.add(1, 1, 1, "minecraft:smoker", {"facing": "north", "lit": "false"})
    L.add(2, 1, 1, "minecraft:crafting_table")
    L.add(-2, 1, -1, "minecraft:hay_block", {"axis": "y"})
    L.add(-2, 2, -1, "minecraft:hay_block", {"axis": "y"})
    L.add(2, 1, -1, "minecraft:decorated_pot", {"facing": "north"})
    for x in (-1, 0, 1):
        L.add(x, 1, 0, "minecraft:brown_carpet")


def add_totem(s, x, z, faces):
    for y in (1, 2, 3):
        s.add(x, y, z, "primordial:totem_pole", {"axis": "y"})
    s.add(x, 4, z, "primordial:totem_thunder", {"facing": faces})  # Grondu, the tribe's Giant
    rotation = {"south": 0, "west": 4, "north": 8, "east": 12}[faces]
    s.add(x, 5, z, "minecraft:skeleton_skull", {"rotation": str(rotation)})


def add_fire_pit(s, x, z):
    for dx in (-1, 0, 1):
        for dz in (-1, 0, 1):
            s.add(x + dx, 0, z + dz, "minecraft:cobblestone" if (dx + dz) % 2 else "minecraft:mossy_cobblestone")
            if dx or dz:
                s.add(x + dx, 1, z + dz, "minecraft:cobblestone_slab", SLAB)
    s.add(x, 1, z, "minecraft:campfire", CAMPFIRE)
    for i in (-1, 0, 1):
        s.add(x + i, 1, z - 3, "minecraft:stripped_oak_log", {"axis": "x"})
        s.add(x + i, 1, z + 3, "minecraft:stripped_oak_log", {"axis": "x"})
        s.add(x - 3, 1, z + i, "minecraft:stripped_oak_log", {"axis": "z"})
        s.add(x + 3, 1, z + i, "minecraft:stripped_oak_log", {"axis": "z"})


def add_torch_post(s, x, z):
    s.add(x, 1, z, "minecraft:spruce_fence")
    s.add(x, 2, z, "minecraft:spruce_fence")
    s.add(x, 3, z, "minecraft:torch")


BANNERS = [
    ("brown", [("mc", 1), ("cbo", 15)]),
    ("orange", [("bts", 0), ("tts", 0)]),
    ("red", [("mr", 0), ("mc", 14)]),
    ("white", [("ms", 1), ("cs", 14), ("bo", 12)]),
    ("black", [("cr", 1), ("mc", 0)]),
]


def add_banner_board(s, cx, z, faces):
    """A wooden board with tribal banners. faces: 'north' (banners hang on the z-1 side)."""
    for x in (cx - 3, cx + 3):
        for y in range(1, 5):
            s.add(x, y, z, "minecraft:spruce_log", {"axis": "y"})
    for x in range(cx - 2, cx + 3):
        for y in range(2, 5):
            s.add(x, y, z, "minecraft:spruce_planks")
    for x in range(cx - 3, cx + 4):
        s.add(x, 5, z, "minecraft:spruce_slab", SLAB)
    back_faces = "south" if faces == "north" else "north"
    # front and back; the back is mirrored so both sides read the same left to right
    for side, side_z, order in ((faces, z - 1 if faces == "north" else z + 1, BANNERS),
                                (back_faces, z + 1 if faces == "north" else z - 1, BANNERS[::-1])):
        for i, (color, patterns) in enumerate(order):
            s.add(cx - 2 + i, 4, side_z, f"minecraft:{color}_wall_banner", {"facing": side},
                  block_entity={"id": "minecraft:banner", "Patterns": [
                      {"Pattern": p, "Color": c} for p, c in patterns
                  ]})


def add_garden(s, x0, z0, x1, z1, gate_x, gate_z, rng):
    """Fenced crop plot from (x0,z0) to (x1,z1) inclusive, fence on the border."""
    crops = ["minecraft:wheat", "minecraft:carrots", "minecraft:potatoes", "minecraft:beetroots"]
    water_z = (z0 + z1) // 2
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            border = x in (x0, x1) or z in (z0, z1)
            if border:
                s.add(x, 0, z, "minecraft:coarse_dirt")
                if (x, z) == (gate_x, gate_z):
                    s.add(x, 1, z, "minecraft:acacia_fence_gate",
                          {"facing": "east", "in_wall": "false", "open": "false", "powered": "false"})
                else:
                    s.add(x, 1, z, "minecraft:acacia_fence")
            elif z == water_z:
                s.add(x, 0, z, "minecraft:water", {"level": "0"})
            else:
                s.add(x, 0, z, "minecraft:farmland", {"moisture": "7"})
                crop = rng.choice(crops)
                max_age = 3 if crop == "minecraft:beetroots" else 7
                s.add(x, 1, z, crop, {"age": str(rng.randint(max_age // 2, max_age))})


def add_bamboo(s, x, z, height):
    for y in range(1, height + 1):
        leaves = "large" if y >= height - 1 else ("small" if y == height - 2 else "none")
        s.add(x, y, z, "minecraft:bamboo", {"age": "1", "leaves": leaves, "stage": "0"})


def fill_ground(s, rng, radius):
    """Mixed dirt plaza, fading into grass at the edges. Only fills free cells at y=0."""
    for x in range(-radius - 3, radius + 4):
        for z in range(-radius - 3, radius + 4):
            if s.has_block(x, 0, z):
                continue
            angle = math.atan2(z, x)
            edge = radius + 1.5 * math.sin(3 * angle) + 1.0 * math.cos(5 * angle + 1)
            dist = math.hypot(x, z)
            if dist > edge:
                continue
            grass_chance = max(0.0, (dist - (edge - 4)) / 4) * 0.7 + 0.05
            if rng.random() < grass_chance:
                continue  # leave the original grass
            r = rng.random()
            if r < 0.38:
                block = "minecraft:coarse_dirt"
            elif r < 0.62:
                block = "minecraft:dirt_path"
            elif r < 0.78:
                block = "minecraft:packed_mud"
            elif r < 0.9:
                block = "minecraft:rooted_dirt"
            else:
                block = "minecraft:gravel"
            s.add(x, 0, z, block)


def villager(level=1):
    return {"VillagerData": {"type": "minecraft:jungle", "profession": "minecraft:none", "level": level}}


def build():
    rng = random.Random(SEED)
    s = StructureBuilder()

    add_fire_pit(s, 0, 0)

    add_house(s, -11, 1, "east", 3, 3, "chimney", rng, named_relic="amuleto")
    add_house(s, 11, 2, "west", 4, 3, "chimney", rng, named_relic="chave")
    add_house(s, -8, -10, "south", 2, 2, "pyramid", rng)
    add_house(s, 9, -11, "south", 3, 3, "pyramid", rng)
    add_pavilion(s, 0, -12, "south", rng)

    add_totem(s, -3, -6, "south")
    add_totem(s, 3, -6, "south")

    add_banner_board(s, 0, 12, "north")
    add_garden(s, 6, 10, 13, 15, 6, 12, rng)

    for x, z in [(-6, -6), (6, -5), (-6, 7), (5, 8), (-5, 11), (4, 11)]:
        add_torch_post(s, x, z)

    for x, z, h in [(-15, -6, 6), (-16, -5, 5), (-15, -4, 7), (15, 9, 6), (16, 10, 5), (14, 16, 7)]:
        add_bamboo(s, x, z, h)

    s.add(-5, 1, -9, "minecraft:hay_block", {"axis": "y"})
    s.add(5, 1, -8, "minecraft:barrel", {"facing": "up", "open": "false"})

    print('spear racks:', add_spear_racks(s, [(-6, 4, 'south'), (5, 4, 'south'), (-7, -3, 'east')]))
    fill_ground(s, rng, radius=15)
    connect_fences(s)

    s.add_entity(2, 1, 2, "minecraft:villager", villager(level=5))
    s.add_entity(-1, 1, -10, "minecraft:villager", villager())
    s.add_entity(8, 1, 7, "minecraft:villager", villager())
    s.add_entity(4, 1, 13, "minecraft:chicken")
    s.add_entity(3, 1, 14, "minecraft:chicken")

    os.makedirs(os.path.dirname(OUTPUT), exist_ok=True)
    os.makedirs(os.path.dirname(PREVIEW), exist_ok=True)
    print("livro do mito no baú em", put_myth_book(s, "tribal_village"))
    size = s.write(OUTPUT)
    write_preview(s, PREVIEW, "Vila tribal")
    print(f"wrote {OUTPUT}")
    print(f"wrote {PREVIEW}")
    print(f"size={size[:3]} blocks={size[3]} palette={size[4]} entities={size[5]}")


if __name__ == "__main__":
    build()
