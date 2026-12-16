v {xschem version=3.4.5 file_version=1.2
}
G {}
C {devices/iopin.sym} -160 0 0 0 {name=p1 lab=VDD}
C {devices/iopin.sym} -160 30 0 0 {name=p2 lab=VSS}
C {devices/opin.sym} -160 60 0 0 {name=p3 lab=VREF}
C {sky130_fd_pr/pfet_01v8_lvt.sym} 0 0 0 0 {name=MP1 nf=1 ad="'int((nf+1)/2) * W/nf * 0.29'" pd="'2*int((nf+1)/2) * (W/nf + 0.29)'" ps="'2*int((nf+2)/2) * (W/nf + 0.29)'" nrd="'0.29 / W'" nrs="'0.29 / W'" sa=0 sb=0 sd=0 mult=8 spiceprefix=X W=8 L=8 model=pfet_01v8_lvt as="'int((nf+2)/2) * W/nf * 0.29'"}
C {sky130_fd_pr/pfet_01v8_lvt.sym} 400 0 0 0 {name=MP2 nf=1 ad="'int((nf+1)/2) * W/nf * 0.29'" pd="'2*int((nf+1)/2) * (W/nf + 0.29)'" ps="'2*int((nf+2)/2) * (W/nf + 0.29)'" nrd="'0.29 / W'" nrs="'0.29 / W'" sa=0 sb=0 sd=0 mult=8 spiceprefix=X W=8 L=8 model=pfet_01v8_lvt as="'int((nf+2)/2) * W/nf * 0.29'"}
C {sky130_fd_pr/pfet_01v8_lvt.sym} 800 0 0 0 {name=MP3 nf=1 ad="'int((nf+1)/2) * W/nf * 0.29'" pd="'2*int((nf+1)/2) * (W/nf + 0.29)'" ps="'2*int((nf+2)/2) * (W/nf + 0.29)'" nrd="'0.29 / W'" nrs="'0.29 / W'" sa=0 sb=0 sd=0 mult=8 spiceprefix=X W=8 L=8 model=pfet_01v8_lvt as="'int((nf+2)/2) * W/nf * 0.29'"}
C {sky130_fd_pr/pfet_01v8_lvt.sym} 1200 0 0 0 {name=MP5 nf=1 ad="'int((nf+1)/2) * W/nf * 0.29'" pd="'2*int((nf+1)/2) * (W/nf + 0.29)'" ps="'2*int((nf+2)/2) * (W/nf + 0.29)'" nrd="'0.29 / W'" nrs="'0.29 / W'" sa=0 sb=0 sd=0 mult=2 spiceprefix=X W=8 L=8 model=pfet_01v8_lvt as="'int((nf+2)/2) * W/nf * 0.29'"}
C {sky130_fd_pr/res_xhigh_po_1p41.sym} 1600 0 0 0 {name=RXA L=3 model=res_xhigh_po_1p41 spiceprefix=X mult=1}
C {sky130_fd_pr/pnp_05v5.sym} 2000 0 0 0 {name=Q1 model=pnp_05v5_W3p40L3p40 m=1 spiceprefix=X}
C {sky130_fd_pr/res_xhigh_po_1p41.sym} 0 320 0 0 {name=RXB L=3 model=res_xhigh_po_1p41 spiceprefix=X mult=1}
C {sky130_fd_pr/res_xhigh_po_1p41.sym} 400 320 0 0 {name=R1 L=13.1 model=res_xhigh_po_1p41 spiceprefix=X mult=1}
C {sky130_fd_pr/pnp_05v5.sym} 800 320 0 0 {name=Q2 model=pnp_05v5_W3p40L3p40 m=24 spiceprefix=X}
C {sky130_fd_pr/res_xhigh_po_1p41.sym} 1200 320 0 0 {name=R2 L=67.5 model=res_xhigh_po_1p41 spiceprefix=X mult=1}
C {sky130_fd_pr/pnp_05v5.sym} 1600 320 0 0 {name=Q3 model=pnp_05v5_W3p40L3p40 m=1 spiceprefix=X}
C {sky130_fd_pr/res_xhigh_po_0p35.sym} 2000 320 0 0 {name=RB L=100 model=res_xhigh_po_0p35 spiceprefix=X mult=1}
C {sky130_fd_pr/nfet_01v8.sym} 0 640 0 0 {name=MN4 nf=1 ad="'int((nf+1)/2) * W/nf * 0.29'" pd="'2*int((nf+1)/2) * (W/nf + 0.29)'" ps="'2*int((nf+2)/2) * (W/nf + 0.29)'" nrd="'0.29 / W'" nrs="'0.29 / W'" sa=0 sb=0 sd=0 mult=1 spiceprefix=X W=8 L=2 model=nfet_01v8 as="'int((nf+2)/2) * W/nf * 0.29'"}
C {sky130_fd_pr/nfet_01v8_lvt.sym} 400 640 0 0 {name=MA1 nf=1 ad="'int((nf+1)/2) * W/nf * 0.29'" pd="'2*int((nf+1)/2) * (W/nf + 0.29)'" ps="'2*int((nf+2)/2) * (W/nf + 0.29)'" nrd="'0.29 / W'" nrs="'0.29 / W'" sa=0 sb=0 sd=0 mult=4 spiceprefix=X W=8 L=4 model=nfet_01v8_lvt as="'int((nf+2)/2) * W/nf * 0.29'"}
C {sky130_fd_pr/nfet_01v8_lvt.sym} 800 640 0 0 {name=MA2 nf=1 ad="'int((nf+1)/2) * W/nf * 0.29'" pd="'2*int((nf+1)/2) * (W/nf + 0.29)'" ps="'2*int((nf+2)/2) * (W/nf + 0.29)'" nrd="'0.29 / W'" nrs="'0.29 / W'" sa=0 sb=0 sd=0 mult=4 spiceprefix=X W=8 L=4 model=nfet_01v8_lvt as="'int((nf+2)/2) * W/nf * 0.29'"}
C {sky130_fd_pr/pfet_01v8_lvt.sym} 1200 640 0 0 {name=MA3 nf=1 ad="'int((nf+1)/2) * W/nf * 0.29'" pd="'2*int((nf+1)/2) * (W/nf + 0.29)'" ps="'2*int((nf+2)/2) * (W/nf + 0.29)'" nrd="'0.29 / W'" nrs="'0.29 / W'" sa=0 sb=0 sd=0 mult=4 spiceprefix=X W=4 L=16 model=pfet_01v8_lvt as="'int((nf+2)/2) * W/nf * 0.29'"}
C {sky130_fd_pr/pfet_01v8_lvt.sym} 1600 640 0 0 {name=MA4 nf=1 ad="'int((nf+1)/2) * W/nf * 0.29'" pd="'2*int((nf+1)/2) * (W/nf + 0.29)'" ps="'2*int((nf+2)/2) * (W/nf + 0.29)'" nrd="'0.29 / W'" nrs="'0.29 / W'" sa=0 sb=0 sd=0 mult=4 spiceprefix=X W=4 L=16 model=pfet_01v8_lvt as="'int((nf+2)/2) * W/nf * 0.29'"}
C {sky130_fd_pr/nfet_01v8.sym} 2000 640 0 0 {name=MA5 nf=1 ad="'int((nf+1)/2) * W/nf * 0.29'" pd="'2*int((nf+1)/2) * (W/nf + 0.29)'" ps="'2*int((nf+2)/2) * (W/nf + 0.29)'" nrd="'0.29 / W'" nrs="'0.29 / W'" sa=0 sb=0 sd=0 mult=2 spiceprefix=X W=8 L=2 model=nfet_01v8 as="'int((nf+2)/2) * W/nf * 0.29'"}
C {sky130_fd_pr/cap_mim_m3_1.sym} 0 960 2 0 {name=CC model=cap_mim_m3_1 W=30 L=30 MF=1 spiceprefix=X}
C {sky130_fd_pr/nfet_01v8.sym} 400 960 0 0 {name=MK0 nf=1 ad="'int((nf+1)/2) * W/nf * 0.29'" pd="'2*int((nf+1)/2) * (W/nf + 0.29)'" ps="'2*int((nf+2)/2) * (W/nf + 0.29)'" nrd="'0.29 / W'" nrs="'0.29 / W'" sa=0 sb=0 sd=0 mult=1 spiceprefix=X W=0.42 L=1 model=nfet_01v8 as="'int((nf+2)/2) * W/nf * 0.29'"}
C {sky130_fd_pr/nfet_01v8.sym} 800 960 0 0 {name=MK1 nf=1 ad="'int((nf+1)/2) * W/nf * 0.29'" pd="'2*int((nf+1)/2) * (W/nf + 0.29)'" ps="'2*int((nf+2)/2) * (W/nf + 0.29)'" nrd="'0.29 / W'" nrs="'0.29 / W'" sa=0 sb=0 sd=0 mult=1 spiceprefix=X W=0.42 L=1 model=nfet_01v8 as="'int((nf+2)/2) * W/nf * 0.29'"}
C {sky130_fd_pr/nfet_01v8.sym} 1200 960 0 0 {name=MK2 nf=1 ad="'int((nf+1)/2) * W/nf * 0.29'" pd="'2*int((nf+1)/2) * (W/nf + 0.29)'" ps="'2*int((nf+2)/2) * (W/nf + 0.29)'" nrd="'0.29 / W'" nrs="'0.29 / W'" sa=0 sb=0 sd=0 mult=1 spiceprefix=X W=0.42 L=1 model=nfet_01v8 as="'int((nf+2)/2) * W/nf * 0.29'"}
C {sky130_fd_pr/nfet_01v8.sym} 1600 960 0 0 {name=MK3 nf=1 ad="'int((nf+1)/2) * W/nf * 0.29'" pd="'2*int((nf+1)/2) * (W/nf + 0.29)'" ps="'2*int((nf+2)/2) * (W/nf + 0.29)'" nrd="'0.29 / W'" nrs="'0.29 / W'" sa=0 sb=0 sd=0 mult=1 spiceprefix=X W=0.42 L=1 model=nfet_01v8 as="'int((nf+2)/2) * W/nf * 0.29'"}
C {sky130_fd_pr/nfet_01v8.sym} 2000 960 0 0 {name=MK4 nf=1 ad="'int((nf+1)/2) * W/nf * 0.29'" pd="'2*int((nf+1)/2) * (W/nf + 0.29)'" ps="'2*int((nf+2)/2) * (W/nf + 0.29)'" nrd="'0.29 / W'" nrs="'0.29 / W'" sa=0 sb=0 sd=0 mult=1 spiceprefix=X W=0.42 L=1 model=nfet_01v8 as="'int((nf+2)/2) * W/nf * 0.29'"}
C {sky130_fd_pr/nfet_01v8.sym} 0 1280 0 0 {name=MK5 nf=1 ad="'int((nf+1)/2) * W/nf * 0.29'" pd="'2*int((nf+1)/2) * (W/nf + 0.29)'" ps="'2*int((nf+2)/2) * (W/nf + 0.29)'" nrd="'0.29 / W'" nrs="'0.29 / W'" sa=0 sb=0 sd=0 mult=1 spiceprefix=X W=0.42 L=1 model=nfet_01v8 as="'int((nf+2)/2) * W/nf * 0.29'"}
C {sky130_fd_pr/nfet_01v8.sym} 400 1280 0 0 {name=MK6 nf=1 ad="'int((nf+1)/2) * W/nf * 0.29'" pd="'2*int((nf+1)/2) * (W/nf + 0.29)'" ps="'2*int((nf+2)/2) * (W/nf + 0.29)'" nrd="'0.29 / W'" nrs="'0.29 / W'" sa=0 sb=0 sd=0 mult=1 spiceprefix=X W=0.42 L=1 model=nfet_01v8 as="'int((nf+2)/2) * W/nf * 0.29'"}
C {sky130_fd_pr/pfet_01v8.sym} 800 1280 0 0 {name=MKP nf=1 ad="'int((nf+1)/2) * W/nf * 0.29'" pd="'2*int((nf+1)/2) * (W/nf + 0.29)'" ps="'2*int((nf+2)/2) * (W/nf + 0.29)'" nrd="'0.29 / W'" nrs="'0.29 / W'" sa=0 sb=0 sd=0 mult=1 spiceprefix=X W=0.42 L=1 model=pfet_01v8 as="'int((nf+2)/2) * W/nf * 0.29'"}
C {sky130_fd_pr/pfet_01v8.sym} 1200 1280 0 0 {name=MS1 nf=1 ad="'int((nf+1)/2) * W/nf * 0.29'" pd="'2*int((nf+1)/2) * (W/nf + 0.29)'" ps="'2*int((nf+2)/2) * (W/nf + 0.29)'" nrd="'0.29 / W'" nrs="'0.29 / W'" sa=0 sb=0 sd=0 mult=1 spiceprefix=X W=0.42 L=40 model=pfet_01v8 as="'int((nf+2)/2) * W/nf * 0.29'"}
C {sky130_fd_pr/nfet_01v8.sym} 1600 1280 0 0 {name=MS2 nf=1 ad="'int((nf+1)/2) * W/nf * 0.29'" pd="'2*int((nf+1)/2) * (W/nf + 0.29)'" ps="'2*int((nf+2)/2) * (W/nf + 0.29)'" nrd="'0.29 / W'" nrs="'0.29 / W'" sa=0 sb=0 sd=0 mult=1 spiceprefix=X W=0.42 L=8 model=nfet_01v8 as="'int((nf+2)/2) * W/nf * 0.29'"}
C {sky130_fd_pr/nfet_01v8.sym} 2000 1280 0 0 {name=MS3 nf=1 ad="'int((nf+1)/2) * W/nf * 0.29'" pd="'2*int((nf+1)/2) * (W/nf + 0.29)'" ps="'2*int((nf+2)/2) * (W/nf + 0.29)'" nrd="'0.29 / W'" nrs="'0.29 / W'" sa=0 sb=0 sd=0 mult=1 spiceprefix=X W=0.42 L=2 model=nfet_01v8 as="'int((nf+2)/2) * W/nf * 0.29'"}
C {devices/lab_pin.sym} 20 30 1 0 {name=l1 lab=va}
C {devices/lab_pin.sym} -20 0 0 0 {name=l2 lab=vg}
C {devices/lab_pin.sym} 20 -30 3 0 {name=l3 lab=VDD}
C {devices/lab_pin.sym} 20 0 0 1 {name=l4 lab=VDD}
C {devices/lab_pin.sym} 420 30 1 0 {name=l5 lab=vb}
C {devices/lab_pin.sym} 380 0 0 0 {name=l6 lab=vg}
C {devices/lab_pin.sym} 420 -30 3 0 {name=l7 lab=VDD}
C {devices/lab_pin.sym} 420 0 0 1 {name=l8 lab=VDD}
C {devices/lab_pin.sym} 820 30 1 0 {name=l9 lab=VREF}
C {devices/lab_pin.sym} 780 0 0 0 {name=l10 lab=vg}
C {devices/lab_pin.sym} 820 -30 3 0 {name=l11 lab=VDD}
C {devices/lab_pin.sym} 820 0 0 1 {name=l12 lab=VDD}
C {devices/lab_pin.sym} 1220 30 1 0 {name=l13 lab=VREF}
C {devices/lab_pin.sym} 1180 0 0 0 {name=l14 lab=vg}
C {devices/lab_pin.sym} 1220 -30 3 0 {name=l15 lab=VDD}
C {devices/lab_pin.sym} 1220 0 0 1 {name=l16 lab=VDD}
C {devices/lab_pin.sym} 1600 30 1 0 {name=l17 lab=ea}
C {devices/lab_pin.sym} 1600 -30 3 0 {name=l18 lab=va}
C {devices/lab_pin.sym} 1580 0 0 0 {name=l19 lab=VSS}
C {devices/lab_pin.sym} 2020 30 1 0 {name=l20 lab=VSS}
C {devices/lab_pin.sym} 1980 0 0 0 {name=l21 lab=VSS}
C {devices/lab_pin.sym} 2020 -30 3 0 {name=l22 lab=ea}
C {devices/lab_pin.sym} 0 350 1 0 {name=l23 lab=nb}
C {devices/lab_pin.sym} 0 290 3 0 {name=l24 lab=vb}
C {devices/lab_pin.sym} -20 320 0 0 {name=l25 lab=VSS}
C {devices/lab_pin.sym} 400 350 1 0 {name=l26 lab=eb}
C {devices/lab_pin.sym} 400 290 3 0 {name=l27 lab=nb}
C {devices/lab_pin.sym} 380 320 0 0 {name=l28 lab=VSS}
C {devices/lab_pin.sym} 820 350 1 0 {name=l29 lab=VSS}
C {devices/lab_pin.sym} 780 320 0 0 {name=l30 lab=VSS}
C {devices/lab_pin.sym} 820 290 3 0 {name=l31 lab=eb}
C {devices/lab_pin.sym} 1200 350 1 0 {name=l32 lab=e3}
C {devices/lab_pin.sym} 1200 290 3 0 {name=l33 lab=VREF}
C {devices/lab_pin.sym} 1180 320 0 0 {name=l34 lab=VSS}
C {devices/lab_pin.sym} 1620 350 1 0 {name=l35 lab=VSS}
C {devices/lab_pin.sym} 1580 320 0 0 {name=l36 lab=VSS}
C {devices/lab_pin.sym} 1620 290 3 0 {name=l37 lab=e3}
C {devices/lab_pin.sym} 2000 350 1 0 {name=l38 lab=ibn}
C {devices/lab_pin.sym} 2000 290 3 0 {name=l39 lab=VREF}
C {devices/lab_pin.sym} 1980 320 0 0 {name=l40 lab=VSS}
C {devices/lab_pin.sym} 20 610 3 0 {name=l41 lab=ibn}
C {devices/lab_pin.sym} -20 640 0 0 {name=l42 lab=ibn}
C {devices/lab_pin.sym} 20 670 1 0 {name=l43 lab=VSS}
C {devices/lab_pin.sym} 20 640 0 1 {name=l44 lab=VSS}
C {devices/lab_pin.sym} 420 610 3 0 {name=l45 lab=ad1}
C {devices/lab_pin.sym} 380 640 0 0 {name=l46 lab=vb}
C {devices/lab_pin.sym} 420 670 1 0 {name=l47 lab=atail}
C {devices/lab_pin.sym} 420 640 0 1 {name=l48 lab=VSS}
C {devices/lab_pin.sym} 820 610 3 0 {name=l49 lab=vg}
C {devices/lab_pin.sym} 780 640 0 0 {name=l50 lab=va}
C {devices/lab_pin.sym} 820 670 1 0 {name=l51 lab=atail}
C {devices/lab_pin.sym} 820 640 0 1 {name=l52 lab=VSS}
C {devices/lab_pin.sym} 1220 670 1 0 {name=l53 lab=ad1}
C {devices/lab_pin.sym} 1180 640 0 0 {name=l54 lab=ad1}
C {devices/lab_pin.sym} 1220 610 3 0 {name=l55 lab=VDD}
C {devices/lab_pin.sym} 1220 640 0 1 {name=l56 lab=VDD}
C {devices/lab_pin.sym} 1620 670 1 0 {name=l57 lab=vg}
C {devices/lab_pin.sym} 1580 640 0 0 {name=l58 lab=ad1}
C {devices/lab_pin.sym} 1620 610 3 0 {name=l59 lab=VDD}
C {devices/lab_pin.sym} 1620 640 0 1 {name=l60 lab=VDD}
C {devices/lab_pin.sym} 2020 610 3 0 {name=l61 lab=atail}
C {devices/lab_pin.sym} 1980 640 0 0 {name=l62 lab=ibn}
C {devices/lab_pin.sym} 2020 670 1 0 {name=l63 lab=VSS}
C {devices/lab_pin.sym} 2020 640 0 1 {name=l64 lab=VSS}
C {devices/lab_pin.sym} 0 930 3 0 {name=l65 lab=VDD}
C {devices/lab_pin.sym} 0 990 1 0 {name=l66 lab=vg}
C {devices/lab_pin.sym} 420 930 3 0 {name=l67 lab=VREF}
C {devices/lab_pin.sym} 380 960 0 0 {name=l68 lab=VSS}
C {devices/lab_pin.sym} 420 990 1 0 {name=l69 lab=VSS}
C {devices/lab_pin.sym} 420 960 0 1 {name=l70 lab=VSS}
C {devices/lab_pin.sym} 820 930 3 0 {name=l71 lab=e3}
C {devices/lab_pin.sym} 780 960 0 0 {name=l72 lab=VSS}
C {devices/lab_pin.sym} 820 990 1 0 {name=l73 lab=VSS}
C {devices/lab_pin.sym} 820 960 0 1 {name=l74 lab=VSS}
C {devices/lab_pin.sym} 1220 930 3 0 {name=l75 lab=va}
C {devices/lab_pin.sym} 1180 960 0 0 {name=l76 lab=VSS}
C {devices/lab_pin.sym} 1220 990 1 0 {name=l77 lab=VSS}
C {devices/lab_pin.sym} 1220 960 0 1 {name=l78 lab=VSS}
C {devices/lab_pin.sym} 1620 930 3 0 {name=l79 lab=vb}
C {devices/lab_pin.sym} 1580 960 0 0 {name=l80 lab=VSS}
C {devices/lab_pin.sym} 1620 990 1 0 {name=l81 lab=VSS}
C {devices/lab_pin.sym} 1620 960 0 1 {name=l82 lab=VSS}
C {devices/lab_pin.sym} 2020 930 3 0 {name=l83 lab=eb}
C {devices/lab_pin.sym} 1980 960 0 0 {name=l84 lab=VSS}
C {devices/lab_pin.sym} 2020 990 1 0 {name=l85 lab=VSS}
C {devices/lab_pin.sym} 2020 960 0 1 {name=l86 lab=VSS}
C {devices/lab_pin.sym} 20 1250 3 0 {name=l87 lab=ea}
C {devices/lab_pin.sym} -20 1280 0 0 {name=l88 lab=VSS}
C {devices/lab_pin.sym} 20 1310 1 0 {name=l89 lab=VSS}
C {devices/lab_pin.sym} 20 1280 0 1 {name=l90 lab=VSS}
C {devices/lab_pin.sym} 420 1250 3 0 {name=l91 lab=nb}
C {devices/lab_pin.sym} 380 1280 0 0 {name=l92 lab=VSS}
C {devices/lab_pin.sym} 420 1310 1 0 {name=l93 lab=VSS}
C {devices/lab_pin.sym} 420 1280 0 1 {name=l94 lab=VSS}
C {devices/lab_pin.sym} 820 1310 1 0 {name=l95 lab=nb}
C {devices/lab_pin.sym} 780 1280 0 0 {name=l96 lab=VDD}
C {devices/lab_pin.sym} 820 1250 3 0 {name=l97 lab=VDD}
C {devices/lab_pin.sym} 820 1280 0 1 {name=l98 lab=VDD}
C {devices/lab_pin.sym} 1220 1310 1 0 {name=l99 lab=su}
C {devices/lab_pin.sym} 1180 1280 0 0 {name=l100 lab=VSS}
C {devices/lab_pin.sym} 1220 1250 3 0 {name=l101 lab=VDD}
C {devices/lab_pin.sym} 1220 1280 0 1 {name=l102 lab=VDD}
C {devices/lab_pin.sym} 1620 1250 3 0 {name=l103 lab=su}
C {devices/lab_pin.sym} 1580 1280 0 0 {name=l104 lab=VREF}
C {devices/lab_pin.sym} 1620 1310 1 0 {name=l105 lab=VSS}
C {devices/lab_pin.sym} 1620 1280 0 1 {name=l106 lab=VSS}
C {devices/lab_pin.sym} 2020 1250 3 0 {name=l107 lab=vg}
C {devices/lab_pin.sym} 1980 1280 0 0 {name=l108 lab=su}
C {devices/lab_pin.sym} 2020 1310 1 0 {name=l109 lab=VSS}
C {devices/lab_pin.sym} 2020 1280 0 1 {name=l110 lab=VSS}
