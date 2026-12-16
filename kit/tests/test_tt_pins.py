"""kit/tt/pins.py: the TT pin data come from Undine (TT_PIN_GROUPS, tt_template, tt_analog_pin_rects), never from a
literal table in the kit; the export params / pinout match today's committed bundles."""
from __future__ import annotations

import re
from pathlib import Path

import pytest

from conftest import ROOT, has_undine

PINS_PY = Path(__file__).resolve().parents[1] / "tt" / "pins.py"
needs_undine = pytest.mark.skipif(not has_undine(), reason="needs Undine's Python environment")


def test_pins_py_has_no_literal_pin_table():
    """V0 (grep): no pin coordinates, pitches, group sizes or die sizes written into pins.py."""
    text = PINS_PY.read_text()
    code = "\n".join(ln.split("#")[0] for ln in text.splitlines())
    assert not re.search(r"\b(30\.82|2\.76|161(\.0+)?|225\.76|334\.88)\b", code), "a TT coordinate / size literal"
    assert not re.search(r"[\"'](ui|uo|uio|ua)[\"']\s*:\s*\d", code), "a pin-group size table"
    assert not re.search(r"uio_oe\[7\][^\n]*\d+\.\d+", code), "a pin position"
    for sym in ("TT_PIN_GROUPS", "tt_template", "tt_analog_pin_rects"):
        assert sym in text, f"pins.py should take {sym} from Undine"


@needs_undine
def test_sizes_and_top_row_from_undine():
    from undine.checks import tapeout
    from kit.tt import pins as tp
    assert tp.sizes() == dict(tapeout.TT_PIN_GROUPS)
    w, h = tp.die_um("1x2")
    assert (round(w, 2), round(h, 2)) == (161.0, 225.76)
    assert tp.die_um("2x2")[0] == pytest.approx(334.88)


@needs_undine
@pytest.mark.parametrize("lib,x", [("soc_tt_sar", 30.36), ("soc_tt_pll", 74.52)])
def test_macro_x_under_the_pin_row(lib, x):
    from kit.tt import pins as tp
    f = ROOT / "libs" / lib / "tile.yaml"
    if not f.is_file():
        pytest.skip("no tile.yaml")
    t = tp.load(f)
    edge = tp.n_edge(t, t.macros[0])
    assert edge["x_um"] == pytest.approx(x)


@needs_undine
@pytest.mark.parametrize("lib", ["soc_tt_sar", "soc_tt_pll"])
def test_pinout_matches_todays_info_yaml(lib):
    import yaml
    from kit.tt import pins as tp
    f = ROOT / "libs" / lib / "tile.yaml"
    if not f.is_file():
        pytest.skip("no tile.yaml")
    t = tp.load(f)
    info = ROOT / "tapeout" / t.top_module / "info.yaml"
    if not info.is_file():
        pytest.skip(f"no {info}")
    want = yaml.safe_load(info.read_text())["pinout"]
    got = yaml.safe_load("pinout:\n" + "\n".join(tp.pinout_lines(t)))["pinout"]
    assert got == want


@needs_undine
def test_free_pin_table_and_md_table():
    from kit.tt import pins as tp
    f = ROOT / "libs" / "soc_tt_sar" / "tile.yaml"
    if not f.is_file():
        pytest.skip("no tile.yaml")
    t = tp.load(f)
    rows, over = tp.count_table(t)
    assert not over
    md = tp.info_md_table(t)
    assert md.startswith("| Pin | Net | Description |") and "| `ua[2]` | `vin` |" in md
