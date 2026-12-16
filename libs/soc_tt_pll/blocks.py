"""blocks.py: the own analog layouts of the PLL tile (kit hook `blocks`, run by `python -m kit.tt <tile.yaml> prepare`
in its changeset, before the macros and assemble.py).

    pll_cp     sky130_ana_ip/ana_cp flattened, its one psdm box split (a PACKAGE-DEFECT WORKAROUND, see below)
    pll_lf     the loop filter (148 x 108.7 um)
    pll_decap  the supply decap (106.3 x 27.4 um)
    pll_ana    the analog core (161.2 x 212 um): bias, PFD, pll_cp, pll_lf, VCO, decap, T-switch

Each cell is drawn into an EMPTY cell of the library (ctx.lib): one batch per cell (one step of the changeset, one
restore point), every shape a literal tool call (add_box, add_label, place_pcell, place_cell). A cell the library
has already (a layout in the working copy) is kept: delete it in the changeset first to redraw it. Every coordinate is
in um in the cell's own frame. The geometry is scripts/build_tt_pll.py's (the legacy build, phase 2; deleted at the
P2c switch, in git history) call for call:
`python -m kit.tt <tile.yaml> xor --changeset ID --against <published GDS>` proves it (V1).

The pin positions of the package cells pll_ana wires to (ana_pfd REF, ana_cp UP, ...) are literals here: they were
read from the locked packages (sky130_ana_ip 0.3.x) by the legacy build; a package update that moves a pin breaks
this cell's LVS and the XOR, not silently its wiring.

pll_cp (package-defect workaround, until sky130_ip fixes ana_cp, issue S1): TT's precheck runs a newer
sky130A_mr.drc than Undine's PDK, with MR_licon.SP.6 ("poly licon and psdm must not overlap"). ana_cp draws one psdm
box over its two mirrored rows of pfet_01v8 W 4 L 2 (x 0.99..21.24, y 27.905..37.095), over the 30 gate contacts of
the row between them (y 32.31..32.48). pll_cp splits that box at y 32.20 / 32.59 (licon +- 0.11 um): the psdm still
encloses both diffusions (psdm.5a 0.125 um: 0.17 / 0.38 here) and the gap (0.39 um) meets psdm.2 (0.38 um).
Everything else is the package's geometry, flattened (the children's texts left out: ana_cp's own labels name the
pins). Delete pll_cp, its schematic copy (cells.py) and this function once the package has the fix.
"""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def _sibling(name: str):
    """A module of this library folder (cells.py: the one VALUES dict), loaded by path: kit hooks are no package."""
    key = f"soc_tt_pll_{name}"
    if key not in sys.modules:
        spec = importlib.util.spec_from_file_location(key, HERE / f"{name}.py")
        mod = importlib.util.module_from_spec(spec)
        sys.modules[key] = mod
        spec.loader.exec_module(mod)
    return sys.modules[key]


VALUES = _sibling("cells").VALUES
LF, DECAP = VALUES["lf"], VALUES["decap"]
ANA, DIG = "sky130_ana_ip", "sky130_dig_ip"

# ------------------------------------------------------------------------------------------------ drawing helper
# sky130 layers (drawing, label, pin) and the via stack of the legacy build (scripts/ttlib.py Tile.stack): the same
# rule values, so the shapes are the same to the nm. Undine's add_via draws its own pads (other enclosures).
GRID = 0.005
LAYERS = {"li": ("67/20", "67/5", "67/16"), "met1": ("68/20", "68/5", "68/16"), "met2": ("69/20", "69/5", "69/16"),
          "met3": ("70/20", "70/5", "70/16"), "met4": ("71/20", "71/5", "71/16"), "prb": ("235/4", None, None)}
METALS = ["li", "met1", "met2", "met3", "met4"]
# cut between METALS[i] and METALS[i+1]: (layer, size, space, enclosure below, enclosure above), the enclosures taken
# symmetric at the larger ("one of two adjacent sides") value so that Magic and KLayout both accept them
CUTS = [("67/44", 0.17, 0.19, 0.0, 0.06), ("68/44", 0.15, 0.17, 0.085, 0.085), ("69/44", 0.20, 0.20, 0.085, 0.065),
        ("70/44", 0.20, 0.20, 0.09, 0.065)]
MIN_AREA = {"li": 0.0561, "met1": 0.083, "met2": 0.0676, "met3": 0.24, "met4": 0.24}
MIN_WIDTH = {"li": 0.17, "met1": 0.14, "met2": 0.14, "met3": 0.3, "met4": 0.3}
BATCH = 1500                                    # ops per batch call (Undine's limit is 2000)


def snap(v: float) -> float:
    return round(round(v / GRID) * GRID, 3)


