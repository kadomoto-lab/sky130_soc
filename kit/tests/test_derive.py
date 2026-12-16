"""kit.derive: --project, new-tile, new-soc, drop on scratch projects (no server: the changeset calls are stubbed;
the real ones are exercised by the acceptance run on a scratch clone, see the T1 report)."""
from __future__ import annotations

import json
import re
import subprocess
import sys

import pytest
import yaml

from kit import derive, env, owners
from kit.env import KitError


@pytest.fixture
def stub_undine(monkeypatch):
    calls = []
    monkeypatch.setattr(env, "changeset_open", lambda title, reason=None: calls.append(("open", title)) or "cs42")
    monkeypatch.setattr(env, "call", lambda tool, **a: calls.append((tool, a)) or {"ok": True})
    monkeypatch.setattr(derive, "_check_tiles", lambda tiles: None if tiles in ("1x2", "2x2") else
                        (_ for _ in ()).throw(KitError(f"no template for tiles={tiles}")))
    return calls


def test_render():
    assert derive.render("{{lib}}/{{ cell }}", {"lib": "a", "cell": "b"}) == "a/b"
    with pytest.raises(KitError, match="unknown"):
        derive.render("{{nope}}", {"lib": "a"})


def test_replace_top_keys_keeps_comments_and_nested_keys():
    text = "kind: tt-analog-tile\nlib: soc_tt_sar  # the library\ncell: tt_sar8\ninfo:\n  cell: nested\n"
    out = derive._replace_top_keys(text, {"lib": "soc_tt_new", "cell": "tt_new", "top_module": "tt_um_x"})
    d = yaml.safe_load(out)
    assert d["lib"] == "soc_tt_new" and d["cell"] == "tt_new" and d["info"]["cell"] == "nested"
    assert d["top_module"] == "tt_um_x" and "# the library" in out


def test_blank_templates_render_with_the_known_placeholders():
    """kit/tt/templates/blank (kit.tt's) render with new-tile's values; kit.params accepts the tile.yaml."""
    vals = {"lib": "soc_tt_bgr", "cell": "tt_bgr", "top_module": "tt_um_me_bgr", "tiles": "1x2", "project": "p",
            "author": "me", "title": "BGR"}
    tpl, _ = derive.blank_templates()
    out = {f: derive.render(t, vals) for f, t in tpl.items()}
    ty = yaml.safe_load(out["tile.yaml"])
    assert ty["lib"] == "soc_tt_bgr" and ty["top_module"] == "tt_um_me_bgr"
    compile(out["assemble.py"], "assemble.py", "exec")
    assert "def assemble(ctx)" in out["assemble.py"]


def test_no_second_copy_of_the_blank_templates(monkeypatch, tmp_path):
    """D3: no built-in fallback; a kit without kit/tt/templates/blank is reported as broken."""
    assert not hasattr(derive, "BUILTIN_BLANK")
    monkeypatch.setattr(env, "KIT_DIR", tmp_path)
    with pytest.raises(KitError, match="templates/blank lacks"):
        derive.blank_templates()


def test_blank_templates_have_every_file():
    tpl, source = derive.blank_templates()
    assert set(tpl) == set(derive.TEMPLATE_FILES), source


def test_new_tile_blank_opens_a_changeset_and_seeds(project, stub_undine, capsys):
    rc = derive.new_tile("soc_tt_bgr", blank=True, like=None, tiles=None, top="tt_um_me_bgr", cell=None,
                         author="me", title=None, project_dir=project)
    assert rc == 0
    assert stub_undine[0] == ("open", "create soc_tt_bgr")
    assert stub_undine[1][0] == "create_library" and stub_undine[1][1]["name"] == "soc_tt_bgr"
    lib = project / "libs" / "soc_tt_bgr"
    for f in derive.TEMPLATE_FILES:
        assert (lib / f).is_file(), f
        assert not owners.check_generated(lib / f)          # design-owned
    ty = yaml.safe_load((lib / "tile.yaml").read_text())
    assert ty["cell"] == "tt_bgr" and ty["tiles"] == "1x2" and ty["top_module"] == "tt_um_me_bgr"
    out = capsys.readouterr().out
    assert "changeset cs42 open" in out and "apply" in out
    # the project.json is untouched: the library comes with the changeset
    assert json.loads((project / "project.json").read_text())["libraries"] == {}


