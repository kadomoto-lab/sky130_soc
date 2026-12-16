v {xschem version=3.4.5 file_version=1.2
}
G {}
C {devices/vsource.sym} 0 0 0 0 {name=Vdd value=1.8 savecurrent=false}
C {soc_tt_pll/pll_decap/pll_decap.sym} 400 0 0 0 {name=xdc}
C {devices/code_shown.sym} 0 -1200 0 0 {name=s1
only_toplevel=false
value=".tran 1n 200n
.meas tran ileak AVG i(Vdd) FROM=100n TO=200n
.meas tran ileak_na param='abs(ileak)*1e9'"}
C {devices/lab_pin.sym} 0 -30 3 0 {name=l1 lab=vdd}
C {devices/lab_pin.sym} 0 30 1 0 {name=l2 lab=0}
C {devices/lab_pin.sym} 400 -60 3 0 {name=l3 lab=vdd}
C {devices/lab_pin.sym} 400 60 1 0 {name=l4 lab=0}
