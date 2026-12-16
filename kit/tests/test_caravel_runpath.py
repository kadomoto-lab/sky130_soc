"""The run path of the kit/caravel shell scripts and the CLI exits of check_pads, in a throw-away project: a copy of
kit/ under tmp_path with a hand-made libs/x/cf.env, fake LibreLane runs and a stub `podman` (and RISC-V gcc) on PATH
that records its arguments and prints canned OpenSTA output. Fast (no container, no simulator), no TAPEOUT_DEPS."""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

KIT = Path(__file__).resolve().parent.parent
FIX = Path(__file__).parent / "fixtures" / "caravel"
PADS_YAML = KIT.parent / "libs" / "soc_cf_mcu" / "pads.yaml"

TEMPLATE_SDC = """\
set clk_tran 0.61
set_input_delay -max 1.87 -clock [get_clocks {clk}] [get_ports {la_data_in[*]}]
set_input_delay -min 0.18 -clock [get_clocks {clk}] [get_ports {la_data_in[*]}]
set_input_delay -max 3.89 -clock [get_clocks {clk}] [get_ports {wbs_adr_i[*]}]
set_input_delay -min 0.79 -clock [get_clocks {clk}] [get_ports {wbs_adr_i[*]}]
set_output_delay -max 3.62 -clock [get_clocks {clk}] [get_ports {wbs_dat_o[*]}]
set_output_delay -min 1.37 -clock [get_clocks {clk}] [get_ports {wbs_dat_o[*]}]
set_load 0.19 [all_outputs]
"""
CORNERS = "nom_tt_025C_1v80 max_ss_100C_1v60"
MACRO_OK = ("nom_tt_025C_1v80   setup  12.000 hold   0.100 | from la_data_in   3.000 wbs_*   2.000 | mprj: hold->   0.100 hold<-    none\n"
            "max_ss_100C_1v60   setup   7.233 hold   0.300 | from la_data_in   3.000 wbs_*   2.000 | mprj: hold->   0.300 hold<-    none\n")
WRAP_OK = ("nom_tt_025C_1v80   setup  12.000 hold   0.100 | in: setup 20.000 hold 1.000 | out: setup 9.000 hold 2.000 | mprj: hold->   0.100 hold<-   1.000\n"
           "nom_tt_025C_1v80 slew/cap violators: 0\n"
           "max_ss_100C_1v60   setup   7.233 hold   0.300 | in: setup 20.000 hold 1.000 | out: setup 9.000 hold 2.000 | mprj: hold->   0.300 hold<-   1.000\n"
           "max_ss_100C_1v60 slew/cap violators: 0\n")

STUB = """#!/bin/bash
printf '%s\\n' "$@" > "$STUB_LOG"
cat "$STUB_OUT"
"""


@pytest.fixture
def prj(tmp_path):
    """A project with kit/ copied in, libs/x/cf.env, a template, one macro run and one wrapper run."""
    p = tmp_path / "prj"
    shutil.copytree(KIT, p / "kit", ignore=shutil.ignore_patterns("tests", "__pycache__"))
    lib = p / "libs" / "x"
    (lib / "user_project_wrapper").mkdir(parents=True)
    shutil.copy(FIX / "user_project_wrapper.v", lib / "user_project_wrapper" / "user_project_wrapper.v")
    deps = tmp_path / "deps"
    (deps / "caravel_user_project" / "openlane" / "user_project_wrapper").mkdir(parents=True)
    (deps / "caravel_user_project" / "openlane" / "user_project_wrapper" / "signoff.sdc").write_text(TEMPLATE_SDC)
    pdk = tmp_path / "pdk"
    hd = pdk / "sky130A" / "libs.ref" / "sky130_fd_sc_hd" / "verilog"
    hd.mkdir(parents=True)
    for f in ("primitives.v", "sky130_fd_sc_hd.v"):
        (hd / f).write_text("// stub\n")
    status = f'{{"flow": "%s", "state": "done", "command": "librelane --pdk-root {pdk} --pdk sky130A"}}'
    m = p / "runs" / "M1"
    (m / "runs" / "undine" / "final" / "nl").mkdir(parents=True)
    (m / "runs" / "undine" / "final" / "nl" / "cf_mcu_core.nl.v").write_text("module cf_mcu_core(); endmodule\n")
    (m / "status.json").write_text(status % "cf_mcu_core")
    w = p / "runs" / "W1"
    f = w / "runs" / "undine" / "final"
    for d in ("nl", "sdc"):
        (f / d).mkdir(parents=True)
    (f / "nl" / "user_project_wrapper.nl.v").write_text("module user_project_wrapper();\n  cf_mcu_core mprj (\n  );\nendmodule\n")
    (f / "sdc" / "user_project_wrapper.sdc").write_text("# sdc\n")
    (w / "macros" / "cf_mcu_core").mkdir(parents=True)
    (w / "macros" / "cf_mcu_core" / "cf_mcu_core.nl.v").write_text("module cf_mcu_core(); endmodule\n")
    (w / "status.json").write_text(status % "user_project_wrapper")
    (lib / "tb_x").mkdir()
    (lib / "tb_x" / "tb_x.sv").write_text("module tb_x; endmodule\n")
    (lib / "cf.env").write_text(f"""CF_DESIGN=xd
CF_PREFIX=cf_mcu
CF_CLOCK_PERIOD=40
CF_MACROS=cf_mcu_core
CF_MACRO_RUN_cf_mcu_core=M1
CF_WRAPPER_RUN=W1
CF_GL_TBS=tb_x
CF_TEMPLATE=$TAPEOUT_DEPS/caravel_user_project
CF_PRECHECK_SRC=$TAPEOUT_DEPS/src/cf-precheck
CF_PDK_PRECHECK={pdk}/sky130A
CF_PDK_LVS={pdk}/sky130A
""")
    stub = tmp_path / "stub"
    stub.mkdir()
    (stub / "podman").write_text(STUB)
    (stub / "podman").chmod(0o755)
    return p


