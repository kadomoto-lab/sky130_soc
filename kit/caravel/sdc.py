"""The Caravel boundary SDC of a macro under user_project_wrapper (or of the wrapper itself, for kit STA runs).

The numbers come from the caravel_user_project template's openlane/user_project_wrapper/signoff.sdc ("Retrieved
Constraints", made by get_cup_sdc.py): the min and max input delays and transitions of wbs_* / la_*, the output
delays, the 0.19 pF load, the clock input transition. A macro whose ports face the wrapper pins gets them so its
own hardening repairs the hold the wrapper's sign-off will check: the template's wrapper has no rows and adds no hold
buffer, and LibreLane's base.sdc (one delay for min and max) hides the problem. io_in / io_out are asynchronous at the
pads (the template's IO_SYNC 0): they get the base.sdc budget (CLOCK_PERIOD * IO_DELAY_CONSTRAINT %).

  python -m kit.caravel.sdc [--lib LIB] MACRO [--extra F] [--max-input-transition 0.7] [--out-dir flows] [--stdout | --check]
      writes flows/<MACRO>_signoff.sdc and flows/<MACRO>_pnr.sdc (the same with max fanout - 2: headroom for the
      diodes the antenna repair adds after the design repair). The ports are those of the macro's RTL module header
      (libs/<lib>/<MACRO>/<MACRO>.sv); --extra (default flows/<MACRO>_extra.sdc if it exists) is appended: the
      design's own constraints (for example a neighbour macro's interface). Kit-owned, hash-guarded; --check compares
      the two files on disk (exit 1 when one differs) and writes nothing.
  python3 kit/caravel/sdc.py --sta --period NS --ports-from F --module M [--template-sdc F]
      the same boundary with literal numbers for OpenSTA (kit/caravel/macro_sta.sh), on stdout.

Defaults from cf.env: CF_TEMPLATE (the template checkout), CF_CLOCK_PORT (wb_clk_i), CF_SDC_MAX_INPUT_TRANSITION
(clamp of the template's input transitions, default none: a macro whose MAX_TRANSITION_CONSTRAINT is below the
template's 0.92 ns sets it, cf_mcu_core uses 0.7), CF_SDC_RESET_DRIVER (default sky130_fd_sc_hd__inv_2 on
wb_rst_i).
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

try:
    from . import cfenv
    from .vpp import ports as rtl_ports
except ImportError:                     # run as a script (python3 kit/caravel/sdc.py): standard library only
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import cfenv                        # type: ignore
    from vpp import ports as rtl_ports  # type: ignore

TEMPLATE_SDC = "openlane/user_project_wrapper/signoff.sdc"
GENERATOR = "kit.caravel.sdc from the caravel_user_project template's signoff.sdc"


class SdcError(Exception):
    pass


def template_values(text: str) -> dict:
    """The retrieved constraints of the template's signoff.sdc (outside the IO_SYNC blocks)."""
    t = re.sub(r"if \{ \$::env\(IO_SYNC\) \} \{.*?\n\}", "", text, flags=re.S)
    v: dict = {"in": {}, "out": {}, "tran": {}, "load": None, "clk_tran": None}
    for m in re.finditer(r"set_input_delay -(max|min) ([\d.]+)\s+-clock \[get_clocks \{clk\}\] \[get_ports \{([^}]+)\}\]", t):
        v["in"].setdefault(m.group(3), {})[m.group(1)] = m.group(2)
    for m in re.finditer(r"set_output_delay -(max|min) ([\d.]+)\s+-clock \[get_clocks \{clk\}\] \[get_ports \{([^}]+)\}\]", t):
        v["out"].setdefault(m.group(3), {})[m.group(1)] = m.group(2)
    for m in re.finditer(r"set_input_transition -(max|min) ([\d.]+)\s+\[get_ports \{([^}]+)\}\]", t):
        v["tran"].setdefault(m.group(3), {})[m.group(1)] = m.group(2)
    m = re.search(r"set_load ([\d.]+) \[all_outputs\]", t)
    v["load"] = m.group(1) if m else None
    m = re.search(r"set clk_tran ([\d.]+)", t)
    v["clk_tran"] = m.group(1) if m else None
    if not v["in"] or not v["out"] or v["load"] is None:
        raise SdcError("the template's signoff.sdc has none of the expected retrieved constraints")
    return v


