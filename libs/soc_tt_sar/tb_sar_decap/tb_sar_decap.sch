v {xschem version=3.4.5 file_version=1.2
}
G {}
T {tb_sar_decap: sar_decap capacitance and ESR (written by libs/soc_tt_sar/cells.py)} -400 -200 0 0 0.5 0.5 {}
C {soc_tt_sar/sar_decap/sar_decap.sym} 0 0 0 0 {name=x_c18}
C {devices/vsource.sym} 300 0 0 0 {name=Vc18 value=1.8 savecurrent=false}
C {devices/res.sym} 300 300 0 0 {name=Rc18 value=1G m=1}
C {devices/isource.sym} 600 0 0 0 {name=Ic18 value="0 AC 1"}
C {soc_tt_sar/sar_decap/sar_decap.sym} 900 0 0 0 {name=x_c09}
C {devices/vsource.sym} 1200 0 0 0 {name=Vc09 value=0.9 savecurrent=false}
C {devices/res.sym} 1200 300 0 0 {name=Rc09 value=1G m=1}
C {devices/isource.sym} 1500 0 0 0 {name=Ic09 value="0 AC 1"}
C {devices/code_shown.sym} 0 800 0 0 {name=s1
only_toplevel=false
value="* sar_decap biased at 1.8 V and 0.9 V through 1 GOhm, driven by a 1 A AC current: v(node) = Z(f)
* C = -1 / (2 pi f Im Z) at 1 MHz, ESR = Re Z at 10 MHz
.ac dec 20 100k 100Meg
.meas ac zi18 FIND vi(c18) AT=1Meg
.meas ac zi09 FIND vi(c09) AT=1Meg
.meas ac cap18 param='-1/(2*3.14159265*1e6*zi18)'
.meas ac cap09 param='-1/(2*3.14159265*1e6*zi09)'
* (Re Z at 10 MHz: the quasi-static model shows only the junction / contact part, not the channel)
.meas ac esr_ac18 FIND vr(c18) AT=10Meg
.meas ac esr_ac09 FIND vr(c09) AT=10Meg"}
C {devices/lab_pin.sym} -90 0 0 0 {name=l1 lab=c18}
C {devices/lab_pin.sym} 0 60 1 0 {name=l2 lab=0}
C {devices/lab_pin.sym} 300 -30 3 0 {name=l3 lab=bc18}
C {devices/lab_pin.sym} 300 30 1 0 {name=l4 lab=0}
C {devices/lab_pin.sym} 300 270 3 0 {name=l5 lab=bc18}
C {devices/lab_pin.sym} 300 330 1 0 {name=l6 lab=c18}
C {devices/lab_pin.sym} 600 -30 3 0 {name=l7 lab=0}
C {devices/lab_pin.sym} 600 30 1 0 {name=l8 lab=c18}
C {devices/lab_pin.sym} 810 0 0 0 {name=l9 lab=c09}
C {devices/lab_pin.sym} 900 60 1 0 {name=l10 lab=0}
C {devices/lab_pin.sym} 1200 -30 3 0 {name=l11 lab=bc09}
C {devices/lab_pin.sym} 1200 30 1 0 {name=l12 lab=0}
C {devices/lab_pin.sym} 1200 270 3 0 {name=l13 lab=bc09}
C {devices/lab_pin.sym} 1200 330 1 0 {name=l14 lab=c09}
C {devices/lab_pin.sym} 1500 -30 3 0 {name=l15 lab=0}
C {devices/lab_pin.sym} 1500 30 1 0 {name=l16 lab=c09}
