"""P2c open items of kit.tt (K-2 .. K-12): the gen offers and dry runs, the scratch-aware macro-name check, the
per-tile repo notes, the post-layout extraction settings, the framed-tile guard of prepare, finish's placeholder warning
and poll back-off, the blank template's labels and ua[0], and the ua rule of feasibility / finish."""
from __future__ import annotations

import json
import re

import pytest
import yaml

from conftest import has_undine
from kit.params import KitError

pytestmark = pytest.mark.skipif(not has_undine(), reason="needs Undine's Python environment")


@pytest.fixture
def blank(project):
    from kit.tt import blank
    lib = project / "libs" / "soc_tt_b"
    lib.mkdir()
    for n, t in blank.files("soc_tt_b", "tt_b", "tt_um_test_b", project="demo", author="me").items():
        (lib / n).write_text(t)
    pj = project / "project.json"                  # registered: the benches resolve the top symbol
    d = json.loads(pj.read_text())
    d["libraries"]["soc_tt_b"] = "libs/soc_tt_b"
    pj.write_text(json.dumps(d))
    return lib / "tile.yaml"


def _edit(path, fn):
    raw = yaml.safe_load(path.read_text())
    fn(raw)
    path.write_text(yaml.safe_dump(raw, sort_keys=False))


# ------------------------------------------------------------------------------------- K-9 / K-12: the blank template


class RecCtx:
    """A ctx that records the calls of an assemble hook and answers like the tools do."""
    def __init__(self, tile):
        self.tile, self.lib, self.cell, self.calls = tile, tile.lib, tile.cell, []

    def call(self, tool, **args):
        self.calls.append((tool, args))
        return {"diode_um": [141.0, 21.4], "layer": "met2"} if tool == "tt_antenna_diode" else {}

    def log(self, text):
        pass


