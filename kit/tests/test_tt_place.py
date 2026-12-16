"""kit/tt/place.py: a scratch tile (another library owns its top_module) never writes tapeout/<top>/ nor makes its
export the newest bundle another library's repo picks up; the owning tile writes where it always did."""
from __future__ import annotations

import json
import subprocess

import pytest

from conftest import has_undine
from kit.params import KitError

pytestmark = pytest.mark.skipif(not has_undine(), reason="needs Undine's Python environment")
TOP = "tt_um_test_b"
REAL, SCR = "soc_tt_b", "soc_tt_bk"


def _lib(project, lib, cell, extra=""):
    from kit.tt import blank
    d = project / "libs" / lib
    d.mkdir()
    for n, t in blank.files(lib, cell, TOP, project="demo").items():
        (d / n).write_text(t)
    (d / "tile.yaml").write_text((d / "tile.yaml").read_text() + extra)
    meta = json.loads((project / "project.json").read_text())
    meta["libraries"][lib] = f"libs/{lib}"
    (project / "project.json").write_text(json.dumps(meta))
    return d / "tile.yaml"


def _bundle(base, lib, stamp, cell="tt_b"):
    d = base / "tt-sky130-analog" / f"{TOP}-{stamp}"
    for sub, name in (("gds", f"{TOP}.gds"), ("lef", f"{TOP}.lef"), ("src", "project.v"), ("docs", "info.md")):
        (d / sub).mkdir(parents=True, exist_ok=True)
        (d / sub / name).write_text(f"{lib} {sub}\n")
    (d / "info.yaml").write_text(f'project:\n  top_module: "{TOP}"\n')
    (d / "report.json").write_text(json.dumps({"lib": lib, "cell": cell, "checks": [{"id": "x", "status": "pass"}],
                                               "signoff": [{"name": "drc", "passed": True, "fresh": True}]}))
    (d.parent / f"{d.name}.zip").write_text("zip\n")
    return d


@pytest.fixture
def two(project, tmp_path, monkeypatch):
    """A real tile soc_tt_b and a scratch copy soc_tt_bk with the same top_module, a published tapeout/<top>/ of
    soc_tt_b with a sentinel file, and a pinned template."""
    from kit.tt import repo
    tpl = tmp_path / "deps" / "ttsky-analog-template"
    (tpl / "test").mkdir(parents=True)
    (tpl / "test" / "Makefile").write_text("all:\n")
    (tpl / "LICENSE").write_text("Apache\n")
    run = lambda *a: subprocess.run(["git", "-C", str(tpl), *a], check=True, capture_output=True, text=True)  # noqa
    run("init", "-q")
    run("-c", "user.email=t@example.com", "-c", "user.name=t", "add", "-A")
    run("-c", "user.email=t@example.com", "-c", "user.name=t", "commit", "-q", "-m", "t")
    pin = f"precheck: {{template: {run('rev-parse', 'HEAD').stdout.strip()}}}\n"
    monkeypatch.setattr(repo, "deps_dir", lambda: tmp_path / "deps")
    real, scr = _lib(project, REAL, "tt_b", pin), _lib(project, SCR, "tt_bk", pin)
    pub = project / "tapeout" / TOP
    pub.mkdir(parents=True)
    (pub / "report.json").write_text(json.dumps({"lib": REAL, "cell": "tt_b", "top": TOP}))
    (pub / "SENTINEL").write_text("the published repository\n")
    return real, scr


def _tree(d):
    return sorted((p.relative_to(d).as_posix(), p.read_bytes()) for p in d.rglob("*") if p.is_file())


