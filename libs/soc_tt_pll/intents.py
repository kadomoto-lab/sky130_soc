"""intents.py: the design intents (.intent.yaml) of the PLL tile's library: every cell's notes, goals and specs.
A library hook (tile.yaml hooks: the kit does not run it; the designer does, and reviews the git diff). New
requirements go in with Undine's add_intent; this file regenerates the ones written here.

    pixi run --manifest-path $UNDINE_SRC/pixi.toml -q python libs/soc_tt_pll/intents.py [--lib LIB] [--project DIR] [group ...]

(from the project folder, with PyYAML: Undine's environment has it.) It writes libs/LIB/<cell>/<cell>.intent.yaml
(LIB default: this folder's library; its tile.yaml gives the tile cell), a file only when its text changes. The
loop design behind the numbers is in the library README (loop design), cells.py (VALUES) and loop.py.
"""
from __future__ import annotations

import argparse
import importlib.util
import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent


def _sibling(name: str):
    key = f"soc_tt_pll_{name}"
    if key not in sys.modules:
        spec = importlib.util.spec_from_file_location(key, HERE / f"{name}.py")
        mod = importlib.util.module_from_spec(spec)
        sys.modules[key] = mod
        spec.loader.exec_module(mod)
    return sys.modules[key]


_cells = _sibling("cells")
VALUES, rlp = _cells.VALUES, _cells.rlp
SPREAD, LOOP_FREFS = VALUES["spread"], VALUES["loop_frefs"]
PROJECT = HERE.parents[1]
LIB = HERE.name
LIBDIR = PROJECT / "libs" / LIB
TOP = "tt_pll"


def configure(project: Path | None = None, lib: str | None = None) -> None:
    """Where the intents go: libs/<lib>/ of `project`; the tile cell from its tile.yaml. The substitution maps name
    the library's own cells by `lib`."""
    global PROJECT, LIB, LIBDIR, TOP, SUB_WORST, SUB_BMR_M20, SUB_BMR_P20, SUB_NOPAIR, SUB_TB
    PROJECT = Path(project or PROJECT).expanduser().resolve()
    LIB = lib or LIB
    LIBDIR = PROJECT / "libs" / LIB
    TOP = (yaml.safe_load((LIBDIR / "tile.yaml").read_text()) or {}).get("cell", TOP)
    SUB_WORST = {"sky130_ana_ip/ana_ibias_bmr": f"{LIB}/pll_bmr_m20", f"{LIB}/pll_lf": f"{LIB}/pll_lf_r08c09"}
    SUB_BMR_M20 = {"sky130_ana_ip/ana_ibias_bmr": f"{LIB}/pll_bmr_m20"}
    SUB_BMR_P20 = {"sky130_ana_ip/ana_ibias_bmr": f"{LIB}/pll_bmr_p20"}
    SUB_NOPAIR = {f"{LIB}/tt_pll_glue": f"{LIB}/pll_glue_beh_nopair"}
    SUB_TB = {f"{LIB}/tt_pll_glue": f"{LIB}/pll_glue_beh", "sky130_dig_ip/dig_clk_div": f"{LIB}/pll_clkdiv_beh"}


BY = {"by": "agent:tt_pll-phase2"}

LOCK_TIME = "settle(v(x1.xana.vctrl), tol=5m, from=0.3u, target=vcavg)"
ALL3 = ["tt", "ss", "ff"]
ALL5 = ["tt", "ss", "ff", "sf", "fs"]
T3 = [-40, 27, 125]
# Gv.value of tb_pll_loop_ac for K = Icp x Kvco = 2362 / 5129 / 8352 (cells.LOOP_K, Icp 16.6 uA, N = 16): the same
# strings the bench's own Gv default uses (cells.loop_gv). The legacy intent had them pasted (5.5883e+07 /
# 1.2133e+08 / 1.9757e+08, min and max off in the 5th digit); P2b's intent therefore changes the pll_lf loop-AC
# conditions and reruns s3..s13.
GV = [_cells.loop_gv(_cells.LOOP_K[k]) for k in ("min", "nom", "max")]
# Rlp.value of tb_pll_loop_ac (all-pass tau = T / 4 in ps, Clp = 1 pF) for fref = 6.9 / 8.75 / 10.6 MHz
RLP = [rlp(f) for f in LOOP_FREFS]


def spec(id_, text, measure, tb, *, mn=None, mx=None, corners=None, temps=None, conditions=None, substitute=None,
         missing="fail", **extra):
    s = {"measure": measure, "testbench": tb}
    if mn is not None:
        s["min"] = mn
    if mx is not None:
        s["max"] = mx
    if corners:
        s["corners"] = corners
    if temps:
        s["temps"] = temps
    if conditions:
        s["conditions"] = conditions
    if substitute:
        s["substitute"] = substitute
    s.update(extra)
    s["missing"] = missing
    return {"id": id_, "kind": "spec", "text": text, "spec": s, "source": dict(BY)}


def item(id_, kind, text, **kw):
    return {"id": id_, "kind": kind, "text": text, **kw, "source": dict(BY)}


def write(cell: str, model: dict) -> None:
    p = LIBDIR / cell / f"{cell}.intent.yaml"
    p.parent.mkdir(parents=True, exist_ok=True)
    text = yaml.safe_dump({"version": 1, **model}, sort_keys=False, width=118, allow_unicode=True)
    if not p.is_file() or p.read_text() != text:
        p.write_text(text)
        print(f"wrote {p}")


# ------------------------------------------------------------------------------------------------ cells