def center(b) -> tuple[float, float]:
    return snap((b[0] + b[2]) / 2), snap((b[1] + b[3]) / 2)


class Draw:
    """The tool calls that draw one cell, sent as batch steps by flush(). box / text / stack / pcell / place take um in
    the cell's frame; rot is in quarter turns counter-clockwise (place_cell / place_pcell get degrees)."""

    def __init__(self, ctx, cell: str, die: tuple[float, float], what: str):
        self.ctx, self.cell, self.die, self.what = ctx, cell, die, what
        self.ops: list[dict] = []
        self.n_shapes = 0

    def _op(self, tool: str, **args) -> None:
        self.ops.append({"tool": tool, "args": {"lib": self.ctx.lib, "cell": self.cell, **args,
                                                 "reason": f"{self.ctx.reason}: {self.what}"}})

    def create(self) -> None:
        self._op("create_cell", views=["layout"])

    def box(self, layer: str, x1: float, y1: float, x2: float, y2: float) -> None:
        x1, x2 = sorted((snap(x1), snap(x2)))
        y1, y2 = sorted((snap(y1), snap(y2)))
        if x2 - x1 <= 0 or y2 - y1 <= 0:
            raise ValueError(f"{self.cell}: empty box on {layer}: {x1},{y1} {x2},{y2}")
        if x1 < 0 or y1 < 0 or x2 > self.die[0] or y2 > self.die[1]:
            raise ValueError(f"{self.cell}: box on {layer} leaves the cell: {x1},{y1} {x2},{y2}")
        self._op("add_box", layer=LAYERS[layer][0] if layer in LAYERS else layer, box=[x1, y1, x2, y2])
        self.n_shapes += 1

    def text(self, layer: str, s: str, x: float, y: float) -> None:
        self._op("add_label", layer=LAYERS[layer][1] if layer in LAYERS else layer, text=s, x=snap(x), y=snap(y))

    def stack(self, lo: str, hi: str, cx: float, cy: float, nx: int = 1, ny: int = 1, pads: bool = True,
              pad_lo: bool = True, pad_hi: bool = True, min_pad: dict | None = None) -> None:
        """Via stack from metal lo to hi centred on (cx, cy), nx x ny cuts per level, a pad on every metal it touches
        (minimum enclosure; minimum area on the metals in between; pad_lo / pad_hi: also on the end layers)."""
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

    def pcell(self, pcell: str, params: dict, rot: int, mirror: bool, x: float, y: float) -> None:
        self._op("place_pcell", pcell=pcell, params=params, x=snap(x), y=snap(y), rot=90 * (rot & 3), mirror=mirror)

    def place(self, child: str, rot: int, mirror: bool, x: float, y: float, lib: str | None = None,
              name: str | None = None) -> None:
        a = {"child": child, "x": snap(x), "y": snap(y), "rot": 90 * (rot & 3), "mirror": mirror}
        if lib:
            a["child_lib"] = lib
        if name:
            a["name"] = name
        self._op("place_cell", **a)

    def flush(self) -> None:
        ops, self.ops = self.ops, []
        for k in range(0, len(ops), BATCH):
            part = ops[k:k + BATCH]
            self.ctx.call("batch", ops=part, reason=f"{self.ctx.reason}: {self.what} ({len(part)} calls)")
        self.ctx.log(f"  {self.cell}: {len(ops)} calls ({self.n_shapes} boxes)")


def has_layout(ctx, cell: str) -> bool:
    """Whether the library has a layout of `cell` already (in the changeset's working copy)."""
    if getattr(ctx, "dry", False):
        return False
    return (Path(ctx.work) / "libs" / ctx.lib / cell / f"{cell}.oas").is_file()


# ------------------------------------------------------------------------------------------------ pll_cp

CP_PSDM = (0.99, 27.905, 21.24, 37.095)         # ana_cp's psdm box over both pfet rows
CP_CUT = (32.20, 32.59)                         # the band taken out of it (over the gate contacts)


