v {xschem version=3.4.5 file_version=1.2
}
G {}
T {tb_sar_decap_esr: sar_decap channel resistance (ESR of the MOS part) (written by libs/soc_tt_sar/cells.py)} -400 -200 0 0 0.5 0.5 {}
C {sky130_fd_pr/nfet_01v8.sym} 0 0 0 0 {name=XM18 nf=1 ad="'int((nf+1)/2) * W/nf * 0.29'" pd="'2*int((nf+1)/2) * (W/nf + 0.29)'" ps="'2*int((nf+2)/2) * (W/nf + 0.29)'" nrd="'0.29 / W'" nrs="'0.29 / W'" sa=0 sb=0 sd=0 mult=44 spiceprefix=X W=6.4 L=4 model=nfet_01v8 as="'int((nf+2)/2) * W/nf * 0.29'"}
C {devices/vsource.sym} 250 0 0 0 {name=Vg18 value=1.8 savecurrent=false}
C {devices/vsource.sym} 450 0 0 0 {name=Vi18 value=0 savecurrent=false}
C {sky130_fd_pr/nfet_01v8.sym} 700 0 0 0 {name=XM09 nf=1 ad="'int((nf+1)/2) * W/nf * 0.29'" pd="'2*int((nf+1)/2) * (W/nf + 0.29)'" ps="'2*int((nf+2)/2) * (W/nf + 0.29)'" nrd="'0.29 / W'" nrs="'0.29 / W'" sa=0 sb=0 sd=0 mult=44 spiceprefix=X W=6.4 L=4 model=nfet_01v8 as="'int((nf+2)/2) * W/nf * 0.29'"}
C {devices/vsource.sym} 950 0 0 0 {name=Vg09 value=0.9 savecurrent=false}
C {devices/vsource.sym} 1150 0 0 0 {name=Vi09 value=0 savecurrent=false}
C {devices/vsource.sym} 1500 0 0 0 {name=Vd value=0.01 savecurrent=false}
C {devices/code_shown.sym} 0 800 0 0 {name=s1
only_toplevel=false
value="* the channel of sar_decap's nfet (same W / L / nf as the cell) at Vgs = 1.8 V and 0.9 V, Vds = 10 mV:
* R_channel = Vds / Id; a gate capacitor fed from source and drain has ESR = R_channel / 12
.dc Vd 0.005 0.015 0.005
.meas dc id18 FIND i(Vi18) AT=0.01
.meas dc id09 FIND i(Vi09) AT=0.01
.meas dc esr18 param='0.01/abs(id18)/12'
.meas dc esr09 param='0.01/abs(id09)/12'"}
C {devices/lab_pin.sym} 20 -30 3 0 {name=l1 lab=d18}
C {devices/lab_pin.sym} -20 0 0 0 {name=l2 lab=g18}
C {devices/lab_pin.sym} 20 30 1 0 {name=l3 lab=0}
C {devices/lab_pin.sym} 20 0 0 1 {name=l4 lab=0}
C {devices/lab_pin.sym} 250 -30 3 0 {name=l5 lab=g18}
C {devices/lab_pin.sym} 250 30 1 0 {name=l6 lab=0}
C {devices/lab_pin.sym} 450 -30 3 0 {name=l7 lab=d}
C {devices/lab_pin.sym} 450 30 1 0 {name=l8 lab=d18}
C {devices/lab_pin.sym} 720 -30 3 0 {name=l9 lab=d09}
C {devices/lab_pin.sym} 680 0 0 0 {name=l10 lab=g09}
C {devices/lab_pin.sym} 720 30 1 0 {name=l11 lab=0}
C {devices/lab_pin.sym} 720 0 0 1 {name=l12 lab=0}
C {devices/lab_pin.sym} 950 -30 3 0 {name=l13 lab=g09}
C {devices/lab_pin.sym} 950 30 1 0 {name=l14 lab=0}
C {devices/lab_pin.sym} 1150 -30 3 0 {name=l15 lab=d}
C {devices/lab_pin.sym} 1150 30 1 0 {name=l16 lab=d09}
C {devices/lab_pin.sym} 1500 -30 3 0 {name=l17 lab=d}
C {devices/lab_pin.sym} 1500 30 1 0 {name=l18 lab=0}