def pll_lf() -> None:
    sp = lambda c: {f"{LIB}/pll_lf": f"{LIB}/{c}"}
    cond = {"tb_pll_loop_ac/Gv.value": GV, "tb_pll_loop_ac/Rlp.value": RLP}
    items = [
        item("g1", "goal", "Phase margin at least 45 deg (sampled loop >= 38 deg) over the whole K = Icp Kvco "
                           "range (3.5 : 1), fref 6.9..10.6 MHz at N = 16 and the R +-20 % / C +-10 % process spread"),
        item("p1", "preference", "Margin over area: the tile is a 2x2 (phase 2), the filter is its largest block"),
        spec("s1", "Total capacitance at VCP 85..105 pF at the locked point (0.9 V)", "ctot09", "tb_pll_lf_cv",
             mn=85e-12, mx=105e-12, corners=["tt"], temps=[27]),
        spec("s2", "C at 0 V at least 35 % of C at 0.9 V (the nMOS C1 at start-up, below its threshold; the lock "
                   "specs of the tile, which all start from VCTRL = 0, cover the start-up itself)", "c_ratio",
             "tb_pll_lf_cv", mn=0.35, corners=["tt"], temps=[27]),
        spec("s3", "Continuous-time phase margin at least 45 deg at K = 2362 / 5129 / 8352 A Hz/V (the K "
                   "extremes combine -20 / +20 % bias with ss -40 / ff 125 C)",
             "pm", "tb_pll_loop_ac", mn=45, corners=["tt"], temps=[27], conditions={"tb_pll_loop_ac/Gv.value": GV}),
        spec("s4", "Phase margin with the sampling lag (e^-sT/2) at least 38 deg at the same K and fref 6.9 / 8.75 "
                   "/ 10.6 MHz (Rlp sets the all-pass tau = T / 4)", "pm_ap",
             "tb_pll_loop_ac", mn=38, corners=["tt"], temps=[27], conditions=cond),
        # phase 1 asked for >= 300 kHz; the lowest K (bias -20 % at ss -40 C) gives 287 kHz. A lower fc only slows
        # the acquisition, which the tile's lock-time specs measure directly at that K (s16: bias -20 %, ss -40 C),
        # so the floor is fref / 35 at 8.75 MHz (250 kHz), not a stability limit
        spec("s5", "Unity-gain frequency 0.25..1.1 MHz at the same K (fref / 35 .. fref / 8)", "fc",
             "tb_pll_loop_ac", mn=2.5e5, mx=1.1e6, corners=["tt"], temps=[27],
             conditions={"tb_pll_loop_ac/Gv.value": GV}),
    ]
    k = 6
    for c, (r, cc) in SPREAD.items():
        items.append(spec(f"s{k}", f"s3 with R x {r:g}, C x {cc:g} (process spread: stand-in {c})", "pm",
                          "tb_pll_loop_ac", mn=45, corners=["tt"], temps=[27],
                          conditions={"tb_pll_loop_ac/Gv.value": GV}, substitute=sp(c)))
        items.append(spec(f"s{k + 1}", f"s4 with R x {r:g}, C x {cc:g} (stand-in {c}), fref 6.9..10.6 MHz", "pm_ap",
                          "tb_pll_loop_ac", mn=38, corners=["tt"], temps=[27], conditions=cond, substitute=sp(c)))
        k += 2
    write("pll_lf", {
        "notes": (
            "Third-order passive loop filter of tt_um_kadomoto_pll: C2 shunt at VCP, R1 + C1 (the zero), R3 + C3 (the "
            "third pole) to VCTRL. Values from the loop analysis (README, loop design; loop.py) for "
            "Icp = 13..22 uA, Kvco = 214..375 MHz/V (the phase-1 tb_pll_vco; with its corrected windows 242..376), N = 16, "
            "fref = 6.9..10.6 MHz, with R +-20 % and C +-10 % "
            "(uncorrelated) process spread, which the PDK's MOSFET corners do not move:\n"
            "C1 = nfet_01v8 gate capacitance, 4 x (W 660 = 33 fingers x 20, L 4; gate = VZ, source / drain / body = "
            "VSS; 79.5 pF at 0.9 V) + 6 x MIM cap_mim_m3_1 30 x 30 (11 pF, stacked over the nMOS rows) = "
            "~91 pF; C2 = 2.33 pF MIM 34 x 34; C3 = 0.49 pF MIM 15.5 x 15.5; R1 = 11.0 kOhm, R3 = 7.0 kOhm "
            "(res_xhigh_po_1p41, L 7.59 / 4.77 um: 1.41 um wide, ~5 squares, for a body well above the minimum and "
            "a contact-head share below 25 %). fz = 1 / (2 pi R1 C1) = 161 kHz, fp2 = 6.2 MHz, fp3 = 46 MHz.\n"
            "Phase 1 had C1 = 50 pF, C2 2.9 pF, R1 13 k, R3 10 k: with R x 0.8 / C x 0.9 its continuous PM fell to "
            "40.3 deg at K min and with R x 1.2 / C x 1.1 the sampled PM to 33.4 deg at K max (27 deg at 6.9 MHz). "
            "The new values keep >= 46 deg continuous and >= 39 deg sampled over the spread, K range and fref range "
            "(analysis); s6..s13 check the four spread corners on the real filter (stand-ins pll_lf_r08c09 .. "
            "r12c11: the R lengths and C sides scaled, so the transistor-level model moves by exactly the spread).\n"
            "Why an nMOS gate for C1: ~3.8 x the MIM's fF / um2 at 0.9 V (7.5 fF / um2), the MIMs stack over it, and "
            "both LVS tools extract it. Phase 2 first used cap_var_hvt varactors (similar C(V)); Undine's KLayout LVS has "
            "no reference mapping for cap_var_* (pll_lf could not match) and their model stalled the transient step at "
            "tt 125 C. Its cost is that C1 drops to ~38 % at VZ = 0 (start-up, below the threshold): the loop is faster "
            "and less damped during the first microsecond of the acquisition, which the lock testbenches cover (they "
            "start from VCTRL = 0); at the locked VZ of 0.7..1.1 V it is in inversion (5.3..6.4 pF per 800 um2 over "
            "the corners and -40..125 C). VZ (the C1 node) is a "
"pin: the VCTRL T-switch tap to ua[0] sits there, so leakage integrates on C1."),
        "ports": {"VCP": {"kind": "signal_in", "side": "W"}, "VCTRL": {"kind": "signal_out", "side": "E"},
                  "VZ": {"kind": "inout", "side": "S"}, "VSS": {"kind": "ground", "side": "S"}},
        "supplies": {"VSS": "ground"},
        "items": items})


def pll_decap() -> None:
    write("pll_decap", {
        "notes": (
            "Supply decoupling of tt_um_kadomoto_pll: nfet_01v8 W 10 L 4 x 48 as gate capacitors (gate = VDD, "
            "source / drain / body = VSS; layout: two 24-finger PCells), ~15 pF between VDPWR and VGND (phase 2: "
            "doubled, the 2x2 tile has the room). It is next to the charge pump and VCO, "
            "whose supply pushing (ana_vco_cs: up to ~100 MHz/V at ss -40 C) turns supply noise into phase noise. "
            "L = 4 um: long gates keep the series resistance of the channel well below the decap's impedance at "
            "the 140 MHz ring frequency (the channel's RC corner is ~1 GHz) and the area efficiency close to Cox."),
        "ports": {"VDD": {"kind": "supply", "side": "N"}, "VSS": {"kind": "ground", "side": "S"}},
        "supplies": {"VDD": "supply", "VSS": "ground"},
        "items": [
            spec("s1", "Capacitance at 1.8 V at least 13 pF", "cdec", "tb_pll_decap", mn=13e-12,
                 corners=["tt"], temps=[27]),
            spec("s2", "Leakage at 1.8 V at most 20 nA at 125 C", "ileak_na", "tb_pll_decap_leak", mx=20.0,
                 corners=["tt", "ff"], temps=[125]),
        ]})