def pll_cp_gds(project_dir: Path, out: Path) -> Path:
    """Writes pll_cp (ana_cp of the locked sky130_ana_ip, flattened, psdm split) as a GDS, checked against the package
    flattened: equal on every layer except psdm in the cut band."""
    import klayout.db as kdb
    deps = Path(project_dir) / ".undine" / "deps" / ANA

    def resolved():
        lay = kdb.Layout()
        lay.read(str(deps / "ana_cp" / "ana_cp.oas"))
        while ghosts := [c.name for c in lay.each_cell() if c.is_ghost_cell()]:
            for g in ghosts:
                lay.read(str(deps / g / f"{g}.oas"))
        return lay

    src = resolved()
    cp = src.cell("ana_cp")
    lo_ = kdb.Layout()
    lo_.dbu = src.dbu
    top = lo_.create_cell("pll_cp")
    box = kdb.DBox(*CP_PSDM)
    psdm = src.find_layer(94, 20)
    found = 0
    for li in src.layer_indexes():
        lo = lo_.layer(src.get_info(li))
        for s in cp.shapes(li).each():
            if li == psdm and s.is_box() and s.dbox == box:
                found += 1
                top.shapes(lo).insert(kdb.DBox(box.left, box.bottom, box.right, CP_CUT[0]))
                top.shapes(lo).insert(kdb.DBox(box.left, CP_CUT[1], box.right, box.top))
                continue
            top.shapes(lo).insert(s)
        it = cp.begin_shapes_rec(li)
        it.min_depth = 1
        while not it.at_end():
            sh = it.shape()
            if not sh.is_text():
                top.shapes(lo).insert(sh.polygon.transformed(it.trans()) if not sh.is_box() else sh.box.transformed(it.trans()))
            it.next()
    if found != 1:
        raise ValueError(f"ana_cp's psdm box {CP_PSDM} found {found} times: the package changed (is the fix in?)")
    ref = resolved()
    ref.cell("ana_cp").flatten(-1, True)
    band = kdb.Region(kdb.DBox(0.99, CP_CUT[0], 21.24, CP_CUT[1]).to_itype(src.dbu))
    for li in src.layer_indexes():
        info = src.get_info(li)
        x = kdb.Region(ref.cell("ana_cp").shapes(ref.find_layer(info))) ^ kdb.Region(top.shapes(lo_.find_layer(info)))
        if x.is_empty() or (info.layer == 94 and info.datatype == 20 and (x - band).is_empty()):
            continue
        raise ValueError(f"pll_cp: {info} differs from the package beyond the psdm cut")
    out.parent.mkdir(parents=True, exist_ok=True)
    lo_.write(str(out))
    return out


def build_cp(ctx) -> None:
    out = Path(ctx.tile.project_dir) / ".undine" / "kit" / f"{ctx.lib}-pll_cp.gds"     # under the server's import root
    if ctx.dry:
        ctx.call("import_layout", path=str(out))
        return
    pll_cp_gds(ctx.tile.project_dir, out)
    ctx.call("import_layout", path=str(out))


# ------------------------------------------------------------------------------------------------ pll_lf
# C1's nMOS: 4 rows of one nfet_01v8 PCell each (W 20 L 4, 33 fingers; gate = VZ: met1 bars over the gate heads joined
# by a met1 column on the west edge; source / drain = VSS: met1 bridges to a p-tap strip above each row, the strips up
# to the met3 plane outside every capm); the MIMs stacked over them (C1: 6 x 30 x 30 in a 2 x 3 block; C2 34 x 34; C3
# 15.5 x 15.5); one met3 VSS plane that is every MIM's bottom plate and also shields VZ; R1 / R3 (res_xhigh_po_1p41,
# len = L - 0.12: the PCell draws the body 0.12 um longer) above the array; met4 straps take C2 / C3 / C1's top plates
# to them; VZ drops to the bottom edge in met2 (x 21.95) for the T-switch.

LF_W, LF_H = 148.0, 108.7
LF_AT = (10.0, 29.5)                    # pll_lf's origin in pll_ana
MOS_X, MOS_NF, MOS_W = 3.0, LF["c1_mos_nf"], LF["c1_mos_w"]
MOS_Y = (2.6, 25.6, 48.6, 71.6)         # row origins (diffusion bottom); gate heads below, p-tap strip 0.4 above
# the floorplan below (row pitch, MIM positions, strap and bar lengths) is drawn for these VALUES: change the
# geometry with them (D9), the asserts stop a VALUES-only edit from drawing a wrong layout silently
assert (LF["c1_mos_w"], LF["c1_mos_l"], LF["c1_mos_nf"]) == (20.0, 4.0, 33), "pll_lf: C1 nMOS geometry is drawn for W 20 L 4 x 33"
assert (LF["c1_mim_w"], LF["c2_mim_w"], LF["c3_mim_w"]) == (30.0, 34.0, 15.5), "pll_lf: MIM positions are drawn for 30 / 34 / 15.5"
MOS_L = MOS_NF * 4.3 + 0.3              # diffusion length 142.2: finger pitch L + 0.3 (L = 4)
_C1, _C2, _C3 = LF["c1_mim_w"], LF["c2_mim_w"], LF["c3_mim_w"]
MIMS = [("C1", _C1, 4.0, 4.5), ("C1", _C1, 37.1, 4.5), ("C1", _C1, 4.0, 36.15), ("C1", _C1, 37.1, 36.15),
        ("C1", _C1, 4.0, 67.8), ("C1", _C1, 37.1, 67.8), ("C2", _C2, 92.0, 4.5), ("C3", _C3, 129.5, 4.5)]
