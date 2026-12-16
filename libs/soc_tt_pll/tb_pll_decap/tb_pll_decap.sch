v {xschem version=3.4.5 file_version=1.2
}
G {}
C {devices/vsource.sym} 0 0 0 0 {name=Vb value=1.8 savecurrent=false}
C {devices/res.sym} 400 0 0 0 {name=Rb value=1G m=1}
C {devices/isource.sym} 800 0 0 0 {name=Iac value="dc 0 ac 1"}
C {soc_tt_pll/pll_decap/pll_decap.sym} 1200 0 0 0 {name=xdc}
C {devices/code_shown.sym} 0 -1200 0 0 {name=s1
only_toplevel=false
value=".ac dec 10 10k 10meg
.meas ac vim FIND vi(vdd) AT=100k
.meas ac cdec param='-1/(2*3.14159265*100k*vim)'"}
C {devices/lab_pin.sym} 0 -30 3 0 {name=l1 lab=vb}
C {devices/lab_pin.sym} 0 30 1 0 {name=l2 lab=0}
C {devices/lab_pin.sym} 400 -30 3 0 {name=l3 lab=vb}
C {devices/lab_pin.sym} 400 30 1 0 {name=l4 lab=vdd}
C {devices/lab_pin.sym} 800 -30 3 0 {name=l5 lab=0}
C {devices/lab_pin.sym} 800 30 1 0 {name=l6 lab=vdd}
C {devices/lab_pin.sym} 1200 -60 3 0 {name=l7 lab=vdd}
C {devices/lab_pin.sym} 1200 60 1 0 {name=l8 lab=0}
