"""kit.tt xor: a cell of the project or of a changeset's working copy against a GDS, flattened, per layer."""
from __future__ import annotations

import subprocess

import pytest

from conftest import has_undine

pytestmark = pytest.mark.skipif(not has_undine(), reason="needs Undine's Python environment")
kdb = pytest.importorskip("klayout.db")


def _layout(top: str, boxes, sub_box=(0, 0, 1000, 500), labels=(), dbu=0.001):
    """A layout: `top` with boxes {(layer, dt): [(l, b, r, t) in nm]} and an instance of `sub` at (5000, 0)."""
    ly = kdb.Layout()
    ly.dbu = dbu
    k = int(round(0.001 / dbu))
    t, s = ly.create_cell(top), ly.create_cell("sub")
    s.shapes(ly.layer(68, 20)).insert(kdb.Box(*[v * k for v in sub_box]))
    for (l, d), bs in boxes.items():
        for b in bs:
            t.shapes(ly.layer(l, d)).insert(kdb.Box(*[v * k for v in b]))
    for text, x, y in labels:
        t.shapes(ly.layer(68, 5)).insert(kdb.Text(text, kdb.Trans(x * k, y * k)))
    t.insert(kdb.CellInstArray(s.cell_index(), kdb.Trans(5000 * k, 0)))
    return ly


BOXES = {(68, 20): [(0, 0, 2000, 2000)], (235, 4): [(0, 0, 10000, 10000)]}


@pytest.fixture
def tile(project):
    from kit.tt import blank
    lib = project / "libs" / "soc_tt_b"
    lib.mkdir()
    for n, t in blank.files("soc_tt_b", "tt_b", "tt_um_test_b", project="demo").items():
        (lib / n).write_text(t)
    (lib / "tt_b").mkdir()
    _layout("tt_b", BOXES, labels=[("ua[0]", 100, 100)]).write(str(lib / "tt_b" / "tt_b.oas"))
    return lib / "tile.yaml"


def test_same_geometry_under_other_names_passes(tile, tmp_path):
    from kit.tt import xor
    g = tmp_path / "pub.gds"
    _layout("tt_um_test_b", BOXES, labels=[("ua[0]", 100, 100)]).write(str(g))
    rep = xor.run(tile, str(g))
    assert rep.ok, rep.text()
    assert rep.against_cell == "tt_um_test_b" and "PASS" in rep.text()
    assert {x.layer for x in rep.layers} == {(68, 20), (235, 4), (68, 5)}


def test_a_moved_shape_fails_with_per_layer_counts(tile, tmp_path):
    from kit.tt import xor
    g = tmp_path / "pub.gds"
    _layout("tt_um_test_b", {**BOXES, (68, 20): [(0, 0, 2000, 2100)]}, labels=[("ua[0]", 100, 100)]).write(str(g))
    rep = xor.run(tile, str(g))
    assert not rep.ok
    bad = {x.layer: x for x in rep.layers if not x.ok}
    assert set(bad) == {(68, 20)} and bad[(68, 20)].xor == 1
    assert abs(bad[(68, 20)].xor_area_um2 - 0.2) < 1e-9 and "(0.2 um2" in rep.text()
    assert "FAIL (1 layer(s) differ: 68/20)" in rep.text()
    from kit.tt.__main__ import main
    assert main([str(tile), "xor", "--against", str(g)]) == 1


def test_ignore_and_labels_and_dbu(tile, tmp_path):
    from kit.tt import xor
    g = tmp_path / "pub.gds"
    _layout("tt_um_test_b", {(68, 20): BOXES[(68, 20)]}, labels=[("ua[1]", 100, 100)], dbu=0.0005).write(str(g))
    rep = xor.run(tile, str(g))
    bad = {x.layer: x for x in rep.layers if not x.ok}
    assert set(bad) == {(235, 4), (68, 5)}                      # the boundary is missing, a label renamed
    assert bad[(68, 5)].labels_diff == ["-ua[0]@(0.100,0.100)", "+ua[1]@(0.100,0.100)"]
    assert xor.run(tile, str(g), ignore="235/4,68/5").ok          # 0.5 nm database unit: the same geometry