def run(prj, script, *args, out="", cwd=None):
    stub = prj.parent / "stub"
    (stub / "out.txt").write_text(out)
    env = dict(os.environ, PATH=f"{stub}:{os.environ['PATH']}", TAPEOUT_DEPS=str(prj.parent / "deps"),
               STUB_LOG=str(stub / "args.txt"), STUB_OUT=str(stub / "out.txt"))
    env = {k: v for k, v in env.items() if not k.startswith("CF_")}
    r = subprocess.run(["bash", str(prj / "kit" / "caravel" / script), *args], cwd=cwd or prj, env=env,
                       capture_output=True, text=True, timeout=60)
    log = (stub / "args.txt").read_text().split("\n") if (stub / "args.txt").is_file() else []
    if (stub / "args.txt").is_file():
        (stub / "args.txt").unlink()
    return r, log


def test_macro_sta_pass(prj):
    r, log = run(prj, "macro_sta.sh", "--corners", CORNERS, out=MACRO_OK)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "macro_sta: PASS (2/2 corners, worst setup 7.233, worst hold 0.100)" in r.stdout
    rep = (prj / "tapeout" / "xd" / "macro_sta.txt").read_text()
    assert "macro_sta: PASS" in rep and "# macro: cf_mcu_core mprj" in rep
    assert "-w" in log and log[log.index("-w") + 1].startswith("/")


@pytest.mark.parametrize("out,why", [
    (MACRO_OK.replace("setup   7.233", "setup -24.767"), "max_ss_100C_1v60: setup slack -24.767 < 0"),
    (MACRO_OK.replace("wbs_*   2.000 | mprj: hold->   0.300", "wbs_*  -0.020 | mprj: hold->   0.300"),
     "max_ss_100C_1v60: wbs_* slack -0.020 < 0"),
    (MACRO_OK.splitlines()[0] + "\n", "max_ss_100C_1v60: no result"),
    (MACRO_OK + "Error: cf_mcu_core.max.spef, line 12: unknown net\n", "OpenSTA: Error: cf_mcu_core.max.spef"),
    ("", "nom_tt_025C_1v80: no result"),
])
def test_macro_sta_fail(prj, out, why):
    r, _ = run(prj, "macro_sta.sh", "--corners", CORNERS, out=out)
    assert r.returncode == 1, r.stdout + r.stderr
    assert why in r.stdout and "macro_sta: FAIL" in r.stdout


def test_macro_sta_relative_out(prj, tmp_path):
    """--out relative to the current directory, outside the project: absolute -w, its directory mounted."""
    cwd = tmp_path / "elsewhere"
    cwd.mkdir()
    r, log = run(prj, "macro_sta.sh", "--corners", CORNERS, "--out", "rep/m.txt", out=MACRO_OK, cwd=cwd)
    assert r.returncode == 0, r.stdout + r.stderr
    assert (cwd / "rep" / "m.txt").is_file()
    w = log[log.index("-w") + 1]
    assert w.startswith(str(cwd / "rep" / ".macro_sta."))
    assert f"{w}:{w}" in log            # the work directory is mounted (it is outside $HOME and the project)


