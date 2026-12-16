"""blocks.py: the tile's own analog layouts, the `blocks` hook of kit.tt prepare (libs/soc_tt_sar/tile.yaml
hooks.blocks). It draws sar_decap, the worked example of a hand-drawn cell of a library's own (docs/derive.md, the
new-analog-block recipe), with agent layout tools in the prepare changeset:

    python -m kit.tt libs/soc_tt_sar/tile.yaml prepare        # blocks(ctx), then the macros, then assemble(ctx)

sar_decap is the tt_sar8 reference decoupling capacitor (C to VSS): 44 x nfet_01v8 W 6.4 / L 4 um (gate on C; source,
drain and body on VSS) with 4 x cap_mim_m3_1 15 x 24.5 um stacked over it (capm / met4 on C, the met3 bottom plate on
VSS). Its schematic (cells.py, decap) is the LVS reference.

Layout (cell-local um, 17.1 x 107.9, origin lower left):
- two columns of 22 fingers each, turned a quarter so the fingers stack along the strip; each column is 4 nfet PCells
  (nf 6, 5, 6, 5; w 6.4, l 4; gate contacts on one side) with a p-tap strip (13.1 x 0.5 um) below, between and above
  them, 5 in all: Magic's LU.2 wants every n-diffusion within 15 um of a p-tap. Column A is unmirrored (its gate heads
  on the west edge), column B mirrored (gate heads on the east edge), so the two inner edges carry only poly end caps
  and the two column origins are only 0.86 um apart;
- a met1 gate bar over each column's gate heads, from y 0.4 to y 107.75, with a met1-met4 stack at y 0.8 and 107.35,
  1.2 um clear of the MIM bottom plates (capm.2b_a); met4 bars there join both stacks and the met4 strap over the
  MIM top plates (C);
- source / drain: every met1 strip of a column crosses four met2 buses (via1 on a met1 pad at each crossing), which
  also take the p-tap strips (body). At the five tap rows met2 jumpers join the buses to a met2 bus under the MIM
  plates' east margin (RBUS), the only met3 that is not over capm (capm.8: no via2 under capm); via2 arrays every
  3 um there drop VSS onto each bottom plate;
- the MIM column: 4 PCells at a pitch of 26.15 um, bottom plates 1.2 um apart (capm.2b: they are not merged); each
  bottom plate is VSS through its own via2 arrays, each top plate is on the met4 strap;
- labels: C on met4 (the strap, y 53), VSS on met3 (the plates' east margin, x 16.6).

The PCells are the PDK's (place_pcell: Undine's nfet / vias_gen / mim_cap generators); the wiring is add_box calls
(assemble.py's Draw: the same via stacks and boxes the tile uses). Lessons this cell carries for a new analog block
(docs/derive.md): a p-tap within 15 um of every n-diffusion (LU.2); MIM bottom plates 1.2 um apart and 1.2 um from a
via stack (capm.2b, capm.2b_a); no via2 under capm (capm.8); nfet fingers inside the model's W bins (W 6.4 um per
finger, not one W 286 um device); the met4 C strap is where the tile's routes land (solid_pt targets in assemble.py).

Why 17.1 x 107.9 um and not the floorplan's 16.6 x 106.5 um: the mim_cap PCell's bottom plate carries its own
met3-met4 contact strip on the east side, so a 15 um wide MIM takes 16.86 um of met3, which phase 1's rule-based
estimate (decap_fit) left out; and the bottom plates must keep 1.2 um to each other and to the C stacks (capm.2b),
where phase 1 assumed one merged plate and 0.84 um capm spacing. The MOS columns need 16.13 um. Growing the strip keeps
the schematic (and every spec) as it is; the tile places the two strips at x 117.8 and 135.9, y 5.0.

A layout of sar_decap the library has already is kept (prepare does not redraw it): delete_cell it in the changeset
first to rebuild it. assemble.py imports nothing from here; this file loads assemble.py's Draw.
"""
from __future__ import annotations

import importlib.util
from pathlib import Path

CELL = "sar_decap"
W_CELL, H_CELL = 17.1, 107.9
FW, L = 6.4, 4.0                      # finger width, length (22 fingers per column = sum(SEGS))
SEGS = [6, 5, 6, 5]                   # each column is 4 PCells (22 fingers) with p-tap strips between them: Magic's
                                      # LU.2 wants every n-diffusion within 15 um of a p-tap
PITCH = 4.3                           # the PCell's finger pitch (L + 0.3 um source / drain strip)
XA, XB = 8.09, 8.95                   # column origins (PCell origin after the quarter turn)
GATE = (6.65, 7.58)                   # the PCell's gate-head met1 band (local y before the turn)
BUSES = [(2.4, 3.4), (6.0, 7.0), (9.9, 10.9), (13.5, 14.5)]     # met2 VSS buses over the source / drain strips (x)
RBUS = (15.45, 16.75)                 # met2 VSS bus under the MIM plates' east margin (the only met3 not over capm)
TAP_X, TAP_L, TAP_W, TAP_GAP = 1.95, 13.1, 0.5, 0.4               # p-tap strips: x, length, width, gap to diffusion
MIM_W, MIM_L, MIM_N, MIM_PITCH = 15.0, 24.5, 4, 26.15             # capm.2b: bottom plates 1.2 um apart
XM, YM = 0.22, 2.6                    # MIM origins (capm lower left)
C_Y = (0.8, 107.35)                   # the C stacks / met4 bars below and above the MIM plates (capm.2b_a: 1.2 um)
STRAP = (1.0, 14.5)                   # met4 C strap (x)
NFET = {"type": "sky130_fd_pr__nfet_01v8", "w": FW, "l": L, "bulk": "None", "gate_con_pos": "top"}


