"""One apply per tile: new-tile --no-changeset seeds, prepare --create-library creates the library in its own
changeset (create_library first), refuses when another open changeset creates it, and finish still refuses until
that changeset is applied (and the library is in project.json)."""
from __future__ import annotations

import json

import pytest

from conftest import has_undine
from kit.params import KitError

pytestmark = pytest.mark.skipif(not has_undine(), reason="needs Undine's Python environment")


class FakeEnv:
    """kit.env as prepare / finish use it; records every call, opens 'cs-new'."""

    def __init__(self, project, state="open"):
        self.UNDINE_ROOT, self.PROJECT, self.PROJECT_DIR = project.parent, project.name, project
        self.state, self.calls, self.opened, self.used = state, [], [], []

    def changeset_open(self, title, reason=None):
        self.opened.append(title)
        return "cs-new"

    def use_changeset(self, cid):
        self.used.append(cid)
        return {}

    def changeset_state(self, cid):
        return self.state

    def call(self, tool, **args):
        self.calls.append((tool, args))
        return {"ok": True}

    def http(self, *a, **k):
        raise AssertionError(f"called the server: {a}")


@pytest.fixture
def blank(project):
    from kit.tt import blank
    lib = project / "libs" / "soc_tt_b"
    lib.mkdir()
    for n, t in blank.files("soc_tt_b", "tt_b", "tt_um_test_b", project="demo", author="me").items():
        (lib / n).write_text(t)
    return lib / "tile.yaml"


@pytest.fixture
def fake(project, monkeypatch):
    from kit.tt import finish, prepare
    f = FakeEnv(project)
    monkeypatch.setattr(prepare, "_env", lambda: f)
    monkeypatch.setattr(finish, "_env", lambda: f)
    return f


def _register(project, lib="soc_tt_b"):
    pj = project / "project.json"
    d = json.loads(pj.read_text())
    d["libraries"][lib] = f"libs/{lib}"
    pj.write_text(json.dumps(d))


def _open_record(project, cid, lists_lib=True, status="open"):
    """A changeset record and a working copy whose project.json lists soc_tt_b (as new-tile's would)."""
    (project / "changesets").mkdir(exist_ok=True)
    (project / "changesets" / f"{cid}.json").write_text(json.dumps({"id": cid, "status": status, "title": "x"}))
    work = project.parent / ".changesets" / project.name / cid / "work"
    work.mkdir(parents=True, exist_ok=True)
    libs = {"soc_tt_b": "libs/soc_tt_b"} if lists_lib else {}
    (work / "project.json").write_text(json.dumps({"name": "demo", "libraries": libs}))
    return work


def test_without_the_flag_the_refusal_names_the_one_apply_route(blank, fake, capsys):
    from kit.tt.__main__ import main
    assert main([str(blank), "prepare"]) == 2
    err = capsys.readouterr().err
    assert "not in project.json" in err and "--create-library" in err and "--no-changeset" in err
    assert not fake.opened and not fake.calls


def test_dry_run_creates_the_library_first(blank, capsys):
    from kit.tt.__main__ import main
    assert main([str(blank), "prepare", "--create-library", "--dry-run"]) == 0
    out = capsys.readouterr().out
    i = out.index('(dry) create_library {"name": "soc_tt_b"')
    assert i < out.index("(dry) tt_frame") and "open: review and apply" in out


def test_create_library_in_the_prepare_changeset(blank, fake, project):
    from kit.tt import prepare
    out = prepare.run(blank, create_library=True)
    assert fake.opened == ["kit.tt prepare soc_tt_b"]
    assert fake.calls[0][0] == "create_library" and fake.calls[0][1]["name"] == "soc_tt_b"
    assert "lib" not in fake.calls[0][1] and fake.calls[0][1]["reason"]
    assert "tt_frame" in [t for t, _ in fake.calls[1:]]
    assert all(a.get("lib") == "soc_tt_b" for t, a in fake.calls[1:])
    st = prepare.read_state(prepare.tp.load(blank))
    assert st["changeset"] == "cs-new" and st["creates_library"] is True
    assert "changeset cs-new open" in out
    assert json.loads((project / "project.json").read_text())["libraries"] == {}     # only the changeset has it


def test_continuing_it_does_not_create_the_library_twice(blank, fake, project):
    from kit.tt import prepare
    prepare.run(blank, create_library=True, skip="librelane,blocks,assemble")   # opens cs-new, records it
    _open_record(project, "cs-new")                                         # its working copy lists the library
    fake.calls.clear()
    prepare.run(blank, changeset="cs-new", create_library=True)
    assert fake.used == ["cs-new"] and fake.opened == ["kit.tt prepare soc_tt_b"]
    assert "create_library" not in [t for t, _ in fake.calls]
    st = prepare.read_state(prepare.tp.load(blank))
    assert st["changeset"] == "cs-new" and st["creates_library"] is True


