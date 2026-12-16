"""floorplan_tt_sar8: floorplan study of the tt_sar8 tile (TT 1x2 vs 2x2), from the real macro geometry.

Phase 1 of example A (plan 02-design.md A, corrected by 03-critique P1 / P2 / P4 / C.2). Nothing is drawn into the
library: the script places the real layouts (ana_cdac8 R90, ana_comp_strongarm mirrored, dig_sar_ctrl, the hardened
tt_sar8_glue, two sar_decap areas) in a scratch KLayout layout, draws a global route PLAN for every inter-block net
(centre-line boxes with their width, via pads at each layer change; power buses included), and checks it:

1. placement: every block inside the die, off the TT pins and the power stripes, no two blocks overlapping;
2. area budget: block areas against the die, the decap area against what sar_decap needs per node;
3. pin sides: each planned connection leaves its block through the edge that faces its partner (the outward normal
   of the pin's edge points toward the other end) -- the critique's P1 (VIN) / P2 (top channel) tests;
4. TT pins: the glue's N-edge met4 pins (from its LibreLane LEF / layout) sit on the TT pin centres;
5. routing: per metal layer, each net's planned metal must keep the layer's spacing from every other net's metal and
   from every block's own metal (real shapes of the macro, not its bbox; only the pin polygons of the same net may be
   touched). This is the channel-capacity check made exact: a track that does not fit shows up as a conflict;
6. channel use: per named channel and layer, the share of its area the plan uses.

Writes <out>/floorplan.gds (blocks + plan), <out>/floorplan.json (every check and number) and <out>/floorplan.png.

    kpy investigations/floorplan_tt_sar8.py --out tapeout/ttlib/tt_sar8-floorplan

(from the project directory in Undine's Python environment: kit/README.md, "Running the kit").
"""
from __future__ import annotations

import argparse
import json
import sys
from dataclasses import dataclass
from pathlib import Path

import klayout.db as kdb

HERE = Path(__file__).resolve().parent                     # investigations/
sys.path[:0] = [str(HERE.parent)]                          # the project checkout (kit)
from kit import env as kenv  # noqa: E402

# ------------------------------------------------------------------------------------------------ geometry helpers
# snap, Xf and cell_pins (with LAYERS and _poly_um): verbatim from the phase-1 scripts/ttlib.py, so the study does
# not depend on it

GRID = 0.005


def snap(v: float) -> float:
    return round(round(v / GRID) * GRID, 3)


@dataclass(frozen=True)
class Xf:
    """KLayout's simple transformation: mirror at the x axis first (y -> -y), then `rot` quarter turns counter-clockwise,
    then the displacement (um). Xf(2, True) is a mirror at the y axis (x -> -x)."""
    rot: int = 0
    mirror: bool = False
    x: float = 0.0
    y: float = 0.0

    def pt(self, px: float, py: float) -> tuple[float, float]:
        if self.mirror:
            py = -py
        for _ in range(self.rot & 3):
            px, py = -py, px
        return snap(px + self.x), snap(py + self.y)

    def box(self, b) -> tuple[float, float, float, float]:
        (ax, ay), (bx, by) = self.pt(b[0], b[1]), self.pt(b[2], b[3])
        return min(ax, bx), min(ay, by), max(ax, bx), max(ay, by)


LAYERS = {   # name: (drawing, label, pin) source layers of sky130
    "li": ("67/20", "67/5", "67/16"), "met1": ("68/20", "68/5", "68/16"), "met2": ("69/20", "69/5", "69/16"),
    "met3": ("70/20", "70/5", "70/16"), "met4": ("71/20", "71/5", "71/16"), "prb": ("235/4", None, None),
}


def _poly_um(p: kdb.Polygon, dbu: float) -> kdb.DPolygon:
    return kdb.DPolygon(p).transformed(kdb.DCplxTrans(dbu))


def cell_pins(layout: kdb.Layout, cell: kdb.Cell) -> dict[str, list[tuple]]:
    """{label: [(metal, pin box um, label point um, drawing polygon um, kind)]} of the cell's own labels (texts on the
    xx/5 label AND the xx/16 pin purpose). The pin box is the pin-purpose shape (xx/16) under the label when the cell
    has one (kind "pin": a LibreLane macro's edge pins and straps), else the bbox of the merged drawing polygon the
    label sits on (kind "drawing": a hand-drawn cell such as ana_schmitt, or a standard cell; that polygon may be a
    whole route or rail, so use the label point or Inst.solid_pt there, not its centre). The drawing polygon is kept
    for Inst.solid_pt."""
    out: dict[str, list] = {}
    dbu = layout.dbu
    for metal, (drw, lab, pin) in LAYERS.items():
        if lab is None:
            continue
        li_d = layout.find_layer(*map(int, drw.split("/")))
        if li_d is None:
            continue
        li_p = layout.find_layer(*map(int, pin.split("/")))
        polys = list(kdb.Region(cell.begin_shapes_rec(li_d)).merged().each())
        pins = [s.bbox() for s in cell.shapes(li_p).each() if not s.is_text()] if li_p is not None else []
        seen = set()
        for tl in (lab, pin):
            li_t = layout.find_layer(*map(int, tl.split("/")))
            if li_t is None:
                continue
            for s in cell.shapes(li_t).each():
                if not s.is_text():
                    continue
                pt = kdb.Point(s.text.x, s.text.y)
                if (s.text.string, metal, pt.x, pt.y) in seen:
                    continue
                seen.add((s.text.string, metal, pt.x, pt.y))
                poly = next((p for p in polys if p.inside(pt)), None)
                if poly is None:
                    continue
                pb = next((b for b in pins if b.contains(pt)), None)
                b, kind = (pb, "pin") if pb is not None else (poly.bbox(), "drawing")
                out.setdefault(s.text.string, []).append(
                    (metal, (round(b.left * dbu, 3), round(b.bottom * dbu, 3), round(b.right * dbu, 3), round(b.top * dbu, 3)),
                     (round(pt.x * dbu, 3), round(pt.y * dbu, 3)), _poly_um(poly, dbu), kind))
    return out

PROJECT = kenv.PROJECT_DIR
DEPS = PROJECT / ".undine" / "deps"
LIB = PROJECT / "libs" / "soc_tt_sar"
METAL = {"met1": (68, 20), "met2": (69, 20), "met3": (70, 20), "met4": (71, 20)}
SPACE = {"met1": 0.14, "met2": 0.14, "met3": 0.30, "met4": 0.30}
WMIN = {"met1": 0.14, "met2": 0.14, "met3": 0.30, "met4": 0.30}
PITCH = {"met1": 0.34, "met2": 0.46, "met3": 0.68, "met4": 0.92}
ORDER = ["met1", "met2", "met3", "met4"]
PAD = {"met1": 0.32, "met2": 0.32, "met3": 0.40, "met4": 0.40}     # via landing pads (square), um
DBU = 0.001

