"""cells.py: the design-owned schematics, symbols and intents of soc_tt_bgr (the library's `cells` hook: the kit does
not call it; run it yourself before `gen`):

    python libs/soc_tt_bgr/cells.py            # writes what is absent
    python libs/soc_tt_bgr/cells.py --force    # rewrites them (they are yours: do this only before a changeset)

Writes, with kit/schgen.py (Undine imports the files):
- bgr_core: sky130_ana_ip/ana_bgr's schematic and symbol with its Miller cap CC turned over to match the layout
  (blocks.py), its intent (ports, the package's stand-in) and a bench;
- bgr_vbuf: sky130_ana_ip/ana_vbuf's schematic and symbol, unchanged (its layout copy moves two psdm boxes: blocks.py),
  and its intent (the package's ports and notes; no specs of its own);
- bgr_aux: the own analog cell (RC filter on the reference + the buffer bias switch): schematic, symbol, intent;
- tt_bgr_glue: the glue macro's symbol and intent (its RTL is seeded by gen, its gate-level schematic by prepare);
- tt_bgr: the top schematic (blocks, glue, ports) and its intent (the tile's specs);
- the tile benches tb_tt_bgr_* and the own cell's bench tb_bgr_aux.
"""
from __future__ import annotations

import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
PRJ = HERE.parent.parent
sys.path.insert(0, str(PRJ))

from kit.schgen import Schematic, sym_ref, symbol_text          # noqa: E402
from kit.tt import pins as tp, tb                               # noqa: E402
from kit.tt.gen import top_intent_seed                          # noqa: E402

LIB = "soc_tt_bgr"
FORCE = "--force" in sys.argv
CORNERS = ["tt", "ss", "ff"]
TEMPS = [-40, 27, 125]
NFET = "sky130_fd_pr/nfet_01v8.sym"
RES = "sky130_fd_pr/res_xhigh_po_0p35.sym"

# bgr_aux values: R = xhigh_po 0.35 x 35 um (~200 kOhm), C = 10 x nfet 6.4 / 4 um gate (~2.1 pF): with ana_bgr's
# ~100 kOhm output resistance a ~250 kHz pole; the switch nfet 2 / 0.15 passes the 8.5 uA bias at ~10 mV
R_L, C_W, C_L, C_M = "35", "6.4", "4", "10"
SW_W, SW_L = "2", "0.15"


def mos(w, l, mult="1"):
    return dict(W=w, L=l, nf="1", mult=mult, model="nfet_01v8", spiceprefix="X",
                ad="'int((nf+1)/2) * W/nf * 0.29'", as_="'int((nf+2)/2) * W/nf * 0.29'",
                pd="'2*int((nf+1)/2) * (W/nf + 0.29)'", ps="'2*int((nf+2)/2) * (W/nf + 0.29)'",
                nrd="'0.29 / W'", nrs="'0.29 / W'", sa="0", sb="0", sd="0")


def write(path: Path, text: str) -> None:
    if path.exists() and not FORCE:
        print(f"kept (exists): {path.relative_to(PRJ)}")
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    print(f"wrote: {path.relative_to(PRJ)}")


def sch(cell: str, s: Schematic, note: str = "") -> None:
    write(HERE / cell / f"{cell}.sch", s.text(note))


def sym(cell: str, ports, sides) -> None:
    write(HERE / cell / f"{cell}.sym", symbol_text(ports, sides))


def intent(cell: str, data: dict) -> None:
    write(HERE / cell / f"{cell}.intent.yaml", yaml.safe_dump(data, sort_keys=False, width=110))


def spec(sid, text, bench, measure, lo=None, hi=None, corners=CORNERS, temps=TEMPS):
    sp = {"measure": measure, "testbench": bench}
    if lo is not None:
        sp["min"] = lo
    if hi is not None:
        sp["max"] = hi
    if corners:
        sp["corners"] = list(corners)
    if temps:
        sp["temps"] = temps if isinstance(temps, dict) else list(temps)
    return {"id": sid, "kind": "spec", "text": text, "spec": sp}


# ------------------------------------------------------------------------------------------------ bgr_core