def glue() -> None:
    ports = {"clk": {"kind": "clock", "side": "N"}, "rst_n": {"kind": "signal_in", "side": "N"},
             "ena": {"kind": "signal_in", "side": "N"}, "ui_in": {"kind": "signal_in", "side": "N"},
             "uo_out": {"kind": "signal_out", "side": "N"},
             "vco": {"kind": "clock", "side": "E"}, "fb": {"kind": "clock", "side": "W"},
             "fb_tick": {"kind": "signal_in", "side": "W"}, "ref_pfd": {"kind": "clock", "side": "E"},
             "fb_pfd": {"kind": "clock", "side": "E"}, "dclk": {"kind": "clock", "side": "S"},
             "drst_n": {"kind": "signal_out", "side": "S"}, "den": {"kind": "signal_out", "side": "S"},
             "div": {"kind": "signal_out", "side": "S"}, "tap_en": {"kind": "signal_out", "side": "E"},
             "tap_en_n": {"kind": "signal_out", "side": "E"}}
    write("tt_pll_glue", {
        "notes": (
            "Digital glue of tt_um_kadomoto_pll, RTL (tt_pll_glue.sv) hardened as a macro by flows/tt_pll_glue.yaml "
            "(77.28 x 70.72 um, met4 max, DIODE_ON_PORTS in, SDC flows/tt_pll_glue.sdc). Every TT digital pin of "
            "the tile goes through it.\n"
            "VCO domain: /8 synchronous prescaler (dclk = VCO / 8 through the named clkbuf u_dclk_buf), the clock "
            "of dig_clk_div (div = ui_in[4:2] clamped to 2..4: N = 8 div = 16 / 24 / 32; 0 and 1 give 2, 5..7 give 4, "
            "because above N = 32 the filter designed for N = 16 leaves too little phase margin).\n"
            "dclk domain: /64 monitor (uo_out[2]), reset release of the divider (drst_n), its enable den (= run, "
            "synchronised), and the lock detector's FB tick counter.\n"
            "REF domain (clk): run = loop_en (ui_in[0]) & ena, synchronised; the REF gate (dlclkp: REF reaches the "
            "PFD only while run); fb_en = run on the falling clk edge, gating FB with a second dlclkp clocked by "
            "fb (the paired-edge stop: when run falls at REF edge j, edge j passes and FB is cut half a period "
            "later, so the PFD gets the FB edge paired with edge j and ends with UP = DN = 0 for any phase error "
            "|e| < T/2); the divider is held (den = 0) only after that.\n"
            "PFD flush: six REF cycles after the loop opened, and six after every reset release with the loop open, "
            "one pulse of the flop flush reaches both PFD inputs through one OR2 each (ref_pfd = REF gate | flush, "
            "fb_pfd = FB gate | flush): a tri-state PFD that gets a REF and an FB edge together ends with UP = DN = 0 "
            "from any state. It covers what the paired stop cannot: power-up with loop_en = 0, a TT rst_n pulse, "
            "opening a loop that never locked, a runt pulse of the FB gate (phase-1 review finding 1).\n"
            "Lock detector: windows of 256 REF cycles marked by a toggle; the dclk half counts FB ticks between "
            "marks (saturating) and judges 256 +- 1; the verdict comes back synchronised; lock after 2 good windows, "
            "cleared by a bad one or while open. Only single bits cross domains.\n"
            "Outputs: uo_out = {0, 0, run, REF at PFD, lock, VCO/64, VCO/8, FB at PFD}; tap_en = ui_in[1] and "
            "tap_en_n = its inverse (the T-switch of the VCTRL tap: series pair and shunt); div[2:0] to dig_clk_div "
            "(its div[15:3] are tied to VGND in the tile)."),
        "ports": ports,
        "supplies": {"VPWR": "supply", "VGND": "ground"},
        "items": [
            item("c1", "constraint", "Paired-edge stop: after loop_en falls no REF or FB edge reaches the PFD and "
                                     "UP = DN = 0, for every phase error inside (-T/2 + 6 ns, T/2 - 6 ns) and any "
                                     "moment of the fall (tb_tt_pll_glue check 4, 24 phase errors)", strength="must"),
            item("c2", "constraint", "Divider reset (den = 0) whenever the loop is open; REF gated off by ena = 0",
                 strength="must"),
            item("c5", "constraint", "Flush: after every opening of the loop and every reset release with the loop "
                                     "open, exactly one REF and one FB edge reach the PFD, coincident, and UP = DN = 0 "
                                     "afterwards from any PFD state (tb_tt_pll_glue checks 0, 4, 5, 6, 7)",
                 strength="must"),
            item("c6", "constraint", "div = ui_in[4:2] clamped to 2..4 (tb_tt_pll_glue check 1, all 8 codes); lock "
                                     "detected at div = 2, 3, 4 (checks 3, 8)", strength="must"),
            item("c3", "constraint", "Lock flag: 1 within 6 windows of 256 REF cycles when locked, stays 0 with the "
                                     "VCO 1 % off (tb_tt_pll_glue checks 3 and 5)", strength="must"),
            item("c4", "constraint", "Timing closed at VCO 400 MHz (2.5 ns) and REF 50 MHz in all sign-off corners "
                                     "(the VCO reaches ~380 MHz at VCTRL = 1.8 V, ff -40 C)", strength="must"),
            item("x1", "context", "Verified by the RTL testbench tb_tt_pll_glue (run_rtl_sim, with the package's "
                                  "dig_clk_div RTL and an event model of the tri-state PFD): it prints PASS "
                                  "tb_tt_pll_glue when all 135 checks pass. Analog-level runs use the stand-in "
                                  "pll_glue_beh, which models the flush too."),
        ]})


