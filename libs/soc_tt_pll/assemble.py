"""assemble.py: the PLL tile's top cell (kit hook `assemble`, run by `python -m kit.tt <tile.yaml> prepare` after
blocks.py and the glue macro's LibreLane run and import).

The 2x2 tile (334.88 x 225.76 um): the TT frame (tt_frame) with the VGND / VDPWR met4 stripes at x 156 / 159 (no met5),
the glue macro under the TT pins at x 74.52, dig_clk_div turned once clockwise under it (x 74.5..154.5, y 60..140; its
inputs face up, a 6-track met4 channel at y 142..147 joins them to the glue's S pins, div[15:3] on a met3 bar to VGND),
pll_ana at (163, 5) with met3 jumpers to the stripes, the uio tie row at y 148.4 (one conb_1 per uio_out / uio_oe;
its VGND / VDPWR straps also feed the glue's power straps), the ua[0] antenna diode at (138, 30), clk_out / tick up
the west side of the divider to the glue's W pins.

Every coordinate is a literal (um, the tile's frame), and so are the pins of the placed cells it wires to: the glue's
edge pins and straps (its LibreLane run: flows/tt_pll_glue.pins.cfg places them), dig_clk_div's pins and straps (the
locked sky130_dig_ip), pll_ana's (blocks.py PIN_Y, UA_Y). They are scripts/build_tt_pll.py's (the legacy build,
deleted at the P2c switch) as it read them from those layouts; `kit.tt xor` against the published GDS proves the
result. A re-hardened glue whose pins move breaks the tile's LVS: move the numbers here with it.

The tie row, the antenna diode and the power jumpers are drawn with blocks.py's Draw (the legacy build's via stacks),
not with Undine's tt_tie_row / tt_antenna_diode / tt_power: those draw their via pads with Undine's own enclosures,
which would change the published geometry by a few nm in each pad (a non-empty XOR, and with it the post-layout
reruns of the layout rule). A new tile uses the #48 tools.
"""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def _sibling(name: str):
    key = f"soc_tt_pll_{name}"
    if key not in sys.modules:
        spec = importlib.util.spec_from_file_location(key, HERE / f"{name}.py")
        mod = importlib.util.module_from_spec(spec)
        sys.modules[key] = mod
        spec.loader.exec_module(mod)
    return sys.modules[key]


B = _sibling("blocks")
Draw, snap, center = B.Draw, B.snap, B.center
DIG = "sky130_dig_ip"
SC = "sky130_fd_sc_hd__"

W, H = 334.88, 225.76
STRIPES = (("VGND", 156.0), ("VDPWR", 159.0))
STRIPE_BOX = {n: (x, 5.0, x + 2.0, H - 5.0) for n, x in STRIPES}
GLUE_AT = (74.52, 155.04)
DIV_AT = (3, False, 74.5, 140.0)        # one quarter turn clockwise: x 74.5..154.5, y 60..140, inputs on top
ANA_AT = B.ANA_AT
GLUE_TT = ["uo_out[7]", "uo_out[6]", "uo_out[5]", "uo_out[4]", "uo_out[3]", "uo_out[2]", "uo_out[1]", "uo_out[0]",
           "ui_in[4]", "ui_in[3]", "ui_in[2]", "ui_in[1]", "ui_in[0]", "rst_n", "clk", "ena"]
TIE_Y = 148.4                           # the uio tie row's VGND rail (VDPWR rail at + 2.72)
TIED = [f"uio_oe[{i}]" for i in range(8)] + [f"uio_out[{i}]" for i in range(8)]
TIE_NAME = {**{f"uio_out[{i}]": f"xtie{i}" for i in range(8)}, **{f"uio_oe[{i}]": f"xtie{8 + i}" for i in range(8)}}
VDD_BARS = (57.0, 112.0, 145.0)         # met3 jumpers VDPWR stripe -> pll_ana VDD strap
VSS_BARS = (62.0, 117.0, 140.0)         # VGND stripe -> pll_ana VSS strap
X_WEST = 73.0                           # clk_out (met4) / tick (met3) riser west of the divider
TRACK0 = 147.0                          # channel track of net 0 (dclk); net k at TRACK0 - k

