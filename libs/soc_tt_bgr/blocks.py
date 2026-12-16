"""blocks.py: the own analog layout of soc_tt_bgr, the `blocks` hook of kit.tt prepare (tile.yaml hooks.blocks),
following docs/derive.md section 7 (one function per block, the geometry table at the top, asserts on pin alignment).

bgr_aux (cell-local um, 46 x 21, origin lower left; schematic and values: cells.py):
- XMC, the RC filter's capacitor: one nfet PCell nf 10, w 6.4, l 4 (gate contacts on top) at (1.2, 2.4); its 11
  source / drain met1 strips run down to the p-tap strip T1 (y 0.4 .. 0.9, met1 on it: VSS); a met1 gate bar over the
  gate heads (VF);
- XR1, the filter resistor: res_xhigh_po 0.35, len 34.88 (L 35 - 0.12), gr 0, turned a quarter (horizontal) at
  y 19.5: its east head is VREF, its west head VF, joined down to the gate bar by a met1 strap at x 1.6 .. 2.6;
- XMS, the bias switch: nfet w 2, l 0.15 at (6, 12.5): S -> IOUT (west), D -> IIN (east), gate up to EN; a p-tap
  (li1 only) beside it keeps LU.2 (a p-tap within 15 um of every n-diffusion);
- labels on met1 (68/5): VREF (east head), VF (west strap), IIN, IOUT, EN (1 um pads), VSS (T1);
- prBoundary 0, 0 .. 46, 21.

bgr_core (118 x 85.7, the package's origin): sky130_ana_ip/ana_bgr's layout, flattened and renamed. The package's
schematic has its Miller cap CC (cap_mim_m3_1) with c0 on VDD and c1 on vg; its layout has the plates the other way
round, so Magic + Netgen LVS fails on ana_bgr alone and on the tile (jobs: evidence/soc_tt_bgr/summary.md). cells.py
writes bgr_core's schematic with CC turned over (c0 vg, c1 VDD); the circuit is the same (a capacitor). The precedent
is soc_tt_pll's pll_cp (docs/derive.md section 9). Delete bgr_core, its schematic copy and its function here once
sky130_ana_ip has the fix, and place ana_bgr again.

bgr_vbuf (46.5 x 42.5): sky130_ana_ip/ana_vbuf's layout, flattened and renamed; schematic and symbol are ana_vbuf's,
unchanged (cells.py).

Both copies change one implant, a PACKAGE-DEFECT WORKAROUND like pll_cp's: TT's precheck runs a newer sky130A_mr.drc
than Undine's PDK, with MR_licon.SP.6 ("poly licon and psdm must not overlap"). ana_bgr draws two psdm boxes over
its pfet rows that also cover the rows' gate contacts (y 52.66 .. 52.83 and 72.66 .. 72.83: 462 contacts), ana_vbuf
two overlapping ones over its output pfets' gate contacts (y 34.56 .. 34.73: 40). PSDM_SPLIT replaces each by the boxes
that leave the contact band out: the pfets' own psdm boxes still enclose every diffusion, licon to psdm is >= 0.155 um
(rule 0.11); bgr_core's two halves are 0.69 um apart (psdm.2 0.38), ana_vbuf's two boxes only move up to its pfets' psdm. Every other layer is the package's, checked XOR-equal; on psdm
only the removed bands differ. Delete the copies once the packages have the fix.

A layout that the working copy has already is kept (prepare does not redraw it); delete_cell it first to rebuild.
"""
from __future__ import annotations

from pathlib import Path