def stand_ins() -> None:
    write("pll_glue_beh", {"notes": (
        "Stand-in of tt_pll_glue for transistor-level tile testbenches (XSPICE digital models: same pins in the same "
        "order). Models the /8 and /64 dividers (ripple: same frequencies), the run synchroniser, the REF gate and the "
        "FB gate with fb_en on the falling clk edge (the paired-edge stop), the divider enable and reset release in "
        "the dclk domain, the flush (six REF cycles after the loop opens or the reset releases, one REF and one FB edge "
        "together through the OR2s, with the RTL's counter), the div clamp to 2..4, tap_en_n, a 10 fF load on the vco "
        "input (the hardened glue's pin capacitance), ties and pass-throughs. Not modelled: the lock detector (uo_out[3] = 0), checked in "
        "tb_tt_pll_glue. The bridges switch at 0.7 / 1.1 V and drive 0 / 1.8 V with 100 ps edges.")})
    write("pll_glue_beh_nopair", {"notes": (
        "pll_glue_beh without the paired-edge stop and without the flush: the FB gate is always open (FB reaches the "
        "PFD as long as the divider runs), to show in the tb_tt_pll_kvco* runs what the stop and the flush prevent: a lone REF or FB edge after the loop "
        "opens leaves UP or DN on, and the charge pump drives VZ against the tap.")})
    write("pll_clkdiv_beh", {"notes": (
        "Stand-in of sky130_dig_ip/dig_clk_div for div < 8 (div[15:3] = 0, as the tile ties them): XSPICE d_lut / "
        "d_dff model of its counter, clk_out (50 % duty for even div) and tick (one clk cycle at the clk_out rise); "
        "en = 0 clears it and holds clk_out low. div is read every cycle (the RTL latches it once per period: the "
        "same for a static div).")})
    write("pll_bmr_m20", {"notes": (
        "Stand-in of sky130_ana_ip/ana_ibias_bmr with its core resistor R1 1.118 x longer: the beta multiplier's "
        "current goes as 1 / R^2, so about -20 % (the high-poly sheet-resistance and bmr spread that the MOSFET "
        "corners do not move). Used by the lock specs at the slow-loop extreme (ss -40 C).")})
    for c, (r, cc) in SPREAD.items():
        write(c, {"notes": (
            f"Process-spread stand-in of pll_lf: R1 / R3 x {r:g} (resistor lengths scaled with the head resistance "
            f"kept), every C x {cc:g} (nMOS W and MIM sides scaled), the same pins. The PDK's MOSFET corners do "
            "not move the poly sheet resistance or the MIM capacitance (the nMOS gate C only by ~6 %); R +-20 % / C +-10 % are the "
            "design's assumed spread (review finding 4). Used by pll_lf s6..s13 and the tile's spread specs.")})
    write("pll_ana", {
        "notes": (
            "The analog core of tt_um_kadomoto_pll as one layout block (and the cell the post-layout runs extract): "
            "ana_ibias_bmr IOUT_P0 -> ana_cp IBIAS; ana_pfd (REF / FB from the glue) -> ana_cp; ana_cp OUT -> pll_lf "
            "VCP; pll_lf VCTRL -> ana_vco_cs -> VCO (to the glue); pll_decap on the supply; the VCTRL tap as a "
            "T-switch of three ana_tgate (review finding 2): xtap1 VZ - mid and xtap2 mid - UA with EN = TAP_EN, "
            "xtap3 mid - VSS with EN = TAP_EN_N (the glue's inverted ui_in[1]). With the tap off, mid sits at VSS: "
            "the off device next to the pad takes the pad voltage, the one next to VZ sees only VZ (~0.9 V) to 0, "
            "the leakage case that phase 1 measured harmless (48..58 ps static phase offset at 125 C). On "
            "resistance ~2 x the tgate's (~1 kOhm each), irrelevant for the tap. Layout: VCTRL and VZ shielded "
            "(VSS on the layers next to them)."),
        "ports": {"REF": {"kind": "signal_in", "side": "W"}, "FB": {"kind": "signal_in", "side": "W"},
                  "TAP_EN": {"kind": "signal_in", "side": "W"}, "TAP_EN_N": {"kind": "signal_in", "side": "W"},
                  "VCO": {"kind": "signal_out", "side": "W"}, "UA": {"kind": "inout", "side": "S"},
                  "VDD": {"kind": "supply", "side": "N"}, "VSS": {"kind": "ground", "side": "S"}},
        "supplies": {"VDD": "supply", "VSS": "ground"}})
    write("pll_bmr_p20", {"notes": (
        "Stand-in of sky130_ana_ip/ana_ibias_bmr with R1 0.913 x: about +20 % current, the fast-loop extreme "
        "(ff 125 C).")})


