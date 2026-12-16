"""kit/tt/simplan.py: stand-ins first, schematic, then post-layout; longest first within a pass."""
from __future__ import annotations

import pytest

from conftest import ROOT, has_undine, skip_without_packages

pytestmark = pytest.mark.skipif(not has_undine(), reason="needs Undine's Python environment")


def _tile(lib, packages: bool = False):
    from kit.tt import pins as tp
    f = ROOT / "libs" / lib / "tile.yaml"
    if not f.is_file():
        pytest.skip("no tile.yaml")
    if packages:                    # pass 1's stand-ins come from the package cells' intents
        skip_without_packages(f)
    return tp.load(f)


def test_sar_plan_order_and_arguments():
    from kit.tt import simplan
    t = _tile("soc_tt_sar", packages=True)
    calls = simplan.plan(t)
    passes = [c["pass"] for c in calls]
    assert passes == sorted(passes) and set(passes) == {1, 2, 3}
    p1 = [c for c in calls if c["pass"] == 1]
    assert all(c["args"]["substitute"].get("sky130_ana_ip/ana_cdac8") == "sky130_ana_ip/ana_cdac8_beh" for c in p1)
    p3 = [c for c in calls if c["pass"] == 3]
    assert {(c["args"]["corners"][0], c["args"]["temps"][0]) for c in p3} == {("tt", 27)}     # decision 5a refresh
    assert all(c["args"]["conditions"]["options.maxstep"] == ["0.05n"] for c in p3)
    full = [c for c in simplan.plan(t, "full") if c["pass"] == 3]
    assert len({(c["args"]["corners"][0], c["args"]["temps"][0]) for c in full}) == 5          # sim.corners.postlayout
    for p in (2, 3):
        known = [c["est_s"] for c in calls if c["pass"] == p and c["est_s"] is not None]
        assert known == sorted(known, reverse=True)
    text = simplan.text(t)
    assert text.index("## pass 1") < text.index("## pass 2") < text.index("extract_parasitics")


def test_pll_postlayout_refresh_and_full():
    from kit.tt import simplan
    t = _tile("soc_tt_pll")
    p3 = [c for c in simplan.plan(t) if c["pass"] == 3]
    assert p3 and all(c["args"]["extracted"] == ["soc_tt_pll/pll_ana"] for c in p3)
    assert all(c["args"]["conditions"]["pll_glue_beh/Cvco.value"] == ["16f"] for c in p3)
    assert all(c["args"]["corners"] == ["tt"] and c["args"]["temps"] == [27] and c["runs"] == 1 for c in p3)
    assert len(p3) == len({c["testbench"] for c in p3})                       # one call per testbench
    full = [c for c in simplan.plan(t, "full") if c["pass"] == 3]
    assert sum(c["runs"] for c in full) > sum(c["runs"] for c in p3)          # each spec's own corners
    assert "decision 5a" in simplan.text(t) and "the full set" in simplan.text(t, "full")
