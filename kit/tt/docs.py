"""`docs`: the info.md pin table (kit block tt-pins inside the design's info.md) and the free-pin table."""
from __future__ import annotations

from kit.tt import files, gen, pins as tp


def run(tile_path) -> str:
    tile = tp.load(tile_path)
    info = tile.lib_dir / (tile.info.get("datasheet") or "info.md")
    seeded = files.seed(info, gen.info_skeleton(tile))
    changed = gen.info_update(tile, info, gen._gen_name(tile))
    state = "seeded" if seeded else ("updated" if changed else "unchanged")
    return (f"{info.relative_to(tile.project_dir)}: pin table {state}\n\n{tp.info_md_table(tile)}\n"
            f"free pins:\n{tp.free_pin_table(tile)}")