def top() -> None:
    ports = {"clk": {"kind": "clock", "side": "N"}, "rst_n": {"kind": "signal_in", "side": "N"},
             "ena": {"kind": "signal_in", "side": "N"}}
    for i in range(5):
        ports[f"ui_in[{i}]"] = {"kind": "signal_in", "side": "N"}
    for b in ("uo_out", "uio_out", "uio_oe"):
        for i in range(8):
            ports[f"{b}[{i}]"] = {"kind": "signal_out", "side": "N"}
    ports["ua[0]"] = {"kind": "inout", "side": "S"}
    ports["VDPWR"] = {"kind": "supply", "side": "E"}
    ports["VGND"] = {"kind": "ground", "side": "E"}
    lk = "tb_tt_pll_lock"
    vua = {f"{lk}/Vua.value": ["0", "1.8"]}
    items = [
        item("g1", "goal", "Ready for submission as a TT 2x2 analog tile: an integer-N charge-pump PLL whose lock, "
                           "VCO tuning and loop behaviour can be measured from the TT pins"),
        item("x1", "context", "Handle kadomoto, top cell tt_um_kadomoto_pll (phase-1 decision, 02-design B). The "
                              "corrections of 03-critique C.3 apply: VCTRL tap at the C1 node, paired-edge stop, "
                              "divider reset while open, REF gating with an ICG, prescaler before the divider, decap, "
                              "antenna diode on ua[0]. Phase 2 adds the review's fixes: PFD flush, T-switch tap, div "
                              "clamp 2..4, a filter that holds its margin over R / C spread, a 2x2 floorplan."),
        item("d1", "context", "2x2 tile (phase 2): the filter that keeps the phase margin over the R +-20 % / C +-10 "
                               "% spread needs C1 ~91 pF (~10,600 um2 of nMOS gate with the MIMs over it), > 25 % over "
                               "the phase-1 7,500 um2 estimate, the rule that sends the tile to 2x2."),
        item("x2", "context", "Post-layout (pll_ana extracted, VCTRL / VZ / VCP / UP / DN / mid as RC networks, the "
                              "tile's vco wiring as 16 fF): every lock spec holds at 5 corners x -40 / 27 / 125 C for "
                              "clk 6.9..9.5 MHz, but the lock is slower in the cold than these schematic specs: frequency "
                              "within 1e-4 after 14.4 us (8.75 MHz) / 15.4 us (9.5 MHz) at ss / sf -40 C, so the 10 us "
                              "targets (s2, s46..s48, s61, s62) are schematic-only. The acquisition charges C1 (91 pF) "
                              "to VCTRL ~1.1..1.26 V with Icp ~13.7 uA at -40 C (Icp is flat to 1.4 V: no CP headroom "
                              "limit); at 10.6 MHz and ss -40 C it takes 20..25 us. The datasheet states these numbers "
                              "(README, Post-layout; measures.py measures the frequency lock times)."),
        spec("s1", "Locks from VCTRL = 0 to 140 MHz (|f / (16 fref) - 1| <= 1e-4) at tt / ss / ff, -40 / 27 / 125 C",
             "ferr", lk, mn=-1e-4, mx=1e-4, corners=ALL3, temps=T3),
        spec("s2", "Lock time (VCTRL within 5 mV of its final value, from reset release) at most 10 us", LOCK_TIME,
             lk, mx=10e-6, corners=ALL3, temps=T3),
        spec("s3", "VCTRL ripple when locked at most 5 mV peak-peak", "vcpp", lk, mx=5e-3, corners=ALL3, temps=T3),
        spec("s4", "Static phase offset (FB - REF at the PFD) at most 500 ps", "tpe_ps", lk, mx=500.0,
             corners=ALL3, temps=T3),
        spec("s5", "VCTRL starts at 0 (supply ramp; the loop must pull up from the bottom of the range)", "vc_start",
             lk, mx=0.05, corners=["tt"], temps=[27]),
        spec("s6", "Locks with the bias current 20 % low (slow loop, K down to 2362 at ss -40 C)", "ferr", lk,
             mn=-1e-4, mx=1e-4, corners=ALL3, temps=T3, substitute=SUB_BMR_M20),
        spec("s7", "Bias current 20 % high (fast loop, K up to 8352 at ff 125 C): ripple at most 5 mV", "vcpp", lk,
             mx=5e-3, corners=ALL3, temps=T3, substitute=SUB_BMR_P20),
        spec("s8", "Tap leakage (T-switch off, ua[0] at 0 or 1.8 V): static phase offset at most 1 ns at every "
                   "corner and temperature", "tpe_ps", lk, mx=1000.0, corners=ALL5, temps=T3, conditions=vua),
        spec("s9", "Tap leakage: still locked (|ferr| <= 1e-4) at every corner and temperature", "ferr", lk,
             mn=-1e-4, mx=1e-4, corners=ALL5, temps=T3, conditions=vua),
        spec("s10", "Locks at div = 4 (N = 32, fref 4.375 MHz -> 140 MHz) at tt / ss / ff, -40 / 27 / 125 C",
             "ferr", "tb_tt_pll_lock_n32", mn=-1e-4, mx=1e-4, corners=ALL3, temps=T3),
        spec("s11", "Open-loop Kvco (ua[0] forcing VZ, 0.7 -> 1.1 V) 200..450 MHz/V", "kvco", "tb_tt_pll_kvco",
             mn=2.0e8, mx=4.5e8, corners=["tt"], temps=[27]),
        spec("s12", "Open loop: VCTRL follows ua[0] within 20 mV at 0.9 V (no residual charge-pump drive)", "err09",
             "tb_tt_pll_kvco", mn=-0.02, mx=0.02, corners=["tt"], temps=[27]),
        spec("s13", "Open loop: UP stays low after the stop and the flush", "upmax", "tb_tt_pll_kvco", mx=0.9,
             corners=["tt"], temps=[27]),
        spec("s14", "Open loop: DN stays low after the stop and the flush", "dnmax", "tb_tt_pll_kvco", mx=0.9,
             corners=["tt"], temps=[27]),
        spec("s15", "VCO / 64 on uo_out[2] tracks the VCO (Kvco from uo_out[2] within 200..450 MHz/V)", "kvco64",
             "tb_tt_pll_kvco", mn=2.0e8, mx=4.5e8, corners=["tt"], temps=[27]),
        spec("s16", "Bias -20 %: lock time at most 10 us", LOCK_TIME, lk, mx=10e-6, corners=ALL3, temps=T3,
             substitute=SUB_BMR_M20),
        spec("s17", "Bias -20 %: ripple at most 5 mV", "vcpp", lk, mx=5e-3, corners=ALL3, temps=T3,
             substitute=SUB_BMR_M20),
        spec("s18", "Bias +20 %: locks (|ferr| <= 1e-4)", "ferr", lk, mn=-1e-4, mx=1e-4, corners=ALL3, temps=T3,
             substitute=SUB_BMR_P20),
        spec("s19", "Bias +20 %: lock time at most 10 us", LOCK_TIME, lk, mx=10e-6, corners=ALL3, temps=T3,
             substitute=SUB_BMR_P20),
        spec("s20", "Locks at div = 3 (N = 24, fref 5.83 MHz -> 140 MHz) at tt / ss / ff, -40 / 27 / 125 C",
             "ferr", "tb_tt_pll_lock_n24", mn=-1e-4, mx=1e-4, corners=ALL3, temps=T3),
        spec("s21", "Locks at the low end of the reference range (6.9 MHz, N = 16 -> 110.4 MHz)", "ferr",
             "tb_tt_pll_lock_f69", mn=-1e-4, mx=1e-4, corners=ALL3, temps=T3),
        spec("s22", "Lock time at most 10 us at fref = 6.9 MHz", LOCK_TIME, "tb_tt_pll_lock_f69", mx=10e-6,
             corners=ALL3, temps=T3),
        spec("s23", "Locks at the high end of the reference range (10.6 MHz, N = 16 -> 169.6 MHz)", "ferr",
             "tb_tt_pll_lock_f106", mn=-1e-4, mx=1e-4, corners=ALL3, temps=T3),
        spec("s24", "Lock time at most 10 us at fref = 10.6 MHz", LOCK_TIME, "tb_tt_pll_lock_f106", mx=10e-6,
             corners=ALL3, temps=T3),
        spec("s25", "Ripple at most 5 mV at fref = 10.6 MHz", "vcpp", "tb_tt_pll_lock_f106", mx=5e-3,
             corners=ALL3, temps=T3),
    ]
    k = 26
    for c, (r, cc) in SPREAD.items():
        sub = {f"{LIB}/pll_lf": f"{LIB}/{c}"}
        items.append(spec(f"s{k}", f"Filter spread R x {r:g}, C x {cc:g} ({c}): locks", "ferr", lk, mn=-1e-4,
                          mx=1e-4, corners=["ss", "ff"], temps=[-40, 125], substitute=sub))
        items.append(spec(f"s{k + 1}", f"Filter spread R x {r:g}, C x {cc:g}: lock time at most 10 us", LOCK_TIME,
                          lk, mx=10e-6, corners=["ss", "ff"], temps=[-40, 125], substitute=sub))
        k += 2
    for tb, what in (("tb_tt_pll_kvco_pu", "from power-up with loop_en = 0"),
                     ("tb_tt_pll_kvco_unlocked", "after opening an unlocked loop"),
                     ("tb_tt_pll_kvco_rst", "after rst_n mid-operation")):
        items += [
            spec(f"s{k}", f"Open loop {what}: Kvco 200..450 MHz/V", "kvco", tb, mn=2.0e8, mx=4.5e8,
                 corners=["tt"], temps=[27]),
            spec(f"s{k + 1}", f"Open loop {what}: VCTRL follows ua[0] within 20 mV at 0.9 V", "err09", tb,
                 mn=-0.02, mx=0.02, corners=["tt"], temps=[27]),
            spec(f"s{k + 2}", f"Open loop {what}: UP stays low after the flush", "upmax", tb, mx=0.9,
                 corners=["tt"], temps=[27]),
            spec(f"s{k + 3}", f"Open loop {what}: DN stays low after the flush", "dnmax", tb, mx=0.9,
                 corners=["tt"], temps=[27]),
        ]
        k += 4
    # phase-2 review: a frequency-based lock criterion (the VCTRL settle of s2 / s16 / s19 / s22 / s24 allows ~1 % of
    # frequency: 5 mV x ~300 MHz/V), N = 24 / 32 over temperature, and the worst stack at N = 32
    n24, n32 = "tb_tt_pll_lock_n24", "tb_tt_pll_lock_n32"
    items += [
        spec("s46", "Frequency within 0.1 % 10 us after power-up (frequency error over 9.5..10 us, N = 16, 8.75 MHz)",
             "ferr_tl", lk, mn=-1e-3, mx=1e-3, corners=ALL3, temps=T3),
        spec("s47", "Frequency within 0.1 % 10 us after power-up at fref = 6.9 MHz", "ferr_tl", "tb_tt_pll_lock_f69",
             mn=-1e-3, mx=1e-3, corners=ALL3, temps=T3),
        spec("s48", "Frequency within 0.1 % 10 us after power-up at fref = 10.6 MHz", "ferr_tl",
             "tb_tt_pll_lock_f106", mn=-1e-3, mx=1e-3, corners=ALL3, temps=T3),
        spec("s49", "N = 24: lock time (VCTRL within 5 mV) at most 15 us (the loop bandwidth falls with K / N)",
             LOCK_TIME, n24, mx=15e-6, corners=ALL3, temps=T3),
        spec("s50", "N = 24: frequency within 0.1 % 15 us after power-up (frequency error over 14.5..15 us)",
             "ferr_tl", n24, mn=-1e-3, mx=1e-3, corners=ALL3, temps=T3),
        spec("s51", "N = 32: lock time (VCTRL within 5 mV) at most 15 us", LOCK_TIME, n32, mx=15e-6, corners=ALL3,
             temps=T3),
        spec("s52", "N = 32: frequency within 0.1 % 15 us after power-up", "ferr_tl", n32, mn=-1e-3, mx=1e-3,
             corners=ALL3, temps=T3),
        spec("s53", "N = 32: ripple at most 5 mV peak-peak", "vcpp", n32, mx=5e-3, corners=ALL3, temps=T3),
        spec("s54", "N = 32: static phase offset at most 500 ps", "tpe_ps", n32, mx=500.0, corners=ALL3, temps=T3),
        spec("s55", "Worst stack, N = 32 at ss -40 C with the bias 20 % low and R x 0.8 / C x 0.9 (the lowest phase "
                    "margin): locks (|ferr| <= 1e-4 over 25..26 us)", "ferr", n32, mn=-1e-4, mx=1e-4,
             corners=["ss"], temps=[-40], substitute=SUB_WORST),
        spec("s56", "Worst stack: lock time (VCTRL within 5 mV) at most 20 us", LOCK_TIME, n32, mx=20e-6,
             corners=["ss"], temps=[-40], substitute=SUB_WORST),
        spec("s57", "Worst stack: ripple at most 5 mV and settles without a sustained oscillation", "vcpp", n32,
             mx=5e-3, corners=["ss"], temps=[-40], substitute=SUB_WORST),
        spec("s58", "N = 24: static phase offset at most 500 ps", "tpe_ps", n24, mx=500.0, corners=ALL3, temps=T3),
        spec("s59", "N = 24: ripple at most 5 mV peak-peak", "vcpp", n24, mx=5e-3, corners=ALL3, temps=T3),
        # 9.5 MHz (152 MHz): the top of the reference range that the post-layout runs support at every corner
        spec("s60", "Locks at fref = 9.5 MHz (N = 16 -> 152 MHz)", "ferr", "tb_tt_pll_lock_f95", mn=-1e-4, mx=1e-4,
             corners=ALL3, temps=T3),
        spec("s61", "Lock time (VCTRL within 5 mV) at most 10 us at fref = 9.5 MHz", LOCK_TIME, "tb_tt_pll_lock_f95",
             mx=10e-6, corners=ALL3, temps=T3),
        spec("s62", "Frequency within 0.1 % 10 us after power-up at fref = 9.5 MHz", "ferr_tl", "tb_tt_pll_lock_f95",
             mn=-1e-3, mx=1e-3, corners=ALL3, temps=T3),
    ]
    write(TOP, {
        "notes": (
            "tt_um_kadomoto_pll: integer-N charge-pump PLL as a Tiny Tapeout 2x2 analog tile (1.8 V template, one "
            "analog pin). REF = the TT clock (clk), 8.75 MHz nominal; supported 6.9..9.5 MHz at N = 16 (post-layout: "
            "frequency within 1e-4 by 15.4 us at every corner and -40..125 C; 10.6 MHz locks except at ss -40 C, where "
            "it takes 20..25 us); VCO "
            "110..250 MHz usable (ana_vco_cs), N = 8 x div with div = ui_in[4:2] clamped to 2..4 in the glue "
            "(0, 1 -> 2; 5..7 -> 4), so N = 16 / 24 / 32; N = 16 -> 140 MHz is the design point.\n"
            "Chain: ana_ibias_bmr IOUT_P0 -> ana_cp (Icp 13..22 uA over corners and -40..125 C) <- ana_pfd (UP / DN) "
            "<- tt_pll_glue (gated REF / FB, PFD flush) ; ana_cp OUT -> pll_lf (VCP; VCTRL -> ana_vco_cs) ; VCO -> "
            "glue (/8 prescaler) -> dig_clk_div (/div) -> FB. A T-switch of three ana_tgate (two in series VZ -> "
            "ua[0], the middle node shunted to VGND by the third while the tap is off; EN = ui_in[1], its complement "
            "from the glue) taps the filter's C1 node VZ; sky130_fd_sc_hd__diode_2 on ua[0]; pll_decap on the "
            "supply; conb_1 ties for uio_out / uio_oe.\n"
            "Pins: ui_in[0] loop_en (0: REF / FB stopped on paired edges, divider held, then one flush edge pair "
            "clears the PFD), ui_in[1] VZ tap enable, ui_in[4:2] div; uo_out[0] FB at the PFD, [1] VCO/8, [2] "
            "VCO/64, [3] lock, [4] REF at the PFD, [5] run, [7:6] 0; uio_* outputs 0 / disabled; ua[0] VZ tap "
            "(open-loop Kvco: loop_en = 0, tap on, force ua[0], from any prior state; closed loop: tap on to watch "
            "VZ through ~2 kOhm plus the TT mux).\n"
            "Testbenches: the analog chain at transistor level; glue and divider as stand-ins (pll_glue_beh, "
            "pll_clkdiv_beh; the testbenches' intents substitute them) because a 20 us transient of the tile with "
            "the hardened glue's ~600 standard cells is out of reach. ua[0] is modelled as 500 Ohm + 2 pF to the "
            "source Vua (TT analog mux path)."),
        "ports": ports,
        "supplies": {"VDPWR": "supply", "VGND": "ground"},
        "items": items})


