"""kit/tt/feasibility.py: examples A and B pass; the three fixtures are refused for the stated reasons."""
from __future__ import annotations

from pathlib import Path

import pytest

from conftest import ROOT, has_undine, skip_without_packages

pytestmark = pytest.mark.skipif(not has_undine(), reason="needs Undine's Python environment")
FX = Path(__file__).resolve().parent / "fixtures" / "tt" / "proj" / "libs"


@pytest.mark.parametrize("lib", ["soc_tt_sar", "soc_tt_pll"])
def test_examples_are_feasible(lib):
    from kit.tt import feasibility
    f = ROOT / "libs" / lib / "tile.yaml"
    skip_without_packages(f)
    rep = feasibility.run(f)
    assert rep.ok, rep.text()
    assert 0 < rep.area_um2 < rep.die_um2


@pytest.mark.parametrize("fx,rules", [("fx_ldo", {"supply", "external", "load"}), ("fx_nets", {"pins"}),
                                      ("fx_big", {"area"})])
def test_fixtures_are_refused(fx, rules):
    from kit.tt import feasibility
    rep = feasibility.run(FX / fx / "tile.yaml")
    assert not rep.ok
    refused = {f.rule for f in rep.findings if f.refuse}
    assert rules <= refused, rep.text()
    assert "not feasible" in rep.text()


def test_cli_exit_code(capsys):
    from kit.tt.__main__ import main
    assert main([str(FX / "fx_nets" / "tile.yaml"), "feasibility"]) == 2
    assert "REFUSED [pins]" in capsys.readouterr().out
