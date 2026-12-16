v {xschem version=3.4.5 file_version=1.2
}
G {}
T {stand-in: pll_lf with R x 1.2, C x 1.1 (process spread)} -600 -400 0 0 0.4 0.4 {}
C {devices/iopin.sym} -400 0 0 0 {name=p1 lab=VCP}
C {devices/opin.sym} -400 30 0 0 {name=p2 lab=VCTRL}
C {devices/iopin.sym} -400 60 0 0 {name=p3 lab=VZ}
C {devices/iopin.sym} -400 90 0 0 {name=p4 lab=VSS}
C {sky130_fd_pr/res_xhigh_po_1p41.sym} 0 0 0 0 {name=R1 L=9.143 model=res_xhigh_po_1p41 spiceprefix=X mult=1}
C {sky130_fd_pr/nfet_01v8.sym} 400 0 0 0 {name=MC10 nf=1 ad="'int((nf+1)/2) * W/nf * 0.29'" pd="'2*int((nf+1)/2) * (W/nf + 0.29)'" ps="'2*int((nf+2)/2) * (W/nf + 0.29)'" nrd="'0.29 / W'" nrs="'0.29 / W'" sa=0 sb=0 sd=0 mult=33 spiceprefix=X W=22 L=4 model=nfet_01v8 as="'int((nf+2)/2) * W/nf * 0.29'"}
C {sky130_fd_pr/nfet_01v8.sym} 800 0 0 0 {name=MC11 nf=1 ad="'int((nf+1)/2) * W/nf * 0.29'" pd="'2*int((nf+1)/2) * (W/nf + 0.29)'" ps="'2*int((nf+2)/2) * (W/nf + 0.29)'" nrd="'0.29 / W'" nrs="'0.29 / W'" sa=0 sb=0 sd=0 mult=33 spiceprefix=X W=22 L=4 model=nfet_01v8 as="'int((nf+2)/2) * W/nf * 0.29'"}
C {sky130_fd_pr/nfet_01v8.sym} 1200 0 0 0 {name=MC12 nf=1 ad="'int((nf+1)/2) * W/nf * 0.29'" pd="'2*int((nf+1)/2) * (W/nf + 0.29)'" ps="'2*int((nf+2)/2) * (W/nf + 0.29)'" nrd="'0.29 / W'" nrs="'0.29 / W'" sa=0 sb=0 sd=0 mult=33 spiceprefix=X W=22 L=4 model=nfet_01v8 as="'int((nf+2)/2) * W/nf * 0.29'"}
C {sky130_fd_pr/nfet_01v8.sym} 1600 0 0 0 {name=MC13 nf=1 ad="'int((nf+1)/2) * W/nf * 0.29'" pd="'2*int((nf+1)/2) * (W/nf + 0.29)'" ps="'2*int((nf+2)/2) * (W/nf + 0.29)'" nrd="'0.29 / W'" nrs="'0.29 / W'" sa=0 sb=0 sd=0 mult=33 spiceprefix=X W=22 L=4 model=nfet_01v8 as="'int((nf+2)/2) * W/nf * 0.29'"}
C {sky130_fd_pr/cap_mim_m3_1.sym} 2000 0 0 0 {name=C1M0 model=cap_mim_m3_1 W=31.46 L=31.46 MF=1 spiceprefix=X}
C {sky130_fd_pr/cap_mim_m3_1.sym} 0 400 0 0 {name=C1M1 model=cap_mim_m3_1 W=31.46 L=31.46 MF=1 spiceprefix=X}
C {sky130_fd_pr/cap_mim_m3_1.sym} 400 400 0 0 {name=C1M2 model=cap_mim_m3_1 W=31.46 L=31.46 MF=1 spiceprefix=X}
C {sky130_fd_pr/cap_mim_m3_1.sym} 800 400 0 0 {name=C1M3 model=cap_mim_m3_1 W=31.46 L=31.46 MF=1 spiceprefix=X}
C {sky130_fd_pr/cap_mim_m3_1.sym} 1200 400 0 0 {name=C1M4 model=cap_mim_m3_1 W=31.46 L=31.46 MF=1 spiceprefix=X}
C {sky130_fd_pr/cap_mim_m3_1.sym} 1600 400 0 0 {name=C1M5 model=cap_mim_m3_1 W=31.46 L=31.46 MF=1 spiceprefix=X}
C {sky130_fd_pr/cap_mim_m3_1.sym} 2000 400 0 0 {name=C2 model=cap_mim_m3_1 W=35.66 L=35.66 MF=1 spiceprefix=X}
C {sky130_fd_pr/res_xhigh_po_1p41.sym} 0 800 0 0 {name=R3 L=5.759 model=res_xhigh_po_1p41 spiceprefix=X mult=1}
C {sky130_fd_pr/cap_mim_m3_1.sym} 400 800 0 0 {name=C3 model=cap_mim_m3_1 W=16.26 L=16.26 MF=1 spiceprefix=X}
C {devices/lab_pin.sym} 0 30 1 0 {name=l1 lab=VZ}
C {devices/lab_pin.sym} 0 -30 3 0 {name=l2 lab=VCP}
C {devices/lab_pin.sym} -20 0 0 0 {name=l3 lab=VSS}
C {devices/lab_pin.sym} 420 -30 3 0 {name=l4 lab=VSS}
C {devices/lab_pin.sym} 380 0 0 0 {name=l5 lab=VZ}
C {devices/lab_pin.sym} 420 30 1 0 {name=l6 lab=VSS}
C {devices/lab_pin.sym} 420 0 0 1 {name=l7 lab=VSS}
C {devices/lab_pin.sym} 820 -30 3 0 {name=l8 lab=VSS}
C {devices/lab_pin.sym} 780 0 0 0 {name=l9 lab=VZ}
C {devices/lab_pin.sym} 820 30 1 0 {name=l10 lab=VSS}
C {devices/lab_pin.sym} 820 0 0 1 {name=l11 lab=VSS}
C {devices/lab_pin.sym} 1220 -30 3 0 {name=l12 lab=VSS}
C {devices/lab_pin.sym} 1180 0 0 0 {name=l13 lab=VZ}
C {devices/lab_pin.sym} 1220 30 1 0 {name=l14 lab=VSS}
C {devices/lab_pin.sym} 1220 0 0 1 {name=l15 lab=VSS}
C {devices/lab_pin.sym} 1620 -30 3 0 {name=l16 lab=VSS}
C {devices/lab_pin.sym} 1580 0 0 0 {name=l17 lab=VZ}
C {devices/lab_pin.sym} 1620 30 1 0 {name=l18 lab=VSS}
C {devices/lab_pin.sym} 1620 0 0 1 {name=l19 lab=VSS}
C {devices/lab_pin.sym} 2000 -30 3 0 {name=l20 lab=VZ}
C {devices/lab_pin.sym} 2000 30 1 0 {name=l21 lab=VSS}
C {devices/lab_pin.sym} 0 370 3 0 {name=l22 lab=VZ}
C {devices/lab_pin.sym} 0 430 1 0 {name=l23 lab=VSS}
C {devices/lab_pin.sym} 400 370 3 0 {name=l24 lab=VZ}
C {devices/lab_pin.sym} 400 430 1 0 {name=l25 lab=VSS}
C {devices/lab_pin.sym} 800 370 3 0 {name=l26 lab=VZ}
C {devices/lab_pin.sym} 800 430 1 0 {name=l27 lab=VSS}
C {devices/lab_pin.sym} 1200 370 3 0 {name=l28 lab=VZ}
C {devices/lab_pin.sym} 1200 430 1 0 {name=l29 lab=VSS}
C {devices/lab_pin.sym} 1600 370 3 0 {name=l30 lab=VZ}
C {devices/lab_pin.sym} 1600 430 1 0 {name=l31 lab=VSS}
C {devices/lab_pin.sym} 2000 370 3 0 {name=l32 lab=VCP}
C {devices/lab_pin.sym} 2000 430 1 0 {name=l33 lab=VSS}
C {devices/lab_pin.sym} 0 830 1 0 {name=l34 lab=VCTRL}
C {devices/lab_pin.sym} 0 770 3 0 {name=l35 lab=VCP}
C {devices/lab_pin.sym} -20 800 0 0 {name=l36 lab=VSS}
C {devices/lab_pin.sym} 400 770 3 0 {name=l37 lab=VCTRL}
C {devices/lab_pin.sym} 400 830 1 0 {name=l38 lab=VSS}
