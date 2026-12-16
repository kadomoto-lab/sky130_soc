# kit/caravel/rows.py: standard-cell rows of a Caravel user_project_wrapper only where the wrapper needs cells.
#
#   klayout -b -r kit/caravel/rows.py -rd deffile=<trial run DEF> -rd flow=flows/user_project_wrapper.yaml
#           [-rd keepout=15] [-rd min_width=20] [-rd box_rows=12] [-rd below=15] [-rd margin=8]
#           [-rd strap_min=1.6] [-rd pair_gap=30] [-rd power=vccd1] [-rd ground=vssd1] [-rd out=FILE]
#
# The recipe (kit/caravel/README.md, "Row islands"): a wrapper whose resizer puts repeaters or diodes on the long pad /
# Wishbone / LA wires needs rows, taps, rails and fill. Rows over the whole 2920 x 3520 um user area give ~870k
# instances (mostly fillers and taps), which Magic reads for more than half an hour in every DRC step of LibreLane, the
# sign-off and cf-precheck. So: run the wrapper flow once with rows everywhere (a trial run, cancelled after the
# placement / fill step), then run this script on that run's DEF. It keeps rows only in boxes where the trial placed
# cells: the repair puts each repeater at a fixed point of its net's route (the macro pins and the wrapper pins do not
# move), so a run with these rows places them in the same places.
# Each box is box_rows rows high (starting `below` um under the cell) and spans the nearest power / ground met4 strap
# pair of the template's PDN (straps at least strap_min um wide, at most pair_gap um apart): a row island without a
# strap is a floating supply (OpenROAD PSM-0069). Boxes are merged, kept `keepout` um clear of the macros (their halo
# cuts rows too and would leave slivers that cannot hold an endcap: DPL-0004), widened by `margin` um each side, and
# pieces narrower than min_width um are dropped. Everything else of the core area becomes FP_OBSTRUCTIONS.
# The row height and the site width are read from the DEF's ROW lines; the macros' sizes from the LEFs under the run's
# macros/ directory.
# Writes the block between "  # BEGIN FP_OBSTRUCTIONS" and "  # END FP_OBSTRUCTIONS" of the flow (appended if absent),
# or to `out` alone. The block depends on the trial run's DEF, which lives only in runs/ (not in git): rerun the trial
# whenever the macros, their pins or their positions change.
import re
import glob
import os
import pya


def arg(name, default=None):
    v = globals().get(name)
    return default if v in (None, "") else v


deffile = arg("deffile")
if not deffile:
    raise SystemExit("rows.py: -rd deffile=<the trial run's DEF> is required")
flowfile = arg("flow")
outfile = arg("out")
if not flowfile and not outfile:
    raise SystemExit("rows.py: -rd flow=<the wrapper flow yaml> (or -rd out=<file>) is required")
KEEPOUT = float(arg("keepout", 15))
MIN_W = float(arg("min_width", 20))
BOX_ROWS = int(arg("box_rows", 12))
BELOW = float(arg("below", 15))
MARGIN = float(arg("margin", 8))
STRAP_MIN = float(arg("strap_min", 1.6))
PAIR_GAP = float(arg("pair_gap", 30))
PWR, GND = arg("power", "vccd1"), arg("ground", "vssd1")

text = open(deffile).read()
dbu = int(re.search(r"UNITS DISTANCE MICRONS (\d+)", text).group(1))
um = lambda v: float(v) / dbu
rowre = re.findall(r"^ROW \S+ \S+ (-?\d+) (-?\d+) \S+ DO (\d+) BY \d+ STEP (\d+) \d+", text, re.M)
if not rowre:
    raise SystemExit("rows.py: the DEF has no ROW lines (the trial run must have rows)")
rows = [(int(x), int(y), int(n)) for x, y, n, _ in rowre]
SITE = um(rowre[0][3])
ys = sorted({r[1] for r in rows})
ROW_H = um(ys[1] - ys[0]) if len(ys) > 1 else 2.72
rx0, ry0 = min(um(r[0]) for r in rows), min(um(r[1]) for r in rows)
rx1 = max(um(r[0]) + r[2] * SITE for r in rows)
ry1 = max(um(r[1]) for r in rows) + ROW_H
comp = text[text.index("\nCOMPONENTS"):text.index("END COMPONENTS")]
cells, macros = [], []
run_dir = deffile.split("/runs/undine/")[0]
lef_size = {}
for lef in glob.glob(os.path.join(run_dir, "macros", "*", "*.lef")):
    s = open(lef).read()
    for m in re.finditer(r"MACRO (\S+).*?SIZE ([\d.]+) BY ([\d.]+)", s, re.S):
        lef_size[m.group(1)] = (float(m.group(2)), float(m.group(3)))
