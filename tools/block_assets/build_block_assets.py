"""Writes the JSON files the game needs for each block of ModBlocks.java: blockstates, block and
item models, loot tables (drops), tool tags and the names in en_us / pt_br.

Run from anywhere: python3 tools/block_assets/build_block_assets.py
Textures come from slice_textures.py (textures/block/<name>.png).
"""
import json
import os

ROOT = os.path.join(os.path.dirname(__file__), "..", "..", "src", "main", "resources")
ASSETS = os.path.join(ROOT, "assets", "primordial")
DATA = os.path.join(ROOT, "data")
NS = "primordial"

STRIPPED_SPRUCE_TOP = "minecraft:block/stripped_spruce_log_top"

# name: (kind, textures, en_us, pt_br)
#   cube:    all faces the same texture
#   facing:  decorated front face that turns towards the player; side/top textures around it
#   column:  top/bottom texture + side texture (like a hay bale)
#   stairs / slab: made of the "column" block named in textures["block"]
#   carpet:  thin layer on the floor
# a texture is a file in textures/block/, or a full id like minecraft:block/... to reuse a vanilla one
BLOCKS = {
    "cave_stone": ("cube", {"all": "cave_stone"}, "Cave Stone", "Pedra de Caverna"),
    "cave_painting_mammoth": ("facing", {"front": "cave_painting_mammoth", "side": "cave_stone"},
                              "Cave Painting: Mammoth", "Pintura Rupestre: Mamute"),
    "cave_painting_hunter": ("facing", {"front": "cave_painting_hunter", "side": "cave_stone"},
                             "Cave Painting: Hunter", "Pintura Rupestre: Caçador"),
    "cave_painting_sun": ("facing", {"front": "cave_painting_sun", "side": "cave_stone"},
                          "Cave Painting: Sun", "Pintura Rupestre: Sol"),
    "cave_painting_moon": ("facing", {"front": "cave_painting_moon", "side": "cave_stone"},
                           "Cave Painting: Moon", "Pintura Rupestre: Lua"),
    "cave_painting_skaal": ("facing", {"front": "cave_painting_skaal", "side": "cave_stone"},
                            "Cave Painting: The Faceless", "Pintura Rupestre: O Sem-Rosto"),
    "carved_stone": ("cube", {"all": "carved_stone"}, "Carved Stone", "Pedra Entalhada"),
    "carved_stone_sun": ("facing", {"front": "carved_stone_sun", "side": "carved_stone"},
                         "Carved Stone of Ohr", "Pedra Entalhada de Ohr"),
    "carved_stone_moon": ("facing", {"front": "carved_stone_moon", "side": "carved_stone"},
                          "Carved Stone of Mahra", "Pedra Entalhada de Mahra"),
    "carved_stone_fire": ("facing", {"front": "carved_stone_fire", "side": "carved_stone"},
                          "Carved Stone of Brakka", "Pedra Entalhada de Brakka"),
    "carved_stone_thunder": ("facing", {"front": "carved_stone_thunder", "side": "carved_stone"},
                             "Carved Stone of Grondu", "Pedra Entalhada de Grondu"),
    "thatch": ("column", {"end": "thatch_top", "side": "thatch_side"}, "Thatch", "Palha"),
    "thatch_stairs": ("stairs", {"block": "thatch", "end": "thatch_top", "side": "thatch_side"},
                      "Thatch Stairs", "Escada de Palha"),
    "thatch_slab": ("slab", {"block": "thatch", "end": "thatch_top", "side": "thatch_side"},
                    "Thatch Slab", "Laje de Palha"),
    # second sheet
    "cave_stone_mossy": ("cube", {"all": "cave_stone_mossy"}, "Mossy Cave Stone", "Pedra de Caverna Musgosa"),
    "cave_stone_cracked": ("cube", {"all": "cave_stone_cracked"}, "Cracked Cave Stone", "Pedra de Caverna Rachada"),
    "carved_stone_mossy": ("cube", {"all": "carved_stone_mossy"}, "Mossy Carved Stone", "Pedra Entalhada Musgosa"),
    "carved_stone_cracked": ("cube", {"all": "carved_stone_cracked"}, "Cracked Carved Stone",
                             "Pedra Entalhada Rachada"),
    "totem_pole": ("pillar", {"end": STRIPPED_SPRUCE_TOP, "side": "totem_side"}, "Totem Pole", "Poste de Totem"),
    "totem_sun": ("totem", {"front": "totem_sun", "side": "totem_side", "top": STRIPPED_SPRUCE_TOP},
                  "Totem of Ohr", "Totem de Ohr"),
    "totem_moon": ("totem", {"front": "totem_moon", "side": "totem_side", "top": STRIPPED_SPRUCE_TOP},
                   "Totem of Mahra", "Totem de Mahra"),
    "totem_fire": ("totem", {"front": "totem_fire", "side": "totem_side", "top": STRIPPED_SPRUCE_TOP},
                   "Totem of Brakka", "Totem de Brakka"),
    "totem_thunder": ("totem", {"front": "totem_thunder", "side": "totem_side", "top": STRIPPED_SPRUCE_TOP},
                      "Totem of Grondu", "Totem de Grondu"),
    "totem_hunter": ("totem", {"front": "totem_hunter", "side": "totem_side", "top": STRIPPED_SPRUCE_TOP},
                     "Totem of Urak", "Totem de Urak"),
    "fur_rug": ("carpet", {"wool": "fur_rug"}, "Fur Rug", "Tapete de Pele"),
    "wattle_and_daub": ("cube", {"all": "wattle_and_daub"}, "Wattle and Daub", "Pau-a-pique"),
    "drying_rack": ("rack", {"model": "drying_rack"}, "Drying Rack", "Varal de Secagem"),
    "spear_rack": ("rack", {"model": "spear_rack"}, "Spear Rack", "Suporte de Lanças"),
    "skeleton_cross": ("rack", {"model": "skeleton_cross"}, "Skeleton on a Cross", "Esqueleto na Cruz"),
    "fallen_winged_totem": ("rack", {"model": "fallen_winged_totem"}, "Fallen Winged Totem", "Totem Alado Caído"),
    "winged_totem": ("rack", {"model": "winged_totem"}, "Winged Totem", "Totem Alado"),
    "loose_bone": ("rack", {"model": "loose_bone"}, "Loose Bone", "Osso Solto"),
    "ochre_ore": ("ore", {"base": "minecraft:block/stone", "overlay": "ochre_ore_overlay", "drop": "ochre_powder"},
                  "Ochre Ore", "Minério de Ocre"),
    "deepslate_ochre_ore": ("ore", {"base": "minecraft:block/deepslate", "overlay": "ochre_ore_overlay",
                                    "drop": "ochre_powder"}, "Deepslate Ochre Ore", "Minério de Ocre de Ardósia"),
}

