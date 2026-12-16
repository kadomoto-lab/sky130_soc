v {xschem version=3.4.5 file_version=1.2
}
G {}
T {stand-in: ana_ibias_bmr with R1 x 0.913 (current about +20 %)} -160 -300 0 0 0.4 0.4 {}
C {devices/iopin.sym} -160 0 0 0 {name=p1 lab=VDD}
C {devices/iopin.sym} -160 30 0 0 {name=p2 lab=VSS}
C {devices/opin.sym} -160 60 0 0 {name=p3 lab=VBN}
C {devices/opin.sym} -160 90 0 0 {name=p4 lab=VBP}
C {devices/opin.sym} -160 120 0 0 {name=p5 lab=IOUT_N0}
C {devices/opin.sym} -160 150 0 0 {name=p6 lab=IOUT_N1}
C {devices/opin.sym} -160 180 0 0 {name=p7 lab=IOUT_P0}
C {devices/opin.sym} -160 210 0 0 {name=p8 lab=IOUT_P1}
C {sky130_fd_pr/pfet_01v8.sym} 0 0 0 0 {name=MP1 nf=1 ad="'int((nf+1)/2) * W/nf * 0.29'" pd="'2*int((nf+1)/2) * (W/nf + 0.29)'" ps="'2*int((nf+2)/2) * (W/nf + 0.29)'" nrd="'0.29 / W'" nrs="'0.29 / W'" sa=0 sb=0 sd=0 mult=2 spiceprefix=X W=8 L=4 model=pfet_01v8 as="'int((nf+2)/2) * W/nf * 0.29'"}
C {sky130_fd_pr/pfet_01v8.sym} 400 0 0 0 {name=MP2 nf=1 ad="'int((nf+1)/2) * W/nf * 0.29'" pd="'2*int((nf+1)/2) * (W/nf + 0.29)'" ps="'2*int((nf+2)/2) * (W/nf + 0.29)'" nrd="'0.29 / W'" nrs="'0.29 / W'" sa=0 sb=0 sd=0 mult=2 spiceprefix=X W=8 L=4 model=pfet_01v8 as="'int((nf+2)/2) * W/nf * 0.29'"}
C {sky130_fd_pr/nfet_01v8.sym} 800 0 0 0 {name=MN1 nf=1 ad="'int((nf+1)/2) * W/nf * 0.29'" pd="'2*int((nf+1)/2) * (W/nf + 0.29)'" ps="'2*int((nf+2)/2) * (W/nf + 0.29)'" nrd="'0.29 / W'" nrs="'0.29 / W'" sa=0 sb=0 sd=0 mult=1 spiceprefix=X W=8 L=4 model=nfet_01v8 as="'int((nf+2)/2) * W/nf * 0.29'"}
C {sky130_fd_pr/nfet_01v8.sym} 1200 0 0 0 {name=MN2 nf=1 ad="'int((nf+1)/2) * W/nf * 0.29'" pd="'2*int((nf+1)/2) * (W/nf + 0.29)'" ps="'2*int((nf+2)/2) * (W/nf + 0.29)'" nrd="'0.29 / W'" nrs="'0.29 / W'" sa=0 sb=0 sd=0 mult=4 spiceprefix=X W=8 L=4 model=nfet_01v8 as="'int((nf+2)/2) * W/nf * 0.29'"}
C {sky130_fd_pr/res_high_po_0p35.sym} 0 320 0 0 {name=R1 L=7.304 model=res_high_po_0p35 spiceprefix=X mult=1}
C {sky130_fd_pr/pfet_01v8.sym} 400 320 0 0 {name=MS1 nf=1 ad="'int((nf+1)/2) * W/nf * 0.29'" pd="'2*int((nf+1)/2) * (W/nf + 0.29)'" ps="'2*int((nf+2)/2) * (W/nf + 0.29)'" nrd="'0.29 / W'" nrs="'0.29 / W'" sa=0 sb=0 sd=0 mult=1 spiceprefix=X W=0.42 L=20 model=pfet_01v8 as="'int((nf+2)/2) * W/nf * 0.29'"}
C {sky130_fd_pr/nfet_01v8.sym} 800 320 0 0 {name=MS2 nf=1 ad="'int((nf+1)/2) * W/nf * 0.29'" pd="'2*int((nf+1)/2) * (W/nf + 0.29)'" ps="'2*int((nf+2)/2) * (W/nf + 0.29)'" nrd="'0.29 / W'" nrs="'0.29 / W'" sa=0 sb=0 sd=0 mult=1 spiceprefix=X W=4 L=1 model=nfet_01v8 as="'int((nf+2)/2) * W/nf * 0.29'"}
C {sky130_fd_pr/nfet_01v8.sym} 1200 320 0 0 {name=MS3 nf=1 ad="'int((nf+1)/2) * W/nf * 0.29'" pd="'2*int((nf+1)/2) * (W/nf + 0.29)'" ps="'2*int((nf+2)/2) * (W/nf + 0.29)'" nrd="'0.29 / W'" nrs="'0.29 / W'" sa=0 sb=0 sd=0 mult=1 spiceprefix=X W=0.42 L=1 model=nfet_01v8 as="'int((nf+2)/2) * W/nf * 0.29'"}
C {sky130_fd_pr/nfet_01v8.sym} 0 640 0 0 {name=MON0 nf=1 ad="'int((nf+1)/2) * W/nf * 0.29'" pd="'2*int((nf+1)/2) * (W/nf + 0.29)'" ps="'2*int((nf+2)/2) * (W/nf + 0.29)'" nrd="'0.29 / W'" nrs="'0.29 / W'" sa=0 sb=0 sd=0 mult=1 spiceprefix=X W=8 L=4 model=nfet_01v8 as="'int((nf+2)/2) * W/nf * 0.29'"}
C {sky130_fd_pr/nfet_01v8.sym} 400 640 0 0 {name=MON1 nf=1 ad="'int((nf+1)/2) * W/nf * 0.29'" pd="'2*int((nf+1)/2) * (W/nf + 0.29)'" ps="'2*int((nf+2)/2) * (W/nf + 0.29)'" nrd="'0.29 / W'" nrs="'0.29 / W'" sa=0 sb=0 sd=0 mult=1 spiceprefix=X W=8 L=4 model=nfet_01v8 as="'int((nf+2)/2) * W/nf * 0.29'"}
C {sky130_fd_pr/pfet_01v8.sym} 800 640 0 0 {name=MOP0 nf=1 ad="'int((nf+1)/2) * W/nf * 0.29'" pd="'2*int((nf+1)/2) * (W/nf + 0.29)'" ps="'2*int((nf+2)/2) * (W/nf + 0.29)'" nrd="'0.29 / W'" nrs="'0.29 / W'" sa=0 sb=0 sd=0 mult=2 spiceprefix=X W=8 L=4 model=pfet_01v8 as="'int((nf+2)/2) * W/nf * 0.29'"}
C {sky130_fd_pr/pfet_01v8.sym} 1200 640 0 0 {name=MOP1 nf=1 ad="'int((nf+1)/2) * W/nf * 0.29'" pd="'2*int((nf+1)/2) * (W/nf + 0.29)'" ps="'2*int((nf+2)/2) * (W/nf + 0.29)'" nrd="'0.29 / W'" nrs="'0.29 / W'" sa=0 sb=0 sd=0 mult=2 spiceprefix=X W=8 L=4 model=pfet_01v8 as="'int((nf+2)/2) * W/nf * 0.29'"}
C {devices/lab_pin.sym} 20 30 1 0 {name=l1 lab=VBN}
C {devices/lab_pin.sym} -20 0 0 0 {name=l2 lab=VBP}
C {devices/lab_pin.sym} 20 -30 3 0 {name=l3 lab=VDD}
C {devices/lab_pin.sym} 20 0 0 1 {name=l4 lab=VDD}
C {devices/lab_pin.sym} 420 30 1 0 {name=l5 lab=VBP}
C {devices/lab_pin.sym} 380 0 0 0 {name=l6 lab=VBP}
C {devices/lab_pin.sym} 420 -30 3 0 {name=l7 lab=VDD}
C {devices/lab_pin.sym} 420 0 0 1 {name=l8 lab=VDD}
C {devices/lab_pin.sym} 820 -30 3 0 {name=l9 lab=VBN}
C {devices/lab_pin.sym} 780 0 0 0 {name=l10 lab=VBN}
C {devices/lab_pin.sym} 820 30 1 0 {name=l11 lab=VSS}
C {devices/lab_pin.sym} 820 0 0 1 {name=l12 lab=VSS}
C {devices/lab_pin.sym} 1220 -30 3 0 {name=l13 lab=VBP}
C {devices/lab_pin.sym} 1180 0 0 0 {name=l14 lab=VBN}
C {devices/lab_pin.sym} 1220 30 1 0 {name=l15 lab=ns}
C {devices/lab_pin.sym} 1220 0 0 1 {name=l16 lab=VSS}
C {devices/lab_pin.sym} 0 350 1 0 {name=l17 lab=VSS}
C {devices/lab_pin.sym} 0 290 3 0 {name=l18 lab=ns}
C {devices/lab_pin.sym} -20 320 0 0 {name=l19 lab=VSS}
C {devices/lab_pin.sym} 420 350 1 0 {name=l20 lab=su}
C {devices/lab_pin.sym} 380 320 0 0 {name=l21 lab=VSS}
C {devices/lab_pin.sym} 420 290 3 0 {name=l22 lab=VDD}
C {devices/lab_pin.sym} 420 320 0 1 {name=l23 lab=VDD}
C {devices/lab_pin.sym} 820 290 3 0 {name=l24 lab=su}
C {devices/lab_pin.sym} 780 320 0 0 {name=l25 lab=VBN}
C {devices/lab_pin.sym} 820 350 1 0 {name=l26 lab=VSS}
C {devices/lab_pin.sym} 820 320 0 1 {name=l27 lab=VSS}
C {devices/lab_pin.sym} 1220 290 3 0 {name=l28 lab=VBP}
C {devices/lab_pin.sym} 1180 320 0 0 {name=l29 lab=su}
C {devices/lab_pin.sym} 1220 350 1 0 {name=l30 lab=VSS}
C {devices/lab_pin.sym} 1220 320 0 1 {name=l31 lab=VSS}
C {devices/lab_pin.sym} 20 610 3 0 {name=l32 lab=IOUT_N0}
C {devices/lab_pin.sym} -20 640 0 0 {name=l33 lab=VBN}
C {devices/lab_pin.sym} 20 670 1 0 {name=l34 lab=VSS}
C {devices/lab_pin.sym} 20 640 0 1 {name=l35 lab=VSS}
C {devices/lab_pin.sym} 420 610 3 0 {name=l36 lab=IOUT_N1}
C {devices/lab_pin.sym} 380 640 0 0 {name=l37 lab=VBN}
C {devices/lab_pin.sym} 420 670 1 0 {name=l38 lab=VSS}
C {devices/lab_pin.sym} 420 640 0 1 {name=l39 lab=VSS}
C {devices/lab_pin.sym} 820 670 1 0 {name=l40 lab=IOUT_P0}
C {devices/lab_pin.sym} 780 640 0 0 {name=l41 lab=VBP}
C {devices/lab_pin.sym} 820 610 3 0 {name=l42 lab=VDD}
C {devices/lab_pin.sym} 820 640 0 1 {name=l43 lab=VDD}
C {devices/lab_pin.sym} 1220 670 1 0 {name=l44 lab=IOUT_P1}
C {devices/lab_pin.sym} 1180 640 0 0 {name=l45 lab=VBP}
C {devices/lab_pin.sym} 1220 610 3 0 {name=l46 lab=VDD}
C {devices/lab_pin.sym} 1220 640 0 1 {name=l47 lab=VDD}