PKG_DIR = PRJ / ".undine" / "deps" / "sky130_ana_ip" / "ana_bgr"
CC_PKG = "C {sky130_fd_pr/cap_mim_m3_1.sym} 0 960 0 0 {name=CC "
CC_FIX = "C {sky130_fd_pr/cap_mim_m3_1.sym} 0 960 2 0 {name=CC "     # turned 180 deg: c0 (y -30) <-> c1 (y +30)


def bgr_core() -> None:
    """ana_bgr's schematic with CC's terminals as the layout has them: c0 (top plate) on vg, c1 (met3) on VDD. The
    package draws CC at (0, 960) between labels VDD (y 930, c0) and vg (y 990, c1)."""
    text = (PKG_DIR / "ana_bgr.sch").read_text()
    if text.count(CC_PKG) != 1:
        raise SystemExit("bgr_core: ana_bgr's CC is not where 0.3.0 has it: the package changed (is the fix in?)")
    write(HERE / "bgr_core" / "bgr_core.sch", text.replace(CC_PKG, CC_FIX))
    write(HERE / "bgr_core" / "bgr_core.sym", (PKG_DIR / "ana_bgr.sym").read_text())
    pkg = yaml.safe_load((PKG_DIR / "ana_bgr.intent.yaml").read_text())
    xs = next(it for it in pkg["items"] if (it.get("rule") or {}).get("type") == "stand_in")
    intent("bgr_core", {
        "version": 1,
        "notes": ("sky130_ana_ip/ana_bgr (0.3.0), ~1.15 V bandgap, with one change in its schematic. The layout "
                  "(blocks.py) is ana_bgr's flattened, XOR-equal but for two psdm boxes split off its gate contacts "
                  "(TT precheck MR_licon.SP.6); the schematic is ana_bgr's with the Miller cap CC "
                  "(cap_mim_m3_1 30 x 30 um) turned over: c0 on vg, c1 on VDD, as the layout draws it (top plate on vg, "
                  "the met3 bottom plate on VDD). The package's schematic has c0 on VDD, so Magic + Netgen LVS fails on "
                  "ana_bgr alone and on the tile (jobs in evidence/soc_tt_bgr/summary.md); KLayout LVS does not "
                  "tell the plates apart. The circuit is the same (a capacitor between vg and VDD), so ana_bgr's specs, "
                  "characterisation and stand-in hold. The fix belongs in sky130_ip; once it is there, place ana_bgr "
                  "again and delete bgr_core. ") + pkg["notes"],
        "ports": pkg["ports"],
        "supplies": pkg.get("supplies") or {"VDD": "supply", "VSS": "ground"},
        "items": [
            {"id": "xs1", "kind": "context", "text": ("Behavioural stand-in: sky130_ana_ip/ana_bgr_beh (ana_bgr's, "
             "same pins in the same order; CC's orientation does not change the circuit)."), "rule": xs["rule"]},
            spec("s1", "VREF at VDD 1.8 V, 1.12 .. 1.18 V (ana_bgr s1 / s7)", "tb_bgr_core", "vref", 1.12, 1.18),
            spec("s2", "VDD current at 1.8 V under 25 uA (ana_bgr s8)", "tb_bgr_core", "idd", None, 2.5e-5),
        ]})
    t = Schematic(PRJ, LIB, "tb_bgr_core")
    t.inst(sym_ref(LIB, "bgr_core"), "x1", {"VDD": "vdd", "VSS": "0", "VREF": "vref"})
    t.inst("devices/vsource.sym", "Vdd", {"p": "vdd", "m": "0"}, value="PWL(0 0 10u 1.8)")
    t.inst("devices/capa.sym", "Cl", {"p": "vref", "m": "0"}, value="1p")
    t.code("sim", "\n".join([
        ".tran 0.1u 60u",
        ".meas tran vref AVG v(vref) FROM=50u TO=60u",
        ".meas tran idd_raw AVG i(Vdd) FROM=50u TO=60u",
        ".meas tran idd param='-idd_raw'"]))
    sch("tb_bgr_core", t)


# ------------------------------------------------------------------------------------------------ bgr_vbuf

VBUF_DIR = PRJ / ".undine" / "deps" / "sky130_ana_ip" / "ana_vbuf"


