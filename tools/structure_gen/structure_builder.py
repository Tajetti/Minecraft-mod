"""High-level builder for Minecraft structure .nbt files.

Usage:
    s = StructureBuilder()
    s.add(0, 0, 0, "minecraft:campfire", {"lit": "true"})
    s.add_entity(2, 0, 2, "minecraft:villager")
    s.write("out.nbt")

Coordinates can be negative / centered anywhere; write() normalizes them so the
structure's bounding box starts at (0, 0, 0), as Minecraft expects.
"""
from nbt_writer import (
    TAG_BYTE, TAG_COMPOUND, TAG_DOUBLE, TAG_INT, TAG_LIST, TAG_STRING, write_nbt_file,
)

DATA_VERSION_1_20_1 = 3465


def byte(value):
    """Wrap a value to force it to be written as TAG_Byte (e.g. chest Slot/Count)."""
    return (TAG_BYTE, value)


class StructureBuilder:
    def __init__(self):
        self._blocks = {}  # (x, y, z) -> (name, properties dict or None, block_entity_nbt dict or None)
        self._entities = []  # list of (x, y, z, entity_id, extra_nbt dict or None)
        self._palette_index = {}  # (name, tuple(sorted(props))) -> index
        self._palette = []  # list of (name, properties dict or None)

    def add(self, x, y, z, name, properties=None, block_entity=None):
        """Place a block, overwriting whatever was at that position before.
        block_entity: optional dict of extra tags for a block entity (e.g. chest Items),
        as plain python values (str, int, or nested dicts/lists of the same)."""
        self._blocks[(x, y, z)] = (name, properties, block_entity)

    def add_entity(self, x, y, z, entity_id, extra_nbt=None):
        """Place an entity centered in the given block position."""
        self._entities.append((x, y, z, entity_id, extra_nbt))

    def remove(self, x, y, z):
        self._blocks.pop((x, y, z), None)

    def has_block(self, x, y, z):
        return (x, y, z) in self._blocks

    def get_block(self, x, y, z):
        """(name, properties) at a position, or None."""
        entry = self._blocks.get((x, y, z))
        return (entry[0], entry[1] or {}) if entry else None

    def positions(self):
        return list(self._blocks.keys())

    def export_blocks(self):
        """List of (x, y, z, name, properties) in the builder's own coordinates, for previews."""
        return [(x, y, z, name, properties or {})
                for (x, y, z), (name, properties, _) in self._blocks.items()]

    def _palette_id_for(self, name, properties):
        key = (name, tuple(sorted((properties or {}).items())))
        if key in self._palette_index:
            return self._palette_index[key]
        index = len(self._palette)
        self._palette_index[key] = index
        self._palette.append((name, properties))
        return index

    @staticmethod
    def _to_nbt_value(value):
        """Converts a plain python value (str/int/bool/list/dict) to a (tag_type, payload) tuple.
        A value that is already a (tag_type, payload) tuple (see byte()) is passed through as-is."""
        if isinstance(value, tuple) and len(value) == 2 and isinstance(value[0], int):
            return value
        if isinstance(value, bool):
            return (1, int(value))  # TAG_BYTE
        if isinstance(value, int):
            return (3, value)  # TAG_INT
        if isinstance(value, str):
            return (TAG_STRING, value)
        if isinstance(value, dict):
            return (TAG_COMPOUND, {k: StructureBuilder._to_nbt_value(v) for k, v in value.items()})
        if isinstance(value, list):
            if not value:
                return (TAG_LIST, (TAG_COMPOUND, []))
            converted = [StructureBuilder._to_nbt_value(v) for v in value]
            elem_type = converted[0][0]
            return (TAG_LIST, (elem_type, [v for _, v in converted]))
        raise TypeError(f"unsupported value type: {type(value)}")

    def write(self, path, data_version=DATA_VERSION_1_20_1):
        if not self._blocks:
            raise ValueError("no blocks added")

        xs = [p[0] for p in self._blocks] + [e[0] for e in self._entities]
        ys = [p[1] for p in self._blocks] + [e[1] for e in self._entities]
        zs = [p[2] for p in self._blocks] + [e[2] for e in self._entities]
        min_x, min_y, min_z = min(xs), min(ys), min(zs)
        size_x = max(xs) - min_x + 1
        size_y = max(ys) - min_y + 1
        size_z = max(zs) - min_z + 1

        blocks_list = []
        for (x, y, z), (name, properties, block_entity) in self._blocks.items():
            state = self._palette_id_for(name, properties)
            entry = {
                "pos": (TAG_LIST, (TAG_INT, [x - min_x, y - min_y, z - min_z])),
                "state": (TAG_INT, state),
            }
            if block_entity:
                entry["nbt"] = self._to_nbt_value(block_entity)
            blocks_list.append(entry)

        palette_list = []
        for name, properties in self._palette:
            entry = {"Name": (TAG_STRING, name)}
            if properties:
                entry["Properties"] = (TAG_COMPOUND, {
                    k: (TAG_STRING, str(v)) for k, v in properties.items()
                })
            palette_list.append(entry)

        entities_list = []
        for x, y, z, entity_id, extra_nbt in self._entities:
            entity_nbt = {"id": entity_id}
            if extra_nbt:
                entity_nbt.update(extra_nbt)
            entities_list.append({
                "pos": (TAG_LIST, (TAG_DOUBLE, [
                    float(x - min_x) + 0.5, float(y - min_y), float(z - min_z) + 0.5,
                ])),
                "blockPos": (TAG_LIST, (TAG_INT, [x - min_x, y - min_y, z - min_z])),
                "nbt": self._to_nbt_value(entity_nbt),
            })

        root = {
            "DataVersion": (TAG_INT, data_version),
            "size": (TAG_LIST, (TAG_INT, [size_x, size_y, size_z])),
            "entities": (TAG_LIST, (TAG_COMPOUND, entities_list)),
            "blocks": (TAG_LIST, (TAG_COMPOUND, blocks_list)),
            "palette": (TAG_LIST, (TAG_COMPOUND, palette_list)),
        }

        write_nbt_file(path, root)
        return size_x, size_y, size_z, len(blocks_list), len(palette_list), len(entities_list)
