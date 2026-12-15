"""Data for the early-game progression (no tree punching):

  leaves -> leaf + stick -> broom -> sweep gravel -> flint shard
  flint shard + stick -> flint knife -> cut grass -> plant fiber -> plant cord
  flint + stick + cord -> flint axe / pickaxe / shovel;  sticks + cord -> fire starter

Writes item models, names (en_us / pt_br) and recipes, and makes a log give 2 planks instead of 4.
(The vanilla wooden tools are removed in Java, event/RecipeRemovals.java: Forge overrides their
recipe files, so a data file can't turn them off.)

Run from anywhere: python3 tools/block_assets/build_progression.py
"""
import json
import os

ROOT = os.path.join(os.path.dirname(__file__), "..", "..", "src", "main", "resources")
ASSETS = os.path.join(ROOT, "assets", "primordial")
DATA = os.path.join(ROOT, "data")

# item: (model parent, en_us, pt_br)
ITEMS = {
    "plant_fiber": ("generated", "Plant Fiber", "Fibra Vegetal"),
    "plant_cord": ("generated", "Plant Cord", "Cordão de Fibra"),
    "flint_knife": ("handheld", "Flint Knife", "Faca de Sílex"),
    "flint_axe": ("handheld", "Flint Axe", "Machado de Sílex"),
    "flint_pickaxe": ("handheld", "Flint Pickaxe", "Picareta de Sílex"),
    "flint_shovel": ("handheld", "Flint Shovel", "Pá de Sílex"),
    "fire_starter": ("generated", "Fire Starter", "Acendedor de Fogo"),
    "boiled_water": ("generated", "Boiled Water", "Água Fervida"),
    "ochre_powder": ("generated", "Ochre Powder", "Pó de Ocre"),
    "totem_stone_shard": ("generated", "Totem Stone Shard", "Lasca de Pedra-Totem"),
    "flint_spear": ("handheld", "Flint Spear", "Lança de Sílex"),
    "sword_invisible": ("handheld", "Shadowless Blade", "Lâmina Sem-Sombra"),
}

# extra names: tooltips and the Thirst effect
EXTRA_NAMES = {
    "item.primordial.boiled_water.hint": ("Safe to drink", "Pode beber sem medo"),
    "effect.primordial.thirst": ("Thirst", "Sede"),
    "item.primordial.ochre_powder.hint": ("Right click: war paint, +damage and +speed for 3 min",
                                          "Clique direito: pintura de guerra, +dano e +velocidade por 3 min"),
    "effect.primordial.war_paint": ("War Paint", "Pintura de Guerra"),
    "entity.primordial.thrown_spear": ("Flint Spear", "Lança de Sílex"),
    "item.primordial.totem_stone_shard.hint": ("A shard of the Giants' power, chipped from carved stones",
                                               "Fragmento do poder dos Gigantes, lascado das pedras entalhadas"),
}

# a water bottle (the potion item with Potion: water) boiled on a campfire or in a furnace
WATER_BOTTLE = {"type": "forge:partial_nbt", "item": "minecraft:potion", "nbt": {"Potion": "minecraft:water"}}