@pytest.mark.parametrize("state", [None, {"changeset": "cs-a"}, {"changeset": "cs-b", "creates_library": True}])
def test_continuing_refuses_a_changeset_this_route_did_not_open(blank, fake, project, state):
    """A new-tile changeset (cs-a, opened before gen) is not continued with --create-library --changeset."""
    from kit.tt import prepare
    tile = prepare.tp.load(blank)
    if state:
        prepare.write_state(tile, state)
    _open_record(project, "cs-a")
    with pytest.raises(KitError, match="cs-a is not the changeset a prepare --create-library of soc_tt_b opened"):
        prepare.run(blank, changeset="cs-a", create_library=True)
    assert not fake.used and not fake.opened and not fake.calls
    assert prepare.read_state(tile) == (state or {})


def test_refuses_when_another_open_changeset_creates_the_library(blank, fake, project):
    from kit.tt import prepare
    _open_record(project, "cs-old")
    _open_record(project, "cs-closed", status="applied")
    _open_record(project, "cs-other", lists_lib=False)
    with pytest.raises(KitError, match=r"cs-old already creates library soc_tt_b"):
        prepare.run(blank, create_library=True)
    assert not fake.opened and not fake.calls
    assert prepare.open_changesets_creating(prepare.tp.load(blank)) == ["cs-old"]


def test_refuses_the_flag_for_a_registered_library(blank, fake, project):
    from kit.tt import prepare
    _register(project)
    with pytest.raises(KitError, match="in project.json already"):
        prepare.run(blank, create_library=True)
    assert not fake.opened


@pytest.mark.parametrize("state", ["open", "discarded"])
def test_finish_refuses_until_the_one_changeset_is_applied(blank, fake, state):
    from kit.tt import finish, prepare
    prepare.run(blank, create_library=True)
    fake.state = state
    with pytest.raises(KitError, match=f"cs-new is {state}, not applied"):
        finish.run(blank)


def test_finish_refuses_an_applied_changeset_whose_library_is_missing(blank, fake, project):
    from kit.tt import finish, prepare
    prepare.run(blank, create_library=True)
    fake.state = "applied"
    with pytest.raises(KitError, match="not in project.json"):
        finish.require_applied(prepare.tp.load(blank), None)
    _register(project)                              # what the apply does
    assert finish.require_applied(prepare.tp.load(blank), None) == "cs-new"


def test_new_tile_no_changeset_seeds_and_opens_nothing(project, monkeypatch, capsys):
    from kit import derive, env
    monkeypatch.setattr(env, "changeset_open", lambda *a, **k: pytest.fail("opened a changeset"))
    monkeypatch.setattr(env, "call", lambda *a, **k: pytest.fail("called a tool"))
    assert derive.new_tile("soc_tt_k", blank=True, like=None, tiles=None, top="tt_um_me_k", cell=None, author=None,
                           title=None, project_dir=project, changeset=False) == 0
    out = capsys.readouterr().out
    assert "prepare --create-library" in out and "no changeset opened" in out
    assert (project / "libs" / "soc_tt_k" / "tile.yaml").is_file()
    assert json.loads((project / "project.json").read_text())["libraries"] == {}


def test_cli_has_the_options():
    import subprocess
    import sys
    from conftest import ROOT
    h = subprocess.run([sys.executable, "-m", "kit.derive", "new-tile", "--help"], cwd=ROOT, capture_output=True,
                       text=True).stdout
    assert "--no-changeset" in h
    h = subprocess.run([sys.executable, "-m", "kit.tt", "--help"], cwd=ROOT, capture_output=True, text=True).stdout
    assert "--create-library" in h and "--against" in h and "xor" in h


def test_batch_gets_no_top_level_lib_and_its_ops_get_lib_and_cell(blank, fake):
    """P2 open item: Undine's batch takes ops and reason only; the ops get the tile's lib / cell unless they name
    their own (a hook drawing a sub-cell keeps its cell)."""
    from kit.tt import pins as tp, prepare
    ctx = prepare.Ctx(tp.load(blank), "cs-1", blank.parent, "why")
    ctx.call("batch", ops=[{"tool": "add_box", "args": {"layer": "met1", "box": [0, 0, 1, 1]}},
                           {"tool": "add_box", "args": {"cell": "sub", "layer": "met2", "box": [0, 0, 1, 1]}},
                           {"tool": "run_checks", "args": {}}])
    tool, args = fake.calls[-1]
    assert tool == "batch" and "lib" not in args and "cell" not in args and args["reason"] == "why"
    assert [op["args"].get("lib") for op in args["ops"]] == ["soc_tt_b", "soc_tt_b", None]
    assert [op["args"].get("cell") for op in args["ops"]] == ["tt_b", "sub", None]
