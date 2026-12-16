"""python -m kit.tt: the steps on a scratch project (no server): gen is idempotent, docs writes the pin block,
prepare refuses an unregistered library before opening anything, blank templates render."""
from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest

from conftest import has_undine

pytestmark = pytest.mark.skipif(not has_undine(), reason="needs Undine's Python environment")


@pytest.fixture
def blank(project):
    from kit.tt import blank
    lib = project / "libs" / "soc_tt_b"
    lib.mkdir()
    for n, t in blank.files("soc_tt_b", "tt_b", "tt_um_test_b", project="demo", author="me").items():
        (lib / n).write_text(t)
    return lib / "tile.yaml"


def test_blank_template_renders(blank):
    text = blank.read_text()
    assert "{{" not in text and "top_module: tt_um_test_b" in text
    assert "def assemble(ctx)" in (blank.parent / "assemble.py").read_text()


def test_blank_is_feasible_and_docs_block(blank, capsys):
    from kit.tt.__main__ import main
    assert main([str(blank), "feasibility"]) == 0
    assert main([str(blank), "docs"]) == 0
    info = (blank.parent / "info.md").read_text()
    assert "BEGIN kit block tt-pins" in info and "`uo_out[0]` | tied low | |" in info
    assert main([str(blank), "docs"]) == 0
    assert "pin table unchanged" in capsys.readouterr().out


def test_gen_dry_run_writes_nothing(blank):
    from kit.tt import gen
    before = sorted(p.name for p in blank.parent.rglob("*"))
    log = gen.run(blank, dry=True)
    assert sorted(p.name for p in blank.parent.rglob("*")) == before
    assert any("tt_b.intent.yaml" in ln for ln in log)


def test_prepare_refuses_an_unregistered_library(blank, capsys):
    from kit.tt.__main__ import main
    assert main([str(blank), "prepare"]) == 2
    assert "not in project.json" in capsys.readouterr().err


def test_prepare_dry_run_lists_the_calls(blank, capsys):
    from kit.tt.__main__ import main
    pj = blank.parents[2] / "project.json"
    d = json.loads(pj.read_text())
    d["libraries"]["soc_tt_b"] = "libs/soc_tt_b"
    pj.write_text(json.dumps(d))
    assert main([str(blank), "prepare", "--dry-run"]) == 0
    out = capsys.readouterr().out
    assert "(dry) tt_frame" in out and "(dry) tt_tie_row" in out and "open: review and apply" in out


def test_sar_prepare_hardens_the_schematic_glue(capsys):
    """Review finding 3: a `source: schematic` macro is a LibreLane run too (P&R of the schematic's netlist)."""
    from conftest import ROOT
    from kit.tt.__main__ import main
    from conftest import skip_without_packages
    f = ROOT / "libs" / "soc_tt_sar" / "tile.yaml"
    skip_without_packages(f)
    assert main([str(f), "prepare", "--dry-run", "--skip", "blocks,assemble"]) == 0
    out = capsys.readouterr().out
    assert '(dry) run_librelane {"flow": "tt_sar8_glue"}' in out
    assert '(dry) import_layout' in out and '"replace": ["tt_sar8_glue"]' in out
