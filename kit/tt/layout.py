"""A cell's full layout hierarchy from Undine's per-cell files (review T2 findings 2, 5, 10).

Undine stores one OASIS file per cell (libs/<lib>/<cell>/<cell>.oas, undine/layouts/layoutstore.py): the cells it
instantiates are in it as ghost cells, by name only. Reading that file alone gives the cell's own shapes and empty
boxes for its children, so a picture, an XOR or a bounding box of it misses everything below. `load` reads the cell's
file and then, as long as ghost cells are left, each ghost's own file from the search folders (the cell's library
first, then the project's other libraries, then the locked dependencies .undine/deps/<package>/), until the hierarchy
is complete. Needs KLayout's Python module (klayout.db, in Undine's environment).
"""
from __future__ import annotations

from pathlib import Path

EXTS = (".oas", ".gds")


def _encode(cell: str) -> str:
    try:
        from undine.store import cellpath
        return cellpath.encode(cell)
    except Exception:                       # noqa: BLE001 - outside Undine's environment: plain names
        return cell


def cell_file(lib_dir: Path, cell: str) -> Path | None:
    """lib_dir/<cell>/<cell>.oas (or .gds), None when the library has no layout of it."""
    enc = _encode(cell)
    for ext in EXTS:
        f = Path(lib_dir) / enc / f"{enc}{ext}"
        if f.is_file():
            return f
    return None


def search_dirs(project_dir: Path, first: Path | None = None) -> list[Path]:
    """`first` (a library folder), then the project's libraries, then its locked dependencies."""
    project_dir = Path(project_dir)
    out = [Path(first)] if first else []
    for base in (project_dir / "libs", project_dir / ".undine" / "deps"):
        if base.is_dir():
            out += [d for d in sorted(base.iterdir()) if d.is_dir() and d not in out]
    return out


def ghosts(ly) -> list[str]:
    return sorted(c.name for c in ly.each_cell() if c.is_ghost_cell())


def resolve(ly, dirs: list[Path], found: dict | None = None) -> list[str]:
    """Reads the file of every ghost cell of `ly` from the first folder in `dirs` that has it, repeatedly; returns
    the ghost cells no folder has (left empty). found: filled with {cell: the file it was read from}."""
    tried: set[str] = set()
    while True:
        todo = [g for g in ghosts(ly) if g not in tried]
        if not todo:
            return ghosts(ly)
        for name in todo:
            tried.add(name)
            for d in dirs:
                f = cell_file(d, name)
                if f is not None:
                    ly.read(str(f))
                    if found is not None:
                        found[name] = f
                    break


def load(path: Path, dirs: list[Path], found: dict | None = None):
    """(layout, missing ghost cells) of the file `path` with its hierarchy resolved from `dirs` (found: as resolve)."""
    import klayout.db as kdb
    ly = kdb.Layout()
    ly.read(str(path))
    return ly, resolve(ly, dirs, found)


def load_library(lib_dir: Path, dirs: list[Path]):
    """(layout, missing) of every cell file of a library read into one layout (as Undine does), the cells still
    missing then taken from `dirs` (the package cells a library places without a copy)."""
    import klayout.db as kdb
    ly = kdb.Layout()
    for f in sorted(Path(lib_dir).glob("*/*.oas")):
        if f.stem == f.parent.name:
            ly.read(str(f))
    return ly, resolve(ly, dirs)


def levels_with_shapes(ly, cell) -> int:
    """How many distinct cells below and including `cell` hold shapes of their own (1 = only the top: the
    children were not resolved)."""
    n = 0
    for ci in [cell.cell_index()] + list(cell.called_cells()):
        c = ly.cell(ci)
        if any(not c.shapes(li).is_empty() for li in ly.layer_indexes()):
            n += 1
    return n