def _base(p: str) -> str:
    return p.split("[")[0]


def _order(d: dict) -> list[str]:
    """Port groups ordered by their min value, as the template lists its min delays."""
    return sorted(d, key=lambda k: float(d[k].get("min", d[k].get("max", 0))))


def boundary(v: dict, port_names: set[str], reset_delay: str, clamp: float | None, io_delay: str,
             clockref: str) -> list[str]:
    """The boundary lines for the ports in port_names. clockref: the -clock argument ($clocks or [get_clocks clk])."""
    L: list[str] = []
    ins = [g for g in _order(v["in"]) if _base(g) in port_names]
    L.append("# ---------------------------------------------------------------- inputs from Caravel (template values)")
    for g in ins:
        for mm in ("max", "min"):
            if mm in v["in"][g]:
                L.append(f"set_input_delay -{mm} {v['in'][g][mm]} -clock {clockref} [get_ports {{{g}}}]")
    if "wb_rst_i" in port_names:
        L.append("# the template: half a period on the reset")
        L.append(f"set_input_delay {reset_delay} -clock {clockref} [get_ports {{wb_rst_i}}]")
    if "io_in" in port_names:
        L.append("# io_in is asynchronous at the pads (the template's IO_SYNC 0): the base.sdc budget")
        L.append(f"set_input_delay {io_delay} -clock {clockref} [get_ports {{io_in[*]}}]")
    L.append("")
    trs = [g for g in v["tran"] if _base(g) in port_names]
    for g in sorted(trs, key=lambda g: (g.startswith("io_in"), float(v["tran"][g].get("max", 0)))):
        for mm in ("max", "min"):
            if mm in v["tran"][g]:
                val = v["tran"][g][mm]
                if mm == "max" and clamp is not None and float(val) > clamp:
                    L.append(f"# {g}: the template's {val} ns is above this macro's limit, clamped")
                    val = f"{clamp:g}"
                L.append(f"set_input_transition -{mm} {val} [get_ports {{{g}}}]")
    L.append("")
    L.append("# ---------------------------------------------------------------- outputs to Caravel (template values)")
    outs = [g for g in _order(v["out"]) if _base(g) in port_names]
    for g in sorted(outs, key=lambda g: float(v["out"][g].get("max", 0))):
        for mm in ("max", "min"):
            if mm in v["out"][g]:
                L.append(f"set_output_delay -{mm} {v['out'][g][mm]} -clock {clockref} [get_ports {{{g}}}]")
    io_out = [p for p in ("io_out", "io_oeb") if p in port_names]
    if io_out:
        L.append("# io_out / io_oeb: asynchronous at the pads (IO_SYNC 0); the base.sdc budget")
        L.append(f"set_output_delay {io_delay} -clock {clockref} [get_ports {{{' '.join(p + '[*]' for p in io_out)}}}]")
    facing = [g for g in outs] + [p + "[*]" for p in io_out]
    if facing:
        L.append("# the template's load on every wrapper pin")
        L.append(f"set_load {v['load']} [get_ports {{{' '.join(facing)}}}]")
    return L