for m in re.finditer(r"- (\S+) (\S+)\s.*?\+ (?:PLACED|FIXED) \( (-?\d+) (-?\d+) \)", comp, re.S):
    name, cell, x, y = m.groups()
    if cell in lef_size:
        w, h = lef_size[cell]
        macros.append((um(x), um(y), um(x) + w, um(y) + h))
    elif cell.startswith("sky130_") and not re.search(r"__(fill|decap|tapvpwrvgnd)_|sky130_ef_sc_hd__decap", cell):
        cells.append((um(x), um(y)))
# the vertical met4 straps of the supplies (full height, or cut by the macros: segments with their y range)
sn = text[text.index("\nSPECIALNETS"):text.index("END SPECIALNETS")]
straps, net = {PWR: [], GND: []}, None
for line in sn.split("\n"):
    m = re.match(r"\s+- (\S+)", line)
    if m:
        net = m.group(1)
        continue
    m = re.search(r"met4 (\d+) \+ SHAPE STRIPE \( (-?\d+) (-?\d+) \) \( (\S+) (\S+) \)", line)
    if m and net in straps and m.group(4) in ("*", m.group(2)) and um(m.group(1)) >= STRAP_MIN:
        y1, y2 = sorted((um(m.group(3)), um(m.group(5))))
        if y2 - y1 > 40:
            straps[net].append((um(m.group(2)), y1, y2))
pairs = []      # (x_lo, x_hi, y_lo, y_hi): a power and a ground strap side by side over that y range
for a, ay1, ay2 in straps[PWR]:
    for b, by1, by2 in straps[GND]:
        if abs(b - a) < PAIR_GAP and min(ay2, by2) - max(ay1, by1) > 40:
            pairs.append((min(a, b) - 1.55, max(a, b) + 1.55, max(ay1, by1), min(ay2, by2)))
if not pairs:
    raise SystemExit(f"rows.py: no {PWR} / {GND} met4 strap pairs found in the DEF")
P = lambda b: pya.Box(*(round(v * 1000) for v in b))
allowed = pya.Region()
for x, y in cells:
    yb = ry0 + ROW_H * round((y - BELOW - ry0) / ROW_H)
    yt = yb + BOX_ROWS * ROW_H
    fit = [p for p in pairs if p[2] <= yb and p[3] >= yt] or [p for p in pairs if p[2] < yt and p[3] > yb]
    lo, hi, _, _ = min(fit, key=lambda p: abs((p[0] + p[1]) / 2 - (x + 4)))
    allowed.insert(P((lo - MARGIN, yb, hi + MARGIN, yt)))
allowed.merge()
keepout = pya.Region()
for b in macros:
    keepout.insert(P((b[0] - KEEPOUT, b[1] - KEEPOUT, b[2] + KEEPOUT, b[3] + KEEPOUT)))
allowed = (allowed - keepout) & pya.Region(P((rx0, ry0, rx1, ry1)))
half = round(MIN_W * 1000 / 2)
allowed = allowed.sized(-half).sized(half) & allowed            # drop pieces narrower than min_width
obst = (pya.Region(P((rx0, ry0, rx1, ry1))) - allowed).merged()
rects = []
TD_H = getattr(pya.Polygon, "TD_htrapezoids", None)
if TD_H is None:
    TD_H = pya.TrapezoidDecompositionMode.TD_htrapezoids
for poly in obst.decompose_trapezoids(TD_H).each():
    b = poly.bbox()
    rects.append([round(b.left / 1000, 3), round(b.bottom / 1000, 3), round(b.right / 1000, 3), round(b.top / 1000, 3)])
rects.sort(key=lambda r: (r[1], r[0]))
area = allowed.area() / 1e12
src = os.path.relpath(deffile, os.path.dirname(os.path.dirname(os.path.abspath(flowfile)))) if flowfile else deffile
block = [f"  # BEGIN FP_OBSTRUCTIONS (kit/caravel/rows.py on {src}:"
         f" rows only in {allowed.count()} boxes at the {PWR} / {GND} straps around its {len(cells)} cells, {area:.2f} mm2)",
         "  FP_OBSTRUCTIONS:"] + [f"  - [{r[0]}, {r[1]}, {r[2]}, {r[3]}]" for r in rects] + ["  # END FP_OBSTRUCTIONS"]
new = "\n".join(block) + "\n"
if outfile:
    open(outfile, "w").write(new)
else:
    s = open(flowfile).read()
    pat = re.compile(r"  # BEGIN FP_OBSTRUCTIONS.*?  # END FP_OBSTRUCTIONS\n", re.S)
    s = pat.sub(lambda _: new, s) if pat.search(s) else s.rstrip("\n") + "\n" + new
    open(flowfile, "w").write(s)
print(f"rows: x {rx0}..{rx1:.2f} y {ry0}..{ry1:.2f} (row {ROW_H} um, site {SITE} um); {len(cells)} cells, "
      f"{len(macros)} macros, {len(pairs)} strap pair segments; {allowed.count()} boxes, {len(rects)} obstruction "
      f"rectangles, {area:.3f} mm2 of rows kept -> {outfile or flowfile}")