def bgr_vbuf() -> None:
    """ana_vbuf's schematic and symbol as they are: only the layout copy differs (its two psdm boxes, blocks.py)."""
    write(HERE / "bgr_vbuf" / "bgr_vbuf.sch", (VBUF_DIR / "ana_vbuf.sch").read_text())
    write(HERE / "bgr_vbuf" / "bgr_vbuf.sym", (VBUF_DIR / "ana_vbuf.sym").read_text())
    pkg = yaml.safe_load((VBUF_DIR / "ana_vbuf.intent.yaml").read_text())
    intent("bgr_vbuf", {
        "version": 1,
        "notes": ("sky130_ana_ip/ana_vbuf (0.3.0) with its schematic and symbol unchanged. The layout (blocks.py) is "
                  "ana_vbuf's flattened, XOR-equal but for its two (overlapping) psdm boxes over its output pfets' gate "
                  "contacts, both moved up 0.34 um off them: TT's precheck (sky130A 0536d02d) has MR_licon.SP.6 (poly "
                  "licon and psdm must not overlap), which ana_vbuf breaks on 40 contacts. The circuit is ana_vbuf's, "
                  "characterised in sky130_ip as ana_vbuf; its specs are not repeated here (no items, as soc_tt_pll's "
                  "pll_cp): the tile's specs (tt_bgr) cover the buffer in circuit. The fix belongs in sky130_ip; once it "
                  "is there, place ana_vbuf again and delete bgr_vbuf. ") + pkg["notes"],
        "ports": pkg["ports"],
        "supplies": pkg.get("supplies") or {"VDD": "supply", "VSS": "ground"},
        "items": []})


# ------------------------------------------------------------------------------------------------- bgr_aux

AUX_PORTS = [("VREF", "ipin"), ("VF", "opin"), ("IIN", "ipin"), ("IOUT", "opin"), ("EN", "ipin"), ("VSS", "iopin")]
AUX_SIDES = {"VREF": "N", "VF": "E", "IIN": "W", "IOUT": "E", "EN": "W", "VSS": "S"}