def test_owner_rules(project, two):
    from kit.tt import pins as tp, place
    real, scr = two
    p = place.of(tp.load(real))
    assert not p.scratch and p.repo == project / "tapeout" / TOP and p.bundles == project / "tapeout" / "tt-sky130-analog"
    s = place.of(tp.load(scr))
    assert s.scratch and "soc_tt_b's" in s.why
    assert s.repo == project / "tapeout" / "scratch" / SCR / TOP
    assert s.bundles == project / "tapeout" / "scratch" / SCR / "tt-sky130-analog"
    # no published repository (a fresh clone: tapeout/ is not in git): ambiguous until one says scratch: true
    (project / "tapeout" / TOP / "report.json").unlink()
    for t in (real, scr):
        with pytest.raises(KitError, match="scratch: true"):
            place.of(tp.load(t))
    scr.write_text(scr.read_text() + "scratch: true\n")
    assert not place.of(tp.load(real)).scratch and place.of(tp.load(scr)).scratch


def test_scratch_key_is_a_boolean(project, two):
    from kit.tt import pins as tp, place
    _, scr = two
    scr.write_text(scr.read_text() + "scratch: yes please\n")
    with pytest.raises(KitError, match="scratch: true or false"):
        tp.load(scr)
    alone = _lib(project, "soc_tt_c", "tt_c", "scratch: true\n")       # a lone library can be scratch too
    assert place.of(tp.load(alone)).scratch


def test_repo_and_precheck_of_a_scratch_tile_stay_out_of_the_published_ones(project, two, tmp_path, monkeypatch):
    from kit.tt import precheck, repo
    real, scr = two
    pub = project / "tapeout" / TOP
    before = _tree(pub)
    _bundle(project / "tapeout", REAL, "20261201-000000")
    _bundle(project / "tapeout", SCR, "20261205-000000")            # a scratch export finish did not move (yet)
    with pytest.raises(KitError, match=f"no clean export bundle of {TOP} from {SCR}"):
        repo.run(scr)                                                # it looks in its own place only
    _bundle(project / "tapeout" / "scratch" / SCR, SCR, "20261206-000000")
    out = repo.run(scr)
    assert "tapeout/scratch/soc_tt_bk/tt-sky130-analog/tt_um_test_b-20261206-000000" in out
    d = project / "tapeout" / "scratch" / SCR / TOP
    assert (d / "gds" / f"{TOP}.gds").read_text() == "soc_tt_bk gds\n"
    assert "Scratch, not for submission" in (d / "README.md").read_text()
    for bad in (str(pub), str(project / "tapeout"), str(pub / "sub")):
        with pytest.raises(KitError, match="scratch tile"):
            repo.run(scr, bad)
    assert _tree(pub) == before
    # the real tile's repo skips the newer scratch bundle in tapeout/tt-sky130-analog/ (another library's)
    out = repo.run(real)
    assert "20261201-000000" in out and "skipped tt_um_test_b-20261205-000000: exported from library soc_tt_bk" in out
    assert (pub / "gds" / f"{TOP}.gds").read_text() == "soc_tt_b gds\n"
    # precheck: the scratch tile checks its own repository and is refused the published one
    log = tmp_path / "precheck.log"
    fake = tmp_path / "precheck.sh"
    fake.write_text(f'echo "$1" >> {log}\n')
    monkeypatch.setattr(precheck, "SCRIPT", fake)
    assert precheck.run(scr) == 0
    with pytest.raises(KitError, match="scratch tile"):
        precheck.run(scr, str(pub))
    assert log.read_text().split() == [str(d)]


def test_repo_refuses_another_librarys_repository(project, two, tmp_path):
    from kit.tt import repo
    real, _ = two
    other = tmp_path / "elsewhere"
    other.mkdir()
    (other / "report.json").write_text(json.dumps({"lib": "soc_tt_zz"}))
    (other / "info.yaml").write_text(f'project:\n  top_module: "{TOP}"\n')
    _bundle(project / "tapeout", REAL, "20261201-000000")
    with pytest.raises(KitError, match="TT repository of library soc_tt_zz"):
        repo.run(real, str(other))


