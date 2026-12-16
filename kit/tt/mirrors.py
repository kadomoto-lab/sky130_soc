"""`mirrors`: the tile library's package copies against the locked packages (kit/tools/check_mirrors.py)."""
from __future__ import annotations

import sys
from pathlib import Path

from kit.tt import pins as tp


def run(tile_path) -> int:
    tile = tp.load(tile_path)
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
    import check_mirrors                     # noqa: E402 - a tool script, importable
    return check_mirrors.main([str(tile.lib_dir), "--project", str(tile.project_dir)])
