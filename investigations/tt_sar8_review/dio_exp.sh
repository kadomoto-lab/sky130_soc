#!/bin/bash
# why the post-layout DC run stops at 5.25126 us: the same netlist with other diode models
NG=${NGSPICE:-$(command -v ngspice)}      # the undine-eda pixi env ngspice (kpy shell)
SRC=$(cd "$(dirname "$0")/../.." && pwd)/runs/20261205-175325-0007/netlist.cir
cd "$(dirname "$0")"      # the experiment folders e*/x* sit next to this script
mk() { mkdir -p $1; echo "set num_threads=1" > $1/.spiceinit; }
# X4: the phase-2 capacitor stand-in (control: the phase-2 post-layout DC run finished with it)
mk x4_dio_cap
sed 's/^D0 N P dpw2nd_05v5_rs0 area=.*$/C0 N P {((area > 1000 ? area * 1e-12 : area) * 1.3459 + (perim > 1000 ? perim * 1e-6 : perim) * 0.036) * 1e-15}/' $SRC > x4_dio_cap/netlist.cir
# X9: the PDK model itself (rs = 981 / area) at the right area
mk x9_dio_pdk
sed 's/^D0 N P dpw2nd_05v5_rs0 /D0 N P sky130_fd_pr__diode_pw2nd_05v5 /' $SRC > x9_dio_pdk/netlist.cir
grep -c "^C0 N P" x4_dio_cap/netlist.cir; grep -c "^D0 N P sky130_fd_pr__diode_pw2nd_05v5 " x9_dio_pdk/netlist.cir
for d in x4_dio_cap x9_dio_pdk; do (cd $d && $NG -b netlist.cir > log.txt 2>&1; echo "exit $?" > done.txt) & done
wait
