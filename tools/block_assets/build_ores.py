"""World generation for the mod's ores: what a vein is, how often it is tried per chunk, and in which
biomes (Forge biome modifiers add the features to vanilla biomes).

Run from anywhere: python3 tools/block_assets/build_ores.py
"""
import json
import os

DATA = os.path.join(os.path.dirname(__file__), "..", "..", "src", "main", "resources", "data", "primordial")

# ore: vein size, then (placed feature suffix, veins per chunk, min y, max y, biomes)
ORES = {
    "ochre_ore": {
        "size": 9,
        "states": {"stone": "primordial:ochre_ore", "deepslate": "primordial:deepslate_ochre_ore"},
        "placements": [
            ("", 8, -16, 96, "#minecraft:is_overworld"),
            # the red lands of the canyon tribe: much more ochre
            ("_badlands", 16, 0, 128, "#minecraft:is_badlands"),
        ],
    },
}


def write(rel, data):
    path = os.path.join(DATA, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
        f.write("\n")


def build():
    for ore, cfg in ORES.items():
        write(f"worldgen/configured_feature/{ore}.json", {
            "type": "minecraft:ore",
            "config": {
                "size": cfg["size"],
                "discard_chance_on_air_exposure": 0.0,
                "targets": [
                    {"target": {"predicate_type": "minecraft:tag_match", "tag": "minecraft:stone_ore_replaceables"},
                     "state": {"Name": cfg["states"]["stone"]}},
                    {"target": {"predicate_type": "minecraft:tag_match", "tag": "minecraft:deepslate_ore_replaceables"},
                     "state": {"Name": cfg["states"]["deepslate"]}},
                ],
            },
        })
        for suffix, count, low, high, biomes in cfg["placements"]:
            name = ore + suffix
            write(f"worldgen/placed_feature/{name}.json", {
                "feature": f"primordial:{ore}",
                "placement": [
                    {"type": "minecraft:count", "count": count},
                    {"type": "minecraft:in_square"},
                    {"type": "minecraft:height_range", "height": {
                        "type": "minecraft:uniform", "min_inclusive": {"absolute": low},
                        "max_inclusive": {"absolute": high}}},
                    {"type": "minecraft:biome"},
                ],
            })
            write(f"forge/biome_modifier/{name}.json", {
                "type": "forge:add_features",
                "biomes": biomes,
                "features": f"primordial:{name}",
                "step": "underground_ores",
            })
            print(f"{name}: {count} veins of {cfg['size']} per chunk, y {low}..{high}, {biomes}")


if __name__ == "__main__":
    build()