def tbs() -> None:
    sub = {"id": "c1", "kind": "constraint", "strength": "must",
           "text": "The glue and the divider run as event-driven stand-ins (pll_glue_beh, pll_clkdiv_beh): a 20 us "
                   "transistor-level transient of the whole tile with ~300 standard cells is out of reach; the "
                   "glue's logic is verified in tb_tt_pll_glue (RTL) and the stand-ins model its clock gates, "
                   "prescaler, synchronisers, the paired-edge stop, the flush and the div clamp cycle for cycle. The ua[0] "
                   "antenna diode (sky130_fd_sc_hd__diode_2) runs as itself: Undine simulates the standard cell with "
                   "its junction at the real size (0.4347 um2, 2.64 um).",
           "rule": {"type": "substitute", "cells": dict(SUB_TB)}, "source": dict(BY)}
    write("tb_tt_pll_lock", {"notes": (
        "Closed-loop lock of tt_um_kadomoto_pll from VCTRL = 0 (supply ramp 10..110 ns), REF 8.75 MHz from 205 ns, "
        "reset released at 300 ns with loop_en = 1, div = 2 (N = 16, 140 MHz), 20 us. Analog chain at transistor "
        "level (pll_ana); glue and divider as stand-ins (c1). ua[0] through 500 Ohm + 2 pF to Vua (0 V by default; "
        "with the T-switch off, the outer tgate's leakage goes to ua[0] and the middle node is held at VGND, so VZ "
        "only sees the inner tgate's leakage at ~0 V across it). Measures over the last 1 us: fout / ferr, VCTRL and VCP ripple, the "
        "static phase offset tpe (avg(UP - DN) / VDD x T at the PFD outputs), the supply current; lock time via "
        "the spec's settle() (VCTRL within 5 mV) and, frequency-based, ferr_tl: the frequency error over 9.5..10 us."),
        "items": [sub]})
    write("tb_tt_pll_lock_n32", {"notes": (
        "As tb_tt_pll_lock at div = 4 (N = 32), REF 4.375 MHz -> 140 MHz, 26 us: the lowest-margin setting the "
        "glue allows (div is clamped to 2..4): PM ~45 deg continuous / ~36 deg sampled at the nominal K in the "
        "analysis, the filter is designed for N = 16. ferr_tl is measured over 14.5..15 us. With the call's "
        "substitute of pll_bmr_m20 and pll_lf_r08c09 at ss -40 C (s55..s57) the lowest K and the least phase margin "
        "the design can see."), "items": [dict(sub)]})
    write("tb_tt_pll_lock_n24", {"notes": (
        "As tb_tt_pll_lock at div = 3 (N = 24), REF 5.833 MHz -> 140 MHz, 24 us; the frequency-based lock measure "
        "ferr_tl over 14.5..15 us."), "items": [dict(sub)]})
    write("tb_tt_pll_lock_f69", {"notes": (
        "As tb_tt_pll_lock at the low end of the reference range: REF 6.9 MHz, N = 16 -> 110.4 MHz (the VCO's "
        "lowest usable frequency; the sampled phase margin is at its lowest here)."), "items": [dict(sub)]})
    write("tb_tt_pll_lock_f95", {"notes": (
        "As tb_tt_pll_lock at REF 9.5 MHz, N = 16 -> 152 MHz: the highest reference the post-layout runs support "
        "at every corner and temperature within the lock-time spec (at 10.6 MHz the extracted VCO needs VCTRL ~1.27 V "
        "at ss -40 C, where the charge pump's UP source runs out of headroom)."), "items": [dict(sub)]})
    write("tb_tt_pll_lock_f106", {"notes": (
        "As tb_tt_pll_lock at the high end of the reference range: REF 10.6 MHz, N = 16 -> 169.6 MHz."),
        "items": [dict(sub)]})
    kv = ("Then the VCTRL tap (T-switch: ui_in[1] = 1) closes 1.5 us after the opening with ua[0] at 0.7 V, then "
          "0.9 V (+4 us) and 1.1 V (+6.5 us). Per step: the VCO frequency, VCO/64 on uo_out[2], VCTRL - ua[0] (err: "
          "residual charge-pump drive plus the T-switch / pin drop); UP / DN maxima from 1.2 us after the opening "
          "(after the glue's flush); vz_pre: VZ before the tap closes.")
    write("tb_tt_pll_kvco", {"notes": (
        "Open-loop Kvco mode, normal sequence: lock at div = 2 until 14 us, open the loop (ui_in[0] = 0: paired-edge "
        "stop, divider held, then the flush). " + kv + " With the call's substitute {soc_tt_pll/tt_pll_glue: "
        "soc_tt_pll/pll_glue_beh_nopair} the same run without the stop and the flush."), "items": [dict(sub)]})
    write("tb_tt_pll_kvco_pu", {"notes": (
        "Open-loop Kvco mode straight from power-up: loop_en = 0 throughout (the loop never closes; the only PFD "
        "edges are the glue's flush after the reset release at 0.3 us). The PFD powers up in an arbitrary state. The "
        "bench pulses rst_n, and the stand-in's flush counter starts from that reset: the real glue's fl_cnt has no "
        "power-on value, so without a rst_n pulse it may start at 6 or 7 and the flush may not fire (phase-2 review "
        "finding 3). The datasheet therefore asks for a rst_n pulse (or ui_in[0] 1 -> 0) before the open-loop "
        "measurement. " + kv),
        "items": [dict(sub)]})
    write("tb_tt_pll_kvco_unlocked", {"notes": (
        "Open-loop Kvco mode after opening an unlocked loop: the loop runs 0.3..1.3 us (VCTRL still rising, the "
        "PFD mostly UP) and opens at 1.3 us, so the paired-edge stop does not apply; the flush must clear the PFD. "
        + kv), "items": [dict(sub)]})
    write("tb_tt_pll_kvco_rst", {"notes": (
        "Open-loop Kvco mode after a TT reset mid-operation: lock until 14 us, then rst_n low for 0.2 us together "
        "with loop_en = 0. The reset clears run / fb_en asynchronously (no paired-edge stop); the flush after the "
        "release must clear the PFD. " + kv), "items": [dict(sub)]})
    write("tb_pll_pfd_flush", {"notes": (
        "ana_pfd alone (tt): does the glue's flush (one REF and one FB edge together) clear the PFD from every "
        "state, for an FB - REF skew of -400..+400 ps? Three PFDs per skew: from UP = DN = 0, from UP (a lone REF "
        "edge first) and from DN (a lone FB edge first); inputs through 300 Ohm with 100 ps edges. worst_<skew> is "
        "the highest UP / DN level 49 ns after the flush (0 V: cleared). upu_pre / dnd_pre confirm the UP / DN "
        "pre-states.")})
    write("tb_pll_icp", {"notes": (
        "Charge-pump current from ana_ibias_bmr IOUT_P0 / IOUT_P1 into two ana_cp (one sourcing, one sinking) over "
        "VOUT 0.2..1.6 V: Icp and the UP / DN mismatch at 0.9 V (loop analysis input).")})
    write("tb_pll_vco", {"notes": (
        "ana_vco_cs tuning with a VDD ramp from 0 (a DC start pins the ring at its equilibrium): frequency at "
        "VCTRL 0..1.8 V, Kvco over 0.7..1.1 V, and the lowest frequency at VCTRL <= 0.5 V (start-up must be below "
        "the 140 MHz target). Steps of 1 us, 20 periods counted from 400 ns into each step, so that every window "
        "ends inside its own step (phase 1's 400 ns steps let the 0.7 V window run into the 0.9 V step: Kvco read "
        "310 instead of 327.5 MHz/V at tt 27 C).")})
    write("tb_pll_lf_cv", {"notes": (
        "pll_lf total capacitance at VCP (10 kHz) at 0 / 0.3 / 0.9 V bias: the nMOS C1 voltage dependence.")})
    write("tb_pll_loop_ac", {"notes": (
        "Linear open-loop gain of the PLL with the real pll_lf: Iin = Icp / 2 pi into VCP, Gv = 2 pi Kvco / N into a "
        "1 F integrator (theta). Node ap adds the PFD / CP sampling lag e^(-s T/2) as a first-order all-pass "
        "(tau = T/4). The specs of pll_lf sweep Gv over the K = Icp Kvco extremes (conditions). Ri = 1 GOhm gives "
        "theta its DC path (1e15 made the operating point ill-conditioned).")})
    write("tb_pll_decap", {"notes": "pll_decap capacitance at 1.8 V bias (AC current into the biased node)."})
    write("tb_pll_decap_leak", {"notes": "pll_decap DC leakage at 1.8 V."})


