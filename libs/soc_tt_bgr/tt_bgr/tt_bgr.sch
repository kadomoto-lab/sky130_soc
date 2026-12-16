v {xschem version=3.4.5 file_version=1.2
}
G {}
C {devices/ipin.sym} -400 0 0 0 {name=p1 lab=clk}
C {devices/ipin.sym} -400 40 0 0 {name=p2 lab=rst_n}
C {devices/ipin.sym} -400 80 0 0 {name=p3 lab=ena}
C {devices/ipin.sym} -400 120 0 0 {name=p4 lab=ui_in[0]}
C {devices/opin.sym} -160 160 0 0 {name=p5 lab=uo_out[0]}
C {devices/opin.sym} -160 200 0 0 {name=p6 lab=uo_out[1]}
C {devices/opin.sym} -160 240 0 0 {name=p7 lab=uo_out[2]}
C {devices/opin.sym} -160 280 0 0 {name=p8 lab=uo_out[3]}
C {devices/opin.sym} -160 320 0 0 {name=p9 lab=uo_out[4]}
C {devices/opin.sym} -160 360 0 0 {name=p10 lab=uo_out[5]}
C {devices/opin.sym} -160 400 0 0 {name=p11 lab=uo_out[6]}
C {devices/opin.sym} -160 440 0 0 {name=p12 lab=uo_out[7]}
C {devices/opin.sym} -160 480 0 0 {name=p13 lab=uio_out[0]}
C {devices/opin.sym} -160 520 0 0 {name=p14 lab=uio_out[1]}
C {devices/opin.sym} -160 560 0 0 {name=p15 lab=uio_out[2]}
C {devices/opin.sym} -160 600 0 0 {name=p16 lab=uio_out[3]}
C {devices/opin.sym} -160 640 0 0 {name=p17 lab=uio_out[4]}
C {devices/opin.sym} -160 680 0 0 {name=p18 lab=uio_out[5]}
C {devices/opin.sym} -160 720 0 0 {name=p19 lab=uio_out[6]}
C {devices/opin.sym} -160 760 0 0 {name=p20 lab=uio_out[7]}
C {devices/opin.sym} -160 800 0 0 {name=p21 lab=uio_oe[0]}
C {devices/opin.sym} -160 840 0 0 {name=p22 lab=uio_oe[1]}
C {devices/opin.sym} -160 880 0 0 {name=p23 lab=uio_oe[2]}
C {devices/opin.sym} -160 920 0 0 {name=p24 lab=uio_oe[3]}
C {devices/opin.sym} -160 960 0 0 {name=p25 lab=uio_oe[4]}
C {devices/opin.sym} -160 1000 0 0 {name=p26 lab=uio_oe[5]}
C {devices/opin.sym} -160 1040 0 0 {name=p27 lab=uio_oe[6]}
C {devices/opin.sym} -160 1080 0 0 {name=p28 lab=uio_oe[7]}
C {devices/iopin.sym} -160 1120 0 0 {name=p29 lab=ua[0]}
C {devices/iopin.sym} -160 1160 0 0 {name=p30 lab=VDPWR}
C {devices/iopin.sym} -160 1200 0 0 {name=p31 lab=VGND}
C {soc_tt_bgr/bgr_core/bgr_core.sym} 0 0 0 0 {name=x_bgr}
C {soc_tt_bgr/bgr_aux/bgr_aux.sym} 400 0 0 0 {name=x_aux}
C {soc_tt_bgr/bgr_vbuf/bgr_vbuf.sym} 800 0 0 0 {name=x_buf}
C {sky130_ana_ip/ana_ibias_bmr/ana_ibias_bmr.sym} 0 320 0 0 {name=x_bias}
C {soc_tt_bgr/tt_bgr_glue/tt_bgr_glue.sym} 400 320 0 0 {name=x_glue}
C {devices/lab_pin.sym} 0 -60 3 0 {name=l1 lab=VDPWR}
C {devices/lab_pin.sym} 0 60 1 0 {name=l2 lab=VGND}
C {devices/lab_pin.sym} 60 0 0 1 {name=l3 lab=vref}
C {devices/lab_pin.sym} 400 -60 3 0 {name=l4 lab=vref}
C {devices/lab_pin.sym} 460 -10 0 1 {name=l5 lab=vf}
C {devices/lab_pin.sym} 340 -10 0 0 {name=l6 lab=ib_src}
C {devices/lab_pin.sym} 460 10 0 1 {name=l7 lab=ib_buf}
C {devices/lab_pin.sym} 340 10 0 0 {name=l8 lab=bias_en}
C {devices/lab_pin.sym} 400 60 1 0 {name=l9 lab=VGND}
C {devices/lab_pin.sym} 800 -60 3 0 {name=l10 lab=VDPWR}
C {devices/lab_pin.sym} 730 -10 0 0 {name=l11 lab=vf}
C {devices/lab_pin.sym} 730 10 0 0 {name=l12 lab=ib_buf}
C {devices/lab_pin.sym} 870 0 0 1 {name=l13 lab=ua[0]}
C {devices/lab_pin.sym} 800 60 1 0 {name=l14 lab=VGND}
C {devices/lab_pin.sym} 0 230 3 0 {name=l15 lab=VDPWR}
C {devices/lab_pin.sym} 0 410 1 0 {name=l16 lab=VGND}
C {devices/lab_pin.sym} 80 270 0 1 {name=l17 lab=nc_x_bias_VBN}
C {devices/lab_pin.sym} 80 290 0 1 {name=l18 lab=nc_x_bias_VBP}
C {devices/lab_pin.sym} 80 310 0 1 {name=l19 lab=nc_x_bias_IOUT_N0}
C {devices/lab_pin.sym} 80 330 0 1 {name=l20 lab=nc_x_bias_IOUT_N1}
C {devices/lab_pin.sym} 80 350 0 1 {name=l21 lab=ib_src}
C {devices/lab_pin.sym} 80 370 0 1 {name=l22 lab=nc_x_bias_IOUT_P1}
C {devices/lab_pin.sym} 320 240 0 0 {name=l23 lab=uo_out[7]}
C {devices/lab_pin.sym} 340 240 3 0 {name=l24 lab=uo_out[6]}
C {devices/lab_pin.sym} 360 240 3 0 {name=l25 lab=uo_out[5]}
C {devices/lab_pin.sym} 380 240 3 0 {name=l26 lab=uo_out[4]}
C {devices/lab_pin.sym} 400 240 3 0 {name=l27 lab=uo_out[3]}
C {devices/lab_pin.sym} 420 240 3 0 {name=l28 lab=uo_out[2]}
C {devices/lab_pin.sym} 440 240 3 0 {name=l29 lab=uo_out[1]}
C {devices/lab_pin.sym} 460 240 3 0 {name=l30 lab=uo_out[0]}
C {devices/lab_pin.sym} 520 310 0 1 {name=l31 lab=ena}
C {devices/lab_pin.sym} 520 330 0 1 {name=l32 lab=ui_in[0]}
C {devices/lab_pin.sym} 280 320 0 0 {name=l33 lab=bias_en}
C {devices/lab_pin.sym} 480 240 0 1 {name=l34 lab=VDPWR}
C {devices/lab_pin.sym} 400 400 1 0 {name=l35 lab=VGND}
C {sky130_stdcells/conb_1.sym} 960 -30 0 0 {name=x_tie_uio_oe7 VGND=VGND VNB=VGND VPB=VDPWR VPWR=VDPWR prefix=sky130_fd_sc_hd__ undine_placed=auto}
C {sky130_stdcells/conb_1.sym} 1100 -30 0 0 {name=x_tie_uio_oe6 VGND=VGND VNB=VGND VPB=VDPWR VPWR=VDPWR prefix=sky130_fd_sc_hd__ undine_placed=auto}
C {sky130_stdcells/conb_1.sym} 1240 -30 0 0 {name=x_tie_uio_oe5 VGND=VGND VNB=VGND VPB=VDPWR VPWR=VDPWR prefix=sky130_fd_sc_hd__ undine_placed=auto}
C {sky130_stdcells/conb_1.sym} 1380 -30 0 0 {name=x_tie_uio_oe4 VGND=VGND VNB=VGND VPB=VDPWR VPWR=VDPWR prefix=sky130_fd_sc_hd__ undine_placed=auto}
C {sky130_stdcells/conb_1.sym} 1520 -30 0 0 {name=x_tie_uio_oe3 VGND=VGND VNB=VGND VPB=VDPWR VPWR=VDPWR prefix=sky130_fd_sc_hd__ undine_placed=auto}
C {sky130_stdcells/conb_1.sym} 1660 -30 0 0 {name=x_tie_uio_oe2 VGND=VGND VNB=VGND VPB=VDPWR VPWR=VDPWR prefix=sky130_fd_sc_hd__ undine_placed=auto}
C {sky130_stdcells/conb_1.sym} 1800 -30 0 0 {name=x_tie_uio_oe1 VGND=VGND VNB=VGND VPB=VDPWR VPWR=VDPWR prefix=sky130_fd_sc_hd__ undine_placed=auto}
C {sky130_stdcells/conb_1.sym} 1940 -30 0 0 {name=x_tie_uio_oe0 VGND=VGND VNB=VGND VPB=VDPWR VPWR=VDPWR prefix=sky130_fd_sc_hd__ undine_placed=auto}
C {sky130_stdcells/conb_1.sym} 2080 -30 0 0 {name=x_tie_uio_out7 VGND=VGND VNB=VGND VPB=VDPWR VPWR=VDPWR prefix=sky130_fd_sc_hd__ undine_placed=auto}
C {sky130_stdcells/conb_1.sym} 2220 -30 0 0 {name=x_tie_uio_out6 VGND=VGND VNB=VGND VPB=VDPWR VPWR=VDPWR prefix=sky130_fd_sc_hd__ undine_placed=auto}
C {sky130_stdcells/conb_1.sym} 2360 -30 0 0 {name=x_tie_uio_out5 VGND=VGND VNB=VGND VPB=VDPWR VPWR=VDPWR prefix=sky130_fd_sc_hd__ undine_placed=auto}
C {sky130_stdcells/conb_1.sym} 2500 -30 0 0 {name=x_tie_uio_out4 VGND=VGND VNB=VGND VPB=VDPWR VPWR=VDPWR prefix=sky130_fd_sc_hd__ undine_placed=auto}
C {sky130_stdcells/conb_1.sym} 2640 -30 0 0 {name=x_tie_uio_out3 VGND=VGND VNB=VGND VPB=VDPWR VPWR=VDPWR prefix=sky130_fd_sc_hd__ undine_placed=auto}
C {sky130_stdcells/conb_1.sym} 2780 -30 0 0 {name=x_tie_uio_out2 VGND=VGND VNB=VGND VPB=VDPWR VPWR=VDPWR prefix=sky130_fd_sc_hd__ undine_placed=auto}
C {sky130_stdcells/conb_1.sym} 2920 -30 0 0 {name=x_tie_uio_out1 VGND=VGND VNB=VGND VPB=VDPWR VPWR=VDPWR prefix=sky130_fd_sc_hd__ undine_placed=auto}
C {sky130_stdcells/conb_1.sym} 3060 -30 0 0 {name=x_tie_uio_out0 VGND=VGND VNB=VGND VPB=VDPWR VPWR=VDPWR prefix=sky130_fd_sc_hd__ undine_placed=auto}
C {devices/lab_pin.sym} 1020 -10 0 1 {name=p32 sig_type=std_logic lab=uio_oe[7]}
C {devices/lab_pin.sym} 1160 -10 0 1 {name=p33 sig_type=std_logic lab=uio_oe[6]}
C {devices/lab_pin.sym} 1300 -10 0 1 {name=p34 sig_type=std_logic lab=uio_oe[5]}
C {devices/lab_pin.sym} 1440 -10 0 1 {name=p35 sig_type=std_logic lab=uio_oe[4]}
C {devices/lab_pin.sym} 1580 -10 0 1 {name=p36 sig_type=std_logic lab=uio_oe[3]}
C {devices/lab_pin.sym} 1720 -10 0 1 {name=p37 sig_type=std_logic lab=uio_oe[2]}
C {devices/lab_pin.sym} 1860 -10 0 1 {name=p38 sig_type=std_logic lab=uio_oe[1]}
C {devices/lab_pin.sym} 2000 -10 0 1 {name=p39 sig_type=std_logic lab=uio_oe[0]}
C {devices/lab_pin.sym} 2140 -10 0 1 {name=p40 sig_type=std_logic lab=uio_out[7]}
C {devices/lab_pin.sym} 2280 -10 0 1 {name=p41 sig_type=std_logic lab=uio_out[6]}
C {devices/lab_pin.sym} 2420 -10 0 1 {name=p42 sig_type=std_logic lab=uio_out[5]}
C {devices/lab_pin.sym} 2560 -10 0 1 {name=p43 sig_type=std_logic lab=uio_out[4]}
C {devices/lab_pin.sym} 2700 -10 0 1 {name=p44 sig_type=std_logic lab=uio_out[3]}
C {devices/lab_pin.sym} 2840 -10 0 1 {name=p45 sig_type=std_logic lab=uio_out[2]}
C {devices/lab_pin.sym} 2980 -10 0 1 {name=p46 sig_type=std_logic lab=uio_out[1]}
C {devices/lab_pin.sym} 3120 -10 0 1 {name=p47 sig_type=std_logic lab=uio_out[0]}