def bgr_aux() -> None:
    s = Schematic(PRJ, LIB, "bgr_aux")
    for n, k in AUX_PORTS:
        s.port(n, k)
    s.inst(RES, "XR1", {"P": "VREF", "M": "VF", "B": "VSS"}, L=R_L, model="res_xhigh_po_0p35", mult="1",
           spiceprefix="X")
    s.inst(NFET, "XMC", {"D": "VSS", "G": "VF", "S": "VSS", "B": "VSS"}, **mos(C_W, C_L, C_M))
    s.inst(NFET, "XMS", {"D": "IIN", "G": "EN", "S": "IOUT", "B": "VSS"}, **mos(SW_W, SW_L))
    sch("bgr_aux", s)
    sym("bgr_aux", AUX_PORTS, AUX_SIDES)
    intent("bgr_aux", {
        "version": 1,
        "notes": ("Own analog cell of tt_bgr: (1) RC low-pass between ana_bgr's VREF and ana_vbuf's VIN: XR1 "
                  "res_xhigh_po_0p35 L 35 um (~200 kOhm) and XMC, 10 x nfet_01v8 W 6.4 / L 4 um as a gate capacitor "
                  "(gate on VF, source / drain / body on VSS; in inversion at 1.15 V: ~2.1 pF). With ana_bgr's ~100 kOhm "
                  "output resistance the pole sits near 250 kHz; ana_bgr itself sees the capacitor only through XR1 "
                  "(its intent: load VREF with at most a few pF). VF goes only to a gate: no DC error. (2) XMS, nfet "
                  "W 2 / L 0.15 um in series with the buffer bias (ana_ibias_bmr IOUT_P0 -> ana_vbuf IBIAS), gate EN "
                  "from the glue: EN low cuts the bias and the buffer's tail currents. An nMOS (not a pMOS) because "
                  "the IBIAS node sits at ~0.7 V: gate 1.8 V gives |Vgs| ~1.1 V. Disabled (EN low), ana_vbuf is not off: its output stage still holds ua[0] at 1.1 .. 1.35 V into a 1 MOhm meter, also with IBIAS shorted to VSS (runs 2026-12-15, scratch v3s_bgr); a pull-down on ua[0] then fights it (about 1100 uA at ff -40 C). A disable that releases ua[0] needs a supply switch for ana_vbuf."),
        "ports": {n: {"kind": k, "side": AUX_SIDES[n]} for n, k in
                  [("VREF", "signal_in"), ("VF", "signal_out"), ("IIN", "bias_in"), ("IOUT", "signal_out"),
                   ("EN", "signal_in"), ("VSS", "ground")]},
        "supplies": {"VSS": "ground"},
        "items": [
            spec("s1", "RC filter VREF -> VF: -3 dB frequency 120 .. 500 kHz with a 100 kOhm source (ana_bgr's "
                 "output resistance)", "tb_bgr_aux", "f3db", 1.2e5, 5.0e5, temps=None),
            spec("s2", "RC filter: DC gain VREF -> VF within 0.1 % (no DC path from VF)", "tb_bgr_aux",
                 "abs(g0-1)", None, 1e-3, temps=None),
            spec("s3", "bias switch on (EN 1.8 V): drop at ~10 uA (IOUT at 0.7 V) under 50 mV", "tb_bgr_aux_sw", "von", None, 0.05, temps=TEMPS),
            spec("s4", "bias switch off (EN 0): leakage at 1.8 V across it under 1 nA", "tb_bgr_aux_sw", "abs(ioff)",
                 None, 1e-9, temps=TEMPS),
        ]})
    # its bench: AC through the filter from a 100 kOhm source; the switch at 10 uA (on) and 1.8 V (off)
    t = Schematic(PRJ, LIB, "tb_bgr_aux")
    t.inst(sym_ref(LIB, "bgr_aux"), "x1", {"VREF": "vref", "VF": "vf", "IIN": "en", "IOUT": "en", "EN": "en",
                                           "VSS": "0"})
    t.inst("devices/vsource.sym", "Vsrc", {"p": "vsrc", "m": "0"}, value="DC 1.15 AC 1")
    t.inst("devices/res.sym", "Rsrc", {"P": "vsrc", "M": "vref"}, value="100k")
    t.inst("devices/vsource.sym", "Vz", {"p": "en", "m": "0"}, value="0")
    t.inst("devices/capa.sym", "Cg", {"p": "vf", "m": "0"}, value="10f")     # ana_vbuf's input gate, roughly
    t.code("sim", "\n".join([
        ".ac dec 50 1k 100Meg",
        ".meas ac f3db WHEN vdb(vf)=-3.0103 FALL=1",
        ".meas ac g0 FIND vm(vf) AT=1k"]))
    sch("tb_bgr_aux", t)
    # the switch bench: on at 10 uA, off at 1.8 V
    u = Schematic(PRJ, LIB, "tb_bgr_aux_sw")
    u.inst(sym_ref(LIB, "bgr_aux"), "x1", {"VREF": "vr", "VF": "vf", "IIN": "iin", "IOUT": "iout", "EN": "en",
                                           "VSS": "0"})
    u.inst("devices/capa.sym", "Cg", {"p": "vf", "m": "0"}, value="10f")
    u.inst("devices/vsource.sym", "Vr", {"p": "vr", "m": "0"}, value="1.15")
    u.inst("devices/vsource.sym", "Ven", {"p": "en", "m": "0"}, value="PWL(0 1.8 1u 1.8 1.01u 0 2u 0)")
    u.inst("devices/vsource.sym", "Vout", {"p": "iout", "m": "0"}, value="0.7")
    # ~10 uA into IIN from 1.8 V through 110 kOhm (IOUT held at 0.7 V, the IBIAS node of ana_vbuf)
    u.inst("devices/vsource.sym", "Vdd", {"p": "vdd", "m": "0"}, value="1.8")
    u.inst("devices/res.sym", "Rlk", {"P": "vdd", "M": "iin"}, value="110k")
    u.code("sim", "\n".join([
        ".tran 10n 2u",
        ".meas tran von_raw FIND v(iin) AT=0.9u",
        ".meas tran von param='von_raw-0.7'",
        ".meas tran ion FIND i(Vout) AT=0.9u",
        ".meas tran ioff FIND i(Vout) AT=1.9u"]))
    sch("tb_bgr_aux_sw", u)


# ------------------------------------------------------------------------------------------------ tt_bgr_glue

