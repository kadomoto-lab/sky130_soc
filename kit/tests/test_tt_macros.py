"""kit/tt/macros.py: pins.cfg byte-equal to today's committed files (V0), flow kit blocks (marked, hash-guarded),
glue RTL from the template."""
from __future__ import annotations

import pytest

from conftest import ROOT, has_undine

pytestmark = pytest.mark.skipif(not has_undine(), reason="needs Undine's Python environment")
CASES = [("soc_tt_sar", "tt_sar8_glue"), ("soc_tt_pll", "tt_pll_glue")]


def _tile(lib):
    from kit.tt import pins as tp
    f = ROOT / "libs" / lib / "tile.yaml"
    if not f.is_file():
        pytest.skip("no tile.yaml")
    return tp.load(f)


@pytest.mark.parametrize("lib,flow", CASES)
def test_pins_cfg_byte_equal_to_todays(lib, flow):
    from kit.tt import macros
    t = _tile(lib)
    committed = ROOT / "flows" / f"{flow}.pins.cfg"
    if not committed.is_file():
        pytest.skip(f"no {committed}")
    m = next(m for m in t.macros if m.flow == flow)
    assert macros.pins_cfg(t, m) == committed.read_text()


@pytest.mark.parametrize("lib,flow", CASES)
def test_flow_head_and_pins_blocks_are_todays_lines(lib, flow):
    from kit.tt import gen
    t = _tile(lib)
    f = ROOT / "flows" / f"{flow}.yaml"
    if not f.is_file():
        pytest.skip(f"no {f}")
    m = next(m for m in t.macros if m.flow == flow)
    found = gen.check_flow_text(t, m, f.read_text())
    assert found["head"] and found["pins"], found
    # sdc: deliberately dir::../../<path> instead of the absolute paths the flow had before (PLL only has one)


def test_markers_update_and_refuse_edits():
    from kit.params import KitError
    from kit.tt import macros
    t = _tile("soc_tt_pll")
    m = t.macros[0]
    text = macros.seed_flow(t, m)
    blocks = macros.find_blocks(text)
    assert {"head", "pins", "sdc"} <= set(blocks)
    assert macros.update_flow(t, m, text) == text
    edited = text.replace("FP_IO_VLENGTH: 2", "FP_IO_VLENGTH: 3")
    assert edited != text
    with pytest.raises(KitError):
        macros.update_flow(t, m, edited)
    assert "dir::../../flows/tt_pll_glue.pins.cfg" in text


def test_glue_rtl_template():
    from kit.tt import macros
    t = _tile("soc_tt_pll")
    sv = macros.glue_rtl(t, t.macros[0])
    assert "module tt_pll_glue" in sv and "{{" not in sv


def test_seed_flow_takes_the_example_flows_settings(tmp_path):
    """P2 open item: a --like copy of the SAR glue keeps BOTTOM_MARGIN_MULT 1 (the kit default 2 is wrong for its
    6-row die); the kit's own variables come from the blocks, never from the example."""
    import yaml
    from kit.tt import macros
    t = _tile("soc_tt_sar")
    m = t.macros[0]
    ex = tmp_path / "tt_sar8_glue.yaml"
    ex.write_text("target: librelane\nvariables:\n  RT_MAX_LAYER: met5\n  FP_PDN_VPITCH: 25\n  BOTTOM_MARGIN_MULT: 1\n"
                  "  IO_PIN_ORDER_CFG: dir::../../flows/tt_sar8_glue.pins.cfg\n  PL_TARGET_DENSITY_PCT: 55\n"
                  "  EXTRA_EXCLUDED_CELLS:\n  - sky130_fd_sc_hd__buf_1\n")
    text = macros.seed_flow(t, m, ex)
    v = yaml.safe_load(text)["variables"]
    assert v["BOTTOM_MARGIN_MULT"] == 1 and v["RT_MAX_LAYER"] == "met4" and v["FP_PDN_VPITCH"] == 25
    assert v["IO_PIN_ORDER_CFG"] == f"dir::../../flows/{m.flow}.pins.cfg"
    assert v["EXTRA_EXCLUDED_CELLS"] == ["sky130_fd_sc_hd__buf_1"] and "flows/tt_sar8_glue.yaml's" in text
    assert macros.update_flow(t, m, text) == text
    plain = macros.seed_flow(t, m)                      # no example: the kit defaults, and why the margins matter
    assert yaml.safe_load(plain)["variables"]["BOTTOM_MARGIN_MULT"] == 2 and "BOTTOM_MARGIN_MULT 1" in plain
