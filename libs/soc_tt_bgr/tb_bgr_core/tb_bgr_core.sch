v {xschem version=3.4.5 file_version=1.2
}
G {}
C {soc_tt_bgr/bgr_core/bgr_core.sym} 0 0 0 0 {name=x1}
C {devices/vsource.sym} 400 0 0 0 {name=Vdd value="PWL(0 0 10u 1.8)"}
C {devices/capa.sym} 0 320 0 0 {name=Cl value=1p}
C {devices/code_shown.sym} -400 960 0 0 {name=sim
only_toplevel=false
value=".tran 0.1u 60u
.meas tran vref AVG v(vref) FROM=50u TO=60u
.meas tran idd_raw AVG i(Vdd) FROM=50u TO=60u
.meas tran idd param='-idd_raw'"}
C {devices/lab_pin.sym} 0 -60 3 0 {name=l1 lab=vdd}
C {devices/lab_pin.sym} 0 60 1 0 {name=l2 lab=0}
C {devices/lab_pin.sym} 60 0 0 1 {name=l3 lab=vref}
C {devices/lab_pin.sym} 400 -30 3 0 {name=l4 lab=vdd}
C {devices/lab_pin.sym} 400 30 1 0 {name=l5 lab=0}
C {devices/lab_pin.sym} 0 290 3 0 {name=l6 lab=vref}
C {devices/lab_pin.sym} 0 350 1 0 {name=l7 lab=0}
