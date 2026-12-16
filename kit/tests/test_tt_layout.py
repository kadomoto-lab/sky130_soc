"""kit/tt/layout.py and its users (review findings 2, 5, 10): Undine's per-cell files hold children as ghost cells;
the picture, the mirror check and the block areas use the resolved hierarchy."""
from __future__ import annotations

import pytest

from conftest import has_undine

pytestmark = pytest.mark.skipif(not has_undine(), reason="needs Undine's Python environment")


def _cell_file(lib, name, boxes, children=()):
    """Writes lib/name/name.oas as Undine does: own shapes, children as ghost cells (by name only)."""
    import klayout.db as kdb
    ly = kdb.Layout()
    ly.dbu = 0.001
    li = ly.layer(68, 20)
    c = ly.create_cell(name)
    for b in boxes:
        c.shapes(li).insert(kdb.Box(*b))
    for child, x, y, rot in children:
        g = ly.cell(child) or ly.create_cell(child)
        g.ghost_cell = True
        c.insert(kdb.CellInstArray(g.cell_index(), kdb.Trans(rot, False, x, y)))
    (lib / name).mkdir(parents=True, exist_ok=True)
    ly.write(str(lib / name / f"{name}.oas"))


@pytest.fixture
def tree(project):
    lib = project / "libs" / "soc_x"
    pkg = project / ".undine" / "deps" / "pkg_a"
    _cell_file(pkg, "leaf", [(0, 0, 1000, 1000)])
    _cell_file(pkg, "mid", [(0, 0, 200, 5000)], [("leaf", 2000, 0, 0)])
    _cell_file(lib, "mid", [(0, 0, 200, 5000)], [("leaf", 2000, 0, 0)])       # the library's copy
    _cell_file(lib, "leaf", [(0, 0, 1000, 1000)])
    _cell_file(lib, "top", [(0, 0, 100, 100)], [("mid", 10000, 10000, 0)])
    return project, lib, pkg


def test_resolve_reads_the_children(tree):
    from kit.tt import layout as tl
    project, lib, _ = tree
    import klayout.db as kdb
    alone = kdb.Layout()
    alone.read(str(lib / "top" / "top.oas"))
    assert tl.ghosts(alone) == ["mid"] and tl.levels_with_shapes(alone, alone.cell("top")) == 1
    ly, missing = tl.load(lib / "top" / "top.oas", tl.search_dirs(project, lib))
    assert missing == [] and tl.levels_with_shapes(ly, ly.cell("top")) == 3
    assert ly.cell("top").dbbox().right == pytest.approx(13.0)


def test_png_writes_the_whole_hierarchy(tree, tmp_path):
    import klayout.db as kdb
    from kit.tt import layout as tl, png

    class T:
        project_dir, lib_dir, lib, cell = tree[0], tree[1], "soc_x", "top"
    out = tmp_path / "full.oas"
    assert png.full_hierarchy(T, out) == []
    ly = kdb.Layout()
    ly.read(str(out))
    assert tl.ghosts(ly) == [] and tl.levels_with_shapes(ly, ly.cell("top")) == 3


def test_mirrors_see_a_moved_sub_cell(tree):
    import sys
    from conftest import ROOT
    sys.path.insert(0, str(ROOT / "kit" / "tools"))
    import check_mirrors
    project, lib, _ = tree
    r = check_mirrors.check(lib, project)
    assert r["differing"] == 0 and {x["cell"] for x in r["copies"]} == {"mid", "leaf"}
    _cell_file(lib, "mid", [(0, 0, 200, 5000)], [("leaf", 2000, 500, 1)])        # leaf moved and rotated
    r = check_mirrors.check(lib, project)
    row = next(x for x in r["copies"] if x["cell"] == "mid")
    assert r["differing"] == 1 and row["xor"] > 0 and row["instances_differing"]
