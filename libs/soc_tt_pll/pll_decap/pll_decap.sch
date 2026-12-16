v {xschem version=3.4.5 file_version=1.2
}
G {}
C {devices/iopin.sym} -400 0 0 0 {name=p1 lab=VDD}
C {devices/iopin.sym} -400 30 0 0 {name=p2 lab=VSS}
C {sky130_fd_pr/nfet_01v8.sym} 0 0 0 0 {name=MC nf=1 ad="'int((nf+1)/2) * W/nf * 0.29'" pd="'2*int((nf+1)/2) * (W/nf + 0.29)'" ps="'2*int((nf+2)/2) * (W/nf + 0.29)'" nrd="'0.29 / W'" nrs="'0.29 / W'" sa=0 sb=0 sd=0 mult=48 spiceprefix=X W=10 L=4 model=nfet_01v8 as="'int((nf+2)/2) * W/nf * 0.29'"}
C {devices/lab_pin.sym} 20 -30 3 0 {name=l1 lab=VSS}
C {devices/lab_pin.sym} -20 0 0 0 {name=l2 lab=VDD}
C {devices/lab_pin.sym} 20 30 1 0 {name=l3 lab=VSS}
C {devices/lab_pin.sym} 20 0 0 1 {name=l4 lab=VSS}