def _assemble(tile):
    import importlib.util
    spec = importlib.util.spec_from_file_location("blank_assemble", tile.lib_dir / "assemble.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    ctx = RecCtx(tile)
    mod.assemble(ctx)
    return ctx.calls


def test_blank_template_labels_every_input_it_does_not_connect(blank):
    """K-9: every ipin / iopin port of the schematic (kit/tt/pins.ports) is labelled in the layout: by tt_frame's
    labels or by the tt_connect_pin that wires it; the outputs are the tie row's; LVS matches labelled pins only."""
    from kit.tt import pins as tp
    tile = tp.load(blank)
    calls = _assemble(tile)
    tools = [t for t, _ in calls]
    assert tools[0] == "tt_frame" and tools[-1] == "tt_tie_row"
    labels = set(calls[0][1].get("labels") or [])
    connected = {a["pin"] for t, a in calls if t == "tt_connect_pin"}
    ports = tp.ports(tile)
    need = {n for n, t in ports if t in ("ipin", "iopin") and n not in ("VDPWR", "VGND")}
    assert need - labels - connected == set(), f"unlabelled ports: {need - labels - connected}"
    assert labels & connected == set(), "a pin both labelled by the frame and wired by tt_connect_pin"
    assert labels == {"clk", "rst_n", "ena"} and connected == {"ua[0]"}
    tied = {p for p, _ in tp.tied_outputs(tile)}
    assert {n for n, t in ports if t == "opin"} == tied           # tt_tie_row ties (and labels) every output
    dio = [a for t, a in calls if t == "tt_antenna_diode"]
    assert dio and dio[0]["net"] == "ua[0]"                       # the diode's schematic net is the port's
    cp = [a for t, a in calls if t == "tt_connect_pin"][0]
    assert cp["to"] == [141.0, 21.4] and cp["to_layer"] == "met2"


def test_blank_template_uses_ua0_and_is_feasible(blank, capsys):
    """K-12: the blank tile uses ua[0] (analog_pins 1), so TT's precheck checks it against the analog template."""
    from kit.tt import feasibility, pins as tp
    tile = tp.load(blank)
    assert tile.analog_pins == 1 and tp.ua_problems(tile) == []
    rep = feasibility.run(blank)
    assert rep.ok, rep.text()
    assert tp.export_params(tile)["analog_pins"] == "1"


def test_no_ua_pin_is_refused_early(blank, monkeypatch):
    """K-12: analog_pins 0 is refused by feasibility (exit 2) and by finish before anything else runs."""
    from kit.tt import feasibility, finish, pins as tp, prepare
    from kit.tt.__main__ import main
    _edit(blank, lambda r: (r["pins"].pop("ua"), r.__setitem__("sim", {})))
    rep = feasibility.run(blank)
    assert not rep.ok and {f.rule for f in rep.findings if f.refuse} == {"ua"}
    assert "Unexpected pin ua[0..7]" in rep.text() and "tt_block_1x2_pg.def" in rep.text()
    assert main([str(blank), "feasibility"]) == 2
    no_server = lambda: (_ for _ in ()).throw(AssertionError("server asked"))
    monkeypatch.setattr(prepare, "_env", no_server)
    monkeypatch.setattr(finish, "_env", no_server)            # finish imports _env from prepare
    with pytest.raises(KitError, match="analog_pins 0"):
        finish.run(blank, echo=False)


def test_a_gap_below_the_highest_ua_pin_is_refused(blank):
    from kit.tt import feasibility, pins as tp
    _edit(blank, lambda r: (r["pins"]["ua"].__setitem__(2, r["pins"]["ua"].pop(0)),
                            r.__setitem__("sim", {"sources": {"ua0": "0.9"}})))
    tile = tp.load(blank)
    assert tile.analog_pins == 3
    probs = tp.ua_problems(tile)
    assert probs and "ua[0, 1] unused below ua[2]" in probs[0]
    assert {f.rule for f in feasibility.run(blank).findings if f.refuse} == {"ua"}


# ------------------------------------------------------------------------------------------- K-4: gen dry / blocks


def test_gen_dry_run_after_gen_reports_nothing(blank):
    from kit.tt import gen
    gen.run(blank)
    before = {p: p.read_bytes() for p in blank.parent.rglob("*") if p.is_file()}
    log = gen.run(blank, dry=True)
    assert not [ln for ln in log if ln.startswith(("would", "seeding"))], log
    assert log[0] == "dry run: nothing would change"
    assert {p: p.read_bytes() for p in blank.parent.rglob("*") if p.is_file()} == before


def test_gen_dry_run_names_only_the_changed_file(blank):
    from kit.tt import gen
    gen.run(blank)
    _edit(blank, lambda r: r["sim"].__setitem__("sources", {"ua0": "0.5"}))     # only the benches' sources change
    log = gen.run(blank, dry=True)
    would = [ln for ln in log if ln.startswith("would")]
    assert would and all("tb_tt_b_kit_" in ln and ln.endswith(".sch") for ln in would), log


def test_gen_dry_run_says_it_would_refuse_an_edited_kit_file(blank):
    from kit.tt import gen
    gen.run(blank)
    f = blank.parent / "tb_tt_b_kit_ena" / "tb_tt_b_kit_ena.intent.yaml"
    f.write_text(f.read_text() + "# edited\n")
    log = gen.run(blank, dry=True)
    assert any(ln.startswith("would refuse (edited") and "tb_tt_b_kit_ena.intent.yaml" in ln for ln in log), log


def test_gen_show_blocks_writes_nothing(project):
    from kit.tt import gen
    from conftest import ROOT
    src = ROOT / "libs" / "soc_tt_sar" / "tile.yaml"
    if not src.is_file():
        pytest.skip("no SAR tile.yaml")
    lib = project / "libs" / "soc_tt_sar"
    lib.mkdir()
    (lib / "tile.yaml").write_text(src.read_text())
    before = sorted(p.relative_to(project).as_posix() for p in project.rglob("*"))
    log = gen.run(lib / "tile.yaml", show_blocks=True)
    assert sorted(p.relative_to(project).as_posix() for p in project.rglob("*")) == before
    assert any(ln.startswith("--- tt_sar8_glue.yaml: kit.tt") for ln in log)


# ------------------------------------------------------------------------------------------ K-2: kit bench specs


def test_gen_offers_the_kit_specs_for_an_existing_intent(blank):
    from kit.tt import gen
    intent = blank.parent / "tt_b" / "tt_b.intent.yaml"
    intent.parent.mkdir()
    intent.write_text(yaml.safe_dump({"version": 1, "notes": "mine", "items": [
        {"id": "s1", "kind": "spec", "text": "x", "spec": {"measure": "idd", "testbench": "tb_tt_b_kit_supply",
                                                           "max": 1e-4}}]}))
    before = intent.read_text()
    log = gen.run(blank)
    assert intent.read_text() == before                       # never edited
    offer = [ln for ln in log if ln.startswith("offer:")]
    assert offer and "s_kit_idd_off" in offer[0] and "s_kit_ua0" in offer[0] and "s_kit_idd," not in offer[0]
    calls = gen.run(blank, kit_specs=True)
    adds = [ln for ln in calls if ln.startswith("add_intent ")]
    assert len(adds) == 2 and intent.read_text() == before
    a = json.loads(adds[0].split(" ", 1)[1])
    assert a["lib"] == "soc_tt_b" and a["cell"] == "tt_b" and a["kind"] == "spec" and a["spec"]["testbench"]


def test_gen_kit_specs_without_or_with_a_full_intent(blank):
    from kit.tt import gen
    assert "gen seeds" in gen.run(blank, kit_specs=True)[0]
    gen.run(blank)                                             # seeds the intent with every s_kit_*
    assert "every kit bench spec" in gen.run(blank, kit_specs=True)[0]
    assert not [ln for ln in gen.run(blank) if ln.startswith("offer:")]



def test_kit_spec_calls_give_the_item_a_reason(blank):
    """add_intent stores the item's reason from `why`; `reason` is the operation's (Undine agent_tools.add_intent)."""
    from kit.tt import gen, pins as tp
    from kit.tt import tb
    tile = tp.load(blank)
    calls = gen.kit_spec_calls(tile, tb.kit_specs(tile)[:1])
    args = json.loads(calls[0].split(" ", 1)[1])
    assert args["why"].startswith("kit bench spec s_kit_") and args["reason"] and args["kind"] == "spec"


def test_missing_package_cells_reads_both_block_forms(tmp_path):
    from conftest import missing_package_cells
    lib = tmp_path / "prj" / "libs" / "t"
    (tmp_path / "prj" / "libs" / "pkg" / "here").mkdir(parents=True)
    lib.mkdir()
    for blocks in ([{"x1": "pkg/here"}, {"x2": "pkg/gone"}], {"x1": "pkg/here", "x2": "pkg/gone"}):
        (lib / "tile.yaml").write_text(yaml.safe_dump({"blocks": blocks}))
        assert missing_package_cells(lib / "tile.yaml") == ["pkg/gone"]

# --------------------------------------------------------------------------------- K-6: scratch libraries skipped


def _with_macro(project, lib, scratch):
    from kit.tt import blank as b
    d = project / "libs" / lib
    d.mkdir()
    for n, t in b.files(lib, f"tt_{lib[-1]}", f"tt_um_test_{lib[-1]}", project="demo").items():
        (d / n).write_text(t)
    def fn(r):
        r["macros"] = [{"cell": "shared_glue", "rtl": "shared_glue.sv", "die": [40, 16], "clock": {"port": "none"},
                        "tt_pins": ["uo_out"]}]
        if scratch:
            r["scratch"] = True
    _edit(d / "tile.yaml", fn)
    return d / "tile.yaml"


def test_macro_names_of_a_scratch_library_do_not_count(project):
    from kit.tt import gen, pins as tp
    real = _with_macro(project, "soc_tt_r", scratch=False)
    copy = _with_macro(project, "soc_tt_k", scratch=True)
    assert gen.check_macro_names(tp.load(real)) == []          # the scratch copy is not counted
    assert gen.check_macro_names(tp.load(copy))                # the copy still may not rewrite the real flow
    _edit(copy, lambda r: r.pop("scratch"))
    assert gen.check_macro_names(tp.load(real))                # two real tiles: refused as before


# ------------------------------------------------------------------------------------------- K-3: repo notes


def test_readme_appends_the_library_notes(blank, project):
    from kit.tt import pins as tp, repo
    tile = tp.load(blank)
    b = project / "tapeout" / "tt-sky130-analog" / "tt_um_test_b-1"
    v = {"TT_GDS_ACTION_REF": "ttsky27a", "TT_TOOLS_COMMIT": "0" * 40, "TT_PDK_COMMIT": "1" * 40,
         "TT_PRECHECK_IMAGE": "img"}
    plain = repo.readme(tile, b, "2" * 40, v, ["gds"])
    assert "repo.md" not in plain
    (blank.parent / "repo.md").write_text("## How to submit\n\n1. Push.\n")
    text = repo.readme(tile, b, "2" * 40, v, ["gds"])
    assert text.startswith(plain.rstrip("\n")) and text.rstrip().endswith("1. Push.")
    assert "libs/soc_tt_b/repo.md" in text


# --------------------------------------------------------------------------- K-7: per-cell extraction settings


def test_postlayout_extract_settings_and_sim_plan(blank):
    from kit.tt import pins as tp, simplan
    def fn(r):
        r["sim"]["postlayout"] = {"extracted": ["soc_tt_b/ana"], "extract": {
            "soc_tt_b/ana": {"mode": "rc", "res_nets": ["VCTRL", "VZ"], "res_threshold_ohm": 1}}}
    _edit(blank, fn)
    tile = tp.load(blank)
    calls = simplan.extract_calls(tile)
    assert [t for t, _ in calls] == ["lvs", "netgen-lvs", "extract_parasitics"]
    assert calls[2][1] == {"lib": "soc_tt_b", "cell": "ana", "mode": "rc", "res_nets": ["VCTRL", "VZ"],
                           "res_threshold_ohm": 1}
    # the printed plan: pass 3 needs a spec of the top; one in a seeded intent is enough
    intent = blank.parent / "tt_b" / "tt_b.intent.yaml"
    intent.parent.mkdir()
    intent.write_text(yaml.safe_dump({"version": 1, "items": [{"id": "s1", "kind": "spec", "text": "x", "spec": {
        "measure": "idd", "testbench": "tb_x", "max": 1, "corners": ["tt"], "temps": [27]}}]}))
    text = simplan.text(tile)
    i = [k for k, ln in enumerate(text.split("\n")) if ln.startswith(("lvs ", "netgen-lvs ", "extract_parasitics ",
                                                                    "check_specs "))]
    lines = [text.split("\n")[k] for k in i]
    p3 = lines[lines.index(next(ln for ln in lines if ln.startswith("lvs "))):]
    assert p3[0].startswith("lvs ") and p3[1].startswith("netgen-lvs ") and '"res_nets": ["VCTRL", "VZ"]' in p3[2]
    assert p3[3].startswith("check_specs ") and '"extracted": ["soc_tt_b/ana"]' in p3[3]


@pytest.mark.parametrize("bad,msg", [
    ({"extract": {"soc_tt_b/other": {"mode": "rc"}}}, "not an extracted cell"),
    ({"extract": {"soc_tt_b/tt_b": {"mode": "rcx"}}}, "mode: c or rc"),
    ({"extract": {"soc_tt_b/tt_b": {"res_nets": ["A"]}}}, "only with mode rc"),
    ({"extract": {"soc_tt_b/tt_b": {"mode": "rc", "res_nets": "A"}}}, "a list of net names"),
    ({"extract": {"soc_tt_b/tt_b": {"mode": "c", "speed": 1}}}, "speed"),
    ({"extracted": ["soc_tt_b/tt_b"], "foo": 1}, "foo"),
])
def test_postlayout_extract_is_validated(blank, bad, msg):
    from kit.tt import pins as tp
    _edit(blank, lambda r: r["sim"].__setitem__("postlayout", bad))
    with pytest.raises(KitError, match=re.escape(msg)):
        tp.load(blank)


# ------------------------------------------------------------------------------------------ K-10: prepare, finish


def test_prepare_refuses_a_framed_tile(blank, monkeypatch, capsys):
    from kit.tt import prepare
    (blank.parent / "tt_b").mkdir()
    (blank.parent / "tt_b" / "tt_b.oas").write_bytes(b"x")
    monkeypatch.setattr(prepare, "_env", lambda: (_ for _ in ()).throw(AssertionError("server asked")))
    monkeypatch.setattr(prepare, "check_kit_files", lambda tile: [])
    with pytest.raises(KitError, match="has a layout already .*not idempotent"):
        prepare.run(blank)
    out = prepare.run(blank, dry=True)                         # a dry run lists the calls, with the warning
    assert "warning: tt_b has a layout already" in capsys.readouterr().out and "open: review" in out
    prepare.run(blank, dry=True, skip="assemble")
    assert "has a layout already" not in capsys.readouterr().out


def test_finish_names_placeholder_kit_specs(blank):
    from kit.tt import finish, gen, pins as tp
    gen.run(blank)
    tile = tp.load(blank)
    assert finish.placeholder_specs(tile) == ["s_kit_idd", "s_kit_idd_off", "s_kit_ua0"]
    f = blank.parent / "tt_b" / "tt_b.intent.yaml"
    raw = yaml.safe_load(f.read_text())
    for it in raw["items"]:
        it["text"] = it["text"].replace(finish.PLACEHOLDER, "(kit bench)")
    f.write_text(yaml.safe_dump(raw))
    assert finish.placeholder_specs(tile) == []


def test_suite_polls_fast_for_the_first_minute(blank, monkeypatch):
    """K-8: every 2 s for the first minute, then every poll_s."""
    from kit.tt import finish, pins as tp, prepare
    tile = tp.load(blank)
    now = [0.0]
    sleeps = []

    class Env:
        n = 0

        def http(self, method, path, body=None):
            if method == "POST":
                return {"jobs": [{"name": "drc", "job": "j1"}]}
            Env.n += 1
            return {"checks": [{"name": "drc", "state": "running" if Env.n < 40 else "done"}]}

    monkeypatch.setattr(prepare, "_env", lambda: Env())
    monkeypatch.setattr(finish, "_env", lambda: Env())
    monkeypatch.setattr(finish.time, "time", lambda: now[0])
    monkeypatch.setattr(finish.time, "sleep", lambda s: (sleeps.append(s), now.__setitem__(0, now[0] + s)))
    finish.suite(tile, poll_s=30, log=lambda s: None)
    assert sleeps[:30] == [2.0] * 30 and set(sleeps[30:]) == {30}
