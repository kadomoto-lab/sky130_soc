"""cells.py: the schematics, symbols and design intents of example A's library (libs/soc_tt_sar/tile.yaml
hooks.cells): the schematic glue tt_sar8_glue (a standard-cell schematic hardened by LibreLane with `source:
schematic`), the decoupling capacitor sar_decap, the tile's top tt_sar8 (its core: the C-DAC, comparator, controller,
glue, two decaps and the ua[0] antenna diode), the seed of their intents, and the tile's eight testbenches (the ADC
benches from benches.py at N = 8; the glue and decap benches here).

    kpy libs/soc_tt_sar/cells.py [--tile libs/<lib>/tile.yaml] [--cells glue,decap,top,tb] [--check] [--out DIR]

(kpy: kit/README.md, "Running the kit"; from the project directory.) Names come from the tile.yaml: its `lib`, its
`cell` (the top) and the macro with `source: schematic` (the glue), so a library derived with `kit.derive new-tile
--like soc_tt_sar` builds its own cells with this file (soc_tt_sar_k: tt_sar8k, tt_sar8k_glue). --cells takes glue,
decap, top, tb (every testbench), intent (the top's intent alone) or single testbenches: dc, vref, ramp, ramp_carry,
glue_tb, ctl, decap_tb. --check writes nothing and lists every file that differs from what this file draws (exit 1):
the drift check of the committed cells. A schematic whose only difference is its note line (the `T {... written by
...}` text naming the generator, which netlisting ignores) counts as equal: --check lists it apart and does not fail,
and a write keeps the file (--notes rewrites it with this file's note). --out DIR writes the library's files under
DIR/libs/<lib>/ instead of the project: a changeset's working copy (blocks(ctx) of a derived library passes ctx.work)
or any folder; symbols DIR does not have (the packages', the PDK's) are found through the tile's own project.

Ownership (plan 1.3, D8): the files are the design's. Symbols and schematics are this file's output: rerunning it
rewrites a changed one (on disk: the HTTP API cannot replace a schematic; Undine picks the file up). The intents are
seeded once: an intent that exists is left alone (`add_intent` / `update_intent` edit it from then on; --check reports
how it differs from the seed, and --cells intent --reseed rewrites it).

Nothing here talks to the server: the writer below is scripts/ttlib.py's Schematic without its HTTP import (every
instance pin on a net label, devices/lab_pin.sym, ports as ipin / opin / iopin), so the files are the ones the phase-1
script wrote, up to the note line naming the generator.
"""
from __future__ import annotations

import argparse
import importlib.util
import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent


def _load(name: str):
    """A sibling file of this library loaded by path (hooks are files, not a package)."""
    f = HERE / name
    spec = importlib.util.spec_from_file_location(f"{HERE.name}_{f.stem}", f)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


B = _load("benches.py")
DIODE_HDR, STDCELLS = B.DIODE_HDR, B.STDCELLS
TB_GENERATOR = "libs/soc_tt_sar/cells.py"


# ------------------------------------------------------------------------------------------------ the library


class Lib:
    """Where the cells go: the project (or a changeset's working copy) and the library's names."""

    def __init__(self, project_dir: Path, lib: str, top: str, glue: str, decap: str = "sar_decap",
                 top_module: str = "tt_um_kadomoto_sar8", check: bool = False, reseed: bool = False,
                 notes: bool = False, symbols_from: Path | None = None):
        self.project_dir, self.lib, self.top, self.glue, self.decap = Path(project_dir), lib, top, glue, decap
        self.top_module, self.check, self.reseed, self.notes = top_module, check, reseed, notes
        self.lib_dir = self.project_dir / "libs" / lib
        self.diffs: list[str] = []
        self.note_only: list[str] = []
        from undine.schematics import xschem
        from undine.pdks.pdk import default_pdk_roots, discover
        from undine.store.project import Project
        # the symbol search path: the project's (a working copy is one); a folder that is no project borrows the
        # tile's project's (the packages in .undine/deps, the PDK), with its own libs/ first
        src = self.project_dir
        if not (src / "project.json").is_file():
            src = Path(symbols_from or HERE.parent.parent)
        paths = list(Project(src, discover(default_pdk_roots()), migrate=False).symbol_paths())
        if not check:
            (self.project_dir / "libs").mkdir(parents=True, exist_ok=True)   # SymbolResolver keeps existing folders only
        for p in (src / "libs", self.project_dir / "libs"):   # a library project.json does not list yet (new-tile)
            if p not in paths:
                paths.insert(0, p)
        self.resolver = xschem.SymbolResolver(paths)

    @classmethod
    def from_tile(cls, tile_yaml: Path, project_dir: Path | None = None, **kw) -> "Lib":
        t = yaml.safe_load(Path(tile_yaml).read_text())
        glue = next((m["cell"] for m in t.get("macros") or [] if m.get("source") == "schematic"), None)
        if glue is None:
            raise SystemExit(f"{tile_yaml}: no macro with source: schematic (the glue)")
        home = Path(tile_yaml).resolve().parent.parent.parent
        return cls(project_dir or home, t["lib"], t["cell"], glue, top_module=t.get("top_module", "tt_um_kadomoto_sar8"),
                   symbols_from=home, **kw)

    def target(self, cell: str) -> "Lib":
        self.cell = cell
        return self

    def path(self, cell: str, ext: str) -> Path:
        return self.lib_dir / cell / f"{cell}{ext}"


def log(*a):
    print(*a, flush=True)


def strip_note(text: str) -> str:
    """A schematic without its note line (Sch.write's one `T {...}` text naming the generator)."""
    return "\n".join(ln for ln in text.split("\n") if not (ln.startswith("T {") and "written by" in ln))


def write_file(t: Lib, cell: str, ext: str, text: str, seed: bool = False) -> Path:
    p = t.path(cell, ext)
    old = p.read_text() if p.is_file() else None
    if old == text:
        return p
    if ext == ".sch" and old is not None and strip_note(old) == strip_note(text) and not (t.notes and not t.check):
        t.note_only.append(str(p.relative_to(t.project_dir)))
        return p
    if t.check:
        t.diffs.append(f"{p.relative_to(t.project_dir)}: " + ("missing" if old is None else "differs")
                       + (" (seeded once, design-owned)" if seed else ""))
        return p
    if seed and old is not None and not t.reseed:
        log(f"{p.name}: exists and differs from the seed, kept (design-owned; --reseed rewrites it)")
        return p
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text)
    log(f"wrote {p}")
    return p


def write_intent(t: Lib, cell: str, model: dict) -> Path:
    return write_file(t, cell, ".intent.yaml", yaml.safe_dump(model, sort_keys=False, width=118, allow_unicode=True),
                      seed=True)


class Sch:
    """A schematic: ports and instances, every instance pin on a net label (devices/lab_pin.sym); scripts/ttlib.py's
    Schematic, written to disk (write: the note text at the top; a net with one connection that is no port is an
    error)."""

    def __init__(self, t: Lib):
        from undine.schematics.xschem import XFile
        self.t, self.cell = t, t.cell
        self.f = XFile(version="xschem version=3.4.5 file_version=1.2\n")
        self.comps, self.labs, self.ports, self.n, self.nets = [], [], [], 0, {}

    def port(self, name: str, kind: str) -> None:
        from undine.schematics.xschem import XComp
        i = len(self.ports)
        self.ports.append((name, kind))
        x = -400 if kind == "ipin" else 2400
        self.comps.append(XComp(f"devices/{kind}.sym", x, i * 40, 0, 0, {"name": f"p{i + 1}", "lab": name}))

    def inst(self, sym: str, name: str, x: int, y: int, conns: dict[str, str], **props) -> None:
        from undine.schematics.schematic import sym_pins
        from undine.schematics.xschem import XComp
        f = self.t.resolver.load(sym, self.t.lib_dir)
        if f is None:
            raise KeyError(f"no symbol {sym}")
        pins = {p.name: p for p in sym_pins(f)}
        unknown = set(conns) - set(pins)
        if unknown:
            raise KeyError(f"{sym} has no pin(s) {sorted(unknown)} (has {sorted(pins)})")
        self.comps.append(XComp(sym, x, y, 0, 0, {"name": name, **props}))
        for pn, p in pins.items():
            net = conns.get(pn, f"nc_{name}_{pn}")
            self.n += 1
            rot, flip = ((1, 0) if p.y > 0 else (3, 0)) if abs(p.y) > abs(p.x) else ((0, 0) if p.x <= 0 else (0, 1))
            self.labs.append(XComp("devices/lab_pin.sym", x + p.x, y + p.y, rot, flip, {"name": f"l{self.n}", "lab": net}))
            self.nets[net] = self.nets.get(net, 0) + 1

    def stdcell(self, kind: str, name: str, x: int, y: int, conns: dict[str, str], vdd: str = "VDPWR", gnd: str = "VGND"):
        self.inst(f"sky130_stdcells/{kind}.sym", name, x, y, conns, VGND=gnd, VNB=gnd, VPB=vdd, VPWR=vdd,
                  prefix="sky130_fd_sc_hd__")

    def write(self, note: str = "") -> Path:
        from undine.schematics import xschem
        from undine.schematics.xschem import XText
        if note:
            self.f.texts = [XText(note, -400, -200, 0, 0, 0.5, 0.5, {})]
        self.f.comps = self.comps + self.labs
        dangling = [n for n, k in self.nets.items() if k == 1 and not n.startswith("nc_") and n not in {p for p, _ in self.ports}]
        if dangling:
            raise ValueError(f"{self.cell}: nets with one connection: {dangling}")
        return write_file(self.t, self.cell, ".sch", xschem.dump(self.f))