def test_new_tile_refusals(project, stub_undine):
    kw = dict(blank=True, like=None, tiles=None, cell=None, author=None, title=None, project_dir=project)
    with pytest.raises(KitError, match="tt_um_"):
        derive.new_tile("soc_tt_bgr", top="bgr", **kw)
    with pytest.raises(KitError, match="tiles"):
        derive.new_tile("soc_tt_bgr", top="tt_um_a", **{**kw, "tiles": "3x3"})
    meta = json.loads((project / "project.json").read_text())
    meta["libraries"]["soc_tt_bgr"] = "libs/soc_tt_bgr"
    (project / "project.json").write_text(json.dumps(meta))
    with pytest.raises(KitError, match="exists"):
        derive.new_tile("soc_tt_bgr", top="tt_um_a", **kw)
    with pytest.raises(KitError, match="--blank or --like"):
        derive.new_tile("soc_tt_x", top="tt_um_a", **{**kw, "blank": False})
    assert stub_undine == []                                  # nothing opened


def test_new_tile_default_top_and_dry_run(project, stub_undine, capsys):
    assert derive.new_tile("soc_tt_bgr", blank=True, like=None, tiles="2x2", top=None, cell=None, author=None,
                           title=None, dry_run=True, project_dir=project) == 0
    out = capsys.readouterr().out
    assert "top_module tt_um_bgr" in out and "dry run" in out
    assert stub_undine == [] and not (project / "libs" / "soc_tt_bgr").exists()


def test_new_tile_like_copies_tile_yaml_and_assemble(project, stub_undine):
    ex = project / "libs" / "soc_tt_sar"
    ex.mkdir()
    (ex / "tile.yaml").write_text("kind: tt-analog-tile\nproject: sky130_soc\nlib: soc_tt_sar\ncell: tt_sar8\n"
                                  "top_module: tt_um_kadomoto_sar8\ntiles: 1x2\n"
                                  "hooks: {assemble: assemble.py, cells: cells.py, blocks: blocks.py}\n")
    (ex / "assemble.py").write_text('call("tt_frame", cs, cell="tt_sar8", tiles="1x2")\n'
                                    'call("place_cell", cs, inst="x_dc1", cell="soc_tt_sar/sar_decap")\n')
    derive.new_tile("soc_tt_adc", blank=False, like="soc_tt_sar", tiles=None, top="tt_um_me_adc", cell="tt_adc",
                    author=None, title=None, project_dir=project)
    lib = project / "libs" / "soc_tt_adc"
    ty = yaml.safe_load((lib / "tile.yaml").read_text())
    assert (ty["project"], ty["lib"], ty["cell"], ty["top_module"]) == ("demo", "soc_tt_adc", "tt_adc", "tt_um_me_adc")
    a = (lib / "assemble.py").read_text()
    assert 'cell="tt_adc"' in a and "soc_tt_adc/sar_decap" in a and "started as a copy" in a
    assert "libs/soc_tt_sar/cells.py" in (lib / "cells.py").read_text()
    assert (lib / "blocks.py").is_file() and (lib / "info.md").is_file()
    for key in ("cells", "blocks"):                          # a skeleton defines the function kit.tt calls
        ns: dict = {}
        exec(compile((lib / f"{key}.py").read_text(), f"{key}.py", "exec"), ns)
        with pytest.raises(NotImplementedError, match=f"write the {key} hook"):
            ns[key](object())