def _assemble():
    """libs/soc_tt_sar/assemble.py (its Draw and snap), loaded by path: hooks are files, not a package."""
    f = Path(__file__).with_name("assemble.py")
    spec = importlib.util.spec_from_file_location(f"{Path(__file__).parent.name}_assemble", f)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def snap(v: float) -> float:
    return round(round(v / 0.005) * 0.005, 3)


def seg_len(nf: int) -> float:
    return nf * PITCH + 0.3


def stack_y() -> tuple[list[float], list[float]]:
    """(tap strip bottoms, segment diffusion starts), centred on the MIM column."""
    total = (len(SEGS) + 1) * TAP_W + 2 * len(SEGS) * TAP_GAP + sum(seg_len(n) for n in SEGS)
    plate = (YM - 0.2, YM + (MIM_N - 1) * MIM_PITCH + MIM_L + 0.2)
    y = snap((plate[0] + plate[1]) / 2 - total / 2)
    taps, segs = [], []
    for n in SEGS:
        taps.append(y)
        y = snap(y + TAP_W + TAP_GAP)
        segs.append(y)
        y = snap(y + seg_len(n) + TAP_GAP)
    taps.append(y)
    return taps, segs


def has_layout(ctx, cell: str) -> bool:
    """Whether the changeset's working copy has a layout of `cell` in the tile's library already."""
    return (Path(ctx.work) / "libs" / ctx.lib / cell / f"{cell}.oas").is_file()


def build_sar_decap(ctx, cell: str = CELL) -> None:
    """sar_decap's layout into ctx.lib/<cell> (created empty first)."""
    if not getattr(ctx, "dry", False) and has_layout(ctx, cell):
        ctx.log(f"blocks: {ctx.lib}/{cell} has a layout already, kept (delete_cell it in the changeset to rebuild)")
        return
    ctx.call("create_cell", cell=cell, views=["layout"])
    taps, segs = stack_y()
    pc = lambda name, params, x, y, rot=0, mirror=False: ctx.call(
        "place_pcell", cell=cell, pcell=name, params=params, x=x, y=y, rot=rot, mirror=mirror)
    for nf, ys in zip(SEGS, segs):
        pc("nfet", {**NFET, "nf": nf}, XA, ys, rot=90)
        pc("nfet", {**NFET, "nf": nf}, XB, ys, rot=90, mirror=True)
    for ty in taps:
        pc("vias_gen", {"l": TAP_L, "w": TAP_W, "start_layer": "p_tap", "end_layer": "metal1"}, TAP_X, ty)
    for k in range(MIM_N):
        pc("mim_cap", {"type": "sky130_fd_pr__model__cap_mim", "w": MIM_W, "l": MIM_L}, XM, snap(YM + k * MIM_PITCH))
    d = _assemble().Draw(ctx, cell=cell, die=(W_CELL, H_CELL))
    # gate bars (C) over the gate heads of each column, from below the MIM plates to above them
    gax = (snap(XA - GATE[1]), snap(XA - GATE[0]))           # column A: x = XA - y_local
    gbx = (snap(XB + GATE[0]), snap(XB + GATE[1]))           # column B (mirrored): x = XB + y_local
    for x1, x2 in (gax, gbx):
        d.box("met1", x1, C_Y[0] - 0.4, x2, C_Y[1] + 0.4)
        for y in C_Y:
            d.via("met1", "met4", snap((x1 + x2) / 2), y, 2, pad_lo=False)
    for y in C_Y:                                            # met4 C bars joining both stacks and the strap
        d.box("met4", gax[0], y - 0.4, gbx[1], y + 0.4)
    d.box("met4", STRAP[0], C_Y[0] - 0.4, STRAP[1], C_Y[1] + 0.4)
    d.flush()
    # source / drain strips and body taps -> met2 buses (via1 on a met1 pad at every crossing)
    y_lo, y_hi = taps[0], snap(taps[-1] + TAP_W)
    for x1, x2 in BUSES:
        d.box("met2", x1, y_lo, x2, y_hi)
        bx = snap((x1 + x2) / 2)
        for nf, ys in zip(SEGS, segs):
            for k in range(nf + 1):
                d.via("met1", "met2", bx, snap(ys + k * PITCH + 0.15), nx=2, ny=1, pad_hi=False)
        for ty in taps:
            d.via("met1", "met2", bx, snap(ty + TAP_W / 2), nx=2, ny=1, pad_lo=False, pad_hi=False)
    d.flush()
    # the buses -> the met3 bottom plates (VSS): met2 jumpers at the taps to a bus under the plates' east margin, which
    # is the only met3 that is not over capm (capm.8: no via2 under capm), and via2 arrays there
    d.box("met2", RBUS[0], y_lo, RBUS[1], y_hi)
    for ty in taps:
        d.box("met2", BUSES[0][0], ty, RBUS[1], snap(ty + TAP_W))
    rx = snap((RBUS[0] + RBUS[1]) / 2)
    for k in range(MIM_N):
        p0, p1 = YM + k * MIM_PITCH - 0.2, YM + k * MIM_PITCH + MIM_L + 0.2
        y = max(p0 + 1.0, y_lo + 0.5)
        while y < min(p1 - 1.0, y_hi - 0.5):
            d.via("met2", "met3", rx, snap(y), 2, pads=False)
            y += 3.0
    d.flush()
    ctx.call("add_label", cell=cell, layer="71/5", text="C", x=snap(sum(STRAP) / 2), y=53.0)
    ctx.call("add_label", cell=cell, layer="70/5", text="VSS", x=16.6, y=53.0)
    ctx.log(f"blocks: {ctx.lib}/{cell}: {d.boxes} boxes, {2 * len(SEGS) + len(taps) + MIM_N} PCells")


def blocks(ctx) -> None:
    build_sar_decap(ctx)