def test_a_changesets_working_copy_and_a_committed_gds(tile, project, tmp_path, monkeypatch):
    from kit import env
    from kit.tt import xor
    monkeypatch.setattr(env, "UNDINE_ROOT", project.parent)
    monkeypatch.setattr(env, "PROJECT", project.name)
    monkeypatch.setattr(env, "PROJECT_DIR", project)
    work = project.parent / ".changesets" / "demo" / "cs-1" / "work" / "libs" / "soc_tt_b" / "tt_b"
    work.mkdir(parents=True)
    _layout("tt_b", {**BOXES, (69, 20): [(0, 0, 100, 100)]}, labels=[("ua[0]", 100, 100)]).write(
        str(work / "tt_b.oas"))
    run = lambda *a: subprocess.run(["git", "-C", str(project), *a], check=True, capture_output=True)  # noqa: E731
    run("init", "-q")
    (project / "pub").mkdir()
    _layout("tt_um_test_b", BOXES, labels=[("ua[0]", 100, 100)]).write(str(project / "pub" / "t.gds"))
    run("add", "pub/t.gds")
    run("-c", "user.email=k@example.com", "-c", "user.name=k", "commit", "-q", "-m", "gds")
    (project / "pub" / "t.gds").unlink()
    assert xor.run(tile, "HEAD:pub/t.gds").ok                    # the project's cell = the committed GDS
    rep = xor.run(tile, "HEAD:pub/t.gds", changeset="cs-1")      # the preview adds a met2 box
    assert not rep.ok and [x.layer for x in rep.layers if not x.ok] == [(69, 20)]
    assert "working copy of cs-1" in rep.text() and "(git show)" in rep.theirs
    with pytest.raises(xor.KitError, match="no working copy"):
        xor.run(tile, "HEAD:pub/t.gds", changeset="cs-gone")
    with pytest.raises(xor.KitError, match="no such file"):
        xor.run(tile, str(tmp_path / "none.gds"))


def test_two_top_cells_need_against_cell(tile, tmp_path):
    from kit.tt import xor
    ly = _layout("tt_um_test_b", BOXES, labels=[("ua[0]", 100, 100)])
    ly.create_cell("other")
    g = tmp_path / "two.gds"
    ly.write(str(g))
    assert xor.run(tile, str(g)).against_cell == "tt_um_test_b"   # top_module is one of them
    ly.rename_cell(ly.cell("tt_um_test_b").cell_index(), "x")
    ly.write(str(g))
    with pytest.raises(xor.KitError, match="--against-cell"):
        xor.run(tile, str(g))
    assert xor.run(tile, str(g), against_cell="x").ok


def _hier(top: str, path, child_box=(0, 0, 1000, 500)):
    """A per-cell file as Undine stores it: `top` places `child` (a ghost cell, by name only); and child's own file."""
    ly = kdb.Layout()
    t, c = ly.create_cell(top), ly.create_cell("child")
    t.shapes(ly.layer(68, 20)).insert(kdb.Box(0, 0, 2000, 2000))
    t.insert(kdb.CellInstArray(c.cell_index(), kdb.Trans(5000, 0)))
    c.ghost_cell = True
    path.parent.mkdir(parents=True, exist_ok=True)
    ly.write(str(path))
    if child_box is None:
        return
    cl = kdb.Layout()
    cl.create_cell("child").shapes(cl.layer(68, 20)).insert(kdb.Box(*child_box))
    return cl


def test_a_cell_lost_in_the_preview_is_not_taken_from_the_project(tile, project, tmp_path, monkeypatch):
    """review K 1: with --changeset only the working copy's folders resolve ghost cells (no fallback to the project)."""
    from kit import env
    from kit.tt import xor
    monkeypatch.setattr(env, "UNDINE_ROOT", project.parent)
    monkeypatch.setattr(env, "PROJECT", project.name)
    monkeypatch.setattr(env, "PROJECT_DIR", project)
    lib = project / "libs" / "soc_tt_b"
    child = _hier("tt_b", lib / "tt_b" / "tt_b.oas")
    (lib / "child").mkdir()
    child.write(str(lib / "child" / "child.oas"))                   # the project has the child
    g = tmp_path / "pub.gds"
    flat = kdb.Layout()
    ft = flat.create_cell("tt_um_test_b")
    ft.shapes(flat.layer(68, 20)).insert(kdb.Box(0, 0, 2000, 2000))
    ft.shapes(flat.layer(68, 20)).insert(kdb.Box(5000, 0, 6000, 500))
    flat.write(str(g))
    assert xor.run(tile, str(g)).ok                                  # the project, child resolved: PASS
    work = project.parent / ".changesets" / project.name / "cs-1" / "work"
    _hier("tt_b", work / "libs" / "soc_tt_b" / "tt_b" / "tt_b.oas")  # the preview lost child's file
    rep = xor.run(tile, str(g), changeset="cs-1")
    assert not rep.ok and rep.missing == ["child"], rep.text()
    assert "no layout file in the working copy" in rep.text() and "no .undine/deps" in rep.text()
    dep = work / ".undine" / "deps" / "pkg" / "child"                # a package cell of the working copy's deps
    dep.mkdir(parents=True)
    child.write(str(dep / "child.oas"))
    rep = xor.run(tile, str(g), changeset="cs-1")
    assert rep.ok and rep.deps == ["child"], rep.text()
    assert "cells read from dependency packages (.undine/deps of the working copy): child" in rep.text()