MACRO_HEAD = """\
# Clock: {clk}, period CLOCK_PERIOD (the flow). create_clock returns nothing in OpenROAD's Tcl: take it with get_clocks.
create_clock [get_ports {clk}] -name {clk} -period $::env(CLOCK_PERIOD)
set clocks [get_clocks {clk}]
# pre-CTS steps run with ideal clocks (as LibreLane's base.sdc)
if {{ [info exists ::env(OPENLANE_SDC_IDEAL_CLOCKS)] && $::env(OPENLANE_SDC_IDEAL_CLOCKS) }} {{
    unset_propagated_clock [all_clocks]
}} else {{
    set_propagated_clock [all_clocks]
}}
set_clock_uncertainty $::env(CLOCK_UNCERTAINTY_CONSTRAINT) $clocks
set_clock_transition $::env(CLOCK_TRANSITION_CONSTRAINT) $clocks
set_input_transition {clk_tran} [get_ports {clk}]
set_timing_derate -early [expr {{1 - $::env(TIME_DERATING_CONSTRAINT) / 100.0}}]
set_timing_derate -late  [expr {{1 + $::env(TIME_DERATING_CONSTRAINT) / 100.0}}]

set_max_fanout {fanout} [current_design]
if {{ [info exists ::env(MAX_TRANSITION_CONSTRAINT)] }} {{
    set_max_transition $::env(MAX_TRANSITION_CONSTRAINT) [current_design]
}}
if {{ [info exists ::env(MAX_CAPACITANCE_CONSTRAINT)] }} {{
    set_max_capacitance $::env(MAX_CAPACITANCE_CONSTRAINT) [current_design]
}}
"""

STA_HEAD = """\
create_clock [get_ports {clk}] -name clk -period {period}
set_propagated_clock [all_clocks]
set_clock_uncertainty {unc} [get_clocks clk]
set_clock_transition {ctran} [get_clocks clk]
set_input_transition {clk_tran} [get_ports {clk}]
set_timing_derate -early {early:g}
set_timing_derate -late {late:g}
"""


def macro_sdc(v: dict, port_names: set[str], clk: str, clamp: float | None, pnr: bool, extra: str | None,
              reset_driver: str | None, macro: str) -> str:
    head = MACRO_HEAD.format(clk=clk, clk_tran=v["clk_tran"] or "0.61",
                             fanout="[expr {$::env(MAX_FANOUT_CONSTRAINT) - 2}]" if pnr else "$::env(MAX_FANOUT_CONSTRAINT)")
    io_delay = "[expr {$::env(CLOCK_PERIOD) * $::env(IO_DELAY_CONSTRAINT) / 100.0}]"
    body = boundary(v, port_names, "[expr {$::env(CLOCK_PERIOD) * 0.5}]", clamp, io_delay, "$clocks")
    if reset_driver and "wb_rst_i" in port_names:
        body.insert(body.index("") , f"set_driving_cell -lib_cell {reset_driver} -pin Y [get_ports {{wb_rst_i}}]")
    out = [f"# {macro} {'PnR' if pnr else 'signoff'} SDC: the Caravel boundary of the ports that face the wrapper",
           "# pins, from the caravel_user_project template's signoff.sdc (kit/caravel/sdc.py)."
           + (" Max fanout - 2: headroom for the antenna diodes." if pnr else ""),
           head, *body]
    if extra:
        out += ["", "# ---------------------------------------------------------------- design constraints (--extra)", extra.rstrip()]
    return "\n".join(out) + "\n"


