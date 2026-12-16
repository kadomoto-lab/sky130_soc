"""kit/tt/tb.py: tb_common reproduces the examples' benches (V0: semantic equality of the tile environment) and the
kit benches are well formed. Equality is name-free (tb.missing_from): symbols, values, pin nets; the stimulus values
(source waveforms) are taken from each committed bench, the environment (pin model, loads, tile pins) from tile.yaml."""
from __future__ import annotations

import glob
import re
from pathlib import Path

import pytest
import yaml

from conftest import ROOT, has_undine

pytestmark = pytest.mark.skipif(not has_undine(), reason="needs Undine's Python environment (undine.checks)")

# example -> (the bench glob, tile instance, kit net -> the bench's)
EXAMPLES = {
    "soc_tt_sar": (["tb_tt_sar8_dc", "tb_tt_sar8_vref", "tb_tt_sar8_ramp", "tb_tt_sar8_ramp_carry", "tb_tt_sar8_ctl"],
                   "x_tile", {}),
    "soc_tt_pll": (["tb_tt_pll_lock*"], "x1", {"ua0_pin": "ua0", "ua0_pad": "uapad", "ua0_src": "uapad_src"}),
}
# what the library's own benches add on top of the tile environment (benches.py's, not the kit's)
EXTRA_OK = {"soc_tt_sar": ("Bcode", "Ccode")}


def _benches(lib: str, patterns: list[str]) -> list[Path]:
    out = set()
    for pat in patterns:
        for d in glob.glob(str(ROOT / "libs" / lib / pat)):
            f = Path(d) / f"{Path(d).name}.netlist.yaml"
            if f.is_file():
                out.add(f)
    return sorted(out)


def _stimulus(tile, nl: dict, rename: dict) -> dict:
    from kit.tt import tb
    back = {v: k for k, v in rename.items()}
    drive = {}
    for inst in nl["instances"].values():
        if inst["symbol"] == tb.VSRC and inst["pins"].get("m") == "0":
            drive[back.get(inst["pins"]["p"], inst["pins"]["p"])] = str(inst["props"].get("value"))
    sources = {p.net: drive[f"{p.net}_src"] for p in tile.used("ua") if f"{p.net}_src" in drive}
    inputs = {p.net: drive[f"ui{p.index}"] for p in tile.used("ui") if f"ui{p.index}" in drive}
    inputs.update({p.net: drive[f"uio{p.index}"] for p in tile.used("uio") if f"uio{p.index}" in drive})
    return {"sources": sources, "inputs": inputs, "clk": drive.get("clk"), "rst": drive.get("rst_n"),
            "ena": drive.get("ena", "1.8"), "vdd": drive.get("VDPWR")}


@pytest.mark.parametrize("lib", sorted(EXAMPLES))
def test_tb_common_equals_the_examples_benches(lib):
    from kit.tt import pins as tp, tb
    tfile = ROOT / "libs" / lib / "tile.yaml"
    if not tfile.is_file():
        pytest.skip(f"{tfile} absent")
    tile = tp.load(tfile)
    pattern, inst, rename = EXAMPLES[lib]
    benches = _benches(lib, pattern)
    if not benches:
        pytest.skip(f"no committed benches {pattern} in libs/{lib}")
    for f in benches:
        nl = yaml.safe_load(f.read_text())
        st = _stimulus(tile, nl, rename)
        kit = tb.tb_common(tile, tile_inst=inst, **st)
        miss, extra = tb.missing_from(kit, nl["instances"], rename)
        assert not miss, f"{f.parent.name}: the kit makes instances the bench lacks: {miss}"
        names = {k for k, v in nl["instances"].items()
                 if tb.signature({k: v})[0] in extra}
        assert names <= set(EXTRA_OK.get(lib, ())), f"{f.parent.name}: bench instances the kit lacks: {sorted(names)}"


def test_kit_benches_of_the_sar_tile():
    from kit.tt import pins as tp, tb
    tfile = ROOT / "libs" / "soc_tt_sar" / "tile.yaml"
    if not tfile.is_file():
        pytest.skip("no SAR tile.yaml")
    tile = tp.load(tfile)
    bs = {b.name: b for b in tb.kit_benches(tile)}
    assert set(bs) == {"tb_tt_sar8_kit_supply", "tb_tt_sar8_kit_ena", "tb_tt_sar8_kit_pins"}
    assert any("idd_off" in ln for ln in bs["tb_tt_sar8_kit_ena"].code)
    ena = [i for i in bs["tb_tt_sar8_kit_ena"].insts if i.pins.get("p") == "ena"]
    assert ena and ena[0].props["value"] == "0"
    code = bs["tb_tt_sar8_kit_pins"].code
    drops = [ln for ln in code if ln.startswith(".meas") and "_drop " in ln]
    assert len(drops) == 3 and "ua2_drop param='ua2_src-ua2_pin'" in " ".join(drops)
    # K-1: no differential vector v(a,b) (ngspice cannot measure one under Undine's .save list)
    assert not any(re.search(r"v\([^()]*,[^()]*\)", ln) for ln in code), code
    assert "E_kit_ua2 kit_ua2_drop 0 vin_src vin_pin 1" in code
    assert ".meas tran ua2_drop_max MAX v(kit_ua2_drop) FROM=1150n TO=3150n" in code
    ids = [s["id"] for s in tb.kit_specs(tile)]
    assert ids == ["s_kit_idd", "s_kit_idd_off", "s_kit_ua0", "s_kit_ua1", "s_kit_ua2"]


def test_pin_model_and_waveforms():
    from kit.tt import tb
    assert tb.clock_pulse(10_000_000) == "PULSE(0 1.8 50n 0.2n 0.2n 49.8n 100n)"
    assert tb.reset_pwl(150) == "PWL(0 0 150n 0 150.2n 1.8)"
    assert tb.TT_DEFAULT == {"r_src": "50", "c_pad": "4.5p", "r_mux": "500", "c_tile": "0.5p"}
