"""Structural checks for sfnt font files used by artifact scanners."""
from __future__ import annotations


SFNT_SIGNATURES = {b"\x00\x01\x00\x00", b"OTTO", b"true", b"typ1"}
REQUIRED_TABLES = {b"head", b"hhea", b"maxp", b"cmap", b"name", b"hmtx", b"post"}


def _table_checksum(table: bytes, tag: bytes) -> int:
    if tag == b"head" and len(table) >= 12:
        table = table[:8] + b"\0\0\0\0" + table[12:]
    padded = table + b"\0" * ((-len(table)) % 4)
    return sum(int.from_bytes(padded[index:index + 4], "big") for index in range(0, len(padded), 4)) & 0xFFFFFFFF


def is_valid_sfnt_font(data: bytes) -> bool:
    if len(data) < 12 or data[:4] not in SFNT_SIGNATURES:
        return False

    table_count = int.from_bytes(data[4:6], "big")
    directory_end = 12 + table_count * 16
    if not table_count or directory_end > len(data):
        return False

    tables: dict[bytes, bytes] = {}
    ranges: list[tuple[int, int]] = []
    for index in range(table_count):
        record = 12 + index * 16
        tag = data[record:record + 4]
        checksum = int.from_bytes(data[record + 4:record + 8], "big")
        offset = int.from_bytes(data[record + 8:record + 12], "big")
        length = int.from_bytes(data[record + 12:record + 16], "big")
        end = offset + length
        if (
            len(tag) != 4
            or any(byte < 0x20 or byte > 0x7E for byte in tag)
            or tag in tables
            or offset < directory_end
            or offset % 4
            or not length
            or end > len(data)
        ):
            return False
        table = data[offset:end]
        if _table_checksum(table, tag) != checksum:
            return False
        tables[tag] = table
        ranges.append((offset, end))

    if not REQUIRED_TABLES.issubset(tables):
        return False
    for left, right in zip(sorted(ranges), sorted(ranges)[1:]):
        if left[1] > right[0]:
            return False

    head = tables[b"head"]
    hhea = tables[b"hhea"]
    maxp = tables[b"maxp"]
    cmap = tables[b"cmap"]
    name = tables[b"name"]
    hmtx = tables[b"hmtx"]
    if len(head) < 54 or len(hhea) < 36 or len(maxp) < 6 or len(cmap) < 4 or len(name) < 6:
        return False

    units_per_em = int.from_bytes(head[18:20], "big")
    glyph_count = int.from_bytes(maxp[4:6], "big")
    metric_count = int.from_bytes(hhea[34:36], "big")
    name_format = int.from_bytes(name[:2], "big")
    name_count = int.from_bytes(name[2:4], "big")
    name_strings = int.from_bytes(name[4:6], "big")
    if not 16 <= units_per_em <= 16384 or not glyph_count or not 1 <= metric_count <= glyph_count:
        return False
    if name_format not in {0, 1} or 6 + name_count * 12 > len(name) or name_strings > len(name):
        return False
    if len(hmtx) < metric_count * 4 + (glyph_count - metric_count) * 2:
        return False

    cmap_count = int.from_bytes(cmap[2:4], "big")
    if not cmap_count or 4 + cmap_count * 8 > len(cmap):
        return False
    for index in range(cmap_count):
        record = 4 + index * 8
        subtable_offset = int.from_bytes(cmap[record + 4:record + 8], "big")
        if subtable_offset + 2 > len(cmap):
            return False

    if data[:4] == b"OTTO":
        cff = tables.get(b"CFF ") or tables.get(b"CFF2")
        if cff is None or len(cff) < 4 or cff[0] not in {1, 2} or cff[2] < 4 or cff[2] > len(cff):
            return False
    else:
        loca = tables.get(b"loca")
        glyf = tables.get(b"glyf")
        if loca is None or glyf is None:
            return False
        loca_format = int.from_bytes(head[50:52], "big", signed=True)
        if loca_format not in {0, 1}:
            return False
        entry_size = 2 if loca_format == 0 else 4
        if len(loca) < (glyph_count + 1) * entry_size:
            return False
        previous = 0
        for index in range(glyph_count + 1):
            start = index * entry_size
            offset = int.from_bytes(loca[start:start + entry_size], "big")
            if loca_format == 0:
                offset *= 2
            if offset < previous or offset > len(glyf):
                return False
            previous = offset
    return True