def sta_sdc(v: dict, port_names: set[str], clk: str, period: float, unc: float = 0.25, ctran: float = 0.15,
            derate: float = 0.05, io_pct: float = 20.0) -> str:
    head = STA_HEAD.format(clk=clk, period=f"{period:g}", unc=unc, ctran=ctran, clk_tran=v["clk_tran"] or "0.61",
                           early=1 - derate, late=1 + derate)
    body = boundary(v, port_names, f"{period * 0.5:g}", None, f"{period * io_pct / 100:g}", "[get_clocks clk]")
    return head + "\n".join(body) + "\n"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="python -m kit.caravel.sdc", description=__doc__.split("\n\n")[0])
    ap.add_argument("macro", nargs="?")
    ap.add_argument("--lib")
    ap.add_argument("--template-sdc")
    ap.add_argument("--rtl", help="the macro's RTL (default libs/<lib>/<MACRO>/<MACRO>.sv)")
    ap.add_argument("--extra")
    ap.add_argument("--max-input-transition", type=float)
    ap.add_argument("--out-dir", default="flows")
    ap.add_argument("--stdout", choices=["signoff", "pnr"])
    ap.add_argument("--check", action="store_true", help="compare the SDC files on disk, write nothing")
    ap.add_argument("--sta", action="store_true", help="literal numbers for OpenSTA, on stdout")
    ap.add_argument("--period", type=float)
    ap.add_argument("--ports-from", help="--sta: the Verilog file of the top module")
    ap.add_argument("--module", help="--sta: the top module")
    ap.add_argument("--clock-port", default=None)
    ap.add_argument("--adopt", action="store_true", help="take over files that exist but are not kit-owned yet "
                    "(the legacy outputs, once, at migration)")
    a = ap.parse_args(argv)
    try:
        if a.sta:
            if not (a.period and a.ports_from and a.module and a.template_sdc):
                raise SdcError("--sta needs --period, --ports-from, --module and --template-sdc")
            v = template_values(Path(a.template_sdc).read_text())
            names = {p.name for p in rtl_ports(Path(a.ports_from).read_text(), a.module)}
            sys.stdout.write(sta_sdc(v, names, a.clock_port or "wb_clk_i", a.period))
            return 0
        if not a.macro:
            raise SdcError("name the macro")
        cfg = cfenv.load(a.lib)
        lib = cfg["LIB"]
        tsdc = Path(a.template_sdc) if a.template_sdc else (cfenv.path(cfg, "CF_TEMPLATE") or Path("/nonexistent")) / TEMPLATE_SDC
        v = template_values(tsdc.read_text())
        rtl = Path(a.rtl) if a.rtl else cfenv.PRJ / "libs" / lib / a.macro / f"{a.macro}.sv"
        names = {p.name for p in rtl_ports(rtl.read_text(), a.macro)}
        clk = a.clock_port or cfg.get("CF_CLOCK_PORT") or "wb_clk_i"
        if clk not in names:
            raise SdcError(f"{a.macro} has no clock port {clk}")
        clamp = a.max_input_transition if a.max_input_transition is not None else (
            float(cfg["CF_SDC_MAX_INPUT_TRANSITION"]) if cfg.get("CF_SDC_MAX_INPUT_TRANSITION") else None)
        ex = Path(a.extra) if a.extra else cfenv.PRJ / a.out_dir / f"{a.macro}_extra.sdc"
        extra = ex.read_text() if ex.is_file() else None
        drv = cfg.get("CF_SDC_RESET_DRIVER", "sky130_fd_sc_hd__inv_2")
        texts = {k: macro_sdc(v, names, clk, clamp, k == "pnr", extra, drv, a.macro) for k in ("signoff", "pnr")}
    except (cfenv.CfEnvError, SdcError, OSError, ValueError) as e:
        print(f"sdc: {e}", file=sys.stderr)
        return 2
    if a.stdout:
        sys.stdout.write(texts[a.stdout])
        return 0
    if a.check:
        from .gencheck import status
        bad = 0
        for k, t in texts.items():
            p = cfenv.PRJ / a.out_dir / f"{a.macro}_{k}.sdc"
            ok, word = status(p, t)
            print(f"sdc: {p}: {word}")
            bad += not ok
        return 1 if bad else 0
    from kit import owners
    for k, t in texts.items():
        p = cfenv.PRJ / a.out_dir / f"{a.macro}_{k}.sdc"
        try:
            owners.write_generated(p, t, GENERATOR, adopt=a.adopt)
        except Exception as e:
            print(f"sdc: {p}: {e}", file=sys.stderr)
            return 1
        print(f"sdc: wrote {p}{' (with ' + ex.name + ')' if extra else ''}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
