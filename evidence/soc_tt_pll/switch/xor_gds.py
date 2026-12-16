import sys, klayout.db as kdb
from kit.tt import xor as X
a, b = sys.argv[1], sys.argv[2]
la, lb = kdb.Layout(), kdb.Layout(); la.read(a); lb.read(b)
ta = X.pick_top(la, ["tt_um_kadomoto_pll"]); tb = X.pick_top(lb, ["tt_um_kadomoto_pll"])
res = X.compare(la, ta, lb, tb)
bad = 0
for L in res:
    print(f"  {L.layer[0]}/{L.layer[1]}: polygons {L.ours} / {L.theirs}, xor {L.xor}; labels {L.labels_ours} / {L.labels_theirs} {L.labels_diff[:4]}")
    bad += 0 if L.ok else 1
print(f"{len(res)} layers, {bad} differ:", "PASS" if not bad else "FAIL")
