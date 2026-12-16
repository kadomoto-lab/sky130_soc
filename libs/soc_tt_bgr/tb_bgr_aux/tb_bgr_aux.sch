v {xschem version=3.4.5 file_version=1.2
}
G {}
C {soc_tt_bgr/bgr_aux/bgr_aux.sym} 0 0 0 0 {name=x1}
C {devices/vsource.sym} 400 0 0 0 {name=Vsrc value="DC 1.15 AC 1"}
C {devices/res.sym} 800 0 0 0 {name=Rsrc value=100k}
C {devices/vsource.sym} 0 320 0 0 {name=Vz value=0}
C {devices/capa.sym} 400 320 0 0 {name=Cg value=10f}
C {devices/code_shown.sym} -400 960 0 0 {name=sim
only_toplevel=false
value=".ac dec 50 1k 100Meg
.meas ac f3db WHEN vdb(vf)=-3.0103 FALL=1
.meas ac g0 FIND vm(vf) AT=1k"}
C {devices/lab_pin.sym} 0 -60 3 0 {name=l1 lab=vref}
C {devices/lab_pin.sym} 60 -10 0 1 {name=l2 lab=vf}
C {devices/lab_pin.sym} -60 -10 0 0 {name=l3 lab=en}
C {devices/lab_pin.sym} 60 10 0 1 {name=l4 lab=en}
C {devices/lab_pin.sym} -60 10 0 0 {name=l5 lab=en}
C {devices/lab_pin.sym} 0 60 1 0 {name=l6 lab=0}
C {devices/lab_pin.sym} 400 -30 3 0 {name=l7 lab=vsrc}
C {devices/lab_pin.sym} 400 30 1 0 {name=l8 lab=0}
C {devices/lab_pin.sym} 800 -30 3 0 {name=l9 lab=vsrc}
C {devices/lab_pin.sym} 800 30 1 0 {name=l10 lab=vref}
C {devices/lab_pin.sym} 0 290 3 0 {name=l11 lab=en}
C {devices/lab_pin.sym} 0 350 1 0 {name=l12 lab=0}
C {devices/lab_pin.sym} 400 290 3 0 {name=l13 lab=vf}
C {devices/lab_pin.sym} 400 350 1 0 {name=l14 lab=0}
