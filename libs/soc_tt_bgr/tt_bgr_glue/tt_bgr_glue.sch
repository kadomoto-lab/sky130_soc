v {xschem version=3.4.5 file_version=1.2
}
G {}
T {tt_bgr_glue: gate-level schematic of its hardened layout (LibreLane final netlist, 18 cells drawn incl. antenna diodes; 23 fill / decap / tap cells not drawn). Written by kit.gatesch: regenerate, do not edit.} -283 -200 0 0 0.6 0.6 {}
T {tie (6)} 0 -60 0 0 0.5 0.5 {}
T {buffers and clock tree (8)} 0 380 0 0 0.5 0.5 {}
T {logic (4)} 0 780 0 0 0.5 0.5 {}
C {devices/opin.sym} 1520 0 0 0 {name=p1 lab=uo_out[7]}
C {devices/opin.sym} 1520 40 0 0 {name=p2 lab=uo_out[6]}
C {devices/opin.sym} 1520 80 0 0 {name=p3 lab=uo_out[5]}
C {devices/opin.sym} 1520 120 0 0 {name=p4 lab=uo_out[4]}
C {devices/opin.sym} 1520 160 0 0 {name=p5 lab=uo_out[3]}
C {devices/opin.sym} 1520 200 0 0 {name=p6 lab=uo_out[2]}
C {devices/opin.sym} 1520 240 0 0 {name=p7 lab=uo_out[1]}
C {devices/opin.sym} 1520 280 0 0 {name=p8 lab=uo_out[0]}
C {devices/ipin.sym} -283 0 0 0 {name=p9 lab=ena}
C {devices/ipin.sym} -283 40 0 0 {name=p10 lab=buf_off}
C {devices/opin.sym} 1520 320 0 0 {name=p11 lab=bias_en}
C {devices/iopin.sym} 1520 360 0 0 {name=p12 lab=VPWR}
C {devices/iopin.sym} 1520 400 0 0 {name=p13 lab=VGND}
C {sky130_stdcells/conb_1.sym} 103 30 0 0 {name=xtt_bgr_glue VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/conb_1.sym} 443 30 0 0 {name=xtt_bgr_glue_6 VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/conb_1.sym} 783 30 0 0 {name=xtt_bgr_glue_7 VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/conb_1.sym} 1123 30 0 0 {name=xtt_bgr_glue_8 VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/conb_1.sym} 103 170 0 0 {name=xtt_bgr_glue_9 VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/conb_1.sym} 443 170 0 0 {name=xtt_bgr_glue_10 VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/buf_2.sym} 133 460 0 0 {name=xbbuf VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/buf_4.sym} 473 460 0 0 {name=xobuf_uo_out_0 VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/buf_4.sym} 813 460 0 0 {name=xobuf_uo_out_1 VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/clkdlybuf4s25_1.sym} 1153 460 0 0 {name=xinput1 VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/clkdlybuf4s25_1.sym} 133 580 0 0 {name=xinput2 VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/clkdlybuf4s25_1.sym} 473 580 0 0 {name=xoutput3 VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/clkdlybuf4s25_1.sym} 813 580 0 0 {name=xoutput4 VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/clkdlybuf4s25_1.sym} 1153 580 0 0 {name=xoutput5 VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/and2_2.sym} 153 870 0 0 {name=x_0_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/and2b_2.sym} 493 870 0 0 {name=x_1_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/diode_2.sym} 863 850 0 0 {name=xANTENNA_input1_A VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/diode_2.sym} 1203 850 0 0 {name=xANTENNA_input2_A VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {devices/lab_pin.sym} 163 10 0 1 {name=l1 lab=nc_tt_bgr_glue_HI}
C {devices/lab_pin.sym} 163 50 0 1 {name=l2 lab=uo_out[2]}
C {devices/lab_pin.sym} 503 10 0 1 {name=l3 lab=nc_tt_bgr_glue_6_HI}
C {devices/lab_pin.sym} 503 50 0 1 {name=l4 lab=uo_out[3]}
C {devices/lab_pin.sym} 843 10 0 1 {name=l5 lab=nc_tt_bgr_glue_7_HI}
C {devices/lab_pin.sym} 843 50 0 1 {name=l6 lab=uo_out[4]}
C {devices/lab_pin.sym} 1183 10 0 1 {name=l7 lab=nc_tt_bgr_glue_8_HI}
C {devices/lab_pin.sym} 1183 50 0 1 {name=l8 lab=uo_out[5]}
C {devices/lab_pin.sym} 163 150 0 1 {name=l9 lab=nc_tt_bgr_glue_9_HI}
C {devices/lab_pin.sym} 163 190 0 1 {name=l10 lab=uo_out[6]}
C {devices/lab_pin.sym} 503 150 0 1 {name=l11 lab=nc_tt_bgr_glue_10_HI}
C {devices/lab_pin.sym} 503 190 0 1 {name=l12 lab=uo_out[7]}
C {devices/lab_pin.sym} 93 460 0 0 {name=l13 lab=on}
C {devices/lab_pin.sym} 173 460 0 1 {name=l14 lab=net3}
C {devices/lab_pin.sym} 433 460 0 0 {name=l15 lab=on}
C {devices/lab_pin.sym} 513 460 0 1 {name=l16 lab=net4}
C {devices/lab_pin.sym} 773 460 0 0 {name=l17 lab=off_g}
C {devices/lab_pin.sym} 853 460 0 1 {name=l18 lab=net5}
C {devices/lab_pin.sym} 1113 460 0 0 {name=l19 lab=buf_off}
C {devices/lab_pin.sym} 1193 460 0 1 {name=l20 lab=net1}
C {devices/lab_pin.sym} 93 580 0 0 {name=l21 lab=ena}
C {devices/lab_pin.sym} 173 580 0 1 {name=l22 lab=net2}
C {devices/lab_pin.sym} 433 580 0 0 {name=l23 lab=net3}
C {devices/lab_pin.sym} 513 580 0 1 {name=l24 lab=bias_en}
C {devices/lab_pin.sym} 773 580 0 0 {name=l25 lab=net4}
C {devices/lab_pin.sym} 853 580 0 1 {name=l26 lab=uo_out[0]}
C {devices/lab_pin.sym} 1113 580 0 0 {name=l27 lab=net5}
C {devices/lab_pin.sym} 1193 580 0 1 {name=l28 lab=uo_out[1]}
C {devices/lab_pin.sym} 93 850 0 0 {name=l29 lab=net2}
C {devices/lab_pin.sym} 93 890 0 0 {name=l30 lab=net1}
C {devices/lab_pin.sym} 213 870 0 1 {name=l31 lab=off_g}
C {devices/lab_pin.sym} 433 850 0 0 {name=l32 lab=net1}
C {devices/lab_pin.sym} 433 890 0 0 {name=l33 lab=net2}
C {devices/lab_pin.sym} 553 870 0 1 {name=l34 lab=on}
C {devices/lab_pin.sym} 773 850 0 0 {name=l35 lab=buf_off}
C {devices/lab_pin.sym} 1113 850 0 0 {name=l36 lab=ena}
