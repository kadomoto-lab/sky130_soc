"""kit/tt/repo.py: tapeout/<top>/ from the newest clean bundle, the pinned template and the library's datasheet."""
from __future__ import annotations

import json
import subprocess

import pytest

from conftest import has_undine
from kit.params import KitError

pytestmark = pytest.mark.skipif(not has_undine(), reason="needs Undine's Python environment")
TOP = "tt_um_test_b"


def _bundle(project, stamp, clean=True):
    d = project / "tapeout" / "tt-sky130-analog" / f"{TOP}-{stamp}"
    for sub, name in (("gds", f"{TOP}.gds"), ("lef", f"{TOP}.lef"), ("src", "project.v"), ("docs", "info.md")):
        (d / sub).mkdir(parents=True, exist_ok=True)
        (d / sub / name).write_text(f"{sub}\n")
    (d / "info.yaml").write_text(f'project:\n  top_module: "{TOP}"\n')
    so = [{"name": "drc", "passed": True, "fresh": clean}]
    (d / "report.json").write_text(json.dumps({"checks": [{"id": "x", "status": "pass"}], "signoff": so}))
    return d


@pytest.fixture
def tile(project, tmp_path, monkeypatch):
    from kit.tt import blank, repo
    lib = project / "libs" / "soc_tt_b"
    lib.mkdir()
    for n, t in blank.files("soc_tt_b", "tt_b", TOP, project="demo").items():
        (lib / n).write_text(t)
    tpl = tmp_path / "deps" / "ttsky-analog-template"
    (tpl / ".github" / "workflows").mkdir(parents=True)
    (tpl / ".github" / "workflows" / "gds.yaml").write_text("on: push\n")
    (tpl / "test").mkdir()
    (tpl / "test" / "Makefile").write_text("all:\n")
    (tpl / "LICENSE").write_text("Apache\n")
    (tpl / ".gitignore").write_text("runs/\n")
    run = lambda *a: subprocess.run(["git", "-C", str(tpl), *a], check=True, capture_output=True, text=True)
    run("init", "-q")
    run("-c", "user.email=t@example.com", "-c", "user.name=t", "add", "-A")
    run("-c", "user.email=t@example.com", "-c", "user.name=t", "commit", "-q", "-m", "t")
    head = run("rev-parse", "HEAD").stdout.strip()
    (lib / "tile.yaml").write_text((lib / "tile.yaml").read_text() + f"precheck: {{template: {head}}}\n")
    monkeypatch.setattr(repo, "deps_dir", lambda: tmp_path / "deps")
    return lib / "tile.yaml"


def test_repo_from_newest_clean_bundle(tile, project):
    from kit.tt import repo
    _bundle(project, "20261201-000000")
    _bundle(project, "20261202-000000", clean=False)            # newer, not fresh: skipped
    out = repo.run(tile)
    assert "skipped" in out and "20261202" in out
    d = project / "tapeout" / TOP
    for f in ("gds/tt_um_test_b.gds", "info.yaml", "report.json", ".github/workflows/gds.yaml", "test/Makefile",
              "LICENSE", ".gitignore", "README.md"):
        assert (d / f).is_file(), f
    assert (d / "docs" / "info.md").read_text() == (tile.parent / "info.md").read_text()   # the datasheet, not the stub
    (d / "precheck").mkdir()
    (d / "precheck" / "results.md").write_text("19/19\n")
    repo.run(tile)
    assert (d / "precheck" / "results.md").read_text() == "19/19\n"                      # kept across rebuilds


def test_repo_refuses_without_clean_bundle_or_at_another_template_commit(tile, project):
    from kit.tt import repo
    with pytest.raises(KitError, match="no clean export bundle"):
        repo.run(tile)
    _bundle(project, "20261201-000000")
    tile.write_text(tile.read_text().replace("precheck: {template: ", "precheck: {template: 0000"))
    with pytest.raises(KitError, match="the kit pins"):
        repo.run(tile)


def test_repo_refuses_a_foreign_folder(tile, project, tmp_path):
    """Review finding 6: repo rebuilds its folder from scratch, so it only takes one that is its own."""
    from kit.tt import repo
    _bundle(project, "20261201-000000")
    foreign = tmp_path / "mine"
    foreign.mkdir()
    (foreign / "notes.txt").write_text("keep\n")
    with pytest.raises(KitError, match="not this tile's TT repository"):
        repo.run(tile, str(foreign))
    assert (foreign / "notes.txt").is_file()
    with pytest.raises(KitError, match="not a place"):
        repo.run(tile, str(project))
    repo.run(tile)                                                       # absent: built
    repo.run(tile)                                                       # its own README: rebuilt
    own = project / "tapeout" / TOP
    (own / "README.md").unlink()
    repo.run(tile)                                                       # info.yaml names the top_module
