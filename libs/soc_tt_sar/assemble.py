"""assemble.py: the layout of the tt_sar8 tile (soc_tt_sar/tt_sar8, exported as tt_um_kadomoto_sar8) as literal tool
calls, the `assemble` hook of kit.tt prepare (libs/soc_tt_sar/tile.yaml hooks.assemble; decision D9: geometry is code).

    python -m kit.tt libs/soc_tt_sar/tile.yaml prepare        # (kit/README.md) runs assemble(ctx) in the changeset

What it draws, in this order (every number is today's, from the phase-2 build scripts/build_tt_sar8.py, whose route
plan came from the floorplan study scripts/floorplan_tt_sar8.py and was checked against the macros' real metal):

1. tt_frame: the 1x2 frame (prBoundary, the template pins on met4 / met4.pin, VGND / VDPWR stripes at x 154 / 157)
   and the labels of the 31 pins the tile uses (the glue's 28 TT pins, ua[0..2]);
2. place_cell: the C-DAC (R90, VIN / SAMPLE facing the pads), the comparator (mirrored, inputs facing east), the SAR
   controller, the glue macro under the TT pin row (its N pins on the pin centres), the two decoupling strips, and the
   VCM antenna diode row (a tap and a diode_2);
3. the routes: add_box calls, one batch per net group. Three helpers below turn today's wire / via-stack primitives
   into boxes, exactly as the build script drew them (so the layout is the published one, XOR-equal):
   d.box(layer, x1, y1, x2, y2); d.wire(layer, points, width): one box per Manhattan segment, extended by width / 2
   past both ends; d.via(lo, hi, x, y, nx, ny): a sky130 via stack centred on x, y (cuts of nx x ny per level, a pad
   on every metal it touches: minimum enclosure, minimum area in between).

The coordinates the build script took from the macros' pin shapes (Inst.pin, Inst.solid_pt) are written out here as
the numbers they resolved to for the locked packages (sky130_ana_ip / sky130_dig_ip 0.3.x) and today's glue and decap
layouts: a package update that moves a pin shows up as a DRC / LVS / tt_connectivity finding on the next prepare, not
as a silent shift. Edit the numbers here (not tile.yaml) to change the layout.

The only things taken from tile.yaml are names (no geometry): the library and top cell (ctx.lib, ctx.cell) and the glue
macro, the tile's `kind: schematic` macro (tt_sar8_glue here), so that a library derived with `kit.derive new-tile
--like soc_tt_sar` (soc_tt_sar_k: tt_sar8k_glue) runs this file unchanged through a shim instead of a copy.

Why add_box batches and not #48's tt_connect_pin / tt_power / tt_antenna_diode / tt_tie_row: the published layout was
drawn box by box (scripts/build_tt_sar8.py used none of them), and V1 asks for an XOR-empty rebuild of it. A new tile
should route with those tools instead and keep literal boxes for what they cannot draw (docs/derive.md).
"""
from __future__ import annotations

GRID = 0.005
LAYER = {"li": "67/20", "met1": "68/20", "met2": "69/20", "met3": "70/20", "met4": "71/20"}
METALS = ["li", "met1", "met2", "met3", "met4"]
# cut between METALS[i] and METALS[i + 1]: (layer, size, space, enclosure below, enclosure above): sky130's rules, the
# enclosures taken on all four sides at the larger ("one of two adjacent sides") value, so Magic and KLayout accept them
CUTS = [("67/44", 0.17, 0.19, 0.0, 0.06), ("68/44", 0.15, 0.17, 0.085, 0.085), ("69/44", 0.20, 0.20, 0.085, 0.065),
        ("70/44", 0.20, 0.20, 0.09, 0.065)]
MIN_AREA = {"li": 0.0561, "met1": 0.083, "met2": 0.0676, "met3": 0.24, "met4": 0.24}
MIN_WIDTH = {"li": 0.17, "met1": 0.14, "met2": 0.14, "met3": 0.3, "met4": 0.3}
DIE = (161.0, 225.76)

# the TT pins the tile uses: labelled by tt_frame (LVS sees only labelled pins); the glue drives every output itself
PINS = ["uio_oe[0]", "uio_oe[1]", "uio_oe[2]", "uio_oe[3]", "uio_oe[4]", "uio_oe[5]", "uio_oe[6]",
        "uio_oe[7]", "uio_out[0]", "uio_out[1]", "uio_out[2]", "uio_out[3]", "uio_out[4]", "uio_out[5]",
        "uio_out[6]", "uio_out[7]", "uo_out[0]", "uo_out[1]", "uo_out[2]", "uo_out[3]", "uo_out[4]",
        "uo_out[5]", "uo_out[6]", "uo_out[7]", "ui_in[0]", "rst_n", "clk", "ena", "ua[0]", "ua[1]",
        "ua[2]"]


