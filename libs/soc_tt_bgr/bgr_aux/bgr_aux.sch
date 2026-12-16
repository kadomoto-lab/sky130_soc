v {xschem version=3.4.5 file_version=1.2
}
G {}
C {devices/ipin.sym} -400 0 0 0 {name=p1 lab=VREF}
C {devices/opin.sym} -160 40 0 0 {name=p2 lab=VF}
C {devices/ipin.sym} -400 80 0 0 {name=p3 lab=IIN}
C {devices/opin.sym} -160 120 0 0 {name=p4 lab=IOUT}
C {devices/ipin.sym} -400 160 0 0 {name=p5 lab=EN}
C {devices/iopin.sym} -160 200 0 0 {name=p6 lab=VSS}
C {sky130_fd_pr/res_xhigh_po_0p35.sym} 0 0 0 0 {name=XR1 L=35 model=res_xhigh_po_0p35 mult=1 spiceprefix=X}
C {sky130_fd_pr/nfet_01v8.sym} 400 0 0 0 {name=XMC W=6.4 L=4 nf=1 mult=10 model=nfet_01v8 spiceprefix=X ad="'int((nf+1)/2) * W/nf * 0.29'" pd="'2*int((nf+1)/2) * (W/nf + 0.29)'" ps="'2*int((nf+2)/2) * (W/nf + 0.29)'" nrd="'0.29 / W'" nrs="'0.29 / W'" sa=0 sb=0 sd=0 as="'int((nf+2)/2) * W/nf * 0.29'"}
C {sky130_fd_pr/nfet_01v8.sym} 0 320 0 0 {name=XMS W=2 L=0.15 nf=1 mult=1 model=nfet_01v8 spiceprefix=X ad="'int((nf+1)/2) * W/nf * 0.29'" pd="'2*int((nf+1)/2) * (W/nf + 0.29)'" ps="'2*int((nf+2)/2) * (W/nf + 0.29)'" nrd="'0.29 / W'" nrs="'0.29 / W'" sa=0 sb=0 sd=0 as="'int((nf+2)/2) * W/nf * 0.29'"}
C {devices/lab_pin.sym} 0 30 1 0 {name=l1 lab=VF}
C {devices/lab_pin.sym} 0 -30 3 0 {name=l2 lab=VREF}
C {devices/lab_pin.sym} -20 0 0 0 {name=l3 lab=VSS}
C {devices/lab_pin.sym} 420 -30 3 0 {name=l4 lab=VSS}
C {devices/lab_pin.sym} 380 0 0 0 {name=l5 lab=VF}
C {devices/lab_pin.sym} 420 30 1 0 {name=l6 lab=VSS}
C {devices/lab_pin.sym} 420 0 0 1 {name=l7 lab=VSS}
C {devices/lab_pin.sym} 20 290 3 0 {name=l8 lab=IIN}
C {devices/lab_pin.sym} -20 320 0 0 {name=l9 lab=EN}
C {devices/lab_pin.sym} 20 350 1 0 {name=l10 lab=IOUT}
C {devices/lab_pin.sym} 20 320 0 1 {name=l11 lab=VSS}
