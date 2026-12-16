# cf_edge_xor.py: Undine's ChipFoundry edge XOR (server/undine/checks/tapeout.py cf_edge) re-done with KLayout on a
# wrapper GDS against the golden empty wrapper, with Undine's CF_ERASE as it was before #52 and with the vias added
# (the fix #52 made; the patch file it came from is gone). klayout -b -r investigations/cf_edge_xor.py -rd gds=<wrapper.gds> -rd golden=<empty.gds>
import pya
CF_AREA = (0.0, 0.0, 2920.0, 3520.0)
CF_EDGE = (-43.63, -38.27, 2963.25, 3557.95)
L, R, T, B = (-43.63, 0, 0, 3520), (2920, 0, 2963.25, 3520), (0, 3520, 2920, 3557.95), (0, -38.27, 2920, 0)
ERASE_NOW = [(L, (72, 20)), (R, (72, 20)), (T, (71, 20)), (B, (71, 20))]
ERASE_PATCH = ERASE_NOW + [(L, (71, 44)), (R, (71, 44)), (T, (71, 44)), (B, (71, 44)), (T, (70, 44)), (B, (70, 44))]


def edge(path, erase):
    ly = pya.Layout()
    ly.read(path)
    top = ly.top_cell()
    um = lambda b: pya.Box(*(round(v / ly.dbu) for v in b))
    ring = pya.Region(um(CF_EDGE)) - pya.Region(um(CF_AREA))
    out = {}
    for li in ly.layer_indexes():
        info = ly.get_info(li)
        if info.datatype == 5:
            continue
        key = (info.layer, 20 if info.datatype == 16 else info.datatype)
        r = pya.Region(top.begin_shapes_rec(li)) & ring
        for box, layer in erase:
            if key == layer:
                r -= pya.Region(um(box))
        if not r.is_empty():
            out[key] = (out[key] + r).merged() if key in out else r.merged()
    return out


for name, erase in (("CF_ERASE as in Undine", ERASE_NOW), ("CF_ERASE with the patch", ERASE_PATCH)):
    a, b = edge(gds, erase), edge(golden, erase)
    total = 0
    parts = []
    for k in sorted(set(a) | set(b)):
        x = (a.get(k, pya.Region()) ^ b.get(k, pya.Region())).merged()
        if not x.is_empty():
            parts.append(f"{k[0]}/{k[1]}: {x.count()}")
            total += x.count()
    print(f"{name}: {total} differences {parts}")
