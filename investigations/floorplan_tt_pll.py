"""floorplan_tt_pll: the floorplan study of tt_um_kadomoto_pll (library soc_tt_pll, phase 1): block sizes, a 1x2
placement, its area budget, gaps and main routes, and the same blocks on a 2x2 tile for comparison.

Superseded by the phase-2 layout (scripts/build_tt_pll.py, 2x2): the review of this study found that its 1x2
placement did not hold against the real geometry (dig_clk_div's inputs are at a 4.08 um pitch on met3, the glue's
were met4 at 3.68 um; three gaps under MIN_GAP were not flagged; the pll_lf MIMs did not fit its 68 x 110 um
estimate; the real filter is 148 x 108.7 um). It is kept as the record of the phase-1 decision; gaps under MIN_GAP
are now reported as problems.

    python3 investigations/floorplan_tt_pll.py [--png libs/soc_tt_pll/floorplan_tt_pll.png]

Sizes (um): the package cells from their layouts (.undine/deps/*/<cell>.oas bounding boxes, measured once and
written here), tt_pll_glue from its LibreLane die (flows/tt_pll_glue.yaml), pll_lf / pll_decap estimated from
their devices (not drawn yet: phase 2). Tile frame from Undine's tt_template: 1x2 = 161 x 225.76, 2x2 = 334.88 x
225.76; VGND / VDPWR stripes at x 154 / 157 (2 um, ttlib.Tile.frame), the TT pins on the top edge, ua[0] at the
bottom edge x 151.81 .. 152.71.
"""
from __future__ import annotations

import argparse
import itertools
import math

TILE = {"1x2": (161.0, 225.76), "2x2": (334.88, 225.76)}
def stripes(W: float) -> list[tuple[str, float, float]]:
    """ttlib.Tile.frame's default stripes: VGND / VDPWR 7 and 4 um from the east edge, 2 um wide."""
    return [("VGND", W - 7.0, W - 5.0), ("VDPWR", W - 4.0, W - 2.0)]
MARGIN = 2.0                                    # keep-out from the tile edge (template pins / boundary)
MIN_GAP = 2.0                                   # the least gap between two blocks (a routing lane on met2 / met3)

# name: (w, h, how the size is known)
BLOCKS = {
    "tt_pll_glue": (77.28, 70.72, "LibreLane die (28 TT pin slots x 26 rows)"),
    "dig_clk_div": (80.0, 80.0, "package layout (hardened, sky130_dig_ip)"),
    "pll_lf": (68.0, 110.0, "estimate: 10 x cap_var_hvt 135/4 (5400 um2 gate, 27 fingers of 5 um each) + 37 % for "
                           "contacts / well; C1M, C2, C3 (4572 um2 MIM) stacked over the varactors; R1 / R3 1.3 x 2.2 um"),
    "ana_cp": (51.55, 40.02, "package layout"),
    "ana_ibias_bmr": (44.3, 30.4, "package layout"),
    "ana_pfd": (32.2, 17.9, "package layout"),
    "ana_vco_cs": (44.95, 13.9, "package layout"),
    "ana_tgate": (15.5, 7.62, "package layout"),
    "diode_2": (0.92, 2.72, "sky130_fd_sc_hd__diode_2 (+ tap / fill: one site row)"),
    "pll_decap": (50.0, 32.0, "estimate: 24 x nfet 10/4 (960 um2 gate) + contacts / guard ring"),
    "tie_row": (44.16, 2.72, "16 conb_1 (+ taps, fills) under uio_oe[7] .. uio_out[0], ttlib.tie_row"),
}

# 1x2 placement: name -> (x0, y0, rot) with rot in quarter turns clockwise (dig_clk_div turned once: its W-edge
# inputs face N, up to the glue's S pins; its E-edge outputs clk_out / tick face S)
PLACE_1X2 = {
    "tt_pll_glue": (74.52, 155.04, 0),           # top edge = tile top: its N pins are the TT pins uo_out[7] .. ena
    "dig_clk_div": (72.0, 74.0, 1),
    "pll_lf": (2.0, 2.0, 0),
    "ana_tgate": (76.0, 2.0, 0),
    "pll_decap": (100.0, 2.0, 0),
    "ana_ibias_bmr": (100.0, 36.0, 0),
    "diode_2": (151.0, 2.0, 0),
    "ana_cp": (2.0, 114.0, 0),
    "ana_pfd": (2.0, 156.0, 0),
    "ana_vco_cs": (2.0, 176.0, 0),
    "tie_row": (29.9, 220.0, 0),
}