CELL = "bgr_aux"
W_CELL, H_CELL = 46.0, 21.0
NFET = {"type": "sky130_fd_pr__nfet_01v8", "bulk": "None", "gate_con_pos": "top"}
XMC_AT, XMC_NF, XMC_W, XMC_L = (1.2, 2.4), 10, 6.4, 4.0
PITCH = XMC_L + 0.3                      # the PCell's finger pitch (gate + source / drain strip)
STRIP = (0.035, 0.265, 0.175, 6.225)     # a source / drain met1 strip in PCell coordinates (x1, x2, y1, y2)
GATE_Y = (6.65, 7.58)                    # the gate heads' met1 band (alternate fingers at 6.65 .. 6.88, 7.35 .. 7.58)
T1 = [0.5, 0.4, 45.5, 0.9]               # p-tap strip under XMC (met1 on it: VSS)
R_X, R_Y, R_LEN = 21.2, 19.5, 34.88      # XR1 centre (the PCell is centred on its origin; rot 90: x R_X -+ 19.8)
R_EAST = (R_X + 17.465, R_X + 19.57)     # the met1 of its east head (the PCell's bottom terminal), x
R_WEST = (R_X - 19.57, R_X - 17.465)     # the met1 of its west head (the PCell's top terminal), x
XMS_AT = (6.0, 12.5)                     # the switch (w 2, l 0.15, nf 1)
VF_STRAP = (1.6, 2.6)                    # met1 from the gate bar up to XR1's west head (x)


def snap(v: float) -> float:
    return round(round(v / 0.005) * 0.005, 3)


def has_layout(ctx, cell: str) -> bool:
    return (Path(ctx.work) / "libs" / ctx.lib / cell / f"{cell}.oas").is_file()


def build_bgr_aux(ctx, cell: str = CELL) -> None:
    if not getattr(ctx, "dry", False) and has_layout(ctx, cell):
        ctx.log(f"blocks: {ctx.lib}/{cell} has a layout already, kept (delete_cell it in the changeset to rebuild)")
        return
    box = lambda layer, x1, y1, x2, y2: ctx.call("add_box", cell=cell, layer=layer,
                                                 box=[snap(x1), snap(y1), snap(x2), snap(y2)])
    lab = lambda text, x, y: ctx.call("add_label", cell=cell, layer="met1.label", text=text, x=snap(x), y=snap(y))
    ctx.call("create_cell", cell=cell, views=["layout"])
    # devices
    xc, yc = XMC_AT
    ctx.call("place_pcell", cell=cell, pcell="nfet", name="XMC", x=xc, y=yc,
             params={**NFET, "w": XMC_W, "l": XMC_L, "nf": XMC_NF})
    ctx.call("place_pcell", cell=cell, pcell="res_poly", name="XR1", x=R_X, y=R_Y, rot=90,
             params={"type": "sky130_fd_pr__res_xhigh_po_0p35", "len": R_LEN, "gr": 0})
    xs, ys = XMS_AT
    ctx.call("place_pcell", cell=cell, pcell="nfet", name="XMS", x=xs, y=ys,
             params={**NFET, "w": 2, "l": 0.15, "nf": 1})
    # substrate taps: T1 under XMC (met1: VSS), one beside XMS (li1 only)
    ctx.call("add_tap", cell=cell, kind="ptap", box=T1, metal="met1")
    ctx.call("add_tap", cell=cell, kind="ptap", box=[snap(xs + 2.0), ys, snap(xs + 3.0), snap(ys + 2.0)], metal="li1")
    # XMC: source / drain strips down to T1's met1 (VSS); the gate bar (VF)
    for k in range(XMC_NF + 1):
        x1 = xc + k * PITCH + STRIP[0]
        box("met1", x1, T1[1], x1 + (STRIP[1] - STRIP[0]), yc + STRIP[2] + 0.1)
    gx1, gx2 = xc + 0.355, xc + XMC_NF * PITCH + 0.3 - 0.355
    box("met1", gx1, yc + GATE_Y[0], gx2, yc + GATE_Y[1])
    # VF: the strap from the gate bar up to XR1's west head, and a pad on the west edge
    assert VF_STRAP[0] >= gx1 - 0.1 and R_WEST[0] <= VF_STRAP[1], "VF strap must meet the gate bar and XR1's head"
    box("met1", VF_STRAP[0], yc + GATE_Y[0], VF_STRAP[1], R_Y + 0.125)
    box("met1", R_WEST[0], R_Y - 0.125, R_WEST[1], R_Y + 0.125)
    box("met1", 0.3, 13.5, VF_STRAP[1], 14.5)
    # VREF: a pad over XR1's east head
    box("met1", R_EAST[0] + 0.3, R_Y - 0.4, R_EAST[1] + 0.6, R_Y + 0.4)
    # XMS: S (strip at +0.035 .. +0.265) down and west to IOUT; D (+0.485 .. +0.715) down and east to IIN; G up to EN
    box("met1", xs + 0.035, ys - 1.3, xs + 0.265, ys + 0.135)
    box("met1", xs - 2.4, ys - 1.3, xs + 0.265, ys - 0.8)
    box("met1", xs - 2.4, ys - 1.6, xs - 1.4, ys - 0.6)                  # IOUT pad
    box("met1", xs + 0.485, ys - 2.1, xs + 0.715, ys + 0.135)
    box("met1", xs + 0.485, ys - 2.1, xs + 3.5, ys - 1.6)
    box("met1", xs + 2.5, ys - 2.1, xs + 3.5, ys - 1.1)                   # IIN pad
    box("met1", xs + 0.19, ys + 2.25, xs + 0.56, ys + 3.6)
    box("met1", xs - 0.125, ys + 3.2, xs + 0.875, ys + 4.2)               # EN pad
    assert ys - 2.1 > yc + GATE_Y[1] + 0.14, "IIN route must clear the gate bar"
    assert ys + 4.2 < R_Y - 0.635 - 0.2, "EN pad must clear XR1"
    # boundary and labels
    box("235/4", 0, 0, W_CELL, H_CELL)
    lab("VSS", 22.0, 0.65)
    lab("VF", 0.8, 14.0)
    lab("VREF", R_EAST[1] + 0.2, R_Y)
    lab("IOUT", xs - 1.9, ys - 1.1)
    lab("IIN", xs + 3.0, ys - 1.6)
    lab("EN", xs + 0.375, ys + 3.7)
    ctx.log(f"blocks: {ctx.lib}/{cell}: 3 PCells, 2 taps, pins VREF VF IIN IOUT EN VSS")


