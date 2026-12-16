v {xschem version=3.4.5 file_version=1.2
}
G {}
C {devices/vsource.sym} 0 0 0 0 {name=Vb00 value=0 savecurrent=false}
C {devices/res.sym} 400 0 0 0 {name=Rb00 value=1G m=1}
C {devices/isource.sym} 800 0 0 0 {name=Iac00 value="dc 0 ac 1"}
C {soc_tt_pll/pll_lf/pll_lf.sym} 1200 0 0 0 {name=xlf00}
C {devices/vsource.sym} 1600 0 0 0 {name=Vb03 value=0.3 savecurrent=false}
C {devices/res.sym} 2000 0 0 0 {name=Rb03 value=1G m=1}
C {devices/isource.sym} 0 400 0 0 {name=Iac03 value="dc 0 ac 1"}
C {soc_tt_pll/pll_lf/pll_lf.sym} 400 400 0 0 {name=xlf03}
C {devices/vsource.sym} 800 400 0 0 {name=Vb09 value=0.9 savecurrent=false}
C {devices/res.sym} 1200 400 0 0 {name=Rb09 value=1G m=1}
C {devices/isource.sym} 1600 400 0 0 {name=Iac09 value="dc 0 ac 1"}
C {soc_tt_pll/pll_lf/pll_lf.sym} 2000 400 0 0 {name=xlf09}
C {devices/code_shown.sym} 0 -1200 0 0 {name=s1
only_toplevel=false
value="* Z(VCP) = 1 / (j w Ctot) far below the loop-filter zero (fz ~ 245 kHz)
.ac dec 10 1k 100meg
.meas ac zim00 FIND vi(vcp00) AT=10k
.meas ac ctot00 param='-1/(2*3.14159265*10k*zim00)'
.meas ac zim03 FIND vi(vcp03) AT=10k
.meas ac ctot03 param='-1/(2*3.14159265*10k*zim03)'
.meas ac zim09 FIND vi(vcp09) AT=10k
.meas ac ctot09 param='-1/(2*3.14159265*10k*zim09)'
.meas ac zre1m FIND vr(vcp09) AT=1meg
.meas ac c_ratio param='ctot00/ctot09'"}
C {devices/lab_pin.sym} 0 -30 3 0 {name=l1 lab=vb00}
C {devices/lab_pin.sym} 0 30 1 0 {name=l2 lab=0}
C {devices/lab_pin.sym} 400 -30 3 0 {name=l3 lab=vb00}
C {devices/lab_pin.sym} 400 30 1 0 {name=l4 lab=vcp00}
C {devices/lab_pin.sym} 800 -30 3 0 {name=l5 lab=0}
C {devices/lab_pin.sym} 800 30 1 0 {name=l6 lab=vcp00}
C {devices/lab_pin.sym} 1130 0 0 0 {name=l7 lab=vcp00}
C {devices/lab_pin.sym} 1270 0 0 1 {name=l8 lab=vctrl00}
C {devices/lab_pin.sym} 1190 50 1 0 {name=l9 lab=vz00}
C {devices/lab_pin.sym} 1210 50 1 0 {name=l10 lab=0}
C {devices/lab_pin.sym} 1600 -30 3 0 {name=l11 lab=vb03}
C {devices/lab_pin.sym} 1600 30 1 0 {name=l12 lab=0}
C {devices/lab_pin.sym} 2000 -30 3 0 {name=l13 lab=vb03}
C {devices/lab_pin.sym} 2000 30 1 0 {name=l14 lab=vcp03}
C {devices/lab_pin.sym} 0 370 3 0 {name=l15 lab=0}
C {devices/lab_pin.sym} 0 430 1 0 {name=l16 lab=vcp03}
C {devices/lab_pin.sym} 330 400 0 0 {name=l17 lab=vcp03}
C {devices/lab_pin.sym} 470 400 0 1 {name=l18 lab=vctrl03}
C {devices/lab_pin.sym} 390 450 1 0 {name=l19 lab=vz03}
C {devices/lab_pin.sym} 410 450 1 0 {name=l20 lab=0}
C {devices/lab_pin.sym} 800 370 3 0 {name=l21 lab=vb09}
C {devices/lab_pin.sym} 800 430 1 0 {name=l22 lab=0}
C {devices/lab_pin.sym} 1200 370 3 0 {name=l23 lab=vb09}
C {devices/lab_pin.sym} 1200 430 1 0 {name=l24 lab=vcp09}
C {devices/lab_pin.sym} 1600 370 3 0 {name=l25 lab=0}
C {devices/lab_pin.sym} 1600 430 1 0 {name=l26 lab=vcp09}
C {devices/lab_pin.sym} 1930 400 0 0 {name=l27 lab=vcp09}
C {devices/lab_pin.sym} 2070 400 0 1 {name=l28 lab=vctrl09}
C {devices/lab_pin.sym} 1990 450 1 0 {name=l29 lab=vz09}
C {devices/lab_pin.sym} 2010 450 1 0 {name=l30 lab=0}