# sar_decap's geometry comes from libs/soc_tt_sar/cells.py (DECAP_MOS / DECAP_MIM); decap_fit checks that it fits the
# decap strip with rule-based pitches (an area-only budget does not show that a 16.6 um wide strip holds only one
# column of MIMs)
import importlib.util  # noqa: E402

_spec = importlib.util.spec_from_file_location("soc_tt_sar_cells", LIB / "cells.py")  # a hook file, not a package
GEN = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = GEN
_spec.loader.exec_module(GEN)

# sky130 rule-based allowances (um) for the decap footprint estimate
RING = 0.41 + 0.40            # Undine's tap ring (li1, 0.41) and its space to the devices (profile ring)
POLY_END = 0.13               # poly.8 endcap on the far side of each finger
GATE_HEAD = 0.50              # gate contact side: poly-diff space 0.075 + licon pad 0.33 + slack
DIFF_SLACK = 0.30
SD_STRIP = 0.50               # source / drain strip between fingers: licon 0.17 + 2 x 0.055 to poly + slack
MIM_EDGE = 0.50               # met3 bottom plate around capm (0.14) and margin to the strip edge
MIM_GAP = 1.50                # capm to capm (0.84) plus the plate / via margin


def decap_fit(strip_w: float, strip_h: float) -> dict:
    mos, mim = GEN.DECAP_MOS, GEN.DECAP_MIM
    wf = mos["W"] / mos["nf"]
    cols = mos.get("cols", 1)
    per_col = -(-mos["nf"] * mos["mult"] // cols)
    mos_w = 2 * RING + cols * (POLY_END + wf + GATE_HEAD + DIFF_SLACK)
    mos_h = 2 * RING + per_col * mos["L"] + (per_col + 1) * SD_STRIP
    mim_w = mim["W"] + 2 * MIM_EDGE
    mim_h = mim["MF"] * mim["L"] + (mim["MF"] - 1) * MIM_GAP + 2 * MIM_EDGE
    return {"strip_um": [strip_w, strip_h],
            "mos": {"fingers": mos["nf"] * mos["mult"], "columns": cols, "finger_w_um": round(wf, 3), "L_um": mos["L"],
                    "footprint_um": [round(mos_w, 2), round(mos_h, 2)],
                    "fits": mos_w <= strip_w and mos_h <= strip_h},
            "mim": {"count": mim["MF"], "size_um": [mim["W"], mim["L"]], "footprint_um": [round(mim_w, 2), round(mim_h, 2)],
                    "fits": mim_w <= strip_w and mim_h <= strip_h},
            "gate_um2": round(mos["W"] * mos["L"] * mos["mult"], 1), "mim_um2": round(mim["W"] * mim["L"] * mim["MF"], 1)}


def load(path: Path, cell: str) -> tuple[kdb.Layout, kdb.Cell]:
    from undine.layouts import layoutstore
    ly = kdb.Layout()
    layoutstore.read(path, ly)
    return ly, ly.cell(cell)


class Block:
    def __init__(self, name, lib_path: Path | None, cell: str | None, xf: Xf, box=None):
        self.name, self.xf = name, xf
        self.pins, self.obs, self.polys = {}, {}, {}
        if cell is None:                     # an area to be filled later (decap): a box blocking met1..met4
            self.bbox = box
            r = kdb.Region(kdb.Box(*[int(round(v / DBU)) for v in box]))
            self.obs = {m: r.dup() for m in METAL}
            self.cell = None
            return
        ly, c = load(lib_path, cell)
        self.cell = cell
        t = kdb.ICplxTrans(1.0, 90.0 * (xf.rot & 3), xf.mirror, int(round(xf.x / DBU)), int(round(xf.y / DBU)))
        bb = c.bbox().transformed(t)
        self.bbox = (bb.left * DBU, bb.bottom * DBU, bb.right * DBU, bb.top * DBU)
        for m, (l, d) in METAL.items():
            li = ly.find_layer(l, d)
            self.obs[m] = kdb.Region(c.begin_shapes_rec(li)).merged().transformed(t) if li is not None else kdb.Region()
        for name, hits in cell_pins(ly, c).items():
            for metal, pbox, pt, poly, kind in hits:
                if metal not in METAL:
                    continue
                gpoly = kdb.Region(poly.to_itype(DBU)).transformed(t)
                self.pins.setdefault(name, []).append((metal, xf.box(pbox), xf.pt(*pt), gpoly))

    def pin(self, name, metal=None):
        for h in self.pins[name]:
            if metal is None or h[0] == metal:
                return h
        raise KeyError(f"{self.name}: no pin {name} on {metal} ({sorted(self.pins)})")

    def area(self):
        b = self.bbox
        return (b[2] - b[0]) * (b[3] - b[1])


class Plan:
    """The route plan: per net and layer a Region of planned metal; per net the block pin polygons it may touch."""

    def __init__(self):
        self.metal: dict[str, dict[str, kdb.Region]] = {}
        self.allow: dict[str, dict[str, kdb.Region]] = {}
        self.length: dict[str, float] = {}
        self.ends: list[tuple] = []                          # (net, block, pin, partner point) for the side check

    def _r(self, net, m):
        return self.metal.setdefault(net, {}).setdefault(m, kdb.Region())

    def box(self, net, m, x1, y1, x2, y2):
        x1, x2 = sorted((x1, x2))
        y1, y2 = sorted((y1, y2))
        self._r(net, m).insert(kdb.Box(int(round(x1 / DBU)), int(round(y1 / DBU)), int(round(x2 / DBU)), int(round(y2 / DBU))))

    def wire(self, net, m, pts, w=None):
        w = w or WMIN[m]
        h = w / 2
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            assert ax == bx or ay == by, (net, pts)
            self.box(net, m, min(ax, bx) - h, min(ay, by) - h, max(ax, bx) + h, max(ay, by) + h)
            self.length[net] = self.length.get(net, 0.0) + abs(bx - ax) + abs(by - ay)

    def via(self, net, x, y, lo, hi, n=1):
        """A via stack lo..hi at (x, y): a landing pad on every layer it touches (n x n cuts widen the pads)."""
        for m in ORDER[ORDER.index(lo):ORDER.index(hi) + 1]:
            s = PAD[m] + (n - 1) * 0.4
            self.box(net, m, x - s / 2, y - s / 2, x + s / 2, y + s / 2)

    def touch(self, net, blk: Block, pin, metal=None):
        """The net may touch this pin's polygon (and any polygon of the block on that layer it overlaps)."""
        for h in blk.pins[pin]:
            if metal is None or h[0] == metal:
                self.allow.setdefault(net, {}).setdefault(h[0], kdb.Region()).insert(h[3])

    def touch_region(self, net, m, region):
        self.allow.setdefault(net, {}).setdefault(m, kdb.Region()).insert(region)

    def end(self, net, blk: Block, pin, toward):
        self.ends.append((net, blk, pin, toward))


def edge_side(blk: Block, pt):
    """The block edge a pin point is nearest to: N / S / E / W."""
    x0, y0, x1, y1 = blk.bbox
    d = {"W": pt[0] - x0, "E": x1 - pt[0], "S": pt[1] - y0, "N": y1 - pt[1]}
    return min(d, key=d.get), min(d.values())


DIO_X, DIO_Y = 35.6, 118.0


def build_1x2(tiles="1x2"):
    from undine.checks import tapeout
    tpl = tapeout.tt_template(tiles)
    die = (tpl["die"][0] / 1000, tpl["die"][1] / 1000)
    pins = {n: tuple(v / 1000 for v in p["rect"]) for n, p in tpl["pins"].items()}
    W, H = die
    stripes = {"VGND": (W - 7, 5.0, W - 5, H - 5), "VDPWR": (W - 4, 5.0, W - 2, H - 5)}
    B = {}
    B["cdac"] = Block("cdac", DEPS / "sky130_ana_ip", "ana_cdac8", Xf(1, False, 112.0, 5.0))
    B["cmp"] = Block("cmp", DEPS / "sky130_ana_ip", "ana_comp_strongarm", Xf(2, True, 30.0, 116.5))
    B["ctrl"] = Block("ctrl", DEPS / "sky130_dig_ip", "dig_sar_ctrl", Xf(0, False, 40.0, 116.5))
    B["glue"] = Block("glue", LIB, "tt_sar8_glue", Xf(0, False, 30.36, H - 16.32))
    B["dcap_ref"] = Block("dcap_ref", None, None, None, (118.0, 6.0, 134.6, 112.5))
    B["dcap_cm"] = Block("dcap_cm", None, None, None, (135.4, 6.0, 152.0, 112.5))
    # the VCM antenna diode at the comparator's INN (critique P3): a tap + diode_2 row in the left channel, between
    # the comparator and ctrl, VGND rail at y 118.0, beside the VCM met2 riser that ends on INN
    B["dio_tap"] = Block("dio_tap", LIB, "sky130_fd_sc_hd__tapvpwrvgnd_1", Xf(0, False, DIO_X, DIO_Y))
    B["dio"] = Block("dio", LIB, "sky130_fd_sc_hd__diode_2", Xf(0, False, DIO_X + 0.46, DIO_Y))
    return die, pins, stripes, B


def plan_1x2(die, pins, stripes, B) -> tuple[Plan, dict]:
    P = Plan()
    W, H = die
    cdac, cmp_, ctrl, glue = B["cdac"], B["cmp"], B["ctrl"], B["glue"]
    cx = lambda b: (b[0] + b[2]) / 2
    cy = lambda b: (b[1] + b[3]) / 2

    # ---- TT pins on the top edge: the glue's N pins overlap them directly (checked separately); label only
    # ---- VIN: ua[2] pad -> cdac VIN (bottom edge), met4 west, stack to met2, up into VIN
    pv = pins["ua[2]"]
    vin = cdac.pin("VIN", "met2")
    vx = snap(min(vin[1][2] - 0.5, 106.0))
    P.wire("VIN", "met4", [(cx(pv), pv[3] - 0.2), (cx(pv), 2.7), (vx, 2.7)], 0.9)
    P.via("VIN", vx, 2.7, "met2", "met4", 2)
    P.wire("VIN", "met2", [(vx, 2.7), (vx, vin[1][1] + 1.0)], 0.5)
    P.touch("VIN", cdac, "VIN")
    P.end("VIN", cdac, "VIN", (cx(pv), 0))
    # ---- dac[7:0] and sample: ctrl E pins (met3) -> east -> down -> west under ctrl (its empty bottom margin) ->
    # the dac channel x 112.6 .. 116.6 (met2) -> west into D0..D7 (met2 stubs on cdac's E edge)
    chan_x = [snap(112.70 + 0.46 * i) for i in range(9)]           # met2 tracks: D0 .. D7 innermost-first, sample
    order = [f"dac[{i}]" for i in range(8)] + ["sample"]
    # horizontal met3 tracks inside ctrl's bottom margin (y 117 .. 123.2) for the 9 lines
    hy = [snap(117.10 + 0.72 * i) for i in range(9)]
    ex = [snap(130.9 + 0.68 * i) for i in range(9)]                 # met2 risers just east of ctrl's E edge
    # assign: the line whose ctrl pin is lowest takes the innermost riser and the lowest horizontal track... the
    # tracks are nested so no two lines cross: riser i (x ex[i]) from its pin down to hy[8 - i], west to chan_x[8 - i]
    lines = sorted(order, key=lambda n: ctrl.pin(n, "met3")[2][1])  # sample (lowest), dac[0] .. dac[7]
    for i, n in enumerate(lines):
        pb = ctrl.pin(n, "met3")
        py = pb[2][1]
        k = i
        xr, yh, xc = ex[k], hy[8 - k], chan_x[8 - k]
        P.wire(n, "met3", [(pb[1][2] - 0.3, py), (xr, py)])
        P.via(n, xr, py, "met2", "met3")
        P.wire(n, "met2", [(xr, py), (xr, yh)])
        P.via(n, xr, yh, "met2", "met3")
        P.wire(n, "met3", [(xr, yh), (xc, yh)])
        P.via(n, xc, yh, "met2", "met3")
        P.touch(n, ctrl, n, "met3")
        if n == "sample":
            sm = cdac.pin("SAMPLE", "met2")
            ys = 1.45
            P.wire(n, "met2", [(xc, yh), (xc, ys)])
            P.via(n, xc, ys, "met2", "met3")
            P.wire(n, "met3", [(xc, ys), (sm[2][0], ys)])
            P.via(n, sm[2][0], ys, "met2", "met3")
            P.wire(n, "met2", [(sm[2][0], ys), (sm[2][0], sm[1][1] + 1.0)])
            P.touch(n, cdac, "SAMPLE")
            P.end(n, ctrl, n, (xr, py))
            P.end(n, cdac, "SAMPLE", (sm[2][0], ys))
        else:
            k_bit = int(n[4])
            d = cdac.pin(f"D{k_bit}", "met2")
            dy = cy(d[1])
            P.wire(n, "met2", [(xc, yh), (xc, dy), (d[1][0] + 1.0, dy)])
            P.touch(n, cdac, f"D{k_bit}")
            P.end(n, ctrl, n, (xr, py))
            P.end(n, cdac, f"D{k_bit}", (xc, dy))
    # sample also to the glue monitor input (glue S pin): branch from its riser up the right column
    # ---- dout[0..7], done, busy, sample(monitor): ctrl E pins -> east (met3) -> met2 up the right column ->
    # stack to met4 under the glue's S pins
    up = [f"dout[{i}]" for i in range(8)] + ["done", "busy"]
    gmap = {**{f"dout[{i}]": f"dout{i}" for i in range(8)}, "done": "done", "busy": "busy", "sample": "sample"}
    rx = [snap(148.9 + 0.46 * i) for i in range(11)]
    # the glue's S pins sit at x 130.18 .. 148.58 (every 1.84 um): line i rises at rx[i], at y_turn goes west/east on
    # met3 to the pin's x, then met3 -> met4 stack just under the pin
    gl_lines = ["sample"] + up
    for i, n in enumerate(gl_lines):
        gp = glue.pin(gmap[n], "met4")
        gx = cx(gp[1])
        ytop = 206.6                                                # stack to met4 below the glue power bus
        pb = ctrl.pin(n, "met3")
        sy = pb[2][1]
        yrow = snap(199.1 + 0.72 * i)
        P.wire(n, "met3", [(pb[1][2] - 0.3, sy), (rx[i], sy)])
        P.via(n, rx[i], sy, "met2", "met3")
        P.touch(n, ctrl, n, "met3")
        P.wire(n, "met2", [(rx[i], sy), (rx[i], yrow)])
        P.via(n, rx[i], yrow, "met2", "met3")
        P.wire(n, "met3", [(rx[i], yrow), (gx, yrow)])
        P.via(n, gx, yrow, "met2", "met3")
        P.wire(n, "met2", [(gx, yrow), (gx, ytop)])
        P.via(n, gx, ytop, "met2", "met4")
        P.wire(n, "met4", [(gx, ytop), (gx, gp[1][1] + 0.5)])
        P.touch(n, glue, gmap[n], "met4")
        P.end(n, glue, gmap[n], (rx[i], yrow))
        if n != "sample":
            P.end(n, ctrl, n, (rx[i], sy))
    # ---- glue S-left -> ctrl W pins (ctrl_clk -> clk, ctrl_rst_n -> rst_n, ctrl_start -> start) and cmp_clk ->
    # comparator CLK; cmp: comparator OUTP -> ctrl cmp and -> glue cmp. Down the left channel x 30.1 .. 40 on met2,
    # into the W pins on met3
    left = {"ctrl_clk": ("clk", 38.6), "ctrl_rst_n": ("rst_n", 37.9), "ctrl_start": ("start", 37.2)}
    for gname, (cpin, x) in left.items():
        gp = glue.pin(gname, "met4")
        gx = cx(gp[1])
        cp = ctrl.pin(cpin, "met3")
        yrow = snap(208.6 - 0.8 * list(left).index(gname))
        P.wire(gname, "met4", [(gx, gp[1][1] + 0.5), (gx, yrow)])
        P.via(gname, gx, yrow, "met3", "met4")
        P.wire(gname, "met3", [(gx, yrow), (x, yrow)])
        P.via(gname, x, yrow, "met2", "met3")
        P.wire(gname, "met2", [(x, yrow), (x, cp[2][1])])
        P.via(gname, x, cp[2][1], "met2", "met3")
        P.wire(gname, "met3", [(x, cp[2][1]), (cp[1][0] + 0.3, cp[2][1])])
        P.touch(gname, glue, gname, "met4")
        P.touch(gname, ctrl, cpin, "met3")
        P.end(gname, glue, gname, (x, yrow))
        P.end(gname, ctrl, cpin, (x, cp[2][1]))
    # cmp_clk -> comparator CLK (E edge of the mirrored comparator, met2)
    gp = glue.pin("cmp_clk", "met4")
    gx = cx(gp[1])
    ck = cmp_.pin("CLK", "met2")
    P.wire("cmp_clk", "met4", [(gx, gp[1][1] + 0.5), (gx, 206.4)])
    P.via("cmp_clk", gx, 206.4, "met2", "met4")
    P.wire("cmp_clk", "met2", [(gx, 206.4), (gx, 125.0)])
    P.via("cmp_clk", gx, 125.0, "met2", "met3")
    P.wire("cmp_clk", "met3", [(gx, 125.0), (gx, ck[2][1]), (31.0, ck[2][1])])
    P.via("cmp_clk", 31.0, ck[2][1], "met2", "met3")
    P.wire("cmp_clk", "met2", [(31.0, ck[2][1]), (ck[1][2] - 0.6, ck[2][1])])
    xk = gx
    P.touch("cmp_clk", glue, "cmp_clk", "met4")
    P.touch("cmp_clk", cmp_, "CLK")
    P.end("cmp_clk", glue, "cmp_clk", (xk, 206.4))
    P.end("cmp_clk", cmp_, "CLK", (xk, ck[2][1]))
    # cmp: OUTP (W edge of the mirrored comparator) -> west, up the tile's left margin (x 1.6), east into ctrl's
    # cmp pin (W edge, met3) and up into the glue's cmp pin
    op = cmp_.pin("OUTP", "met2")
    oy = op[2][1]
    ox = 1.6
    cp = ctrl.pin("cmp", "met3")
    gp = glue.pin("cmp", "met4")
    gx = cx(gp[1])
    P.wire("cmp", "met2", [(op[1][0] + 0.6, oy), (ox, oy), (ox, cp[2][1])])
    P.via("cmp", ox, cp[2][1], "met2", "met3")
    P.wire("cmp", "met3", [(ox, cp[2][1]), (cp[1][0] + 0.3, cp[2][1])])
    P.wire("cmp", "met2", [(ox, cp[2][1]), (ox, 205.0)])
    P.via("cmp", ox, 205.0, "met2", "met3")
    P.wire("cmp", "met3", [(ox, 205.0), (gx, 205.0)])
    P.via("cmp", gx, 205.0, "met3", "met4")
    P.wire("cmp", "met4", [(gx, 205.0), (gx, gp[1][1] + 0.5)])
    P.touch("cmp", cmp_, "OUTP")
    P.touch("cmp", ctrl, "cmp", "met3")
    P.touch("cmp", glue, "cmp", "met4")
    P.end("cmp", cmp_, "OUTP", (ox, oy))
    P.end("cmp", ctrl, "cmp", (ox, cp[2][1]))
    P.end("cmp", glue, "cmp", (gx, 205.0))
    # ---- TOP: cdac TOP met4 plate -> a met4 tab out of cdac's top edge at x 32 -> stack to met2 -> INP
    tp = cdac.pin("TOP", "met4")
    ip = cmp_.pin("INP", "met2")
    tx = 32.0
    ttop = cdac.bbox[3]
    P.wire("top", "met4", [(tx, ttop - 0.5), (tx, ttop + 1.5)], 0.6)
    P.via("top", tx, ttop + 1.5, "met2", "met4")
    P.wire("top", "met2", [(tx, ttop + 1.5), (tx, ip[2][1]), (ip[1][2] - 0.6, ip[2][1])])
    P.touch("top", cdac, "TOP")
    P.touch("top", cmp_, "INP")
    P.end("top", cdac, "TOP", (tx, ttop + 2))
    P.end("top", cmp_, "INP", (tx, ip[2][1]))
    # ---- VREFP: ua[1] pad -> met4 2 um trunk up through its own decap (x 126) -> above cdac at y 116.0 west to the
    # cdac VREFP met3 (top edge, x 89.9 .. 96.9) -> met3 tab down into it
    pr = pins["ua[1]"]
    vrp = cdac.pin("VREFP", "met3")
    vx_tab = cx(vrp[1])
    P.wire("VREFP", "met4", [(cx(pr), pr[3] - 0.2), (cx(pr), 3.5), (126.0, 3.5), (126.0, 116.6), (vx_tab, 116.6)], 1.6)
    P.via("VREFP", vx_tab, 116.6, "met3", "met4", 2)
    P.wire("VREFP", "met3", [(vx_tab, 116.6), (vx_tab, ttop - 1.0)], 3.0)
    P.touch("VREFP", cdac, "VREFP")
    P.touch_region("VREFP", "met4", B["dcap_ref"].obs["met4"])
    P.touch_region("VREFP", "met3", B["dcap_ref"].obs["met3"])
    P.end("VREFP", cdac, "VREFP", (vx_tab, 116.6))
    # ---- VCM: ua[0] pad -> met4 trunk up through its decap (x 144) -> y 114.85 west on met4 (over the dac channel and
    # VREFN's tab, under nothing) to x 35 -> stack to met2 -> up to INN's y -> west into INN. The antenna diode sits
    # at INN (critique P3): a met2 stub from the riser to the diode_2 row beside it, met1 / li down to DIODE, so the
    # met2 that reaches the INN gate is protected from the met2 etch on (the met4 run joins later, already protected)
    pc = pins["ua[0]"]
    inn = cmp_.pin("INN", "met2")
    yv = 115.0
    P.wire("VCM", "met4", [(cx(pc), pc[3] - 0.2), (cx(pc), 3.5), (144.0, 3.5), (144.0, yv)], 0.8)
    P.via("VCM", 144.0, yv, "met3", "met4")
    P.wire("VCM", "met3", [(144.0, yv), (111.0, yv)], 0.4)          # under VREFP's met4 trunk, over the dac channel
    P.via("VCM", 111.0, yv, "met3", "met4")
    P.wire("VCM", "met4", [(111.0, yv), (35.0, yv)], 0.6)           # over VREFN's / VREFP's met3 tabs
    P.via("VCM", 35.0, yv, "met2", "met4")
    P.wire("VCM", "met2", [(35.0, yv), (35.0, inn[2][1]), (inn[1][2] - 0.6, inn[2][1])])
    P.touch("VCM", cmp_, "INN")
    P.touch_region("VCM", "met4", B["dcap_cm"].obs["met4"])
    P.touch_region("VCM", "met3", B["dcap_cm"].obs["met3"])
    P.end("VCM", cmp_, "INN", (35.0, inn[2][1]))
    dio, dtap = B["dio"], B["dio_tap"]
    xd, yd = cx(dio.bbox), DIO_Y + 1.36                         # the middle of DIODE's li, clear of both rails
    P.wire("VCM", "met2", [(35.0, yd), (xd, yd)])
    P.via("VCM", xd, yd, "met1", "met2")
    meta_dio = {"diode_at": [round(xd, 2), round(yd, 2)], "inn_at": [round(inn[2][0], 2), round(inn[2][1], 2)],
                "vcm_met2_from_diode_to_inn_um": round(abs(inn[2][1] - yd) + abs(35.0 - inn[2][0]) + abs(xd - 35.0), 1)}
    # the row's rails: VGND down onto the comparator VSS met1 bus (y 116.95), VPWR west and up into the comparator's
    # VDD rail (met1, y 128.6 .. 133.8)
    P.wire("VGND", "met1", [(DIO_X + 1.2, DIO_Y), (DIO_X + 1.2, 116.95)], 0.3)
    P.wire("VDPWR", "met1", [(DIO_X + 0.2, DIO_Y + 2.72), (30.6, DIO_Y + 2.72), (30.6, 132.0), (29.8, 132.0)], 0.3)
    for blk in (dio, dtap):
        for name, net in (("VGND", "VGND"), ("VPWR", "VDPWR"), ("VNB", "VGND"), ("VPB", "VDPWR")):
            for h in blk.pins.get(name, []):
                P.touch_region(net, h[0], h[3])
    # ---- VREFN: cdac VREFN met3 (top edge, x 105.1 .. 111.9) -> met3 tab up to y 118.2 -> met4 to the VGND stripe
    # (its own line: the star point is the cdac edge)
    vn = cdac.pin("VREFN", "met3")
    xn = snap(vn[1][0] + 1.5)                     # W part of the strip: a met3 island sits in a hole near x 109
    yn = 118.2
    P.wire("VREFN", "met3", [(xn, ttop - 1.0), (xn, yn)], 2.0)
    P.via("VREFN", xn, yn, "met3", "met4", 2)
    P.wire("VREFN", "met4", [(xn, yn), (stripes["VGND"][2] - 0.5, yn)], 0.8)
    P.touch("VREFN", cdac, "VREFN")
    P.touch_region("VREFN", "met4", kdb.Region(_box(stripes["VGND"])))
    # ---- power
    # cdac VDD / VSS met1 rails run the cell's height (x ~89.8 .. 97.2 and 109.5 .. 112): reach them at the bottom
    # end (y < 4.75) on met1 and run east under the decaps (they start at y 6) to the stripes
    vdd = cdac.pin("VDD", "met1")
    vss = cdac.pin("VSS", "met1")
    bot = cdac.bbox[1]
    xdd, xss = cx(vdd[1]), vss[1][2] - 0.8          # the VSS pin box spans other met1 at its W side
    P.wire("VDPWR", "met1", [(xdd, bot + 1.0), (xdd, 3.3), (cx(stripes["VDPWR"]), 3.3)], 0.6)
    P.wire("VGND", "met1", [(xss, bot + 1.0), (xss, 4.25), (cx(stripes["VGND"]), 4.25)], 0.6)
    P.wire("VDPWR", "met2", [(cx(stripes["VDPWR"]), 3.3), (cx(stripes["VDPWR"]), 6.0)], 0.6)
    P.wire("VGND", "met2", [(cx(stripes["VGND"]), 4.25), (cx(stripes["VGND"]), 6.0)], 0.6)
    P.via("VDPWR", cx(stripes["VDPWR"]), 3.3, "met1", "met2")
    P.via("VGND", cx(stripes["VGND"]), 4.25, "met1", "met2")
    P.via("VDPWR", cx(stripes["VDPWR"]), 6.0, "met2", "met4", 2)
    P.via("VGND", cx(stripes["VGND"]), 6.0, "met2", "met4", 2)
    P.touch("VDPWR", cdac, "VDD")
    P.touch("VGND", cdac, "VSS")
    # ctrl VGND straps (met4 x 50.5 .. 104) down into its empty bottom margin, a met4 bus at y 120.2 east to VGND
    def straps(blk, name):
        return sorted([h[1] for h in blk.pins.get(name, []) if h[0] == "met4"], key=lambda b: b[0])
    sg = straps(ctrl, "VGND")
    sp = straps(ctrl, "VPWR")
    yg = 120.4
    for b in sg:
        P.box("VGND", "met4", b[0], yg - 0.6, b[2], b[1] + 0.4)
    P.wire("VGND", "met4", [(sg[0][0], yg), (stripes["VGND"][2] - 0.4, yg)], 1.2)
    # ctrl VPWR straps up into its empty top margin, a met3 bus at y 201.0 east under VGND to VDPWR
    ypw = 198.1
    for b in sp:
        P.box("VDPWR", "met4", b[0], b[3] - 0.4, b[2], ypw + 0.6)
        P.via("VDPWR", cx(b), ypw, "met3", "met4", 2)
    P.wire("VDPWR", "met3", [(sp[0][0], ypw), (cx(stripes["VDPWR"]), ypw)], 0.8)
    P.via("VDPWR", cx(stripes["VDPWR"]), ypw, "met3", "met4", 2)
    for name in ("VGND", "VPWR"):
        for h in ctrl.pins.get(name, []):
            P.touch_region("VGND" if name == "VGND" else "VDPWR", h[0], h[3])
    # glue straps (met4, glue-local y 2.48 .. 11.12) down out of its bottom edge: VPWR to a met3 bus at y 203.4,
    # VGND to a met4 bus at y 207.4 (both east to the stripes)
    gg = [b for b in straps(glue, "VGND") if 40.0 < b[0] and b[2] < 128.0]   # clear of the glue's S pins
    gpw = [b for b in straps(glue, "VPWR") if 40.0 < b[0] and b[2] < 128.0]
    yb_g = 208.0
    for b in gg:
        P.box("VGND", "met4", b[0], yb_g - 0.5, b[2], b[1] + 0.4)
        P.via("VGND", cx(b), yb_g, "met3", "met4", 2)
    P.wire("VGND", "met3", [(gg[0][0], yb_g), (cx(stripes["VGND"]), yb_g)], 0.8)
    P.via("VGND", cx(stripes["VGND"]), yb_g, "met3", "met4", 2)
    for b in gpw:                                       # down to ctrl's VPWR met3 bus
        P.box("VDPWR", "met4", b[0], ypw - 0.6, b[2], b[1] + 0.4)
        P.via("VDPWR", cx(b), ypw, "met3", "met4", 2)
    meta_glue_straps = {"VGND": gg, "VPWR": gpw}
    for name in ("VGND", "VPWR"):
        for h in glue.pins.get(name, []):
            P.touch_region("VGND" if name == "VGND" else "VDPWR", h[0], h[3])
    # comparator VDD / VSS (met1 rails across the cell): VSS from its E edge at y 117.0 on met1 east, up to met4 onto
    # the ctrl VGND bus; VDD from its top rail (y ~132) up the left channel on met2 to the ctrl VPWR bus row
    cvss = cmp_.pin("VSS", "met1")
    cvdd = cmp_.pin("VDD", "met1")
    P.wire("VGND", "met1", [(cmp_.bbox[2] - 1.0, 116.95), (39.2, 116.95), (39.2, yg)], 0.4)
    P.via("VGND", 39.2, yg, "met1", "met4", 2)
    P.wire("VGND", "met4", [(39.2, yg), (sg[0][0], yg)], 1.2)
    xv = 20.0
    P.via("VDPWR", xv, cvdd[1][3] + 0.6, "met1", "met2")
    P.box("VDPWR", "met1", xv - 0.3, cvdd[1][3] - 0.6, xv + 0.3, cvdd[1][3] + 0.8)
    P.wire("VDPWR", "met2", [(xv, cvdd[1][3] + 0.6), (xv, ypw)], 0.6)
    P.via("VDPWR", xv, ypw, "met2", "met3", 2)
    P.wire("VDPWR", "met3", [(xv, ypw), (sp[0][0], ypw)], 0.8)
    P.touch("VGND", cmp_, "VSS")
    P.touch("VDPWR", cmp_, "VDD")
    for net in ("VGND", "VDPWR"):
        P.touch_region(net, "met4", kdb.Region(_box(stripes[net])))
    # VCM / VREFP decap areas: the trunks' own nets may overlap their decap; the decaps' VSS straps to VGND (met1, a
    # strip along each decap's bottom edge, y 6 .. 6.6) are part of the decap layout (phase 2)
    meta = {"chan_x": chan_x, "hy": hy, "ex": ex, "rx": rx, "glue_straps_used": meta_glue_straps, "vcm_diode": meta_dio}
    return P, meta


def _box(b):
    return kdb.Box(*[int(round(v / DBU)) for v in b])


def check(die, pins, stripes, B, P) -> dict:
    W, H = die
    out = {"die_um": die, "errors": [], "warnings": []}
    err = out["errors"].append
    # 1. placement
    names = list(B)
    for n in names:
        b = B[n].bbox
        if b[0] < 0 or b[1] < 0 or b[2] > W or b[3] > H:
            err(f"{n} bbox {b} leaves the die")
        for s, sb in stripes.items():
            if b[0] < sb[2] and sb[0] < b[2] and b[1] < sb[3] and sb[1] < b[3]:
                err(f"{n} overlaps the {s} stripe")
        for pn, pr in pins.items():
            if n == "glue" and pn in GLUE_TT.values():
                continue
            if n == "glue":             # the glue's die spans the unused TT pins: its met4 must keep clear of them
                near = B[n].obs["met4"] & kdb.Region(_box((pr[0] - 0.3, pr[1] - 0.3, pr[2] + 0.3, pr[3])))
                if not near.is_empty():
                    err(f"glue metal within 0.3 um of unused TT pin {pn}")
                continue
            if b[0] < pr[2] and pr[0] < b[2] and b[1] < pr[3] and pr[1] < b[3]:
                err(f"{n} overlaps TT pin {pn}")
    for i, a in enumerate(names):
        for c in names[i + 1:]:
            if {a, c} == {"dio", "dio_tap"}:          # one standard-cell row: the cells abut (wells / rails overlap)
                continue
            x, y = B[a].bbox, B[c].bbox
            if x[0] < y[2] and y[0] < x[2] and x[1] < y[3] and y[1] < x[3]:
                err(f"blocks {a} and {c} overlap: {x} / {y}")
    # 2. area
    area = {n: round(B[n].area(), 1) for n in names}
    out["area_um2"] = {"die": round(W * H, 1), **area, "blocks_total": round(sum(area.values()), 1),
                       "utilisation_pct": round(100 * sum(area.values()) / (W * H), 1),
                       "decap_per_node_available": {n: area[n] for n in ("dcap_ref", "dcap_cm")}}
    fits = {}
    for n in ("dcap_ref", "dcap_cm"):
        b = B[n].bbox
        f = decap_fit(round(b[2] - b[0], 3), round(b[3] - b[1], 3))
        fits[n] = f
        for part in ("mos", "mim"):
            if not f[part]["fits"]:
                err(f"{n}: sar_decap's {part} footprint {f[part]['footprint_um']} um does not fit the strip {f['strip_um']}")
    out["decap_fit"] = fits
    # 3. pin sides
    sides = []
    for net, blk, pin, toward in P.ends:
        pt = blk.pin(pin)[2]
        side, dist = edge_side(blk, pt)
        vec = (toward[0] - pt[0], toward[1] - pt[1])
        normal = {"N": (0, 1), "S": (0, -1), "E": (1, 0), "W": (-1, 0)}[side]
        dot = vec[0] * normal[0] + vec[1] * normal[1]
        inside = blk.name in ("cdac",) and pin in ("TOP", "VREFP", "VREFN")
        ok = dot >= -0.01 or (abs(vec[0]) + abs(vec[1]) < 3.0)
        sides.append({"net": net, "block": blk.name, "pin": pin, "edge": side, "pin_to_edge_um": round(dist, 2),
                      "faces_partner": bool(ok)})
        if not ok and not inside:
            err(f"{net}: {blk.name}.{pin} is on its {side} edge, facing away from where the route goes")
    out["pin_sides"] = sides
    # 4. TT pin alignment of the glue's N pins
    align = []
    for gp, tp in GLUE_TT.items():
        g = B["glue"].pin(gp, "met4")
        gxc = (g[1][0] + g[1][2]) / 2
        r = pins[tp]
        txc = (r[0] + r[2]) / 2
        overl = g[1][3] >= r[1] and g[1][0] <= r[2] and g[1][2] >= r[0]
        align.append({"glue_pin": gp, "tt_pin": tp, "dx_um": round(gxc - txc, 3), "overlaps": bool(overl)})
        if abs(gxc - txc) > 0.005 or not overl:
            err(f"glue pin {gp} at x {gxc:.3f} does not sit on TT pin {tp} (x {txc:.3f})")
    out["glue_tt_alignment"] = {"pins": len(align), "max_abs_dx_um": max(abs(a["dx_um"]) for a in align),
                                "all_overlap": all(a["overlaps"] for a in align)}
    # 5. routing conflicts
    conflicts = []
    nets = sorted(P.metal)
    for m in METAL:
        s = int(round(SPACE[m] / DBU))
        regs = {n: P.metal[n].get(m, kdb.Region()).merged() for n in nets}
        for i, a in enumerate(nets):
            ra = regs[a]
            if ra.is_empty():
                continue
            # against other nets
            for c in nets[i + 1:]:
                rc = regs[c]
                if rc.is_empty():
                    continue
                bad = ra.sized(s // 2 + 1) & rc.sized(s // 2 + 1)
                for poly in list(bad.merged().each())[:3]:
                    bb = poly.bbox()
                    conflicts.append(f"{m}: {a} / {c} closer than {SPACE[m]} um near "
                                     f"({bb.center().x * DBU:.2f}, {bb.center().y * DBU:.2f})")
            # against block metal (all but this net's own pin polygons)
            allow = P.allow.get(a, {}).get(m, kdb.Region())
            for bn, blk in B.items():
                obs = blk.obs.get(m, kdb.Region())
                if obs.is_empty():
                    continue
                own = obs.interacting(allow) if not allow.is_empty() else kdb.Region()
                foreign = obs - own
                if blk.cell is None:        # a decap area: only its own net may cross it
                    foreign = obs - allow if not allow.is_empty() else obs
                bad = ra.sized(s) & foreign
                for poly in list(bad.merged().each())[:3]:
                    bb = poly.bbox()
                    conflicts.append(f"{m}: {a} runs into {bn}'s metal near ({bb.center().x * DBU:.2f}, "
                                     f"{bb.center().y * DBU:.2f}) [{bb.left*DBU:.2f},{bb.bottom*DBU:.2f};{bb.right*DBU:.2f},{bb.top*DBU:.2f}]")
            # die and TT pins
            die_r = kdb.Region(_box((0, 0, W, H)))
            if not (ra - die_r).is_empty():
                conflicts.append(f"{m}: {a} leaves the die")
    out["route_conflicts"] = conflicts
    out["errors"] += conflicts
    out["route_length_um"] = {n: round(v, 1) for n, v in sorted(P.length.items())}
    return out


def channels(B, P, die) -> dict:
    """Use of the named channels: planned metal area / channel area per layer."""
    W, H = die
    ch = {
        "bottom (pads to cdac, y 1 .. 4.75)": (4.0, 1.0, 153.0, 4.75),
        "dac channel (cdac E edge to decaps, x 112 .. 118)": (112.0, 4.75, 118.0, 114.2),
        "mid (cdac top to ctrl metal, y 114.2 .. 123.3, x 30 .. 153)": (30.0, 114.2, 153.0, 123.3),
        "left (comparator / ctrl W, x 0 .. 40, y 116 .. 209)": (0.0, 116.5, 40.0, 209.44),
        "right column (ctrl E to stripes, x 130 .. 153, y 116 .. 209)": (130.0, 116.5, 153.0, 209.44),
        "top (ctrl metal to glue, y 197.4 .. 209.44, x 0 .. 153)": (0.0, 197.4, 153.0, 209.44),
    }
    out = {}
    for name, b in ch.items():
        r = kdb.Region(_box(b))
        a = r.area()
        use = {}
        for m in METAL:
            tot = kdb.Region()
            for n in P.metal:
                tot += P.metal[n].get(m, kdb.Region())
            use[m] = round(100.0 * (tot.merged() & r).area() / a, 1)
        # tracks: how many minimum-pitch tracks cross the channel's narrow side, and how many the plan uses there
        out[name] = {"area_um2": round(a * DBU * DBU, 1), "metal_use_pct": use}
    return out


GLUE_TT = {**{f"uio_oe{i}": f"uio_oe[{i}]" for i in range(8)}, **{f"uio_out{i}": f"uio_out[{i}]" for i in range(8)},
           **{f"uo_out{i}": f"uo_out[{i}]" for i in range(8)}, "ui_in0": "ui_in[0]", "rst_n": "rst_n", "clk": "clk",
           "ena": "ena"}


def write_gds(die, pins, stripes, B, P, path: Path):
    ly = kdb.Layout()
    ly.dbu = DBU
    top = ly.create_cell("tt_sar8_floorplan")
    L = {m: ly.layer(*METAL[m]) for m in METAL}
    prb = ly.layer(235, 4)
    lbl = ly.layer(71, 5)
    top.shapes(prb).insert(_box((0, 0, *die)))
    for n, r in pins.items():
        top.shapes(L["met4"]).insert(_box(r))
    for n, b in stripes.items():
        top.shapes(L["met4"]).insert(_box(b))
        top.shapes(lbl).insert(kdb.Text(n, int((b[0] + b[2]) / 2 / DBU), int(die[1] / 2 / DBU)))
    blk_l = ly.layer(236, 0)          # block outlines
    for n, blk in B.items():
        top.shapes(blk_l).insert(_box(blk.bbox))
        top.shapes(ly.layer(236, 5)).insert(kdb.Text(n, int((blk.bbox[0] + 1) / DBU), int((blk.bbox[1] + 1) / DBU)))
        for m, r in blk.obs.items():
            top.shapes(ly.layer(METAL[m][0], 0)).insert(r)      # the block's real metal on xx/0 (keep-out view)
    for n, per in P.metal.items():
        for m, r in per.items():
            top.shapes(L[m]).insert(r.merged())
    ly.write(str(path))


def render(gds: Path, png: Path):
    try:
        import klayout.lay as lay
    except ImportError:
        return False
    lv = lay.LayoutView()
    lv.load_layout(str(gds), True)
    lv.max_hier()
    colors = {(236, 0): 0x000000, (68, 0): 0xC8C8FF, (69, 0): 0xFFC8C8, (70, 0): 0xC8FFC8, (71, 0): 0xE6D2FF,
              (68, 20): 0x3050FF, (69, 20): 0xE03030, (70, 20): 0x10A010, (71, 20): 0x8020C0, (235, 4): 0x404040}
    it = lv.begin_layers()
    while not it.at_end():
        lp = it.current()
        key = (lp.source_layer, lp.source_datatype)
        if key in colors:
            lp.fill_color = colors[key]
            lp.frame_color = colors[key]
            lp.dither_pattern = 1 if key[1] in (0,) else (0 if key == (236, 0) else 2)
            if key == (236, 0) or key == (235, 4):
                lp.dither_pattern = 1
                lp.fill_color = 0xFFFFFF
        lv.set_layer_properties(it, lp)
        it.next()
    lv.zoom_fit()
    lv.save_image(str(png), 1400, 1960)
    return True


def area_2x2() -> dict:
    """The 2x2 alternative, by area: same blocks, twice the die; extra width is all on the right (pins stay left)."""
    from undine.checks import tapeout
    tpl = tapeout.tt_template("2x2")
    W, H = tpl["die"][0] / 1000, tpl["die"][1] / 1000
    return {"die_um": (W, H), "die_um2": round(W * H, 1)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(PROJECT / "tapeout" / "ttlib" / "tt_sar8-floorplan"))
    a = ap.parse_args()
    out = Path(a.out).expanduser()
    out.mkdir(parents=True, exist_ok=True)
    die, pins, stripes, B = build_1x2()
    P, meta = plan_1x2(die, pins, stripes, B)
    res = check(die, pins, stripes, B, P)
    res["channels"] = channels(B, P, die)
    res["placement"] = {n: {"cell": b.cell, "bbox_um": [round(v, 3) for v in b.bbox],
                            "xf": None if b.xf is None else [b.xf.rot, b.xf.mirror, b.xf.x, b.xf.y]} for n, b in B.items()}
    res["tracks"] = meta
    res["alt_2x2"] = area_2x2()
    res["ok"] = not res["errors"]
    gds = out / "floorplan.gds"
    write_gds(die, pins, stripes, B, P, gds)
    res["png"] = str(out / "floorplan.png") if render(gds, out / "floorplan.png") else None
    (out / "floorplan.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps({k: res[k] for k in ("ok", "area_um2", "glue_tt_alignment", "warnings")}, indent=1))
    print(f"{len(res['errors'])} errors")
    for e in res["errors"][:60]:
        print("  ", e)
    print(json.dumps(res["channels"], indent=1))
    print(json.dumps(res["route_length_um"]))


if __name__ == "__main__":
    main()