# 3D models of the racks, built along the x axis with their front facing north (0..16 = one block)
SPRUCE_LOG = "minecraft:block/spruce_log"
STRIPPED_SPRUCE = "minecraft:block/stripped_spruce_log"
FACES = ("north", "south", "east", "west", "up", "down")


def _span(a, b):
    """UV span for a model coordinate range, kept inside the 0..16 texture (parts taller than a
    block would otherwise read pixels of other textures)."""
    if a >= 0 and b <= 16:
        return a, b
    length = min(b - a, 16)
    return 0, length


def box(frm, to, texture, full=False):
    """A cuboid with every face using its own slice of the texture; full=True shows the whole
    texture on the big faces (used for the hide)."""
    (x1, y1, z1), (x2, y2, z2) = frm, to
    u_x, u_y, u_z = _span(x1, x2), _span(16 - y2, 16 - y1), _span(z1, z2)
    faces = {
        "north": [16 - u_x[1], u_y[0], 16 - u_x[0], u_y[1]],
        "south": [u_x[0], u_y[0], u_x[1], u_y[1]],
        "east": [16 - u_z[1], u_y[0], 16 - u_z[0], u_y[1]],
        "west": [u_z[0], u_y[0], u_z[1], u_y[1]],
        "up": [u_x[0], u_z[0], u_x[1], u_z[1]],
        "down": [u_x[0], 16 - u_z[1], u_x[1], 16 - u_z[0]],
    }
    if full:
        faces["north"] = [16, 0, 0, 16]
        faces["south"] = [0, 0, 16, 16]
    return {"from": frm, "to": to, "faces": {f: {"texture": texture, "uv": uv} for f, uv in faces.items()}}