class FakeServer:
    """The server finish talks to: everything passes, and the export writes a bundle where Undine's does
    (tapeout/tt-sky130-analog/<top>-<stamp>/ + .zip, report.json naming the library)."""

    def __init__(self, project, lib, stamp):
        self.project, self.lib, self.stamp, self.calls = project, lib, stamp, []

    def changeset_state(self, cid):
        return "applied"

    def http(self, method, path, body=None, **k):
        self.calls.append((method, path))
        if path.endswith("/connectivity"):
            return {"ok": True, "schematic": True}
        if path.endswith("/check"):
            return {"checks": [{"id": "x", "status": "pass"}]}
        if path.endswith("/suite"):
            return {"jobs": [{"name": "drc", "job": "j1", "reused": True}]}
        if "/signoff/" in path:
            return {"checks": [{"name": "drc", "state": "done", "passed": True, "fresh": True, "job": "j1"}]}
        if path.endswith("/export"):
            d = _bundle(self.project / "tapeout", self.lib, self.stamp)
            return {"dir": f"tapeout/tt-sky130-analog/{d.name}", "zip": f"{d.name}.zip", "files": ["gds"]}
        raise AssertionError(path)


def _finish(project, tile_path, lib, stamp, monkeypatch, tmp_path):
    from kit.tt import finish, precheck, prepare
    fake = FakeServer(project, lib, stamp)
    monkeypatch.setattr(finish, "_env", lambda: fake)
    log = tmp_path / f"precheck-{lib}.log"
    script = tmp_path / "precheck.sh"
    script.write_text('echo "$1" >> "$PRECHECK_LOG"\n')
    monkeypatch.setattr(precheck, "SCRIPT", script)
    monkeypatch.setenv("PRECHECK_LOG", str(log))
    from kit.tt import pins as tp
    prepare.write_state(tp.load(tile_path), {"changeset": "cs-1", "lib": lib})
    out = finish.run(tile_path, poll_s=0)
    return out, log.read_text().split()


def test_finish_on_a_scratch_tile_cannot_touch_the_published_repository(project, two, monkeypatch, tmp_path):
    real, scr = two
    pub = project / "tapeout" / TOP
    _bundle(project / "tapeout", REAL, "20261201-000000")
    before = _tree(pub)
    out, prechecked = _finish(project, scr, SCR, "20261209-000000", monkeypatch, tmp_path)
    assert _tree(pub) == before                                         # sentinel and all: untouched
    main = project / "tapeout" / "tt-sky130-analog"
    assert sorted(p.name for p in main.iterdir()) == [f"{TOP}-20261201-000000", f"{TOP}-20261201-000000.zip"]
    sb = project / "tapeout" / "scratch" / SCR / "tt-sky130-analog"
    assert sorted(p.name for p in sb.iterdir()) == [f"{TOP}-20261209-000000", f"{TOP}-20261209-000000.zip"]
    srepo = project / "tapeout" / "scratch" / SCR / TOP
    assert (srepo / "gds" / f"{TOP}.gds").read_text() == "soc_tt_bk gds\n"
    assert prechecked == [str(srepo)]
    assert "scratch tile" in out and "moved to tapeout/scratch/soc_tt_bk/tt-sky130-analog/" in out


def test_finish_on_the_real_tile_writes_where_it_did(project, two, monkeypatch, tmp_path):
    real, _ = two
    out, prechecked = _finish(project, real, REAL, "20261209-000000", monkeypatch, tmp_path)
    pub = project / "tapeout" / TOP
    assert (project / "tapeout" / "tt-sky130-analog" / f"{TOP}-20261209-000000").is_dir()
    assert (pub / "gds" / f"{TOP}.gds").read_text() == "soc_tt_b gds\n"
    assert "tt_um_test_b-20261209-000000" in (pub / "README.md").read_text()
    assert prechecked == [str(pub)]
    assert not (project / "tapeout" / "scratch").exists() and "scratch" not in out


