"""cells.py: the schematics, symbols and testbenches of the PLL tile's library, and the ONE place of its device and
loop values (VALUES: blocks.py, intents.py and loop.py import them from here). A library hook (tile.yaml hooks.cells):
the kit does not run it; the designer does, and reviews what it wrote as a git diff (sar.md gotcha 19: a schematic
cannot be replaced over Undine's HTTP API, so schematics are a disk write path).

    PYTHONPATH=$UNDINE_SRC/server:$PWD pixi run --manifest-path $UNDINE_SRC/pixi.toml -q \\
        python libs/soc_tt_pll/cells.py [--lib LIB] [--project DIR] [cell ...]

(from the project folder; kit/README.md "Running the kit"). LIB (default: this folder's library) names the library
written into, libs/LIB/, and its tile.yaml gives the tile cell (`cell`, tt_pll) and the TT name (`top_module`);
--project writes into another checkout (a scratch copy to diff against). Without cells it writes every one of GEN
(below). It writes a file only when its text changes. Every schematic places its symbols with every pin on a net
label (devices/lab_pin.sym, no wires); symbols are Undine's box symbols (xschem.make_symbol) with the port sides
given here. The intents (.intent.yaml) are intents.py's; the layouts blocks.py's and assemble.py's (kit.tt prepare).
"""
from __future__ import annotations

import argparse
import math
import os
import sys
from pathlib import Path

if os.environ.get("UNDINE_SRC"):                    # else Undine's server sources come from PYTHONPATH
    sys.path.insert(0, str(Path(os.environ["UNDINE_SRC"]).expanduser() / "server"))

# ================================================================================================ VALUES
# The device and loop values of the PLL tile, in one place (plan D9: geometry is code; these are the numbers the
# schematics, intents, layouts and the loop analysis share). Plain Python, nothing imported.
VALUES = dict(
    # Third-order passive filter between the charge pump (VCP) and the VCO (VCTRL):
    #   C2: VCP - VSS (MIM);  R1 + C1: VCP - VZ - VSS;  R3: VCP - VCTRL;  C3: VCTRL - VSS (MIM).
    # C1 is an nMOS gate capacitor (nfet_01v8: gate = VZ, source / drain / body = VSS; in inversion at the locked VZ of
    # 0.7..1.1 V) with MIM capacitors in parallel (stacked over it in layout), so C1 at VZ = 0 is still ~38 % of its
    # locked value. Phase 2 first used cap_var_hvt varactors; they were replaced because (1) Undine's KLayout LVS has
    # no mapping for cap_var_* and (2) their model stalled the transient step at tt 125 C even with rshunt. ngspice
    # C(V) per 800 um2, tt 27 C: cap_var_hvt 1.8 / 6.1 / 6.4 pF at 0 / 0.6 / 0.9 V, nfet_01v8 L 4 1.8 / 5.2 / 6.0 pF;
    # over the 5 corners and -40..125 C the nMOS spreads 5.6..6.4 pF at 0.9 V (varactor 6.0..6.8).
    lf=dict(
        c1_mos_w=20.0, c1_mos_l=4.0, c1_mos_nf=33, c1_mos_n=4,  # 4 rows (one PCell each) of 33 fingers W 20 L 4:
                                                        # 10,560 um2, 79.5 pF at 0.9 V (tt), 24 pF at 0 V
        c1_mim_w=30.0, c1_mim_l=30.0, c1_mim_n=6,       # 6 MIMs 30 x 30 in parallel (over the nMOS rows): 11 pF
        c2_mim_w=34.0, c2_mim_l=34.0,                   # C2 (VCP shunt): 2.33 pF
        c3_mim_w=15.5, c3_mim_l=15.5,                   # C3 (third pole): 0.49 pF
        r_model="res_xhigh_po_1p41",                    # R = 246 + 1417 x L(um) (tt, ngspice): 1.41 um wide for matching
        r1_l=7.59,                                      # 11.0 kOhm
        r3_l=4.77,                                      # 7.0 kOhm
    ),
    # phase 2: C1 50 -> 91 pF, C2 2.9 -> 2.33 pF, R1 13 -> 11 kOhm, R3 10 -> 7 kOhm, so that the phase margin holds with
    # the R +-20 % / C +-10 % process spread over the whole K range and fref 6.9..10.6 MHz (README; loop.py)
    decap=dict(w=10.0, l=4.0, m=48),                    # pll_decap: nMOS gate capacitors (gate = VDD, S/D/B = VSS),
                                                        # ~15 pF (layout: two PCells of 24 fingers)
    fref=8.75e6,                                        # nominal reference: 140 MHz at N = 16
    # process-spread stand-ins of pll_lf (R / C scaled copies; Undine's corners move neither the poly sheet R nor the
    # MIM C): name -> (R factor, C factor)
    spread={"pll_lf_r08c09": (0.8, 0.9), "pll_lf_r08c11": (0.8, 1.1), "pll_lf_r12c09": (1.2, 0.9),
            "pll_lf_r12c11": (1.2, 1.1)},
    # K = Icp x Kvco (A x Hz/V) from the measured corners (tb_pll_icp, tb_pll_vco; README, loop design): the set the
    # filter was designed with (Kvco 214 .. 375 MHz/V)
    ks={"min (-20 % bias, ss -40 C)": 2362, "ss -40 C": 2953, "centre": 4441, "tt 27 C": 5129,
        "tt 27 C, Kvco 327.5": 5437, "ff 125 C": 6960, "max (+20 % bias, ff 125 C)": 8352},
    loop_icp=16.6e-6,                                   # charge-pump current, tt 27 C
    loop_k_names={"min": "min (-20 % bias, ss -40 C)", "nom": "tt 27 C", "max": "max (+20 % bias, ff 125 C)"},
    loop_n=16,
    # the filter's small-signal values for the linear analysis (loop.py): R from the lengths above (11.0 / 7.0 kOhm),
    # C1 at VZ = 0.9 V (nMOS gate capacitance + 6 MIMs, ngspice tt 27 C), C2 / C3 the MIMs
    loop_rc=dict(R1=11.0e3, C1=90.4e-12, C2=2.33e-12, R3=7.0e3, C3=0.49e-12),
    # fref of the loop-AC bench's sampled-loop all-pass (tb_pll_loop_ac Rlp, intents.py RLP)
    loop_frefs=(6.9e6, 8.75e6, 10.6e6),
    # the highest reference the post-layout lock runs support at every corner (tb_tt_pll_lock_f95, intents s60..s62);
    # the lock benches at the range ends use loop_frefs[0] / [2]
    fref_top=9.5e6,
)
LOOP_K = {k: float(VALUES["ks"][n]) for k, n in VALUES["loop_k_names"].items()}     # 2362 / 5129 / 8352


def rlp(fref: float) -> str:
    """tb_pll_loop_ac's Rlp.value: the all-pass tau = T / 4 with Clp = 1 pF, in Ohm."""
    return f"{1 / fref / 4 / 1e-12:.0f}"


# names the generators below read (views of VALUES, no second copy)
LF, DECAP, FREF, SPREAD = VALUES["lf"], VALUES["decap"], VALUES["fref"], VALUES["spread"]
LOOP_ICP, LOOP_N = VALUES["loop_icp"], VALUES["loop_n"]

# ================================================================================================ where
HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[1]                   # the checkout this file sits in (configure() may change it)
LIB = HERE.name                             # soc_tt_pll
LIBDIR = PROJECT / "libs" / LIB
TOP = "tt_pll"                              # the tile cell (tile.yaml cell; D4: neutral, the TT name is top_module)
TOP_MODULE = "tt_um_kadomoto_pll"           # tile.yaml top_module (the export's name)
ANA = "sky130_ana_ip"
DIG = "sky130_dig_ip"


def configure(project: Path | None = None, lib: str | None = None) -> None:
    """Where the generators write: libs/<lib>/ of `project`, with the tile cell and TT name from its tile.yaml."""
    global PROJECT, LIB, LIBDIR, TOP, TOP_MODULE, _SYMPATHS
    import yaml
    PROJECT = Path(project or PROJECT).expanduser().resolve()
    LIB = lib or LIB
    LIBDIR = PROJECT / "libs" / LIB
    tile = yaml.safe_load((LIBDIR / "tile.yaml").read_text()) or {}
    TOP, TOP_MODULE = tile.get("cell", TOP), tile.get("top_module", TOP_MODULE)
    _SYMPATHS = None


def _undine():
    global xschem, sym_pins, XComp, XFile, XText
    from undine.schematics import xschem
    from undine.schematics.schematic import sym_pins
    from undine.schematics.xschem import XComp, XFile, XText


