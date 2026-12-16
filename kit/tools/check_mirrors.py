"""check_mirrors: a library's copies of package cells are still the package cells (generic form of example A's
check_mirrors_tt_sar8, review finding 9).

Placing a package macro (place_cell with child_lib) copies it, with the cells under it, into the library, so the
library's layout is self-contained. Those copies are not design cells: they have no intent in the library and must not
be edited, and they must be placed again when a package update changes the layout. This tool XORs every layout-only
cell of the library that a locked dependency (.undine/deps/<package>/) also has, flattened through its whole
hierarchy, every layer, compares each copy's own instance list (child cell, transformation), and lists the
layout-only cells that no layout of the library references any more (candidates for delete_unused_cells, in a
changeset). Undine's per-cell files hold the children as ghost cells, so both sides are built as whole layouts first
(the library's files read into one layout; each package's files into another; kit/tt/layout.py): a copy whose
sub-cell instance was moved, rotated or swapped differs.

    python kit/tools/check_mirrors.py libs/<lib> [--project <dir>]      # exit 1 when a copy differs
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import klayout.db as kdb

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))          # the project folder: kit.tt.layout
from kit.tt import layout as tl                                       # noqa: E402


def flat(ly, cell: str) -> dict:
    """{(layer, datatype): Region} of `cell` in the resolved layout `ly`, through its whole hierarchy."""
    top = ly.cell(cell)
    if top is None:
        return {}
    return {(ly.get_info(li).layer, ly.get_info(li).datatype): kdb.Region(top.begin_shapes_rec(li))
            for li in ly.layer_indexes() if not top.bbox_per_layer(li).empty()}


def instances(ly, cell: str) -> list[str]:
    """The cell's own instances as sorted 'child trans [array]' lines."""
    top = ly.cell(cell)
    if top is None:
        return []
    out = []
    for i in top.each_inst():
        a = f" {i.a} {i.b} {i.na} {i.nb}" if i.is_regular_array() else ""
        out.append(f"{ly.cell(i.cell_index).name} {i.dcplx_trans}{a}")
    return sorted(out)


def package_cells(project: Path) -> dict[str, Path]:
    """{cell: its .oas} of every locked dependency's cells."""
    out = {}
    deps = project / ".undine" / "deps"
    if deps.is_dir():
        for p in sorted(deps.glob("*/*/*.oas")):
            if p.stem == p.parent.name:
                out.setdefault(p.stem, p)
    return out


def check(lib_dir: Path, project: Path) -> dict:
    oas = {p.parent.name: p for p in lib_dir.glob("*/*.oas") if p.stem == p.parent.name}
    design = {p.parent.name for p in lib_dir.glob("*/*.intent.yaml")}
    layout_only = sorted(n for n in oas if n not in design)
    pkg = package_cells(project)
    deps = [d for d in tl.search_dirs(project) if d.parent.name == "deps"]
    mine_ly, _ = tl.load_library(lib_dir, deps)
    refs: dict[Path, object] = {}
    rows, bad = [], 0
    for cell in layout_only:
        if cell not in pkg:
            continue
        pdir = pkg[cell].parent.parent
        if pdir not in refs:
            refs[pdir] = tl.load_library(pdir, [d for d in deps if d != pdir])[0]
        ref_ly = refs[pdir]
        mine, ref = flat(mine_ly, cell), flat(ref_ly, cell)
        diff = {k: (mine.get(k, kdb.Region()) ^ ref.get(k, kdb.Region())).count() for k in set(mine) | set(ref)}
        nd = sum(diff.values())
        mi, ri = instances(mine_ly, cell), instances(ref_ly, cell)
        inst_diff = sorted(set(mi) ^ set(ri)) if mi != ri else []
        bad += nd > 0 or bool(inst_diff)
        rows.append({"cell": cell, "package": pdir.name, "layers": len(diff), "xor": nd,
                     "layers_differing": sorted(f"{k[0]}/{k[1]}" for k, v in diff.items() if v),
                     "instances": len(mi), "instances_differing": inst_diff[:20]})
    used = set()
    for name, path in oas.items():
        ly = kdb.Layout()
        ly.read(str(path))
        used |= {c.name for c in ly.each_cell()} - {name}
    unused = [n for n in layout_only if n not in used]
    return {"copies": rows, "differing": bad, "layout_only": len(layout_only), "unreferenced": unused}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("lib", help="libs/<lib>")
    ap.add_argument("--project", help="the project folder (default: the library's grandparent)")
    a = ap.parse_args(argv)
    lib = Path(a.lib).resolve()
    prj = Path(a.project).resolve() if a.project else lib.parent.parent
    r = check(lib, prj)
    for row in r["copies"]:
        print(f"{row['cell']} ({row['package']}): {row['layers']} layers, XOR polygons {row['xor']}"
              + (f" {row['layers_differing']}" if row["xor"] else "") + f", {row['instances']} instances"
              + (f", instances differing {row['instances_differing']}" if row["instances_differing"] else ""))
    print(f"package copies checked: {len(r['copies'])}, differing: {r['differing']}; layout-only cells: "
          f"{r['layout_only']}, referenced by no layout: {r['unreferenced'] or 'none'}")
    return 1 if r["differing"] else 0


if __name__ == "__main__":
    sys.exit(main())
