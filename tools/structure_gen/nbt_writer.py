"""Minimal NBT writer/reader, just enough to produce Minecraft .nbt structure files.

No external dependencies. Values are represented as (tag_type, payload) tuples;
a TAG_Compound payload is a dict of name -> (tag_type, payload).
"""
import gzip
import struct

TAG_END = 0
TAG_BYTE = 1
TAG_SHORT = 2
TAG_INT = 3
TAG_LONG = 4
TAG_FLOAT = 5
TAG_DOUBLE = 6
TAG_BYTE_ARRAY = 7
TAG_STRING = 8
TAG_LIST = 9
TAG_COMPOUND = 10
TAG_INT_ARRAY = 11
TAG_LONG_ARRAY = 12


def _write_string(out, s):
    data = s.encode("utf-8")
    out.append(struct.pack(">H", len(data)))
    out.append(data)


def _write_payload(out, tag_type, value):
    if tag_type == TAG_BYTE:
        out.append(struct.pack(">b", value))
    elif tag_type == TAG_SHORT:
        out.append(struct.pack(">h", value))
    elif tag_type == TAG_INT:
        out.append(struct.pack(">i", value))
    elif tag_type == TAG_LONG:
        out.append(struct.pack(">q", value))
    elif tag_type == TAG_FLOAT:
        out.append(struct.pack(">f", value))
    elif tag_type == TAG_DOUBLE:
        out.append(struct.pack(">d", value))
    elif tag_type == TAG_STRING:
        _write_string(out, value)
    elif tag_type == TAG_LIST:
        elem_type, items = value
        out.append(struct.pack(">b", elem_type))
        out.append(struct.pack(">i", len(items)))
        for item in items:
            _write_payload(out, elem_type, item)
    elif tag_type == TAG_COMPOUND:
        for key, (vtype, vvalue) in value.items():
            out.append(struct.pack(">b", vtype))
            _write_string(out, key)
            _write_payload(out, vtype, vvalue)
        out.append(struct.pack(">b", TAG_END))
    elif tag_type == TAG_INT_ARRAY:
        out.append(struct.pack(">i", len(value)))
        for v in value:
            out.append(struct.pack(">i", v))
    elif tag_type == TAG_BYTE_ARRAY:
        out.append(struct.pack(">i", len(value)))
        for v in value:
            out.append(struct.pack(">b", v))
    else:
        raise ValueError(f"unsupported tag type {tag_type}")


def write_nbt_file(path, root_compound):
    """root_compound: dict of name -> (tag_type, payload), written as the unnamed root TAG_Compound."""
    out = []
    out.append(struct.pack(">b", TAG_COMPOUND))
    _write_string(out, "")
    _write_payload(out, TAG_COMPOUND, root_compound)
    data = b"".join(out)
    with gzip.open(path, "wb") as f:
        f.write(data)


# --- minimal reader, used only to sanity-check what we just wrote ---

def _read_string(buf, pos):
    (length,) = struct.unpack_from(">H", buf, pos)
    pos += 2
    s = buf[pos:pos + length].decode("utf-8")
    pos += length
    return s, pos


def _read_payload(buf, pos, tag_type):
    if tag_type == TAG_BYTE:
        (v,) = struct.unpack_from(">b", buf, pos)
        return v, pos + 1
    if tag_type == TAG_SHORT:
        (v,) = struct.unpack_from(">h", buf, pos)
        return v, pos + 2
    if tag_type == TAG_INT:
        (v,) = struct.unpack_from(">i", buf, pos)
        return v, pos + 4
    if tag_type == TAG_LONG:
        (v,) = struct.unpack_from(">q", buf, pos)
        return v, pos + 8
    if tag_type == TAG_FLOAT:
        (v,) = struct.unpack_from(">f", buf, pos)
        return v, pos + 4
    if tag_type == TAG_DOUBLE:
        (v,) = struct.unpack_from(">d", buf, pos)
        return v, pos + 8
    if tag_type == TAG_STRING:
        return _read_string(buf, pos)
    if tag_type == TAG_LIST:
        (elem_type,) = struct.unpack_from(">b", buf, pos)
        pos += 1
        (length,) = struct.unpack_from(">i", buf, pos)
        pos += 4
        items = []
        for _ in range(length):
            item, pos = _read_payload(buf, pos, elem_type)
            items.append(item)
        return (elem_type, items), pos
    if tag_type == TAG_COMPOUND:
        result = {}
        while True:
            (child_type,) = struct.unpack_from(">b", buf, pos)
            pos += 1
            if child_type == TAG_END:
                break
            name, pos = _read_string(buf, pos)
            value, pos = _read_payload(buf, pos, child_type)
            result[name] = (child_type, value)
        return result, pos
    if tag_type == TAG_INT_ARRAY:
        (length,) = struct.unpack_from(">i", buf, pos)
        pos += 4
        values = list(struct.unpack_from(f">{length}i", buf, pos))
        pos += 4 * length
        return values, pos
    if tag_type == TAG_BYTE_ARRAY:
        (length,) = struct.unpack_from(">i", buf, pos)
        pos += 4
        values = list(struct.unpack_from(f">{length}b", buf, pos))
        pos += length
        return values, pos
    raise ValueError(f"unsupported tag type {tag_type}")


def read_nbt_file(path):
    with gzip.open(path, "rb") as f:
        buf = f.read()
    pos = 0
    (root_type,) = struct.unpack_from(">b", buf, pos)
    pos += 1
    name, pos = _read_string(buf, pos)
    value, pos = _read_payload(buf, pos, root_type)
    assert pos == len(buf), f"trailing bytes: read {pos} of {len(buf)}"
    return name, value
