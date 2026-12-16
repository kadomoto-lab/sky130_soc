"""kit/params.py: tile.yaml validation (no geometry, unknown keys refused, ranges and buses, ties)."""
from __future__ import annotations

import copy
from pathlib import Path

import pytest

from kit import params as P
from kit.params import KitError

SIZES = {"ui": 8, "uo": 8, "uio": 8, "ua": 6}
BASE = {
    "kind": "tt-analog-tile", "lib": "soc_x", "cell": "tt_x", "top_module": "tt_um_test_x", "tiles": "1x2",
    "info": {"title": "x", "author": "a", "language": "Analog", "clock_hz": 0, "description": "d"},
    "pins": {"ua": {0: {"net": "vin", "desc": "input"}}, "ui": {0: {"net": "start", "desc": "go"}},
             "uo": {"0..3": {"net": "code[{i}]", "desc": "bit {i}"}, "4..7": "tie0"},
             "uio": {0: {"net": "done", "dir": "out", "desc": "done"}}},
}
PATH = Path("/p/demo/libs/soc_x/tile.yaml")


def v(raw, sizes=SIZES):
    return P.validate(raw, PATH, sizes)


def test_base_tile():
    t = v(copy.deepcopy(BASE))
    assert t.lib == "soc_x" and t.top_module == "tt_um_test_x"
    assert [p.net for p in t.used("uo")] == ["code[0]", "code[1]", "code[2]", "code[3]"]
    assert t.pins["uo"][2].desc == "bit 2"
    assert t.pins["uo"][5].tie == 0 and not t.pins["uo"][5].used
    assert t.pins["uio"][3].tie == 0                     # unmapped outputs default to tied low
    assert t.pins["uio"][0].tt("oe") == "uio_oe[0]" and t.pins["uio"][0].tt() == "uio_out[0]"
    assert t.analog_pins == 1
    assert t.project_dir == Path("/p/demo") and t.lib_dir == Path("/p/demo/libs/soc_x")


@pytest.mark.parametrize("where,key", [((), "routes"), (("info",), "x"), (("pins", "ui", 0), "at"),
                                       ((), "stripes"), (("pins",), "diodes")])
def test_geometry_is_refused_anywhere(where, key):
    raw = copy.deepcopy(BASE)
    d = raw
    for w in where:
        d = d[w]
    d[key] = 1
    with pytest.raises(KitError, match=key):
        v(raw)


def test_unknown_key_and_every_problem_listed():
    raw = copy.deepcopy(BASE)
    raw["colour"] = "red"
    raw["info"]["mood"] = "good"
    with pytest.raises(KitError) as e:
        v(raw)
    assert "colour" in str(e.value) and "mood" in str(e.value)


def test_pin_overflow_and_bad_top():
    raw = copy.deepcopy(BASE)
    raw["pins"]["uo"] = {"0..9": {"net": "q[{i}]"}}
    with pytest.raises(KitError, match="too many nets|do not exist"):
        v(raw)
    raw = copy.deepcopy(BASE)
    raw["top_module"] = "my_top"
    with pytest.raises(KitError, match="top_module"):
        v(raw)


def test_ranges_with_offsets_and_buses():
    raw = copy.deepcopy(BASE)
    raw["pins"]["ui"] = {"2..4": {"net": "div[{i-2}]", "desc": "div {i-2}"}}
    t = v(raw)
    assert [t.pins["ui"][i].net for i in (2, 3, 4)] == ["div[0]", "div[1]", "div[2]"]
    assert P.expand_bus("div[0:2]") == ["div[0]", "div[1]", "div[2]"]
    assert P.expand_bus("d[3:1]") == ["d[3]", "d[2]", "d[1]"]


def test_macro_die_and_sides_allowed_paths_relative():
    raw = copy.deepcopy(BASE)
    raw["macros"] = [{"cell": "tt_x_glue", "rtl": "tt_x_glue/tt_x_glue.sv", "sdc": "../../flows/g.sdc", "flow": "g",
                      "die": [50, 20], "period_ns": 20, "tt_pins": ["uo_out"],
                      "sides": {"S": {"min_distance": 4.14, "pins": ["a", "b[0:1]"]}}}]
    t = v(raw)
    assert t.macros[0].die == (50, 20) and t.macros[0].sides["S"]["pins"] == ["a", "b[0:1]"]
    raw["macros"][0]["rtl"] = "/abs/glue.sv"
    with pytest.raises(KitError, match="rtl"):
        v(raw)


def test_unsized_parse_for_feasibility():
    raw = copy.deepcopy(BASE)
    raw["pins"]["ua"] = {"0..6": {"net": "a{i}", "desc": "x"}}
    t = v(raw, None)                      # feasibility reads it unsized to say how many pins are missing
    assert len(t.used("ua")) == 7


def test_the_examples_validate():
    from conftest import ROOT
    for lib in ("soc_tt_sar", "soc_tt_pll"):
        f = ROOT / "libs" / lib / "tile.yaml"
        if f.is_file():
            t = P.load(f, SIZES)
            assert t.lib == lib


def test_signoff_target_is_the_tt_analog_one():
    raw = copy.deepcopy(BASE)
    raw["signoff"] = {"target": "tt-sky130-analog"}
    assert v(raw).signoff["target"] == "tt-sky130-analog"
    raw["signoff"] = {"target": "caravel"}
    with pytest.raises(KitError, match="signoff.target"):
        v(raw)
