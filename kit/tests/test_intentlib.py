"""kit.intentlib: items as the example generators build them, files with their owner."""
from __future__ import annotations

import pytest
import yaml

from kit import intentlib as il
from kit import owners
from kit.env import KitError


def test_spec_matches_gen_tt_pll_intent():
    # what scripts/gen_tt_pll_intent.spec gave for pll_lf s3 (key order included)
    want = {"id": "s3", "kind": "spec", "text": "PM", "spec": {
        "measure": "pm", "testbench": "tb_pll_loop_ac", "min": 45, "corners": ["tt"], "temps": [27],
        "conditions": {"tb_pll_loop_ac/Gv.value": ["1", "2"]}, "missing": "fail"},
        "source": {"by": "agent:tt_pll-phase2"}}
    got = il.spec("s3", "PM", "pm", "tb_pll_loop_ac", mn=45, corners=["tt"], temps=[27],
                  conditions={"tb_pll_loop_ac/Gv.value": ["1", "2"]}, by="agent:tt_pll-phase2")
    assert got == want and list(got["spec"]) == list(want["spec"])


def test_spec_matches_gen_tt_sar8_cells():
    # tt_sar8_glue s1 (no missing, no source in the SAR generator)
    want = {"id": "s1", "kind": "spec", "text": "Logic", "spec": {
        "measure": "bad", "max": 0, "testbench": "tb_tt_sar8_glue", "corners": ["tt", "ss", "ff"],
        "temps": [-40, 27, 125]}}
    got = il.spec("s1", "Logic", "bad", "tb_tt_sar8_glue", mx=0, missing=None, **il.corners(il.ALL3, il.T3))
    assert got == want


def test_spec_extra_fields_and_min_max_keywords():
    s = il.spec("s9", "t", "tlock", "tb", **{"min": 1, "max": 2}, extracted=["xana"], maxstep="0.05n")["spec"]
    assert s["min"] == 1 and s["max"] == 2 and s["extracted"] == ["xana"] and list(s)[-1] == "missing"
    with pytest.raises(KitError):
        il.spec("s0", "no limit", "x", "tb")
    with pytest.raises(KitError):
        il.spec("s0", "t", "x", "tb", mx=1, missing="maybe")


def test_item_port_and_kinds():
    assert il.item("g1", "goal", "Lock fast", by="me") == {"id": "g1", "kind": "goal", "text": "Lock fast",
                                                          "source": {"by": "me"}}
    c = il.item("c1", "constraint", "sym", strength="must", rule={"type": "symmetric", "instances": ["M1", "M2"]})
    assert c["strength"] == "must"
    assert il.port("clock", "N") == {"kind": "clock", "side": "N"}
    for bad in (lambda: il.item("q", "wish", "x"), lambda: il.port("power"), lambda: il.port("clock", "up")):
        with pytest.raises(KitError):
            bad()


def test_corner_sets():
    assert len(il.corner_runs(il.ALL3, il.T3)) == 9
    assert il.POSTLAYOUT5[0] == ["tt", 27] and len(il.POSTLAYOUT5) == 5
    assert il.ALL5[:3] == il.ALL3


def test_model_refuses_duplicate_ids():
    with pytest.raises(KitError, match="twice"):
        il.model(items=[il.item("x1", "context", "a"), il.item("x1", "context", "b")])
    m = il.model(notes="n", supplies=il.TT_SUPPLIES, items=[il.item("x1", "context", "a")])
    assert list(m) == ["version", "notes", "supplies", "items"]


def test_dump_is_the_generators_yaml():
    m = il.model(items=[il.item("x1", "context", "é " + "word " * 40)])
    text = il.dump(m)
    assert text.startswith("version: 1\n") and "é" in text
    assert max(len(line) for line in text.splitlines()) <= 120
    assert yaml.safe_load(text) == m


def test_design_owned_intent_is_seeded_once(project):
    lib = project / "libs" / "soc_x"
    p, wrote = il.write_intent(lib, "tt_x", il.model(notes="seed"))
    assert wrote and p == lib / "tt_x" / "tt_x.intent.yaml"
    p.write_text(p.read_text().replace("seed", "the design's own"))
    _, wrote = il.write_intent(lib, "tt_x", il.model(notes="seed again"))
    assert not wrote and "the design's own" in p.read_text()
    assert il.load(lib, "tt_x")["notes"] == "the design's own"


