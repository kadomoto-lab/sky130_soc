"""`xor`: a cell of the project, or of a changeset's working copy (its preview), against a GDS / OASIS file, flattened.

    python -m kit.tt libs/<lib>/tile.yaml xor --against <gds> [--changeset ID] [--cell C] [--against-cell C]
                                              [--ignore 235/4,...]

For a migration: the layout a changeset proposes (prepare's, still open) against the one committed or published
before (tapeout/<top>/gds/<top>.gds, or REV:PATH of this repository, read with `git show`), before a person applies
it. Our side is the cell's file in libs/<lib>/ (the working copy's with --changeset: <root>/.changesets/<project>/<id>/
work/...), its ghost children resolved from that library, then the other libraries and the dependencies (.undine/deps)
of the same tree (kit/tt/layout.py): with --changeset only the working copy's, never the project's, so a cell the
preview lost or renamed is reported missing (FAIL) instead of being filled in from the project. The cells read from
a dependency package are listed (a note, not a failure). The other side's cell is --against-cell, else the file's only top cell, else
top_module, else the cell. Both are flattened through their whole hierarchy and XORed layer by layer (KLayout
Region, the finer database unit of the two); text labels are compared too (string and position). Cell names do not
matter (the export names the top top_module and prefixes its own sub-cells), only the geometry.

Pass: no XOR polygon and no label difference on any layer not in --ignore (exit 0); else exit 1, with the per-layer
counts and the bounding box of each layer's difference.

A working copy's files are what its last commit saved: Undine saves open layouts into the working copy when the
writer's MCP session ends (the kit closes its session when a step exits) or its lease lapses (120 s idle). Its
branch tip is printed with the result.
"""
from __future__ import annotations

import subprocess
import tempfile
from dataclasses import dataclass, field
from pathlib import Path

from kit.params import KitError
from kit.tt import layout as tl
from kit.tt import pins as tp


def parse_layers(text: str) -> set[tuple[int, int]]:
    out = set()
    for part in (text or "").replace(" ", "").split(","):
        if not part:
            continue
        try:
            a, b = part.split("/") if "/" in part else (part, "0")
            out.add((int(a), int(b)))
        except ValueError:
            raise KitError(f"--ignore {part!r}: layer/datatype, e.g. 235/4") from None
    return out


@dataclass
class Layer:
    layer: tuple[int, int]
    ours: int = 0
    theirs: int = 0
    xor: int = 0
    xor_area_um2: float = 0.0
    bbox: str = ""
    labels_ours: int = 0
    labels_theirs: int = 0
    labels_diff: list = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return self.xor == 0 and not self.labels_diff


@dataclass
class Report:
    ours: str
    theirs: str
    cell: str
    against_cell: str
    layers: list[Layer]
    ignored: list[str]
    missing: list[str]
    note: str = ""
    deps: list[str] = field(default_factory=list)
    where: str = "project"

    @property
    def ok(self) -> bool:
        return all(x.ok for x in self.layers) and not self.missing

    def text(self) -> str:
        lines = [f"xor {self.cell} ({self.ours})", f"  against {self.against_cell} ({self.theirs})"]
        if self.note:
            lines.append(f"  {self.note}")
        for x in self.layers:
            s = f"  {x.layer[0]}/{x.layer[1]}: polygons {x.ours} / {x.theirs}, xor {x.xor}"
            if x.xor:
                s += f" ({x.xor_area_um2:.6g} um2, bbox {x.bbox})"
            if x.labels_ours or x.labels_theirs:
                s += f"; labels {x.labels_ours} / {x.labels_theirs}"
                if x.labels_diff:
                    s += f", differing {len(x.labels_diff)}: {', '.join(x.labels_diff[:6])}"
            lines.append(s + ("" if x.ok else "  DIFFERS"))
        if self.ignored:
            lines.append(f"  ignored layers: {', '.join(self.ignored)}")
        if self.deps:
            lines.append(f"  cells read from dependency packages (.undine/deps of the {self.where}): "
                         f"{', '.join(self.deps)}")
        if self.missing:
            lines.append(f"  cells with no layout file in the {self.where} (drawn empty, so not compared): "
                         f"{', '.join(self.missing)}")
        bad = [f"{x.layer[0]}/{x.layer[1]}" for x in self.layers if not x.ok]
        lines.append("xor: PASS (empty on every layer)" if self.ok else
                     f"xor: FAIL ({len(bad)} layer(s) differ: {', '.join(bad)}"
                     + ("; missing cells" if self.missing else "") + ")")
        return "\n".join(lines) + "\n"


def _flat(ly, top, mag: float):
    """{(layer, datatype): (Region, [(text, x, y)])} of `top` flattened, scaled by mag into the common unit."""
    import klayout.db as kdb
    t = kdb.ICplxTrans(mag)
    out = {}
    for li in ly.layer_indexes():
        if top.bbox_per_layer(li).empty():
            continue
        info = ly.get_info(li)
        reg = kdb.Region(top.begin_shapes_rec(li))
        if mag != 1.0:
            reg = reg.transformed(t)
        labels = []
        it = top.begin_shapes_rec(li)
        while not it.at_end():
            sh = it.shape()
            if sh.is_text():
                tt = sh.text.transformed(it.trans())
                if mag != 1.0:
                    tt = tt.transformed(t)
                labels.append((tt.string, tt.x, tt.y))
            it.next()
        key = (info.layer, info.datatype)
        if key in out:                              # the same layer twice (a name differs): merge
            r0, l0 = out[key]
            reg, labels = r0 + reg, l0 + labels
        out[key] = (reg, sorted(labels))
    return out