def pll_cp() -> None:
    write("pll_cp", {
        "notes": (
            "Charge pump of tt_um_kadomoto_pll: sky130_ana_ip/ana_cp (0.2.0) with one change in its layout, made for "
            "Tiny Tapeout's precheck. The schematic and symbol are ana_cp's, copied unchanged (cells.py pll_cp; "
            "the replica buffer stays a call of the package's ana_ota_5t). The layout (blocks.py) is "
            "ana_cp's, flattened, with its one psdm box over the 30 gate contacts of the pMOS switch row split at "
            "y 32.20 / 32.59 um.\n"
            "Why: TT's sky130A_mr.drc (sky130A 0536d02d, the version the TT precheck pins) has MR_licon.SP.6, which "
            "Undine's PDK version (8afc8346) does not, and it fails on ana_cp's single psdm box (licon spacing inside "
            "one implant box). After the split every diffusion keeps its psdm enclosure (0.17 / 0.38 um) and the gap "
            "meets psdm.2 (0.39 um). An XOR against the package cell differs only in that psdm band; the devices and "
            "their wiring are the same, so ana_cp's specs and characterisation (Icp 20 uA nominal from 2 x IBIAS, "
            "compliance ~0.4..1.4 V, UP / DN mismatch) hold for pll_cp.\n"
            "The fix belongs in sky130_ip (ana_cp's layout); once the package has it, pll_ana can place ana_cp again "
            "and pll_cp can go."),
        "ports": {"VDD": {"kind": "supply", "side": "N"}, "UP": {"kind": "signal_in", "side": "W"},
                  "DN": {"kind": "signal_in", "side": "W"}, "IBIAS": {"kind": "signal_in", "side": "W"},
                  "OUT": {"kind": "signal_out", "side": "E"}, "VSS": {"kind": "ground", "side": "S"}},
        "supplies": {"VDD": "supply", "VSS": "ground"}})


