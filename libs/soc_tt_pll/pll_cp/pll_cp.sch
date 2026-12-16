v {xschem version=3.4.5 file_version=1.2
}
G {}
C {devices/iopin.sym} -160 0 0 0 {name=p1 lab=VDD}
C {devices/ipin.sym} -300 30 0 0 {name=p2 lab=UP}
C {devices/ipin.sym} -300 60 0 0 {name=p3 lab=DN}
C {devices/ipin.sym} -300 90 0 0 {name=p4 lab=IBIAS}
C {devices/opin.sym} -160 120 0 0 {name=p5 lab=OUT}
C {devices/iopin.sym} -160 150 0 0 {name=p6 lab=VSS}
C {sky130_fd_pr/nfet_01v8.sym} 0 0 0 0 {name=XI1N nf=1 ad="'int((nf+1)/2) * W/nf * 0.29'" pd="'2*int((nf+1)/2) * (W/nf + 0.29)'" ps="'2*int((nf+2)/2) * (W/nf + 0.29)'" nrd="'0.29 / W'" nrs="'0.29 / W'" sa=0 sb=0 sd=0 mult=1 spiceprefix=X W=0.42 L=0.15 model=nfet_01v8 as="'int((nf+2)/2) * W/nf * 0.29'"}
C {sky130_fd_pr/pfet_01v8.sym} 400 0 0 0 {name=XI1P nf=1 ad="'int((nf+1)/2) * W/nf * 0.29'" pd="'2*int((nf+1)/2) * (W/nf + 0.29)'" ps="'2*int((nf+2)/2) * (W/nf + 0.29)'" nrd="'0.29 / W'" nrs="'0.29 / W'" sa=0 sb=0 sd=0 mult=1 spiceprefix=X W=1.0 L=0.15 model=pfet_01v8 as="'int((nf+2)/2) * W/nf * 0.29'"}
C {sky130_fd_pr/nfet_01v8.sym} 800 0 0 0 {name=XI2N nf=1 ad="'int((nf+1)/2) * W/nf * 0.29'" pd="'2*int((nf+1)/2) * (W/nf + 0.29)'" ps="'2*int((nf+2)/2) * (W/nf + 0.29)'" nrd="'0.29 / W'" nrs="'0.29 / W'" sa=0 sb=0 sd=0 mult=1 spiceprefix=X W=0.42 L=0.15 model=nfet_01v8 as="'int((nf+2)/2) * W/nf * 0.29'"}
C {sky130_fd_pr/pfet_01v8.sym} 1200 0 0 0 {name=XI2P nf=1 ad="'int((nf+1)/2) * W/nf * 0.29'" pd="'2*int((nf+1)/2) * (W/nf + 0.29)'" ps="'2*int((nf+2)/2) * (W/nf + 0.29)'" nrd="'0.29 / W'" nrs="'0.29 / W'" sa=0 sb=0 sd=0 mult=1 spiceprefix=X W=1.0 L=0.15 model=pfet_01v8 as="'int((nf+2)/2) * W/nf * 0.29'"}
C {sky130_fd_pr/nfet_01v8.sym} 1600 0 0 0 {name=XI3N nf=1 ad="'int((nf+1)/2) * W/nf * 0.29'" pd="'2*int((nf+1)/2) * (W/nf + 0.29)'" ps="'2*int((nf+2)/2) * (W/nf + 0.29)'" nrd="'0.29 / W'" nrs="'0.29 / W'" sa=0 sb=0 sd=0 mult=1 spiceprefix=X W=0.42 L=0.15 model=nfet_01v8 as="'int((nf+2)/2) * W/nf * 0.29'"}
C {sky130_fd_pr/pfet_01v8.sym} 2000 0 0 0 {name=XI3P nf=1 ad="'int((nf+1)/2) * W/nf * 0.29'" pd="'2*int((nf+1)/2) * (W/nf + 0.29)'" ps="'2*int((nf+2)/2) * (W/nf + 0.29)'" nrd="'0.29 / W'" nrs="'0.29 / W'" sa=0 sb=0 sd=0 mult=1 spiceprefix=X W=1.0 L=0.15 model=pfet_01v8 as="'int((nf+2)/2) * W/nf * 0.29'"}
C {sky130_fd_pr/nfet_01v8.sym} 0 320 0 0 {name=XI4N nf=1 ad="'int((nf+1)/2) * W/nf * 0.29'" pd="'2*int((nf+1)/2) * (W/nf + 0.29)'" ps="'2*int((nf+2)/2) * (W/nf + 0.29)'" nrd="'0.29 / W'" nrs="'0.29 / W'" sa=0 sb=0 sd=0 mult=1 spiceprefix=X W=0.42 L=0.15 model=nfet_01v8 as="'int((nf+2)/2) * W/nf * 0.29'"}
C {sky130_fd_pr/pfet_01v8.sym} 400 320 0 0 {name=XI4P nf=1 ad="'int((nf+1)/2) * W/nf * 0.29'" pd="'2*int((nf+1)/2) * (W/nf + 0.29)'" ps="'2*int((nf+2)/2) * (W/nf + 0.29)'" nrd="'0.29 / W'" nrs="'0.29 / W'" sa=0 sb=0 sd=0 mult=1 spiceprefix=X W=1.0 L=0.15 model=pfet_01v8 as="'int((nf+2)/2) * W/nf * 0.29'"}
C {sky130_fd_pr/nfet_01v8.sym} 800 320 0 0 {name=MB0 nf=1 ad="'int((nf+1)/2) * W/nf * 0.29'" pd="'2*int((nf+1)/2) * (W/nf + 0.29)'" ps="'2*int((nf+2)/2) * (W/nf + 0.29)'" nrd="'0.29 / W'" nrs="'0.29 / W'" sa=0 sb=0 sd=0 mult=1 spiceprefix=X W=2.0 L=2 model=nfet_01v8 as="'int((nf+2)/2) * W/nf * 0.29'"}
C {sky130_fd_pr/nfet_01v8.sym} 1200 320 0 0 {name=MB1 nf=1 ad="'int((nf+1)/2) * W/nf * 0.29'" pd="'2*int((nf+1)/2) * (W/nf + 0.29)'" ps="'2*int((nf+2)/2) * (W/nf + 0.29)'" nrd="'0.29 / W'" nrs="'0.29 / W'" sa=0 sb=0 sd=0 mult=1 spiceprefix=X W=4 L=2 model=nfet_01v8 as="'int((nf+2)/2) * W/nf * 0.29'"}
C {sky130_fd_pr/pfet_01v8.sym} 1600 320 0 0 {name=MB2 nf=1 ad="'int((nf+1)/2) * W/nf * 0.29'" pd="'2*int((nf+1)/2) * (W/nf + 0.29)'" ps="'2*int((nf+2)/2) * (W/nf + 0.29)'" nrd="'0.29 / W'" nrs="'0.29 / W'" sa=0 sb=0 sd=0 mult=1 spiceprefix=X W=16 L=2 model=pfet_01v8 as="'int((nf+2)/2) * W/nf * 0.29'"}
C {sky130_fd_pr/nfet_01v8.sym} 2000 320 0 0 {name=MB3 nf=1 ad="'int((nf+1)/2) * W/nf * 0.29'" pd="'2*int((nf+1)/2) * (W/nf + 0.29)'" ps="'2*int((nf+2)/2) * (W/nf + 0.29)'" nrd="'0.29 / W'" nrs="'0.29 / W'" sa=0 sb=0 sd=0 mult=1 spiceprefix=X W=2.0 L=2 model=nfet_01v8 as="'int((nf+2)/2) * W/nf * 0.29'"}
C {sky130_fd_pr/pfet_01v8.sym} 0 640 0 0 {name=MB4 nf=1 ad="'int((nf+1)/2) * W/nf * 0.29'" pd="'2*int((nf+1)/2) * (W/nf + 0.29)'" ps="'2*int((nf+2)/2) * (W/nf + 0.29)'" nrd="'0.29 / W'" nrs="'0.29 / W'" sa=0 sb=0 sd=0 mult=1 spiceprefix=X W=4.0 L=2 model=pfet_01v8 as="'int((nf+2)/2) * W/nf * 0.29'"}
C {sky130_fd_pr/pfet_01v8.sym} 400 640 0 0 {name=MB5 nf=1 ad="'int((nf+1)/2) * W/nf * 0.29'" pd="'2*int((nf+1)/2) * (W/nf + 0.29)'" ps="'2*int((nf+2)/2) * (W/nf + 0.29)'" nrd="'0.29 / W'" nrs="'0.29 / W'" sa=0 sb=0 sd=0 mult=1 spiceprefix=X W=8.0 L=2 model=pfet_01v8 as="'int((nf+2)/2) * W/nf * 0.29'"}
C {sky130_fd_pr/nfet_01v8.sym} 800 640 0 0 {name=MB6 nf=1 ad="'int((nf+1)/2) * W/nf * 0.29'" pd="'2*int((nf+1)/2) * (W/nf + 0.29)'" ps="'2*int((nf+2)/2) * (W/nf + 0.29)'" nrd="'0.29 / W'" nrs="'0.29 / W'" sa=0 sb=0 sd=0 mult=1 spiceprefix=X W=0.8 L=2 model=nfet_01v8 as="'int((nf+2)/2) * W/nf * 0.29'"}
C {sky130_fd_pr/pfet_01v8.sym} 1200 640 0 0 {name=MP1 nf=1 ad="'int((nf+1)/2) * W/nf * 0.29'" pd="'2*int((nf+1)/2) * (W/nf + 0.29)'" ps="'2*int((nf+2)/2) * (W/nf + 0.29)'" nrd="'0.29 / W'" nrs="'0.29 / W'" sa=0 sb=0 sd=0 mult=1 spiceprefix=X W=16 L=2 model=pfet_01v8 as="'int((nf+2)/2) * W/nf * 0.29'"}
C {sky130_fd_pr/pfet_01v8.sym} 1600 640 0 0 {name=MP2 nf=1 ad="'int((nf+1)/2) * W/nf * 0.29'" pd="'2*int((nf+1)/2) * (W/nf + 0.29)'" ps="'2*int((nf+2)/2) * (W/nf + 0.29)'" nrd="'0.29 / W'" nrs="'0.29 / W'" sa=0 sb=0 sd=0 mult=1 spiceprefix=X W=16 L=0.5 model=pfet_01v8 as="'int((nf+2)/2) * W/nf * 0.29'"}
C {sky130_fd_pr/pfet_01v8.sym} 2000 640 0 0 {name=MP3 nf=1 ad="'int((nf+1)/2) * W/nf * 0.29'" pd="'2*int((nf+1)/2) * (W/nf + 0.29)'" ps="'2*int((nf+2)/2) * (W/nf + 0.29)'" nrd="'0.29 / W'" nrs="'0.29 / W'" sa=0 sb=0 sd=0 mult=1 spiceprefix=X W=2 L=0.15 model=pfet_01v8 as="'int((nf+2)/2) * W/nf * 0.29'"}
C {sky130_fd_pr/pfet_01v8.sym} 0 960 0 0 {name=MP4 nf=1 ad="'int((nf+1)/2) * W/nf * 0.29'" pd="'2*int((nf+1)/2) * (W/nf + 0.29)'" ps="'2*int((nf+2)/2) * (W/nf + 0.29)'" nrd="'0.29 / W'" nrs="'0.29 / W'" sa=0 sb=0 sd=0 mult=1 spiceprefix=X W=2 L=0.15 model=pfet_01v8 as="'int((nf+2)/2) * W/nf * 0.29'"}
C {sky130_fd_pr/nfet_01v8.sym} 400 960 0 0 {name=MN1 nf=1 ad="'int((nf+1)/2) * W/nf * 0.29'" pd="'2*int((nf+1)/2) * (W/nf + 0.29)'" ps="'2*int((nf+2)/2) * (W/nf + 0.29)'" nrd="'0.29 / W'" nrs="'0.29 / W'" sa=0 sb=0 sd=0 mult=1 spiceprefix=X W=4 L=2 model=nfet_01v8 as="'int((nf+2)/2) * W/nf * 0.29'"}
C {sky130_fd_pr/nfet_01v8.sym} 800 960 0 0 {name=MN2 nf=1 ad="'int((nf+1)/2) * W/nf * 0.29'" pd="'2*int((nf+1)/2) * (W/nf + 0.29)'" ps="'2*int((nf+2)/2) * (W/nf + 0.29)'" nrd="'0.29 / W'" nrs="'0.29 / W'" sa=0 sb=0 sd=0 mult=1 spiceprefix=X W=4 L=0.5 model=nfet_01v8 as="'int((nf+2)/2) * W/nf * 0.29'"}
C {sky130_fd_pr/nfet_01v8.sym} 1200 960 0 0 {name=MN3 nf=1 ad="'int((nf+1)/2) * W/nf * 0.29'" pd="'2*int((nf+1)/2) * (W/nf + 0.29)'" ps="'2*int((nf+2)/2) * (W/nf + 0.29)'" nrd="'0.29 / W'" nrs="'0.29 / W'" sa=0 sb=0 sd=0 mult=1 spiceprefix=X W=1 L=0.15 model=nfet_01v8 as="'int((nf+2)/2) * W/nf * 0.29'"}
C {sky130_fd_pr/nfet_01v8.sym} 1600 960 0 0 {name=MN4 nf=1 ad="'int((nf+1)/2) * W/nf * 0.29'" pd="'2*int((nf+1)/2) * (W/nf + 0.29)'" ps="'2*int((nf+2)/2) * (W/nf + 0.29)'" nrd="'0.29 / W'" nrs="'0.29 / W'" sa=0 sb=0 sd=0 mult=1 spiceprefix=X W=1 L=0.15 model=nfet_01v8 as="'int((nf+2)/2) * W/nf * 0.29'"}
C {sky130_fd_pr/pfet_01v8.sym} 2000 960 0 0 {name=MB7 nf=1 ad="'int((nf+1)/2) * W/nf * 0.29'" pd="'2*int((nf+1)/2) * (W/nf + 0.29)'" ps="'2*int((nf+2)/2) * (W/nf + 0.29)'" nrd="'0.29 / W'" nrs="'0.29 / W'" sa=0 sb=0 sd=0 mult=1 spiceprefix=X W=8.0 L=2 model=pfet_01v8 as="'int((nf+2)/2) * W/nf * 0.29'"}
C {sky130_ana_ip/ana_ota_5t/ana_ota_5t.sym} 0 1280 0 0 {name=XBUF}
C {sky130_fd_pr/cap_mim_m3_1.sym} 400 1280 0 0 {name=CREP W=20 L=20 MF=1 model=cap_mim_m3_1 spiceprefix=X}
C {devices/lab_pin.sym} 20 -30 3 0 {name=l1 lab=upb}
C {devices/lab_pin.sym} -20 0 0 0 {name=l2 lab=UP}
C {devices/lab_pin.sym} 20 30 1 0 {name=l3 lab=VSS}
C {devices/lab_pin.sym} 20 0 0 1 {name=l4 lab=VSS}
C {devices/lab_pin.sym} 420 30 1 0 {name=l5 lab=upb}
C {devices/lab_pin.sym} 380 0 0 0 {name=l6 lab=UP}
C {devices/lab_pin.sym} 420 -30 3 0 {name=l7 lab=VDD}
C {devices/lab_pin.sym} 420 0 0 1 {name=l8 lab=VDD}
C {devices/lab_pin.sym} 820 -30 3 0 {name=l9 lab=dnb}
C {devices/lab_pin.sym} 780 0 0 0 {name=l10 lab=DN}
C {devices/lab_pin.sym} 820 30 1 0 {name=l11 lab=VSS}
C {devices/lab_pin.sym} 820 0 0 1 {name=l12 lab=VSS}
C {devices/lab_pin.sym} 1220 30 1 0 {name=l13 lab=dnb}
C {devices/lab_pin.sym} 1180 0 0 0 {name=l14 lab=DN}
C {devices/lab_pin.sym} 1220 -30 3 0 {name=l15 lab=VDD}
C {devices/lab_pin.sym} 1220 0 0 1 {name=l16 lab=VDD}
C {devices/lab_pin.sym} 1620 -30 3 0 {name=l17 lab=dnd}
C {devices/lab_pin.sym} 1580 0 0 0 {name=l18 lab=dnb}
C {devices/lab_pin.sym} 1620 30 1 0 {name=l19 lab=VSS}
C {devices/lab_pin.sym} 1620 0 0 1 {name=l20 lab=VSS}
C {devices/lab_pin.sym} 2020 30 1 0 {name=l21 lab=dnd}
C {devices/lab_pin.sym} 1980 0 0 0 {name=l22 lab=dnb}
C {devices/lab_pin.sym} 2020 -30 3 0 {name=l23 lab=VDD}
C {devices/lab_pin.sym} 2020 0 0 1 {name=l24 lab=VDD}
C {devices/lab_pin.sym} 20 290 3 0 {name=l25 lab=upd}
C {devices/lab_pin.sym} -20 320 0 0 {name=l26 lab=upb}
C {devices/lab_pin.sym} 20 350 1 0 {name=l27 lab=VSS}
C {devices/lab_pin.sym} 20 320 0 1 {name=l28 lab=VSS}
C {devices/lab_pin.sym} 420 350 1 0 {name=l29 lab=upd}
C {devices/lab_pin.sym} 380 320 0 0 {name=l30 lab=upb}
C {devices/lab_pin.sym} 420 290 3 0 {name=l31 lab=VDD}
C {devices/lab_pin.sym} 420 320 0 1 {name=l32 lab=VDD}
C {devices/lab_pin.sym} 820 290 3 0 {name=l33 lab=IBIAS}
C {devices/lab_pin.sym} 780 320 0 0 {name=l34 lab=IBIAS}
C {devices/lab_pin.sym} 820 350 1 0 {name=l35 lab=VSS}
C {devices/lab_pin.sym} 820 320 0 1 {name=l36 lab=VSS}
C {devices/lab_pin.sym} 1220 290 3 0 {name=l37 lab=pb}
C {devices/lab_pin.sym} 1180 320 0 0 {name=l38 lab=IBIAS}
C {devices/lab_pin.sym} 1220 350 1 0 {name=l39 lab=VSS}
C {devices/lab_pin.sym} 1220 320 0 1 {name=l40 lab=VSS}
C {devices/lab_pin.sym} 1620 350 1 0 {name=l41 lab=pb}
C {devices/lab_pin.sym} 1580 320 0 0 {name=l42 lab=pb}
C {devices/lab_pin.sym} 1620 290 3 0 {name=l43 lab=VDD}
C {devices/lab_pin.sym} 1620 320 0 1 {name=l44 lab=VDD}
C {devices/lab_pin.sym} 2020 290 3 0 {name=l45 lab=pcb}
C {devices/lab_pin.sym} 1980 320 0 0 {name=l46 lab=IBIAS}
C {devices/lab_pin.sym} 2020 350 1 0 {name=l47 lab=VSS}
C {devices/lab_pin.sym} 2020 320 0 1 {name=l48 lab=VSS}
C {devices/lab_pin.sym} 20 670 1 0 {name=l49 lab=pcb}
C {devices/lab_pin.sym} -20 640 0 0 {name=l50 lab=pcb}
C {devices/lab_pin.sym} 20 610 3 0 {name=l51 lab=VDD}
C {devices/lab_pin.sym} 20 640 0 1 {name=l52 lab=VDD}
C {devices/lab_pin.sym} 420 670 1 0 {name=l53 lab=ncb}
C {devices/lab_pin.sym} 380 640 0 0 {name=l54 lab=pb}
C {devices/lab_pin.sym} 420 610 3 0 {name=l55 lab=VDD}
C {devices/lab_pin.sym} 420 640 0 1 {name=l56 lab=VDD}
C {devices/lab_pin.sym} 820 610 3 0 {name=l57 lab=ncb}
C {devices/lab_pin.sym} 780 640 0 0 {name=l58 lab=ncb}
C {devices/lab_pin.sym} 820 670 1 0 {name=l59 lab=VSS}
C {devices/lab_pin.sym} 820 640 0 1 {name=l60 lab=VSS}
C {devices/lab_pin.sym} 1220 670 1 0 {name=l61 lab=ps}
C {devices/lab_pin.sym} 1180 640 0 0 {name=l62 lab=pb}
C {devices/lab_pin.sym} 1220 610 3 0 {name=l63 lab=VDD}
C {devices/lab_pin.sym} 1220 640 0 1 {name=l64 lab=VDD}
C {devices/lab_pin.sym} 1620 670 1 0 {name=l65 lab=pc}
C {devices/lab_pin.sym} 1580 640 0 0 {name=l66 lab=pcb}
C {devices/lab_pin.sym} 1620 610 3 0 {name=l67 lab=ps}
C {devices/lab_pin.sym} 1620 640 0 1 {name=l68 lab=VDD}
C {devices/lab_pin.sym} 2020 670 1 0 {name=l69 lab=OUT}
C {devices/lab_pin.sym} 1980 640 0 0 {name=l70 lab=upb}
C {devices/lab_pin.sym} 2020 610 3 0 {name=l71 lab=pc}
C {devices/lab_pin.sym} 2020 640 0 1 {name=l72 lab=VDD}
C {devices/lab_pin.sym} 20 990 1 0 {name=l73 lab=vrep}
C {devices/lab_pin.sym} -20 960 0 0 {name=l74 lab=upd}
C {devices/lab_pin.sym} 20 930 3 0 {name=l75 lab=pc}
C {devices/lab_pin.sym} 20 960 0 1 {name=l76 lab=VDD}
C {devices/lab_pin.sym} 420 930 3 0 {name=l77 lab=ns}
C {devices/lab_pin.sym} 380 960 0 0 {name=l78 lab=IBIAS}
C {devices/lab_pin.sym} 420 990 1 0 {name=l79 lab=VSS}
C {devices/lab_pin.sym} 420 960 0 1 {name=l80 lab=VSS}
C {devices/lab_pin.sym} 820 930 3 0 {name=l81 lab=nc}
C {devices/lab_pin.sym} 780 960 0 0 {name=l82 lab=ncb}
C {devices/lab_pin.sym} 820 990 1 0 {name=l83 lab=ns}
C {devices/lab_pin.sym} 820 960 0 1 {name=l84 lab=VSS}
C {devices/lab_pin.sym} 1220 930 3 0 {name=l85 lab=OUT}
C {devices/lab_pin.sym} 1180 960 0 0 {name=l86 lab=dnd}
C {devices/lab_pin.sym} 1220 990 1 0 {name=l87 lab=nc}
C {devices/lab_pin.sym} 1220 960 0 1 {name=l88 lab=VSS}
C {devices/lab_pin.sym} 1620 930 3 0 {name=l89 lab=vrep}
C {devices/lab_pin.sym} 1580 960 0 0 {name=l90 lab=dnb}
C {devices/lab_pin.sym} 1620 990 1 0 {name=l91 lab=nc}
C {devices/lab_pin.sym} 1620 960 0 1 {name=l92 lab=VSS}
C {devices/lab_pin.sym} 2020 990 1 0 {name=l93 lab=ob}
C {devices/lab_pin.sym} 1980 960 0 0 {name=l94 lab=pb}
C {devices/lab_pin.sym} 2020 930 3 0 {name=l95 lab=VDD}
C {devices/lab_pin.sym} 2020 960 0 1 {name=l96 lab=VDD}
C {devices/lab_pin.sym} 0 1220 3 0 {name=l97 lab=VDD}
C {devices/lab_pin.sym} -70 1260 0 0 {name=l98 lab=OUT}
C {devices/lab_pin.sym} -70 1280 0 0 {name=l99 lab=vrep}
C {devices/lab_pin.sym} -70 1300 0 0 {name=l100 lab=ob}
C {devices/lab_pin.sym} 70 1280 0 1 {name=l101 lab=vrep}
C {devices/lab_pin.sym} 0 1340 1 0 {name=l102 lab=VSS}
C {devices/lab_pin.sym} 400 1250 3 0 {name=l103 lab=vrep}
C {devices/lab_pin.sym} 400 1310 1 0 {name=l104 lab=VSS}