# the glue's pins (tile frame; met3 E / W pins, met4 S pins) and power straps
GLUE_E = [("tap_en_n", 160.82), ("tap_en", 174.42), ("fb_pfd", 188.02), ("ref_pfd", 201.62), ("vco", 215.22)]
GLUE_E_X1 = 151.2                       # the E pins' met3 pin shapes start here (151.2 .. 151.8)
GLUE_FB_Y, GLUE_FBT_Y = 207.06, 171.7   # W pins fb / fb_tick (label heights)
GLUE_VPWR_E = (137.24, 160.24, 138.84, 220.56)    # its east-most VPWR / VGND met4 straps
GLUE_VGND_E = (140.54, 160.24, 142.14, 220.56)
# the divider channel: (glue S pin, its met4 pin x centre; dig_clk_div W-edge pin, its met3 pin x centre, top y)
CHANNEL = [("dclk", 88.78, "clk", 77.56), ("drst_n", 97.98, "rst_n", 81.64), ("den", 107.18, "en", 85.72),
           ("div[0]", 116.38, "div[0]", 89.8), ("div[1]", 125.58, "div[1]", 93.88), ("div[2]", 134.78, "div[2]", 97.96)]
DIV_PIN_TOP = 140.0
DIV_TIED_X = [102.04, 106.12, 110.2, 114.28, 118.36, 122.44, 126.52, 130.6, 134.68, 138.76, 142.84, 146.92, 151.0]  # div[3..15]
DIV_VGND = [(85.14, 125.38, 142.74, 126.98), (85.14, 100.38, 142.74, 101.98), (85.14, 75.38, 142.74, 76.98)]
DIV_VPWR = [(85.14, 128.68, 142.74, 130.28), (85.14, 103.68, 142.74, 105.28), (85.14, 78.68, 142.74, 80.28)]
DIV_CLK_OUT = (93.58, 60.0, 94.18, 60.6)          # its met3 pins on the (now) bottom edge
DIV_TICK = (133.02, 60.0, 133.62, 60.6)
UA_Y = ANA_AT[1] + B.UA_Y                         # pll_ana's UA (met2) in the tile: 23.12
# standard cells (sky130_fd_sc_hd): widths, and conb_1's LO / diode_2's DIODE contact points in the cell
SITE = 0.46
WIDTH = {"conb_1": 3, "tapvpwrvgnd_1": 1, "fill_2": 2, "fill_1": 1, "diode_2": 2}
CONB_LO = (1.055, 1.53)
DIODE_AT = (138.0, 30.0)                # the antenna diode row's left end and VGND rail
DIODE_PT = (138.92, 31.36)              # a 0.17 um li1 contact wholly on the diode's DIODE li (tile frame)