GLUE_PORTS = ([(f"uo_out[{i}]", "opin") for i in range(7, -1, -1)] + [("ena", "ipin"), ("buf_off", "ipin"),
              ("bias_en", "opin"), ("VPWR", "iopin"), ("VGND", "iopin")])
GLUE_SIDES = {**{f"uo_out[{i}]": "N" for i in range(8)}, "ena": "E", "buf_off": "E", "bias_en": "W",
              "VPWR": "N", "VGND": "S"}


def tt_bgr_glue() -> None:
    sym("tt_bgr_glue", GLUE_PORTS, GLUE_SIDES)
    intent("tt_bgr_glue", {
        "version": 1,
        "notes": ("Digital glue of tt_um_kadomoto_bgr (RTL tt_bgr_glue.sv, hardened by flows/tt_bgr_glue.yaml): ena gating "
                  "of ui_in[0] (buf_off), the buffer bias enable bias_en = ena & !buf_off for bgr_aux's switch, status "
                  "on uo_out[1:0] (buf_on, off_req), one conb_1 per tied uo_out[7:2], a buf_4 on each driven output. "
                  "No clock."),
        "ports": {"uo_out": {"kind": "signal_out", "side": "N"}, "ena": {"kind": "signal_in", "side": "E"},
                  "buf_off": {"kind": "signal_in", "side": "E"}, "bias_en": {"kind": "signal_out", "side": "W"},
                  "VPWR": {"kind": "supply", "side": "N"}, "VGND": {"kind": "ground", "side": "S"}},
        "supplies": {"VPWR": "supply", "VGND": "ground"}})


# ------------------------------------------------------------------------------------------------- the top

def tile():
    return tp.load(HERE / "tile.yaml")