F, S, C = {"item": "primordial:flint_shard"}, {"item": "minecraft:stick"}, {"item": "primordial:plant_cord"}
RECIPES = {
    "plant_cord": {"type": "minecraft:crafting_shapeless", "category": "misc",
                   "ingredients": [{"item": "primordial:plant_fiber"}] * 3,
                   "result": {"item": "primordial:plant_cord"}},
    "flint_knife": {"type": "minecraft:crafting_shapeless", "category": "equipment",
                    "ingredients": [F, S], "result": {"item": "primordial:flint_knife"}},
    "flint_axe": {"type": "minecraft:crafting_shaped", "category": "equipment",
                  "pattern": ["FC", "S "], "key": {"F": F, "C": C, "S": S},
                  "result": {"item": "primordial:flint_axe"}},
    "flint_pickaxe": {"type": "minecraft:crafting_shaped", "category": "equipment",
                      "pattern": ["FCF", " S "], "key": {"F": F, "C": C, "S": S},
                      "result": {"item": "primordial:flint_pickaxe"}},
    "flint_shovel": {"type": "minecraft:crafting_shaped", "category": "equipment",
                     "pattern": ["F", "C", "S"], "key": {"F": F, "C": C, "S": S},
                     "result": {"item": "primordial:flint_shovel"}},
    "fire_starter": {"type": "minecraft:crafting_shapeless", "category": "equipment",
                     "ingredients": [S, S, C], "result": {"item": "primordial:fire_starter"}},
    "boiled_water_campfire": {"type": "minecraft:campfire_cooking", "category": "misc", "ingredient": WATER_BOTTLE,
                              "result": "primordial:boiled_water", "experience": 0.1, "cookingtime": 400},
    "ochre_powder_from_smelting": {"type": "minecraft:smelting", "category": "misc",
                                   "ingredient": [{"item": "primordial:ochre_ore"}, {"item": "primordial:deepslate_ochre_ore"}],
                                   "result": "primordial:ochre_powder", "experience": 0.2, "cookingtime": 200},
    "orange_dye_from_ochre": {"type": "minecraft:crafting_shapeless", "category": "misc", "group": "orange_dye",
                              "ingredients": [{"item": "primordial:ochre_powder"}],
                              "result": {"item": "minecraft:orange_dye"}},
    # the Shadowless Blade: a sword with a cross guard, made of four Totem Stone Shards on a stick
    # throwing spear: flint tip, cord binding, two sticks for a long shaft
    "flint_spear": {"type": "minecraft:crafting_shaped", "category": "equipment",
                    "pattern": ["  F", "CS ", "S  "], "key": {"F": F, "C": C, "S": S},
                    "result": {"item": "primordial:flint_spear"}},
    "shadowless_blade": {"type": "minecraft:crafting_shaped", "category": "equipment",
                         "pattern": [" T ", "TTT", " S "], "key": {"T": {"item": "primordial:totem_stone_shard"}, "S": S},
                         "result": {"item": "primordial:sword_invisible"}},
    "boiled_water_smelting": {"type": "minecraft:smelting", "category": "misc", "ingredient": WATER_BOTTLE,
                              "result": "primordial:boiled_water", "experience": 0.1, "cookingtime": 200},
}

# vanilla planks recipe -> log tag
PLANKS = {
    "oak_planks": "oak_logs", "spruce_planks": "spruce_logs", "birch_planks": "birch_logs",
    "jungle_planks": "jungle_logs", "acacia_planks": "acacia_logs", "dark_oak_planks": "dark_oak_logs",
    "mangrove_planks": "mangrove_logs", "cherry_planks": "cherry_logs",
    "crimson_planks": "crimson_stems", "warped_planks": "warped_stems",
}
PLANKS_PER_LOG = 2


def write(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write("\n")


def build():
    for name, (parent, _, _) in ITEMS.items():
        write(os.path.join(ASSETS, "models", "item", f"{name}.json"),
              {"parent": f"minecraft:item/{parent}", "textures": {"layer0": f"primordial:item/{name}"}})
    for lang, idx in (("en_us", 1), ("pt_br", 2)):
        path = os.path.join(ASSETS, "lang", f"{lang}.json")
        with open(path, encoding="utf-8") as f:
            names = json.load(f)
        names.update({f"item.primordial.{n}": v[idx] for n, v in ITEMS.items()})
        names.update({k: v[idx - 1] for k, v in EXTRA_NAMES.items()})
        write(path, names)

    for name, recipe in RECIPES.items():
        write(os.path.join(DATA, "primordial", "recipes", f"{name}.json"), recipe)

    for planks, logs in PLANKS.items():
        write(os.path.join(DATA, "minecraft", "recipes", f"{planks}.json"), {
            "type": "minecraft:crafting_shapeless", "category": "building", "group": "planks",
            "ingredients": [{"tag": f"minecraft:{logs}"}],
            "result": {"item": f"minecraft:{planks}", "count": PLANKS_PER_LOG},
        })
    print(f"{len(ITEMS)} items, {len(RECIPES)} recipes, "
          f"{len(PLANKS)} planks recipes at {PLANKS_PER_LOG} per log")


if __name__ == "__main__":
    build()