# pin centres (cell-local um) for assemble.py's routes
PINS = {"VREF": (snap(R_EAST[1] + 0.2), R_Y), "VF": (0.8, 14.0), "IOUT": (snap(XMS_AT[0] - 1.9), snap(XMS_AT[1] - 1.1)),
        "IIN": (snap(XMS_AT[0] + 3.0), snap(XMS_AT[1] - 1.6)), "EN": (snap(XMS_AT[0] + 0.375), snap(XMS_AT[1] + 3.7)),
        "VSS": (22.0, 0.65)}


# ------------------------------------------------------------------------------------- bgr_core, bgr_vbuf

PKG = "sky130_ana_ip"
COPIES = {"bgr_core": "ana_bgr", "bgr_vbuf": "ana_vbuf"}          # own cell: package cell
PSDM = (94, 20)
# psdm boxes (cell um) over gate-contact rows (MR_licon.SP.6), each replaced by the boxes after it
PSDM_SPLIT = {
    "bgr_core": {(1.18, 48.255, 68.73, 57.445): [(1.18, 48.255, 68.73, 52.505), (1.18, 53.195, 68.73, 57.445)],
                 (1.18, 64.255, 116.83, 81.445): [(1.18, 64.255, 116.83, 72.505), (1.18, 73.195, 116.83, 81.445)]},
    "bgr_vbuf": {(1.86, 34.545, 25.01, 41.135): [(1.86, 34.885, 25.01, 41.135)],
                 (1.86, 34.545, 25.01, 40.795): [(1.86, 34.885, 25.01, 40.795)]},
}
CORE = "bgr_core"


