# cf_pdk_stdcell_xor.py: compares the sky130_fd_sc_hd standard-cell GDS of two sky130A versions cell by cell and layer
# by layer (flattened XOR), to show whether hardening on one PDK version and prechecking on another changes any
# geometry the design uses. Run: klayout -b -r investigations/cf_pdk_stdcell_xor.py -rd a=<gds A> -rd b=<gds B> [-rd cells=<file>]
# (cells: one cell name per line, e.g. the cells a netlist uses; default every cell). Prints one line per difference
# and a summary.
import pya

la, lb = pya.Layout(), pya.Layout()
la.read(a)
lb.read(b)
try:
    want = set(l.strip() for l in open(cells) if l.strip())
except NameError:
    want = None
names_a = {c.name for c in la.each_cell()}
names_b = {c.name for c in lb.each_cell()}
only_a, only_b = sorted(names_a - names_b), sorted(names_b - names_a)
layers = set()
for ly in (la, lb):
    for li in ly.layer_indexes():
        info = ly.get_info(li)
        layers.add((info.layer, info.datatype))
diff_cells, checked = {}, 0
for name in sorted(names_a & names_b):
    if want is not None and name not in want:
        continue
    ca, cb = la.cell(name), lb.cell(name)
    if ca.parent_cells() and want is None:      # top-level cells only when comparing everything
        pass
    checked += 1
    for (l, d) in sorted(layers):
        ia, ib = la.find_layer(l, d), lb.find_layer(l, d)
        ra = pya.Region(ca.begin_shapes_rec(ia)) if ia is not None else pya.Region()
        rb = pya.Region(cb.begin_shapes_rec(ib)) if ib is not None else pya.Region()
        ta = pya.Texts(ca.begin_shapes_rec(ia)) if ia is not None else pya.Texts()
        tb = pya.Texts(cb.begin_shapes_rec(ib)) if ib is not None else pya.Texts()
        x = ra ^ rb
        tdiff = sorted(set(f"{t.string}@{t.x},{t.y}" for t in ta.each()) ^ set(f"{t.string}@{t.x},{t.y}" for t in tb.each()))
        if not x.is_empty() or tdiff:
            diff_cells.setdefault(name, []).append(f"{l}/{d}: xor area {x.area() * la.dbu ** 2:.4f} um2"
                                                    + (f", texts {tdiff[:4]}" if tdiff else ""))
for n, ds in diff_cells.items():
    for dline in ds:
        print(f"DIFF {n} {dline}")
print(f"only in A: {len(only_a)} {only_a[:10]}")
print(f"only in B: {len(only_b)} {only_b[:10]}")
print(f"SUMMARY cells compared {checked}, cells with differences {len(diff_cells)}")
