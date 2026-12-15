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
    "totem_pole": ("column", {"end": STRIPPED_SPRUCE_TOP, "side": "totem_side"}, "Totem Pole", "Poste de Totem"),
    "totem_sun": ("facing", {"front": "totem_sun", "side": "totem_side", "top": STRIPPED_SPRUCE_TOP},
                  "Totem of Ohr", "Totem de Ohr"),
    "totem_moon": ("facing", {"front": "totem_moon", "side": "totem_side", "top": STRIPPED_SPRUCE_TOP},
                   "Totem of Mahra", "Totem de Mahra"),
    "totem_fire": ("facing", {"front": "totem_fire", "side": "totem_side", "top": STRIPPED_SPRUCE_TOP},
                   "Totem of Brakka", "Totem de Brakka"),
    "totem_thunder": ("facing", {"front": "totem_thunder", "side": "totem_side", "top": STRIPPED_SPRUCE_TOP},
                      "Totem of Grondu", "Totem de Grondu"),
    "totem_hunter": ("facing", {"front": "totem_hunter", "side": "totem_side", "top": STRIPPED_SPRUCE_TOP},
                     "Totem of Urak", "Totem de Urak"),
    "fur_rug": ("carpet", {"wool": "fur_rug"}, "Fur Rug", "Tapete de Pele"),
    "wattle_and_daub": ("cube", {"all": "wattle_and_daub"}, "Wattle and Daub", "Pau-a-pique"),
}

# which tool breaks each block fastest (and is needed for stone to drop)
AXE = [n for n in BLOCKS if n.startswith("totem")]
HOE = [n for n in BLOCKS if n.startswith("thatch")]
NO_TOOL = ["fur_rug"]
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
    pool = {"rolls": 1.0, "bonus_rolls": 0.0, "entries": [entry]}
    if kind != "slab":
        pool["conditions"] = [{"condition": "minecraft:survives_explosion"}]
    write(DATA, f"{NS}/loot_tables/blocks/{name}.json",
          {"type": "minecraft:block", "pools": [pool], "random_sequence": f"{NS}:blocks/{name}"})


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
