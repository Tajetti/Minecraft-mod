"""Sanity checks for a village build script, without the game.

Rebuilds the village in memory and reports:
  - pieces (add_* calls) that overwrote blocks placed by another piece
  - ladders/vines without a block behind, cacti touching other blocks,
    carpets/lanterns without support, doors missing their upper half

Usage: python3 check_village.py build_desert_village
"""
import contextlib
import functools
import importlib
import io
import sys

from structure_builder import StructureBuilder

OFF = {"north": (0, -1), "south": (0, 1), "east": (1, 0), "west": (-1, 0)}
# pieces that are allowed to touch other pieces' cells on purpose
SHARED_OK = {"add_paths", "connect_fences", "fill_sand", "fill_ground", "fill_snow", "fill_grass",
             "fill_red_sand", "add_dirt_patches"}


def run(module_name):
    v = importlib.import_module(module_name)
    owner = {"current": None}
    placed_by = {}
    collisions = []
    builders = []

    orig_init = StructureBuilder.__init__
    orig_add = StructureBuilder.add

    def init(self):
        orig_init(self)
        builders.append(self)

    def add(self, x, y, z, name, properties=None, block_entity=None):
        who = owner["current"]
        prev = placed_by.get((x, y, z))
        if prev and who and prev != who and who not in SHARED_OK and prev not in SHARED_OK:
            collisions.append((who, prev, (x, y, z), name))
        if who:
            placed_by[(x, y, z)] = who
        return orig_add(self, x, y, z, name, properties, block_entity)

    def tracked(fn, label):
        @functools.wraps(fn)
        def wrapper(*args, **kwargs):
            outer = owner["current"]
            if outer is None:  # only the outermost piece owns the blocks
                owner["current"] = label if label in SHARED_OK else f"{label}{tuple(args[1:3])}"
            try:
                return fn(*args, **kwargs)
            finally:
                owner["current"] = outer
        return wrapper

    for attr in dir(v):
        if attr.startswith(("add_", "fill_")) or attr == "connect_fences":
            setattr(v, attr, tracked(getattr(v, attr), attr))

    StructureBuilder.__init__ = init
    StructureBuilder.add = add
    StructureBuilder.write = lambda self, *a, **k: (0,) * 6
    v.write_preview = lambda *a, **k: None
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            v.build()
    finally:
        StructureBuilder.__init__ = orig_init
        StructureBuilder.add = orig_add

    s = builders[0]

    def get(x, y, z):
        b = s.get_block(x, y, z)
        return b[0].split(":")[1] if b else None

    problems = []
    for (x, y, z) in s.positions():
        name, props = s.get_block(x, y, z)
        n = name.split(":")[1]
        if n == "ladder":
            dx, dz = OFF[props["facing"]]
            if get(x - dx, y, z - dz) is None:
                problems.append(f"escada de mão sem apoio em {(x, y, z)}")
        if n == "vine":
            for side, (dx, dz) in OFF.items():
                if props.get(side) == "true" and get(x + dx, y, z + dz) is None:
                    problems.append(f"cipó sem apoio em {(x, y, z)}")
        if n == "cactus":
            if any(get(x + dx, y, z + dz) not in (None, "dead_bush", "grass") for dx, dz in OFF.values()):
                problems.append(f"cacto encostado em algo em {(x, y, z)}")
        if n.endswith("_carpet") and get(x, y - 1, z) is None:
            problems.append(f"tapete flutuando em {(x, y, z)}")
        if n == "lantern":
            below_or_above = get(x, y + 1, z) if props.get("hanging") == "true" else get(x, y - 1, z)
            if below_or_above is None:
                problems.append(f"lanterna sem apoio em {(x, y, z)}")
        if n.endswith("_door") and props.get("half") == "lower" and not (get(x, y + 1, z) or "").endswith("_door"):
            problems.append(f"porta sem a metade de cima em {(x, y, z)}")

    # a build script can declare overlaps it does on purpose, as (piece, piece) function names
    allowed = getattr(v, "CHECK_ALLOWED_OVERLAPS", set())
    seen = set()
    for who, prev, pos, name in collisions:
        key = (who, prev)
        if (who.split("(")[0], prev.split("(")[0]) in allowed:
            continue
        if key in seen:
            continue
        seen.add(key)
        count = sum(1 for c in collisions if (c[0], c[1]) == key)
        problems.append(f"{who} sobrescreveu {count} bloco(s) de {prev}, ex.: {pos} -> {name}")

    print("\n".join(problems) if problems else "nenhum problema encontrado")
    return problems


if __name__ == "__main__":
    sys.exit(1 if run(sys.argv[1] if len(sys.argv) > 1 else "build_desert_village") else 0)
