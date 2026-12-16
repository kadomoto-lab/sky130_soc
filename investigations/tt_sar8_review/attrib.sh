#!/bin/bash
# s3 attribution (review finding 1): ngspice directly on Undine's netlists of the review-rerun DC jobs
NG=${NGSPICE:-$(command -v ngspice)}      # the undine-eda pixi env ngspice (kpy shell)
R=$(cd "$(dirname "$0")/../.." && pwd)/runs
SCH=$R/20261205-175321-0006/netlist.cir      # schematic tb_tt_sar8_dc, tt 27 C
PEX=$R/20261205-175325-0007/netlist.cir      # post-layout C (20261205-090714-0001), tt 27 C
cd "$(dirname "$0")"      # the experiment folders e*/x* sit next to this script
mk() { mkdir -p $1; echo "set num_threads=1" > $1/.spiceinit; }
# E1: schematic + 29.67 fF top plate to VGND (the extracted value) inside tt_sar8
mk e1_sch_ctop30
awk '{print} /^x_dac VDPWR ua\[1\] ua\[2\] sample/ && !d {print "C_rev_top top VGND 29.67f"; d=1}' $SCH > e1_sch_ctop30/netlist.cir
# E2: post-layout with the 25.7 fF that ana_cdac8's own extraction has on its top plate removed (29.67 -> 3.97 fF)
mk e2_pex_ctop4
sed 's/^C1323 VGND top 29.6702f$/C1323 VGND top 3.97f/' $PEX > e2_pex_ctop4/netlist.cir
# E3: post-layout with no top-plate capacitance to VGND at all
mk e3_pex_ctop0
sed 's/^C1323 VGND top 29.6702f$/C1323 VGND top 1e-21/' $PEX > e3_pex_ctop0/netlist.cir
grep -c "C_rev_top" e1_sch_ctop30/netlist.cir; grep "^C1323" e2_pex_ctop4/netlist.cir e3_pex_ctop0/netlist.cir
for d in e1_sch_ctop30 e2_pex_ctop4 e3_pex_ctop0; do
  (cd $d && $NG -b netlist.cir > log.txt 2>&1; echo "exit $?" > done.txt) &
done
wait
