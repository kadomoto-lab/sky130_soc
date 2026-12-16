v {xschem version=3.4.5 file_version=1.2
}
G {}
T {tt_um_kadomoto_pll: integer-N PLL, N = 8 x div (div = ui_in[4:2] clamped to 2..4), VCO 110..250 MHz} -600 -400 0 0 0.4 0.4 {}
C {devices/ipin.sym} -600 0 0 0 {name=p1 lab=clk}
C {devices/ipin.sym} -600 30 0 0 {name=p2 lab=rst_n}
C {devices/ipin.sym} -600 60 0 0 {name=p3 lab=ena}
C {devices/ipin.sym} -600 90 0 0 {name=p4 lab=ui_in[0]}
C {devices/ipin.sym} -600 120 0 0 {name=p5 lab=ui_in[1]}
C {devices/ipin.sym} -600 150 0 0 {name=p6 lab=ui_in[2]}
C {devices/ipin.sym} -600 180 0 0 {name=p7 lab=ui_in[3]}
C {devices/ipin.sym} -600 210 0 0 {name=p8 lab=ui_in[4]}
C {devices/opin.sym} -400 240 0 0 {name=p9 lab=uo_out[0]}
C {devices/opin.sym} -400 270 0 0 {name=p10 lab=uo_out[1]}
C {devices/opin.sym} -400 300 0 0 {name=p11 lab=uo_out[2]}
C {devices/opin.sym} -400 330 0 0 {name=p12 lab=uo_out[3]}
C {devices/opin.sym} -400 360 0 0 {name=p13 lab=uo_out[4]}
C {devices/opin.sym} -400 390 0 0 {name=p14 lab=uo_out[5]}
C {devices/opin.sym} -400 420 0 0 {name=p15 lab=uo_out[6]}
C {devices/opin.sym} -400 450 0 0 {name=p16 lab=uo_out[7]}
C {devices/opin.sym} -400 480 0 0 {name=p17 lab=uio_out[0]}
C {devices/opin.sym} -400 510 0 0 {name=p18 lab=uio_out[1]}
C {devices/opin.sym} -400 540 0 0 {name=p19 lab=uio_out[2]}
C {devices/opin.sym} -400 570 0 0 {name=p20 lab=uio_out[3]}
C {devices/opin.sym} -400 600 0 0 {name=p21 lab=uio_out[4]}
C {devices/opin.sym} -400 630 0 0 {name=p22 lab=uio_out[5]}
C {devices/opin.sym} -400 660 0 0 {name=p23 lab=uio_out[6]}
C {devices/opin.sym} -400 690 0 0 {name=p24 lab=uio_out[7]}
C {devices/opin.sym} -400 720 0 0 {name=p25 lab=uio_oe[0]}
C {devices/opin.sym} -400 750 0 0 {name=p26 lab=uio_oe[1]}
C {devices/opin.sym} -400 780 0 0 {name=p27 lab=uio_oe[2]}
C {devices/opin.sym} -400 810 0 0 {name=p28 lab=uio_oe[3]}
C {devices/opin.sym} -400 840 0 0 {name=p29 lab=uio_oe[4]}
C {devices/opin.sym} -400 870 0 0 {name=p30 lab=uio_oe[5]}
C {devices/opin.sym} -400 900 0 0 {name=p31 lab=uio_oe[6]}
C {devices/opin.sym} -400 930 0 0 {name=p32 lab=uio_oe[7]}
C {devices/iopin.sym} -400 960 0 0 {name=p33 lab=ua[0]}
C {devices/iopin.sym} -400 990 0 0 {name=p34 lab=VDPWR}
C {devices/iopin.sym} -400 1020 0 0 {name=p35 lab=VGND}
C {soc_tt_pll/pll_ana/pll_ana.sym} 0 0 0 0 {name=xana}
C {sky130_stdcells/diode_2.sym} 400 0 0 0 {name=xdia VGND=VGND VNB=VGND VPB=VDPWR VPWR=VDPWR prefix=sky130_fd_sc_hd__}
C {soc_tt_pll/tt_pll_glue/tt_pll_glue.sym} 0 800 0 0 {name=xglue}
C {sky130_dig_ip/dig_clk_div/dig_clk_div.sym} 800 800 0 0 {name=xdiv}
C {sky130_stdcells/conb_1.sym} 1200 800 0 0 {name=xtie0 VGND=VGND VNB=VGND VPB=VDPWR VPWR=VDPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/conb_1.sym} 1400 800 0 0 {name=xtie1 VGND=VGND VNB=VGND VPB=VDPWR VPWR=VDPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/conb_1.sym} 1600 800 0 0 {name=xtie2 VGND=VGND VNB=VGND VPB=VDPWR VPWR=VDPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/conb_1.sym} 1800 800 0 0 {name=xtie3 VGND=VGND VNB=VGND VPB=VDPWR VPWR=VDPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/conb_1.sym} 2000 800 0 0 {name=xtie4 VGND=VGND VNB=VGND VPB=VDPWR VPWR=VDPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/conb_1.sym} 2200 800 0 0 {name=xtie5 VGND=VGND VNB=VGND VPB=VDPWR VPWR=VDPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/conb_1.sym} 2400 800 0 0 {name=xtie6 VGND=VGND VNB=VGND VPB=VDPWR VPWR=VDPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/conb_1.sym} 2600 800 0 0 {name=xtie7 VGND=VGND VNB=VGND VPB=VDPWR VPWR=VDPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/conb_1.sym} 1200 1100 0 0 {name=xtie8 VGND=VGND VNB=VGND VPB=VDPWR VPWR=VDPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/conb_1.sym} 1400 1100 0 0 {name=xtie9 VGND=VGND VNB=VGND VPB=VDPWR VPWR=VDPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/conb_1.sym} 1600 1100 0 0 {name=xtie10 VGND=VGND VNB=VGND VPB=VDPWR VPWR=VDPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/conb_1.sym} 1800 1100 0 0 {name=xtie11 VGND=VGND VNB=VGND VPB=VDPWR VPWR=VDPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/conb_1.sym} 2000 1100 0 0 {name=xtie12 VGND=VGND VNB=VGND VPB=VDPWR VPWR=VDPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/conb_1.sym} 2200 1100 0 0 {name=xtie13 VGND=VGND VNB=VGND VPB=VDPWR VPWR=VDPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/conb_1.sym} 2400 1100 0 0 {name=xtie14 VGND=VGND VNB=VGND VPB=VDPWR VPWR=VDPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/conb_1.sym} 2600 1100 0 0 {name=xtie15 VGND=VGND VNB=VGND VPB=VDPWR VPWR=VDPWR prefix=sky130_fd_sc_hd__}
C {devices/lab_pin.sym} -80 -30 0 0 {name=l1 lab=ref_pfd}
C {devices/lab_pin.sym} -80 -10 0 0 {name=l2 lab=fb_pfd}
C {devices/lab_pin.sym} -80 10 0 0 {name=l3 lab=tap_en}
C {devices/lab_pin.sym} -80 30 0 0 {name=l4 lab=tap_en_n}
C {devices/lab_pin.sym} 80 -10 0 1 {name=l5 lab=vco}
C {devices/lab_pin.sym} 80 10 0 1 {name=l6 lab=ua[0]}
C {devices/lab_pin.sym} 0 -70 3 0 {name=l7 lab=VDPWR}
C {devices/lab_pin.sym} 0 70 1 0 {name=l8 lab=VGND}
C {devices/lab_pin.sym} 310 0 0 0 {name=l9 lab=ua[0]}
C {devices/lab_pin.sym} -150 720 0 0 {name=l10 lab=clk}
C {devices/lab_pin.sym} -130 720 0 0 {name=l11 lab=rst_n}
C {devices/lab_pin.sym} -110 720 0 0 {name=l12 lab=ena}
C {devices/lab_pin.sym} -90 720 0 0 {name=l13 lab=ui_in[4]}
C {devices/lab_pin.sym} -70 720 3 0 {name=l14 lab=ui_in[3]}
C {devices/lab_pin.sym} -50 720 3 0 {name=l15 lab=ui_in[2]}
C {devices/lab_pin.sym} -30 720 3 0 {name=l16 lab=ui_in[1]}
C {devices/lab_pin.sym} -10 720 3 0 {name=l17 lab=ui_in[0]}
C {devices/lab_pin.sym} 10 720 3 0 {name=l18 lab=uo_out[7]}
C {devices/lab_pin.sym} 30 720 3 0 {name=l19 lab=uo_out[6]}
C {devices/lab_pin.sym} 50 720 3 0 {name=l20 lab=uo_out[5]}
C {devices/lab_pin.sym} 70 720 3 0 {name=l21 lab=uo_out[4]}
C {devices/lab_pin.sym} 90 720 0 1 {name=l22 lab=uo_out[3]}
C {devices/lab_pin.sym} 110 720 0 1 {name=l23 lab=uo_out[2]}
C {devices/lab_pin.sym} 130 720 0 1 {name=l24 lab=uo_out[1]}
C {devices/lab_pin.sym} 150 720 0 1 {name=l25 lab=uo_out[0]}
C {devices/lab_pin.sym} 190 760 0 1 {name=l26 lab=vco}
C {devices/lab_pin.sym} -190 770 0 0 {name=l27 lab=fb}
C {devices/lab_pin.sym} -190 790 0 0 {name=l28 lab=fb_tick}
C {devices/lab_pin.sym} 190 780 0 1 {name=l29 lab=ref_pfd}
C {devices/lab_pin.sym} 190 800 0 1 {name=l30 lab=fb_pfd}
C {devices/lab_pin.sym} -50 880 1 0 {name=l31 lab=dclk}
C {devices/lab_pin.sym} -30 880 1 0 {name=l32 lab=drst_n}
C {devices/lab_pin.sym} -10 880 1 0 {name=l33 lab=den}
C {devices/lab_pin.sym} 10 880 1 0 {name=l34 lab=div[2]}
C {devices/lab_pin.sym} 30 880 1 0 {name=l35 lab=div[1]}
C {devices/lab_pin.sym} 50 880 1 0 {name=l36 lab=div[0]}
C {devices/lab_pin.sym} 190 820 0 1 {name=l37 lab=tap_en}
C {devices/lab_pin.sym} 190 840 0 1 {name=l38 lab=tap_en_n}
C {devices/lab_pin.sym} -190 810 0 0 {name=l39 lab=VDPWR}
C {devices/lab_pin.sym} -190 830 0 0 {name=l40 lab=VGND}
C {devices/lab_pin.sym} 720 620 3 0 {name=l41 lab=dclk}
C {devices/lab_pin.sym} 720 640 3 0 {name=l42 lab=drst_n}
C {devices/lab_pin.sym} 720 660 3 0 {name=l43 lab=den}
C {devices/lab_pin.sym} 720 680 3 0 {name=l44 lab=VGND}
C {devices/lab_pin.sym} 720 700 3 0 {name=l45 lab=VGND}
C {devices/lab_pin.sym} 720 720 0 0 {name=l46 lab=VGND}
C {devices/lab_pin.sym} 720 740 0 0 {name=l47 lab=VGND}
C {devices/lab_pin.sym} 720 760 0 0 {name=l48 lab=VGND}
C {devices/lab_pin.sym} 720 780 0 0 {name=l49 lab=VGND}
C {devices/lab_pin.sym} 720 800 0 0 {name=l50 lab=VGND}
C {devices/lab_pin.sym} 720 820 0 0 {name=l51 lab=VGND}
C {devices/lab_pin.sym} 720 840 0 0 {name=l52 lab=VGND}
C {devices/lab_pin.sym} 720 860 0 0 {name=l53 lab=VGND}
C {devices/lab_pin.sym} 720 880 0 0 {name=l54 lab=VGND}
C {devices/lab_pin.sym} 720 900 1 0 {name=l55 lab=VGND}
C {devices/lab_pin.sym} 720 920 1 0 {name=l56 lab=VGND}
C {devices/lab_pin.sym} 720 940 1 0 {name=l57 lab=div[2]}
C {devices/lab_pin.sym} 720 960 1 0 {name=l58 lab=div[1]}
C {devices/lab_pin.sym} 720 980 1 0 {name=l59 lab=div[0]}
C {devices/lab_pin.sym} 880 790 0 1 {name=l60 lab=fb}
C {devices/lab_pin.sym} 880 810 0 1 {name=l61 lab=fb_tick}
C {devices/lab_pin.sym} 800 580 3 0 {name=l62 lab=VDPWR}
C {devices/lab_pin.sym} 800 1020 1 0 {name=l63 lab=VGND}
C {devices/lab_pin.sym} 1260 780 0 1 {name=l64 lab=nc_tie0_HI}
C {devices/lab_pin.sym} 1260 820 0 1 {name=l65 lab=uio_out[0]}
C {devices/lab_pin.sym} 1460 780 0 1 {name=l66 lab=nc_tie1_HI}
C {devices/lab_pin.sym} 1460 820 0 1 {name=l67 lab=uio_out[1]}
C {devices/lab_pin.sym} 1660 780 0 1 {name=l68 lab=nc_tie2_HI}
C {devices/lab_pin.sym} 1660 820 0 1 {name=l69 lab=uio_out[2]}
C {devices/lab_pin.sym} 1860 780 0 1 {name=l70 lab=nc_tie3_HI}
C {devices/lab_pin.sym} 1860 820 0 1 {name=l71 lab=uio_out[3]}
C {devices/lab_pin.sym} 2060 780 0 1 {name=l72 lab=nc_tie4_HI}
C {devices/lab_pin.sym} 2060 820 0 1 {name=l73 lab=uio_out[4]}
C {devices/lab_pin.sym} 2260 780 0 1 {name=l74 lab=nc_tie5_HI}
C {devices/lab_pin.sym} 2260 820 0 1 {name=l75 lab=uio_out[5]}
C {devices/lab_pin.sym} 2460 780 0 1 {name=l76 lab=nc_tie6_HI}
C {devices/lab_pin.sym} 2460 820 0 1 {name=l77 lab=uio_out[6]}
C {devices/lab_pin.sym} 2660 780 0 1 {name=l78 lab=nc_tie7_HI}
C {devices/lab_pin.sym} 2660 820 0 1 {name=l79 lab=uio_out[7]}
C {devices/lab_pin.sym} 1260 1080 0 1 {name=l80 lab=nc_tie8_HI}
C {devices/lab_pin.sym} 1260 1120 0 1 {name=l81 lab=uio_oe[0]}
C {devices/lab_pin.sym} 1460 1080 0 1 {name=l82 lab=nc_tie9_HI}
C {devices/lab_pin.sym} 1460 1120 0 1 {name=l83 lab=uio_oe[1]}
C {devices/lab_pin.sym} 1660 1080 0 1 {name=l84 lab=nc_tie10_HI}
C {devices/lab_pin.sym} 1660 1120 0 1 {name=l85 lab=uio_oe[2]}
C {devices/lab_pin.sym} 1860 1080 0 1 {name=l86 lab=nc_tie11_HI}
C {devices/lab_pin.sym} 1860 1120 0 1 {name=l87 lab=uio_oe[3]}
C {devices/lab_pin.sym} 2060 1080 0 1 {name=l88 lab=nc_tie12_HI}
C {devices/lab_pin.sym} 2060 1120 0 1 {name=l89 lab=uio_oe[4]}
C {devices/lab_pin.sym} 2260 1080 0 1 {name=l90 lab=nc_tie13_HI}
C {devices/lab_pin.sym} 2260 1120 0 1 {name=l91 lab=uio_oe[5]}
C {devices/lab_pin.sym} 2460 1080 0 1 {name=l92 lab=nc_tie14_HI}
C {devices/lab_pin.sym} 2460 1120 0 1 {name=l93 lab=uio_oe[6]}
C {devices/lab_pin.sym} 2660 1080 0 1 {name=l94 lab=nc_tie15_HI}
C {devices/lab_pin.sym} 2660 1120 0 1 {name=l95 lab=uio_oe[7]}