assert len(MOS_Y) == LF["c1_mos_n"] and sum(m[0] == "C1" for m in MIMS) == LF["c1_mim_n"]
C1_LINK_X = (13.0, 46.1)                # met4 links between the C1 top plates of a column (10 um wide)
R1_LEN, R3_LEN = LF["r1_l"] - 0.12, LF["r3_l"] - 0.12
R_YC = 106.8                            # the resistors' centre line
R1_X, R3_X = 94.0, 124.0
VZ_X = 21.95                            # VZ's met2 drop to the cell's bottom edge (pll_ana's T-switch)
PLANE = (2.6, 0.2, 145.6, 99.9)         # the met3 VSS plane (every MIM's bottom plate)
VSS_M4 = (1.35, 52.5)                   # VSS met3 -> met4 stack for pll_ana's bar


def build_lf(c: Draw) -> None:
    # l as an int: the PCell names its variant from the value as written (..._w20p0_l4_nf33_...)
    nfet = {"type": "sky130_fd_pr__nfet_01v8", "w": MOS_W, "l": int(LF["c1_mos_l"]), "nf": MOS_NF, "bulk": "None",
            "gate_con_pos": "bottom"}
    for y in MOS_Y:
        c.pcell("nfet", nfet, 0, False, MOS_X, y)
        # p-tap strip 0.4 um above the row (Magic LU.2: n-diffusion within 15 um of a p-tap), every S / D strip to it
        c.pcell("vias_gen", {"l": MOS_L, "w": 0.5, "start_layer": "p_tap", "end_layer": "metal1"}, 0, False, MOS_X, y + 20.4)
        for k in range(MOS_NF + 1):
            c.box("met1", MOS_X + 0.035 + 4.3 * k, y + 19.7, MOS_X + 0.265 + 4.3 * k, y + 20.6)
        c.box("met1", 1.0, y - 1.18, MOS_X + 142.0, y - 0.25)              # VZ bar over the gate heads
    c.pcell("vias_gen", {"l": MOS_L, "w": 0.5, "start_layer": "p_tap", "end_layer": "metal1"}, 0, False, MOS_X, 0.3)
    c.box("met1", 1.0, 0.6, 1.8, MOS_Y[-1] - 0.25)                         # the VZ column
    for _name, sz, x, y in MIMS:
        c.pcell("mim_cap", {"type": "sky130_fd_pr__model__cap_mim", "w": sz, "l": sz}, 0, False, x, y)
    for ln, x in ((R1_LEN, R1_X), (R3_LEN, R3_X)):
        c.pcell("res_poly", {"type": "sky130_fd_pr__" + LF["r_model"], "len": round(ln, 3)}, 1, False, x, R_YC)
    # VZ on met4: the C1 top plates joined in each column, a bar below them to a stack on the VZ column, and up to R1
    for x1 in C1_LINK_X:
        c.box("met4", x1, 34.1, x1 + 10, 36.7)
        c.box("met4", x1, 65.75, x1 + 10, 68.35)
        c.box("met4", x1, 0.4, x1 + 10, 4.9)
    c.box("met4", 0.6, 0.4, C1_LINK_X[1] + 10, 1.7)
    c.stack("met1", "met4", 1.4, 1.05, nx=1, ny=2)
    c.box("met4", C1_LINK_X[1], 97.0, C1_LINK_X[1] + 10, 101.5)
    c.box("met4", C1_LINK_X[1], 100.0, R1_X - 4.0, 101.5)
    c.box("met1", R1_X - 5.6, 100.0, R1_X - 4.0, R_YC - 0.2)                # R1's west contact (VZ) down to the stack
    c.stack("met1", "met4", R1_X - 4.8, 100.75, nx=2, ny=2)
    c.stack("met1", "met2", VZ_X, MOS_Y[0] - 0.715)                         # VZ down to the bottom edge for pll_ana
    c.box("met2", VZ_X - 0.15, 0.0, VZ_X + 0.15, MOS_Y[0] - 0.5)
    # VSS: every tap strip up to the met3 plane (via stacks outside every capm: capm.8)
    taps = {0.55: (10.0, 50.0, 80.0, 110.0, 140.0), MOS_Y[0] + 20.65: (75.0, 85.0, 135.0, 142.0)}
    for y in MOS_Y[1:]:
        taps[y + 20.65] = (75.0, 100.0, 125.0, 140.0)
    for yt, xs in taps.items():
        for x in xs:
            c.stack("met1", "met3", x, yt, nx=2, ny=1, pad_lo=False)
    c.box("met3", *PLANE)
    c.box("met3", 0.3, 2.4, PLANE[0], PLANE[3])                             # shield over the VZ column
    c.stack("met3", "met4", *VSS_M4, nx=2, ny=3, pad_lo=False)
    # C2 (VCP) and C3 (VCTRL) top plates up to the resistor band; R1: VZ (west) - VCP (east); R3: VCP - VCTRL
    c.box("met4", 106.0, 38.0, 112.0, R_YC + 0.5)
    c.box("met4", 134.0, 19.5, 140.0, R_YC + 0.5)
    c.box("met1", 98.0, R_YC - 0.5, 121.4, R_YC + 0.5)
    c.stack("met1", "met4", 109.0, R_YC, nx=2, ny=2)
    c.box("met1", 126.3, R_YC - 0.5, 137.6, R_YC + 0.5)
    c.stack("met1", "met4", 137.0, R_YC, nx=2, ny=2)
    c.text("met1", "VZ", 1.4, 50.0)
    c.text("met3", "VSS", 80.0, 95.0)
    c.text("met1", "VCP", 104.0, R_YC)
    c.text("met1", "VCTRL", 132.0, R_YC)