@pytest.mark.parametrize("like,cell,want", [
    ("soc_tt_sar", "tt_adc", {"tt_sar8_glue": "tt_adc_glue"}),
    ("soc_tt_pll", "tt_clk", None),
])
def test_new_tile_like_renames_the_macros(project, stub_undine, like, cell, want):
    """review K 3: a copy's macros get their own cell / flow names, so gen does not rewrite the example's flows."""
    import shutil
    from conftest import ROOT
    from kit.tt import gen, pins as tp
    shutil.copytree(ROOT / "libs" / like, project / "libs" / like, ignore=lambda d, n: [x for x in n if x != "tile.yaml"])
    ex = yaml.safe_load((project / "libs" / like / "tile.yaml").read_text())
    ex_cell = ex["cell"]
    (project / "libs" / like / "assemble.py").write_text(
        "".join(f'call("place_cell", cs, inst="x{i}", cell="{m["cell"]}")\n' for i, m in enumerate(ex["macros"])))
    derive.new_tile("soc_tt_new", blank=False, like=like, tiles=None, top="tt_um_me_new", cell=cell,
                    author=None, title=None, project_dir=project, changeset=False)
    lib = project / "libs" / "soc_tt_new"
    ty = yaml.safe_load((lib / "tile.yaml").read_text())
    old = [m["cell"] for m in ex["macros"]]
    new = [m["cell"] for m in ty["macros"]]
    if want:
        assert dict(zip(old, new)) == want
    else:                                       # a macro not named after the example's cell: <cell>_<name>
        assert all(c.startswith(cell + "_") and c not in old for c in new), new
        if ex_cell == "tt_um_kadomoto_pll":     # before the D4 rename: tt_pll_glue -> tt_clk_pll_glue
            assert new == ["tt_clk_pll_glue"]
    for m_old, m_new in zip(ex["macros"], ty["macros"]):
        assert m_new.get("flow", m_new["cell"]) != m_old.get("flow", m_old["cell"])
        for k in ("rtl", "sdc"):                # the paths naming the macro follow it
            if m_old.get(k):
                assert m_old["cell"] not in m_new[k].replace(m_new["cell"], "")
    a = (lib / "assemble.py").read_text()
    assert all(f'cell="{c}"' in a for c in new) and not any(f'cell="{c}"' in a for c in old)
    assert gen.check_macro_names(tp.load(lib / "tile.yaml")) == []
    # a copy that keeps the example's macro names: gen refuses before writing anything
    (lib / "tile.yaml").write_text((project / "libs" / like / "tile.yaml").read_text().replace(
        f"lib: {like}", "lib: soc_tt_new"))
    with pytest.raises(KitError, match=rf"macro cell {old[0]} is libs/{like}/tile.yaml's too.*nothing written"):
        gen.run(lib / "tile.yaml")
    assert not list((project / "flows").iterdir())


@pytest.mark.parametrize("like,cell", [("soc_tt_sar", "tt_adc"), ("soc_tt_pll", "tt_clk")])
def test_new_tile_like_moves_the_examples_cells_to_the_new_library(project, stub_undine, like, cell):
    """P2 open item: blocks: and sim.* references to the example library's own cells name the new library (the
    tile cell and the macros by their new names); package cells, paths and comments stay."""
    import shutil
    from conftest import ROOT
    shutil.copytree(ROOT / "libs" / like, project / "libs" / like, ignore=lambda d, n: [x for x in n if x != "tile.yaml"])
    src = (project / "libs" / like / "tile.yaml").read_text()
    ex = yaml.safe_load(src)
    derive.new_tile("soc_tt_new", blank=False, like=like, tiles=None, top="tt_um_me_new", cell=cell,
                    author=None, title=None, project_dir=project, changeset=False)
    text = (project / "libs" / "soc_tt_new" / "tile.yaml").read_text()
    ty = yaml.safe_load(text)
    code = "\n".join(ln.partition(" #")[0] for ln in text.split("\n") if not ln.lstrip().startswith("#"))
    assert f"{like}/" not in code
    for (i, b_old), b_new in zip([next(iter(b.items())) for b in ex["blocks"]],
                                 [next(iter(b.values())) for b in ty["blocks"]]):
        assert b_new == (b_old.replace(f"{like}/", "soc_tt_new/") if b_old.startswith(f"{like}/") else b_old)
    if like == "soc_tt_sar":
        assert ty["sim"]["postlayout"]["extracted"] == ["soc_tt_new/tt_adc"]
        assert "sky130_ana_ip/ana_cdac8" in [next(iter(b.values())) for b in ty["blocks"]]
    else:
        assert all(s.startswith("soc_tt_new/") for s in ty["sim"]["stand_ins"]["spread"])
    comments = [ln for ln in src.split("\n") if ln.lstrip().startswith("#")]
    assert all(c in text for c in comments if like in c)          # comments cite the example unchanged
    rec = json.loads(derive.like_record(project, "soc_tt_new").read_text())
    assert rec["like"] == like
    for m_old, m_new in zip(ex["macros"], ty["macros"]):        # gen seeds the new flow from the example's
        assert rec["renamed"][m_new.get("flow", m_new["cell"])] == m_old.get("flow", m_old["cell"])