def with_face(element, face, texture, uv=None):
    element["faces"][face] = {"texture": texture, "uv": uv or [0, 0, 16, 16]}
    return element


def rotated_y(element, angle, origin=(8, 0, 8)):
    element["rotation"] = {"origin": list(origin), "axis": "y", "angle": angle}
    return element


BONE = "minecraft:block/bone_block_side"


def rotated_x(element, angle, origin):
    element["rotation"] = {"origin": list(origin), "axis": "x", "angle": angle}
    return element


def rotated_z(element, angle, origin):
    element["rotation"] = {"origin": list(origin), "axis": "z", "angle": angle}
    return element


DARK_OAK = "minecraft:block/dark_oak_log"
DARK_OAK_TOP = "minecraft:block/dark_oak_log_top"


def skeleton_cross():
    """A Minecraft-style skeleton tied to a thick dark oak cross (2 blocks tall, crossbar wider than a
    block), facing north: arms raised in a V and tied to the crossbar, ankles tied to the post."""
    els = [
        with_face(box([2, 0, 2], [14, 32, 14], "#log"), "up", "#log_top"),                 # post
        with_face(with_face(box([-12, 18, 3], [28, 25, 13], "#log"), "east", "#log_top"),
                  "west", "#log_top"),                                                     # crossbar
        with_face(box([4, 18, -4], [12, 26, 2], "#bone"), "north", "#skull"),              # head at the bar
        with_face(box([4, 8, -2], [12, 18, 1.5], "#bone"), "north", "#ribs"),              # ribcage
        box([4.5, 6.5, -1.5], [11.5, 8, 1], "#bone"),                                      # pelvis
        rotated_z(box([2, 16, -1.5], [4, 27, 0.5], "#bone"), 45, [3, 16, -0.5]),           # arms in a V
        rotated_z(box([12, 16, -1.5], [14, 27, 0.5], "#bone"), -45, [13, 16, -0.5]),
        box([-7, 22.5, -2.5], [-3.5, 25, 1], "#rope"),                                     # wrists tied
        box([19.5, 22.5, -2.5], [23, 25, 1], "#rope"),
        box([5, 0, -1.5], [7, 6.5, 0.5], "#bone"),                                         # legs
        box([9, 0, -1.5], [11, 6.5, 0.5], "#bone"),
        box([4.5, 1.5, -2.5], [11.5, 3.5, 1.5], "#rope"),                                  # ankles tied
    ]
    return {
        "textures": {"particle": DARK_OAK, "log": DARK_OAK, "log_top": DARK_OAK_TOP,
                     "bone": "primordial:block/skeleton_bone", "skull": "primordial:block/skull_face",
                     "ribs": "primordial:block/skeleton_ribs", "rope": "minecraft:block/brown_wool"},
        "display": {
            "gui": {"rotation": [30, 225, 0], "translation": [0, -3, 0], "scale": [0.3, 0.3, 0.3]},
            "ground": {"rotation": [0, 0, 0], "translation": [0, 2, 0], "scale": [0.18, 0.18, 0.18]},
            "fixed": {"rotation": [0, 0, 0], "translation": [0, -2, 0], "scale": [0.3, 0.3, 0.3]},
            "thirdperson_righthand": {"rotation": [75, 45, 0], "translation": [0, 2.5, 0], "scale": [0.2, 0.2, 0.2]},
            "firstperson_righthand": {"rotation": [0, 45, 0], "translation": [0, 0, 0], "scale": [0.2, 0.2, 0.2]},
            "firstperson_lefthand": {"rotation": [0, 225, 0], "translation": [0, 0, 0], "scale": [0.2, 0.2, 0.2]},
        },
        "elements": els,
    }


