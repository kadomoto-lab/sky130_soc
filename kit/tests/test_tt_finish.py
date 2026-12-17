"""prepare / finish around the human apply (D8): finish refuses unless the prepare changeset is applied."""
from __future__ import annotations

import json
import os

import pytest

from conftest import has_undine
from kit.params import KitError

pytestmark = pytest.mark.skipif(not has_undine(), reason="needs Undine's Python environment")


class FakeEnv:
    def __init__(self, state):
        self.state, self.calls = state, []

    def changeset_state(self, cid):
        return self.state

    def http(self, *a, **k):            # nothing past the refusal may reach the server
        self.calls.append(a)
        raise AssertionError(f"finish called the server: {a}")


@pytest.fixture
def tile(project):
    from kit.tt import blank, pins as tp
    lib = project / "libs" / "soc_tt_b"
    lib.mkdir()
    for n, t in blank.files("soc_tt_b", "tt_b", "tt_um_test_b", project="demo").items():
        (lib / n).write_text(t)
    return tp.load(lib / "tile.yaml")


@pytest.mark.parametrize("state", ["open", "discarded", "unknown"])
def test_finish_refuses_unless_applied(tile, monkeypatch, state):
    from kit.tt import finish, prepare
    fake = FakeEnv(state)
    monkeypatch.setattr(prepare, "_env", lambda: fake)
    monkeypatch.setattr(finish, "_env", lambda: fake)
    prepare.write_state(tile, {"changeset": "cs-x", "lib": tile.lib})
    with pytest.raises(KitError, match=f"cs-x is {state}, not applied"):
        finish.run(tile.path)
    assert not fake.calls


def test_finish_without_prepare(tile, monkeypatch):
    from kit.tt import finish, prepare
    fake = FakeEnv("applied")
    monkeypatch.setattr(finish, "_env", lambda: fake)
    with pytest.raises(KitError, match="no prepare changeset"):
        finish.run(tile.path)


def test_applied_passes_the_gate(tile, monkeypatch):
    from kit.tt import finish, prepare
    monkeypatch.setattr(finish, "_env", lambda: FakeEnv("applied"))
    prepare.write_state(tile, {"changeset": "cs-y"})
    pj = tile.project_dir / "project.json"
    meta = json.loads(pj.read_text())
    meta["libraries"][tile.lib] = f"libs/{tile.lib}"           # what the apply did
    pj.write_text(json.dumps(meta))
    assert finish.require_applied(tile, None) == "cs-y"


def test_gate_line_names_which_changeset_it_checked(tile):
    """The first line must not read as "the changeset just applied": it names the prepare changeset (or the one
    given with --changeset) and says the current design is signed off."""
    from kit.tt import finish
    line = finish.gate_line(tile, "cs-y", None)
    assert line.startswith("prepare changeset cs-y is applied; signing off soc_tt_b/tt_b (tt_um_test_b)")
    assert "as it is in the project now" in line
    assert finish.gate_line(tile, "cs-z", "cs-z").startswith("changeset cs-z (--changeset) is applied")


@pytest.mark.server
def test_finish_refuses_on_a_real_open_changeset():
    """Against the server: KIT_TT_TILE (a tile.yaml in the project the server serves) whose last prepare's changeset
    is still open, e.g. the scratch project's. Never opens a changeset itself."""
    f = os.environ.get("KIT_TT_TILE")
    if not f:
        pytest.skip("set KIT_TT_TILE to a tile.yaml whose prepare changeset is open")
    from kit.tt import finish, pins as tp, prepare
    tile = tp.load(f)
    cid = prepare.read_state(tile).get("changeset")
    assert cid, "no prepare state"
    from kit import env
    assert env.changeset_state(cid) == "open"
    with pytest.raises(KitError, match="not applied"):
        finish.run(f)


def test_connectivity_warnings_name_unbound_instances():
    from kit.tt import finish
    w = finish.conn_warnings({"ok": True, "errors": [], "schematic": True, "not_in_schematic": ["x_extra"],
                              "warnings": ["label foo floats"]})
    assert any("x_extra" in s for s in w) and "label foo floats" in w
    assert finish.conn_warnings({"ok": True, "schematic": True}) == []