class Tile(Draw):
    """Draw plus the TT top-level pieces of the legacy build (scripts/ttlib.py), on Undine's TT template."""

    def __init__(self, ctx, cell: str):
        super().__init__(ctx, cell, (W, H), f"{cell}: the tile")
        from kit.tt import pins as tp
        self.tpl = tp.template(ctx.tile.tiles)

    def pin_rect(self, name: str):
        return tuple(v / 1000 for v in self.tpl["pins"][name]["rect"])

    def pin_x(self, name: str) -> float:
        r = self.pin_rect(name)
        return snap((r[0] + r[2]) / 2)

    def label(self, name: str) -> None:
        r = self.pin_rect(name)
        self.text("met4", name, (r[0] + r[2]) / 2, (r[1] + r[3]) / 2)

    def pin_drop(self, name: str, y: float, to: str = "met3", w: float = 0.3) -> None:
        r = self.pin_rect(name)
        x = self.pin_x(name)
        if r[1] > H / 2:
            self.box("met4", x - w / 2, y - 0.2, x + w / 2, r[1] + 0.5)
        else:
            ww = max(w, r[2] - r[0])
            self.box("met4", x - ww / 2, r[1], x + ww / 2, y + 0.2)
        if to != "met4":
            self.stack(to, "met4", x, y)

    def strap_to_stripe(self, net: str, y: float, x_from: float, w: float = 0.5, ncuts: int = 3) -> None:
        sx1, _, sx2, _ = STRIPE_BOX[net]
        xe = sx2 - 0.2 if x_from < sx1 else sx1 + 0.2
        self.box("met3", min(x_from, xe), y - w / 2, max(x_from, xe), y + w / 2)
        self.stack("met3", "met4", snap((sx1 + sx2) / 2), y, nx=ncuts, ny=2 if w >= 0.8 else 1, pad_lo=False,
                   pad_hi=False)

    def row_power(self, x_end: float, y_vgnd: float, ext: float = 1.6, ncuts: int = 2) -> None:
        xs = snap(x_end + ext / 2)
        for net, y in (("VGND", y_vgnd), ("VDPWR", snap(y_vgnd + 2.72))):
            self.box("met1", x_end - 0.1, y - 0.24, x_end + ext, y + 0.24)
            self.stack("met1", "met3", xs, y, nx=ncuts, pad_lo=False)
            self.strap_to_stripe(net, y, xs)

    def row(self, x0: float, y: float, cells: list[tuple[str, str | None]]) -> float:
        """Abutted standard cells (name, instance name or None) from x0 on a row whose VGND rail is at y; the end x."""
        x = x0
        for c, name in cells:
            self.place(SC + c, 0, False, x, y, name=name)
            x = snap(x + WIDTH[c] * SITE)
        return x

    def tie_row(self, pins: list[str], y: float) -> None:
        """One conb_1 per pin, its LO under the pin on the 2.76 um pitch (conb_1 + tap + fill_2 per slot), an li1-met4
        stack and a met4 drop to the pin, a label; the rails strapped to the stripes."""
        names = sorted(pins, key=self.pin_x)
        x_first = self.pin_x(names[0])
        slot = {int(round((self.pin_x(n) - x_first) / 2.76)): n for n in names}
        x0 = snap(x_first - CONB_LO[0])
        cells = []
        for k in range(max(slot) + 1):
            cells += [("conb_1", TIE_NAME.get(slot[k])), ("tapvpwrvgnd_1", None), ("fill_2", None)] if k in slot else \
                     [("tapvpwrvgnd_1", None), ("fill_2", None), ("fill_2", None), ("fill_1", None)]
        self.row(x0, y, cells)
        for k in sorted(slot):
            n = slot[k]
            lx, ly = snap(x0 + k * 2.76 + CONB_LO[0]), snap(y + CONB_LO[1])
            assert abs(lx - self.pin_x(n)) < 1e-6, (n, lx)
            self.stack("li", "met4", lx, ly, min_pad={"met3": 0.25, "met4": 0.12})
            self.pin_drop(n, ly, to="met4")
            self.label(n)
        self.row_power(snap(x0 + 2.76 * (max(slot) + 1)), y)