def test_finish_refuses_an_unclear_owner_before_asking_the_server(project, two, monkeypatch, tmp_path):
    from kit.tt import finish
    real, _ = two
    (project / "tapeout" / TOP / "report.json").unlink()

    class NoServer:
        def changeset_state(self, cid):
            raise AssertionError("asked the server")
    monkeypatch.setattr(finish, "_env", lambda: NoServer())
    with pytest.raises(KitError, match="scratch: true"):
        finish.run(real)


def test_a_published_report_naming_a_library_that_cannot_own_the_top_is_ignored(project, two):
    """Rule 3 trusts tapeout/<top>/report.json only when it names a library with this top_module that is not
    scratch: true; otherwise the scratch keys decide (rule 4)."""
    from kit.tt import pins as tp, place
    real, scr = two
    rep = project / "tapeout" / TOP / "report.json"
    rep.write_text(json.dumps({"lib": "soc_tt_gone"}))                  # a library no longer under libs/
    for t in (real, scr):
        with pytest.raises(KitError, match="it names soc_tt_gone, which cannot own it"):
            place.of(tp.load(t))
    scr.write_text(scr.read_text() + "scratch: true\n")
    assert not place.of(tp.load(real)).scratch and place.of(tp.load(scr)).scratch
    rep.write_text(json.dumps({"lib": SCR}))                            # names the scratch-marked library
    p = place.of(tp.load(real))
    assert not p.scratch and p.repo == project / "tapeout" / TOP
    assert place.of(tp.load(scr)).scratch


def test_repo_leaves_the_existing_repository_as_it_was_when_it_cannot_build(project, two):
    """repo resolves bundle, template and datasheet and builds in a sibling folder before it replaces dst: a
    missing datasheet must not leave the published repository half-built (it once did: rmtree first)."""
    from kit.tt import pins as tp, repo
    real, _ = two
    pub = project / "tapeout" / TOP
    _bundle(project / "tapeout", REAL, "20261201-000000")
    repo.run(real)
    (pub / "precheck").mkdir()
    (pub / "precheck" / "results.md").write_text("passed\n")
    before = _tree(pub)
    _bundle(project / "tapeout", REAL, "20261202-000000")              # a newer clean export ...
    (tp.load(real).lib_dir / "info.md").unlink()                       # ... but no datasheet
    with pytest.raises(KitError, match="no datasheet.*was not touched"):
        repo.run(real)
    assert _tree(pub) == before
    assert sorted(p.name for p in pub.parent.iterdir() if p.name.startswith(".")) == []
    # with the datasheet back the rebuild goes through and keeps precheck/
    (tp.load(real).lib_dir / "info.md").write_text("# datasheet\n")
    out = repo.run(real)
    assert "20261202-000000" in out and "20261202-000000" in (pub / "README.md").read_text()
    assert (pub / "precheck" / "results.md").read_text() == "passed\n"
    assert (pub / "docs" / "info.md").read_text() == "# datasheet\n"
    assert sorted(p.name for p in pub.parent.iterdir() if p.name.startswith(".")) == []


def test_repo_restores_the_repository_when_the_swap_fails(project, two, monkeypatch):
    from kit.tt import repo
    real, _ = two
    pub = project / "tapeout" / TOP
    _bundle(project / "tapeout", REAL, "20261201-000000")
    repo.run(real)
    (pub / "precheck").mkdir()
    (pub / "precheck" / "results.md").write_text("passed\n")
    before = _tree(pub)
    _bundle(project / "tapeout", REAL, "20261202-000000")
    real_rename = type(pub).rename

    def rename(self, target):
        if self.name == f".{TOP}.new" and type(pub)(target) == pub:
            raise OSError("disk full")
        return real_rename(self, target)
    monkeypatch.setattr(type(pub), "rename", rename)
    with pytest.raises(OSError, match="disk full"):
        repo.run(real)
    monkeypatch.undo()
    assert _tree(pub) == before
    assert sorted(p.name for p in pub.parent.iterdir() if p.name.startswith(".")) == []
