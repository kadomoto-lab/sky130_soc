v {xschem version=3.4.5 file_version=1.2
}
G {}
T {pll_ana: bmr -> cp <- pfd; cp -> pll_lf (vcp; vctrl -> vco, vz -> T-switch -> UA); decap} -600 -400 0 0 0.4 0.4 {}
C {devices/ipin.sym} -600 0 0 0 {name=p1 lab=REF}
C {devices/ipin.sym} -600 30 0 0 {name=p2 lab=FB}
C {devices/ipin.sym} -600 60 0 0 {name=p3 lab=TAP_EN}
C {devices/ipin.sym} -600 90 0 0 {name=p4 lab=TAP_EN_N}
C {devices/opin.sym} -400 120 0 0 {name=p5 lab=VCO}
C {devices/iopin.sym} -400 150 0 0 {name=p6 lab=UA}
C {devices/iopin.sym} -400 180 0 0 {name=p7 lab=VDD}
C {devices/iopin.sym} -400 210 0 0 {name=p8 lab=VSS}
C {sky130_ana_ip/ana_ibias_bmr/ana_ibias_bmr.sym} 0 0 0 0 {name=xbmr}
C {sky130_ana_ip/ana_pfd/ana_pfd.sym} 400 0 0 0 {name=xpfd}
C {soc_tt_pll/pll_cp/pll_cp.sym} 800 0 0 0 {name=xcp}
C {soc_tt_pll/pll_lf/pll_lf.sym} 1200 0 0 0 {name=xlf}
C {sky130_ana_ip/ana_vco_cs/ana_vco_cs.sym} 1600 0 0 0 {name=xvco}
C {sky130_ana_ip/ana_tgate/ana_tgate.sym} 2000 0 0 0 {name=xtap1}
C {sky130_ana_ip/ana_tgate/ana_tgate.sym} 2000 400 0 0 {name=xtap2}
C {sky130_ana_ip/ana_tgate/ana_tgate.sym} 2000 800 0 0 {name=xtap3}
C {soc_tt_pll/pll_decap/pll_decap.sym} 2400 0 0 0 {name=xdcap}
C {devices/lab_pin.sym} 0 -90 3 0 {name=l1 lab=VDD}
C {devices/lab_pin.sym} 0 90 1 0 {name=l2 lab=VSS}
C {devices/lab_pin.sym} 80 -50 0 1 {name=l3 lab=nc_xbmr_VBN}
C {devices/lab_pin.sym} 80 -30 0 1 {name=l4 lab=nc_xbmr_VBP}
C {devices/lab_pin.sym} 80 -10 0 1 {name=l5 lab=nc_xbmr_IOUT_N0}
C {devices/lab_pin.sym} 80 10 0 1 {name=l6 lab=nc_xbmr_IOUT_N1}
C {devices/lab_pin.sym} 80 30 0 1 {name=l7 lab=ibias}
C {devices/lab_pin.sym} 80 50 0 1 {name=l8 lab=nc_xbmr_IOUT_P1}
C {devices/lab_pin.sym} 400 -60 3 0 {name=l9 lab=VDD}
C {devices/lab_pin.sym} 340 -10 0 0 {name=l10 lab=REF}
C {devices/lab_pin.sym} 340 10 0 0 {name=l11 lab=FB}
C {devices/lab_pin.sym} 460 -10 0 1 {name=l12 lab=up}
C {devices/lab_pin.sym} 460 10 0 1 {name=l13 lab=dn}
C {devices/lab_pin.sym} 400 60 1 0 {name=l14 lab=VSS}
C {devices/lab_pin.sym} 800 -60 3 0 {name=l15 lab=VDD}
C {devices/lab_pin.sym} 730 -20 0 0 {name=l16 lab=up}
C {devices/lab_pin.sym} 730 0 0 0 {name=l17 lab=dn}
C {devices/lab_pin.sym} 730 20 0 0 {name=l18 lab=ibias}
C {devices/lab_pin.sym} 870 0 0 1 {name=l19 lab=vcp}
C {devices/lab_pin.sym} 800 60 1 0 {name=l20 lab=VSS}
C {devices/lab_pin.sym} 1130 0 0 0 {name=l21 lab=vcp}
C {devices/lab_pin.sym} 1270 0 0 1 {name=l22 lab=vctrl}
C {devices/lab_pin.sym} 1190 50 1 0 {name=l23 lab=vz}
C {devices/lab_pin.sym} 1210 50 1 0 {name=l24 lab=VSS}
C {devices/lab_pin.sym} 1600 -60 3 0 {name=l25 lab=VDD}
C {devices/lab_pin.sym} 1530 0 0 0 {name=l26 lab=vctrl}
C {devices/lab_pin.sym} 1670 0 0 1 {name=l27 lab=VCO}
C {devices/lab_pin.sym} 1600 60 1 0 {name=l28 lab=VSS}
C {devices/lab_pin.sym} 2000 -60 3 0 {name=l29 lab=VDD}
C {devices/lab_pin.sym} 1940 -10 0 0 {name=l30 lab=mid}
C {devices/lab_pin.sym} 1940 10 0 0 {name=l31 lab=TAP_EN}
C {devices/lab_pin.sym} 2060 0 0 1 {name=l32 lab=vz}
C {devices/lab_pin.sym} 2000 60 1 0 {name=l33 lab=VSS}
C {devices/lab_pin.sym} 2000 340 3 0 {name=l34 lab=VDD}
C {devices/lab_pin.sym} 1940 390 0 0 {name=l35 lab=UA}
C {devices/lab_pin.sym} 1940 410 0 0 {name=l36 lab=TAP_EN}
C {devices/lab_pin.sym} 2060 400 0 1 {name=l37 lab=mid}
C {devices/lab_pin.sym} 2000 460 1 0 {name=l38 lab=VSS}
C {devices/lab_pin.sym} 2000 740 3 0 {name=l39 lab=VDD}
C {devices/lab_pin.sym} 1940 790 0 0 {name=l40 lab=VSS}
C {devices/lab_pin.sym} 1940 810 0 0 {name=l41 lab=TAP_EN_N}
C {devices/lab_pin.sym} 2060 800 0 1 {name=l42 lab=mid}
C {devices/lab_pin.sym} 2000 860 1 0 {name=l43 lab=VSS}
C {devices/lab_pin.sym} 2400 -60 3 0 {name=l44 lab=VDD}
C {devices/lab_pin.sym} 2400 60 1 0 {name=l45 lab=VSS}