def test_wrapper_sta_pass_and_violators(prj):
    r, _ = run(prj, "wrapper_sta.sh", "--corners", CORNERS, out=WRAP_OK)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "wrapper_sta: PASS" in r.stdout
    r, _ = run(prj, "wrapper_sta.sh", "--corners", CORNERS,
               out=WRAP_OK.replace("max_ss_100C_1v60 slew/cap violators: 0", "max_ss_100C_1v60 slew/cap violators: 4"))
    assert r.returncode == 1 and "max_ss_100C_1v60: 4 max-slew / max-capacitance violator(s)" in r.stdout
    r, _ = run(prj, "wrapper_sta.sh", "--corners", CORNERS, out=WRAP_OK.replace("hold   0.100 | in", "hold  -0.010 | in"))
    assert r.returncode == 1 and "nom_tt_025C_1v80: hold slack -0.010 < 0" in r.stdout


def test_sta_dry_run(prj):
    for script in ("macro_sta.sh", "wrapper_sta.sh"):
        r, log = run(prj, script, "--dry-run", "--corners", CORNERS)
        assert r.returncode == 0, r.stdout + r.stderr
        assert r.stdout.startswith("DRY-RUN: podman run") and "librelane" in r.stdout and not log


def test_gl_sim_dry_run(prj):
    r, _ = run(prj, "gl_sim.sh", "--dry-run")
    assert r.returncode == 0, r.stdout + r.stderr
    assert "wrapper run W1" in r.stdout and "iverilog -g2012 -DGL" in r.stdout
    assert "cf_mcu_core.nl.v" in r.stdout and "user_project_wrapper.nl.v" in r.stdout


def test_precheck_dry_run(prj):
    deps = prj.parent / "deps"
    tree = prj / "tapeout" / "chipfoundry-caravel" / "user_project_wrapper-20261207-000000" / "caravel_user_project"
    (tree / "gds").mkdir(parents=True)
    (tree / "gds" / "user_project_wrapper.gds").write_text("")
    (deps / "src" / "cf-precheck").mkdir(parents=True)
    r, _ = run(prj, "precheck.sh", "--dry-run")
    assert r.returncode == 0, r.stdout + r.stderr
    assert "mpw_precheck@sha256:" in r.stdout and "cf-precheck -i" in r.stdout
    r, _ = run(prj, "precheck.sh", "--dry-run", "--lvs")
    assert r.returncode == 0 and "DRY-RUN: cp -al" in r.stdout and "lvs" in r.stdout
    assert "/.cf (unlinked)" in r.stdout  # cf-precheck rewrites .cf/project.json in place


def test_caravel_sim_dry_run(prj):
    deps = prj.parent / "deps"
    fw = deps / "mgmt_core_wrapper" / "verilog" / "dv" / "firmware"
    fw.mkdir(parents=True)
    for f in ("crt0_vex.S", "isr.c", "sections.lds"):
        (fw / f).write_text("")
    tree = prj / "tapeout" / "chipfoundry-caravel" / "user_project_wrapper-20261207-000000" / "caravel_user_project"
    dv = tree / "verilog" / "dv" / "cf_mcu_boot"
    dv.mkdir(parents=True)
    (dv / "cf_mcu_boot.c").write_text("")
    (dv / "cf_mcu_boot_tb.v").write_text("")
    (tree / "verilog" / "gl").mkdir(parents=True)
    (tree / "verilog" / "gl" / "user_project_wrapper.v").write_text("")
    stub = prj.parent / "stub"
    (stub / "fake-gcc").write_text("#!/bin/bash\nexit 0\n")
    (stub / "fake-objcopy").write_text('#!/bin/bash\necho "@10000000" > "${@: -1}"\n')
    (stub / "fake-size").write_text("#!/bin/bash\necho size\n")
    for f in ("fake-gcc", "fake-objcopy", "fake-size"):
        (stub / f).chmod(0o755)
    with open(prj / "libs" / "x" / "cf.env", "a") as f:
        f.write(f"CF_GCC_PREFIX={stub}/fake-\n")
    r, _ = run(prj, "caravel_sim.sh", "--dry-run")
    assert r.returncode == 0, r.stdout + r.stderr
    assert "mpw_precheck@sha256:" in r.stdout and "-DGL_USER" in r.stdout
    assert (prj / "tapeout" / "xd" / "caravel_sim" / "cf_mcu_boot.hex").read_text().startswith("@00")