def snap(v: float) -> float:
    return round(round(v / GRID) * GRID, 3)


class Draw:
    """Today's drawing primitives (scripts/ttlib.py Tile.box / wire / stack) as add_box calls of one cell (default the
    tile's; blocks.py draws sar_decap with it), collected into one batch per net group (flush): a batch is all or
    nothing, one step of the changeset. die: the cell's box, which no shape may leave."""

    def __init__(self, ctx, cell: str | None = None, die: tuple[float, float] = DIE):
        self.ctx, self.cell, self.die, self.ops, self.boxes = ctx, cell or ctx.cell, die, [], 0

    def box(self, layer: str, x1: float, y1: float, x2: float, y2: float) -> None:
        x1, x2 = sorted((snap(x1), snap(x2)))
        y1, y2 = sorted((snap(y1), snap(y2)))
        if x2 - x1 <= 0 or y2 - y1 <= 0 or x1 < 0 or y1 < 0 or x2 > self.die[0] or y2 > self.die[1]:
            raise ValueError(f"box on {layer} empty or off the tile: {x1},{y1} {x2},{y2}")
        self.ops.append({"tool": "add_box", "args": {"lib": self.ctx.lib, "cell": self.cell,
                                                    "layer": LAYER.get(layer, layer), "box": [x1, y1, x2, y2]}})

    def wire(self, layer: str, pts: list, w: float) -> None:
        h = w / 2
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            if ax != bx and ay != by:
                raise ValueError(f"wire segment not Manhattan: {ax},{ay} -> {bx},{by}")
            self.box(layer, min(ax, bx) - h, min(ay, by) - h, max(ax, bx) + h, max(ay, by) + h)

    def via(self, lo: str, hi: str, cx: float, cy: float, nx: int = 1, ny: int | None = None, pads: bool = True,
            pad_lo: bool = True, pad_hi: bool = True, min_pad: dict | None = None) -> None:
        ny = nx if ny is None else ny
        i0, i1 = METALS.index(lo), METALS.index(hi)
        ext = {}
        for i in range(i0, i1):
            layer, size, space, _elo, _ehi = CUTS[i]
            ex, ey = nx * size + (nx - 1) * space, ny * size + (ny - 1) * space
            ext[i] = (ex, ey)
            for ix in range(nx):
                for iy in range(ny):
                    x = cx - ex / 2 + ix * (size + space)
                    y = cy - ey / 2 + iy * (size + space)
                    self.box(layer, x, y, x + size, y + size)
        if not pads:
            return
        for m in range(i0, i1 + 1):
            if (m == i0 and not pad_lo) or (m == i1 and not pad_hi) or METALS[m] == "li":
                continue
            px = py = 0.0
            for i in (m - 1, m):
                if i in ext:
                    enc = CUTS[i][4] if i == m - 1 else CUTS[i][3]
                    px, py = max(px, ext[i][0] + 2 * enc), max(py, ext[i][1] + 2 * enc)
            mn = (min_pad or {}).get(METALS[m])
            if m not in (i0, i1) or mn:
                need = mn or MIN_AREA[METALS[m]]
                while px * py < need - 1e-9:
                    px, py = px + 0.01, py + 0.01
            px, py = snap(px + 0.004), snap(py + 0.004)
            px, py = snap(max(px, MIN_WIDTH[METALS[m]])), snap(max(py, MIN_WIDTH[METALS[m]]))
            self.box(METALS[m], cx - px / 2, cy - py / 2, cx + px / 2, cy + py / 2)

    def flush(self) -> None:
        if self.ops:
            self.ctx.call("batch", ops=self.ops)   # the ops carry their own lib / cell
            self.boxes += len(self.ops)
            self.ops = []


def glue_cell(tile) -> str:
    """The glue macro's cell: the tile's one macro of kind schematic (cells.py's Lib.from_tile picks the same one)."""
    cells = [m.cell for m in tile.macros if m.kind == "schematic"]
    if len(cells) != 1:
        raise ValueError(f"{tile.path}: expected one macro of kind schematic (the glue), found {cells}")
    return cells[0]


