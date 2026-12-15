"""Pieces shared by the village generators: rotated local frames, common block
states, container loot and fence connections."""
from structure_builder import byte

DIRS = ["north", "east", "south", "west"]
ROT_FOR_DOOR = {"north": 0, "east": 1, "south": 2, "west": 3}

SOLID_HINTS = ("planks", "_log", "terracotta", "bricks", "hay_block", "cobblestone", "mud", "sandstone")

SLAB = {"type": "bottom", "waterlogged": "false"}
CAMPFIRE = {"facing": "north", "lit": "true", "signal_fire": "false", "waterlogged": "false"}


def stairs(facing):
    return {"facing": facing, "half": "bottom", "shape": "straight", "waterlogged": "false"}


class Local:
    """Places blocks in a local frame (door/front facing local north = -z),
    rotated a number of quarter turns clockwise around (ox, oz)."""

    def __init__(self, s, ox, oz, rot):
        self.s, self.ox, self.oz, self.rot = s, ox, oz, rot

    def pos(self, lx, lz):
        x, z = lx, lz
        for _ in range(self.rot):
            x, z = -z, x
        return self.ox + x, self.oz + z

    def _props(self, props):
        if not props:
            return props
        out = dict(props)
        if out.get("facing") in DIRS:
            out["facing"] = DIRS[(DIRS.index(out["facing"]) + self.rot) % 4]
        if self.rot % 2 == 1 and out.get("axis") in ("x", "z"):
            out["axis"] = "z" if out["axis"] == "x" else "x"
        if "rotation" in out:
            out["rotation"] = str((int(out["rotation"]) + 4 * self.rot) % 16)
        sides = {d: out.pop(d) for d in DIRS if d in out}  # vines, fences: one flag per side
        for d, value in sides.items():
            out[DIRS[(DIRS.index(d) + self.rot) % 4]] = value
        return out

    def add(self, lx, y, lz, name, props=None, block_entity=None):
        x, z = self.pos(lx, lz)
        self.s.add(x, y, z, name, self._props(props), block_entity)

    def remove(self, lx, y, lz):
        x, z = self.pos(lx, lz)
        self.s.remove(x, y, z)

    def add_if_free(self, lx, y, lz, name, props=None, block_entity=None):
        x, z = self.pos(lx, lz)
        if not self.s.has_block(x, y, z):
            self.s.add(x, y, z, name, self._props(props), block_entity)


def _stack(item_id, count, tag=None):
    stack = {"id": item_id, "Count": byte(count)}
    if tag:
        stack["tag"] = tag
    return stack


def container_loot(rng, block_entity_id, recipe, loot, named_relics=None, named_relic=None):
    """Draws items per category of `loot` following `recipe` (list of (category, amount)),
    plus an optional renamed relic, spread over random slots of a 27-slot container.
    loot: {category: [(item id, (min, max) count, item tag or None), ...]}
    named_relics: {key: (item id, display name)}"""
    stacks = []
    for category, amount in recipe:
        for item_id, (lo, hi), tag in rng.sample(loot[category], amount):
            stacks.append(_stack(item_id, rng.randint(lo, hi), tag))
    if named_relic:
        item_id, name = named_relics[named_relic]
        stacks.append(_stack(item_id, 1, {"display": {"Name": '{"text":"%s","italic":false}' % name}}))
    slots = rng.sample(range(27), len(stacks))
    for slot, stack in zip(slots, stacks):
        stack["Slot"] = byte(slot)
    return {"id": block_entity_id, "Items": sorted(stacks, key=lambda st: st["Slot"][1])}


def connect_fences(s, solid_hints=SOLID_HINTS):
    """Set fence connection properties from their neighbors, like the game would."""
    offsets = {"north": (0, -1), "south": (0, 1), "east": (1, 0), "west": (-1, 0)}
    for x, y, z in s.positions():
        name, props = s.get_block(x, y, z)
        if not name.endswith("_fence"):
            continue
        new_props = {"waterlogged": "false"}
        for direction, (dx, dz) in offsets.items():
            neighbor = s.get_block(x + dx, y, z + dz)
            connects = False
            if neighbor:
                n = neighbor[0]
                connects = n.endswith("_fence") or n.endswith("_fence_gate") or any(h in n for h in solid_hints)
            new_props[direction] = "true" if connects else "false"
        s.add(x, y, z, name, new_props)


def add_spear_racks(s, candidates):
    """Two spear racks side by side at the first candidate (x, z, facing) whose two cells and the
    cells in front/behind are free; racks run along x for north/south facing, along z otherwise."""
    for x, z, facing in candidates:
        along_x = facing in ("north", "south")
        cells = [(x, z), (x + 1, z)] if along_x else [(x, z), (x, z + 1)]
        around = [(cx + dx, cz + dz) for cx, cz in cells for dx, dz in
                  (((0, 1), (0, -1)) if along_x else ((1, 0), (-1, 0)))]
        if all(not s.has_block(cx, y, cz) for cx, cz in cells for y in (1, 2)) and \
                all(not s.has_block(cx, 1, cz) for cx, cz in around):
            for cx, cz in cells:
                s.add(cx, 1, cz, "primordial:spear_rack", {"facing": facing})
            return (x, z)
    return None