def fallen_winged_totem():
    """A carved totem lying along x with the storm-bird face looking up and wooden wings on both sides."""
    els = [
        with_face(with_face(with_face(box([0, 0, 2], [16, 12, 14], "#side"), "up", "#face"),
                            "east", "#end"), "west", "#end"),
        box([3, 0, -4], [14, 3, 2], "#wing"),
        box([5, 0, -8], [14, 2, -4], "#wing"),
        box([8, 0, -11], [14, 1, -8], "#wing"),
        box([3, 0, 14], [14, 3, 20], "#wing"),
        box([5, 0, 20], [14, 2, 24], "#wing"),
        box([8, 0, 24], [14, 1, 27], "#wing"),
    ]
    return {"textures": {"particle": "primordial:block/totem_side", "side": "primordial:block/totem_side",
                         "face": "primordial:block/totem_thunder", "end": STRIPPED_SPRUCE_TOP,
                         "wing": "minecraft:block/spruce_planks"},
            "elements": els}


def winged_totem():
    """Standing carved totem head (Grondu's storm-bird face on the front, facing north) with wooden
    wings spread to both sides, stepping down like feathers. Sits on top of totem poles."""
    els = [
        with_face(with_face(with_face(box([0, 0, 0], [16, 16, 16], "#side"), "north", "#face"),
                            "up", "#end"), "down", "#end"),
        box([-5, 8, 6], [0, 15, 10], "#wing"),
        box([-9, 8, 6.5], [-5, 13, 9.5], "#wing"),
        box([-12, 8, 7], [-9, 11, 9], "#wing"),
        box([16, 8, 6], [21, 15, 10], "#wing"),
        box([21, 8, 6.5], [25, 13, 9.5], "#wing"),
        box([25, 8, 7], [28, 11, 9], "#wing"),
    ]
    return {
        "textures": {"particle": "primordial:block/totem_side", "side": "primordial:block/totem_side",
                     "face": "primordial:block/totem_thunder", "end": STRIPPED_SPRUCE_TOP,
                     "wing": "minecraft:block/spruce_planks"},
        "display": {"gui": {"rotation": [30, 225, 0], "translation": [0, 0, 0], "scale": [0.4, 0.4, 0.4]}},
        "elements": els,
    }


def loose_bone():
    """A single bone lying on the ground, at an angle."""
    els = [
        box([3, 0, 7.25], [13, 1.5, 8.75], "#bone"),
        box([1.5, 0, 6.5], [3.5, 2, 9.5], "#bone"),
        box([12.5, 0, 6.5], [14.5, 2, 9.5], "#bone"),
    ]
    return {"textures": {"particle": BONE, "bone": BONE}, "elements": [rotated_y(e, 22.5) for e in els]}


def spear(x):
    """Wooden shaft, a leather lashing and a two-step knapped flint point."""
    return [
        box([x - 0.5, 2, 7.5], [x + 0.5, 21, 8.5], "#shaft"),
        box([x - 0.75, 19.5, 7.25], [x + 0.75, 21, 8.75], "#lashing"),
        box([x - 1, 21, 7], [x + 1, 24, 9], "#tip"),
        box([x - 0.5, 24, 7.5], [x + 0.5, 26, 8.5], "#tip"),
    ]