def compare(ours_ly, ours_cell: str, theirs_ly, theirs_cell: str, ignore: set | None = None) -> list[Layer]:
    import klayout.db as kdb
    ignore = ignore or set()
    a, b = ours_ly.cell(ours_cell), theirs_ly.cell(theirs_cell)
    if a is None:
        raise KitError(f"no cell {ours_cell} on our side")
    if b is None:
        raise KitError(f"no cell {theirs_cell} in the file compared against")
    dbu = min(ours_ly.dbu, theirs_ly.dbu)
    fa = _flat(ours_ly, a, ours_ly.dbu / dbu)
    fb = _flat(theirs_ly, b, theirs_ly.dbu / dbu)
    rows = []
    for key in sorted(set(fa) | set(fb)):
        if key in ignore:
            continue
        ra, la = fa.get(key, (kdb.Region(), []))
        rb, lb = fb.get(key, (kdb.Region(), []))
        x = ra ^ rb
        row = Layer(key, ours=ra.count(), theirs=rb.count(), xor=x.count(), labels_ours=len(la),
                    labels_theirs=len(lb))
        if row.xor:
            row.xor_area_um2 = x.area() * dbu * dbu
            bb = x.bbox()
            row.bbox = f"({bb.left * dbu:.3f}, {bb.bottom * dbu:.3f})-({bb.right * dbu:.3f}, {bb.top * dbu:.3f})"
        if la != lb:
            sa, sb = set(la), set(lb)
            row.labels_diff = ([f"-{s}@({x_ * dbu:.3f},{y_ * dbu:.3f})" for s, x_, y_ in sorted(sa - sb)]
                               + [f"+{s}@({x_ * dbu:.3f},{y_ * dbu:.3f})" for s, x_, y_ in sorted(sb - sa)])
            if not row.labels_diff:                 # the same labels, a different count of duplicates
                row.labels_diff = [f"label count {len(la)} vs {len(lb)}"]
        rows.append(row)
    return rows


def against_file(spec: str, project_dir: Path, tmp: Path) -> tuple[Path, str]:
    """(the file to read, how to name it): a path (relative to the current folder, else the project), or REV:PATH
    read from the project's repository with git show."""
    p = Path(spec).expanduser()
    for cand in (p, Path(project_dir) / p):
        if cand.is_file():
            return cand.resolve(), str(cand)
    if ":" in spec:
        rev, rel = spec.split(":", 1)
        r = subprocess.run(["git", "-C", str(project_dir), "show", f"{rev}:{rel}"], capture_output=True)
        if r.returncode:
            raise KitError(f"--against {spec}: git show failed: {r.stderr.decode(errors='replace').strip()[:300]}")
        out = tmp / Path(rel).name
        out.write_bytes(r.stdout)
        return out, f"{spec} (git show)"
    raise KitError(f"--against {spec}: no such file (a path, or REV:PATH of the repository)")


def pick_top(ly, wanted: list[str]) -> str:
    tops = [c.name for c in ly.top_cells()]
    if len(tops) == 1:
        return tops[0]
    for w in wanted:
        if w and ly.cell(w) is not None:
            return w
    raise KitError(f"the file has top cells {', '.join(sorted(tops)[:10])}: name one with --against-cell")


def _tip(work: Path) -> str:
    r = subprocess.run(["git", "-C", str(work), "log", "-1", "--format=%h %ci"], capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else "no commit"


def run(tile_path, against: str, changeset: str | None = None, cell: str | None = None,
        against_cell: str | None = None, ignore: str = "") -> Report:
    import klayout.db as kdb
    tile = tp.load(tile_path)
    cell = cell or tile.cell
    ign = parse_layers(ignore)
    note = ""
    if changeset:
        from kit.tt.prepare import work_dir
        work = work_dir(changeset, tile.project_dir)
        if not work.is_dir():
            raise KitError(f"changeset {changeset} has no working copy at {work} (applied, discarded or not this "
                           "project's): compare the project instead (leave out --changeset)")
        lib_dir = work / "libs" / tile.lib
        dirs = tl.search_dirs(work, lib_dir)        # the working copy only: no fallback to the project (review K 1)
        note = f"working copy of {changeset}, tip {_tip(work)}"
        if not (work / ".undine" / "deps").is_dir():
            note += "; it has no .undine/deps (package cells are then missing)"
        where = f"{changeset} preview"
    else:
        lib_dir = tile.lib_dir
        dirs = tl.search_dirs(tile.project_dir, lib_dir)
        where = "project"
    src = tl.cell_file(lib_dir, cell)
    if src is None:
        raise KitError(f"{where}: libs/{tile.lib}/{cell}/{cell}.oas does not exist (no layout of {cell})")
    found: dict = {}
    ours_ly, missing = tl.load(src, dirs, found)
    root = (work if changeset else tile.project_dir) / ".undine" / "deps"
    deps = sorted(c for c, f in found.items() if Path(f).is_relative_to(root))
    with tempfile.TemporaryDirectory(prefix="kit-tt-xor-") as tmp:
        f, name = against_file(against, tile.project_dir, Path(tmp))
        theirs_ly = kdb.Layout()
        theirs_ly.read(str(f))
        other = against_cell or pick_top(theirs_ly, [tile.top_module, cell])
        rows = compare(ours_ly, cell, theirs_ly, other, ign)
        miss_theirs = [c.name for c in theirs_ly.each_cell() if c.is_ghost_cell()]
    try:
        ours_name = str(src.relative_to(tile.project_dir))
    except ValueError:
        ours_name = str(src)
    return Report(ours_name, name, cell, other, rows, sorted(f"{a}/{b}" for a, b in ign),
                  missing + [f"{m} (in {name})" for m in miss_theirs], note, deps,
                  "working copy" if changeset else "project")