def test_new_tile_like_needs_the_examples_tile_yaml(project, stub_undine):
    with pytest.raises(KitError, match="tile.yaml"):
        derive.new_tile("soc_tt_adc", blank=False, like="soc_tt_pll", tiles=None, top="tt_um_a", cell=None,
                        author=None, title=None, project_dir=project)


def _caravel_kit():
    try:
        from kit.caravel import skeleton  # noqa: F401
    except Exception as e:                   # noqa: BLE001
        pytest.skip(f"kit/caravel/skeleton.py not importable: {e}")


def test_new_soc_seeds_the_rendered_skeleton(project, stub_undine):
    """review M1: the cells come from kit.caravel.skeleton (rendered, no @..@ left), cf.env from cf.env.example;
    the example's own pads.yaml / cf.env (untracked in a clone) are not needed; kit-owned flow files not copied."""
    _caravel_kit()
    (project / "flows" / "cf_mcu_core.yaml").write_text("# core of soc_cf_mcu\nDESIGN_NAME: cf_mcu_core\nlib: soc_cf_mcu\n")
    (project / "flows" / "user_project_wrapper.yaml").write_text("DESIGN_NAME: user_project_wrapper\n")
    owners.write_generated(project / "flows" / "cf_mcu_ram.pin_order.cfg", "#S\nclk\n", "kit.caravel.pins",
                           header=False)
    assert derive.new_soc("soc_cf_dsp", like="soc_cf_mcu", prefix=None, design="cf_dsp_chip", ident=0xCF3C0200,
                          ram_words=512, project_dir=project) == 0
    lib = project / "libs" / "soc_cf_dsp"
    for c in ("pin_in", "wb", "ram", "iomux", "core"):
        sv = (lib / f"cf_dsp_{c}" / f"cf_dsp_{c}.sv").read_text()
        assert not re.search(r"@[A-Z][A-Z_0-9]*@", sv) and f"module cf_dsp_{c}" in sv, c
    assert not re.search(r"@[A-Z][A-Z_0-9]*@", (lib / "pads.yaml").read_text())
    cf = (lib / "cf.env").read_text()
    code = "\n".join(ln.split("#", 1)[0] for ln in cf.splitlines())
    assert "CF_DESIGN=cf_dsp_chip" in code and "CF_PREFIX=cf_dsp" in code and "cf_mcu" not in code
    assert "CF_WRAPPER_FLOW=cf_dsp_user_project_wrapper" in code              # the flow seeded below
    assert not re.search(r"@[A-Z][A-Z_0-9]*@", code)
    assert (project / "flows" / "cf_dsp_core.yaml").read_text() == \
        "# core of soc_cf_dsp\nDESIGN_NAME: cf_dsp_core\nlib: soc_cf_dsp\n"
    assert (project / "flows" / "cf_dsp_user_project_wrapper.yaml").is_file()
    assert not (project / "flows" / "cf_dsp_ram.pin_order.cfg").exists()       # kit-owned: regenerated, not copied
    assert not (lib / "rtl").exists()
    for f in list(lib.rglob("*")) + [project / "flows" / "cf_dsp_core.yaml"]:
        assert not f.is_file() or not owners.check_generated(f), f            # design-owned
    assert stub_undine[1][0] == "create_library" and stub_undine[1][1]["name"] == "soc_cf_dsp"
    with pytest.raises(KitError, match="example's"):
        derive.new_soc("soc_cf_x", like="soc_cf_mcu", prefix="cf_mcu", project_dir=project)


def test_new_soc_refuses_a_ram_size_that_is_no_power_of_two(project, stub_undine):
    _caravel_kit()
    with pytest.raises(KitError, match="power of two"):
        derive.new_soc("soc_cf_dsp", like="soc_cf_mcu", prefix=None, ram_words=300, project_dir=project)
    assert stub_undine == []


def test_set_project_refuses_a_folder_of_another_name(project):
    with pytest.raises(KitError, match="folder"):
        derive.set_project("other", project_dir=project)