def mos(model: str, name: str, w: float, l: float, mult: int = 1, nf: int = 1) -> dict:
    return {"name": name, "nf": str(nf), "ad": "'int((nf+1)/2) * W/nf * 0.29'",
            "pd": "'2*int((nf+1)/2) * (W/nf + 0.29)'", "ps": "'2*int((nf+2)/2) * (W/nf + 0.29)'",
            "nrd": "'0.29 / W'", "nrs": "'0.29 / W'", "sa": "0", "sb": "0", "sd": "0", "mult": str(mult),
            "spiceprefix": "X", "W": f"{w:g}", "L": f"{l:g}", "model": model,
            "as": "'int((nf+2)/2) * W/nf * 0.29'"}


class Sch:
    """A schematic: ports, instances with every pin on a label, code blocks."""

    def __init__(self):
        self.comps: list[XComp] = []
        self.labs: list[XComp] = []
        self.ports: list[tuple[str, str]] = []
        self.nets: dict[str, int] = {}
        self.resolver = xschem.SymbolResolver(symbol_paths())
        self.n = 0
        self.row = 0
        self.col = 0
        self.texts: list[XText] = []

    def port(self, name: str, kind: str) -> None:
        i = len(self.ports)
        self.ports.append((name, kind))
        x = -600 if kind == "ipin" else -400
        self.comps.append(XComp(f"devices/{kind}.sym", x, i * 30, 0, 0, {"name": f"p{i + 1}", "lab": name}))
        self.nets[name] = self.nets.get(name, 0) + 1

    def _slot(self, x, y):
        if x is None:
            x, y = 400 * (self.n_inst() % 6), 400 * (self.n_inst() // 6)
        return x, y

    def n_inst(self) -> int:
        return sum(1 for c in self.comps if not c.sym.startswith("devices/") or c.sym.endswith(("vsource.sym",
                   "isource.sym", "res.sym", "capa.sym", "vccs.sym", "vcvs.sym", "bsource.sym")))

    def inst(self, sym: str, conns: dict[str, str], x=None, y=None, **props) -> None:
        f = self.resolver.load(sym, LIBDIR)
        if f is None:
            raise KeyError(f"no symbol {sym}")
        pins = {p.name: p for p in sym_pins(f)}
        unknown = set(conns) - set(pins)
        if unknown:
            raise KeyError(f"{sym} has no pin(s) {sorted(unknown)} (has {sorted(pins)})")
        x, y = self._slot(x, y)
        name = props["name"]
        self.comps.append(XComp(sym, x, y, 0, 0, props))
        for pn, p in pins.items():
            net = conns.get(pn, f"nc_{name}_{pn}".replace("[", "_").replace("]", "_"))
            self.n += 1
            rot, flip = ((1, 0) if p.y > 0 else (3, 0)) if abs(p.y) > abs(p.x) else ((0, 0) if p.x <= 0 else (0, 1))
            self.labs.append(XComp("devices/lab_pin.sym", x + p.x, y + p.y, rot, flip, {"name": f"l{self.n}", "lab": net}))
            self.nets[net] = self.nets.get(net, 0) + 1

    def code(self, name: str, text: str, x: int = 0, y: int = -1200) -> None:
        self.comps.append(XComp("devices/code_shown.sym", x, y, 0, 0,
                                {"name": name, "only_toplevel": "false", "value": text}))

    def note(self, text: str) -> None:
        self.texts.append(XText(text, -600, -400 - 40 * len(self.texts), 0, 0, 0.4, 0.4, {}))

    def write(self, cell: str, allow_single: tuple[str, ...] = ()) -> Path:
        dangling = [n for n, k in self.nets.items()
                    if k == 1 and not n.startswith("nc_") and n not in {p for p, _ in self.ports} and n != "0"
                    and n not in allow_single]
        if dangling:
            raise ValueError(f"{cell}: nets with one connection: {dangling}")
        f = XFile(version="xschem version=3.4.5 file_version=1.2\n")
        f.comps = self.comps + self.labs
        f.texts = self.texts
        d = LIBDIR / cell
        d.mkdir(parents=True, exist_ok=True)
        p = d / f"{cell}.sch"
        text = xschem.dump(f)
        if not p.is_file() or p.read_text() != text:
            p.write_text(text)
            print(f"wrote {p}")
        return p

    def symbol(self, cell: str, sides: dict[str, str]) -> Path:
        f = xschem.make_symbol(self.ports, sides)
        p = LIBDIR / cell / f"{cell}.sym"
        text = xschem.dump(f)
        if not p.is_file() or p.read_text() != text:
            p.write_text(text)
            print(f"wrote {p}")
        return p


_SYMPATHS = None


def symbol_paths():
    global _SYMPATHS
    if _SYMPATHS is None:
        from undine.pdks.pdk import default_pdk_roots, discover
        from undine.store.project import ProjectStore
        proj = ProjectStore(PROJECT.parent, discover(default_pdk_roots())).get(PROJECT.name)
        _SYMPATHS = proj.symbol_paths()
    return _SYMPATHS


def V(s: Sch, name: str, p: str, n: str, value: str, x=None, y=None):
    s.inst("devices/vsource.sym", {"p": p, "m": n}, x, y, name=name, value=value, savecurrent="false")


def I(s: Sch, name: str, p: str, n: str, value: str, x=None, y=None):
    s.inst("devices/isource.sym", {"p": p, "m": n}, x, y, name=name, value=value)


def R(s: Sch, name: str, p: str, n: str, value: str, x=None, y=None):
    s.inst("devices/res.sym", {"P": p, "M": n}, x, y, name=name, value=value, m="1")


def C(s: Sch, name: str, p: str, n: str, value: str, x=None, y=None):
    s.inst("devices/capa.sym", {"p": p, "m": n}, x, y, name=name, value=value, m="1")


def sym(lib: str, cell: str) -> str:
    return f"{lib}/{cell}/{cell}.sym"


# ------------------------------------------------------------------------------------------------ pll_lf

def gen_pll_lf(name: str = "pll_lf", rs: float = 1.0, cs: float = 1.0, note: str = "") -> None:
    """The loop filter; rs / cs scale every R / C (a process-spread stand-in, pll_lf_spread_*: the resistor lengths
    and the capacitor sides are scaled so that the model's R and C move by rs / cs; the layout and LVS keep pll_lf)."""
    s = Sch()
    for n, k in (("VCP", "iopin"), ("VCTRL", "opin"), ("VZ", "iopin"), ("VSS", "iopin")):
        s.port(n, k)
    L = LF
    rl = lambda l: ((246 + 1417 * l) * rs - 246) / 1417
    cw = lambda w: w * math.sqrt(cs)
    s.inst(f"sky130_fd_pr/{L['r_model']}.sym", {"P": "VCP", "M": "VZ", "B": "VSS"},
           name="R1", L=f"{rl(L['r1_l']):.4g}", model=L["r_model"], spiceprefix="X", mult="1")
    for k in range(L["c1_mos_n"]):
        s.inst("sky130_fd_pr/nfet_01v8.sym", {"D": "VSS", "G": "VZ", "S": "VSS", "B": "VSS"},
               **mos("nfet_01v8", f"MC1{k}", round(L["c1_mos_w"] * cs, 4), L["c1_mos_l"], L["c1_mos_nf"]))
        # one row = one PCell of 33 fingers; written as W 20 x mult 33 (nf 1): the model bins by the total W, and
        # W 660 nf 33 has no bin (both LVS tools merge the parallel fingers either way)
    for k in range(L["c1_mim_n"]):
        s.inst("sky130_fd_pr/cap_mim_m3_1.sym", {"c0": "VZ", "c1": "VSS"},
               name=f"C1M{k}", model="cap_mim_m3_1", W=f"{cw(L['c1_mim_w']):.4g}", L=f"{cw(L['c1_mim_l']):.4g}",
               MF="1", spiceprefix="X")
    s.inst("sky130_fd_pr/cap_mim_m3_1.sym", {"c0": "VCP", "c1": "VSS"},
           name="C2", model="cap_mim_m3_1", W=f"{cw(L['c2_mim_w']):.4g}", L=f"{cw(L['c2_mim_l']):.4g}", MF="1",
           spiceprefix="X")
    s.inst(f"sky130_fd_pr/{L['r_model']}.sym", {"P": "VCP", "M": "VCTRL", "B": "VSS"},
           name="R3", L=f"{rl(L['r3_l']):.4g}", model=L["r_model"], spiceprefix="X", mult="1")
    s.inst("sky130_fd_pr/cap_mim_m3_1.sym", {"c0": "VCTRL", "c1": "VSS"},
           name="C3", model="cap_mim_m3_1", W=f"{cw(L['c3_mim_w']):.4g}", L=f"{cw(L['c3_mim_l']):.4g}", MF="1",
           spiceprefix="X")
    if note:
        s.note(note)
    s.write(name)
    if name == "pll_lf":
        s.symbol("pll_lf", {"VCP": "W", "VCTRL": "E", "VZ": "S", "VSS": "S"})



def gen_pll_decap() -> None:
    s = Sch()
    s.port("VDD", "iopin")
    s.port("VSS", "iopin")
    s.inst("sky130_fd_pr/nfet_01v8.sym", {"D": "VSS", "G": "VDD", "S": "VSS", "B": "VSS"},
           **mos("nfet_01v8", "MC", DECAP["w"], DECAP["l"], DECAP["m"]))
    s.write("pll_decap")
    s.symbol("pll_decap", {"VDD": "N", "VSS": "S"})


# ------------------------------------------------------------------------------------------------ the glue's ports

GLUE_PORTS = ([("clk", "ipin"), ("rst_n", "ipin"), ("ena", "ipin")]
              + [(f"ui_in[{i}]", "ipin") for i in range(4, -1, -1)]
              + [(f"uo_out[{i}]", "opin") for i in range(7, -1, -1)]
              + [("vco", "ipin"), ("fb", "ipin"), ("fb_tick", "ipin"),
                 ("ref_pfd", "opin"), ("fb_pfd", "opin"), ("dclk", "opin"), ("drst_n", "opin"), ("den", "opin")]
              + [(f"div[{i}]", "opin") for i in range(2, -1, -1)]
              + [("tap_en", "opin"), ("tap_en_n", "opin"), ("VPWR", "iopin"), ("VGND", "iopin")])
GLUE_SIDES = {**{n: "N" for n, _ in GLUE_PORTS[:16]}, "vco": "E", "fb": "W", "fb_tick": "W", "ref_pfd": "E",
              "fb_pfd": "E", "dclk": "S", "drst_n": "S", "den": "S", **{f"div[{i}]": "S" for i in range(3)},
              "tap_en": "E", "tap_en_n": "E", "VPWR": "W", "VGND": "W"}


def gen_glue_symbol() -> None:
    """The glue's symbol, from the RTL's port list (bits MSB first), before it is hardened: gen_gatesch writes the
    gate-level schematic with the same ports in the same order."""
    f = xschem.make_symbol(GLUE_PORTS, GLUE_SIDES)
    d = LIBDIR / "tt_pll_glue"
    d.mkdir(parents=True, exist_ok=True)
    p = d / "tt_pll_glue.sym"
    text = xschem.dump(f)
    if not p.is_file() or p.read_text() != text:
        p.write_text(text)
        print(f"wrote {p}")


# ------------------------------------------------------------------------------------------------ stand-ins (XSPICE)

XMODELS = """.model adcb adc_bridge(in_low=0.7 in_high=1.1)
.model dacb dac_bridge(out_low=0 out_high=1.8 t_rise=100p t_fall=100p)
.model dinv d_inverter(rise_delay=20p fall_delay=20p)
.model dand d_and(rise_delay=30p fall_delay=30p)
.model dbuf d_buffer(rise_delay=20p fall_delay=20p)
.model dpu d_pullup
.model dpd d_pulldown
.model dff d_dff(clk_delay=150p set_delay=150p reset_delay=150p rise_delay=10p fall_delay=10p)
.model dtff d_tff(clk_delay=150p set_delay=150p reset_delay=150p rise_delay=10p fall_delay=10p)
.model dlat d_dlatch(data_delay=100p enable_delay=100p set_delay=100p reset_delay=100p rise_delay=10p fall_delay=10p)"""


def alias(s: Sch, port: str, net: str, i: int) -> None:
    """A 0 V source joining a port (bus-bit names carry [ ], which XSPICE reads as vector brackets) to a plain net."""
    V(s, f"Va{i}", port, net, "0", x=-1200, y=40 * i)


def gen_glue_beh(name: str = "pll_glue_beh", paired: bool = True) -> None:
    """Event-driven model of tt_pll_glue with its pins in its order. Modelled: /8 prescaler (ripple, same frequency
    as the synchronous one), /64 monitor, loop_en synchroniser (2 flops on clk), REF gate (latch + AND, as dlclkp),
    fb_en on the falling clk edge and the FB gate (latch + AND), the PFD flush (a 7-flop chain on clk cleared while
    run = 1: one pulse to both PFD inputs through one OR each, six REF cycles after the loop opened or reset was
    released), the divider enable synchronised into the dclk domain, dclk-domain reset release, the div clamp (2..4),
    tap_en / tap_en_n, and the load of the macro's vco input (Cvco, 10 fF: a clkbuf input and the pin's wire). Not
    modelled: the lock detector (uo_out[3] = 0): it is checked in the RTL testbench. paired=False is the variant
    without the paired-edge stop and without the flush (FB gate always open), to show the residual CP error."""
    s = Sch()
    for n, k in GLUE_PORTS:
        s.port(n, k)
    plain = {"ui_in[0]": "u0", "ui_in[1]": "u1", "ui_in[2]": "u2", "ui_in[3]": "u3", "ui_in[4]": "u4",
             **{f"uo_out[{i}]": f"o{i}" for i in range(8)}, **{f"div[{i}]": f"dv{i}" for i in range(3)}}
    for i, (p, n) in enumerate(plain.items()):
        alias(s, p, n, i)
    C(s, "Cvco", "vco", "VGND", "10f", x=-1600, y=900)
    if paired:
        fb_gate = """afbl fben_d nfb_d NULL nrst_d fbl_d nfbl_d dlat
afba [fb_d fbl_d] fbg_d dand
* PFD flush: f0..f6 count REF cycles with run = 0 (cleared while run = 1 or in reset); flush = f5 & !f6
aflr [run_d nrst_d] flrst_d dor
af0 d_one clk_d NULL flrst_d f0 nf0 dff
af1 f0 clk_d NULL flrst_d f1 nf1 dff
af2 f1 clk_d NULL flrst_d f2 nf2 dff
af3 f2 clk_d NULL flrst_d f3 nf3 dff
af4 f3 clk_d NULL flrst_d f4 nf4 dff
af5 f4 clk_d NULL flrst_d f5 nf5 dff
af6 f5 clk_d NULL flrst_d f6 nf6 dff
afl [f5 nf6] flush_d dand
aorr [refg_d flush_d] refp_d dor
aorf [fbg_d flush_d] fbp_d dor"""
    else:
        fb_gate = "afba [fb_d d_one] fbp_d dand\naorr [refg_d d_zero] refp_d dor"
    def cl(bit):
        def f(b):
            d = b[0] | (b[1] << 1) | (b[2] << 2)
            d = 2 if d < 2 else 4 if d > 4 else d
            return (d >> bit) & 1
        return lut(f, 3)
    s.code("beh", f"""* tt_pll_glue behavioural stand-in{'' if paired else ' (no paired-edge stop, no flush: FB gate always open)'}
aadc [clk rst_n ena u0 u1 u2 u3 u4 vco fb fb_tick] [clk_d rstn_d ena_d u0_d u1_d u2_d u3_d u4_d vco_d fb_d tick_d] adcb
apu d_one dpu
apd d_zero dpd
ainr rstn_d nrst_d dinv
* VCO domain: /8 prescaler (dclk) and /64 monitor
ap0 d_one vco_d NULL nrst_d p0 np0 dtff
ap1 d_one np0 NULL nrst_d p1 np1 dtff
ap2 d_one np1 NULL nrst_d p2 np2 dtff
am0 d_one np2 NULL nrst_d m0 nm0 dtff
am1 d_one nm0 NULL nrst_d m1 nm1 dtff
am2 d_one nm1 NULL nrst_d m2 nm2 dtff
* reference domain: loop_en & ena, 2-flop synchroniser -> run
aand0 [u0_d ena_d] req_d dand
as1 req_d clk_d NULL nrst_d s1 ns1 dff
as2 s1 clk_d NULL nrst_d run_d nrun_d dff
* REF gate (dlclkp: latch transparent while clk is low)
ainc clk_d nclk_d dinv
arl run_d nclk_d NULL nrst_d rl_d nrl_d dlat
ara [clk_d rl_d] refg_d dand
* fb_en: run on the falling clk edge; FB gate (latch transparent while fb is low)
afe run_d nclk_d NULL nrst_d fben_d nfben_d dff
ainf fb_d nfb_d dinv
{fb_gate}
* dclk domain: reset release and divider enable (2-flop synchronisers)
ar1 d_one p2 NULL nrst_d r1 nr1 dff
ar2 r1 p2 NULL nrst_d drstn_d ndrstn_d dff
ae1 run_d p2 NULL nrst_d e1 ne1 dff
ae2 e1 p2 NULL nrst_d den_d nden_d dff
* div = ui_in[4:2] clamped to 2..4; tap_en_n
acl0 [u2_d u3_d u4_d] c0_d lutc0
acl1 [u2_d u3_d u4_d] c1_d lutc1
acl2 [u2_d u3_d u4_d] c2_d lutc2
aint u1_d nu1_d dinv
adac [refp_d fbp_d p2 drstn_d den_d u1_d nu1_d c2_d c1_d c0_d fbp_d p2 m2 d_zero refp_d run_d d_zero d_zero] [ref_pfd fb_pfd dclk drst_n den tap_en tap_en_n dv2 dv1 dv0 o0 o1 o2 o3 o4 o5 o6 o7] dacb
.model lutc0 d_lut(table_values="{cl(0)}")
.model lutc1 d_lut(table_values="{cl(1)}")
.model lutc2 d_lut(table_values="{cl(2)}")
.model dor d_or(rise_delay=30p fall_delay=30p)
{XMODELS}""")
    s.write(name, allow_single=tuple(plain.values()))


CLKDIV_PORTS = ([("clk", "ipin"), ("rst_n", "ipin"), ("en", "ipin")] + [(f"div[{i}]", "ipin") for i in range(15, -1, -1)]
                + [("clk_out", "opin"), ("tick", "opin"), ("VPWR", "iopin"), ("VGND", "iopin")])


def lut(fn, n: int) -> str:
    """d_lut table: index bit k = input k (the first input is the LSB)."""
    return "".join("1" if fn([(i >> k) & 1 for k in range(n)]) else "0" for i in range(2 ** n))


def gen_clkdiv_beh() -> None:
    """Event-driven model of dig_clk_div for div < 8 (div[15:3] must be 0, as the tile ties them): the same counter,
    clk_out and tick as its RTL (div < 2 is 2; even div 50 % duty; tick one clk cycle at the clk_out rise; en = 0
    clears the counter and holds clk_out low). div is read every cycle (the RTL latches it once per period: the
    same for a static div)."""
    s = Sch()
    for n, k in CLKDIV_PORTS:
        s.port(n, k)
    plain = {"div[0]": "dv0", "div[1]": "dv1", "div[2]": "dv2"}
    for i, (p, n) in enumerate(plain.items()):
        alias(s, p, n, i)
    for i in range(3, 16):
        R(s, f"Rdv{i}", f"div[{i}]", "VGND", "1G", x=-1600, y=40 * i)

    def dv(b):
        d = b[4] | (b[5] << 1) | (b[6] << 2)
        return 2 if d < 2 else d

    def cnt_next(b):            # inputs: en c0 c1 c2 d0 d1 d2 -> next cnt (as an int)
        en, c = b[0], b[1] | (b[2] << 1) | (b[3] << 2)
        if not en:
            return 0
        if c == 0:
            return 1
        return 0 if c >= dv(b) - 1 else c + 1

    def clk_next(b):            # inputs: en c0 c1 c2 d0 d1 d2 q
        en, c, q = b[0], b[1] | (b[2] << 1) | (b[3] << 2), b[7]
        if not en:
            return 0
        if c == 0:
            return 1
        return 0 if c == (dv(b) >> 1) else q

    t0 = lut(lambda b: cnt_next(b) & 1, 7)
    t1 = lut(lambda b: (cnt_next(b) >> 1) & 1, 7)
    t2 = lut(lambda b: (cnt_next(b) >> 2) & 1, 7)
    tq = lut(lambda b: clk_next(b), 8)
    tt = lut(lambda b: b[0] and (b[1] | b[2] | b[3]) == 0, 4)
    s.code("beh", f"""* dig_clk_div behavioural stand-in (div < 8)
aadc [clk rst_n en dv0 dv1 dv2] [clk_d rstn_d en_d d0 d1 d2] adcb
ainr rstn_d nrst_d dinv
al0 [en_d c0 c1 c2 d0 d1 d2] n0 lut0
al1 [en_d c0 c1 c2 d0 d1 d2] n1 lut1
al2 [en_d c0 c1 c2 d0 d1 d2] n2 lut2
alq [en_d c0 c1 c2 d0 d1 d2 q] nq lutq
alt [en_d c0 c1 c2] nt lutt
af0 n0 clk_d NULL nrst_d c0 nc0 dff
af1 n1 clk_d NULL nrst_d c1 nc1 dff
af2 n2 clk_d NULL nrst_d c2 nc2 dff
afq nq clk_d NULL nrst_d q nq_b dff
aft nt clk_d NULL nrst_d t nt_b dff
adac [q t] [clk_out tick] dacb
.model lut0 d_lut(table_values="{t0}")
.model lut1 d_lut(table_values="{t1}")
.model lut2 d_lut(table_values="{t2}")
.model lutq d_lut(table_values="{tq}")
.model lutt d_lut(table_values="{tt}")
{XMODELS}""")
    s.write("pll_clkdiv_beh", allow_single=tuple(plain.values()))


def gen_bmr_scaled(name: str, rl: float, note: str) -> None:
    """A copy of ana_ibias_bmr's schematic with the core resistor R1 at another length: the current scales as
    1 / R^2 (beta multiplier), a stand-in for the +-20 % spread of the high_po sheet resistance and of the bmr
    current that Undine's MOSFET-only corners do not vary."""
    src = PROJECT / ".undine" / "deps" / ANA / "ana_ibias_bmr" / "ana_ibias_bmr.sch"
    f = xschem.parse(src.read_text())
    hit = 0
    for c in f.comps:
        if c.props.get("name") == "R1":
            c.props["L"] = f"{rl:g}"
            hit += 1
    assert hit == 1, "R1 not found in ana_ibias_bmr"
    f.texts = list(f.texts) + [XText(note, -160, -300, 0, 0, 0.4, 0.4, {})]
    d = LIBDIR / name
    d.mkdir(parents=True, exist_ok=True)
    p = d / f"{name}.sch"
    text = xschem.dump(f)
    if not p.is_file() or p.read_text() != text:
        p.write_text(text)
        print(f"wrote {p}")


# ------------------------------------------------------------------------------------------------ the tile

TT_PORTS = ([("clk", "ipin"), ("rst_n", "ipin"), ("ena", "ipin")] + [(f"ui_in[{i}]", "ipin") for i in range(5)]
            + [(f"uo_out[{i}]", "opin") for i in range(8)] + [(f"uio_out[{i}]", "opin") for i in range(8)]
            + [(f"uio_oe[{i}]", "opin") for i in range(8)] + [("ua[0]", "iopin"), ("VDPWR", "iopin"), ("VGND", "iopin")])


ANA_PORTS = [("REF", "ipin"), ("FB", "ipin"), ("TAP_EN", "ipin"), ("TAP_EN_N", "ipin"), ("VCO", "opin"),
             ("UA", "iopin"), ("VDD", "iopin"), ("VSS", "iopin")]


def gen_pll_cp() -> None:
    """pll_cp's schematic and symbol: sky130_ana_ip/ana_cp's, copied as they are (the same devices and nets; ana_cp's
    ana_ota_5t replica buffer stays a call of the package cell). pll_cp's layout is ana_cp's flattened with its one
    psdm box split (blocks.py, TT precheck MR_licon.SP.6), so the copy lets pll_cp be LVS'd on its own
    and lets pll_ana's schematic name the cell its layout places."""
    src = PROJECT / ".undine" / "deps" / ANA / "ana_cp"
    d = LIBDIR / "pll_cp"
    d.mkdir(parents=True, exist_ok=True)
    for ext in (".sch", ".sym"):
        text = (src / f"ana_cp{ext}").read_text()
        p = d / f"pll_cp{ext}"
        if not p.is_file() or p.read_text() != text:
            p.write_text(text)
            print(f"wrote {p}")


def gen_ana() -> None:
    """pll_ana: the analog core of the tile, one layout block (and the cell a post-layout run extracts): bias, PFD,
    charge pump, loop filter, VCO, decap and the T-switch of the VCTRL tap (three ana_tgate: xtap1 mid - VZ, xtap2
    UA - mid, xtap3 VSS - mid with the inverted enable, so that the middle node sits at VSS while the tap is off and
    the off series device next to the pad never sees the pad's voltage across it; phase-1 review finding 2)."""
    s = Sch()
    for n, k in ANA_PORTS:
        s.port(n, k)
    P, G = "VDD", "VSS"
    s.inst(sym(ANA, "ana_ibias_bmr"), {"VDD": P, "VSS": G, "IOUT_P0": "ibias"}, 0, 0, name="xbmr")
    s.inst(sym(ANA, "ana_pfd"), {"VDD": P, "VSS": G, "REF": "REF", "FB": "FB", "UP": "up", "DN": "dn"},
           400, 0, name="xpfd")
    s.inst(sym(LIB, "pll_cp"), {"VDD": P, "VSS": G, "UP": "up", "DN": "dn", "IBIAS": "ibias", "OUT": "vcp"},
           800, 0, name="xcp")
    s.inst(sym(LIB, "pll_lf"), {"VCP": "vcp", "VCTRL": "vctrl", "VZ": "vz", "VSS": G}, 1200, 0, name="xlf")
    s.inst(sym(ANA, "ana_vco_cs"), {"VDD": P, "VSS": G, "VCTRL": "vctrl", "OUT": "VCO"}, 1600, 0, name="xvco")
    # A / B as the layout has them (A and the enable on the west side of each ana_tgate, B on the east; the pass
    # devices are symmetric): xtap1 mid - vz (vz east, toward pll_lf), xtap2 UA - mid (UA west, toward ua[0]),
    # xtap3 VSS - mid
    s.inst(sym(ANA, "ana_tgate"), {"VDD": P, "VSS": G, "A": "mid", "EN": "TAP_EN", "B": "vz"}, 2000, 0,
           name="xtap1")
    s.inst(sym(ANA, "ana_tgate"), {"VDD": P, "VSS": G, "A": "UA", "EN": "TAP_EN", "B": "mid"}, 2000, 400,
           name="xtap2")
    s.inst(sym(ANA, "ana_tgate"), {"VDD": P, "VSS": G, "A": G, "EN": "TAP_EN_N", "B": "mid"}, 2000, 800,
           name="xtap3")
    s.inst(sym(LIB, "pll_decap"), {"VDD": P, "VSS": G}, 2400, 0, name="xdcap")
    s.note("pll_ana: bmr -> cp <- pfd; cp -> pll_lf (vcp; vctrl -> vco, vz -> T-switch -> UA); decap")
    s.write("pll_ana")
    s.symbol("pll_ana", {"REF": "W", "FB": "W", "TAP_EN": "W", "TAP_EN_N": "W", "VCO": "E", "UA": "E", "VDD": "N",
                         "VSS": "S"})


def gen_top() -> None:
    s = Sch()
    for n, k in TT_PORTS:
        s.port(n, k)
    P, G = "VDPWR", "VGND"
    s.inst(sym(LIB, "pll_ana"), {"REF": "ref_pfd", "FB": "fb_pfd", "TAP_EN": "tap_en", "TAP_EN_N": "tap_en_n",
                                 "VCO": "vco", "UA": "ua[0]", "VDD": P, "VSS": G}, 0, 0, name="xana")
    # the ua[0] antenna diode: the standard cell itself (Undine >= #49 simulates diode_2 at its real size)
    s.inst("sky130_stdcells/diode_2.sym", {"DIODE": "ua[0]"}, 400, 0, name="xdia", VGND=G, VNB=G, VPB=P, VPWR=P,
           prefix="sky130_fd_sc_hd__")
    glue = {n: n for n, _ in GLUE_PORTS}
    glue.update({"VPWR": P, "VGND": G})
    s.inst(sym(LIB, "tt_pll_glue"), glue, 0, 800, name="xglue")
    # dig_clk_div: div[2:0] from the glue, div[15:3] tied to VGND in the tile (static zeros: no cell needed for an
    # internal macro input; the TT rule on driven outputs concerns the tile's own outputs)
    cd = {"clk": "dclk", "rst_n": "drst_n", "en": "den", **{f"div[{i}]": f"div[{i}]" for i in range(3)},
          **{f"div[{i}]": G for i in range(3, 16)}, "clk_out": "fb", "tick": "fb_tick", "VPWR": P, "VGND": G}
    s.inst(sym(DIG, "dig_clk_div"), cd, 800, 800, name="xdiv")
    # TT rule: every unused output is driven; one conb_1 per tied pin (LO), its HI on a net of its own
    k = 0
    for bus in ("uio_out", "uio_oe"):
        for i in range(8):
            s.inst("sky130_stdcells/conb_1.sym", {"LO": f"{bus}[{i}]", "HI": f"nc_tie{k}_HI"}, 1200 + 200 * (k % 8),
                   800 + 300 * (k // 8), name=f"xtie{k}", VGND=G, VNB=G, VPB=P, VPWR=P, prefix="sky130_fd_sc_hd__")
            k += 1
    s.note(f"{TOP_MODULE}: integer-N PLL, N = 8 x div (div = ui_in[4:2] clamped to 2..4), VCO 110..250 MHz")
    s.write(TOP)
    sides = {n: ("N" if n in ("VDPWR",) else "S" if n == "VGND" else "W" if k == "ipin" else "E") for n, k in TT_PORTS}
    s.symbol(TOP, sides)


# ------------------------------------------------------------------------------------------------ testbenches

def tb_icp() -> None:
    """bmr -> cp: UP and DN current over VOUT (two cp instances, one sourcing, one sinking)."""
    s = Sch()
    V(s, "Vdd", "VDD", "0", "1.8")
    V(s, "Vout", "vo", "0", "0.9")
    s.inst(sym(ANA, "ana_ibias_bmr"), {"VDD": "VDD", "VSS": "0", "IOUT_P0": "ib0", "IOUT_P1": "ib1"}, name="xbmr")
    s.inst(sym(LIB, "pll_cp"), {"VDD": "VDD", "VSS": "0", "UP": "VDD", "DN": "0", "IBIAS": "ib0", "OUT": "o1"},
           name="xcpu")
    s.inst(sym(LIB, "pll_cp"), {"VDD": "VDD", "VSS": "0", "UP": "0", "DN": "VDD", "IBIAS": "ib1", "OUT": "o2"},
           name="xcpd")
    V(s, "Vo1", "vo", "o1", "0")
    V(s, "Vo2", "vo", "o2", "0")
    s.code("s1", """* UP: the cp sources into OUT, i(Vo1) < 0; DN: the cp sinks, i(Vo2) > 0
.dc Vout 0.2 1.6 0.01
.meas dc iup FIND i(Vo1) AT=0.9
.meas dc idn FIND i(Vo2) AT=0.9
.meas dc iup05 FIND i(Vo1) AT=0.5
.meas dc idn05 FIND i(Vo2) AT=0.5
.meas dc iup13 FIND i(Vo1) AT=1.3
.meas dc idn13 FIND i(Vo2) AT=1.3
* UP headroom (the high end of VCTRL): the UP current at 1.2 / 1.3 / 1.4 V relative to 0.9 V
.meas dc iup12 FIND i(Vo1) AT=1.2
.meas dc iup14 FIND i(Vo1) AT=1.4
.meas dc rup12 param='iup12/iup'
.meas dc rup13 param='iup13/iup'
.meas dc rup14 param='iup14/iup'
.meas dc icp param='(idn-iup)/2'
.meas dc imis param='(idn+iup)/icp'""")
    s.write("tb_pll_icp")


def tb_vco() -> None:
    """VCO tuning: frequency at VCTRL 0 .. 1.8 V (steps of 1 us, 20 periods counted from 400 ns after each step).
    The low end matters for start-up: the loop starts at VCTRL = 0 and the VCO must then run below the target.
    Phase 1 used 400 ns steps with the window from 200 ns: 20 periods at 0.7 V (82 MHz, 245 ns) then ran 44 ns into
    the 0.9 V step, so f07 read 89.1 MHz instead of 81.8 MHz and Kvco (0.7 -> 1.1 V) 310 instead of 327.5 MHz/V (the
    tile's open-loop Kvco, 322 MHz/V, was right). Every window now ends inside its own step (20 periods at the
    lowest frequency, ~50 MHz, take 400 ns)."""
    s = Sch()
    pts = [0.0, 0.2, 0.4, 0.5, 0.6, 0.7, 0.9, 1.1, 1.3, 1.5, 1.8]
    V(s, "Vdd", "VDD", "0", "PWL(0 0 10n 0 60n 1.8)")
    pwl = []
    for k, v in enumerate(pts):
        pwl += [f"{1000 * k + (1 if k else 0)}n {v:g}", f"{1000 * (k + 1)}n {v:g}"]
    V(s, "Vc", "vc", "0", "PWL(" + " ".join(pwl) + ")")
    s.inst(sym(ANA, "ana_vco_cs"), {"VDD": "VDD", "VSS": "0", "VCTRL": "vc", "OUT": "out"}, name="xvco")
    C(s, "CL", "out", "0", "10f")
    m = ["* frequency in each window: 20 periods from 400 ns after the step (the window ends inside the step)"]
    for k, v in enumerate(pts):
        tag = f"{round(v * 10):02d}"
        m.append(f".meas tran ta{tag} WHEN v(out)=0.9 TD={1000 * k + 400}n RISE=1")
        m.append(f".meas tran tb{tag} WHEN v(out)=0.9 TD={1000 * k + 400}n RISE=21")
        m.append(f".meas tran f{tag} param='20/(tb{tag}-ta{tag})'")
    m.append(".meas tran kvco param='(f11-f07)/0.4'")
    m.append(".meas tran kvco_lo param='(f09-f07)/0.2'")
    m.append(".meas tran kvco_hi param='(f11-f09)/0.2'")
    m.append(".meas tran fmin_low param='min(min(f00,f02),min(f04,f05))'")
    m.append(f".tran 20p {1000 * len(pts)}n")
    s.code("s1", "\n".join(m))
    s.write("tb_pll_vco")


def tb_lf_cv() -> None:
    """pll_lf small-signal: total capacitance seen at VCP at 10 kHz (C1 + C2 + C3) at three bias points (one filter
    instance each, biased through 1 GOhm): VB = 0 (start-up), 0.3 V and 0.9 V (the locked point). C1's varactor makes
    the total depend on the bias; the low end sets the loop's damping during the first part of the acquisition."""
    s = Sch()
    for k, vb in enumerate((0.0, 0.3, 0.9)):
        tag = f"{round(vb * 10):02d}"
        V(s, f"Vb{tag}", f"vb{tag}", "0", f"{vb:g}")
        R(s, f"Rb{tag}", f"vb{tag}", f"vcp{tag}", "1G")
        I(s, f"Iac{tag}", "0", f"vcp{tag}", "dc 0 ac 1")
        s.inst(sym(LIB, "pll_lf"), {"VCP": f"vcp{tag}", "VCTRL": f"vctrl{tag}", "VZ": f"vz{tag}", "VSS": "0"},
               name=f"xlf{tag}")
    m = ["* Z(VCP) = 1 / (j w Ctot) far below the loop-filter zero (fz ~ 245 kHz)", ".ac dec 10 1k 100meg"]
    for tag in ("00", "03", "09"):
        m += [f".meas ac zim{tag} FIND vi(vcp{tag}) AT=10k",
              f".meas ac ctot{tag} param='-1/(2*3.14159265*10k*zim{tag})'"]
    m += [".meas ac zre1m FIND vr(vcp09) AT=1meg", ".meas ac c_ratio param='ctot00/ctot09'"]
    s.code("s1", "\n".join(m))
    s.write("tb_pll_lf_cv", allow_single=("vctrl00", "vz00", "vctrl03", "vz03", "vctrl09", "vz09"))


# K = Icp x Kvco (A/V x Hz/V... A Hz / V) of the analysis (an/loop.py): min = bmr -20 % at ss -40 C, nom = tt 27 C,
# max = bmr +20 % at ff 125 C. tb_pll_loop_ac keeps Icp = 16.6 uA and varies Gv = 2 pi (K / Icp) / N.
LOOP_TREF = 1 / FREF


def loop_gv(k: float) -> str:
    return f"{2 * math.pi * k / LOOP_ICP / LOOP_N:.5g}"


def tb_loop_ac() -> None:
    """Linear open-loop gain G(s) = Icp/(2 pi) x Z(s) x 2 pi Kvco / (N s) with the real pll_lf biased at VB: the
    charge pump is the AC current Iin = Icp / (2 pi) into VCP, the VCO and divider an integrator (Gv = 2 pi Kvco / N
    into Ci = 1 F) on VCTRL - VB. run_simulation's output = theta gives the unity-gain frequency and phase margin of
    the continuous-time loop; output = ap the same loop with the PFD / CP sampling lag e^(-s T/2) as a first-order
    all-pass (1 - s T/4) / (1 + s T/4) (T = 1 / fref): the margin the sampled loop really has."""
    s = Sch()
    V(s, "Vb", "vb", "0", "0.9")
    R(s, "Rb", "vb", "vcp", "1G")
    I(s, "Iin", "0", "vcp", f"dc 0 ac {LOOP_ICP / (2 * math.pi):.6g}")
    s.inst(sym(LIB, "pll_lf"), {"VCP": "vcp", "VCTRL": "vctrl", "VZ": "vz", "VSS": "0"}, name="xlf")
    s.inst("devices/vccs.sym", {"p": "0", "m": "theta", "cp": "vctrl", "cm": "vb"}, name="Gv",
           value=loop_gv(LOOP_K["nom"]))
    C(s, "Ci", "theta", "0", "1")
    R(s, "Ri", "theta", "0", "1e9")      # DC path for theta (pole at 0.16 nHz); 1e15 made the DC point ill-conditioned
    # all-pass: lp = theta / (1 + s tau) (buffered RC), ap = 2 lp - theta
    tau = LOOP_TREF / 4
    s.inst("devices/vcvs.sym", {"p": "lpin", "m": "0", "cp": "theta", "cm": "0"}, name="Eb", value="1")
    R(s, "Rlp", "lpin", "lp", f"{tau / 1e-12:.6g}")
    C(s, "Clp", "lp", "0", "1p")
    s.inst("devices/vcvs.sym", {"p": "ap", "m": "apm", "cp": "lp", "cm": "0"}, name="Ea", value="2")
    s.inst("devices/vcvs.sym", {"p": "apm", "m": "0", "cp": "theta", "cm": "0"}, name="Em", value="-1")
    s.code("s1", f"""* open-loop gain theta / theta_err; Iin.value = Icp/(2 pi) (Icp = {LOOP_ICP * 1e6:g} uA), Gv.value =
* 2 pi Kvco / N (N = {LOOP_N}; Gv {loop_gv(LOOP_K['min'])} / {loop_gv(LOOP_K['nom'])} / {loop_gv(LOOP_K['max'])} for
* K = Icp Kvco = {LOOP_K['min']:g} / {LOOP_K['nom']:g} / {LOOP_K['max']:g}); ap: with the sampling lag (tau = {tau * 1e9:.4g} ns)
.ac dec 40 1k 1g
.meas ac fc WHEN vdb(theta)=0 FALL=1
.meas ac phc FIND vp(theta) WHEN vdb(theta)=0 FALL=1
.meas ac pm param='180+phc*180/3.14159265'
.meas ac phc_ap FIND vp(ap) WHEN vdb(ap)=0 FALL=1
.meas ac pm_ap param='180+phc_ap*180/3.14159265'""")
    R(s, "Rap", "ap", "0", "1e12")
    s.write("tb_pll_loop_ac", allow_single=("vz",))


LOCK_MEAS = """* reference {fref:.6g} Hz -> {fvco:.6g} Hz at N = {n}; locked window {t1}..{t2} us
.tran 50p {tstop}u
.meas tran ta WHEN v(x1.vco)=0.9 TD={t1}u RISE=1
.meas tran tb WHEN v(x1.vco)=0.9 TD={t1}u RISE={ncyc1}
.meas tran fout param='{ncyc}/(tb-ta)'
.meas tran ferr param='fout/{fvco:.6g}-1'
* frequency-based lock (phase-2 review): the frequency error over {tl0}..{tl} us, i.e. how close to the target the VCO is
* at {tl} us after power-up (the VCTRL settle() of the lock-time specs allows ~1 % of frequency: 5 mV x Kvco)
.meas tran tla WHEN v(x1.vco)=0.9 TD={tl0}u RISE=1
.meas tran tlb WHEN v(x1.vco)=0.9 TD={tl0}u RISE={nl1}
.meas tran ferr_tl param='{nl}/(tlb-tla)/{fvco:.6g}-1'
.meas tran aferr_tl param='abs(ferr_tl)'
.meas tran vcmax MAX v(x1.xana.vctrl) FROM={t1}u TO={t2}u
.meas tran vcmin MIN v(x1.xana.vctrl) FROM={t1}u TO={t2}u
.meas tran vcavg AVG v(x1.xana.vctrl) FROM={t1}u TO={t2}u
.meas tran vcpp param='vcmax-vcmin'
.meas tran vpmax MAX v(x1.xana.vcp) FROM={t1}u TO={t2}u
.meas tran vpmin MIN v(x1.xana.vcp) FROM={t1}u TO={t2}u
.meas tran vppp param='vpmax-vpmin'
* static phase offset from the PFD outputs: the average of UP - DN over the locked window is (t_up - t_dn) / T * VDD,
* so tpe = avg(UP - DN) / 1.8 * T (positive: REF leads, FB lags). Independent of edge counting; the reset pulses cancel.
.meas tran upavg AVG v(x1.xana.up) FROM={t1}u TO={t2}u
.meas tran dnavg AVG v(x1.xana.dn) FROM={t1}u TO={t2}u
.meas tran tpe param='(upavg-dnavg)/1.8*{per:.6g}'
.meas tran tpe_ps param='abs(tpe)*1e12'
* convergence: rshunt = 1e12 (1.8 pA per node, far below the tgate leakage under test) was added for the cap_var_hvt
* varactors of the first phase-2 filter (they stalled the step); the nMOS C1 does not need it, it stays as a harmless
* guard; trapezoidal keeps the ripple undamped
.option rshunt=1e12
* lock time: the spec's settle(v(x1.xana.vctrl), tol={tol}m, from={tstart}u, target=vcavg) (Undine reads the raw file)
.meas tran vc_start FIND v(x1.xana.vctrl) AT={tstart}u
.meas tran idd AVG i(Vdd) FROM={t1}u TO={t2}u"""


def tb_lock(name: str = "tb_tt_pll_lock", tstop: float = 20.0, div: int = 2, fref: float = FREF, tl: float = 10.0) -> None:
    """Closed-loop lock from VCTRL = 0: the tile (TOP) with its glue and divider as stand-ins (the
    testbench's intent substitutes them), the analog chain at transistor level. The supply ramps from 0, so every
    node and VCTRL start at 0; reset releases at 0.3 us with the loop enabled (ui_in[0] = 1), tap off."""
    s = Sch()
    n = 8 * div
    per = 1 / fref
    V(s, "Vdd", "VDPWR", "0", "PWL(0 0 10n 0 110n 1.8)")
    V(s, "Vref", "clk", "0", f"PULSE(0 1.8 205n 200p 200p {per / 2 * 1e9 - 0.2:.4f}n {per * 1e9:.4f}n)")
    V(s, "Vrst", "rst_n", "0", "PWL(0 0 300n 0 301n 1.8)")
    V(s, "Vena", "ena", "0", "1.8")
    V(s, "Vlen", "ui0", "0", "1.8")
    V(s, "Vtap", "ui1", "0", "0")
    for b in range(3):
        V(s, f"Vdiv{b}", f"ui{b + 2}", "0", "1.8" if (div >> b) & 1 else "0")
    # the TT analog pin: ~500 Ohm series and a few pF, driven by Vua (the off tgate leaks into the filter)
    R(s, "Rpin", "ua0", "uapad", "500")
    C(s, "Cpin", "uapad", "0", "2p")
    V(s, "Vua", "uapad_src", "0", "0")
    R(s, "Rsrc", "uapad_src", "uapad", "50")
    pins = {"clk": "clk", "rst_n": "rst_n", "ena": "ena", **{f"ui_in[{i}]": f"ui{i}" for i in range(5)},
            **{f"uo_out[{i}]": f"uo{i}" for i in range(8)}, "ua[0]": "ua0", "VDPWR": "VDPWR", "VGND": "0"}
    s.inst(sym(LIB, TOP), pins, name="x1")
    for i in range(8):
        C(s, f"Cuo{i}", f"uo{i}", "0", "5f")
    t1, t2 = tstop - 1.0, tstop
    fvco = fref * n
    ncyc = int(round(0.9e-6 * fvco))
    nl = int(round(0.45e-6 * fvco))
    s.code("s1", LOCK_MEAS.format(fref=fref, fvco=fvco, n=n, per=1 / fref, t1=t1, t2=t2, tstop=tstop, ncyc=ncyc, ncyc1=ncyc + 1,
                                  tl=tl, tl0=tl - 0.5, nl=nl, nl1=nl + 1,
                                  tol=5, tstart=0.3))
    s.write(name)


def tb_kvco(name: str = "tb_tt_pll_kvco", mode: str = "lock", tlock: float = 14.0) -> None:
    """Open-loop mode of the tile. How the loop is opened (mode):
    - lock: lock first (from VCTRL = 0, as tb_tt_pll_lock), open the loop at tlock (ui_in[0] = 0: REF and FB stop on
      paired edges, the divider is held, then the flush);
    - pu: loop_en = 0 from power-up, the loop never closes (only the flush after reset release reaches the PFD);
    - unlocked: the loop runs from 0.3 us to 1.3 us (far from lock: VCTRL is still rising, so the PFD is mostly UP)
      and is opened at 1.3 us;
    - rst: lock as in `lock`, then a TT rst_n pulse (low from tlock to tlock + 0.2 us) together with loop_en = 0: the
      reset clears run and fb_en asynchronously, bypassing the paired-edge stop.
    Then the tap closes (ui_in[1] = 1) 1.5 us after the opening (after the flush) with ua[0] driven to 0.7 V, and ua[0]
    steps to 0.9 and 1.1 V (2.5 us each). Measured per step: the VCO frequency, VCO/64 on uo_out[2], VCTRL - ua[0]
    (the residual charge-pump error plus the T-switch / pin drop); Kvco; and UP / DN maxima from the flush on (+1.2 us):
    they must stay low."""
    s = Sch()
    per = 1 / FREF
    t0 = {"lock": tlock, "rst": tlock, "pu": 0.3, "unlocked": 1.3}[mode]
    ts = [t0 + 1.5, t0 + 4.0, t0 + 6.5]
    tend = ts[2] + 2.5
    V(s, "Vdd", "VDPWR", "0", "PWL(0 0 10n 0 110n 1.8)")
    V(s, "Vref", "clk", "0", f"PULSE(0 1.8 205n 200p 200p {per / 2 * 1e9 - 0.2:.4f}n {per * 1e9:.4f}n)")
    if mode == "rst":
        V(s, "Vrst", "rst_n", "0", f"PWL(0 0 300n 0 301n 1.8 {t0}u 1.8 {t0 + 0.001:.3f}u 0 {t0 + 0.2:.3f}u 0 "
                                   f"{t0 + 0.201:.3f}u 1.8)")
    else:
        V(s, "Vrst", "rst_n", "0", "PWL(0 0 300n 0 301n 1.8)")
    V(s, "Vena", "ena", "0", "1.8")
    if mode == "pu":
        V(s, "Vlen", "ui0", "0", "0")
    elif mode == "unlocked":
        V(s, "Vlen", "ui0", "0", f"PWL(0 1.8 {t0}u 1.8 {t0 + 0.001:.3f}u 0)")
    else:
        V(s, "Vlen", "ui0", "0", f"PWL(0 1.8 {t0}u 1.8 {t0 + 0.001:.3f}u 0)")
    V(s, "Vtap", "ui1", "0", f"PWL(0 0 {ts[0]}u 0 {ts[0] + 0.001:.3f}u 1.8)")
    V(s, "Vdiv0", "ui2", "0", "0")
    V(s, "Vdiv1", "ui3", "0", "1.8")
    V(s, "Vdiv2", "ui4", "0", "0")
    R(s, "Rpin", "ua0", "uapad", "500")
    C(s, "Cpin", "uapad", "0", "2p")
    R(s, "Rsrc", "uasrc", "uapad", "50")
    V(s, "Vua", "uasrc", "0", f"PWL(0 0.7 {ts[1]}u 0.7 {ts[1] + 0.001:.3f}u 0.9 {ts[2]}u 0.9 {ts[2] + 0.001:.3f}u 1.1)")
    pins = {"clk": "clk", "rst_n": "rst_n", "ena": "ena", **{f"ui_in[{i}]": f"ui{i}" for i in range(5)},
            **{f"uo_out[{i}]": f"uo{i}" for i in range(8)}, "ua[0]": "ua0", "VDPWR": "VDPWR", "VGND": "0"}
    s.inst(sym(LIB, TOP), pins, name="x1")
    for i in range(8):
        C(s, f"Cuo{i}", f"uo{i}", "0", "5f")
    m = [f"* mode {mode}: open loop at {t0} us, tap at {ts[0]} us with ua[0] = 0.7 V, 0.9 V at {ts[1]} us, 1.1 V at {ts[2]} us",
         f".tran 50p {tend:.3f}u", ".option rshunt=1e12"]
    for tag, t in (("07", ts[0] + 0.5), ("09", ts[1] + 0.5), ("11", ts[2] + 0.5)):
        m += [f".meas tran ta{tag} WHEN v(x1.vco)=0.9 TD={t:.3f}u RISE=1",
              f".meas tran tb{tag} WHEN v(x1.vco)=0.9 TD={t:.3f}u RISE=61",
              f".meas tran f{tag} param='60/(tb{tag}-ta{tag})'",
              f".meas tran m{tag}a WHEN v(uo2)=0.9 TD={t:.3f}u RISE=1",
              f".meas tran m{tag}b WHEN v(uo2)=0.9 TD={t:.3f}u RISE=2",
              f".meas tran f64{tag} param='64/(m{tag}b-m{tag}a)'",
              f".meas tran vc{tag} AVG v(x1.xana.vctrl) FROM={t:.3f}u TO={t + 1.9:.3f}u",
              f".meas tran vu{tag} AVG v(ua0) FROM={t:.3f}u TO={t + 1.9:.3f}u",
              f".meas tran err{tag} param='vc{tag}-vu{tag}'"]
    m += [".meas tran kvco param='(f11-f07)/0.4'",
          ".meas tran kvco64 param='(f6411-f6407)/0.4'",
          f".meas tran upmax MAX v(x1.xana.up) FROM={t0 + 1.2:.3f}u TO={tend:.3f}u",
          f".meas tran dnmax MAX v(x1.xana.dn) FROM={t0 + 1.2:.3f}u TO={tend:.3f}u",
          f".meas tran vlock AVG v(x1.xana.vctrl) FROM={max(t0 - 1.0, 0.1):.3f}u TO={t0}u",
          f".meas tran vz_pre AVG v(x1.xana.vz) FROM={t0 + 1.2:.3f}u TO={ts[0]:.3f}u"]
    s.code("s1", "\n".join(m))
    s.write(name)


FLUSH_SKEWS_PS = [-400, -300, -200, -150, -100, -50, 0, 50, 100, 150, 200, 300, 400]


def _skew_tag(k: int) -> str:
    return f"m{-k}" if k < 0 else f"p{k}"


def tb_pfd_flush() -> None:
    """ana_pfd alone: does one REF and one FB edge together (the glue's flush) clear it from every state, and how much
    skew between the two edges may there be? For each skew (FB edge - REF edge, FLUSH_SKEWS_PS) three PFDs: x0_* starts
    at UP = DN = 0, xu_* is first set to UP by a lone REF edge (10 ns), xd_* to DN by a lone FB edge (10 ns). At 50 ns
    each gets the flush, REF at 50 ns and FB at 50 ns + skew. UP / DN are read at 99 ns; worst_<skew> is the highest
    of the six outputs (0 when the flush cleared all three states). Inputs are driven through 300 Ohm (an OR2_2 output
    and a tile route) with 100 ps edges."""
    s = Sch()
    V(s, "Vdd", "VDD", "0", "1.8")
    pre_pwl = "PWL(0 0 10n 0 10.1n 1.8 15n 1.8 15.1n 0 {t0}n 0 {t1}n 1.8 70n 1.8 70.1n 0)"
    meas = [".tran 5p 100n"]
    for k in FLUSH_SKEWS_PS:
        sk = _skew_tag(k)
        tf = 50 + k / 1000
        for tag, pre in (("0", None), ("u", "ref"), ("d", "fb")):
            n = f"{tag}{sk}"
            r_pwl = pre_pwl.format(t0="50", t1="50.1") if pre == "ref" else "PWL(0 0 50n 0 50.1n 1.8 70n 1.8 70.1n 0)"
            f_pwl = pre_pwl.format(t0=f"{tf:.4f}", t1=f"{tf + 0.1:.4f}") if pre == "fb" else \
                f"PWL(0 0 {tf:.4f}n 0 {tf + 0.1:.4f}n 1.8 70n 1.8 70.1n 0)"
            V(s, f"Vr{n}", f"rs{n}", "0", r_pwl)
            V(s, f"Vf{n}", f"fs{n}", "0", f_pwl)
            R(s, f"Rr{n}", f"rs{n}", f"r{n}", "300")
            R(s, f"Rf{n}", f"fs{n}", f"f{n}", "300")
            s.inst(sym(ANA, "ana_pfd"), {"VDD": "VDD", "VSS": "0", "REF": f"r{n}", "FB": f"f{n}", "UP": f"up{n}",
                                         "DN": f"dn{n}"}, name=f"x{n}")
            C(s, f"Cu{n}", f"up{n}", "0", "5f")
            C(s, f"Cd{n}", f"dn{n}", "0", "5f")
            meas += [f".meas tran up{n} FIND v(up{n}) AT=99n", f".meas tran dn{n} FIND v(dn{n}) AT=99n"]
        meas.append(f".meas tran worst_{sk} param='max(max(max(up0{sk},dn0{sk}),max(upu{sk},dnu{sk})),"
                    f"max(upd{sk},dnd{sk}))'")
    meas += [".meas tran upu_pre FIND v(upup0) AT=40n", ".meas tran dnd_pre FIND v(dndp0) AT=40n"]
    s.code("s1", "\n".join(meas))
    s.write("tb_pll_pfd_flush")


def tb_decap() -> None:
    """pll_decap: capacitance at VDD = 1.8 V (biased through 1 GOhm, AC current 1 A: C = -1 / (2 pi f Im(V)))."""
    s = Sch()
    V(s, "Vb", "vb", "0", "1.8")
    R(s, "Rb", "vb", "vdd", "1G")
    I(s, "Iac", "0", "vdd", "dc 0 ac 1")
    s.inst(sym(LIB, "pll_decap"), {"VDD": "vdd", "VSS": "0"}, name="xdc")
    s.code("s1", """.ac dec 10 10k 10meg
.meas ac vim FIND vi(vdd) AT=100k
.meas ac cdec param='-1/(2*3.14159265*100k*vim)'""")
    s.write("tb_pll_decap")


def tb_decap_leak() -> None:
    """pll_decap: DC leakage at 1.8 V (gate tunnelling + junction), from a short transient at a constant supply."""
    s = Sch()
    V(s, "Vdd", "vdd", "0", "1.8")
    s.inst(sym(LIB, "pll_decap"), {"VDD": "vdd", "VSS": "0"}, name="xdc")
    s.code("s1", """.tran 1n 200n
.meas tran ileak AVG i(Vdd) FROM=100n TO=200n
.meas tran ileak_na param='abs(ileak)*1e9'""")
    s.write("tb_pll_decap_leak")


GEN = {                                     # in dependency order: a symbol before the schematics that place it
    "pll_lf": gen_pll_lf, "pll_decap": gen_pll_decap, "glue_sym": gen_glue_symbol,
    **{k: (lambda k=k, v=v: gen_pll_lf(k, v[0], v[1], f"stand-in: pll_lf with R x {v[0]:g}, C x {v[1]:g} (process spread)"))
       for k, v in SPREAD.items()},
    "pll_glue_beh": lambda: gen_glue_beh("pll_glue_beh", True),
    "pll_glue_beh_nopair": lambda: gen_glue_beh("pll_glue_beh_nopair", False),
    "pll_clkdiv_beh": gen_clkdiv_beh,
    "pll_bmr_m20": lambda: gen_bmr_scaled("pll_bmr_m20", 8.0 * 1.118,
                                         "stand-in: ana_ibias_bmr with R1 x 1.118 (current about -20 %)"),
    "pll_bmr_p20": lambda: gen_bmr_scaled("pll_bmr_p20", 8.0 * 0.913,
                                         "stand-in: ana_ibias_bmr with R1 x 0.913 (current about +20 %)"),
    "pll_cp": gen_pll_cp, "pll_ana": gen_ana, "top": gen_top,
    "tb_pll_decap": tb_decap, "tb_pll_decap_leak": tb_decap_leak,
    "tb_pll_icp": tb_icp, "tb_pll_vco": tb_vco, "tb_pll_lf_cv": tb_lf_cv, "tb_pll_loop_ac": tb_loop_ac,
    "tb_pll_pfd_flush": tb_pfd_flush,
    "tb_tt_pll_lock": tb_lock, "tb_tt_pll_kvco": tb_kvco,
    "tb_tt_pll_kvco_pu": lambda: tb_kvco("tb_tt_pll_kvco_pu", "pu"),
    "tb_tt_pll_kvco_unlocked": lambda: tb_kvco("tb_tt_pll_kvco_unlocked", "unlocked"),
    "tb_tt_pll_kvco_rst": lambda: tb_kvco("tb_tt_pll_kvco_rst", "rst"),
    "tb_tt_pll_lock_n32": lambda: tb_lock("tb_tt_pll_lock_n32", 26.0, 4, FREF / 2, tl=15.0),
    "tb_tt_pll_lock_n24": lambda: tb_lock("tb_tt_pll_lock_n24", 24.0, 3, FREF * 2 / 3, tl=15.0),
    "tb_tt_pll_lock_f69": lambda: tb_lock("tb_tt_pll_lock_f69", 20.0, 2, VALUES["loop_frefs"][0]),
    "tb_tt_pll_lock_f106": lambda: tb_lock("tb_tt_pll_lock_f106", 20.0, 2, VALUES["loop_frefs"][2]),
    "tb_tt_pll_lock_f95": lambda: tb_lock("tb_tt_pll_lock_f95", 20.0, 2, VALUES["fref_top"]),
}


def main(argv=None) -> None:
    ap = argparse.ArgumentParser(description="the PLL library's schematics, symbols and testbenches")
    ap.add_argument("--lib", help="the library written into (default: this folder's)")
    ap.add_argument("--project", type=Path, help="the checkout written into (default: the one this file sits in)")
    ap.add_argument("cells", nargs="*", help=f"what to write (default all): {', '.join(GEN)}")
    a = ap.parse_args(argv)
    configure(a.project, a.lib)
    _undine()
    for k in a.cells or list(GEN):
        GEN[k]()


if __name__ == "__main__":
    main()