def top() -> None:
    t = tile()
    s = Schematic(PRJ, LIB, t.cell)
    for n, k in tp.ports(t):
        s.port(n, k)
    s.inst(sym_ref(LIB, "bgr_core"), "x_bgr", {"VDD": "VDPWR", "VSS": "VGND", "VREF": "vref"})
    s.inst(sym_ref(LIB, "bgr_aux"), "x_aux", {"VREF": "vref", "VF": "vf", "IIN": "ib_src", "IOUT": "ib_buf",
                                             "EN": "bias_en", "VSS": "VGND"})
    s.inst(sym_ref(LIB, "bgr_vbuf"), "x_buf", {"VDD": "VDPWR", "VIN": "vf", "IBIAS": "ib_buf",
                                               "OUT": "ua[0]", "VSS": "VGND"})
    s.inst(sym_ref("sky130_ana_ip", "ana_ibias_bmr"), "x_bias", {"VDD": "VDPWR", "VSS": "VGND",
                                                                "IOUT_P0": "ib_src"})
    g = {f"uo_out[{i}]": f"uo_out[{i}]" for i in range(8)}
    s.inst(sym_ref(LIB, "tt_bgr_glue"), "x_glue", {**g, "ena": "ena", "buf_off": "ui_in[0]", "bias_en": "bias_en",
                                               "VPWR": "VDPWR", "VGND": "VGND"})
    sch(t.cell, s)
    sym(t.cell, tp.ports(t), {n: ("S" if n.startswith("ua[") or n == "VGND" else "N" if n == "VDPWR" else
                                  "W" if k == "ipin" else "E") for n, k in tp.ports(t)})
    seed = top_intent_seed(t)
    seed["notes"] = (
        "tt_um_kadomoto_bgr: bgr_core (sky130_ana_ip ana_bgr with its schematic's Miller cap turned to match its layout; 1.15 V bandgap, ~100 kOhm output resistance) -> bgr_aux's RC "
        "filter (200 kOhm / 2.1 pF) -> ana_vbuf (unity follower, 10 uA bias from ana_ibias_bmr IOUT_P0 through "
        "bgr_aux's switch) -> ua[0]. The glue gates ui_in[0] (buf_off) with ena; bias_en = ena & !buf_off turns the "
        "buffer bias on; ana_bgr and ana_ibias_bmr have no enable and stay on. Limits follow the package: VOUT "
        "1.12 .. 1.18 V (ana_bgr s1 / s7; the buffer's systematic offset is 1-2 mV), tempco < 60 ppm/C (ana_bgr s2), "
        "line regulation < 5 mV/V (12 mV/V at 125 C; ana_bgr s3), supply current < 300 uA (the sum of the three "
        "cells' maxima: ana_bgr s8 25 uA, ana_vbuf s8 200 uA incl. its bias, ana_ibias_bmr 70 uA), with ena low "
        "< 95 uA (ana_bgr + ana_ibias_bmr maxima: the buffer is off). Benches: ua[0] is an output, so the TT pin "
        "model's 'source' is a 1 MOhm meter to ground (tile.yaml sim.pin_model r_src), behind the 4.5 pF pad and "
        "the 500 Ohm mux; VOUT is read at the pad. Corners: tt / ss / ff x -40 / 27 / 125 C (ana_bgr's specs have "
        "no sf / fs). Resistor and BJT spread are not in these corners (ana_bgr README); mismatch spread of VREF "
        "is +-23 mV (3 sigma, untrimmed) and not part of these limits.")
    items = []
    for it in seed["items"]:
        if it["id"] == "s_kit_idd":
            it["text"] = ("VDPWR current while running, at most 300 uA (sum of the package maxima: ana_bgr 25, "
                          "ana_vbuf 200 incl. bias, ana_ibias_bmr 70 uA)")
            it["spec"].update({"max": 3.0e-4, "corners": CORNERS, "temps": TEMPS})
        elif it["id"] == "s_kit_idd_off":
            it["text"] = ("VDPWR current with ena low, at most 95 uA (ana_bgr 25 + ana_ibias_bmr 70 uA maxima: the "
                          "buffer's bias is switched off)")
            it["spec"].update({"max": 9.5e-5, "corners": CORNERS, "temps": TEMPS})
        elif it["id"] == "s_kit_ua0":
            it["text"] = ("ua[0] (vout) is an output: the kit bench's 'source' is the 0 V end of the 1 MOhm meter, so "
                          "ua0_drop (source - tile pin) is minus the voltage at the tile pin; |ua0_drop| 1.12 .. 1.18 V "
                          "checks the level at the tile pin in the kit's bench. The drop across TT's 500 Ohm mux itself "
                          "is s11.")
            it["spec"].update({"min": 1.12, "max": 1.18, "corners": CORNERS, "temps": TEMPS})
        items.append(it)
    items += [
        spec("s1", "VOUT at the ua[0] pad (1 MOhm meter), settled, 1.12 .. 1.18 V (ana_bgr s1 / s7 window)",
             "tb_tt_bgr_vout", "vout", 1.12, 1.18),
        spec("s2", "Temperature coefficient of VOUT at the pad (box, -40 .. 125 C) under 60 ppm/C (ana_bgr s2)",
             "tb_tt_bgr_tc", "(vmax-vmin)/v27/165*1e6", None, 60, temps=None),
        spec("s3", "Line regulation of VOUT, VDPWR 1.6 .. 2.0 V, under 5 mV/V (-40 / 27 C) and 12 mV/V at 125 C "
             "(ana_bgr s3)", "tb_tt_bgr_line", "abs(v20-v16)/0.4*1000", None, 5,
             temps={-40: {}, 27: {}, 125: {"max": 12}}),
        spec("s4", "Start-up from a 10 us VDPWR ramp: VOUT 1.12 .. 1.18 V at 60 us (ana_bgr s6 / s7)",
             "tb_tt_bgr_start", "v60", 1.12, 1.18),
        spec("s5", "Enable: buf_on (uo_out[0]) high while ena = 1 and buf_off = 0", "tb_tt_bgr_en", "on1", 1.6),
        spec("s6", "Disable: buf_off = 1 turns buf_on low", "tb_tt_bgr_en", "on_off", None, 0.2),
        spec("s7", "Disable: ena low turns buf_on low", "tb_tt_bgr_en", "on_ena", None, 0.2),
        spec("s8", "Disable: VDPWR current with buf_off = 1 under 95 uA (buffer bias off)", "tb_tt_bgr_en",
             "idd_off", None, 9.5e-5),
        {"id": "c9", "kind": "context",
         "text": ("Disabled, ua[0] is not released: ana_vbuf with its bias cut (or IBIAS shorted to VSS) still holds "
                  "the pin near the reference (tb_tt_bgr_en v_off 1.28 .. 1.34 V 20 us after buf_off, a 1 GOhm-leak "
                  "op bench 1.14 V; scratch v3s_bgr runs 2026-12-15), and a pull-down on ua[0] fights its pMOS "
                  "(about 1100 uA at ff -40 C). Releasing the pin needs a supply switch for ana_vbuf; this tile only cuts "
                  "the buffer's current (s8) and reports the state on uo_out (s5 .. s7).")},
        spec("s10", "Re-enable: VOUT back in 1.12 .. 1.18 V within 15 us of buf_off falling", "tb_tt_bgr_en",
             "v_re", 1.12, 1.18),
        spec("s11", "Drop across TT's analog mux (tile pin - pad) with a 1 MOhm meter under 2 mV (~0.6 mV expected: "
             "1.15 uA x 500 Ohm)", "tb_tt_bgr_vout", "abs(vpin-vout)", None, 2e-3),
    ]
    seed["items"] = items
    intent(t.cell, seed)