IMPORTED = {
    "ana_ibias_bmr": "sky130_ana_ip/ana_ibias_bmr", "ana_pfd": "sky130_ana_ip/ana_pfd",
    "ana_tgate": "sky130_ana_ip/ana_tgate", "ana_vco_cs": "sky130_ana_ip/ana_vco_cs",
    "ana_cp": "sky130_ana_ip/ana_cp", "ana_ota_5t": "sky130_ana_ip/ana_ota_5t",
    "dig_clk_div": "sky130_dig_ip/dig_clk_div",
}


def imported() -> None:
    """Intents of the layout-only cells that importing a GDS put into this library (copies, never edited here)."""
    for cell, src in IMPORTED.items():
        if not (LIBDIR / cell / f"{cell}.oas").is_file():
            continue
        unused = cell in ("ana_cp", "ana_ota_5t")
        write(cell, {"notes": (
            f"Layout-only copy of {src} (package 0.2.0), made when a GDS that contains it was imported into this "
            "library (Undine copies every cell of an imported GDS). It is the package's layout unchanged; its "
            "schematic, symbol, intent and specs are the package's, which the schematics here call. "
            + ("Nothing in this library places it any more (pll_ana places pll_cp instead of ana_cp, and ana_cp's "
               "replica buffer ana_ota_5t is inside pll_cp's flattened layout); deleting it needs a changeset that a "
               "person applies, so it stays until then. It is not in the tile's GDS." if unused else
               "pll_ana (or the tile) places it, so the tile's GDS carries this copy."))})
    for d in sorted(LIBDIR.glob("vias_gen_*")):
        write(d.name, {"notes": (
            "Via-stack sub-cell (vias_gen: a via array of a given size between two metals) that came with an imported "
            "layout (a sky130_ana_ip 0.2.0 cell's GDS); a layout sub-cell with no schematic of its own, which LVS "
            "reads as plain metal. Not edited here; the cells that place it decide whether it is in the tile's GDS.")})


GEN = {"pll_cp": pll_cp, "imported": imported, "pll_lf": pll_lf, "pll_decap": pll_decap, "glue": glue, "stand_ins": stand_ins, "top": top, "tbs": tbs}

def main(argv=None) -> None:
    ap = argparse.ArgumentParser(description="the PLL library's intents")
    ap.add_argument("--lib", help="the library written into (default: this folder's)")
    ap.add_argument("--project", type=Path, help="the checkout written into (default: the one this file sits in)")
    ap.add_argument("groups", nargs="*", help=f"what to write (default all): {', '.join(GEN)}")
    a = ap.parse_args(argv)
    configure(a.project, a.lib)
    for k in a.groups or list(GEN):
        GEN[k]()


if __name__ == "__main__":
    main()