def test_kit_owned_intent_survives_undine_adding_uids(project):
    lib = project / "libs" / "soc_x"
    m = il.model(items=[il.item("x1", "context", "bench"), il.spec("s1", "t", "v", "tb", mx=1)])
    p, wrote = il.write_intent(lib, "tb_x", m, owner="kit", generator="kit.tt gen")
    assert wrote and owners.check_generated(p)
    data = yaml.safe_load(p.read_text())
    for it in data["items"]:
        it["uid"] = "0123abcd"                        # what Undine does when it reads an item
    p.write_text(yaml.safe_dump(data, sort_keys=False))
    il.write_intent(lib, "tb_x", m, owner="kit", generator="kit.tt gen")   # not refused
    data["items"][0]["text"] = "edited by hand"
    p.write_text(yaml.safe_dump(data, sort_keys=False))
    with pytest.raises(KitError, match="edited since"):
        il.write_intent(lib, "tb_x", m, owner="kit", generator="kit.tt gen")
    with pytest.raises(KitError):
        il.write_intent(lib, "tb_y", m, owner="kit")


def test_diff_ports():
    want = il.model(ports={"clk": il.port("clock", "N"), "ua[0]": il.port("bias_in", "S")}, supplies=il.TT_SUPPLIES)
    assert il.diff_ports(want, want) == []
    have = il.model(ports={"clk": il.port("signal_in", "N"), "extra": il.port("signal_out")},
                    supplies={"VDD": "supply"})
    d = il.diff_ports(have, want)
    assert any("clk: kind signal_in" in x for x in d) and any("ua[0]: missing" in x for x in d)
    assert any("extra: not in tile.yaml" in x for x in d) and any(x.startswith("supplies") for x in d)


def test_undine_accepts_the_model():
    from conftest import has_undine
    if not has_undine():
        pytest.skip("no undine package here")
    from undine.design import intent
    m = il.model(notes="n", ports={"clk": il.port("clock", "N")}, supplies=il.TT_SUPPLIES,
                 items=[il.item("g1", "goal", "g"), il.spec("s1", "t", "v", "tb", mx=1, **il.corners(il.ALL3, il.T3))])
    errors = [p for p in intent.validate(intent.normalize(m), None) if p.get("level") == "error"]
    assert not errors, errors


def test_sar_form_keeps_the_sar_generators_key_order():
    got = il.spec("s1", "Logic", "bad", "tb_tt_sar8_glue", mx=0, missing=None, limits_first=True,
                  **il.corners(il.ALL3, il.T3))
    assert list(got["spec"]) == ["measure", "max", "testbench", "corners", "temps"]
    assert list(il.spec("s1", "x", "m", "tb", mx=0)["spec"])[:3] == ["measure", "testbench", "max"]


SPEC_ARGS = {"measure", "testbench", "min", "max", "corners", "temps", "conditions", "substitute", "missing"}


def rebuild(it: dict) -> dict | None:
    """The spec item as intentlib builds it from its fields, in the form (key order) that reproduces it, or None."""
    s = it["spec"]
    src = it.get("source")
    by = src.get("by") if isinstance(src, dict) and list(src) == ["by"] else None
    extra = {k: v for k, v in s.items() if k not in SPEC_ARGS}
    for limits_first in (False, True):
        try:
            got = il.spec(it["id"], it["text"], s["measure"], s["testbench"], mn=s.get("min"), mx=s.get("max"),
                          corners=s.get("corners"), temps=s.get("temps"), conditions=s.get("conditions"),
                          substitute=s.get("substitute"), missing=s.get("missing"), by=by,
                          source=None if by or src is None else src, limits_first=limits_first, **extra)
        except KitError:
            return None
        if il.dump(got) == il.dump({k: v for k, v in it.items() if k != "uid"}):
            return got
    return None


def test_the_examples_committed_spec_items_are_intentlibs():
    """Generator drift (plan section 6): every spec item of the examples' committed intents is exactly what
    intentlib builds from its fields, key order included (so a generator moved onto intentlib writes the same bytes)."""
    from kit import env
    files = sorted(p for lib in ("soc_tt_pll", "soc_tt_sar")
                   for p in (env.PROJECT_DIR / "libs" / lib).glob("*/*.intent.yaml"))
    if not files:
        pytest.skip("the examples are not in this checkout")
    n, bad = 0, []
    for f in files:
        for it in (yaml.safe_load(f.read_text()) or {}).get("items") or []:
            if it.get("kind") != "spec" or not isinstance(it.get("spec"), dict):
                continue
            n += 1
            if rebuild(it) is None:
                bad.append(f"{f.relative_to(env.PROJECT_DIR)} {it['id']}: {list(it['spec'])}")
    assert n > 20 and not bad, "\n".join(bad[:20])
