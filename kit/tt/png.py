"""`png`: a picture of the tile's layout for the docs (kit/tools/render_layout_png.py in KLayout, -zz).

The top cell's .oas holds its children as ghost cells (Undine's per-cell files), so the picture is made from the
whole hierarchy: kit/tt/layout.py reads every child's file (the library, the project's libraries, the locked
packages) into one layout, written to a temporary OASIS file that KLayout renders. A child no folder has is named in
the output (it would show as an empty box)."""
from __future__ import annotations

import glob
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

from kit.params import KitError
from kit.tt import layout as tl
from kit.tt import pins as tp


def lyp() -> str | None:
    """The sky130A .lyp of the PDK Undine uses (PDK_ROOT, else ciel's default root)."""
    roots = [os.environ.get("PDK_ROOT", ""), str(Path.home() / ".ciel")]
    for r in roots:
        if r:
            hits = sorted(glob.glob(f"{r}/**/sky130A/libs.tech/klayout/tech/sky130A.lyp", recursive=True))
            if hits:
                return hits[-1]
    return None


def full_hierarchy(tile, out: Path) -> list[str]:
    """Writes the tile's top cell with its whole hierarchy to `out` (OASIS); returns the cells still missing."""
    src = tl.cell_file(tile.lib_dir, tile.cell)
    if src is None:
        raise KitError(f"libs/{tile.lib}/{tile.cell}/{tile.cell}.oas: no layout yet")
    ly, missing = tl.load(src, tl.search_dirs(tile.project_dir, tile.lib_dir))
    top = ly.cell(tile.cell)
    if top is None:
        raise KitError(f"{src}: no cell {tile.cell}")
    ly.write(str(out))
    return missing


def run(tile_path, out: str | None = None) -> str:
    tile = tp.load(tile_path)
    png = Path(out) if out else tile.lib_dir / "docs" / f"{tile.cell}_layout.png"
    png.parent.mkdir(parents=True, exist_ok=True)
    klayout = shutil.which("klayout")
    if not klayout:
        raise KitError("klayout is not on PATH (it is in the undine-eda image and on the server host)")
    script = Path(__file__).resolve().parents[1] / "tools" / "render_layout_png.py"
    with tempfile.TemporaryDirectory(prefix="kit-tt-png-") as tmp:
        src = Path(tmp) / f"{tile.cell}.oas"
        missing = full_hierarchy(tile, src)
        cmd = [klayout, "-zz", "-rd", f"gds={src}", "-rd", f"png={png}", "-rd", f"cell={tile.cell}",
               "-rd", "hide=235/4"]
        if lyp():
            cmd += ["-rd", f"lyp={lyp()}"]
        r = subprocess.run(cmd + ["-r", str(script)], capture_output=True, text=True)
    if r.returncode != 0 or not png.is_file():
        raise KitError(f"render_layout_png failed: {(r.stderr or r.stdout)[-800:]}")
    note = f" (cells with no layout file anywhere, drawn empty: {', '.join(missing)})" if missing else ""
    return f"{png}{note}"
