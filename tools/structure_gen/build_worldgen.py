"""Generates the worldgen data that makes the villages and the ruins spawn naturally in the world.

For each village / ruin it writes, under src/main/resources/data/primordial/:
  - tags/worldgen/biome/has_structure/<village>.json   biomes where it can appear
  - worldgen/template_pool/<village>/start.json        the single .nbt piece
  - worldgen/structure/<village>.json                   the structure (jigsaw, flattens the terrain)
  - worldgen/structure_set/<village>.json               how often it appears

Run: python3 build_worldgen.py
Test in game (new world): /locate structure primordial:<village>
"""
import json
import os

HERE = os.path.dirname(__file__)
DATA = os.path.join(HERE, "..", "..", "src", "main", "resources", "data", "primordial")

# same frequency as vanilla villages: one attempt every SPACING chunks (16 blocks each), at least
# SEPARATION chunks apart
SPACING = 34
SEPARATION = 8
# keeps the tribal villages this many chunks away from vanilla villages
VANILLA_VILLAGE_DISTANCE = 6

VILLAGES = {
    "tribal_village": {
        "salt": 74125601,
        "biomes": ["minecraft:jungle", "minecraft:sparse_jungle", "minecraft:bamboo_jungle"],
    },
    "desert_village": {
        "salt": 74125602,
        "biomes": ["minecraft:desert"],
    },
    "snow_village": {
        "salt": 74125603,
        "biomes": ["minecraft:snowy_plains", "minecraft:snowy_taiga", "minecraft:grove"],
    },
    "savanna_village": {
        "salt": 74125604,
        "biomes": ["minecraft:savanna", "minecraft:savanna_plateau"],
    },
    "mesa_village": {
        "salt": 74125605,
        "biomes": ["minecraft:badlands", "minecraft:wooded_badlands"],
    },
}

# the small ruins are much more common: each kind is attempted every RUIN_SPACING chunks (~320 blocks)
# in its biomes, and different kinds overlap in many biomes
RUIN_SPACING = 20
RUIN_SEPARATION = 8

RUINS = {
    "ruin_menhir_circle": {
        "salt": 74125611,
        "biomes": ["minecraft:plains", "minecraft:sunflower_plains", "minecraft:meadow", "minecraft:savanna",
                   "minecraft:taiga"],
    },
    "ruin_bone_pile": {
        "salt": 74125612,
        "biomes": ["minecraft:desert", "minecraft:badlands", "minecraft:wooded_badlands", "minecraft:savanna"],
    },
    "ruin_abandoned_campfire": {
        "salt": 74125613,
        "biomes": ["minecraft:plains", "minecraft:forest", "minecraft:birch_forest", "minecraft:flower_forest",
                   "minecraft:taiga", "minecraft:snowy_taiga", "minecraft:snowy_plains", "minecraft:savanna",
                   "minecraft:meadow", "minecraft:sparse_jungle"],
    },
    "ruin_hunter_camp": {
        "salt": 74125614,
        "biomes": ["minecraft:forest", "minecraft:birch_forest", "minecraft:dark_forest", "minecraft:taiga",
                   "minecraft:old_growth_spruce_taiga", "minecraft:old_growth_pine_taiga", "minecraft:savanna"],
    },
    "ruin_cave_painting": {
        "salt": 74125615,
        "biomes": ["minecraft:windswept_hills", "minecraft:windswept_gravelly_hills", "minecraft:windswept_forest",
                   "minecraft:meadow", "minecraft:stony_peaks"],
    },
}


def write(rel_path, data):
    path = os.path.join(DATA, rel_path)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write("\n")
    return path


def build():
    structures = [(n, c, SPACING, SEPARATION) for n, c in VILLAGES.items()]
    structures += [(n, c, RUIN_SPACING, RUIN_SEPARATION) for n, c in RUINS.items()]
    for name, cfg, spacing, separation in structures:
        write(f"tags/worldgen/biome/has_structure/{name}.json", {
            "replace": False,
            "values": cfg["biomes"],
        })
        write(f"worldgen/template_pool/{name}/start.json", {
            "fallback": "minecraft:empty",
            "elements": [{
                "weight": 1,
                "element": {
                    "element_type": "minecraft:single_pool_element",
                    "location": f"primordial:{name}",
                    "projection": "rigid",
                    "processors": "minecraft:empty",
                },
            }],
        })
        write(f"worldgen/structure/{name}.json", {
            # primordial:dry_land (DryLandStructure.java): placed like a vanilla village, but never with
            # its center under water and never with its floor below sea level
            "type": "primordial:dry_land",
            "biomes": f"#primordial:has_structure/{name}",
            "step": "surface_structures",
            "spawn_overrides": {},
            # fills the ground under the village and cuts the terrain inside it, like vanilla villages
            "terrain_adaptation": "beard_thin",
            "start_pool": f"primordial:{name}/start",
        })
        write(f"worldgen/structure_set/{name}.json", {
            "structures": [{"structure": f"primordial:{name}", "weight": 1}],
            "placement": {
                "type": "minecraft:random_spread",
                "spacing": spacing,
                "separation": separation,
                "salt": cfg["salt"],
                "exclusion_zone": {"other_set": "minecraft:villages", "chunk_count": VANILLA_VILLAGE_DISTANCE},
            },
        })
        print(f"{name}: {', '.join(b.split(':')[1] for b in cfg['biomes'])}")


if __name__ == "__main__":
    build()