# ------------------------------------------------------------------------------------------------ pll_decap
# Two nfet_01v8 PCells W 10 L 4 x 24 fingers with bulk ties and a p-tap strip above each row (gate = VDD: met1 bars over
# the gate heads; source / drain / body = VSS: met2 buses, a met3 plate over the cell).

DC_W, DC_H = 106.3, 27.4
DC_TAP_L = 103.4
DC_ROWS = [(0.6, 2.8), (0.6, 15.8)]
assert (DECAP["w"], DECAP["l"], DECAP["m"]) == (10.0, 4.0, 48), "pll_decap: the two 24-finger rows are drawn for W 10 L 4 x 48"


def build_decap(c: Draw) -> None:
    for x, y in DC_ROWS:
        # DECAP's m 48 as two PCells of 24 fingers; ints, as the variant name has them (..._w10_l4_nf24_...)
        c.pcell("nfet", {"type": "sky130_fd_pr__nfet_01v8", "w": int(DECAP["w"]), "l": int(DECAP["l"]),
                         "nf": DECAP["m"] // len(DC_ROWS), "bulk": "bulk tie", "gate_con_pos": "bottom"}, 0, False, x, y)
        # p-tap strip along the top of the row (Magic LU.2; the PCell's own bulk tie sits at the east end only)
        c.pcell("vias_gen", {"l": DC_TAP_L, "w": 0.5, "start_layer": "p_tap", "end_layer": "metal1"}, 0, False,
                x + 0.0, y + 10.4)
        for k in range(25):
            c.box("met1", x + 0.035 + 4.3 * k, y + 9.7, x + 0.265 + 4.3 * k, y + 10.6)
        c.box("94/20", x + 103.5, y + 10.1, x + 104.075, y + 10.8)       # psdm: bulk tie - strip (psdm.1 notch)
    for x, y in DC_ROWS:
        c.box("met1", x + 0.3, y - 1.18, 105.8, y - 0.25)                 # gate heads (two heights) -> VDD bar
        c.box("li", x + 103.265, y + 0.155, x + 103.81, y + 9.845)        # bulk tie li -> the last S / D strip
        for yb in (3.0, 7.0):
            c.box("met2", x - 0.1, y + yb - 0.4, x + 104.0, y + yb + 0.4)   # 0.8 wide: m2.4 / m2.5 around 1 x 2 via1
            for k in range(25):
                c.stack("met1", "met2", x + 0.15 + 4.3 * k, y + yb, nx=1, ny=2, pad_hi=False)
            for xv in (7.2, 28.7, 50.2, 71.7, 93.2):
                c.stack("met2", "met3", xv, y + yb, nx=2, ny=1, pads=False)
    c.box("met1", 105.0, DC_ROWS[0][1] - 1.18, 105.8, DC_ROWS[1][1] - 0.25)
    c.box("met3", 0.5, 1.4, 104.8, 26.2)
    c.text("met1", "VDD", 105.4, 8.0)
    c.text("met3", "VSS", 50.0, 25.0)


# ------------------------------------------------------------------------------------------------ pll_ana
# Package cells (ana_ibias_bmr, ana_pfd, ana_vco_cs mirrored so that OUT faces west and VCTRL east, three ana_tgate as
# the T-switch), pll_cp, pll_lf, pll_decap; met4 straps VDD (x 1..3) / VSS (x 4..6) on the west edge, every cell rail run
# west to them in met1 (or down to the VSS met4 bar at y 142); the signal pins REF / FB / TAP_EN / TAP_EN_N / VCO on
# met3 at the west edge at the heights of the glue's east pins (tile y = 5 + local y), UA on met2.

ANA_W, ANA_H = 161.2, 212.0
ANA_AT = (163.0, 5.0)                   # pll_ana's origin in the tile
PIN_Y = {"TAP_EN_N": 155.82, "TAP_EN": 169.42, "FB": 183.02, "REF": 196.62, "VCO": 210.22}   # = glue E pins - 5
UA_Y = 18.12
VDD_X, VSS_X = 2.0, 5.0                 # strap centres
# (instance, cell, library or None for this one, quarter turns, mirror, x, y)
ANA_CELLS = [("xlf", "pll_lf", None, 0, False, *LF_AT), ("xdcap", "pll_decap", None, 0, False, 35.4, 0.0),
             ("xtap3", "ana_tgate", ANA, 0, False, 11.0, 3.0), ("xtap2", "ana_tgate", ANA, 0, False, 11.0, 12.0),
             ("xtap1", "ana_tgate", ANA, 0, False, 11.0, 21.0), ("xbmr", "ana_ibias_bmr", ANA, 0, False, 12.8, 142.9),
             ("xcp", "pll_cp", None, 0, False, 60.0, 163.0), ("xpfd", "ana_pfd", ANA, 0, False, 24.0, 179.0),
             ("xvco", "ana_vco_cs", ANA, 2, True, 158.7, 148.0)]
# Pins of the placed cells, in pll_ana's frame (box: x1, y1, x2, y2; pt: the label): read from the locked packages
# and pll_cp by the legacy build (ttlib Inst.pin / pin_pt), unchanged since sky130_ana_ip 0.2
PIN = {("xtap1", "B"): (24.28, 26.18, 26.5, 26.44), ("xtap2", "B"): (24.28, 17.18, 26.5, 17.44),
       ("xtap3", "B"): (24.28, 8.18, 26.5, 8.44),
       ("xpfd", "REF"): (24.28, 191.27, 35.535, 191.53), ("xpfd", "FB"): (24.28, 182.12, 35.535, 182.38),
       ("xpfd", "UP"): (53.84, 191.77, 55.92, 192.03), ("xpfd", "DN"): (53.84, 182.62, 55.92, 182.88),
       ("xcp", "UP"): (60.115, 174.535, 60.485, 174.815), ("xcp", "DN"): (60.465, 164.96, 60.835, 165.24),
       ("xcp", "IBIAS"): (60.1, 165.44, 68.4, 168.67), ("xcp", "OUT"): (110.815, 163.46, 111.185, 163.74),
       ("xbmr", "IOUT_P0"): (17.255, 166.7, 56.0, 167.3),
       ("xvco", "OUT"): (114.03, 152.46, 115.36, 152.74), ("xvco", "VCTRL"): (152.745, 149.02, 158.92, 149.28)}
PIN_PT = {("xtap1", "A"): (11.15, 27.12), ("xtap2", "A"): (11.15, 18.12), ("xtap3", "A"): (11.15, 9.12)}
TAP_Y = {"xtap1": 21.0, "xtap2": 12.0, "xtap3": 3.0}


def build_ana(c: Draw) -> None:
    for name, cell, lib, rot, mir, x, y in ANA_CELLS:
        c.place(cell, rot, mir, x, y, lib=lib, name=name)
    # power straps
    c.box("met4", VDD_X - 1, 0.5, VDD_X + 1, ANA_H - 0.5)
    c.box("met4", VSS_X - 1, 0.5, VSS_X + 1, ANA_H - 0.5)
    c.text("met4", "VDD", VDD_X, 100.0)
    c.text("met4", "VSS", VSS_X, 100.0)

    def rail(net: str, y1: float, y2: float, x_to: float, ny: int = 2) -> None:
        sx = VDD_X if net == "VDD" else VSS_X
        c.box("met1", sx - 0.7, y1, x_to, y2)
        c.stack("met1", "met4", sx, snap((y1 + y2) / 2), nx=1, ny=ny)

    # decap gates (VDD) along the bottom; tgate rails; bmr / PFD / cp rails
    rail("VDD", 1.62, 2.55, 36.6)
    for n in ("xtap3", "xtap2", "xtap1"):
        y0 = TAP_Y[n]
        rail("VSS", y0 + 0.4, y0 + 2.5, 11.3)
        rail("VDD", y0 + 4.0, y0 + 6.6, 11.3)
    rail("VSS", 146.2, 147.5, 12.0)
    rail("VDD", 175.4, 176.6, 12.0)
    rail("VSS", 179.3, 181.0, 24.3)
    rail("VDD", 194.9, 196.0, 24.3)
    c.box("met1", 22.0, 194.9, 24.3, 196.7)                                 # the PFD's VDD is only y 196.18.. at x 24
    rail("VDD", 201.4, 202.8, 60.3)
    # VSS met4 bar over the lf (cp and VCO VSS stubs), lf VSS bar
    c.box("met4", VSS_X - 1, 142.0, 158.5, 143.5)
    c.box("met1", 64.0, 142.3, 72.0, 163.5)
    c.stack("met1", "met4", 68.0, 142.75, nx=3, ny=2)
    c.box("met1", 120.0, 142.3, 126.0, 148.3)
    c.stack("met1", "met4", 123.0, 142.75, nx=3, ny=2)
    c.box("met4", VSS_X - 1, LF_AT[1] + VSS_M4[1] - 0.8, LF_AT[0] + 2.4, LF_AT[1] + VSS_M4[1] + 0.8)
    # decap plate (VSS) west to the VSS strap in met3 (not into the lf's plane: a parent shape on a MIM's bottom plate
    # makes KLayout's hierarchical extraction take the MIMs out of pll_lf)
    c.box("met3", VSS_X - 0.6, 1.0, 36.5, 2.2)
    c.stack("met3", "met4", VSS_X, 1.6, nx=2, ny=2, pads=False)
    # VCO VDD: from the cp's VDD rail over the cp to the VCO's east end
    c.box("met1", 80.0, 201.4, 84.0, 205.0)
    c.box("met1", 80.0, 204.0, 160.6, 205.0)
    c.box("met1", 159.6, 159.0, 160.6, 205.0)
    c.box("met1", 158.0, 159.0, 160.6, 161.5)                               # the VCO's VDD rail is only y 160.7..161.5
    # T-switch: xtap1 A = mid, B = vz; xtap2 A = UA, B = mid; xtap3 A = VSS, B = mid; EN from the west
    c.stack("met2", "met3", 26.0, center(PIN["xtap3", "B"])[1])
    c.stack("met2", "met3", 26.0, center(PIN["xtap2", "B"])[1])
    ya1 = PIN_PT["xtap1", "A"][1]
    c.box("met3", 25.85, center(PIN["xtap3", "B"])[1] - 0.2, 26.15, ya1 + 0.15)
    c.box("met3", 11.8, ya1 - 0.15, 26.15, ya1 + 0.15)
    c.stack("met2", "met3", 12.2, ya1)
    yb1 = center(PIN["xtap1", "B"])[1]
    xz = LF_AT[0] + VZ_X                                                    # the lf's VZ drop (met2)
    c.box("met2", 25.0, yb1 - 0.14, xz + 0.15, yb1 + 0.14)
    c.box("met2", xz - 0.15, yb1 - 0.14, xz + 0.15, LF_AT[1] + 0.3)
    ya2 = PIN_PT["xtap2", "A"][1]
    assert abs(ya2 - UA_Y) < 1e-6, ya2
    c.box("met2", 0.0, UA_Y - 0.15, 11.6, UA_Y + 0.15)
    ya3 = PIN_PT["xtap3", "A"][1]
    c.box("met2", VSS_X - 0.2, ya3 - 0.15, 11.6, ya3 + 0.15)
    c.stack("met2", "met4", VSS_X, ya3)
    for n, xv in (("xtap1", 9.5), ("xtap2", 9.5), ("xtap3", 8.0)):         # TAP_EN (the higher pin) east: no crossing
        ye = snap(TAP_Y[n] + 3.2)
        c.stack("met2", "met3", xv, ye)
        c.box("met2", xv - 0.2, ye - 0.14, 11.9, ye + 0.14)
    c.box("met3", 0.0, PIN_Y["TAP_EN"] - 0.2, 9.7, PIN_Y["TAP_EN"] + 0.2)
    c.box("met3", 9.3, TAP_Y["xtap2"] + 3.0, 9.7, PIN_Y["TAP_EN"] + 0.2)
    c.box("met3", 0.0, PIN_Y["TAP_EN_N"] - 0.2, 8.2, PIN_Y["TAP_EN_N"] + 0.2)
    c.box("met3", 7.8, TAP_Y["xtap3"] + 3.0, 8.2, PIN_Y["TAP_EN_N"] + 0.2)
    # REF / FB -> PFD; PFD UP / DN -> cp (met3 risers west of the cp); bmr IOUT_P0 -> cp IBIAS
    yr, yf = center(PIN["xpfd", "REF"])[1], center(PIN["xpfd", "FB"])[1]
    c.box("met3", 0.0, PIN_Y["REF"] - 0.2, 21.2, PIN_Y["REF"] + 0.2)
    c.box("met3", 20.8, yr - 0.1, 21.2, PIN_Y["REF"] + 0.2)
    c.stack("met2", "met3", 21.0, yr)
    c.box("met2", 20.8, yr - 0.14, 24.6, yr + 0.14)
    c.box("met3", 0.0, PIN_Y["FB"] - 0.2, 19.7, PIN_Y["FB"] + 0.2)
    c.box("met3", 19.3, yf - 0.1, 19.7, PIN_Y["FB"] + 0.2)
    c.stack("met2", "met3", 19.5, yf)
    c.box("met2", 19.3, yf - 0.14, 24.6, yf + 0.14)
    for pin, xr in (("UP", 57.5), ("DN", 58.8)):
        ys, yd = center(PIN["xpfd", pin])[1], center(PIN["xcp", pin])[1]
        xd = PIN["xcp", pin][2]
        c.box("met2", 55.6, ys - 0.14, xr + 0.19, ys + 0.14)
        c.stack("met2", "met3", xr, ys)
        c.box("met3", xr - 0.15, yd - 0.1, xr + 0.15, ys + 0.1)
        c.stack("met2", "met3", xr, yd)
        c.box("met2", xr - 0.2, yd - 0.14, xd, yd + 0.14)
    yi = center(PIN["xbmr", "IOUT_P0"])[1]
    assert PIN["xcp", "IBIAS"][1] + 0.3 < yi < PIN["xcp", "IBIAS"][3] - 0.3
    c.box("met2", 55.8, yi - 0.25, 60.4, yi + 0.25)
    # VCO OUT -> the VCO pin (met3 up the cp's east side, along the top); VCP: cp OUT -> lf; VCTRL: lf -> VCO
    vo = center(PIN["xvco", "OUT"])
    c.box("met2", 112.4, vo[1] - 0.14, PIN["xvco", "OUT"][0] + 0.6, vo[1] + 0.14)
    c.stack("met2", "met3", 112.6, vo[1])
    c.box("met3", 112.4, vo[1] - 0.2, 112.8, PIN_Y["VCO"] + 0.2)
    c.box("met3", 0.0, PIN_Y["VCO"] - 0.2, 112.8, PIN_Y["VCO"] + 0.2)
    co = center(PIN["xcp", "OUT"])
    yvcp = LF_AT[1] + R_YC
    c.box("met2", co[0] - 0.15, yvcp - 0.3, co[0] + 0.15, co[1] + 0.1)
    c.stack("met1", "met2", co[0], yvcp)
    xvc = LF_AT[0] + 137.0
    vc = PIN["xvco", "VCTRL"]
    c.box("met2", xvc - 0.2, yvcp - 0.15, 155.15, yvcp + 0.15)
    c.box("met2", 154.85, yvcp - 0.15, 155.15, center(vc)[1] + 0.1)
    assert vc[0] < 155.0 < vc[2], vc
    # shields (VSS met3 over the met2 runs): VCTRL lf -> VCO, tied to the VSS met4 bar; VZ lf -> T-switch, tied to the
    # decap plate (VZ inside pll_lf runs in met1 under its met3 plane)
    c.box("met3", 147.75, yvcp - 0.5, 155.6, yvcp + 0.5)
    c.box("met3", 154.5, yvcp - 0.5, 155.6, 147.6)
    c.stack("met3", "met4", 155.05, 142.75, nx=2, ny=2, pads=False)
    c.box("met3", 26.6, yb1 - 0.5, 36.5, LF_AT[1] - 0.2)
    for n in PIN_Y:
        c.text("met3", n, 0.3, PIN_Y[n])
    c.text("met2", "UA", 0.3, UA_Y)


# ------------------------------------------------------------------------------------------------ the hook

CELLS = [("pll_lf", (LF_W, LF_H), build_lf, "pll_lf: loop filter (nMOS C1 rows, MIMs, R1 / R3)"),
         ("pll_decap", (DC_W, DC_H), build_decap, "pll_decap: supply decap (two nMOS rows)"),
         ("pll_ana", (ANA_W, ANA_H), build_ana, "pll_ana: analog core (bias, PFD, cp, lf, VCO, decap, T-switch)")]


def blocks(ctx) -> None:
    """kit hook: pll_cp (imported), then pll_lf, pll_decap and pll_ana (one batch each) into ctx.lib."""
    if has_layout(ctx, "pll_cp"):
        ctx.log("  pll_cp: the library has it; kept")
    else:
        build_cp(ctx)
    for cell, die, fn, what in CELLS:
        if has_layout(ctx, cell):
            ctx.log(f"  {cell}: the library has it; kept (delete it in the changeset to redraw)")
            continue
        d = Draw(ctx, cell, die, what)
        d.create()
        fn(d)
        d.flush()
