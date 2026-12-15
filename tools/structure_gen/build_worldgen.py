"""Generates the worldgen data that makes the villages spawn naturally in the world.

For each village it writes, under src/main/resources/data/primordial/:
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

# one village roughly every SPACING chunks (16 blocks each) in its biomes; 44 chunks ~ 700 blocks
SPACING = 44
SEPARATION = 20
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
        "biomes": ["minecraft:snowy_plains", "minecraft:snowy_taiga", "minecraft:taiga"],
    },
    "savanna_village": {
        "salt": 74125604,
        "biomes": ["minecraft:savanna", "minecraft:savanna_plateau", "minecraft:windswept_savanna"],
    },
    "mesa_village": {
        "salt": 74125605,
        "biomes": ["minecraft:badlands", "minecraft:wooded_badlands", "minecraft:eroded_badlands"],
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
    for name, cfg in VILLAGES.items():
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
            "type": "minecraft:jigsaw",
            "biomes": f"#primordial:has_structure/{name}",
            "step": "surface_structures",
            "spawn_overrides": {},
            # fills the ground under the village and cuts the terrain inside it, like vanilla villages
            "terrain_adaptation": "beard_thin",
            "start_pool": f"primordial:{name}/start",
            "size": 1,
            # the template's y=0 is the ground layer: it replaces the top block of the terrain
            "start_height": {"absolute": -1},
            "project_start_to_heightmap": "WORLD_SURFACE_WG",
            "max_distance_from_center": 80,
            "use_expansion_hack": False,
        })
        write(f"worldgen/structure_set/{name}.json", {
            "structures": [{"structure": f"primordial:{name}", "weight": 1}],
            "placement": {
                "type": "minecraft:random_spread",
                "spacing": SPACING,
                "separation": SEPARATION,
                "salt": cfg["salt"],
                "exclusion_zone": {"other_set": "minecraft:villages", "chunk_count": VANILLA_VILLAGE_DISTANCE},
            },
        })
        print(f"{name}: {', '.join(b.split(':')[1] for b in cfg['biomes'])}")


if __name__ == "__main__":
    build()
