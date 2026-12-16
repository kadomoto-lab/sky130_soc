v {xschem version=3.4.5 file_version=1.2
}
G {}
C {soc_tt_bgr/bgr_aux/bgr_aux.sym} 0 0 0 0 {name=x1}
C {devices/capa.sym} 400 0 0 0 {name=Cg value=10f}
C {devices/vsource.sym} 800 0 0 0 {name=Vr value=1.15}
C {devices/vsource.sym} 0 320 0 0 {name=Ven value="PWL(0 1.8 1u 1.8 1.01u 0 2u 0)"}
C {devices/vsource.sym} 400 320 0 0 {name=Vout value=0.7}
C {devices/vsource.sym} 800 320 0 0 {name=Vdd value=1.8}
C {devices/res.sym} 0 640 0 0 {name=Rlk value=110k}
C {devices/code_shown.sym} -400 1280 0 0 {name=sim
only_toplevel=false
value=".tran 10n 2u
.meas tran von_raw FIND v(iin) AT=0.9u
.meas tran von param='von_raw-0.7'
.meas tran ion FIND i(Vout) AT=0.9u
.meas tran ioff FIND i(Vout) AT=1.9u"}
C {devices/lab_pin.sym} 0 -60 3 0 {name=l1 lab=vr}
C {devices/lab_pin.sym} 60 -10 0 1 {name=l2 lab=vf}
C {devices/lab_pin.sym} -60 -10 0 0 {name=l3 lab=iin}
C {devices/lab_pin.sym} 60 10 0 1 {name=l4 lab=iout}
C {devices/lab_pin.sym} -60 10 0 0 {name=l5 lab=en}
C {devices/lab_pin.sym} 0 60 1 0 {name=l6 lab=0}
C {devices/lab_pin.sym} 400 -30 3 0 {name=l7 lab=vf}
C {devices/lab_pin.sym} 400 30 1 0 {name=l8 lab=0}
C {devices/lab_pin.sym} 800 -30 3 0 {name=l9 lab=vr}
C {devices/lab_pin.sym} 800 30 1 0 {name=l10 lab=0}
C {devices/lab_pin.sym} 0 290 3 0 {name=l11 lab=en}
C {devices/lab_pin.sym} 0 350 1 0 {name=l12 lab=0}
C {devices/lab_pin.sym} 400 290 3 0 {name=l13 lab=iout}
C {devices/lab_pin.sym} 400 350 1 0 {name=l14 lab=0}
C {devices/lab_pin.sym} 800 290 3 0 {name=l15 lab=vdd}
C {devices/lab_pin.sym} 800 350 1 0 {name=l16 lab=0}
C {devices/lab_pin.sym} 0 610 3 0 {name=l17 lab=vdd}
C {devices/lab_pin.sym} 0 670 1 0 {name=l18 lab=iin}