# ------------------------------------------------------------------------------------------- tile benches

def bench(name: str, insts, code: list[str]) -> None:
    b = tb.Bench(name, insts, code)
    s = Schematic(PRJ, LIB, name)
    b.emit(s)
    sch(name, s)


def benches() -> None:
    t = tile()
    pad = "v(vout_pad)"
    bench("tb_tt_bgr_vout", tb.tb_common(t), [
        ".tran 0.1u 30u",
        f".meas tran vout AVG {pad} FROM=20u TO=30u",
        ".meas tran vpin AVG v(vout_pin) FROM=20u TO=30u"])
    bench("tb_tt_bgr_tc", tb.tb_common(t), [
        ".dc temp -40 125 5",
        f".meas dc v27 FIND {pad} AT=27",
        f".meas dc vmax MAX {pad}",
        f".meas dc vmin MIN {pad}",
        f".meas dc vm40 FIND {pad} AT=-40",
        f".meas dc v125 FIND {pad} AT=125"])
    bench("tb_tt_bgr_line", tb.tb_common(t), [
        ".dc Vdd 1.6 2.0 0.05",
        f".meas dc v16 FIND {pad} AT=1.6",
        f".meas dc v18 FIND {pad} AT=1.8",
        f".meas dc v20 FIND {pad} AT=2.0"])
    bench("tb_tt_bgr_start", tb.tb_common(t, vdd="PWL(0 0 10u 1.8)", rst="PWL(0 0 10u 0 10.1u 1.8)",
                                          ena="PWL(0 0 10u 1.8)"), [
        ".tran 0.1u 70u",
        f".meas tran v60 FIND {pad} AT=60u",
        f".meas tran vpk MAX {pad} FROM=0 TO=60u"])
    # ena / buf_off sequence: on 0-20 us, buf_off 20-40 us, on 40-60 us, ena low 60-80 us
    bench("tb_tt_bgr_en", tb.tb_common(t, ena="PWL(0 1.8 60u 1.8 60.01u 0)",
                                       inputs={"buf_off": "PWL(0 0 20u 0 20.01u 1.8 40u 1.8 40.01u 0)"}), [
        ".tran 0.1u 80u",
        ".meas tran on1 FIND v(uo0) AT=18u",
        ".meas tran on_off FIND v(uo0) AT=38u",
        ".meas tran on_ena FIND v(uo0) AT=78u",
        ".meas tran req FIND v(uo1) AT=38u",
        ".meas tran idd_on_raw AVG i(Vdd) FROM=15u TO=19u",
        ".meas tran idd_on param='-idd_on_raw'",
        ".meas tran idd_off_raw AVG i(Vdd) FROM=35u TO=39u",
        ".meas tran idd_off param='-idd_off_raw'",
        f".meas tran v_on AVG {pad} FROM=15u TO=19u",
        f".meas tran v_off FIND {pad} AT=39.9u",
        f".meas tran v_re FIND {pad} AT=55u",
        f".meas tran v_ena FIND {pad} AT=79.9u"])


if __name__ == "__main__":
    bgr_core()
    bgr_vbuf()
    bgr_aux()
    tt_bgr_glue()
    top()
    benches()