# the nets that matter, with their two ends as (block, side) -> a Manhattan length estimate between block edges
ROUTES = [
    ("ref_pfd / fb_pfd", "tt_pll_glue", "ana_pfd", "W edge of the glue to the PFD inputs"),
    ("vco", "ana_vco_cs", "tt_pll_glue", "VCO OUT (E) to the glue's W pin"),
    ("dclk, drst_n, den, div[15:0]", "tt_pll_glue", "dig_clk_div", "straight down: glue S pins over the turned "
                                                                     "divider's N-edge inputs"),
    ("fb, fb_tick", "dig_clk_div", "tt_pll_glue", "divider S edge -> channel x 70..72 -> glue W edge (~100 um "
                                                             "around the divider; the estimate counts the edge gap only)"),
    ("up / dn", "ana_pfd", "ana_cp", "PFD (E) down to the CP inputs (W)"),
    ("vcp", "ana_cp", "pll_lf", "CP OUT (bottom) straight down to the filter's VCP (top)"),
    ("vctrl", "pll_lf", "ana_vco_cs", "filter VCTRL (top) up the channel x 55..70 east of the CP to the VCO"),
    ("vz", "pll_lf", "ana_tgate", "filter VZ (E) to tgate A"),
    ("ua[0]", "ana_tgate", "diode_2", "tgate B along the bottom to the diode at the ua[0] pin (x 152, y 0)"),
    ("ibias", "ana_ibias_bmr", "ana_cp", "bmr IOUT_P0 (bottom right) to CP IBIAS (W): a bias current, ~90 um"),
    ("tap_en", "tt_pll_glue", "ana_tgate", "static: down the right channel x 152..154"),
]


def rect(name: str, place: dict) -> tuple[float, float, float, float]:
    w, h, _ = BLOCKS[name]
    x0, y0, rot = place[name]
    if rot % 2:
        w, h = h, w
    return (x0, y0, x0 + w, y0 + h)


def gap(a, b) -> float:
    dx = max(b[0] - a[2], a[0] - b[2], 0.0)
    dy = max(b[1] - a[3], a[1] - b[3], 0.0)
    if dx == 0 and dy == 0:
        # overlap (negative) or touching
        ox = min(a[2], b[2]) - max(a[0], b[0])
        oy = min(a[3], b[3]) - max(a[1], b[1])
        return -min(ox, oy) if ox > 0 and oy > 0 else 0.0
    return math.hypot(dx, dy) if dx and dy else dx + dy


def edge_dist(a, b) -> float:
    """Manhattan distance between the centres of the facing edges, a rough route length."""
    ca = ((a[0] + a[2]) / 2, (a[1] + a[3]) / 2)
    cb = ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2)
    dx = max(abs(ca[0] - cb[0]) - (a[2] - a[0] + b[2] - b[0]) / 2, 0)
    dy = max(abs(ca[1] - cb[1]) - (a[3] - a[1] + b[3] - b[1]) / 2, 0)
    return dx + dy


def study(tile: str, place: dict) -> dict:
    W, H = TILE[tile]
    rs = {n: rect(n, place) for n in place}
    problems = []
    for n, r in rs.items():
        if r[3] > H + 1e-6:
            problems.append(f"{n} past the top edge")
        if n != "tt_pll_glue" and (r[0] < MARGIN - 1e-6 or r[1] < MARGIN - 1e-6 or r[3] > H - MARGIN + 1e-6):
            problems.append(f"{n} inside the {MARGIN} um edge keep-out")
        if r[2] > W - MARGIN + 1e-6:
            problems.append(f"{n} past the east edge")
        for s, x0, x1 in stripes(W):
            if r[0] < x1 and r[2] > x0:
                problems.append(f"{n} under the {s} stripe")
    gaps = {}
    for a, b in itertools.combinations(rs, 2):
        g = gap(rs[a], rs[b])
        gaps[(a, b)] = g
        if g < 0:
            problems.append(f"{a} overlaps {b} by {-g:.2f} um")
        elif g < MIN_GAP - 1e-6:                    # phase-2 review: the gap rule was printed but not enforced
            problems.append(f"{a} / {b} gap {g:.2f} um < MIN_GAP {MIN_GAP} um")
    area_tile = W * H
    area_blocks = sum(BLOCKS[n][0] * BLOCKS[n][1] for n in place)
    area_stripes = sum((x1 - x0) * (H - 10) for _, x0, x1 in stripes(W))
    usable = (W - 2 * MARGIN) * (H - 2 * MARGIN)
    close = sorted(((g, a, b) for (a, b), g in gaps.items() if 0 <= g < 6), key=lambda t: t[0])
    routes = [(net, a, b, edge_dist(rs[a], rs[b]), why) for net, a, b, why in ROUTES]
    return {"tile": tile, "W": W, "H": H, "rects": rs, "problems": problems, "area_tile": area_tile,
            "area_blocks": area_blocks, "area_stripes": area_stripes, "usable": usable,
            "util": (area_blocks + area_stripes) / area_tile, "util_usable": area_blocks / (usable - area_stripes),
            "close": close, "routes": routes}


