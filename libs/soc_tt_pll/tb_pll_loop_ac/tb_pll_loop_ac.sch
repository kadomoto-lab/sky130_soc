v {xschem version=3.4.5 file_version=1.2
}
G {}
C {devices/vsource.sym} 0 0 0 0 {name=Vb value=0.9 savecurrent=false}
C {devices/res.sym} 400 0 0 0 {name=Rb value=1G m=1}
C {devices/isource.sym} 800 0 0 0 {name=Iin value="dc 0 ac 2.64197e-06"}
C {soc_tt_pll/pll_lf/pll_lf.sym} 1200 0 0 0 {name=xlf}
C {devices/vccs.sym} 1600 0 0 0 {name=Gv value=1.2133e+08}
C {devices/capa.sym} 2000 0 0 0 {name=Ci value=1 m=1}
C {devices/res.sym} 0 400 0 0 {name=Ri value=1e9 m=1}
C {devices/vcvs.sym} 400 400 0 0 {name=Eb value=1}
C {devices/res.sym} 800 400 0 0 {name=Rlp value=28571.4 m=1}
C {devices/capa.sym} 1200 400 0 0 {name=Clp value=1p m=1}
C {devices/vcvs.sym} 1600 400 0 0 {name=Ea value=2}
C {devices/vcvs.sym} 2000 400 0 0 {name=Em value=-1}
C {devices/code_shown.sym} 0 -1200 0 0 {name=s1
only_toplevel=false
value="* open-loop gain theta / theta_err; Iin.value = Icp/(2 pi) (Icp = 16.6 uA), Gv.value =
* 2 pi Kvco / N (N = 16; Gv 5.5877e+07 / 1.2133e+08 / 1.9758e+08 for
* K = Icp Kvco = 2362 / 5129 / 8352); ap: with the sampling lag (tau = 28.57 ns)
.ac dec 40 1k 1g
.meas ac fc WHEN vdb(theta)=0 FALL=1
.meas ac phc FIND vp(theta) WHEN vdb(theta)=0 FALL=1
.meas ac pm param='180+phc*180/3.14159265'
.meas ac phc_ap FIND vp(ap) WHEN vdb(ap)=0 FALL=1
.meas ac pm_ap param='180+phc_ap*180/3.14159265'"}
C {devices/res.sym} 0 800 0 0 {name=Rap value=1e12 m=1}
C {devices/lab_pin.sym} 0 -30 3 0 {name=l1 lab=vb}
C {devices/lab_pin.sym} 0 30 1 0 {name=l2 lab=0}
C {devices/lab_pin.sym} 400 -30 3 0 {name=l3 lab=vb}
C {devices/lab_pin.sym} 400 30 1 0 {name=l4 lab=vcp}
C {devices/lab_pin.sym} 800 -30 3 0 {name=l5 lab=0}
C {devices/lab_pin.sym} 800 30 1 0 {name=l6 lab=vcp}
C {devices/lab_pin.sym} 1130 0 0 0 {name=l7 lab=vcp}
C {devices/lab_pin.sym} 1270 0 0 1 {name=l8 lab=vctrl}
C {devices/lab_pin.sym} 1190 50 1 0 {name=l9 lab=vz}
C {devices/lab_pin.sym} 1210 50 1 0 {name=l10 lab=0}
C {devices/lab_pin.sym} 1600 -30 3 0 {name=l11 lab=0}
C {devices/lab_pin.sym} 1600 30 1 0 {name=l12 lab=theta}
C {devices/lab_pin.sym} 1560 -20 0 0 {name=l13 lab=vctrl}
C {devices/lab_pin.sym} 1560 20 0 0 {name=l14 lab=vb}
C {devices/lab_pin.sym} 2000 -30 3 0 {name=l15 lab=theta}
C {devices/lab_pin.sym} 2000 30 1 0 {name=l16 lab=0}
C {devices/lab_pin.sym} 0 370 3 0 {name=l17 lab=theta}
C {devices/lab_pin.sym} 0 430 1 0 {name=l18 lab=0}
C {devices/lab_pin.sym} 400 370 3 0 {name=l19 lab=lpin}
C {devices/lab_pin.sym} 400 430 1 0 {name=l20 lab=0}
C {devices/lab_pin.sym} 360 380 0 0 {name=l21 lab=theta}
C {devices/lab_pin.sym} 360 420 0 0 {name=l22 lab=0}
C {devices/lab_pin.sym} 800 370 3 0 {name=l23 lab=lpin}
C {devices/lab_pin.sym} 800 430 1 0 {name=l24 lab=lp}
C {devices/lab_pin.sym} 1200 370 3 0 {name=l25 lab=lp}
C {devices/lab_pin.sym} 1200 430 1 0 {name=l26 lab=0}
C {devices/lab_pin.sym} 1600 370 3 0 {name=l27 lab=ap}
C {devices/lab_pin.sym} 1600 430 1 0 {name=l28 lab=apm}
C {devices/lab_pin.sym} 1560 380 0 0 {name=l29 lab=lp}
C {devices/lab_pin.sym} 1560 420 0 0 {name=l30 lab=0}
C {devices/lab_pin.sym} 2000 370 3 0 {name=l31 lab=apm}
C {devices/lab_pin.sym} 2000 430 1 0 {name=l32 lab=0}
C {devices/lab_pin.sym} 1960 380 0 0 {name=l33 lab=theta}
C {devices/lab_pin.sym} 1960 420 0 0 {name=l34 lab=0}
C {devices/lab_pin.sym} 0 770 3 0 {name=l35 lab=ap}
C {devices/lab_pin.sym} 0 830 1 0 {name=l36 lab=0}
