v {xschem version=3.4.5 file_version=1.2
}
G {}
T {sar_decap: MOS + MIM decoupling capacitor for the tt_sar8 references (written by libs/soc_tt_sar/cells.py, regenerate, do not edit)} -400 -200 0 0 0.5 0.5 {}
C {devices/iopin.sym} 2400 0 0 0 {name=p1 lab=C}
C {devices/iopin.sym} 2400 40 0 0 {name=p2 lab=VSS}
C {sky130_fd_pr/nfet_01v8.sym} 0 0 0 0 {name=XMC nf=1 ad="'int((nf+1)/2) * W/nf * 0.29'" pd="'2*int((nf+1)/2) * (W/nf + 0.29)'" ps="'2*int((nf+2)/2) * (W/nf + 0.29)'" nrd="'0.29 / W'" nrs="'0.29 / W'" sa=0 sb=0 sd=0 mult=44 spiceprefix=X W=6.4 L=4 model=nfet_01v8 as="'int((nf+2)/2) * W/nf * 0.29'"}
C {sky130_fd_pr/cap_mim_m3_1.sym} 400 0 0 0 {name=XCM W=15 L=24.5 MF=4 model=cap_mim_m3_1 spiceprefix=X}
C {devices/lab_pin.sym} 20 -30 3 0 {name=l1 lab=VSS}
C {devices/lab_pin.sym} -20 0 0 0 {name=l2 lab=C}
C {devices/lab_pin.sym} 20 30 1 0 {name=l3 lab=VSS}
C {devices/lab_pin.sym} 20 0 0 1 {name=l4 lab=VSS}
C {devices/lab_pin.sym} 400 -30 3 0 {name=l5 lab=C}
C {devices/lab_pin.sym} 400 30 1 0 {name=l6 lab=VSS}