def copy_gds(project_dir: Path, cell: str, out: Path) -> Path:
    """Writes `cell`: the locked package's COPIES[cell] resolved through its hierarchy, its sub-cells' texts dropped
    (its own pin labels stay), flattened and renamed, with PSDM_SPLIT applied; checked against the package cell: every
    layer but psdm XOR-equal and the labels equal, psdm short of the removed bands only, and no poly contact left
    in a removed box under psdm."""
    import klayout.db as kdb
    from kit.tt import layout as tl
    pkg_cell = COPIES[cell]
    deps = Path(project_dir) / ".undine" / "deps" / PKG
    ly, missing = tl.load(deps / pkg_cell / f"{pkg_cell}.oas", [deps])
    ref, _ = tl.load(deps / pkg_cell / f"{pkg_cell}.oas", [deps])
    if missing:
        raise ValueError(f"{cell}: {pkg_cell}'s sub-cells {missing} are not in {deps}")
    top = ly.cell(pkg_cell)
    for c in ly.each_cell():
        if c.cell_index() != top.cell_index():
            for li in ly.layer_indexes():
                for sh in [x for x in c.shapes(li).each() if x.is_text()]:
                    c.shapes(li).erase(sh)
    top.flatten(-1, True)
    ly.rename_cell(top.cell_index(), cell)
    # the psdm split
    pli = ly.find_layer(*PSDM)
    split, removed = PSDM_SPLIT.get(cell, {}), kdb.Region()
    found = 0
    for sh in list(top.shapes(pli).each()):
        b = sh.dbbox()
        key = (round(b.left, 3), round(b.bottom, 3), round(b.right, 3), round(b.top, 3))
        if key in split and (sh.is_box() or sh.polygon.is_box()):
            top.shapes(pli).erase(sh)
            found += 1
            removed.insert(kdb.Box(kdb.DBox(*key).to_itype(ly.dbu)))
            for nb in split[key]:
                top.shapes(pli).insert(kdb.DBox(*nb))
    if found != len(split):
        raise ValueError(f"{cell}: {found} of the {len(split)} psdm boxes to split found: did {pkg_cell} change?")
    rtop = ref.cell(pkg_cell)
    geo = kdb.Shapes.SPolygons | kdb.Shapes.SBoxes | kdb.Shapes.SPaths
    texts = lambda c, li: sorted((t.text_string, t.text_dpos.x, t.text_dpos.y)
                                 for t in c.shapes(li).each() if t.is_text())

    def region(c, li):
        r, it = kdb.Region(), c.begin_shapes_rec(li)
        it.shape_flags = geo
        r.insert(it)
        return r
    for li in ly.layer_indexes():
        info = ly.get_info(li)
        rli = ref.find_layer(info)
        a = region(top, li)
        b = region(rtop, rli) if rli is not None else kdb.Region()
        if (info.layer, info.datatype) == PSDM:
            ok = (a - b).is_empty() and ((b - a) - removed).is_empty()
        else:
            ok = (a ^ b).is_empty()
        if not ok or (rli is not None and texts(top, li) != texts(rtop, rli)):
            raise ValueError(f"{cell}: layer {info} differs from {PKG}/{pkg_cell} (beyond the psdm split)")
    contacts = region(top, ly.find_layer(66, 44)) & region(top, ly.find_layer(66, 20))
    if not (contacts & region(top, pli) & removed).is_empty():
        raise ValueError(f"{cell}: a poly contact is still under psdm in a split box (MR_licon.SP.6)")
    out.parent.mkdir(parents=True, exist_ok=True)
    opt = kdb.SaveLayoutOptions()
    opt.add_cell(top.cell_index())
    ly.write(str(out), opt)
    return out


def bgr_core_gds(project_dir: Path, out: Path) -> Path:
    return copy_gds(project_dir, CORE, out)


def build_copy(ctx, cell: str) -> None:
    """Imports the package copy `cell` (copy_gds). A layout the working copy has already is kept: to bring a changed
    copy into an applied library, import the same file in a changeset with import_layout replace=[cell]."""
    if not getattr(ctx, "dry", False) and has_layout(ctx, cell):
        ctx.log(f"blocks: {ctx.lib}/{cell} has a layout already, kept")
        return
    out = Path(ctx.tile.project_dir) / ".undine" / "kit" / f"{ctx.lib}-{cell}.gds"   # under the server's import root
    if not getattr(ctx, "dry", False):
        copy_gds(ctx.tile.project_dir, cell, out)
    ctx.call("import_layout", path=str(out))
    ctx.log(f"blocks: {ctx.lib}/{cell}: {PKG}/{COPIES[cell]}'s layout, flattened, psdm split (MR_licon.SP.6)")


def build_bgr_core(ctx) -> None:
    build_copy(ctx, CORE)


def blocks(ctx) -> None:
    build_copy(ctx, "bgr_core")
    build_copy(ctx, "bgr_vbuf")
    build_bgr_aux(ctx)