def test_set_project_renames_commits_sets_up_and_runs_doctor(git_project, fake_cli, monkeypatch):
    meta = json.loads((git_project / "project.json").read_text())
    meta["name"] = "sky130_soc"                                   # a fresh fork of the template
    (git_project / "project.json").write_text(json.dumps(meta, indent=2) + "\n")
    (git_project / "history").mkdir()
    (git_project / "history" / "soc_tt_sar.jsonl").write_text("{}\n")
    subprocess.run(["git", "-C", str(git_project), "add", "-A"], check=True)
    subprocess.run(["git", "-C", str(git_project), "commit", "-q", "-m", "template"], check=True)
    ran = []
    monkeypatch.setattr(derive, "doctor", lambda project_dir=None, as_json=False: ran.append(project_dir) or 0)
    assert derive.set_project("demo", fresh=True, project_dir=git_project) == 0
    assert json.loads((git_project / "project.json").read_text())["name"] == "demo"
    assert not (git_project / "history" / "soc_tt_sar.jsonl").exists()
    log = subprocess.run(["git", "-C", str(git_project), "log", "-1", "--format=%s"], capture_output=True,
                         text=True).stdout
    assert log.startswith("Derive demo from sky130_soc@")
    assert subprocess.run(["git", "-C", str(git_project), "status", "--porcelain"], capture_output=True,
                          text=True).stdout == ""
    cli = fake_cli.read_text()
    assert "git-setup demo" in cli and "pkg sync demo" in cli and ran == [git_project]


def test_drop_needs_yes_and_removes_the_history_too(project, capsys):
    meta = json.loads((project / "project.json").read_text())
    meta["libraries"]["soc_x"] = "libs/soc_x"
    (project / "project.json").write_text(json.dumps(meta))
    (project / "libs" / "soc_x").mkdir()
    (project / "history").mkdir()
    (project / "history" / "soc_x.jsonl").write_text("{}\n")
    (project / "history" / "soc_xy.jsonl").write_text("{}\n")
    (project / "flows" / "x_core.yaml").write_text("lib: soc_x\n")
    (project / "flows" / "y_core.yaml").write_text("lib: soc_xy\n")
    assert derive.drop("soc_x", yes=False, project_dir=project) == 1
    out = capsys.readouterr().out
    assert "conflicts" in out and (project / "libs" / "soc_x").exists()
    assert "flows/x_core.yaml" in out and "y_core" not in out
    assert derive.drop("soc_x", yes=True, project_dir=project) == 0
    assert not (project / "libs" / "soc_x").exists() and not (project / "history" / "soc_x.jsonl").exists()
    assert (project / "history" / "soc_xy.jsonl").exists() and (project / "flows" / "x_core.yaml").exists()
    assert "outside any changeset" in capsys.readouterr().out
    assert "soc_x" not in json.loads((project / "project.json").read_text())["libraries"]


def test_set_project_reports_tracked_files_a_server_rewrote(git_project, fake_cli, monkeypatch, capsys):
    """review M2: a netlist the server's watch rewrote before the deps were synced makes --project fail with the
    git checkout that restores it."""
    nl = git_project / "libs" / "soc_x" / "c" / "c.netlist.yaml"
    nl.parent.mkdir(parents=True)
    nl.write_text("instances: [x_dac]\n")
    subprocess.run(["git", "-C", str(git_project), "add", "-A"], check=True)
    subprocess.run(["git", "-C", str(git_project), "commit", "-q", "-m", "template"], check=True)
    nl.write_text("instances: []\n")
    monkeypatch.setattr(derive, "doctor", lambda project_dir=None, as_json=False: 0)
    assert derive.set_project("demo", project_dir=git_project) == 1
    out = capsys.readouterr().out
    assert "libs/soc_x/c/c.netlist.yaml" in out and f"git -C {git_project} checkout -- libs/soc_x/c/c.netlist.yaml" in out
    subprocess.run(["git", "-C", str(git_project), "checkout", "--", "libs"], check=True)
    assert derive.set_project("demo", project_dir=git_project) == 0


def test_cli_help_and_script_mode():
    r = subprocess.run([sys.executable, str(env.KIT_DIR / "derive.py"), "--help"], capture_output=True, text=True,
                       cwd="/")
    assert r.returncode == 0 and "new-tile" in r.stdout
