v {xschem version=3.4.5 file_version=1.2
}
G {}
C {devices/vsource.sym} 0 0 0 0 {name=Vdd value=1.8 savecurrent=false}
C {devices/vsource.sym} 400 0 0 0 {name=Vout value=0.9 savecurrent=false}
C {sky130_ana_ip/ana_ibias_bmr/ana_ibias_bmr.sym} 800 0 0 0 {name=xbmr}
C {soc_tt_pll/pll_cp/pll_cp.sym} 1200 0 0 0 {name=xcpu}
C {soc_tt_pll/pll_cp/pll_cp.sym} 1600 0 0 0 {name=xcpd}
C {devices/vsource.sym} 2000 0 0 0 {name=Vo1 value=0 savecurrent=false}
C {devices/vsource.sym} 0 400 0 0 {name=Vo2 value=0 savecurrent=false}
C {devices/code_shown.sym} 0 -1200 0 0 {name=s1
only_toplevel=false
value="* UP: the cp sources into OUT, i(Vo1) < 0; DN: the cp sinks, i(Vo2) > 0
.dc Vout 0.2 1.6 0.01
.meas dc iup FIND i(Vo1) AT=0.9
.meas dc idn FIND i(Vo2) AT=0.9
.meas dc iup05 FIND i(Vo1) AT=0.5
.meas dc idn05 FIND i(Vo2) AT=0.5
.meas dc iup13 FIND i(Vo1) AT=1.3
.meas dc idn13 FIND i(Vo2) AT=1.3
* UP headroom (the high end of VCTRL): the UP current at 1.2 / 1.3 / 1.4 V relative to 0.9 V
.meas dc iup12 FIND i(Vo1) AT=1.2
.meas dc iup14 FIND i(Vo1) AT=1.4
.meas dc rup12 param='iup12/iup'
.meas dc rup13 param='iup13/iup'
.meas dc rup14 param='iup14/iup'
.meas dc icp param='(idn-iup)/2'
.meas dc imis param='(idn+iup)/icp'"}
C {devices/lab_pin.sym} 0 -30 3 0 {name=l1 lab=VDD}
C {devices/lab_pin.sym} 0 30 1 0 {name=l2 lab=0}
C {devices/lab_pin.sym} 400 -30 3 0 {name=l3 lab=vo}
C {devices/lab_pin.sym} 400 30 1 0 {name=l4 lab=0}
C {devices/lab_pin.sym} 800 -90 3 0 {name=l5 lab=VDD}
C {devices/lab_pin.sym} 800 90 1 0 {name=l6 lab=0}
C {devices/lab_pin.sym} 880 -50 0 1 {name=l7 lab=nc_xbmr_VBN}
C {devices/lab_pin.sym} 880 -30 0 1 {name=l8 lab=nc_xbmr_VBP}
C {devices/lab_pin.sym} 880 -10 0 1 {name=l9 lab=nc_xbmr_IOUT_N0}
C {devices/lab_pin.sym} 880 10 0 1 {name=l10 lab=nc_xbmr_IOUT_N1}
C {devices/lab_pin.sym} 880 30 0 1 {name=l11 lab=ib0}
C {devices/lab_pin.sym} 880 50 0 1 {name=l12 lab=ib1}
C {devices/lab_pin.sym} 1200 -60 3 0 {name=l13 lab=VDD}
C {devices/lab_pin.sym} 1130 -20 0 0 {name=l14 lab=VDD}
C {devices/lab_pin.sym} 1130 0 0 0 {name=l15 lab=0}
C {devices/lab_pin.sym} 1130 20 0 0 {name=l16 lab=ib0}
C {devices/lab_pin.sym} 1270 0 0 1 {name=l17 lab=o1}
C {devices/lab_pin.sym} 1200 60 1 0 {name=l18 lab=0}
C {devices/lab_pin.sym} 1600 -60 3 0 {name=l19 lab=VDD}
C {devices/lab_pin.sym} 1530 -20 0 0 {name=l20 lab=0}
C {devices/lab_pin.sym} 1530 0 0 0 {name=l21 lab=VDD}
C {devices/lab_pin.sym} 1530 20 0 0 {name=l22 lab=ib1}
C {devices/lab_pin.sym} 1670 0 0 1 {name=l23 lab=o2}
C {devices/lab_pin.sym} 1600 60 1 0 {name=l24 lab=0}
C {devices/lab_pin.sym} 2000 -30 3 0 {name=l25 lab=vo}
C {devices/lab_pin.sym} 2000 30 1 0 {name=l26 lab=o1}
C {devices/lab_pin.sym} 0 370 3 0 {name=l27 lab=vo}
C {devices/lab_pin.sym} 0 430 1 0 {name=l28 lab=o2}