# ------------------------------------------------------------------------------------------------ check_pads exits


def check_pads(prj, *args):
    env = {k: v for k, v in os.environ.items() if not k.startswith("CF_")}
    env["PYTHONPATH"] = str(prj)
    return subprocess.run([sys.executable, "-m", "kit.caravel.check_pads", *args], cwd=prj, env=env,
                          capture_output=True, text=True, timeout=60)


@pytest.fixture
def padlib(prj):
    if not PADS_YAML.is_file():
        pytest.skip("no libs/soc_cf_mcu/pads.yaml")
    lib = prj / "libs" / "x"
    shutil.copy(PADS_YAML, lib / "pads.yaml")
    (lib / "cf_mcu_iomux").mkdir()
    shutil.copy(FIX / "cf_mcu_iomux.sv", lib / "cf_mcu_iomux" / "cf_mcu_iomux.sv")
    return lib


def test_check_pads_lib_green(prj, padlib):
    r = check_pads(prj, "--lib", "x")
    assert r.returncode == 0, r.stdout + r.stderr
    assert "iomux:" in r.stdout and "wrapper:" in r.stdout and "OK, consistent" in r.stdout


def test_check_pads_configured_file_missing(prj, padlib):
    """A typo in a cf.env path is 'cannot check' (2), not a silently skipped part of the check."""
    with open(padlib / "cf.env", "a") as f:
        f.write("CF_IOMUX=libs/$LIB/cf_mcu_iomux/cf_mcu_iomx.sv\n")
    r = check_pads(prj, "--lib", "x")
    assert r.returncode == 2 and "cf_mcu_iomx.sv does not exist" in r.stderr, r.stdout + r.stderr


def test_check_pads_named_file_missing(prj, padlib):
    r = check_pads(prj, "--pads", str(padlib / "pads.yaml"), "--iomux", str(prj / "nonexistent.sv"))
    assert r.returncode == 2 and "nonexistent.sv does not exist" in r.stderr


def test_check_pads_nothing_to_check(prj, padlib):
    r = check_pads(prj, "--pads", str(padlib / "pads.yaml"))
    assert r.returncode == 2 and "no file to check" in r.stderr


# ------------------------------------------------------------------------------------------------ --check wording


def test_gencheck_status(tmp_path):
    from kit.caravel import gencheck
    from kit import owners
    gen = "// generated header of the kit's own\n// two lines\n`default_nettype none\nbody\n"
    legacy = tmp_path / "user_defines.v"
    legacy.write_text("// SPDX-License-Identifier: Apache-2.0\n// a legacy header\n// of three lines\n\n`default_nettype none\nbody\n")
    assert gencheck.status(legacy, gen) == (True, gencheck.ADOPT)
    legacy.write_text("// legacy\n`default_nettype none\nother body\n")
    assert gencheck.status(legacy, gen) == (False, "DIFFERS")
    assert gencheck.status(tmp_path / "none.v", gen) == (False, "missing")
    owned = tmp_path / "owned.h"
    owners.write_generated(owned, "/* mine */\nint x;\n", "test")
    assert gencheck.status(owned, "/* mine */\nint x;\n") == (True, "up to date")
    # kit-owned and different apart from the comment: a real difference, not an adoption
    assert gencheck.status(owned, "/* other */\nint x;\n") == (False, "DIFFERS")
    c = tmp_path / "img.h"
    c.write_text("/* old\n * header */\n#define N 1\n")
    assert gencheck.status(c, "/* new header */\n#define N 1\n") == (True, gencheck.ADOPT)


def test_gencheck_legacy_user_defines(tmp_path):
    """Today's (pre-kit) user_defines.v against pads.yaml: consistent, only the adoption is left (review L3)."""
    if not PADS_YAML.is_file():
        pytest.skip("no libs/soc_cf_mcu/pads.yaml")
    from kit.caravel import gencheck, pads
    f = tmp_path / "user_defines.v"
    shutil.copy(FIX / "user_defines.v", f)
    assert gencheck.status(f, pads.user_defines(pads.load(PADS_YAML))) == (True, gencheck.ADOPT)