def assemble(ctx) -> None:
    glue = ctx.tile.macros[0].cell                      # tt_pll_glue (tile.yaml macros)
    ctx.call("tt_frame", tiles=ctx.tile.tiles, stripes=[{"net": n, "x": x} for n, x in STRIPES], labels=GLUE_TT)
    t = Tile(ctx, ctx.cell)
    t.place(glue, 0, False, *GLUE_AT, name="xglue")
    t.place("dig_clk_div", *DIV_AT, lib=DIG, name="xdiv")
    t.place("pll_ana", 0, False, *ANA_AT, name="xana")
    # glue E pins -> pll_ana W pins (met3 under the stripes)
    for gp, gy in GLUE_E:
        t.box("met3", GLUE_E_X1 + 0.1, gy - 0.2, ANA_AT[0] + 0.4, gy + 0.2)
    # the divider's inputs: met4 drops from the glue's S pins, one met4 track each, a short met3 drop into the
    # divider pins (Magic antenna: met3 tracks of 66 um gave ratios up to 795 > 400 at the divider's input gates)
    for k, (_gp, gx, _dp, dx) in enumerate(CHANNEL):
        yk = snap(TRACK0 - k)
        t.box("met4", gx - 0.3, yk - 0.2, gx + 0.3, GLUE_AT[1] + 1.0)
        t.box("met4", dx - 0.2, yk - 0.2, gx + 0.3, yk + 0.2)
        t.stack("met3", "met4", dx, yk, pad_hi=False)
        t.box("met3", dx - 0.15, DIV_PIN_TOP - 0.3, dx + 0.15, yk + 0.15)
    # div[15:3] -> one met3 bar above the divider -> met4 -> VGND stripe (connectivity.tied)
    for x in DIV_TIED_X:
        t.box("met3", x - 0.15, DIV_PIN_TOP - 0.3, x + 0.15, 140.6)
    t.box("met3", min(DIV_TIED_X) - 0.3, 140.3, 152.3, 140.9)
    t.stack("met3", "met4", 151.9, 140.6, nx=2)
    t.box("met4", 151.55, 140.2, STRIPE_BOX["VGND"][2] - 0.2, 141.0)
    # divider power: its (now horizontal) met4 straps run east; VGND into the VGND stripe, VPWR to a via3 east of the
    # divider and a met3 strap under the VGND stripe to VDPWR
    for b in DIV_VGND:
        t.box("met4", b[2] - 0.4, b[1], STRIPE_BOX["VGND"][2] - 0.2, b[3])
    for b in DIV_VPWR:
        cy = snap((b[1] + b[3]) / 2)
        t.box("met4", b[2] - 0.4, b[1], 155.4, b[3])
        t.stack("met3", "met4", 155.0, cy, nx=2, ny=3)
        t.strap_to_stripe("VDPWR", cy, 155.0, w=1.2)
    # uio ties (one conb_1 each) under the uio pins; its rails' straps also feed the glue's east straps
    t.tie_row(TIED, TIE_Y)
    vp, vg = GLUE_VPWR_E, GLUE_VGND_E
    t.box("met4", vp[0], snap(TIE_Y + 2.72 - 0.5), vp[2], vp[1] + 0.4)
    t.stack("met3", "met4", snap((vp[0] + vp[2]) / 2), snap(TIE_Y + 2.72), nx=3, pad_lo=False, pad_hi=False)
    t.box("met4", vg[0], snap(TIE_Y - 0.4), vg[2], vg[1] + 0.4)
    t.stack("met3", "met4", snap((vg[0] + vg[2]) / 2), TIE_Y, nx=3, pad_lo=False, pad_hi=False)
    # clk_out (met4) and tick (met3): from the divider's bottom edge west and up to the glue's W pins
    co, tk = DIV_CLK_OUT, DIV_TICK
    cox, tkx = center(co)[0], center(tk)[0]
    t.box("met3", tkx - 0.15, 56.85, tkx + 0.15, tk[3] - 0.1)
    t.box("met3", X_WEST - 0.15, 56.85, tkx + 0.15, 57.15)
    t.box("met3", X_WEST - 0.15, 56.85, X_WEST + 0.15, GLUE_FBT_Y + 0.15)
    t.box("met3", X_WEST - 0.15, GLUE_FBT_Y - 0.15, GLUE_AT[0] + 0.4, GLUE_FBT_Y + 0.15)
    t.box("met3", cox - 0.15, 58.2, cox + 0.15, co[3] - 0.1)
    t.stack("met3", "met4", cox, 58.5)
    t.box("met4", cox - 0.15, 54.85, cox + 0.15, 58.7)
    t.box("met4", X_WEST - 0.15, 54.85, cox + 0.15, 55.15)
    t.box("met4", X_WEST - 0.15, 54.85, X_WEST + 0.15, GLUE_FB_Y + 0.15)
    t.stack("met3", "met4", X_WEST, GLUE_FB_Y)
    t.box("met3", X_WEST - 0.15, GLUE_FB_Y - 0.15, GLUE_AT[0] + 0.4, GLUE_FB_Y + 0.15)
    # pll_ana straps <-> stripes (met3 jumpers, via3 at both ends)
    ax = ANA_AT[0]
    for y in VDD_BARS:
        t.box("met3", STRIPE_BOX["VDPWR"][0] + 0.6, y - 0.6, ax + B.VDD_X + 0.9, y + 0.6)
        t.stack("met3", "met4", STRIPE_BOX["VDPWR"][0] + 1.0, y, nx=2, ny=3, pads=False)
        t.stack("met3", "met4", ax + B.VDD_X, y, nx=2, ny=3, pads=False)
    for y in VSS_BARS:
        t.box("met3", STRIPE_BOX["VGND"][0] + 0.6, y - 0.6, ax + B.VSS_X + 0.9, y + 0.6)
        t.stack("met3", "met4", STRIPE_BOX["VGND"][0] + 1.0, y, nx=2, ny=3, pads=False)
        t.stack("met3", "met4", ax + B.VSS_X, y, nx=2, ny=3, pads=False)
    # ua[0]: the antenna diode (tap + diode_2, rails to the stripes), pll_ana UA (met2) west to the pin's met4 drop
    x_end = t.row(*DIODE_AT, [("tapvpwrvgnd_1", None), ("diode_2", "xdia")])
    t.row_power(x_end, DIODE_AT[1], ext=0.8)
    pt = DIODE_PT
    t.stack("li", "met2", *pt)
    t.box("met2", pt[0] - 0.15, UA_Y - 0.15, pt[0] + 0.15, pt[1] + 0.1)
    t.box("met2", pt[0] - 0.15, UA_Y - 0.15, ax + 0.4, UA_Y + 0.15)
    t.pin_drop("ua[0]", UA_Y, to="met2")
    t.label("ua[0]")
    t.flush()
