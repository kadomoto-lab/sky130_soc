#!/bin/bash
# E2 / E3 again with the two solver variants of the post-layout DC rerun (the originals stopped at 5.25 us like it)
NG=${NGSPICE:-$(command -v ngspice)}      # the undine-eda pixi env ngspice (kpy shell)
cd "$(dirname "$0")"      # the experiment folders e*/x* sit next to this script
for e in e2_pex_ctop4 e3_pex_ctop0; do
  for v in ms ord2; do
    d=${e}_$v; mkdir -p $d; echo "set num_threads=1" > $d/.spiceinit
    if [ $v = ms ]; then sed 's/^\.tran 0\.1n 8350n$/.tran 0.1n 8350n 0 0.05n/' $e/netlist.cir > $d/netlist.cir
    else awk '{print} /^\.options method=gear reltol=1e-3$/ && !x {print ".options maxord=2"; x=1}' $e/netlist.cir > $d/netlist.cir; fi
    (cd $d && $NG -b netlist.cir > log.txt 2>&1; echo "exit $?" > done.txt) &
  done
done
grep -c "8350n 0 0.05n" e2_pex_ctop4_ms/netlist.cir; grep -c "maxord=2" e2_pex_ctop4_ord2/netlist.cir
wait