RACK_MODELS = {
    "drying_rack": {
        "render_type": "minecraft:cutout",
        "textures": {"particle": SPRUCE_LOG, "post": SPRUCE_LOG, "bar": STRIPPED_SPRUCE,
                     "hide": "primordial:block/drying_hide"},
        "elements": [
            box([0, 0, 6], [2, 16, 10], "#post"),
            box([14, 0, 6], [16, 16, 10], "#post"),
            box([0, 13, 7], [16, 15, 9], "#bar"),
            box([2, 1, 7.75], [14, 13, 8.25], "#hide", full=True),
        ],
    },
    "spear_rack": {
        "textures": {"particle": "minecraft:block/spruce_planks", "post": SPRUCE_LOG,
                     "plank": "minecraft:block/spruce_planks", "shaft": STRIPPED_SPRUCE,
                     "lashing": "minecraft:block/brown_wool", "tip": "primordial:block/spear_tip"},
        "elements": [
            box([0, 0, 5], [16, 2, 11], "#plank"),
            box([0, 2, 7], [2, 12, 9], "#post"),
            box([14, 2, 7], [16, 12, 9], "#post"),
            box([0, 10, 7], [16, 12, 9], "#plank"),
        ] + [e for x in (4, 8, 12) for e in spear(x)],
    },
    "skeleton_cross": skeleton_cross(),
    "fallen_winged_totem": fallen_winged_totem(),
    "winged_totem": winged_totem(),
    "loose_bone": loose_bone(),
}


# carved Giant symbols (menhir circles): breaking one may free a Totem Stone Shard
GIANT_SYMBOLS = ["carved_stone_sun", "carved_stone_moon", "carved_stone_fire", "carved_stone_thunder"]
SHARD_CHANCE = 0.25

# which tool breaks each block fastest (and is needed for stone to drop)
AXE = [n for n in BLOCKS if n.startswith("totem") or n.endswith("_rack") or n in ("skeleton_cross", "fallen_winged_totem", "winged_totem")]
HOE = [n for n in BLOCKS if n.startswith("thatch")]
NO_TOOL = ["fur_rug", "loose_bone"]
PICKAXE = [n for n in BLOCKS if n not in AXE + HOE + NO_TOOL]


def tex(name):
    return name if ":" in name else f"{NS}:block/{name}"