def assemble(ctx) -> None:
    ctx.call("tt_frame", tiles="1x2", labels=PINS)
    ctx.call("place_cell", child="ana_cdac8", child_lib="sky130_ana_ip", x=112, y=5, rot=90, name="x_dac")
    ctx.call("place_cell", child="ana_comp_strongarm", child_lib="sky130_ana_ip", x=30, y=116.5, rot=180, mirror=True, name="x_cmp")
    ctx.call("place_cell", child="dig_sar_ctrl", child_lib="sky130_dig_ip", x=40, y=116.5, name="x_ctrl")
    ctx.call("place_cell", child=glue_cell(ctx.tile), x=30.36, y=209.44, name="x_glue")
    ctx.call("place_cell", child="sar_decap", x=117.8, y=5, name="x_dcap_ref")
    ctx.call("place_cell", child="sar_decap", x=135.9, y=5, name="x_dcap_cm")
    ctx.call("place_cell", child="sky130_fd_sc_hd__tapvpwrvgnd_1", x=35.6, y=118, name="x_dio_tap")
    ctx.call("place_cell", child="sky130_fd_sc_hd__diode_2", x=36.06, y=118, name="x_dio_cm")
    d = Draw(ctx)

    # ---- VIN: ua[2] pad -> cdac VIN (bottom edge): met4 west at y 2.7, a met2-met4 stack, met2 up into VIN
    # (the analog macros are hand-drawn: their pin "boxes" are bboxes of merged polygons, so each route ends on a point
    # where a pad lies wholly on the pin's polygon, Inst.solid_pt)
    d.wire("met4", [(113.62, 0.8), (113.62, 2.7), (104.2, 2.7)], 0.9)
    d.via("met2", "met4", 104.2, 2.7, 2)
    d.wire("met2", [(104.2, 2.7), (104.2, 5.5)], 0.5)
    d.flush()

    # ---- dac[7:0] and sample: ctrl E pins (met3) -> east -> down -> west under ctrl's empty bottom margin -> the
    # 9-track met2 channel x 112.7 .. 116.4 -> west into D0..D7 (met2 stubs on cdac's E edge)
    d.wire("met3", [(129.7, 123.64), (130.9, 123.64)], 0.3)
    d.via("met2", "met3", 130.9, 123.64)
    d.wire("met2", [(130.9, 123.64), (130.9, 122.86)], 0.14)
    d.via("met2", "met3", 130.9, 122.86)
    d.wire("met3", [(130.9, 122.86), (116.38, 122.86)], 0.3)
    d.via("met2", "met3", 116.38, 122.86)
    d.wire("met2", [(116.38, 122.86), (116.38, 1.45)], 0.14)
    d.via("met2", "met3", 116.38, 1.45)
    d.wire("met3", [(116.38, 1.45), (102.5, 1.45)], 0.3)
    d.via("met2", "met3", 102.5, 1.45)
    d.wire("met2", [(102.5, 1.45), (102.5, 5.93)], 0.14)
    d.wire("met3", [(129.7, 127.72), (131.58, 127.72)], 0.3)
    d.via("met2", "met3", 131.58, 127.72)
    d.wire("met2", [(131.58, 127.72), (131.58, 122.14)], 0.14)
    d.via("met2", "met3", 131.58, 122.14)
    d.wire("met3", [(131.58, 122.14), (115.92, 122.14)], 0.3)
    d.via("met2", "met3", 115.92, 122.14)
    d.wire("met2", [(115.92, 122.14), (115.92, 39.35), (109.435, 39.35)], 0.14)
    d.wire("met3", [(129.7, 131.8), (132.26, 131.8)], 0.3)
    d.via("met2", "met3", 132.26, 131.8)
    d.wire("met2", [(132.26, 131.8), (132.26, 121.42)], 0.14)
    d.via("met2", "met3", 132.26, 121.42)
    d.wire("met3", [(132.26, 121.42), (115.46, 121.42)], 0.3)
    d.via("met2", "met3", 115.46, 121.42)
    d.wire("met2", [(115.46, 121.42), (115.46, 48.04), (109.435, 48.04)], 0.14)
    d.wire("met3", [(129.7, 135.88), (132.94, 135.88)], 0.3)
    d.via("met2", "met3", 132.94, 135.88)
    d.wire("met2", [(132.94, 135.88), (132.94, 120.7)], 0.14)
    d.via("met2", "met3", 132.94, 120.7)
    d.wire("met3", [(132.94, 120.7), (115, 120.7)], 0.3)
    d.via("met2", "met3", 115, 120.7)
    d.wire("met2", [(115, 120.7), (115, 56.73), (109.435, 56.73)], 0.14)
    d.wire("met3", [(129.7, 139.96), (133.62, 139.96)], 0.3)
    d.via("met2", "met3", 133.62, 139.96)
    d.wire("met2", [(133.62, 139.96), (133.62, 119.98)], 0.14)
    d.via("met2", "met3", 133.62, 119.98)
    d.wire("met3", [(133.62, 119.98), (114.54, 119.98)], 0.3)
    d.via("met2", "met3", 114.54, 119.98)
    d.wire("met2", [(114.54, 119.98), (114.54, 65.42), (109.435, 65.42)], 0.14)
    d.wire("met3", [(129.7, 144.04), (134.3, 144.04)], 0.3)
    d.via("met2", "met3", 134.3, 144.04)
    d.wire("met2", [(134.3, 144.04), (134.3, 119.26)], 0.14)
    d.via("met2", "met3", 134.3, 119.26)
    d.wire("met3", [(134.3, 119.26), (114.08, 119.26)], 0.3)
    d.via("met2", "met3", 114.08, 119.26)
    d.wire("met2", [(114.08, 119.26), (114.08, 74.11), (109.435, 74.11)], 0.14)
    d.wire("met3", [(129.7, 148.12), (134.98, 148.12)], 0.3)
    d.via("met2", "met3", 134.98, 148.12)
    d.wire("met2", [(134.98, 148.12), (134.98, 118.54)], 0.14)
    d.via("met2", "met3", 134.98, 118.54)
    d.wire("met3", [(134.98, 118.54), (113.62, 118.54)], 0.3)
    d.via("met2", "met3", 113.62, 118.54)
    d.wire("met2", [(113.62, 118.54), (113.62, 82.8), (109.435, 82.8)], 0.14)
    d.wire("met3", [(129.7, 152.2), (135.66, 152.2)], 0.3)
    d.via("met2", "met3", 135.66, 152.2)
    d.wire("met2", [(135.66, 152.2), (135.66, 117.82)], 0.14)
    d.via("met2", "met3", 135.66, 117.82)
    d.wire("met3", [(135.66, 117.82), (113.16, 117.82)], 0.3)
    d.via("met2", "met3", 113.16, 117.82)
    d.wire("met2", [(113.16, 117.82), (113.16, 91.94), (109.435, 91.94)], 0.14)
    d.wire("met3", [(129.7, 156.28), (136.34, 156.28)], 0.3)
    d.via("met2", "met3", 136.34, 156.28)
    d.wire("met2", [(136.34, 156.28), (136.34, 117.1)], 0.14)
    d.via("met2", "met3", 136.34, 117.1)
    d.wire("met3", [(136.34, 117.1), (112.7, 117.1)], 0.3)
    d.via("met2", "met3", 112.7, 117.1)
    d.wire("met2", [(112.7, 117.1), (112.7, 101.98), (109.435, 101.98)], 0.14)
    d.flush()

    # ---- dout[0..7], done, busy, sample (monitor): ctrl E pins -> met2 up the right column -> met3 west under the
    # glue -> met2 up -> met4 into the glue's S pins
    d.wire("met3", [(129.7, 123.64), (148.9, 123.64)], 0.3)
    d.via("met2", "met3", 148.9, 123.64)
    d.wire("met2", [(148.9, 123.64), (148.9, 199.1)], 0.14)
    d.via("met2", "met3", 148.9, 199.1)
    d.wire("met3", [(148.9, 199.1), (130.18, 199.1)], 0.3)
    d.via("met2", "met3", 130.18, 199.1)
    d.wire("met2", [(130.18, 199.1), (130.18, 206.6)], 0.14)
    d.via("met2", "met4", 130.18, 206.6)
    d.wire("met4", [(130.18, 206.6), (130.18, 209.94)], 0.3)
    d.wire("met3", [(129.7, 160.36), (149.36, 160.36)], 0.3)
    d.via("met2", "met3", 149.36, 160.36)
    d.wire("met2", [(149.36, 160.36), (149.36, 199.82)], 0.14)
    d.via("met2", "met3", 149.36, 199.82)
    d.wire("met3", [(149.36, 199.82), (132.02, 199.82)], 0.3)
    d.via("met2", "met3", 132.02, 199.82)
    d.wire("met2", [(132.02, 199.82), (132.02, 206.6)], 0.14)
    d.via("met2", "met4", 132.02, 206.6)
    d.wire("met4", [(132.02, 206.6), (132.02, 209.94)], 0.3)
    d.wire("met3", [(129.7, 164.44), (149.82, 164.44)], 0.3)
    d.via("met2", "met3", 149.82, 164.44)
    d.wire("met2", [(149.82, 164.44), (149.82, 200.54)], 0.14)
    d.via("met2", "met3", 149.82, 200.54)
    d.wire("met3", [(149.82, 200.54), (133.86, 200.54)], 0.3)
    d.via("met2", "met3", 133.86, 200.54)
    d.wire("met2", [(133.86, 200.54), (133.86, 206.6)], 0.14)
    d.via("met2", "met4", 133.86, 206.6)
    d.wire("met4", [(133.86, 206.6), (133.86, 209.94)], 0.3)
    d.wire("met3", [(129.7, 168.52), (150.28, 168.52)], 0.3)
    d.via("met2", "met3", 150.28, 168.52)
    d.wire("met2", [(150.28, 168.52), (150.28, 201.26)], 0.14)
    d.via("met2", "met3", 150.28, 201.26)
    d.wire("met3", [(150.28, 201.26), (135.7, 201.26)], 0.3)
    d.via("met2", "met3", 135.7, 201.26)
    d.wire("met2", [(135.7, 201.26), (135.7, 206.6)], 0.14)
    d.via("met2", "met4", 135.7, 206.6)
    d.wire("met4", [(135.7, 206.6), (135.7, 209.94)], 0.3)
    d.wire("met3", [(129.7, 172.6), (150.74, 172.6)], 0.3)
    d.via("met2", "met3", 150.74, 172.6)
    d.wire("met2", [(150.74, 172.6), (150.74, 201.98)], 0.14)
    d.via("met2", "met3", 150.74, 201.98)
    d.wire("met3", [(150.74, 201.98), (137.54, 201.98)], 0.3)
    d.via("met2", "met3", 137.54, 201.98)
    d.wire("met2", [(137.54, 201.98), (137.54, 206.6)], 0.14)
    d.via("met2", "met4", 137.54, 206.6)
    d.wire("met4", [(137.54, 206.6), (137.54, 209.94)], 0.3)
    d.wire("met3", [(129.7, 176.68), (151.2, 176.68)], 0.3)
    d.via("met2", "met3", 151.2, 176.68)
    d.wire("met2", [(151.2, 176.68), (151.2, 202.7)], 0.14)
    d.via("met2", "met3", 151.2, 202.7)
    d.wire("met3", [(151.2, 202.7), (139.38, 202.7)], 0.3)
    d.via("met2", "met3", 139.38, 202.7)
    d.wire("met2", [(139.38, 202.7), (139.38, 206.6)], 0.14)
    d.via("met2", "met4", 139.38, 206.6)
    d.wire("met4", [(139.38, 206.6), (139.38, 209.94)], 0.3)
    d.wire("met3", [(129.7, 180.76), (151.66, 180.76)], 0.3)
    d.via("met2", "met3", 151.66, 180.76)
    d.wire("met2", [(151.66, 180.76), (151.66, 203.42)], 0.14)
    d.via("met2", "met3", 151.66, 203.42)
    d.wire("met3", [(151.66, 203.42), (141.22, 203.42)], 0.3)
    d.via("met2", "met3", 141.22, 203.42)
    d.wire("met2", [(141.22, 203.42), (141.22, 206.6)], 0.14)
    d.via("met2", "met4", 141.22, 206.6)
    d.wire("met4", [(141.22, 206.6), (141.22, 209.94)], 0.3)
    d.wire("met3", [(129.7, 184.84), (152.12, 184.84)], 0.3)
    d.via("met2", "met3", 152.12, 184.84)
    d.wire("met2", [(152.12, 184.84), (152.12, 204.14)], 0.14)
    d.via("met2", "met3", 152.12, 204.14)
    d.wire("met3", [(152.12, 204.14), (143.06, 204.14)], 0.3)
    d.via("met2", "met3", 143.06, 204.14)
    d.wire("met2", [(143.06, 204.14), (143.06, 206.6)], 0.14)
    d.via("met2", "met4", 143.06, 206.6)
    d.wire("met4", [(143.06, 206.6), (143.06, 209.94)], 0.3)
    d.wire("met3", [(129.7, 188.92), (152.58, 188.92)], 0.3)
    d.via("met2", "met3", 152.58, 188.92)
    d.wire("met2", [(152.58, 188.92), (152.58, 204.86)], 0.14)
    d.via("met2", "met3", 152.58, 204.86)
    d.wire("met3", [(152.58, 204.86), (144.9, 204.86)], 0.3)
    d.via("met2", "met3", 144.9, 204.86)
    d.wire("met2", [(144.9, 204.86), (144.9, 206.6)], 0.14)
    d.via("met2", "met4", 144.9, 206.6)
    d.wire("met4", [(144.9, 206.6), (144.9, 209.94)], 0.3)
    d.wire("met3", [(129.7, 193), (153.04, 193)], 0.3)
    d.via("met2", "met3", 153.04, 193)
    d.wire("met2", [(153.04, 193), (153.04, 205.58)], 0.14)
    d.via("met2", "met3", 153.04, 205.58)
    d.wire("met3", [(153.04, 205.58), (146.74, 205.58)], 0.3)
    d.via("met2", "met3", 146.74, 205.58)
    d.wire("met2", [(146.74, 205.58), (146.74, 206.6)], 0.14)
    d.via("met2", "met4", 146.74, 206.6)
    d.wire("met4", [(146.74, 206.6), (146.74, 209.94)], 0.3)
    d.wire("met3", [(129.7, 197.08), (153.5, 197.08)], 0.3)
    d.via("met2", "met3", 153.5, 197.08)
    d.wire("met2", [(153.5, 197.08), (153.5, 206.3)], 0.14)
    d.via("met2", "met3", 153.5, 206.3)
    d.wire("met3", [(153.5, 206.3), (148.58, 206.3)], 0.3)
    d.via("met2", "met3", 148.58, 206.3)
    d.wire("met2", [(148.58, 206.3), (148.58, 207.05)], 0.14)
    d.via("met2", "met4", 148.58, 207.05)
    d.wire("met4", [(148.58, 207.05), (148.58, 209.94)], 0.3)
    d.flush()

    # ---- glue S-left -> ctrl W pins (clk, rst_n, start): down the left channel on met2, into the pins on met3
    d.wire("met4", [(34.5, 209.94), (34.5, 208.6)], 0.3)
    d.via("met3", "met4", 34.5, 208.6)
    d.wire("met3", [(34.5, 208.6), (38.6, 208.6)], 0.3)
    d.via("met2", "met3", 38.6, 208.6)
    d.wire("met2", [(38.6, 208.6), (38.6, 127.72)], 0.14)
    d.via("met2", "met3", 38.6, 127.72)
    d.wire("met3", [(38.6, 127.72), (40.3, 127.72)], 0.3)
    d.wire("met4", [(36.34, 209.94), (36.34, 207.8)], 0.3)
    d.via("met3", "met4", 36.34, 207.8)
    d.wire("met3", [(36.34, 207.8), (37.9, 207.8)], 0.3)
    d.via("met2", "met3", 37.9, 207.8)
    d.wire("met2", [(37.9, 207.8), (37.9, 149.48)], 0.14)
    d.via("met2", "met3", 37.9, 149.48)
    d.wire("met3", [(37.9, 149.48), (40.3, 149.48)], 0.3)
    d.wire("met4", [(38.18, 209.94), (38.18, 207)], 0.3)
    d.via("met3", "met4", 38.18, 207)
    d.wire("met3", [(38.18, 207), (37.2, 207)], 0.3)
    d.via("met2", "met3", 37.2, 207)
    d.wire("met2", [(37.2, 207), (37.2, 171.24)], 0.14)
    d.via("met2", "met3", 37.2, 171.24)
    d.wire("met3", [(37.2, 171.24), (40.3, 171.24)], 0.3)
    d.flush()

    # ---- cmp_clk -> comparator CLK (E edge of the mirrored comparator, met2)
    d.wire("met4", [(32.66, 209.94), (32.66, 206.4)], 0.3)
    d.via("met2", "met4", 32.66, 206.4)
    d.wire("met2", [(32.66, 206.4), (32.66, 125)], 0.14)
    d.via("met2", "met3", 32.66, 125)
    d.wire("met3", [(32.66, 125), (32.66, 119.3), (31, 119.3)], 0.3)
    d.via("met2", "met3", 31, 119.3)
    d.wire("met2", [(31, 119.3), (29.53, 119.3)], 0.14)
    d.flush()

    # ---- cmp: OUTP (W edge of the mirrored comparator) -> up the tile's left margin -> ctrl cmp (met3) and glue cmp
    d.wire("met2", [(4.6, 126.8), (1.6, 126.8), (1.6, 193)], 0.14)
    d.via("met2", "met3", 1.6, 193)
    d.wire("met3", [(1.6, 193), (40.3, 193)], 0.3)
    d.wire("met2", [(1.6, 193), (1.6, 205)], 0.14)
    d.via("met2", "met3", 1.6, 205)
    d.wire("met3", [(1.6, 205), (30.82, 205)], 0.3)
    d.via("met3", "met4", 30.82, 205)
    d.wire("met4", [(30.82, 205), (30.82, 209.94)], 0.3)
    d.flush()

    # ---- TOP: cdac TOP met4 plate -> met4 tab out of cdac's top edge at x 32 -> met2 -> INP
    # TOP reaches the cdac's top edge only in its west strip (x 4 .. 6; the plate itself ends at y ~105): a met4 tab
    # there, a met2-met4 stack in the 2.3 um channel under the comparator, met2 east under the comparator's bottom
    # edge to x 32, up and west into INP. The met2 is the only metal that reaches the INP gate before met4 joins the
    # plate and the sampling switch's diffusion (antenna: about 35 um of 0.2 um met2 on the input pair's gates)
    d.wire("met4", [(5, 113.7), (5, 115.35)], 0.6)
    d.via("met2", "met4", 5, 115.35)
    d.wire("met2", [(5, 115.35), (32, 115.35), (32, 121.245), (29.53, 121.245)], 0.2)
    d.flush()

    # ---- VREFP: ua[1] pad -> 1.6 um met4 trunk up over dcap_ref (x 126, on the decap's own C strap) -> above cdac
    # at y 116.6 west to the cdac VREFP met3 -> met3 tab down into it
    d.wire("met4", [(132.94, 0.8), (132.94, 3.5), (126, 3.5), (126, 116.6), (90.5, 116.6)], 1.6)
    d.via("met3", "met4", 90.5, 116.6, 2)
    d.wire("met3", [(90.5, 116.6), (90.5, 113.2)], 1)
    d.flush()

    # ---- VCM: ua[0] pad -> met4 trunk up over dcap_cm (x 144) -> y 115 west (met3 under VREFP's trunk, then met4) ->
    # a met2-met4 stack at x 35 -> met2 up to INN. The antenna diode sits at INN (critique P3): a met2 stub from the
    # riser to an li-met2 stack on the diode's DIODE li, so the met2 that reaches the INN gate is protected from the
    # met2 etch on (the long met4 run joins later, already protected)
    d.wire("met4", [(152.26, 0.8), (152.26, 3.5), (144, 3.5), (144, 115)], 0.8)
    d.via("met3", "met4", 144, 115)
    d.wire("met3", [(144, 115), (118, 115)], 0.4)
    d.via("met3", "met4", 118, 115)
    d.wire("met4", [(118, 115), (35, 115)], 0.6)
    d.via("met2", "met4", 35, 115)
    d.wire("met2", [(35, 115), (35, 123.975), (29.53, 123.975)], 0.14)
    d.via("li", "met2", 36.52, 119.36)
    d.wire("met2", [(35, 119.36), (36.52, 119.36)], 0.14)
    # the diode row's rails: VGND down onto the comparator VSS met1 wire (y 116.95), VPWR west and up into the
    # comparator's VDD rail
    d.wire("met1", [(36.8, 118), (36.8, 116.95)], 0.3)
    d.wire("met1", [(35.8, 120.72), (30.6, 120.72), (30.6, 133.45), (29.6, 133.45)], 0.3)
    d.flush()

    # ---- VREFN: cdac VREFN met3 -> tab up to y 118.2 -> met4 to the VGND stripe (its own line: the star point is the
    # cdac edge)
    d.wire("met3", [(111.3, 113.2), (111.3, 118.2)], 1)
    d.via("met3", "met4", 111.3, 118.2, 2)
    d.wire("met4", [(111.3, 118.2), (155.5, 118.2)], 0.8)
    d.flush()

    # ---- power
    # cdac VDD / VSS met1 rails: reach them at the bottom end and run east under the decaps to the stripes
    d.wire("met1", [(90.5, 5.75), (90.5, 3.3), (158, 3.3)], 0.6)
    d.wire("met1", [(111.2, 5.75), (111.2, 4.25), (155, 4.25)], 0.6)
    d.wire("met2", [(158, 3.3), (158, 6)], 0.6)
    d.wire("met2", [(155, 4.25), (155, 6)], 0.6)
    d.via("met1", "met2", 158, 3.3)
    d.via("met1", "met2", 155, 4.25)
    d.via("met2", "met4", 158, 6, 2)
    d.via("met2", "met4", 155, 6, 2)
    # ctrl VGND straps down into its empty bottom margin, a met4 bus at y 120.4 east to VGND
    d.box("met4", 53.02, 119.8, 54.62, 127.54)
    d.box("met4", 78.02, 119.8, 79.62, 127.54)
    d.box("met4", 103.02, 119.8, 104.62, 127.54)
    d.wire("met4", [(53.02, 120.4), (155.6, 120.4)], 1.2)
    # ctrl VPWR straps up into its empty top margin, a met3 bus at y 198.1 east under VGND to VDPWR
    d.box("met4", 49.72, 195.22, 51.32, 198.7)
    d.via("met3", "met4", 50.52, 198.1, 2)
    d.box("met4", 74.72, 195.22, 76.32, 198.7)
    d.via("met3", "met4", 75.52, 198.1, 2)
    d.box("met4", 99.72, 195.22, 101.32, 198.7)
    d.via("met3", "met4", 100.52, 198.1, 2)
    d.wire("met3", [(49.72, 198.1), (158, 198.1)], 0.8)
    d.via("met3", "met4", 158, 198.1, 2)
    # glue straps: the four VGND straps down to a met3 bus at y 208 (east to VGND); the VPWR straps west of the S pins
    # down to the ctrl's VPWR met3 bus; the fifth VPWR strap (x 143.08: S pins below it, the clk pin above it) by a
    # met3 strap east to VDPWR at a height where the glue has no met3
    d.box("met4", 46.38, 207.5, 47.98, 212.32)
    d.via("met3", "met4", 47.18, 208, 2)
    d.box("met4", 71.38, 207.5, 72.98, 212.32)
    d.via("met3", "met4", 72.18, 208, 2)
    d.box("met4", 96.38, 207.5, 97.98, 212.32)
    d.via("met3", "met4", 97.18, 208, 2)
    d.box("met4", 121.38, 207.5, 122.98, 212.32)
    d.via("met3", "met4", 122.18, 208, 2)
    d.wire("met3", [(46.38, 208), (155, 208)], 0.8)
    d.via("met3", "met4", 155, 208, 2)
    d.box("met4", 43.08, 197.5, 44.68, 212.32)
    d.via("met3", "met4", 43.88, 198.1, 2)
    d.box("met4", 68.08, 197.5, 69.68, 212.32)
    d.via("met3", "met4", 68.88, 198.1, 2)
    d.box("met4", 93.08, 197.5, 94.68, 212.32)
    d.via("met3", "met4", 93.88, 198.1, 2)
    d.box("met4", 118.08, 197.5, 119.68, 212.32)
    d.via("met3", "met4", 118.88, 198.1, 2)
    d.via("met3", "met4", 143.88, 217.34, 2)
    d.wire("met3", [(143.88, 217.34), (158, 217.34)], 0.8)
    d.via("met3", "met4", 158, 217.34, 2)
    # comparator VSS: from its E edge at y 116.95 on met1 east, up to met4 onto the ctrl VGND bus; VDD: from its top
    # rail up the left channel on met2 to the VPWR met3 bus row
    d.wire("met1", [(29.13, 116.95), (39.2, 116.95), (39.2, 120.4)], 0.4)
    d.via("met1", "met4", 39.2, 120.4, 2)
    d.wire("met4", [(39.2, 120.4), (53.02, 120.4)], 1.2)
    d.via("met1", "met2", 20, 134.35)
    d.box("met1", 19.7, 133.15, 20.3, 134.55)
    d.wire("met2", [(20, 134.35), (20, 198.1)], 0.6)
    d.via("met2", "met3", 20, 198.1, 2)
    d.wire("met3", [(20, 198.1), (49.72, 198.1)], 0.8)
    # decaps' VSS (their met2 buses and the MIM bottom plates): met2 jumpers at the five tap rows from dcap_ref's
    # east bus to dcap_cm's west bus, and from dcap_cm's east bus to via stacks on the VGND stripe
    d.box("met2", 134.15, 8.325, 138.7, 8.825)
    d.box("met2", 152.25, 8.325, 155.3, 8.825)
    d.via("met2", "met4", 155, 8.575)
    d.box("met2", 134.15, 35.725, 138.7, 36.225)
    d.box("met2", 152.25, 35.725, 155.3, 36.225)
    d.via("met2", "met4", 155, 35.975)
    d.box("met2", 134.15, 58.825, 138.7, 59.325)
    d.box("met2", 152.25, 58.825, 155.3, 59.325)
    d.via("met2", "met4", 155, 59.075)
    d.box("met2", 134.15, 86.225, 138.7, 86.725)
    d.box("met2", 152.25, 86.225, 155.3, 86.725)
    d.via("met2", "met4", 155, 86.475)
    d.box("met2", 134.15, 109.325, 138.7, 109.825)
    d.box("met2", 152.25, 109.325, 155.3, 109.825)
    d.via("met2", "met4", 155, 109.575)
    d.flush()
    ctx.log(f"assemble: {d.boxes} boxes in batches")