def place_2x2() -> dict:
    """The same blocks on a 2x2 tile (the TT pins and ua[0] at the same x as on 1x2; the stripes move with the east
    edge to x 327.88 / 330.88): the divider east of the glue, the analog chain in a row along the bottom."""
    return {
        "tt_pll_glue": (74.52, 155.04, 0),
        "dig_clk_div": (160.0, 130.0, 0),
        "pll_lf": (160.0, 2.0, 0),
        "pll_decap": (260.0, 2.0, 0),
        "ana_tgate": (134.0, 10.0, 0),
        "diode_2": (150.0, 2.0, 0),
        "ana_cp": (100.0, 30.0, 0),
        "ana_ibias_bmr": (50.0, 30.0, 0),
        "ana_pfd": (100.0, 90.0, 0),
        "ana_vco_cs": (100.0, 120.0, 0),
        "tie_row": (29.9, 220.0, 0),
    }


def report(s: dict) -> None:
    print(f"== {s['tile']}: {s['W']} x {s['H']} um = {s['area_tile']:.0f} um2")
    for n, r in s["rects"].items():
        w, h, how = BLOCKS[n]
        print(f"  {n:14s} x {r[0]:7.2f} .. {r[2]:7.2f}  y {r[1]:7.2f} .. {r[3]:7.2f}  {w * h:7.0f} um2  ({how})")
    print(f"  blocks {s['area_blocks']:.0f} um2 + stripes {s['area_stripes']:.0f} um2 = "
          f"{100 * s['util']:.1f} % of the tile ({100 * s['util_usable']:.1f} % of the area inside the keep-out "
          f"less the stripes)")
    print("  closest pairs (gap < 6 um):", ", ".join(f"{a}/{b} {g:.2f}" for g, a, b in s["close"]) or "none")
    print("  routes (edge-to-edge Manhattan estimate):")
    for net, a, b, d, why in s["routes"]:
        print(f"    {net:28s} {d:6.1f} um  {why}")
    print("  problems:", "; ".join(s["problems"]) or "none")


def draw(studies: list[dict], path: str) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle
    colors = {"tt_pll_glue": "#4c78a8", "dig_clk_div": "#72b7b2", "pll_lf": "#e45756", "pll_decap": "#f2a541",
              "tie_row": "#9d755d"}
    fig, axes = plt.subplots(1, len(studies), figsize=(5 + 4 * len(studies), 7),
                             gridspec_kw={"width_ratios": [s["W"] for s in studies]})
    for ax, s in zip(axes, studies):
        ax.add_patch(Rectangle((0, 0), s["W"], s["H"], fill=False, lw=1.5, ec="black"))
        for name, x0, x1 in stripes(s["W"]):
            ax.add_patch(Rectangle((x0, 5), x1 - x0, s["H"] - 10, color="#bbbbbb"))
        for n, r in s["rects"].items():
            c = colors.get(n, "#54a24b")
            ax.add_patch(Rectangle((r[0], r[1]), r[2] - r[0], r[3] - r[1], fc=c, ec="black", alpha=0.75, lw=0.8))
            fs = 7 if (r[2] - r[0]) > 30 else 5
            ax.text((r[0] + r[2]) / 2, (r[1] + r[3]) / 2, n.replace("ana_", "").replace("pll_", ""), ha="center",
                    va="center", fontsize=fs)
        ax.plot([152.26], [0.5], marker="^", color="red")
        ax.text(152.26, 4, "ua[0]", fontsize=6, ha="center", color="red")
        ax.plot([74.98, 146.74], [225.3, 225.3], color="blue", lw=3)
        ax.text(110, 228, "TT pins uo_out[7] .. ena", fontsize=6, ha="center", color="blue")
        ax.set_xlim(-5, s["W"] + 5)
        ax.set_ylim(-5, s["H"] + 10)
        ax.set_aspect("equal")
        ax.set_title(f"{s['tile']}: {100 * s['util']:.0f} % used")
        ax.tick_params(labelsize=7)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    print(f"wrote {path}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--png")
    a = ap.parse_args()
    s1 = study("1x2", PLACE_1X2)
    s2 = study("2x2", place_2x2())
    report(s1)
    report(s2)
    if a.png:
        draw([s1, s2], a.png)