def write(base, rel, data):
    path = os.path.join(base, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write("\n")


def model(name, parent, textures):
    write(ASSETS, f"models/block/{name}.json", {"parent": parent, "textures": textures})


def variant(model_name, x=0, y=0):
    v = {"model": f"{NS}:block/{model_name}"}
    if x:
        v["x"] = x
    if y:
        v["y"] = y % 360
    if x or y % 360:
        v["uvlock"] = True
    return v


def stairs_states(name):
    base = {"east": 0, "south": 90, "west": 180, "north": 270}
    variants = {}
    for facing, y in base.items():
        for half in ("bottom", "top"):
            for shape in ("straight", "inner_left", "inner_right", "outer_left", "outer_right"):
                m = name if shape == "straight" else f"{name}_{shape.split('_')[0]}"
                if half == "bottom":
                    rot = y + (270 if shape.endswith("left") else 0)
                    v = variant(m, 0, rot)
                else:
                    rot = y + (90 if shape.endswith("right") else 0)
                    v = variant(m, 180, rot)
                    v["uvlock"] = True
                variants[f"facing={facing},half={half},shape={shape}"] = v
    return {"variants": variants}


def build_block(name, kind, t):
    if kind == "cube":
        model(name, "minecraft:block/cube_all", {"all": tex(t["all"])})
        states = {"variants": {"": variant(name)}}
    elif kind == "column":
        model(name, "minecraft:block/cube_column", {"end": tex(t["end"]), "side": tex(t["side"])})
        states = {"variants": {"": variant(name)}}
    elif kind == "facing":
        model(name, "minecraft:block/orientable",
              {"front": tex(t["front"]), "side": tex(t["side"]), "top": tex(t.get("top", t["side"]))})
        rot = {"north": 0, "east": 90, "south": 180, "west": 270}
        states = {"variants": {f"facing={f}": variant(name, 0, y) for f, y in rot.items()}}
    elif kind == "pillar":
        tx = {"end": tex(t["end"]), "side": tex(t["side"])}
        model(name, "minecraft:block/cube_column", tx)
        model(f"{name}_horizontal", "minecraft:block/cube_column_horizontal", tx)
        states = {"variants": {
            "axis=y": variant(name),
            "axis=z": {"model": f"{NS}:block/{name}_horizontal", "x": 90},
            "axis=x": {"model": f"{NS}:block/{name}_horizontal", "x": 90, "y": 90},
        }}
    elif kind == "totem":
        model(name, "minecraft:block/orientable",
              {"front": tex(t["front"]), "side": tex(t["side"]), "top": tex(t["top"])})
        model(f"{name}_vertical", "minecraft:block/orientable_vertical",
              {"front": tex(t["front"]), "side": tex(t["side"])})
        rot = {"north": 0, "east": 90, "south": 180, "west": 270}
        states = {"variants": {f"facing={f}": variant(name, 0, y) for f, y in rot.items()}}
        states["variants"]["facing=up"] = {"model": f"{NS}:block/{name}_vertical"}
        states["variants"]["facing=down"] = {"model": f"{NS}:block/{name}_vertical", "x": 180}
    elif kind == "rack":
        spec = RACK_MODELS[t["model"]]
        write(ASSETS, f"models/block/{name}.json",
              {"parent": "minecraft:block/block", "ambientocclusion": False, **spec})
        rot = {"north": 0, "east": 90, "south": 180, "west": 270}
        states = {"variants": {f"facing={f}": {"model": f"{NS}:block/{name}", **({"y": y} if y else {})}
                               for f, y in rot.items()}}
    elif kind == "ore":
        # vanilla stone underneath, ochre spots on top (no copy of the vanilla texture in the mod)
        def layer(texture):
            return {"from": [0, 0, 0], "to": [16, 16, 16], "faces": {
                f: {"texture": texture, "cullface": f} for f in FACES}}
        write(ASSETS, f"models/block/{name}.json", {
            "parent": "minecraft:block/block", "render_type": "minecraft:cutout",
            "textures": {"particle": tex(t["base"]), "base": tex(t["base"]), "overlay": tex(t["overlay"])},
            "elements": [layer("#base"), layer("#overlay")],
        })
        states = {"variants": {"": variant(name)}}
    elif kind == "carpet":
        model(name, "minecraft:block/carpet", {"wool": tex(t["wool"])})
        states = {"variants": {"": variant(name)}}
    elif kind == "stairs":
        tx = {"bottom": tex(t["end"]), "top": tex(t["end"]), "side": tex(t["side"])}
        model(name, "minecraft:block/stairs", tx)
        model(f"{name}_inner", "minecraft:block/inner_stairs", tx)
        model(f"{name}_outer", "minecraft:block/outer_stairs", tx)
        states = stairs_states(name)
    elif kind == "slab":
        tx = {"bottom": tex(t["end"]), "top": tex(t["end"]), "side": tex(t["side"])}
        model(name, "minecraft:block/slab", tx)
        model(f"{name}_top", "minecraft:block/slab_top", tx)
        states = {"variants": {
            "type=bottom": variant(name),
            "type=top": variant(f"{name}_top"),
            "type=double": {"model": f"{NS}:block/{t['block']}"},
        }}
    else:
        raise ValueError(kind)
    write(ASSETS, f"blockstates/{name}.json", states)
    write(ASSETS, f"models/item/{name}.json", {"parent": f"{NS}:block/{name}"})

    entry = {"type": "minecraft:item", "name": f"{NS}:{name}"}
    if kind == "slab":
        entry["functions"] = [
            {"function": "minecraft:set_count", "count": 2.0, "add": False,
             "conditions": [{"condition": "minecraft:block_state_property", "block": f"{NS}:{name}",
                             "properties": {"type": "double"}}]},
            {"function": "minecraft:explosion_decay"},
        ]
    if kind == "ore":
        # silk touch: the ore itself; otherwise 2-4 powder, more with fortune
        entry = {"type": "minecraft:alternatives", "children": [
            {"type": "minecraft:item", "name": f"{NS}:{name}", "conditions": [{
                "condition": "minecraft:match_tool", "predicate": {"enchantments": [
                    {"enchantment": "minecraft:silk_touch", "levels": {"min": 1}}]}}]},
            {"type": "minecraft:item", "name": f"{NS}:{t['drop']}", "functions": [
                {"function": "minecraft:set_count", "count": {"type": "minecraft:uniform", "min": 2.0, "max": 4.0}},
                {"function": "minecraft:apply_bonus", "enchantment": "minecraft:fortune",
                 "formula": "minecraft:ore_drops"},
                {"function": "minecraft:explosion_decay"}]},
        ]}
    silk = {"condition": "minecraft:match_tool", "predicate": {"enchantments": [
        {"enchantment": "minecraft:silk_touch", "levels": {"min": 1}}]}}
    extra_pools = []
    if name in GIANT_SYMBOLS:
        # silk touch keeps the symbol; otherwise it breaks into plain carved stone and may free a shard
        entry = {"type": "minecraft:alternatives", "children": [
            {"type": "minecraft:item", "name": f"{NS}:{name}", "conditions": [silk]},
            {"type": "minecraft:item", "name": f"{NS}:carved_stone"},
        ]}
        extra_pools.append({"rolls": 1.0, "bonus_rolls": 0.0,
                            "entries": [{"type": "minecraft:item", "name": f"{NS}:totem_stone_shard"}],
                            "conditions": [{"condition": "minecraft:inverted", "term": silk},
                                           {"condition": "minecraft:random_chance", "chance": SHARD_CHANCE},
                                           {"condition": "minecraft:survives_explosion"}]})
    pool = {"rolls": 1.0, "bonus_rolls": 0.0, "entries": [entry]}
    if kind not in ("slab", "ore"):
        pool["conditions"] = [{"condition": "minecraft:survives_explosion"}]
    write(DATA, f"{NS}/loot_tables/blocks/{name}.json",
          {"type": "minecraft:block", "pools": [pool] + extra_pools, "random_sequence": f"{NS}:blocks/{name}"})


def merge_lang(file, entries):
    path = os.path.join(ASSETS, "lang", file)
    with open(path, encoding="utf-8") as f:
        lang = json.load(f)
    lang.update(entries)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(lang, f, indent=2, ensure_ascii=False)
        f.write("\n")


def build():
    for name, (kind, textures, _, _) in BLOCKS.items():
        build_block(name, kind, textures)

    def tag(values):
        return {"replace": False, "values": [f"{NS}:{v}" for v in values]}

    write(DATA, "minecraft/tags/blocks/mineable/pickaxe.json", tag(PICKAXE))
    write(DATA, "minecraft/tags/blocks/mineable/hoe.json", tag(HOE))
    write(DATA, "minecraft/tags/blocks/mineable/axe.json", tag(AXE))
    for kind, folder in (("stairs", "stairs"), ("slab", "slabs")):
        names = [n for n, b in BLOCKS.items() if b[0] == kind]
        write(DATA, f"minecraft/tags/blocks/{folder}.json", tag(names))
        write(DATA, f"minecraft/tags/items/{folder}.json", tag(names))

    merge_lang("en_us.json", {f"block.{NS}.{n}": b[2] for n, b in BLOCKS.items()})
    merge_lang("pt_br.json", {f"block.{NS}.{n}": b[3] for n, b in BLOCKS.items()})
    print(f"{len(BLOCKS)} blocks: {', '.join(BLOCKS)}")


if __name__ == "__main__":
    build()