# ------------------------------------------------------------------------------------------------ symbols

def symbol(left: list, right: list, top: list, bottom: list, dirs: dict[str, str], label: str = "") -> str:
    """An xschem subcircuit symbol in Undine's style (undine_pin on every stub). Pins left / right at 20-unit pitch,
    supplies on top / bottom. The pin order (@pinlist) is left, right, top, bottom."""
    n = max(len(left), len(right), 2)
    h = 20 * n // 2 + 20
    w = 70
    lines = ["v {xschem version=3.4.5 file_version=1.2\n}", "G {}",
             'K {type=subcircuit\nformat="@name @pinlist @symname"\ntemplate="name=x1"\n}',
             f"L 4 {-w} {-h} {w} {-h} {{}}", f"L 4 {w} {-h} {w} {h} {{}}", f"L 4 {w} {h} {-w} {h} {{}}",
             f"L 4 {-w} {h} {-w} {-h} {{}}"]
    boxes, texts = [], []

    def ys(k):
        return [-(20 * (k - 1)) // 2 + 20 * i for i in range(k)]

    for p, y in zip(left, ys(len(left))):
        lines.append(f"L 4 {-w} {y} {-w - 20} {y} {{undine_pin={p}}}")
        boxes.append(f"B 5 {-w - 22.5} {y - 2.5} {-w - 17.5} {y + 2.5} {{name={p} dir={dirs[p]}}}")
        texts.append(f"T {{{p}}} {-w + 5} {y - 6} 0 0 0.2 0.2 {{undine_pin={p}}}")
    for p, y in zip(right, ys(len(right))):
        lines.append(f"L 4 {w} {y} {w + 20} {y} {{undine_pin={p}}}")
        boxes.append(f"B 5 {w + 17.5} {y - 2.5} {w + 22.5} {y + 2.5} {{name={p} dir={dirs[p]}}}")
        texts.append(f"T {{{p}}} {w - 5} {y - 6} 0 1 0.2 0.2 {{undine_pin={p}}}")
    for i, p in enumerate(top):
        x = -20 * (len(top) - 1) // 2 + 40 * i
        lines.append(f"L 4 {x} {-h} {x} {-h - 20} {{undine_pin={p}}}")
        boxes.append(f"B 5 {x - 2.5} {-h - 22.5} {x + 2.5} {-h - 17.5} {{name={p} dir={dirs[p]}}}")
        texts.append(f"T {{{p}}} {x + 6} {-h + 5} 1 0 0.2 0.2 {{undine_pin={p}}}")
    for i, p in enumerate(bottom):
        x = -20 * (len(bottom) - 1) // 2 + 40 * i
        lines.append(f"L 4 {x} {h} {x} {h + 20} {{undine_pin={p}}}")
        boxes.append(f"B 5 {x - 2.5} {h + 17.5} {x + 2.5} {h + 22.5} {{name={p} dir={dirs[p]}}}")
        texts.append(f"T {{{p}}} {x - 6} {h - 5} 3 0 0.2 0.2 {{undine_pin={p}}}")
    lines += boxes
    lines.append(f"T {{@symname}} {-w} {-h - 46} 0 0 0.3 0.3 {{}}")
    lines.append(f"T {{@name}} {-w} {h + 26} 0 0 0.2 0.2 {{}}")
    if label:
        lines.append(f"T {{{label}}} {-w + 5} {-h + 4} 0 0 0.15 0.15 {{}}")
    lines += texts
    return "\n".join(lines) + "\n"

GLUE = "tt_sar8_glue"
G_TT_IN = ["clk", "rst_n", "ena", "ui_in0"]
G_CORE_IN = [f"dout{i}" for i in range(8)] + ["done", "busy", "sample", "cmp"]
G_CORE_OUT = ["cmp_clk", "ctrl_clk", "ctrl_rst_n", "ctrl_start"]
G_TT_OUT = [f"uo_out{i}" for i in range(8)] + [f"uio_out{i}" for i in range(8)] + [f"uio_oe{i}" for i in range(8)]
MONITORS = {"done": "uio_out0", "busy": "uio_out1", "sample": "uio_out2", "cmp": "uio_out3"}

DECAP = "sar_decap"
# Sized to fit the floorplan's decap strip (16.6 x 106.5 um per node, investigations/floorplan_tt_sar8.py decap_fit checks
# it with the rule-based pitches below; the layout, blocks.py build_sar_decap (was scripts/build_sar_decap.py), is
# 17.1 x 107.9 um, with five p-tap strips across the columns instead of a ring):
# - MOS: 44 x nfet_01v8 W 6.4 / L 4 um in two columns of 22 fingers stacked along the strip (gate on C; source,
#   drain and body on VSS), with p-tap strips between the PCells. The finger width stays inside the model's W bins (<= 7 um: a
#   single W 286 / nf 22 device finds no bin in ngspice);
# - MIM: 4 x cap_mim_m3_1 15 x 24.5 um in one column over the MOS (capm / c0 on C, met3 / c1 on VSS).
DECAP_MOS = {"W": 6.4, "L": 4, "nf": 1, "mult": 44, "cols": 2}
DECAP_MIM = {"W": 15, "L": 24.5, "MF": 4}
DECAP_STRIP = (16.6, 106.5)

def nfet_props(W, L, nf=1, mult=1):
    return {"nf": nf, "ad": "'int((nf+1)/2) * W/nf * 0.29'", "pd": "'2*int((nf+1)/2) * (W/nf + 0.29)'",
            "ps": "'2*int((nf+2)/2) * (W/nf + 0.29)'", "nrd": "'0.29 / W'", "nrs": "'0.29 / W'", "sa": 0, "sb": 0,
            "sd": 0, "mult": mult, "spiceprefix": "X", "W": W, "L": L, "model": "nfet_01v8",
            "as": "'int((nf+2)/2) * W/nf * 0.29'"}

TOP = "tt_sar8"
T_IN = ["clk", "rst_n", "ena", "ui_in[0]"]
T_OUT = [f"uo_out[{i}]" for i in range(8)] + [f"uio_out[{i}]" for i in range(8)] + [f"uio_oe[{i}]" for i in range(8)]
T_ANA = ["ua[0]", "ua[1]", "ua[2]"]

GLUE_VECTORS = [
    # clk rst_n ena ui_in0 dout   done busy sample cmp
    (0, 0, 0, 0, 0x00, 0, 0, 0, 0),
    (1, 1, 0, 1, 0x55, 1, 0, 1, 0),
    (0, 0, 1, 0, 0xAA, 0, 1, 0, 1),
    (1, 1, 1, 1, 0xFF, 1, 1, 1, 1),
    (0, 1, 0, 0, 0x00, 0, 0, 0, 0),
    (1, 0, 1, 1, 0x0F, 1, 0, 0, 1),
    (0, 1, 1, 1, 0xF0, 0, 1, 1, 0),
    (1, 1, 0, 1, 0x3C, 1, 1, 0, 0),
]
GLUE_PHASE = 50e-9
GLUE_UO_LOAD = "2p"            # TT output mux + route on each uo_out / uio_out (a pessimistic guess; TT gives none)


def glue_expect(v) -> dict[str, int]:
    clk, rst, ena, ui0, dout, done, busy, sample, cmp = v
    e = {"cmp_clk": 1 - clk, "ctrl_clk": clk, "ctrl_rst_n": rst, "ctrl_start": ui0 & ena,
         **{f"uo_out{i}": (dout >> i) & 1 for i in range(8)},
         "uio_out0": done, "uio_out1": busy, "uio_out2": sample, "uio_out3": cmp,
         **{f"uio_out{i}": 0 for i in range(4, 8)},
         **{f"uio_oe{i}": 1 if i < 4 else 0 for i in range(8)}}
    return e


def glue(L: Lib) -> None:
    t = L.target(L.glue)
    dirs = {**{p: "in" for p in G_TT_IN + G_CORE_IN}, **{p: "out" for p in G_CORE_OUT + G_TT_OUT},
            "VPWR": "inout", "VGND": "inout"}
    write_file(t, L.glue, ".sym", symbol(G_TT_IN + G_CORE_IN, G_CORE_OUT + G_TT_OUT, ["VPWR"], ["VGND"], dirs,
                                       "TT glue (sky130_fd_sc_hd)"))
    sch = Sch(t)
    for p in G_TT_IN + G_CORE_IN:
        sch.port(p, "ipin")
    for p in G_CORE_OUT + G_TT_OUT:
        sch.port(p, "opin")
    for p in ("VPWR", "VGND"):
        sch.port(p, "iopin")
    sc = lambda kind, name, x, y, conns: sch.stdcell(kind, name, x, y, conns, vdd="VPWR", gnd="VGND")
    # clocks: the comparator strobes on clk's falling edge (cmp_clk = ~clk), the controller acts on the rising edge
    sc("clkinv_4", "x_cmpclk", 0, 0, {"A": "clk", "Y": "cmp_clk"})
    sc("clkbuf_4", "x_ctrlclk", 0, 200, {"A": "clk", "X": "ctrl_clk"})
    sc("buf_2", "x_rst", 0, 400, {"A": "rst_n", "X": "ctrl_rst_n"})
    sc("and2_2", "x_start", 0, 600, {"A": "ui_in0", "B": "ena", "X": "ctrl_start"})
    # output buffers: dout -> uo_out, the status / monitor lines -> uio_out[3:0]
    for i in range(8):
        sc("buf_4", f"x_uo{i}", 400, 200 * i, {"A": f"dout{i}", "X": f"uo_out{i}"})
    for j, (src, dst) in enumerate(MONITORS.items()):
        sc("buf_4", f"x_mon{j}", 800, 200 * j, {"A": src, "X": dst})
    # ties: one conb_1 per pair: uio_oe[k] = 1 (HI) and uio_oe[k+4] = 0 (LO), k = 0..3; uio_out[4..7] = 0 (LO)
    for k in range(4):
        sc("conb_1", f"x_tie_oe{k}", 1200, 200 * k, {"HI": f"uio_oe{k}", "LO": f"uio_oe{k + 4}"})
    for k in range(4, 8):
        sc("conb_1", f"x_tie_out{k}", 1600, 200 * (k - 4), {"LO": f"uio_out{k}"})
    sch.write(f"{L.glue}: TT-facing glue of tt_sar8 (sky130_fd_sc_hd; written by libs/soc_tt_sar/cells.py, "
              "regenerate, do not edit). Built by flows/tt_sar8_glue.yaml (source: schematic).")
    ports = {}
    for p in G_TT_IN:
        ports[p] = {"kind": "clock" if p == "clk" else "signal_in", "side": "N"}
    for p in G_CORE_IN:
        ports[p] = {"kind": "signal_in", "side": "S"}
    for p in G_CORE_OUT:
        ports[p] = {"kind": "clock" if p in ("cmp_clk", "ctrl_clk") else "signal_out", "side": "S"}
    for p in G_TT_OUT:
        ports[p] = {"kind": "signal_out", "side": "N"}
    ports["VPWR"] = {"kind": "supply"}
    ports["VGND"] = {"kind": "ground"}
    write_intent(t, L.glue, {
        "version": 1,
        "notes": (
            "TT-facing digital glue of the tt_sar8 tile, drawn from sky130_fd_sc_hd cells and hardened as a macro "
            "from this schematic (flows/tt_sar8_glue.yaml, source: schematic, DIODE_ON_PORTS in). Every TT digital "
            "input enters the tile here (antenna diodes on the ports), every TT output leaves from here.\n"
            "cmp_clk = ~clk (clkinv_4): the StrongARM strobes on the falling edge of clk, half a period after the "
            "controller changed the DAC code; its NOR SR latch holds OUTP through the reset half, so cmp is stable at "
            "the rising edge where dig_sar_ctrl samples it. ctrl_clk = clkbuf_4(clk), ctrl_rst_n = buf_2(rst_n), "
            "ctrl_start = ui_in0 & ena (and2_2; ui_in[0] held high gives continuous conversion).\n"
            "uo_out[7:0] = dout[7:0], uio_out[0..3] = done, busy, sample, cmp (buf_4 each, monitors); uio_oe[3:0] = 1, "
            "uio_oe[7:4] = 0, uio_out[7:4] = 0 from conb_1 tie cells (one cell per uio_oe pair: HI to oe[k], LO to "
            "oe[k+4]; one per uio_out tie), so no two outputs share a net.\n"
            "Pins: the TT-facing ports on the N edge on met4 at the TT pin pitch (2.76 um) so they sit straight under "
            "the template pins (flows/tt_sar8_glue.pins.cfg, with virtual pins for the unused uio_in / ui_in[7:1]); "
            "the core-facing ports on the S edge (met4): the controller and comparator lines (cmp, cmp_clk, ctrl_clk, "
            "ctrl_rst_n, ctrl_start) at its left end, the inputs from dig_sar_ctrl's E edge (sample, dout, done, "
            "busy) at its right end, above the tile's right column."),
        "ports": ports,
        "supplies": {"VPWR": "supply", "VGND": "ground"},
        "items": [
            {"id": "s1", "kind": "spec",
             "text": "Logic: over 8 input vectors every output at its expected level (cmp_clk = ~clk, ctrl_clk = clk, "
                     "ctrl_rst_n = rst_n, ctrl_start = ui_in0 & ena over all four (ui_in0, ena) pairs, uo_out = dout, "
                     "uio_out[3:0] = done / busy / sample / cmp, uio_out[7:4] = 0, uio_oe = 0000_1111): no wrong level "
                     "(tb_tt_sar8_glue, transistor level, 2 pF on every TT output), over tt / ss / ff x -40 / 27 / 125 C",
             "spec": {"measure": "bad", "max": 0, "testbench": "tb_tt_sar8_glue",
                      "corners": ["tt", "ss", "ff"], "temps": [-40, 27, 125]}},
            {"id": "s2", "kind": "spec",
             "text": "Core-side delays (clk -> cmp_clk both edges, clk -> ctrl_clk, ena -> ctrl_start; 50 fF loads) at "
                     "most 2 ns over the corners: small against the 50 ns half period, so the strobe stays half a clock "
                     "after the controller's edge",
             "spec": {"measure": "tpd_max", "max": 2.0e-9, "testbench": "tb_tt_sar8_glue",
                      "corners": ["tt", "ss", "ff"], "temps": [-40, 27, 125]}},
            {"id": "s3", "kind": "spec",
             "text": "Output buffer delay dout0 -> uo_out[0] into 2 pF at most 10 ns over the corners: the code and "
                     "done (the same buf_4, the same load) change together and then hold for the rest of the 1 us "
                     "conversion, so the delay only has to stay well inside one 100 ns clock period. Why 10 ns and "
                     "not the 5 ns first written: the buf_4 gives 5.44 ns at ss -40 C into the pessimistic 2 pF TT "
                     "output load; meeting 5 ns would take buf_8 / buf_16 drivers, doubling the edge current on "
                     "outputs that switch next to the analog pins, for no gain: the code is read after done, at "
                     "least one 100 ns clock later (10 ns leaves 90 % of that period)",
             "spec": {"measure": "t_uo", "max": 10.0e-9, "testbench": "tb_tt_sar8_glue",
                      "corners": ["tt", "ss", "ff"], "temps": [-40, 27, 125]}},
        ],
    })


def decap(L: Lib) -> None:
    t = L.target(L.decap)
    write_file(t, L.decap, ".sym", symbol(["C"], [], [], ["VSS"], {"C": "inout", "VSS": "inout"}, "MOS+MIM decap"))
    sch = Sch(t)
    sch.port("C", "iopin")
    sch.port("VSS", "iopin")
    sch.inst("sky130_fd_pr/nfet_01v8.sym", "XMC", 0, 0, {"D": "VSS", "G": "C", "S": "VSS", "B": "VSS"},
             **nfet_props(DECAP_MOS["W"], DECAP_MOS["L"], DECAP_MOS["nf"], DECAP_MOS["mult"]))
    sch.inst("sky130_fd_pr/cap_mim_m3_1.sym", "XCM", 400, 0, {"c0": "C", "c1": "VSS"},
             W=DECAP_MIM["W"], L=DECAP_MIM["L"], MF=DECAP_MIM["MF"], model="cap_mim_m3_1", spiceprefix="X")
    sch.write(f"{L.decap}: MOS + MIM decoupling capacitor for the tt_sar8 references (written by "
              "libs/soc_tt_sar/cells.py, regenerate, do not edit)")
    mos_a = DECAP_MOS["W"] * DECAP_MOS["L"] * DECAP_MOS["mult"]
    mim_a = DECAP_MIM["W"] * DECAP_MIM["L"] * DECAP_MIM["MF"]
    wf = DECAP_MOS["W"] / DECAP_MOS["nf"]
    nfing = DECAP_MOS["nf"] * DECAP_MOS["mult"]
    write_intent(t, L.decap, {
        "version": 1,
        "notes": (
            f"Decoupling capacitor from C to VSS for the tt_sar8 reference nodes (one instance on VREFP = ua[1], one "
            f"on VCM = ua[0]), sized to the {DECAP_STRIP[0]} x {DECAP_STRIP[1]} um strip per node that the 1x2 "
            f"floorplan's right column leaves (critique P4: 10-12 pF per node, not 15-20 pF). An nMOS gate capacitor "
            f"({nfing} x nfet_01v8 W {wf:g} / L {DECAP_MOS['L']} um in {DECAP_MOS['cols']} columns of "
            f"{nfing // DECAP_MOS['cols']} fingers, {mos_a:g} um2 of gate; gate on C, source, drain and body on VSS) with MIM capacitors stacked over it ({DECAP_MIM['MF']} x "
            f"cap_mim_m3_1 {DECAP_MIM['W']} x {DECAP_MIM['L']} um in one column, {mim_a:g} um2; capm / c0 on C, met3 / "
            "c1 on VSS). The shape follows the strip: the fingers are stacked along its length, the MIMs fill one "
            "column (an earlier 12 x 11 x 11 um MIM array did not fit a 16.6 um wide strip).\n"
            "The nMOS is in inversion for C above ~0.6 V, so it serves VREFP (1.8 V) and VCM (0.9 V) alike; it is "
            "not a capacitor near 0 V (the testbenches start the references at their DC value). L = 4 um keeps the "
            "channel resistance low at a small loss of area to contacts. Thin-oxide gate at 1.8 V: within the "
            "device's rating.\n"
            "With the TT analog pin's ~500 Ohm, VREFP recovers with tau = 500 Ohm x C ~ 6 ns, about 16 tau per "
            "100 ns bit at clk = 10 MHz (tb_tt_sar8_vref)."),
        "ports": {"C": {"kind": "bias_in", "side": "N"}, "VSS": {"kind": "ground", "side": "S"}},
        "supplies": {"VSS": "ground"},
        "items": [
            {"id": "s1", "kind": "spec",
             "text": "Capacitance at C = 1.8 V (VREFP use), 1 MHz small signal, at least 10 pF",
             "spec": {"measure": "cap18", "min": 1.0e-11, "testbench": "tb_sar_decap"}},
            {"id": "s2", "kind": "spec",
             "text": "Capacitance at C = 0.9 V (VCM use), 1 MHz small signal, at least 9 pF",
             "spec": {"measure": "cap09", "min": 9.0e-12, "testbench": "tb_sar_decap"}},
            {"id": "s3", "kind": "spec",
             "text": "Series resistance of the MOS part at C = 0.9 V (the worse bias: least inversion), at most 20 Ohm: "
                     "R_channel / 12 of the cell's own nfet geometry at Vds = 10 mV (the distributed gate-capacitor "
                     "ESR with source and drain both contacted). The cell's AC model (quasi-static BSIM4) has no "
                     "channel delay, so the AC testbench cannot show it; tb_sar_decap_esr measures the channel itself",
             "spec": {"measure": "esr09", "max": 20.0, "testbench": "tb_sar_decap_esr"}},
            {"id": "c1", "kind": "constraint",
             "text": "Footprint: one strip per node in the tile's right column. Phase 1's rule-based estimate "
                     f"(decap_fit) was {DECAP_STRIP[0]} x {DECAP_STRIP[1]} um; the layout (scripts/build_sar_decap.py) "
                     "is 17.1 x 107.9 um, because the mim_cap PCell's bottom plate carries its own 1.86 um contact "
                     "strip and the four bottom plates must keep 1.2 um to each other (capm.2b). The schematic is "
                     "unchanged; the tile places the strips at x 117.8 and 135.9. Sign-off clean on its own (KLayout "
                     "DRC decks, Magic DRC, KLayout LVS, Magic + Netgen LVS)"},
            {"id": "x1", "kind": "context",
             "text": "Leakage is not a spec: the models have no gate tunnelling (igcmod / igbmod off), so a simulated "
                     "leakage (junction only, ~3e-17 A) says nothing. Direct tunnelling through the ~4.1 nm gate oxide "
                     "at 1.8 V is of the order of 1e-7 A/cm2, about 1 pA over the gate area: negligible against the "
                     "references' 500 Ohm source. Poly gate resistance (~48 Ohm/sq, end-contacted 13 um fingers) adds "
                     "about 2-3 Ohm to s3's channel figure."},
        ],
    })


def top(L: Lib) -> None:
    t = L.target(L.top)
    dirs = {**{p: "in" for p in T_IN}, **{p: "out" for p in T_OUT}, **{p: "inout" for p in T_ANA + ["VDPWR", "VGND"]}}
    write_file(t, L.top, ".sym", symbol(T_IN + T_ANA, T_OUT, ["VDPWR"], ["VGND"], dirs, "TT 8-bit SAR ADC tile"))
    sch = Sch(t)
    for p in T_IN:
        sch.port(p, "ipin")
    for p in T_OUT:
        sch.port(p, "opin")
    for p in T_ANA + ["VDPWR", "VGND"]:
        sch.port(p, "iopin")
    gconn = {"clk": "clk", "rst_n": "rst_n", "ena": "ena", "ui_in0": "ui_in[0]",
             **{f"uo_out{i}": f"uo_out[{i}]" for i in range(8)}, **{f"uio_out{i}": f"uio_out[{i}]" for i in range(8)},
             **{f"uio_oe{i}": f"uio_oe[{i}]" for i in range(8)},
             **{f"dout{i}": f"dout[{i}]" for i in range(8)}, "done": "done", "busy": "busy", "sample": "sample",
             "cmp": "cmp", "cmp_clk": "cmp_clk", "ctrl_clk": "ctrl_clk", "ctrl_rst_n": "ctrl_rst_n",
             "ctrl_start": "ctrl_start", "VPWR": "VDPWR", "VGND": "VGND"}
    sch.inst(f"{L.lib}/{L.glue}/{L.glue}.sym", "x_glue", 0, 0, gconn)
    sch.inst("sky130_dig_ip/dig_sar_ctrl/dig_sar_ctrl.sym", "x_ctrl", 600, 0,
             {"clk": "ctrl_clk", "rst_n": "ctrl_rst_n", "start": "ctrl_start", "cmp": "cmp", "sample": "sample",
              **{f"dac[{i}]": f"dac[{i}]" for i in range(8)}, **{f"dout[{i}]": f"dout[{i}]" for i in range(8)},
              "done": "done", "busy": "busy", "VPWR": "VDPWR", "VGND": "VGND"})
    sch.inst("sky130_ana_ip/ana_cdac8/ana_cdac8.sym", "x_dac", 1200, 0,
             {"VDD": "VDPWR", "VSS": "VGND", "VREFP": "ua[1]", "VREFN": "VGND", "VIN": "ua[2]", "SAMPLE": "sample",
              **{f"D{i}": f"dac[{i}]" for i in range(8)}, "TOP": "top"})
    sch.inst("sky130_ana_ip/ana_comp_strongarm/ana_comp_strongarm.sym", "x_cmp", 1800, 0,
             {"VDD": "VDPWR", "VSS": "VGND", "CLK": "cmp_clk", "INP": "top", "INN": "ua[0]", "OUTP": "cmp"})
    sch.inst(f"{L.lib}/{L.decap}/{L.decap}.sym", "x_dcap_ref", 1200, 500, {"C": "ua[1]", "VSS": "VGND"})
    sch.inst(f"{L.lib}/{L.decap}/{L.decap}.sym", "x_dcap_cm", 1500, 500, {"C": "ua[0]", "VSS": "VGND"})
    sch.stdcell("diode_2", "x_dio_cm", 1800, 500, {"DIODE": "ua[0]"})
    sch.write(f"{L.top}: TT 8-bit SAR ADC tile tt_um_kadomoto_sar8 (written by libs/soc_tt_sar/cells.py; "
              "regenerate, do not edit)")
    write_intent(t, L.top, top_intent(L))


def top_intent(L: Lib | None = None) -> dict:
    corners = ["tt", "ss", "ff"]
    temps = [-40, 27, 125]
    lsb_mv = 1.8 / 256 * 1e3
    items = [
        {"id": "s1", "kind": "spec",
         "text": "Resolution 8 bits: the DC test converts codes 0x02 .. 0xFD (plain binary on uo_out[7:0]); the "
                 "largest code is at least 253 (full scale reached)",
         "spec": {"measure": "cmax", "min": 253, "testbench": "tb_tt_sar8_dc"}},
        {"id": "s2", "kind": "spec",
         "text": "Conversion time at clk = 10 MHz (continuous mode, ui_in[0] = ena = 1): 10 clocks = 1.0 us from one "
                 "done rising edge to the next (2 sample + 8 bit cycles; 1 MS/s), within 1.0 +- 0.01 us",
         "spec": {"measure": "tconv", "min": 0.99e-6, "max": 1.01e-6, "testbench": "tb_tt_sar8_dc"}},
        {"id": "s3", "kind": "spec",
         "text": "Analog DC error after a two-point calibration (offset and gain): the sampled-input / C-DAC error, "
                 "quantisation-free, over tt / ss / ff x -40 / 27 / 125 C: VREFP = 1.8 V and VCM = 0.9 V through the "
                 "TT pin model (50 Ohm source, 4.5 pF pad, 500 Ohm mux, 0.5 pF tile side), clk 10 MHz, the 8 DC inputs "
                 "of tb_tt_sar8_dc at code centres (codes 2, 17, 64, 100, 128, 192, 240, 253). Measured per "
                 "conversion: the input the converter effectively resolves, x = (code | 1) + (v(top) - v(ua[0])) / "
                 "LSB, read 1 ns before the conversion's last comparator strobe (the C-DAC then holds the trial code | "
                 "1 and the top plate the final residue), and its error e = x - (c + 0.5) (ea0 .. ea7). The "
                 "calibration is the line through e at the inputs at codes 17 and 240, the two inputs the bench "
                 "procedure takes offset and gain from (docs/info.md: well inside the code range, so that averaging "
                 "and dither there never clip at code 0 or 255); after removing it, the largest |residual| at the six "
                 "other inputs (calerr; the end inputs 2 and 253, extrapolated, included) is at most 0.5 LSB. In it: "
                 "the sampling pedestal's nonlinear part, the C-DAC's weight errors (its extracted fringe "
                 "post-layout) and the kickback the strobes leave on the top plate. Not in it, by construction: the "
                 "comparator's decisions (its threshold, the threshold's variation from decision to decision, a "
                 "wrong bit decision: the codes are checked by s4, s9, s16 and s17), capacitor mismatch (nominal "
                 "capacitors: the package's ana_cdac8 mismatch / ENOB results apply), and the accuracy of the "
                 "calibration on the bench (it needs sub-LSB end points). Uncalibrated, s4 bounds the code error at 2 "
                 "LSB over the same corners, s18 the end-to-end gain error (gain_pct, +0.68 % post-layout at tt 27 C, "
                 "0.58 % of it ana_cdac8's own top-plate parasitic) and s19 the uncalibrated analog error (eamax). "
                 "Post-layout it is checked at tt 27 C (README: the corner runs of the extracted tile)",
         "spec": {"measure": "calerr", "max": 0.5, "testbench": "tb_tt_sar8_dc", "corners": corners, "temps": temps}},
        {"id": "s4", "kind": "spec",
         "text": "DC transfer over corners (tt / ss / ff x -40 / 27 / 125 C), same test, uncalibrated: largest |code - "
                 "round(VIN / LSB - 0.5)| at most 2 LSB (offset + gain + INL + the comparator's threshold; the code "
                 "metric is quantised: inputs at code centres read 2 from 1.5 LSB of transfer error on). This is "
                 "what the tile does without the two-point calibration of s3",
         "spec": {"measure": "errmax", "max": 2.0, "testbench": "tb_tt_sar8_dc", "corners": corners, "temps": temps}},
        {"id": "s5", "kind": "spec",
         "text": "Input range: VIN 0 .. VREFP (1.8 V): VIN = 17.6 mV gives a code of at most 3 and VIN = 1.7824 V a "
                 "code of at least 252 (no code saturation inside the range)",
         "spec": {"measure": "range_ok", "min": 1, "testbench": "tb_tt_sar8_dc"}},
        {"id": "s6", "kind": "spec",
         "text": "VREFP droop at the strobe after the MSB decision (worst case: VIN near 0, the MSB trial switches "
                 "the 128 units back): VREFP inside the tile within 0.5 LSB (3.5 mV) of its settled value at the "
                 "falling clk edge of the bit-6 trial, with the TT pin model and the sar_decap on ua[1]",
         "spec": {"measure": "vref_err", "max": 3.5e-3, "testbench": "tb_tt_sar8_vref"}},
        {"id": "s7", "kind": "spec",
         "text": "VREFP droop at the strobe over corners (tt / ss / ff x -40 / 125 C) within 0.5 LSB",
         "spec": {"measure": "vref_err", "max": 3.5e-3, "testbench": "tb_tt_sar8_vref", "corners": corners,
                  "temps": [-40, 125]}},
        {"id": "s8", "kind": "spec",
         "text": "Differential nonlinearity from the code-transition sweep (tb_tt_sar8_ramp: VIN over codes 123 .. 134 "
                 "around the major carry, 1 conversion per 0.25 LSB; code widths of 124 .. 132): |DNL| at most "
                 "0.5 LSB, no missing code. Resolution 0.25 LSB (a width of 4 steps reads as DNL 0, so a pass means "
                 "|DNL| < 0.25 .. 0.5); tt 27 C only, nominal capacitors (no mismatch: the package's ana_cdac8 "
                 "mismatch / ENOB results apply to the real C-DAC)",
         "spec": {"measure": "dnlmax", "max": 0.5, "testbench": "tb_tt_sar8_ramp"}},
        {"id": "s9", "kind": "spec",
         "text": "Integral nonlinearity estimate from the DC codes at tt 27 C: the code errors after removing the "
                 "end-point line through the quantised codes of the lowest and highest test inputs (the code error a "
                 "two-point calibration on single conversions leaves), at most 1 LSB. Kept beside s3 because it is "
                 "the one DC check on the whole chain as the output shows it, the comparator's threshold and its "
                 "decision-to-decision variation included, which s3's top-plate measure leaves out. Coarse: 8 "
                 "single conversions at code centres, so up to about 1 LSB of it can be quantisation (each code's own "
                 "rounding plus the end codes' rounding, which tilts the line); s3 is the quantisation-free figure, "
                 "s16 the same estimate over corners and s17 the quantisation-free check on the decisions",
         "spec": {"measure": "inlmax", "max": 1.0, "testbench": "tb_tt_sar8_dc"}},
        {"id": "s10", "kind": "spec",
         "text": "Supply current from VDPWR at clk = 10 MHz, continuous conversion, at most 200 uA (tt 27 C)",
         "spec": {"measure": "iddabs", "max": 2.0e-4, "testbench": "tb_tt_sar8_dc"}},
        {"id": "s11", "kind": "spec",
         "text": "Testbench sanity: VCM at the tile pin before the first conversion within 2 mV of 0.9 V (catches a "
                 "lost diode_2 model override, see the README: VCM would sit near 0.47 V)",
         "spec": {"measure": "vcm0_err", "max": 2.0e-3, "testbench": "tb_tt_sar8_dc"}},
        {"id": "s12", "kind": "spec",
         "text": f"Sampling error: the top plate 5 ns after SAMPLE falls minus the source voltage, over the 8 DC inputs: "
                 f"spread (largest - smallest; the VIN-dependent part, a gain error) at most 0.75 LSB "
                 f"({0.75 * lsb_mv:.2f} mV) with the TT pin model, over tt / ss / ff x -40 / 27 / 125 C",
         "spec": {"measure": "ped_spread", "max": round(0.75 * lsb_mv * 1e-3, 6), "testbench": "tb_tt_sar8_dc",
                  "corners": corners, "temps": temps}},
        {"id": "s13", "kind": "spec",
         "text": "VIN pin kick: when sampling starts, the C-DAC's 5.1 pF and the bootstrap circuit draw charge "
                 "through the 500 Ohm mux. The VIN tile pin stays above -0.3 V (no forward-biased junction) in every "
                 "conversion after the first one after reset (the first starts from the reset code 0x00 and is "
                 "reported, not specified: vin_min0)",
         "spec": {"measure": "vin_min", "min": -0.3, "testbench": "tb_tt_sar8_dc"}},
        {"id": "s14", "kind": "spec",
         "text": "Average VREFP current at most 6.4 uA (tt 27 C, continuous conversion): its DC drop over the pin "
                 "path's 550 Ohm stays under 0.5 LSB (3.5 mV) of gain error",
         "spec": {"measure": "irefabs", "max": 6.4e-6, "testbench": "tb_tt_sar8_dc"}},
        {"id": "s15", "kind": "spec",
         "text": "Control: with ena low (ui_in[0] high) no conversion starts (busy and sample stay low); with ena high "
                 "the first code is right (+-1); rst_n low in mid-conversion clears busy and the code at once; after "
                 "its release the next code is right (+-1) (tb_tt_sar8_ctl)",
         "spec": {"measure": "ctl_ok", "min": 1, "testbench": "tb_tt_sar8_ctl"}},
        {"id": "s16", "kind": "spec",
         "text": "The INL estimate of s9 (inlmax: the DC codes after the end-point line through the quantised end "
                 "codes) over tt / ss / ff x -40 / 27 / 125 C: at most 1.5 LSB. The calibrated check on the codes "
                 "themselves at every corner: up to about 1 LSB of it is quantisation (s9), so 1.5 LSB leaves 0.5 LSB "
                 "for the analog residual (s3) plus the comparator's threshold variation; a wrong bit decision larger "
                 "than that shows here",
         "spec": {"measure": "inlmax", "max": 1.5, "testbench": "tb_tt_sar8_dc", "corners": corners, "temps": temps}},
        {"id": "s17", "kind": "spec",
         "text": "Comparator decisions consistent with the analog input, quantisation-free, over tt / ss / ff x -40 / "
                 "27 / 125 C (tb_tt_sar8_dc, the 8 DC conversions): with x the input each conversion effectively "
                 "resolves (s3), w = x - code lies in [th, th + 1) for every conversion when the comparator decides "
                 "every bit at one common threshold th (code = floor(x - th)). The window max w - min w over the 8 "
                 "conversions (cwin) is at most 1.25 LSB: 1 LSB of code width plus 0.25 LSB (1.76 mV) for the "
                 "threshold's variation from decision to decision (kickback, the residue's history). A wrong bit "
                 "decision beyond that, at any of the 8 bits of a conversion, widens the window by its size. It is "
                 "the check on what s3 leaves out; it sees an inconsistency only where a test input sits near a "
                 "decision boundary, so it is a lower bound on the variation, not a measurement of it",
         "spec": {"measure": "cwin", "max": 1.25, "testbench": "tb_tt_sar8_dc", "corners": corners, "temps": temps}},
        {"id": "s18", "kind": "spec",
         "text": "End-to-end gain error, uncalibrated, over tt / ss / ff x -40 / 27 / 125 C: gain_pct = 100 (ea7 - ea0) "
                 "/ 251 (s3's analog error at the inputs at codes 253 and 2) within +-1.5 %. It bounds the gain the "
                 "bench calibration has to correct: +0.04 % in the schematic and +0.68 % post-layout at tt 27 C, most "
                 "of it the C-DAC's own top-plate parasitic; a regression there (more parasitic) shows here and not "
                 "in s3, which calibrates it out",
         "spec": {"measure": "gain_pct", "min": -1.5, "max": 1.5, "testbench": "tb_tt_sar8_dc", "corners": corners,
                  "temps": temps}},
        {"id": "s19", "kind": "spec",
         "text": "Uncalibrated analog DC error (offset + gain + INL, without the comparator's threshold) over tt / ss / "
                 "ff x -40 / 27 / 125 C: eamax = max |ea0 .. ea7| (s3) at most 1.5 LSB. With s18 it bounds the "
                 "offset the bench calibration takes out (largest at code 2 post-layout: -1.08 LSB at tt 27 C, C "
                 "extraction)",
         "spec": {"measure": "eamax", "max": 1.5, "testbench": "tb_tt_sar8_dc", "corners": corners, "temps": temps}},
        {"id": "x1", "kind": "context",
         "text": "TT analog pin model in every tile testbench (tinytapeout.com/specs/analog: < 500 Ohm, < 5 pF from "
                 "pad to ua[]): ideal source, 50 Ohm, 4.5 pF at the pad, 500 Ohm, 0.5 pF at the tile pin. Most of the "
                 "capacitance on the pad side is the pessimistic split for the sampling switch: its charge has to "
                 "cross the 500 Ohm."},
        {"id": "x2", "kind": "context",
         "text": "Layout (phase 2): scripts/build_tt_sar8.py draws the tile through Undine's HTTP API on the phase-1 "
                 "floorplan (placement and route plan of scripts/floorplan_tt_sar8.py), with the real sar_decap strips "
                 "(17.1 x 107.9 um). Sign-off for tt-sky130-analog: KLayout DRC decks, Magic DRC, Magic antenna (the "
                 "INN diode protects the 11.3 um of met2 from the diode to INN; TOP reaches INP over 35.4 um of met2), "
                 "KLayout LVS, Magic + Netgen LVS (both compare the diode_2 as a physical cell, without its device: its "
                 "connection to ua[0] is checked in the Magic extraction, README). Post-layout specs run with "
                 "extracted: soc_tt_sar/tt_sar8 and options maxstep 0.05n; the tile testbenches define "
                 "sky130_fd_pr__diode_pw2nd_05v5 ahead of the model library as a real junction diode on a copy of the "
                 "PDK model with rs = 0, because the PDK model's series resistance on the 0.43 um2 junction stalls the "
                 "post-layout transient (DIODE_HDR in scripts/gen_tt_sar8_cells.py)."},
        {"id": "x3", "kind": "context",
         "text": "tb_tt_sar8_ramp_carry (no spec names it; it backs s8): the ramp testbench cut to the major carry, "
                 "11 conversions over VIN = 126.75 .. 129.25 LSB in 0.25 LSB steps, measuring the widths of codes "
                 "127 and 128 (w127, w128, dnlmax over those two). It exists for post-layout runs: a quick check of "
                 "the carry (about 1.5 h on the C-extracted tile against about 6.5 h for the full 45-conversion "
                 "ramp) and the schematic reference beside it. s8 itself is judged on tb_tt_sar8_ramp."},
    ]
    return {
        "version": 1,
        "notes": (
            "tt_um_kadomoto_sar8: an 8-bit SAR ADC as a Tiny Tapeout 1x2 analog tile (1.8 V template, 3 analog pins). "
            "ana_cdac8 (MIM C-DAC, bootstrapped top-plate sampling) + ana_comp_strongarm (StrongARM with NOR SR "
            "latch) + dig_sar_ctrl (hardened SAR controller) + tt_sar8_glue (TT-facing standard-cell glue macro) + "
            "two sar_decap (VREFP, VCM) + a diode_2 on ua[0] (placed at the comparator's INN, critique P3).\n"
            "Pins: ua[2] = VIN (0 .. VREFP), ua[1] = VREFP (1.8 V nominal, decoupled on chip), ua[0] = VCM "
            "(VREFP / 2 = 0.9 V, comparator INN, decoupled on chip, antenna diode). VREFN is tied to VGND at the "
            "CDAC. clk = conversion clock, 10 MHz nominal (the specified operating point, critique P4); rst_n; "
            "ui_in[0] = start (held high: continuous conversion; gated by ena). uo_out[7:0] = dout (plain binary, "
            "updated with done), uio_out[0] = done, [1] = busy, [2] = sample, [3] = cmp (monitors), uio_oe[3:0] = 1, "
            "uio_oe[7:4] = 0, uio_out[7:4] = 0. ui_in[7:1] and uio_in are unused (no ports: LVS sees labelled pins "
            "only).\n"
            "Sequence (dig_sar_ctrl, SAMPLE_CYCLES = 2): 2 clocks of sampling with D = 1000_0000, then 8 bit cycles, "
            "MSB first; the comparator strobes on clk's falling edge (cmp_clk = ~clk, from the glue), the controller "
            "samples cmp on the rising edge. One conversion = 10 clocks = 1 us at 10 MHz (1 MS/s).\n"
            "Testbenches model each analog pin with the TT pin model (x1); dig_sar_ctrl and the glue are simulated at "
            "transistor level (their gate-level schematics as sky130_fd_sc_hd SPICE).\n"
            "DC error budget (README, DC accuracy and the post-layout attribution), uncalibrated: a VIN-dependent "
            "sampling pedestal (charge injection of the bootstrapped switch through the 500 Ohm source impedance: "
            "nearly linear in VIN, so mostly gain error); post-layout a +0.68 % gain error, 0.58 % of it from "
            "ana_cdac8's own 25.7 fF top plate to ground (a read-only package cell), -1.08 LSB of analog error at "
            "code 2 (C extraction; -1.18 LSB RC); plus the comparator's in-situ threshold of about +2 .. +4 mV "
            "(0.3 .. 0.5 LSB: its kickback on the floating top plate against the decoupled VCM). Uncalibrated that "
            "is 1 LSB of code error in the schematic and 1 .. 2 LSB post-layout (s4: at most 2 LSB). Offset and gain "
            "depend on the pin impedance, so the tile is specified with a two-point calibration (decision of "
            "2026-12-06: re-spec s3 rather than change ana_cdac8): the bench takes offset and gain from two inputs "
            "at codes 17 and 240 with the real source (docs/info.md), and what is left is the C-DAC's weight error, "
            "0.04 LSB in the schematic and 0.17 LSB post-layout (s3, limit 0.5 LSB), plus the comparator threshold's "
            "variation from decision to decision (s17 bounds it at 0.25 LSB; the runs show at least 0.02 .. 0.04 LSB "
            "where an input sits near a boundary). The threshold's +2 .. +4 mV itself moves mostly with the pin "
            "impedance, between source variants; it is an offset and calibrated out with the rest."),
        "ports": {
            "clk": {"kind": "clock", "side": "N"}, "rst_n": {"kind": "signal_in", "side": "N"},
            "ena": {"kind": "signal_in", "side": "N"}, "ui_in[0]": {"kind": "signal_in", "side": "N"},
            **{p: {"kind": "signal_out", "side": "N"} for p in T_OUT},
            "ua[0]": {"kind": "bias_in", "side": "S"}, "ua[1]": {"kind": "bias_in", "side": "S"},
            "ua[2]": {"kind": "signal_in", "side": "S"},
            "VDPWR": {"kind": "supply"}, "VGND": {"kind": "ground"}},
        "supplies": {"VDPWR": "supply", "VGND": "ground"},
        "items": items,
    }


def tb_glue(L: Lib) -> None:
    """tt_sar8_glue alone at transistor level: 8 input vectors of 50 ns (every function of the glue: the strobe
    inversion, the clock / reset buffers, the start gate's truth table, the 12 output buffers, the 12 ties), every
    output checked against its expected level at the end of each vector; delays of the strobe and an output buffer."""
    name = "tb_tt_sar8_glue"
    t = L.target(name)
    sch = Sch(t)
    ins = {"clk": 0, "rst_n": 1, "ena": 2, "ui_in0": 3, "done": 5, "busy": 6, "sample": 7, "cmp": 8}
    conns = {p: p for p in G_TT_IN + G_CORE_IN + G_CORE_OUT + G_TT_OUT}
    conns.update({"VPWR": "VPWR", "VGND": "0"})
    sch.inst(f"{L.lib}/{L.glue}/{L.glue}.sym", "x_glue", 0, 0, conns)
    sch.inst("devices/vsource.sym", "Vdd", 600, 0, {"p": "VPWR", "m": "0"}, value="1.8", savecurrent="false")

    def pwl(bits: list[int]) -> str:
        pts = [f"0 {1.8 * bits[0]:.1f}"]
        for k in range(1, len(bits)):
            tk = k * GLUE_PHASE * 1e9
            pts += [f"{tk:.1f}n {1.8 * bits[k - 1]:.1f}", f"{tk + 0.2:.1f}n {1.8 * bits[k]:.1f}"]
        return "PWL(" + " ".join(pts) + ")"

    srcs = {p: [v[i] for v in GLUE_VECTORS] for p, i in ins.items()}
    srcs.update({f"dout{b}": [(v[4] >> b) & 1 for v in GLUE_VECTORS] for b in range(8)})
    for j, (p, bits) in enumerate(srcs.items()):
        sch.inst("devices/vsource.sym", f"V{p}", 900 + 150 * (j % 8), 300 * (j // 8), {"p": p, "m": "0"},
                 value=pwl(bits), savecurrent="false")
    for j, p in enumerate(G_CORE_OUT):           # the core side: a comparator clock input / a macro pin + route
        sch.inst("devices/capa.sym", f"C{p}", 900 + 150 * j, 900, {"p": p, "m": "0"}, value="50f", m=1)
    for j, p in enumerate(G_TT_OUT):
        sch.inst("devices/capa.sym", f"C{p}", 900 + 150 * (j % 12), 1200 + 300 * (j // 12), {"p": p, "m": "0"},
                 value=GLUE_UO_LOAD, m=1)
    stop = len(GLUE_VECTORS) * GLUE_PHASE
    meas = [f"* {len(GLUE_VECTORS)} input vectors of {GLUE_PHASE * 1e9:.0f} ns; each output is checked 2 ns before the "
            "end of each vector (bad = number of wrong levels, 0.5 V / 1.3 V thresholds)",
            f".tran 0.02n {stop * 1e9:.0f}n",
            *STDCELLS]
    bad = []
    for k, v in enumerate(GLUE_VECTORS):
        tk = (k + 1) * GLUE_PHASE - 2e-9
        for p, lvl in glue_expect(v).items():
            m = f"v_{p}_{k}"
            meas.append(f".meas tran {m} FIND v({p}) AT={tk * 1e9:.1f}n")
            bad.append(f"({m}<1.3)" if lvl else f"({m}>0.5)")
    # .meas param expressions get long: sum in chunks
    chunks = [bad[i:i + 24] for i in range(0, len(bad), 24)]
    for j, ch in enumerate(chunks):
        meas.append(f".meas tran bad{j} param='" + "+".join(ch) + "'")
    meas.append(".meas tran bad param='" + "+".join(f"bad{j}" for j in range(len(chunks))) + "'")
    meas += [
        # clk rises at 50 ns (vector 0 -> 1): cmp_clk falls, ctrl_clk rises
        ".meas tran t_cmpclk TRIG v(clk) VAL=0.9 RISE=1 TARG v(cmp_clk) VAL=0.9 FALL=1",
        ".meas tran t_ctrlclk TRIG v(clk) VAL=0.9 RISE=1 TARG v(ctrl_clk) VAL=0.9 RISE=1",
        # the strobe's skew against the controller clock edge it complements (the falling clk edge at 100 ns)
        ".meas tran t_cmpclk_r TRIG v(clk) VAL=0.9 FALL=1 TARG v(cmp_clk) VAL=0.9 RISE=1",
        # an output buffer into its TT load: dout0 rises at 50 ns
        ".meas tran t_uo TRIG v(dout0) VAL=0.9 RISE=1 TARG v(uo_out0) VAL=0.9 RISE=1",
        ".meas tran t_start TRIG v(ena) VAL=0.9 RISE=2 TARG v(ctrl_start) VAL=0.9 RISE=1",
        ".meas tran tpd_max param='max(max(t_cmpclk,t_cmpclk_r),max(t_ctrlclk,t_start))'",
        f".meas tran idd AVG i(Vdd) FROM=0 TO={stop * 1e9:.0f}n",
    ]
    sch.inst("devices/code_shown.sym", "s1", 0, 2000, {}, only_toplevel="false", value="\n".join(meas))
    sch.write(f"{name}: tt_sar8_glue logic and delays at transistor level (written by libs/soc_tt_sar/cells.py)")


def tb_decap(L: Lib) -> None:
    name = "tb_sar_decap"
    t = L.target(name)
    sch = Sch(t)
    for i, (bias, node) in enumerate((("1.8", "c18"), ("0.9", "c09"))):
        x = 900 * i
        sch.inst(f"{L.lib}/{L.decap}/{L.decap}.sym", f"x_{node}", x, 0, {"C": node, "VSS": "0"})
        sch.inst("devices/vsource.sym", f"V{node}", x + 300, 0, {"p": f"b{node}", "m": "0"}, value=bias,
                 savecurrent="false")
        sch.inst("devices/res.sym", f"R{node}", x + 300, 300, {"P": f"b{node}", "M": node}, value="1G", m=1)
        sch.inst("devices/isource.sym", f"I{node}", x + 600, 0, {"p": "0", "m": node}, value="0 AC 1")
    meas = ["* sar_decap biased at 1.8 V and 0.9 V through 1 GOhm, driven by a 1 A AC current: v(node) = Z(f)",
            "* C = -1 / (2 pi f Im Z) at 1 MHz, ESR = Re Z at 10 MHz",
            ".ac dec 20 100k 100Meg",
            ".meas ac zi18 FIND vi(c18) AT=1Meg",
            ".meas ac zi09 FIND vi(c09) AT=1Meg",
            ".meas ac cap18 param='-1/(2*3.14159265*1e6*zi18)'",
            ".meas ac cap09 param='-1/(2*3.14159265*1e6*zi09)'",
            "* (Re Z at 10 MHz: the quasi-static model shows only the junction / contact part, not the channel)",
            ".meas ac esr_ac18 FIND vr(c18) AT=10Meg",
            ".meas ac esr_ac09 FIND vr(c09) AT=10Meg"]
    sch.inst("devices/code_shown.sym", "s1", 0, 800, {}, only_toplevel="false", value="\n".join(meas))
    sch.write(f"{name}: sar_decap capacitance and ESR (written by libs/soc_tt_sar/cells.py)")
    name = "tb_sar_decap_esr"
    t = L.target(name)
    sch = Sch(t)
    for i, (vg, node) in enumerate((("1.8", "18"), ("0.9", "09"))):
        x = 700 * i
        sch.inst("sky130_fd_pr/nfet_01v8.sym", f"XM{node}", x, 0, {"D": f"d{node}", "G": f"g{node}", "S": "0", "B": "0"},
                 **nfet_props(DECAP_MOS["W"], DECAP_MOS["L"], DECAP_MOS["nf"], DECAP_MOS["mult"]))
        sch.inst("devices/vsource.sym", f"Vg{node}", x + 250, 0, {"p": f"g{node}", "m": "0"}, value=vg,
                 savecurrent="false")
        sch.inst("devices/vsource.sym", f"Vi{node}", x + 450, 0, {"p": "d", "m": f"d{node}"}, value="0",
                 savecurrent="false")
    sch.inst("devices/vsource.sym", "Vd", 1500, 0, {"p": "d", "m": "0"}, value="0.01", savecurrent="false")
    meas = ["* the channel of sar_decap's nfet (same W / L / nf as the cell) at Vgs = 1.8 V and 0.9 V, Vds = 10 mV:",
            "* R_channel = Vds / Id; a gate capacitor fed from source and drain has ESR = R_channel / 12",
            ".dc Vd 0.005 0.015 0.005",
            ".meas dc id18 FIND i(Vi18) AT=0.01",
            ".meas dc id09 FIND i(Vi09) AT=0.01",
            ".meas dc esr18 param='0.01/abs(id18)/12'",
            ".meas dc esr09 param='0.01/abs(id09)/12'"]
    sch.inst("devices/code_shown.sym", "s1", 0, 800, {}, only_toplevel="false", value="\n".join(meas))
    sch.write(f"{name}: sar_decap channel resistance (ESR of the MOS part) (written by libs/soc_tt_sar/cells.py)")


# ------------------------------------------------------------------------------------------------ ADC testbenches
# benches.py at N = 8: the tile's DC, VREFP, ramp and control benches (tb_tt_sar8_*)

DC_CODES = [2, 17, 64, 100, 128, 192, 240, 253]
CAL_CODES = (17, 240)    # the two calibration inputs (s3 and docs/info.md): test inputs well inside the code range


def adc(L: Lib) -> "B.Adc":
    return B.Adc(tile_sym=f"{L.lib}/{L.top}/{L.top}.sym", n_bits=8)


def tb_dc(L: Lib) -> None:
    name = "tb_tt_sar8_dc"
    sch = Sch(L.target(name))
    adc(L).dc(sch, DC_CODES, CAL_CODES)
    sch.write(f"{name}: tt_sar8 DC conversions at tt 27 C (8 codes 2 .. 253), clk 10 MHz, 500 Ohm analog pins "
              f"(written by {TB_GENERATOR})")


def tb_vref(L: Lib) -> None:
    name = "tb_tt_sar8_vref"
    sch = Sch(L.target(name))
    adc(L).vref(sch)
    sch.write(f"{name}: tt_sar8 VREFP droop / recovery after the MSB decision, 500 Ohm pin + sar_decap "
              f"(written by {TB_GENERATOR})")


def tb_ramp(L: Lib, lo: float = 123.0, hi: float = 134.0, per_lsb: int = 4, name: str = "tb_tt_sar8_ramp",
            codes: list[int] | None = None) -> None:
    sch = Sch(L.target(name))
    adc(L).ramp(sch, lo, hi, per_lsb, codes)
    sch.write(f"{name}: tt_sar8 code-transition sweep (DNL) around the major carry (written by {TB_GENERATOR})")


def tb_ramp_carry(L: Lib) -> None:
    """Post-layout DNL at the major carry only, as a quick check (about 1.5 h on the C-extracted tile; the full
    45-conversion ramp takes about 4.6 h there and needs time_limit_s above the 14400 s default, at most 43200 s);
    11 conversions, VIN 126.75 .. 129.25 LSB in 0.25 LSB steps, the widths of codes 127 and 128."""
    tb_ramp(L, lo=126.75, hi=129.25, name="tb_tt_sar8_ramp_carry", codes=[127, 128])


def tb_ctl(L: Lib) -> None:
    name = "tb_tt_sar8_ctl"
    sch = Sch(L.target(name))
    adc(L).ctl(sch, 100)
    sch.write(f"{name}: tt_sar8 ena gating, reset and recovery (written by {TB_GENERATOR})")


STEPS = {"glue": "glue", "decap": "decap", "top": "top", "dc": "tb_dc", "vref": "tb_vref", "ramp": "tb_ramp",
         "ramp_carry": "tb_ramp_carry", "glue_tb": "tb_glue", "ctl": "tb_ctl", "decap_tb": "tb_decap"}
TB = ["decap_tb", "dc", "vref", "ramp", "ramp_carry", "glue_tb", "ctl"]


def run(L: Lib, cells: list[str]) -> list[str]:
    """Writes (or with L.check compares) the cells named; returns the differences found (check)."""
    todo = []
    for c in cells:
        todo += TB if c == "tb" else [c]
    if "intent" in todo and "top" not in todo:
        write_intent(L.target(L.top), L.top, top_intent(L))
        todo.remove("intent")
    g = globals()
    for c in [x for x in ("glue", "decap", "top", *TB) if x in todo]:   # symbols before the schematics placing them
        g[STEPS[c]](L)
    bad = [c for c in todo if c not in STEPS and c != "intent"]
    if bad:
        raise SystemExit(f"--cells {','.join(bad)}: one of glue, decap, top, tb, intent, {', '.join(TB)}")
    return L.diffs


def write_all(project_dir: Path, tile_yaml: Path, cells: str = "glue,decap,top,tb") -> list[str]:
    """For a hook (blocks(ctx) of a derived library): the cells into project_dir (ctx.work) from tile_yaml's names."""
    return run(Lib.from_tile(tile_yaml, project_dir=project_dir), cells.split(","))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--tile", default=str(HERE / "tile.yaml"), help="the tile.yaml whose names to use")
    ap.add_argument("--cells", default="glue,decap,top,tb")
    ap.add_argument("--check", action="store_true", help="write nothing; list the files that differ (exit 1)")
    ap.add_argument("--reseed", action="store_true", help="rewrite the intents too (they are seeded once otherwise)")
    ap.add_argument("--notes", action="store_true", help="also rewrite schematics whose only difference is the note line")
    ap.add_argument("--out", help="the folder to write into (default the tile's project)")
    a = ap.parse_args()
    L = Lib.from_tile(Path(a.tile), project_dir=Path(a.out) if a.out else None, check=a.check, reseed=a.reseed,
                      notes=a.notes)
    diffs = run(L, a.cells.split(","))
    if L.note_only:
        print(f"{len(L.note_only)} schematic(s) differ in the note line only ("
              + ("not failing" if a.check else "kept; --notes rewrites them") + "): " + ", ".join(L.note_only))
    if a.check:
        for d in diffs:
            print(d)
        print(f"{len(diffs)} file(s) differ" if diffs else "every file is what cells.py draws")
        return 1 if diffs else 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
