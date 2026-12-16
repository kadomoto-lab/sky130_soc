v {xschem version=3.4.5 file_version=1.2
}
G {}
T {tt_sar8_glue: TT-facing glue of tt_sar8 (sky130_fd_sc_hd; written by libs/soc_tt_sar/cells.py, regenerate, do not edit). Built by flows/tt_sar8_glue.yaml (source: schematic).} -400 -200 0 0 0.5 0.5 {}
C {devices/ipin.sym} -400 0 0 0 {name=p1 lab=clk}
C {devices/ipin.sym} -400 40 0 0 {name=p2 lab=rst_n}
C {devices/ipin.sym} -400 80 0 0 {name=p3 lab=ena}
C {devices/ipin.sym} -400 120 0 0 {name=p4 lab=ui_in0}
C {devices/ipin.sym} -400 160 0 0 {name=p5 lab=dout0}
C {devices/ipin.sym} -400 200 0 0 {name=p6 lab=dout1}
C {devices/ipin.sym} -400 240 0 0 {name=p7 lab=dout2}
C {devices/ipin.sym} -400 280 0 0 {name=p8 lab=dout3}
C {devices/ipin.sym} -400 320 0 0 {name=p9 lab=dout4}
C {devices/ipin.sym} -400 360 0 0 {name=p10 lab=dout5}
C {devices/ipin.sym} -400 400 0 0 {name=p11 lab=dout6}
C {devices/ipin.sym} -400 440 0 0 {name=p12 lab=dout7}
C {devices/ipin.sym} -400 480 0 0 {name=p13 lab=done}
C {devices/ipin.sym} -400 520 0 0 {name=p14 lab=busy}
C {devices/ipin.sym} -400 560 0 0 {name=p15 lab=sample}
C {devices/ipin.sym} -400 600 0 0 {name=p16 lab=cmp}
C {devices/opin.sym} 2400 640 0 0 {name=p17 lab=cmp_clk}
C {devices/opin.sym} 2400 680 0 0 {name=p18 lab=ctrl_clk}
C {devices/opin.sym} 2400 720 0 0 {name=p19 lab=ctrl_rst_n}
C {devices/opin.sym} 2400 760 0 0 {name=p20 lab=ctrl_start}
C {devices/opin.sym} 2400 800 0 0 {name=p21 lab=uo_out0}
C {devices/opin.sym} 2400 840 0 0 {name=p22 lab=uo_out1}
C {devices/opin.sym} 2400 880 0 0 {name=p23 lab=uo_out2}
C {devices/opin.sym} 2400 920 0 0 {name=p24 lab=uo_out3}
C {devices/opin.sym} 2400 960 0 0 {name=p25 lab=uo_out4}
C {devices/opin.sym} 2400 1000 0 0 {name=p26 lab=uo_out5}
C {devices/opin.sym} 2400 1040 0 0 {name=p27 lab=uo_out6}
C {devices/opin.sym} 2400 1080 0 0 {name=p28 lab=uo_out7}
C {devices/opin.sym} 2400 1120 0 0 {name=p29 lab=uio_out0}
C {devices/opin.sym} 2400 1160 0 0 {name=p30 lab=uio_out1}
C {devices/opin.sym} 2400 1200 0 0 {name=p31 lab=uio_out2}
C {devices/opin.sym} 2400 1240 0 0 {name=p32 lab=uio_out3}
C {devices/opin.sym} 2400 1280 0 0 {name=p33 lab=uio_out4}
C {devices/opin.sym} 2400 1320 0 0 {name=p34 lab=uio_out5}
C {devices/opin.sym} 2400 1360 0 0 {name=p35 lab=uio_out6}
C {devices/opin.sym} 2400 1400 0 0 {name=p36 lab=uio_out7}
C {devices/opin.sym} 2400 1440 0 0 {name=p37 lab=uio_oe0}
C {devices/opin.sym} 2400 1480 0 0 {name=p38 lab=uio_oe1}
C {devices/opin.sym} 2400 1520 0 0 {name=p39 lab=uio_oe2}
C {devices/opin.sym} 2400 1560 0 0 {name=p40 lab=uio_oe3}
C {devices/opin.sym} 2400 1600 0 0 {name=p41 lab=uio_oe4}
C {devices/opin.sym} 2400 1640 0 0 {name=p42 lab=uio_oe5}
C {devices/opin.sym} 2400 1680 0 0 {name=p43 lab=uio_oe6}
C {devices/opin.sym} 2400 1720 0 0 {name=p44 lab=uio_oe7}
C {devices/iopin.sym} 2400 1760 0 0 {name=p45 lab=VPWR}
C {devices/iopin.sym} 2400 1800 0 0 {name=p46 lab=VGND}
C {sky130_stdcells/clkinv_4.sym} 0 0 0 0 {name=x_cmpclk VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/clkbuf_4.sym} 0 200 0 0 {name=x_ctrlclk VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/buf_2.sym} 0 400 0 0 {name=x_rst VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/and2_2.sym} 0 600 0 0 {name=x_start VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/buf_4.sym} 400 0 0 0 {name=x_uo0 VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/buf_4.sym} 400 200 0 0 {name=x_uo1 VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/buf_4.sym} 400 400 0 0 {name=x_uo2 VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/buf_4.sym} 400 600 0 0 {name=x_uo3 VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/buf_4.sym} 400 800 0 0 {name=x_uo4 VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/buf_4.sym} 400 1000 0 0 {name=x_uo5 VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/buf_4.sym} 400 1200 0 0 {name=x_uo6 VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/buf_4.sym} 400 1400 0 0 {name=x_uo7 VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/buf_4.sym} 800 0 0 0 {name=x_mon0 VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/buf_4.sym} 800 200 0 0 {name=x_mon1 VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/buf_4.sym} 800 400 0 0 {name=x_mon2 VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/buf_4.sym} 800 600 0 0 {name=x_mon3 VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/conb_1.sym} 1200 0 0 0 {name=x_tie_oe0 VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/conb_1.sym} 1200 200 0 0 {name=x_tie_oe1 VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/conb_1.sym} 1200 400 0 0 {name=x_tie_oe2 VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/conb_1.sym} 1200 600 0 0 {name=x_tie_oe3 VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/conb_1.sym} 1600 0 0 0 {name=x_tie_out4 VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/conb_1.sym} 1600 200 0 0 {name=x_tie_out5 VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/conb_1.sym} 1600 400 0 0 {name=x_tie_out6 VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/conb_1.sym} 1600 600 0 0 {name=x_tie_out7 VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {devices/lab_pin.sym} -40 0 0 0 {name=l1 lab=clk}
C {devices/lab_pin.sym} 40 0 0 1 {name=l2 lab=cmp_clk}
C {devices/lab_pin.sym} -40 200 0 0 {name=l3 lab=clk}
C {devices/lab_pin.sym} 40 200 0 1 {name=l4 lab=ctrl_clk}
C {devices/lab_pin.sym} -40 400 0 0 {name=l5 lab=rst_n}
C {devices/lab_pin.sym} 40 400 0 1 {name=l6 lab=ctrl_rst_n}
C {devices/lab_pin.sym} -60 580 0 0 {name=l7 lab=ui_in0}
C {devices/lab_pin.sym} -60 620 0 0 {name=l8 lab=ena}
C {devices/lab_pin.sym} 60 600 0 1 {name=l9 lab=ctrl_start}
C {devices/lab_pin.sym} 360 0 0 0 {name=l10 lab=dout0}
C {devices/lab_pin.sym} 440 0 0 1 {name=l11 lab=uo_out0}
C {devices/lab_pin.sym} 360 200 0 0 {name=l12 lab=dout1}
C {devices/lab_pin.sym} 440 200 0 1 {name=l13 lab=uo_out1}
C {devices/lab_pin.sym} 360 400 0 0 {name=l14 lab=dout2}
C {devices/lab_pin.sym} 440 400 0 1 {name=l15 lab=uo_out2}
C {devices/lab_pin.sym} 360 600 0 0 {name=l16 lab=dout3}
C {devices/lab_pin.sym} 440 600 0 1 {name=l17 lab=uo_out3}
C {devices/lab_pin.sym} 360 800 0 0 {name=l18 lab=dout4}
C {devices/lab_pin.sym} 440 800 0 1 {name=l19 lab=uo_out4}
C {devices/lab_pin.sym} 360 1000 0 0 {name=l20 lab=dout5}
C {devices/lab_pin.sym} 440 1000 0 1 {name=l21 lab=uo_out5}
C {devices/lab_pin.sym} 360 1200 0 0 {name=l22 lab=dout6}
C {devices/lab_pin.sym} 440 1200 0 1 {name=l23 lab=uo_out6}
C {devices/lab_pin.sym} 360 1400 0 0 {name=l24 lab=dout7}
C {devices/lab_pin.sym} 440 1400 0 1 {name=l25 lab=uo_out7}
C {devices/lab_pin.sym} 760 0 0 0 {name=l26 lab=done}
C {devices/lab_pin.sym} 840 0 0 1 {name=l27 lab=uio_out0}
C {devices/lab_pin.sym} 760 200 0 0 {name=l28 lab=busy}
C {devices/lab_pin.sym} 840 200 0 1 {name=l29 lab=uio_out1}
C {devices/lab_pin.sym} 760 400 0 0 {name=l30 lab=sample}
C {devices/lab_pin.sym} 840 400 0 1 {name=l31 lab=uio_out2}
C {devices/lab_pin.sym} 760 600 0 0 {name=l32 lab=cmp}
C {devices/lab_pin.sym} 840 600 0 1 {name=l33 lab=uio_out3}
C {devices/lab_pin.sym} 1260 -20 0 1 {name=l34 lab=uio_oe0}
C {devices/lab_pin.sym} 1260 20 0 1 {name=l35 lab=uio_oe4}
C {devices/lab_pin.sym} 1260 180 0 1 {name=l36 lab=uio_oe1}
C {devices/lab_pin.sym} 1260 220 0 1 {name=l37 lab=uio_oe5}
C {devices/lab_pin.sym} 1260 380 0 1 {name=l38 lab=uio_oe2}
C {devices/lab_pin.sym} 1260 420 0 1 {name=l39 lab=uio_oe6}
C {devices/lab_pin.sym} 1260 580 0 1 {name=l40 lab=uio_oe3}
C {devices/lab_pin.sym} 1260 620 0 1 {name=l41 lab=uio_oe7}
C {devices/lab_pin.sym} 1660 -20 0 1 {name=l42 lab=nc_x_tie_out4_HI}
C {devices/lab_pin.sym} 1660 20 0 1 {name=l43 lab=uio_out4}
C {devices/lab_pin.sym} 1660 180 0 1 {name=l44 lab=nc_x_tie_out5_HI}
C {devices/lab_pin.sym} 1660 220 0 1 {name=l45 lab=uio_out5}
C {devices/lab_pin.sym} 1660 380 0 1 {name=l46 lab=nc_x_tie_out6_HI}
C {devices/lab_pin.sym} 1660 420 0 1 {name=l47 lab=uio_out6}
C {devices/lab_pin.sym} 1660 580 0 1 {name=l48 lab=nc_x_tie_out7_HI}
C {devices/lab_pin.sym} 1660 620 0 1 {name=l49 lab=uio_out7}
