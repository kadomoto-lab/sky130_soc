v {xschem version=3.4.5 file_version=1.2
}
G {}
T {tt_pll_glue: gate-level schematic of its hardened layout (LibreLane final netlist, 262 cells drawn incl. antenna diodes; 279 fill / decap / tap cells not drawn). Written by kit.gatesch: regenerate, do not edit.} -402 -200 0 0 0.6 0.6 {}
T {sequential (48)} 0 -60 0 0 0.5 0.5 {}
T {tie (5)} 0 660 0 0 0.5 0.5 {}
T {buffers and clock tree (97)} 0 960 0 0 0.5 0.5 {}
T {logic (112)} 0 1960 0 0 0.5 0.5 {}
C {devices/ipin.sym} -402 0 0 0 {name=p1 lab=clk}
C {devices/ipin.sym} -402 40 0 0 {name=p2 lab=rst_n}
C {devices/ipin.sym} -402 80 0 0 {name=p3 lab=ena}
C {devices/ipin.sym} -402 120 0 0 {name=p4 lab=ui_in[4]}
C {devices/ipin.sym} -402 160 0 0 {name=p5 lab=ui_in[3]}
C {devices/ipin.sym} -402 200 0 0 {name=p6 lab=ui_in[2]}
C {devices/ipin.sym} -402 240 0 0 {name=p7 lab=ui_in[1]}
C {devices/ipin.sym} -402 280 0 0 {name=p8 lab=ui_in[0]}
C {devices/opin.sym} 8560 0 0 0 {name=p9 lab=uo_out[7]}
C {devices/opin.sym} 8560 40 0 0 {name=p10 lab=uo_out[6]}
C {devices/opin.sym} 8560 80 0 0 {name=p11 lab=uo_out[5]}
C {devices/opin.sym} 8560 120 0 0 {name=p12 lab=uo_out[4]}
C {devices/opin.sym} 8560 160 0 0 {name=p13 lab=uo_out[3]}
C {devices/opin.sym} 8560 200 0 0 {name=p14 lab=uo_out[2]}
C {devices/opin.sym} 8560 240 0 0 {name=p15 lab=uo_out[1]}
C {devices/opin.sym} 8560 280 0 0 {name=p16 lab=uo_out[0]}
C {devices/ipin.sym} -402 320 0 0 {name=p17 lab=vco}
C {devices/ipin.sym} -402 360 0 0 {name=p18 lab=fb}
C {devices/ipin.sym} -402 400 0 0 {name=p19 lab=fb_tick}
C {devices/opin.sym} 8560 320 0 0 {name=p20 lab=ref_pfd}
C {devices/opin.sym} 8560 360 0 0 {name=p21 lab=fb_pfd}
C {devices/opin.sym} 8560 400 0 0 {name=p22 lab=dclk}
C {devices/opin.sym} 8560 440 0 0 {name=p23 lab=drst_n}
C {devices/opin.sym} 8560 480 0 0 {name=p24 lab=den}
C {devices/opin.sym} 8560 520 0 0 {name=p25 lab=div[2]}
C {devices/opin.sym} 8560 560 0 0 {name=p26 lab=div[1]}
C {devices/opin.sym} 8560 600 0 0 {name=p27 lab=div[0]}
C {devices/opin.sym} 8560 640 0 0 {name=p28 lab=tap_en}
C {devices/opin.sym} 8560 680 0 0 {name=p29 lab=tap_en_n}
C {devices/iopin.sym} 8560 720 0 0 {name=p30 lab=VPWR}
C {devices/iopin.sym} 8560 760 0 0 {name=p31 lab=VGND}
C {sky130_stdcells/dfrtp_2.sym} 302 30 0 0 {name=x_192_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/dfrtp_2.sym} 902 30 0 0 {name=x_193_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/dfrtp_2.sym} 1502 30 0 0 {name=x_194_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/dfrtp_2.sym} 2102 30 0 0 {name=x_195_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/dfrtp_2.sym} 2702 30 0 0 {name=x_196_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/dfrtp_2.sym} 3302 30 0 0 {name=x_197_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/dfrtp_2.sym} 3902 30 0 0 {name=x_198_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/dfrtp_2.sym} 4502 30 0 0 {name=x_199_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/dfrtp_2.sym} 5102 30 0 0 {name=x_200_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/dfrtp_2.sym} 5702 30 0 0 {name=x_201_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/dfrtp_2.sym} 6302 30 0 0 {name=x_202_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/dfrtp_2.sym} 6902 30 0 0 {name=x_203_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/dfrtp_2.sym} 7502 30 0 0 {name=x_204_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/dfrtp_2.sym} 8102 30 0 0 {name=x_205_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/dfrtp_2.sym} 302 170 0 0 {name=x_206_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/dfrtp_2.sym} 902 170 0 0 {name=x_207_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/dfrtp_2.sym} 1502 170 0 0 {name=x_208_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/dfrtp_2.sym} 2102 170 0 0 {name=x_209_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/dfrtp_2.sym} 2702 170 0 0 {name=x_210_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/dfrtp_2.sym} 3302 170 0 0 {name=x_211_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/dfrtp_2.sym} 3902 170 0 0 {name=x_212_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/dfrtp_2.sym} 4502 170 0 0 {name=x_213_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/dfrtp_2.sym} 5102 170 0 0 {name=x_214_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/dfrtp_2.sym} 5702 170 0 0 {name=x_215_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/dfrtp_2.sym} 6302 170 0 0 {name=x_216_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/dfrtp_2.sym} 6902 170 0 0 {name=x_217_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/dfrtp_2.sym} 7502 170 0 0 {name=x_218_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/dfrtp_2.sym} 8102 170 0 0 {name=x_219_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/dfrtp_2.sym} 302 310 0 0 {name=x_220_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/dfrtp_2.sym} 902 310 0 0 {name=x_221_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/dfrtp_2.sym} 1502 310 0 0 {name=x_222_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/dfrtp_2.sym} 2102 310 0 0 {name=x_223_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/dfrtp_2.sym} 2702 310 0 0 {name=x_224_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/dfrtp_2.sym} 3302 310 0 0 {name=x_225_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/dfrtp_2.sym} 3902 310 0 0 {name=x_226_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/dfrtp_2.sym} 4502 310 0 0 {name=x_227_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/dfrtp_2.sym} 5102 310 0 0 {name=x_228_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/dfrtp_2.sym} 5702 310 0 0 {name=x_229_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/dfrtp_2.sym} 6302 310 0 0 {name=x_230_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/dfrtp_2.sym} 6902 310 0 0 {name=x_231_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/dfrtp_2.sym} 7502 310 0 0 {name=x_232_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/dfrtp_2.sym} 8102 310 0 0 {name=x_233_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/dfrtp_2.sym} 302 450 0 0 {name=x_234_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/dfrtp_2.sym} 902 450 0 0 {name=x_235_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/dfrtp_2.sym} 1502 450 0 0 {name=x_236_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/dfrtp_2.sym} 2102 450 0 0 {name=x_237_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/dfrtp_2.sym} 2702 450 0 0 {name=x_238_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/dfrtp_2.sym} 3302 450 0 0 {name=x_239_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/conb_1.sym} 222 750 0 0 {name=x_219__36 VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/conb_1.sym} 822 750 0 0 {name=x_225__37 VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/conb_1.sym} 1422 750 0 0 {name=x_230__38 VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/conb_1.sym} 2022 750 0 0 {name=xtt_pll_glue VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/conb_1.sym} 2622 750 0 0 {name=xtt_pll_glue_35 VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/buf_2.sym} 252 1040 0 0 {name=x_191_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/buf_2.sym} 852 1040 0 0 {name=x_243_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/buf_2.sym} 1452 1040 0 0 {name=x_244_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/buf_2.sym} 2052 1040 0 0 {name=x_245_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/buf_2.sym} 2652 1040 0 0 {name=x_246_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/buf_2.sym} 3252 1040 0 0 {name=x_247_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/buf_2.sym} 3852 1040 0 0 {name=x_248_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/buf_2.sym} 4452 1040 0 0 {name=x_249_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/buf_2.sym} 5052 1040 0 0 {name=xfanout26 VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/buf_2.sym} 5652 1040 0 0 {name=xfanout27 VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/buf_2.sym} 6252 1040 0 0 {name=xfanout28 VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/buf_2.sym} 6852 1040 0 0 {name=xfanout29 VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/buf_2.sym} 7452 1040 0 0 {name=xfanout30 VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/buf_2.sym} 8052 1040 0 0 {name=xfanout31 VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/buf_2.sym} 252 1160 0 0 {name=xfanout32 VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/buf_2.sym} 852 1160 0 0 {name=xfanout33 VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/buf_2.sym} 1452 1160 0 0 {name=xfanout34 VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/buf_2.sym} 2052 1160 0 0 {name=xinput1 VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/buf_2.sym} 2652 1160 0 0 {name=xinput2 VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/buf_2.sym} 3252 1160 0 0 {name=xinput3 VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/buf_2.sym} 3852 1160 0 0 {name=xinput4 VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/buf_2.sym} 4452 1160 0 0 {name=xinput5 VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/buf_2.sym} 5052 1160 0 0 {name=xinput6 VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/buf_2.sym} 5652 1160 0 0 {name=xinput7 VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/buf_2.sym} 6252 1160 0 0 {name=xinput8 VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/buf_2.sym} 6852 1160 0 0 {name=xoutput9 VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/buf_2.sym} 7452 1160 0 0 {name=xoutput10 VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/buf_2.sym} 8052 1160 0 0 {name=xoutput11 VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/buf_2.sym} 252 1280 0 0 {name=xoutput12 VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/buf_2.sym} 852 1280 0 0 {name=xoutput13 VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/buf_2.sym} 1452 1280 0 0 {name=xoutput14 VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/buf_2.sym} 2052 1280 0 0 {name=xoutput15 VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/buf_2.sym} 2652 1280 0 0 {name=xoutput16 VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/buf_2.sym} 3252 1280 0 0 {name=xoutput17 VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/buf_2.sym} 3852 1280 0 0 {name=xoutput18 VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/buf_2.sym} 4452 1280 0 0 {name=xoutput19 VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/buf_2.sym} 5052 1280 0 0 {name=xoutput20 VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/buf_2.sym} 5652 1280 0 0 {name=xoutput21 VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/buf_2.sym} 6252 1280 0 0 {name=xoutput22 VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/buf_2.sym} 6852 1280 0 0 {name=xoutput23 VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/buf_2.sym} 7452 1280 0 0 {name=xoutput24 VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/bufinv_8.sym} 8052 1280 0 0 {name=xclkload2 VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/clkbuf_2.sym} 252 1400 0 0 {name=xhold40 VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/clkbuf_2.sym} 852 1400 0 0 {name=xhold41 VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/clkbuf_2.sym} 1452 1400 0 0 {name=xhold42 VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/clkbuf_2.sym} 2052 1400 0 0 {name=xhold43 VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/clkbuf_2.sym} 2652 1400 0 0 {name=xhold44 VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/clkbuf_2.sym} 3252 1400 0 0 {name=xhold45 VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/clkbuf_2.sym} 3852 1400 0 0 {name=xhold46 VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/clkbuf_2.sym} 4452 1400 0 0 {name=xhold47 VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/clkbuf_2.sym} 5052 1400 0 0 {name=xhold48 VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/clkbuf_2.sym} 5652 1400 0 0 {name=xhold49 VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/clkbuf_2.sym} 6252 1400 0 0 {name=xhold50 VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/clkbuf_2.sym} 6852 1400 0 0 {name=xhold51 VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/clkbuf_2.sym} 7452 1400 0 0 {name=xhold52 VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/clkbuf_2.sym} 8052 1400 0 0 {name=xhold53 VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/clkbuf_2.sym} 252 1520 0 0 {name=xhold54 VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/clkbuf_2.sym} 852 1520 0 0 {name=xhold55 VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/clkbuf_2.sym} 1452 1520 0 0 {name=xhold56 VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/clkbuf_2.sym} 2052 1520 0 0 {name=xhold57 VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/clkbuf_2.sym} 2652 1520 0 0 {name=xhold58 VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/clkbuf_2.sym} 3252 1520 0 0 {name=xwire25 VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/clkbuf_4.sym} 3852 1520 0 0 {name=xclkload0 VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/clkbuf_4.sym} 4452 1520 0 0 {name=xclkload1 VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/clkbuf_4.sym} 5052 1520 0 0 {name=xclkload3 VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/clkbuf_4.sym} 5652 1520 0 0 {name=xclkload4 VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/clkbuf_4.sym} 6252 1520 0 0 {name=xclkload5 VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/clkbuf_4.sym} 6852 1520 0 0 {name=xclkload6 VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/clkbuf_4.sym} 7452 1520 0 0 {name=xu_dclk_buf VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/clkbuf_16.sym} 8052 1520 0 0 {name=xclkbuf_0_clk VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/clkbuf_16.sym} 252 1640 0 0 {name=xclkbuf_0_clk_regs VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/clkbuf_16.sym} 852 1640 0 0 {name=xclkbuf_0_net9 VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/clkbuf_16.sym} 1452 1640 0 0 {name=xclkbuf_0_net9_regs VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/clkbuf_16.sym} 2052 1640 0 0 {name=xclkbuf_0_net15 VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/clkbuf_16.sym} 2652 1640 0 0 {name=xclkbuf_0_net16 VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/clkbuf_16.sym} 3252 1640 0 0 {name=xclkbuf_0_vco VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/clkbuf_16.sym} 3852 1640 0 0 {name=xclkbuf_1_0__f_clk VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/clkbuf_16.sym} 4452 1640 0 0 {name=xclkbuf_1_0__f_net9 VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/clkbuf_16.sym} 5052 1640 0 0 {name=xclkbuf_1_0__f_net15 VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/clkbuf_16.sym} 5652 1640 0 0 {name=xclkbuf_1_0__f_net16 VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/clkbuf_16.sym} 6252 1640 0 0 {name=xclkbuf_1_0__f_vco VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/clkbuf_16.sym} 6852 1640 0 0 {name=xclkbuf_1_1__f_net9 VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/clkbuf_16.sym} 7452 1640 0 0 {name=xclkbuf_1_1__f_net15 VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/clkbuf_16.sym} 8052 1640 0 0 {name=xclkbuf_1_1__f_net16 VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/clkbuf_16.sym} 252 1760 0 0 {name=xclkbuf_1_1__f_vco VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/clkbuf_16.sym} 852 1760 0 0 {name=xclkbuf_2_0__f_clk_regs VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/clkbuf_16.sym} 1452 1760 0 0 {name=xclkbuf_2_0__f_net9_regs VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/clkbuf_16.sym} 2052 1760 0 0 {name=xclkbuf_2_1__f_clk_regs VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/clkbuf_16.sym} 2652 1760 0 0 {name=xclkbuf_2_1__f_net9_regs VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/clkbuf_16.sym} 3252 1760 0 0 {name=xclkbuf_2_2__f_clk_regs VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/clkbuf_16.sym} 3852 1760 0 0 {name=xclkbuf_2_2__f_net9_regs VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/clkbuf_16.sym} 4452 1760 0 0 {name=xclkbuf_2_3__f_clk_regs VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/clkbuf_16.sym} 5052 1760 0 0 {name=xclkbuf_2_3__f_net9_regs VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/clkbuf_16.sym} 5652 1760 0 0 {name=xclkbuf_regs_0_clk VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/clkbuf_16.sym} 6252 1760 0 0 {name=xclkbuf_regs_1_dclk VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/clkbuf_16.sym} 6852 1760 0 0 {name=xdelaybuf_0_clk VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/clkbuf_16.sym} 7452 1760 0 0 {name=xdelaybuf_1_clk VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/a21o_2.sym} 292 2070 0 0 {name=x_129_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/a21o_2.sym} 892 2070 0 0 {name=x_144_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/a21o_2.sym} 1492 2070 0 0 {name=x_169_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/a21o_2.sym} 2092 2070 0 0 {name=x_178_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/a21oi_2.sym} 2692 2070 0 0 {name=x_120_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/a21oi_2.sym} 3292 2070 0 0 {name=x_121_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/a21oi_2.sym} 3892 2070 0 0 {name=x_127_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/a21oi_2.sym} 4492 2070 0 0 {name=x_147_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/a21oi_2.sym} 5092 2070 0 0 {name=x_150_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/a21oi_2.sym} 5692 2070 0 0 {name=x_177_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/a21oi_2.sym} 6292 2070 0 0 {name=x_185_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/a22o_2.sym} 6892 2090 0 0 {name=x_164_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/a31o_2.sym} 7492 2090 0 0 {name=x_122_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/a31o_2.sym} 8092 2090 0 0 {name=x_124_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/a31o_2.sym} 292 2350 0 0 {name=x_137_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/a31o_2.sym} 892 2350 0 0 {name=x_186_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/a32o_2.sym} 1492 2370 0 0 {name=x_188_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/a41o_2.sym} 2092 2370 0 0 {name=x_165_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/a41o_2.sym} 2692 2370 0 0 {name=x_189_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/a311o_2.sym} 3292 2370 0 0 {name=x_184_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/a2111oi_2.sym} 3892 2370 0 0 {name=x_175_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/and2_2.sym} 4472 2310 0 0 {name=x_108_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/and2_2.sym} 5072 2310 0 0 {name=x_111_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/and2_2.sym} 5672 2310 0 0 {name=x_115_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/and2_2.sym} 6272 2310 0 0 {name=x_133_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/and2_2.sym} 6872 2310 0 0 {name=x_190_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/and3_2.sym} 7472 2330 0 0 {name=x_117_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/and3_2.sym} 8072 2330 0 0 {name=x_130_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/and3_2.sym} 272 2590 0 0 {name=x_135_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/and3_2.sym} 872 2590 0 0 {name=x_154_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/and3_2.sym} 1472 2590 0 0 {name=x_168_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/and3_2.sym} 2072 2590 0 0 {name=x_183_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/and3b_2.sym} 2672 2590 0 0 {name=x_126_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/and3b_2.sym} 3272 2590 0 0 {name=x_131_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/and3b_2.sym} 3872 2590 0 0 {name=x_134_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/and3b_2.sym} 4472 2590 0 0 {name=x_180_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/and4_2.sym} 5072 2610 0 0 {name=x_125_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/and4_2.sym} 5672 2610 0 0 {name=x_157_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/and4_2.sym} 6272 2610 0 0 {name=x_158_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/and4bb_2.sym} 6872 2610 0 0 {name=x_139_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/and4bb_2.sym} 7472 2610 0 0 {name=x_163_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/diode_2.sym} 8102 2550 0 0 {name=xANTENNA_clkbuf_0_vco_A VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/diode_2.sym} 302 2810 0 0 {name=xANTENNA_clkbuf_regs_0_clk_A VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/diode_2.sym} 902 2810 0 0 {name=xANTENNA_delaybuf_0_clk_A VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/diode_2.sym} 1502 2810 0 0 {name=xANTENNA_input1_A VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/diode_2.sym} 2102 2810 0 0 {name=xANTENNA_input2_A VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/diode_2.sym} 2702 2810 0 0 {name=xANTENNA_input3_A VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/diode_2.sym} 3302 2810 0 0 {name=xANTENNA_input4_A VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/diode_2.sym} 3902 2810 0 0 {name=xANTENNA_input5_A VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/diode_2.sym} 4502 2810 0 0 {name=xANTENNA_input6_A VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/diode_2.sym} 5102 2810 0 0 {name=xANTENNA_input7_A VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/diode_2.sym} 5702 2810 0 0 {name=xANTENNA_input8_A VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/diode_2.sym} 6302 2810 0 0 {name=xANTENNA_u_fb_gate_CLK VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/dlclkp_1.sym} 6902 2820 0 0 {name=xu_fb_gate VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/dlclkp_1.sym} 7502 2820 0 0 {name=xu_ref_gate VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/inv_2.sym} 8052 2820 0 0 {name=x_095_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/inv_2.sym} 252 3080 0 0 {name=x_096_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/inv_2.sym} 852 3080 0 0 {name=x_097_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/inv_2.sym} 1452 3080 0 0 {name=x_098_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/inv_2.sym} 2052 3080 0 0 {name=x_099_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/inv_2.sym} 2652 3080 0 0 {name=x_100_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/inv_2.sym} 3252 3080 0 0 {name=x_101_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/inv_2.sym} 3852 3080 0 0 {name=x_102_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/inv_2.sym} 4452 3080 0 0 {name=x_103_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/inv_2.sym} 5052 3080 0 0 {name=x_104_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/inv_2.sym} 5652 3080 0 0 {name=x_105_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/inv_2.sym} 6252 3080 0 0 {name=x_106_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/inv_2.sym} 6852 3080 0 0 {name=x_107__39 VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/inv_2.sym} 7452 3080 0 0 {name=x_155_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/inv_2.sym} 8052 3080 0 0 {name=x_167_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/nand2_2.sym} 272 3350 0 0 {name=x_109_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/nand2_2.sym} 872 3350 0 0 {name=x_113_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/nand2_2.sym} 1472 3350 0 0 {name=x_136_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/nand2_2.sym} 2072 3350 0 0 {name=x_140_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/nand2_2.sym} 2672 3350 0 0 {name=x_146_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/nand2_2.sym} 3272 3350 0 0 {name=x_156_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/nand2_2.sym} 3872 3350 0 0 {name=x_159_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/nand2_2.sym} 4472 3350 0 0 {name=x_166_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/nand2_2.sym} 5072 3350 0 0 {name=x_182_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/nand3_2.sym} 5672 3370 0 0 {name=x_172_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/nand3b_2.sym} 6272 3370 0 0 {name=x_148_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/nor2_2.sym} 6872 3350 0 0 {name=x_118_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/nor2_2.sym} 7472 3350 0 0 {name=x_123_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/nor2_2.sym} 8072 3350 0 0 {name=x_151_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/nor2_2.sym} 272 3610 0 0 {name=x_153_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/nor2_2.sym} 872 3610 0 0 {name=x_171_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/nor2_2.sym} 1472 3610 0 0 {name=x_174_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/nor4_2.sym} 2072 3650 0 0 {name=x_179_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/o21a_2.sym} 2692 3630 0 0 {name=x_128_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/o21ai_2.sym} 3292 3630 0 0 {name=x_119_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/o21ai_2.sym} 3892 3630 0 0 {name=x_176_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/o21ba_2.sym} 4492 3630 0 0 {name=x_138_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/o41a_2.sym} 5092 3670 0 0 {name=x_162_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/o211a_2.sym} 5692 3650 0 0 {name=x_143_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/o211a_2.sym} 6292 3650 0 0 {name=x_145_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/o211a_2.sym} 6892 3650 0 0 {name=x_149_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/o211a_2.sym} 7492 3650 0 0 {name=x_173_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/o211a_2.sym} 8092 3650 0 0 {name=x_187_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/or2_2.sym} 272 3870 0 0 {name=x_110_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/or2_2.sym} 872 3870 0 0 {name=x_114_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/or2_2.sym} 1472 3870 0 0 {name=x_132_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/or2_2.sym} 2072 3870 0 0 {name=x_142_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/or2_2.sym} 2672 3870 0 0 {name=x_181_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/or2_2.sym} 3272 3870 0 0 {name=xu_fb_or VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/or2_2.sym} 3872 3870 0 0 {name=xu_ref_or VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/or4_2.sym} 4472 3910 0 0 {name=x_161_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/xnor2_2.sym} 5072 3870 0 0 {name=x_112_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/xnor2_2.sym} 5672 3870 0 0 {name=x_116_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/xnor2_2.sym} 6272 3870 0 0 {name=x_141_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/xnor2_2.sym} 6872 3870 0 0 {name=x_160_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/xnor2_2.sym} 7472 3870 0 0 {name=x_170_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {sky130_stdcells/xor2_2.sym} 8072 3870 0 0 {name=x_152_ VGND=VGND VNB=VGND VPB=VPWR VPWR=VPWR prefix=sky130_fd_sc_hd__}
C {devices/lab_pin.sym} 212 10 0 0 {name=l1 lab=clknet_2_0__leaf_clk_regs}
C {devices/lab_pin.sym} 212 30 0 0 {name=l2 lab=_016_}
C {devices/lab_pin.sym} 212 50 0 0 {name=l3 lab=net32}
C {devices/lab_pin.sym} 392 10 0 1 {name=l4 lab=u_sy_win_d_0_}
C {devices/lab_pin.sym} 812 10 0 0 {name=l5 lab=clknet_2_1__leaf_clk_regs}
C {devices/lab_pin.sym} 812 30 0 0 {name=l6 lab=_017_}
C {devices/lab_pin.sym} 812 50 0 0 {name=l7 lab=net32}
C {devices/lab_pin.sym} 992 10 0 1 {name=l8 lab=good}
C {devices/lab_pin.sym} 1412 10 0 0 {name=l9 lab=clknet_2_1__leaf_clk_regs}
C {devices/lab_pin.sym} 1412 30 0 0 {name=l10 lab=_018_}
C {devices/lab_pin.sym} 1412 50 0 0 {name=l11 lab=net32}
C {devices/lab_pin.sym} 1592 10 0 1 {name=l12 lab=lock}
C {devices/lab_pin.sym} 2012 10 0 0 {name=l13 lab=clknet_2_0__leaf_clk_regs}
C {devices/lab_pin.sym} 2012 30 0 0 {name=l14 lab=_019_}
C {devices/lab_pin.sym} 2012 50 0 0 {name=l15 lab=net33}
C {devices/lab_pin.sym} 2192 10 0 1 {name=l16 lab=fl_cnt_0_}
C {devices/lab_pin.sym} 2612 10 0 0 {name=l17 lab=clknet_2_2__leaf_clk_regs}
C {devices/lab_pin.sym} 2612 30 0 0 {name=l18 lab=_020_}
C {devices/lab_pin.sym} 2612 50 0 0 {name=l19 lab=net33}
C {devices/lab_pin.sym} 2792 10 0 1 {name=l20 lab=fl_cnt_1_}
C {devices/lab_pin.sym} 3212 10 0 0 {name=l21 lab=clknet_2_0__leaf_clk_regs}
C {devices/lab_pin.sym} 3212 30 0 0 {name=l22 lab=_021_}
C {devices/lab_pin.sym} 3212 50 0 0 {name=l23 lab=net32}
C {devices/lab_pin.sym} 3392 10 0 1 {name=l24 lab=fl_cnt_2_}
C {devices/lab_pin.sym} 3812 10 0 0 {name=l25 lab=clknet_2_1__leaf_net9_regs}
C {devices/lab_pin.sym} 3812 30 0 0 {name=l26 lab=_022_}
C {devices/lab_pin.sym} 3812 50 0 0 {name=l27 lab=net29}
C {devices/lab_pin.sym} 3992 10 0 1 {name=l28 lab=u_sy_ok_d_0_}
C {devices/lab_pin.sym} 4412 10 0 0 {name=l29 lab=clknet_2_3__leaf_net9_regs}
C {devices/lab_pin.sym} 4412 30 0 0 {name=l30 lab=_023_}
C {devices/lab_pin.sym} 4412 50 0 0 {name=l31 lab=net27}
C {devices/lab_pin.sym} 4592 10 0 1 {name=l32 lab=fbn_0_}
C {devices/lab_pin.sym} 5012 10 0 0 {name=l33 lab=clknet_2_2__leaf_net9_regs}
C {devices/lab_pin.sym} 5012 30 0 0 {name=l34 lab=_024_}
C {devices/lab_pin.sym} 5012 50 0 0 {name=l35 lab=net27}
C {devices/lab_pin.sym} 5192 10 0 1 {name=l36 lab=fbn_1_}
C {devices/lab_pin.sym} 5612 10 0 0 {name=l37 lab=clknet_2_2__leaf_net9_regs}
C {devices/lab_pin.sym} 5612 30 0 0 {name=l38 lab=_025_}
C {devices/lab_pin.sym} 5612 50 0 0 {name=l39 lab=net28}
C {devices/lab_pin.sym} 5792 10 0 1 {name=l40 lab=fbn_2_}
C {devices/lab_pin.sym} 6212 10 0 0 {name=l41 lab=clknet_2_2__leaf_net9_regs}
C {devices/lab_pin.sym} 6212 30 0 0 {name=l42 lab=_026_}
C {devices/lab_pin.sym} 6212 50 0 0 {name=l43 lab=net28}
C {devices/lab_pin.sym} 6392 10 0 1 {name=l44 lab=fbn_3_}
C {devices/lab_pin.sym} 6812 10 0 0 {name=l45 lab=clknet_2_3__leaf_net9_regs}
C {devices/lab_pin.sym} 6812 30 0 0 {name=l46 lab=_027_}
C {devices/lab_pin.sym} 6812 50 0 0 {name=l47 lab=net28}
C {devices/lab_pin.sym} 6992 10 0 1 {name=l48 lab=fbn_4_}
C {devices/lab_pin.sym} 7412 10 0 0 {name=l49 lab=clknet_2_0__leaf_net9_regs}
C {devices/lab_pin.sym} 7412 30 0 0 {name=l50 lab=_028_}
C {devices/lab_pin.sym} 7412 50 0 0 {name=l51 lab=net27}
C {devices/lab_pin.sym} 7592 10 0 1 {name=l52 lab=fbn_5_}
C {devices/lab_pin.sym} 8012 10 0 0 {name=l53 lab=clknet_2_0__leaf_net9_regs}
C {devices/lab_pin.sym} 8012 30 0 0 {name=l54 lab=_029_}
C {devices/lab_pin.sym} 8012 50 0 0 {name=l55 lab=net27}
C {devices/lab_pin.sym} 8192 10 0 1 {name=l56 lab=fbn_6_}
C {devices/lab_pin.sym} 212 150 0 0 {name=l57 lab=clknet_2_0__leaf_net9_regs}
C {devices/lab_pin.sym} 212 170 0 0 {name=l58 lab=_030_}
C {devices/lab_pin.sym} 212 190 0 0 {name=l59 lab=net27}
C {devices/lab_pin.sym} 392 150 0 1 {name=l60 lab=fbn_7_}
C {devices/lab_pin.sym} 812 150 0 0 {name=l61 lab=clknet_2_0__leaf_net9_regs}
C {devices/lab_pin.sym} 812 170 0 0 {name=l62 lab=_031_}
C {devices/lab_pin.sym} 812 190 0 0 {name=l63 lab=net27}
C {devices/lab_pin.sym} 992 150 0 1 {name=l64 lab=fbn_8_}
C {devices/lab_pin.sym} 1412 150 0 0 {name=l65 lab=clknet_2_0__leaf_net9_regs}
C {devices/lab_pin.sym} 1412 170 0 0 {name=l66 lab=_032_}
C {devices/lab_pin.sym} 1412 190 0 0 {name=l67 lab=net27}
C {devices/lab_pin.sym} 1592 150 0 1 {name=l68 lab=fbn_9_}
C {devices/lab_pin.sym} 2012 150 0 0 {name=l69 lab=clknet_2_2__leaf_clk_regs}
C {devices/lab_pin.sym} 2012 170 0 0 {name=l70 lab=_001_}
C {devices/lab_pin.sym} 2012 190 0 0 {name=l71 lab=net33}
C {devices/lab_pin.sym} 2192 150 0 1 {name=l72 lab=rc_0_}
C {devices/lab_pin.sym} 2612 150 0 0 {name=l73 lab=clknet_2_2__leaf_clk_regs}
C {devices/lab_pin.sym} 2612 170 0 0 {name=l74 lab=_002_}
C {devices/lab_pin.sym} 2612 190 0 0 {name=l75 lab=net33}
C {devices/lab_pin.sym} 2792 150 0 1 {name=l76 lab=rc_1_}
C {devices/lab_pin.sym} 3212 150 0 0 {name=l77 lab=clknet_2_2__leaf_clk_regs}
C {devices/lab_pin.sym} 3212 170 0 0 {name=l78 lab=_003_}
C {devices/lab_pin.sym} 3212 190 0 0 {name=l79 lab=net33}
C {devices/lab_pin.sym} 3392 150 0 1 {name=l80 lab=rc_2_}
C {devices/lab_pin.sym} 3812 150 0 0 {name=l81 lab=clknet_2_3__leaf_clk_regs}
C {devices/lab_pin.sym} 3812 170 0 0 {name=l82 lab=_004_}
C {devices/lab_pin.sym} 3812 190 0 0 {name=l83 lab=net33}
C {devices/lab_pin.sym} 3992 150 0 1 {name=l84 lab=rc_3_}
C {devices/lab_pin.sym} 4412 150 0 0 {name=l85 lab=clknet_2_3__leaf_clk_regs}
C {devices/lab_pin.sym} 4412 170 0 0 {name=l86 lab=_005_}
C {devices/lab_pin.sym} 4412 190 0 0 {name=l87 lab=net49}
C {devices/lab_pin.sym} 4592 150 0 1 {name=l88 lab=rc_4_}
C {devices/lab_pin.sym} 5012 150 0 0 {name=l89 lab=clknet_2_3__leaf_clk_regs}
C {devices/lab_pin.sym} 5012 170 0 0 {name=l90 lab=_006_}
C {devices/lab_pin.sym} 5012 190 0 0 {name=l91 lab=net33}
C {devices/lab_pin.sym} 5192 150 0 1 {name=l92 lab=rc_5_}
C {devices/lab_pin.sym} 5612 150 0 0 {name=l93 lab=clknet_2_1__leaf_clk_regs}
C {devices/lab_pin.sym} 5612 170 0 0 {name=l94 lab=_007_}
C {devices/lab_pin.sym} 5612 190 0 0 {name=l95 lab=net33}
C {devices/lab_pin.sym} 5792 150 0 1 {name=l96 lab=rc_6_}
C {devices/lab_pin.sym} 6212 150 0 0 {name=l97 lab=clknet_2_1__leaf_clk_regs}
C {devices/lab_pin.sym} 6212 170 0 0 {name=l98 lab=_008_}
C {devices/lab_pin.sym} 6212 190 0 0 {name=l99 lab=net49}
C {devices/lab_pin.sym} 6392 150 0 1 {name=l100 lab=rc_7_}
C {devices/lab_pin.sym} 6812 150 0 0 {name=l101 lab=clknet_2_0__leaf_clk_regs}
C {devices/lab_pin.sym} 6812 170 0 0 {name=l102 lab=_000_}
C {devices/lab_pin.sym} 6812 190 0 0 {name=l103 lab=net32}
C {devices/lab_pin.sym} 6992 150 0 1 {name=l104 lab=flush}
C {devices/lab_pin.sym} 7412 150 0 0 {name=l105 lab=net39}
C {devices/lab_pin.sym} 7412 170 0 0 {name=l106 lab=net30}
C {devices/lab_pin.sym} 7412 190 0 0 {name=l107 lab=net32}
C {devices/lab_pin.sym} 7592 150 0 1 {name=l108 lab=fb_en}
C {devices/lab_pin.sym} 8012 150 0 0 {name=l109 lab=clknet_2_2__leaf_clk_regs}
C {devices/lab_pin.sym} 8012 170 0 0 {name=l110 lab=net36}
C {devices/lab_pin.sym} 8012 190 0 0 {name=l111 lab=net3}
C {devices/lab_pin.sym} 8192 150 0 1 {name=l112 lab=rs_r_0_}
C {devices/lab_pin.sym} 212 290 0 0 {name=l113 lab=clknet_2_2__leaf_clk_regs}
C {devices/lab_pin.sym} 212 310 0 0 {name=l114 lab=net56}
C {devices/lab_pin.sym} 212 330 0 0 {name=l115 lab=net3}
C {devices/lab_pin.sym} 392 290 0 1 {name=l116 lab=rs_r_1_}
C {devices/lab_pin.sym} 812 290 0 0 {name=l117 lab=clknet_2_3__leaf_net9_regs}
C {devices/lab_pin.sym} 812 310 0 0 {name=l118 lab=u_sy_win_q_0_}
C {devices/lab_pin.sym} 812 330 0 0 {name=l119 lab=net28}
C {devices/lab_pin.sym} 992 290 0 1 {name=l120 lab=win_d}
C {devices/lab_pin.sym} 1412 290 0 0 {name=l121 lab=clknet_2_1__leaf_net9_regs}
C {devices/lab_pin.sym} 1412 310 0 0 {name=l122 lab=_012_}
C {devices/lab_pin.sym} 1412 330 0 0 {name=l123 lab=net29}
C {devices/lab_pin.sym} 1592 290 0 1 {name=l124 lab=mon_0_}
C {devices/lab_pin.sym} 2012 290 0 0 {name=l125 lab=clknet_2_1__leaf_net9_regs}
C {devices/lab_pin.sym} 2012 310 0 0 {name=l126 lab=_013_}
C {devices/lab_pin.sym} 2012 330 0 0 {name=l127 lab=net29}
C {devices/lab_pin.sym} 2192 290 0 1 {name=l128 lab=mon_1_}
C {devices/lab_pin.sym} 2612 290 0 0 {name=l129 lab=clknet_2_1__leaf_net9_regs}
C {devices/lab_pin.sym} 2612 310 0 0 {name=l130 lab=_014_}
C {devices/lab_pin.sym} 2612 330 0 0 {name=l131 lab=net29}
C {devices/lab_pin.sym} 2792 290 0 1 {name=l132 lab=mon_2_}
C {devices/lab_pin.sym} 3212 290 0 0 {name=l133 lab=clknet_2_2__leaf_net9_regs}
C {devices/lab_pin.sym} 3212 310 0 0 {name=l134 lab=net37}
C {devices/lab_pin.sym} 3212 330 0 0 {name=l135 lab=net3}
C {devices/lab_pin.sym} 3392 290 0 1 {name=l136 lab=rs_d_0_}
C {devices/lab_pin.sym} 3812 290 0 0 {name=l137 lab=clknet_2_2__leaf_net9_regs}
C {devices/lab_pin.sym} 3812 310 0 0 {name=l138 lab=net54}
C {devices/lab_pin.sym} 3812 330 0 0 {name=l139 lab=net3}
C {devices/lab_pin.sym} 3992 290 0 1 {name=l140 lab=net14}
C {devices/lab_pin.sym} 4412 290 0 0 {name=l141 lab=clknet_1_0__leaf_vco}
C {devices/lab_pin.sym} 4412 310 0 0 {name=l142 lab=_009_}
C {devices/lab_pin.sym} 4412 330 0 0 {name=l143 lab=net45}
C {devices/lab_pin.sym} 4592 290 0 1 {name=l144 lab=pre_0_}
C {devices/lab_pin.sym} 5012 290 0 0 {name=l145 lab=clknet_1_0__leaf_vco}
C {devices/lab_pin.sym} 5012 310 0 0 {name=l146 lab=_010_}
C {devices/lab_pin.sym} 5012 330 0 0 {name=l147 lab=net45}
C {devices/lab_pin.sym} 5192 290 0 1 {name=l148 lab=pre_1_}
C {devices/lab_pin.sym} 5612 290 0 0 {name=l149 lab=clknet_1_0__leaf_vco}
C {devices/lab_pin.sym} 5612 310 0 0 {name=l150 lab=_011_}
C {devices/lab_pin.sym} 5612 330 0 0 {name=l151 lab=net45}
C {devices/lab_pin.sym} 5792 290 0 1 {name=l152 lab=pre_2_}
C {devices/lab_pin.sym} 6212 290 0 0 {name=l153 lab=clknet_1_1__leaf_vco}
C {devices/lab_pin.sym} 6212 310 0 0 {name=l154 lab=net38}
C {devices/lab_pin.sym} 6212 330 0 0 {name=l155 lab=net3}
C {devices/lab_pin.sym} 6392 290 0 1 {name=l156 lab=rs_vco_0_}
C {devices/lab_pin.sym} 6812 290 0 0 {name=l157 lab=clknet_1_1__leaf_vco}
C {devices/lab_pin.sym} 6812 310 0 0 {name=l158 lab=net57}
C {devices/lab_pin.sym} 6812 330 0 0 {name=l159 lab=net3}
C {devices/lab_pin.sym} 6992 290 0 1 {name=l160 lab=rs_vco_1_}
C {devices/lab_pin.sym} 7412 290 0 0 {name=l161 lab=clknet_2_0__leaf_net9_regs}
C {devices/lab_pin.sym} 7412 310 0 0 {name=l162 lab=net53}
C {devices/lab_pin.sym} 7412 330 0 0 {name=l163 lab=net29}
C {devices/lab_pin.sym} 7592 290 0 1 {name=l164 lab=net10}
C {devices/lab_pin.sym} 8012 290 0 0 {name=l165 lab=clknet_2_1__leaf_net9_regs}
C {devices/lab_pin.sym} 8012 310 0 0 {name=l166 lab=net30}
C {devices/lab_pin.sym} 8012 330 0 0 {name=l167 lab=net29}
C {devices/lab_pin.sym} 8192 290 0 1 {name=l168 lab=u_sy_den_meta_0_}
C {devices/lab_pin.sym} 212 430 0 0 {name=l169 lab=clknet_2_3__leaf_net9_regs}
C {devices/lab_pin.sym} 212 450 0 0 {name=l170 lab=net55}
C {devices/lab_pin.sym} 212 470 0 0 {name=l171 lab=net42}
C {devices/lab_pin.sym} 392 430 0 1 {name=l172 lab=u_sy_win_q_0_}
C {devices/lab_pin.sym} 812 430 0 0 {name=l173 lab=clknet_2_3__leaf_net9_regs}
C {devices/lab_pin.sym} 812 450 0 0 {name=l174 lab=u_sy_win_d_0_}
C {devices/lab_pin.sym} 812 470 0 0 {name=l175 lab=net42}
C {devices/lab_pin.sym} 992 430 0 1 {name=l176 lab=u_sy_win_meta_0_}
C {devices/lab_pin.sym} 1412 430 0 0 {name=l177 lab=clknet_2_3__leaf_clk_regs}
C {devices/lab_pin.sym} 1412 450 0 0 {name=l178 lab=net58}
C {devices/lab_pin.sym} 1412 470 0 0 {name=l179 lab=net49}
C {devices/lab_pin.sym} 1592 430 0 1 {name=l180 lab=u_sy_den_d_0_}
C {devices/lab_pin.sym} 2012 430 0 0 {name=l181 lab=clknet_2_3__leaf_clk_regs}
C {devices/lab_pin.sym} 2012 450 0 0 {name=l182 lab=u_sy_run_d_0_}
C {devices/lab_pin.sym} 2012 470 0 0 {name=l183 lab=net49}
C {devices/lab_pin.sym} 2192 430 0 1 {name=l184 lab=u_sy_run_meta_0_}
C {devices/lab_pin.sym} 2612 430 0 0 {name=l185 lab=clknet_2_0__leaf_clk_regs}
C {devices/lab_pin.sym} 2612 450 0 0 {name=l186 lab=net52}
C {devices/lab_pin.sym} 2612 470 0 0 {name=l187 lab=net32}
C {devices/lab_pin.sym} 2792 430 0 1 {name=l188 lab=u_sy_ok_q_0_}
C {devices/lab_pin.sym} 3212 430 0 0 {name=l189 lab=clknet_2_0__leaf_clk_regs}
C {devices/lab_pin.sym} 3212 450 0 0 {name=l190 lab=u_sy_ok_d_0_}
C {devices/lab_pin.sym} 3212 470 0 0 {name=l191 lab=net32}
C {devices/lab_pin.sym} 3392 430 0 1 {name=l192 lab=u_sy_ok_meta_0_}
C {devices/lab_pin.sym} 282 730 0 1 {name=l193 lab=net36}
C {devices/lab_pin.sym} 282 770 0 1 {name=l194 lab=nc__219__36_LO}
C {devices/lab_pin.sym} 882 730 0 1 {name=l195 lab=net37}
C {devices/lab_pin.sym} 882 770 0 1 {name=l196 lab=nc__225__37_LO}
C {devices/lab_pin.sym} 1482 730 0 1 {name=l197 lab=net38}
C {devices/lab_pin.sym} 1482 770 0 1 {name=l198 lab=nc__230__38_LO}
C {devices/lab_pin.sym} 2082 730 0 1 {name=l199 lab=nc_tt_pll_glue_HI}
C {devices/lab_pin.sym} 2082 770 0 1 {name=l200 lab=uo_out[6]}
C {devices/lab_pin.sym} 2682 730 0 1 {name=l201 lab=nc_tt_pll_glue_35_HI}
C {devices/lab_pin.sym} 2682 770 0 1 {name=l202 lab=uo_out[7]}
C {devices/lab_pin.sym} 212 1040 0 0 {name=l203 lab=net8}
C {devices/lab_pin.sym} 292 1040 0 1 {name=l204 lab=net13}
C {devices/lab_pin.sym} 812 1040 0 0 {name=l205 lab=net5}
C {devices/lab_pin.sym} 892 1040 0 1 {name=l206 lab=net17}
C {devices/lab_pin.sym} 1412 1040 0 0 {name=l207 lab=clknet_1_0__leaf_net15}
C {devices/lab_pin.sym} 1492 1040 0 1 {name=l208 lab=net19}
C {devices/lab_pin.sym} 2012 1040 0 0 {name=l209 lab=clknet_1_1__leaf_net9}
C {devices/lab_pin.sym} 2092 1040 0 1 {name=l210 lab=net20}
C {devices/lab_pin.sym} 2612 1040 0 0 {name=l211 lab=mon_2_}
C {devices/lab_pin.sym} 2692 1040 0 1 {name=l212 lab=net21}
C {devices/lab_pin.sym} 3212 1040 0 0 {name=l213 lab=lock}
C {devices/lab_pin.sym} 3292 1040 0 1 {name=l214 lab=net22}
C {devices/lab_pin.sym} 3812 1040 0 0 {name=l215 lab=clknet_1_0__leaf_net16}
C {devices/lab_pin.sym} 3892 1040 0 1 {name=l216 lab=net23}
C {devices/lab_pin.sym} 4412 1040 0 0 {name=l217 lab=net30}
C {devices/lab_pin.sym} 4492 1040 0 1 {name=l218 lab=net24}
C {devices/lab_pin.sym} 5012 1040 0 0 {name=l219 lab=_055_}
C {devices/lab_pin.sym} 5092 1040 0 1 {name=l220 lab=net26}
C {devices/lab_pin.sym} 5612 1040 0 0 {name=l221 lab=net29}
C {devices/lab_pin.sym} 5692 1040 0 1 {name=l222 lab=net27}
C {devices/lab_pin.sym} 6212 1040 0 0 {name=l223 lab=net29}
C {devices/lab_pin.sym} 6292 1040 0 1 {name=l224 lab=net28}
C {devices/lab_pin.sym} 6812 1040 0 0 {name=l225 lab=net40}
C {devices/lab_pin.sym} 6892 1040 0 1 {name=l226 lab=net29}
C {devices/lab_pin.sym} 7412 1040 0 0 {name=l227 lab=net31}
C {devices/lab_pin.sym} 7492 1040 0 1 {name=l228 lab=net30}
C {devices/lab_pin.sym} 8012 1040 0 0 {name=l229 lab=u_sy_den_d_0_}
C {devices/lab_pin.sym} 8092 1040 0 1 {name=l230 lab=net31}
C {devices/lab_pin.sym} 212 1160 0 0 {name=l231 lab=net34}
C {devices/lab_pin.sym} 292 1160 0 1 {name=l232 lab=net32}
C {devices/lab_pin.sym} 812 1160 0 0 {name=l233 lab=net34}
C {devices/lab_pin.sym} 892 1160 0 1 {name=l234 lab=net33}
C {devices/lab_pin.sym} 1412 1160 0 0 {name=l235 lab=net48}
C {devices/lab_pin.sym} 1492 1160 0 1 {name=l236 lab=net34}
C {devices/lab_pin.sym} 2012 1160 0 0 {name=l237 lab=ena}
C {devices/lab_pin.sym} 2092 1160 0 1 {name=l238 lab=net1}
C {devices/lab_pin.sym} 2612 1160 0 0 {name=l239 lab=fb_tick}
C {devices/lab_pin.sym} 2692 1160 0 1 {name=l240 lab=net2}
C {devices/lab_pin.sym} 3212 1160 0 0 {name=l241 lab=rst_n}
C {devices/lab_pin.sym} 3292 1160 0 1 {name=l242 lab=net3}
C {devices/lab_pin.sym} 3812 1160 0 0 {name=l243 lab=ui_in[0]}
C {devices/lab_pin.sym} 3892 1160 0 1 {name=l244 lab=net4}
C {devices/lab_pin.sym} 4412 1160 0 0 {name=l245 lab=ui_in[1]}
C {devices/lab_pin.sym} 4492 1160 0 1 {name=l246 lab=net5}
C {devices/lab_pin.sym} 5012 1160 0 0 {name=l247 lab=ui_in[2]}
C {devices/lab_pin.sym} 5092 1160 0 1 {name=l248 lab=net6}
C {devices/lab_pin.sym} 5612 1160 0 0 {name=l249 lab=ui_in[3]}
C {devices/lab_pin.sym} 5692 1160 0 1 {name=l250 lab=net7}
C {devices/lab_pin.sym} 6212 1160 0 0 {name=l251 lab=ui_in[4]}
C {devices/lab_pin.sym} 6292 1160 0 1 {name=l252 lab=net8}
C {devices/lab_pin.sym} 6812 1160 0 0 {name=l253 lab=clknet_1_0__leaf_net9}
C {devices/lab_pin.sym} 6892 1160 0 1 {name=l254 lab=dclk}
C {devices/lab_pin.sym} 7412 1160 0 0 {name=l255 lab=net10}
C {devices/lab_pin.sym} 7492 1160 0 1 {name=l256 lab=den}
C {devices/lab_pin.sym} 8012 1160 0 0 {name=l257 lab=net11}
C {devices/lab_pin.sym} 8092 1160 0 1 {name=l258 lab=div[0]}
C {devices/lab_pin.sym} 212 1280 0 0 {name=l259 lab=net12}
C {devices/lab_pin.sym} 292 1280 0 1 {name=l260 lab=div[1]}
C {devices/lab_pin.sym} 812 1280 0 0 {name=l261 lab=net13}
C {devices/lab_pin.sym} 892 1280 0 1 {name=l262 lab=div[2]}
C {devices/lab_pin.sym} 1412 1280 0 0 {name=l263 lab=net27}
C {devices/lab_pin.sym} 1492 1280 0 1 {name=l264 lab=drst_n}
C {devices/lab_pin.sym} 2012 1280 0 0 {name=l265 lab=clknet_1_1__leaf_net15}
C {devices/lab_pin.sym} 2092 1280 0 1 {name=l266 lab=fb_pfd}
C {devices/lab_pin.sym} 2612 1280 0 0 {name=l267 lab=clknet_1_1__leaf_net16}
C {devices/lab_pin.sym} 2692 1280 0 1 {name=l268 lab=ref_pfd}
C {devices/lab_pin.sym} 3212 1280 0 0 {name=l269 lab=net17}
C {devices/lab_pin.sym} 3292 1280 0 1 {name=l270 lab=tap_en}
C {devices/lab_pin.sym} 3812 1280 0 0 {name=l271 lab=net18}
C {devices/lab_pin.sym} 3892 1280 0 1 {name=l272 lab=tap_en_n}
C {devices/lab_pin.sym} 4412 1280 0 0 {name=l273 lab=net19}
C {devices/lab_pin.sym} 4492 1280 0 1 {name=l274 lab=uo_out[0]}
C {devices/lab_pin.sym} 5012 1280 0 0 {name=l275 lab=net20}
C {devices/lab_pin.sym} 5092 1280 0 1 {name=l276 lab=uo_out[1]}
C {devices/lab_pin.sym} 5612 1280 0 0 {name=l277 lab=net21}
C {devices/lab_pin.sym} 5692 1280 0 1 {name=l278 lab=uo_out[2]}
C {devices/lab_pin.sym} 6212 1280 0 0 {name=l279 lab=net22}
C {devices/lab_pin.sym} 6292 1280 0 1 {name=l280 lab=uo_out[3]}
C {devices/lab_pin.sym} 6812 1280 0 0 {name=l281 lab=net23}
C {devices/lab_pin.sym} 6892 1280 0 1 {name=l282 lab=uo_out[4]}
C {devices/lab_pin.sym} 7412 1280 0 0 {name=l283 lab=net24}
C {devices/lab_pin.sym} 7492 1280 0 1 {name=l284 lab=uo_out[5]}
C {devices/lab_pin.sym} 8012 1280 0 0 {name=l285 lab=clknet_2_3__leaf_clk_regs}
C {devices/lab_pin.sym} 8092 1280 0 1 {name=l286 lab=nc_clkload2_Y}
C {devices/lab_pin.sym} 212 1400 0 0 {name=l287 lab=net41}
C {devices/lab_pin.sym} 292 1400 0 1 {name=l288 lab=net40}
C {devices/lab_pin.sym} 812 1400 0 0 {name=l289 lab=net51}
C {devices/lab_pin.sym} 892 1400 0 1 {name=l290 lab=net41}
C {devices/lab_pin.sym} 1412 1400 0 0 {name=l291 lab=net40}
C {devices/lab_pin.sym} 1492 1400 0 1 {name=l292 lab=net42}
C {devices/lab_pin.sym} 2012 1400 0 0 {name=l293 lab=net47}
C {devices/lab_pin.sym} 2092 1400 0 1 {name=l294 lab=net43}
C {devices/lab_pin.sym} 2612 1400 0 0 {name=l295 lab=net46}
C {devices/lab_pin.sym} 2692 1400 0 1 {name=l296 lab=net44}
C {devices/lab_pin.sym} 3212 1400 0 0 {name=l297 lab=net43}
C {devices/lab_pin.sym} 3292 1400 0 1 {name=l298 lab=net45}
C {devices/lab_pin.sym} 3812 1400 0 0 {name=l299 lab=rs_vco_1_}
C {devices/lab_pin.sym} 3892 1400 0 1 {name=l300 lab=net46}
C {devices/lab_pin.sym} 4412 1400 0 0 {name=l301 lab=net44}
C {devices/lab_pin.sym} 4492 1400 0 1 {name=l302 lab=net47}
C {devices/lab_pin.sym} 5012 1400 0 0 {name=l303 lab=net50}
C {devices/lab_pin.sym} 5092 1400 0 1 {name=l304 lab=net48}
C {devices/lab_pin.sym} 5612 1400 0 0 {name=l305 lab=net34}
C {devices/lab_pin.sym} 5692 1400 0 1 {name=l306 lab=net49}
C {devices/lab_pin.sym} 6212 1400 0 0 {name=l307 lab=rs_r_1_}
C {devices/lab_pin.sym} 6292 1400 0 1 {name=l308 lab=net50}
C {devices/lab_pin.sym} 6812 1400 0 0 {name=l309 lab=net14}
C {devices/lab_pin.sym} 6892 1400 0 1 {name=l310 lab=net51}
C {devices/lab_pin.sym} 7412 1400 0 0 {name=l311 lab=u_sy_ok_meta_0_}
C {devices/lab_pin.sym} 7492 1400 0 1 {name=l312 lab=net52}
C {devices/lab_pin.sym} 8012 1400 0 0 {name=l313 lab=u_sy_den_meta_0_}
C {devices/lab_pin.sym} 8092 1400 0 1 {name=l314 lab=net53}
C {devices/lab_pin.sym} 212 1520 0 0 {name=l315 lab=rs_d_0_}
C {devices/lab_pin.sym} 292 1520 0 1 {name=l316 lab=net54}
C {devices/lab_pin.sym} 812 1520 0 0 {name=l317 lab=u_sy_win_meta_0_}
C {devices/lab_pin.sym} 892 1520 0 1 {name=l318 lab=net55}
C {devices/lab_pin.sym} 1412 1520 0 0 {name=l319 lab=rs_r_0_}
C {devices/lab_pin.sym} 1492 1520 0 1 {name=l320 lab=net56}
C {devices/lab_pin.sym} 2012 1520 0 0 {name=l321 lab=rs_vco_0_}
C {devices/lab_pin.sym} 2092 1520 0 1 {name=l322 lab=net57}
C {devices/lab_pin.sym} 2612 1520 0 0 {name=l323 lab=u_sy_run_meta_0_}
C {devices/lab_pin.sym} 2692 1520 0 1 {name=l324 lab=net58}
C {devices/lab_pin.sym} 3212 1520 0 0 {name=l325 lab=_076_}
C {devices/lab_pin.sym} 3292 1520 0 1 {name=l326 lab=net25}
C {devices/lab_pin.sym} 3812 1520 0 0 {name=l327 lab=clknet_2_0__leaf_clk_regs}
C {devices/lab_pin.sym} 3892 1520 0 1 {name=l328 lab=nc_clkload0_X}
C {devices/lab_pin.sym} 4412 1520 0 0 {name=l329 lab=clknet_2_2__leaf_clk_regs}
C {devices/lab_pin.sym} 4492 1520 0 1 {name=l330 lab=nc_clkload1_X}
C {devices/lab_pin.sym} 5012 1520 0 0 {name=l331 lab=clknet_1_1__leaf_vco}
C {devices/lab_pin.sym} 5092 1520 0 1 {name=l332 lab=nc_clkload3_X}
C {devices/lab_pin.sym} 5612 1520 0 0 {name=l333 lab=clknet_2_1__leaf_net9_regs}
C {devices/lab_pin.sym} 5692 1520 0 1 {name=l334 lab=nc_clkload4_X}
C {devices/lab_pin.sym} 6212 1520 0 0 {name=l335 lab=clknet_2_2__leaf_net9_regs}
C {devices/lab_pin.sym} 6292 1520 0 1 {name=l336 lab=nc_clkload5_X}
C {devices/lab_pin.sym} 6812 1520 0 0 {name=l337 lab=clknet_2_3__leaf_net9_regs}
C {devices/lab_pin.sym} 6892 1520 0 1 {name=l338 lab=nc_clkload6_X}
C {devices/lab_pin.sym} 7412 1520 0 0 {name=l339 lab=pre_2_}
C {devices/lab_pin.sym} 7492 1520 0 1 {name=l340 lab=net9}
C {devices/lab_pin.sym} 8012 1520 0 0 {name=l341 lab=delaynet_1_clk}
C {devices/lab_pin.sym} 8092 1520 0 1 {name=l342 lab=clknet_0_clk}
C {devices/lab_pin.sym} 212 1640 0 0 {name=l343 lab=clk_regs}
C {devices/lab_pin.sym} 292 1640 0 1 {name=l344 lab=clknet_0_clk_regs}
C {devices/lab_pin.sym} 812 1640 0 0 {name=l345 lab=net9}
C {devices/lab_pin.sym} 892 1640 0 1 {name=l346 lab=clknet_0_net9}
C {devices/lab_pin.sym} 1412 1640 0 0 {name=l347 lab=net9_regs}
C {devices/lab_pin.sym} 1492 1640 0 1 {name=l348 lab=clknet_0_net9_regs}
C {devices/lab_pin.sym} 2012 1640 0 0 {name=l349 lab=net15}
C {devices/lab_pin.sym} 2092 1640 0 1 {name=l350 lab=clknet_0_net15}
C {devices/lab_pin.sym} 2612 1640 0 0 {name=l351 lab=net16}
C {devices/lab_pin.sym} 2692 1640 0 1 {name=l352 lab=clknet_0_net16}
C {devices/lab_pin.sym} 3212 1640 0 0 {name=l353 lab=vco}
C {devices/lab_pin.sym} 3292 1640 0 1 {name=l354 lab=clknet_0_vco}
C {devices/lab_pin.sym} 3812 1640 0 0 {name=l355 lab=clknet_0_clk}
C {devices/lab_pin.sym} 3892 1640 0 1 {name=l356 lab=clknet_1_0__leaf_clk}
C {devices/lab_pin.sym} 4412 1640 0 0 {name=l357 lab=clknet_0_net9}
C {devices/lab_pin.sym} 4492 1640 0 1 {name=l358 lab=clknet_1_0__leaf_net9}
C {devices/lab_pin.sym} 5012 1640 0 0 {name=l359 lab=clknet_0_net15}
C {devices/lab_pin.sym} 5092 1640 0 1 {name=l360 lab=clknet_1_0__leaf_net15}
C {devices/lab_pin.sym} 5612 1640 0 0 {name=l361 lab=clknet_0_net16}
C {devices/lab_pin.sym} 5692 1640 0 1 {name=l362 lab=clknet_1_0__leaf_net16}
C {devices/lab_pin.sym} 6212 1640 0 0 {name=l363 lab=clknet_0_vco}
C {devices/lab_pin.sym} 6292 1640 0 1 {name=l364 lab=clknet_1_0__leaf_vco}
C {devices/lab_pin.sym} 6812 1640 0 0 {name=l365 lab=clknet_0_net9}
C {devices/lab_pin.sym} 6892 1640 0 1 {name=l366 lab=clknet_1_1__leaf_net9}
C {devices/lab_pin.sym} 7412 1640 0 0 {name=l367 lab=clknet_0_net15}
C {devices/lab_pin.sym} 7492 1640 0 1 {name=l368 lab=clknet_1_1__leaf_net15}
C {devices/lab_pin.sym} 8012 1640 0 0 {name=l369 lab=clknet_0_net16}
C {devices/lab_pin.sym} 8092 1640 0 1 {name=l370 lab=clknet_1_1__leaf_net16}
C {devices/lab_pin.sym} 212 1760 0 0 {name=l371 lab=clknet_0_vco}
C {devices/lab_pin.sym} 292 1760 0 1 {name=l372 lab=clknet_1_1__leaf_vco}
C {devices/lab_pin.sym} 812 1760 0 0 {name=l373 lab=clknet_0_clk_regs}
C {devices/lab_pin.sym} 892 1760 0 1 {name=l374 lab=clknet_2_0__leaf_clk_regs}
C {devices/lab_pin.sym} 1412 1760 0 0 {name=l375 lab=clknet_0_net9_regs}
C {devices/lab_pin.sym} 1492 1760 0 1 {name=l376 lab=clknet_2_0__leaf_net9_regs}
C {devices/lab_pin.sym} 2012 1760 0 0 {name=l377 lab=clknet_0_clk_regs}
C {devices/lab_pin.sym} 2092 1760 0 1 {name=l378 lab=clknet_2_1__leaf_clk_regs}
C {devices/lab_pin.sym} 2612 1760 0 0 {name=l379 lab=clknet_0_net9_regs}
C {devices/lab_pin.sym} 2692 1760 0 1 {name=l380 lab=clknet_2_1__leaf_net9_regs}
C {devices/lab_pin.sym} 3212 1760 0 0 {name=l381 lab=clknet_0_clk_regs}
C {devices/lab_pin.sym} 3292 1760 0 1 {name=l382 lab=clknet_2_2__leaf_clk_regs}
C {devices/lab_pin.sym} 3812 1760 0 0 {name=l383 lab=clknet_0_net9_regs}
C {devices/lab_pin.sym} 3892 1760 0 1 {name=l384 lab=clknet_2_2__leaf_net9_regs}
C {devices/lab_pin.sym} 4412 1760 0 0 {name=l385 lab=clknet_0_clk_regs}
C {devices/lab_pin.sym} 4492 1760 0 1 {name=l386 lab=clknet_2_3__leaf_clk_regs}
C {devices/lab_pin.sym} 5012 1760 0 0 {name=l387 lab=clknet_0_net9_regs}
C {devices/lab_pin.sym} 5092 1760 0 1 {name=l388 lab=clknet_2_3__leaf_net9_regs}
C {devices/lab_pin.sym} 5612 1760 0 0 {name=l389 lab=clk}
C {devices/lab_pin.sym} 5692 1760 0 1 {name=l390 lab=clk_regs}
C {devices/lab_pin.sym} 6212 1760 0 0 {name=l391 lab=net9}
C {devices/lab_pin.sym} 6292 1760 0 1 {name=l392 lab=net9_regs}
C {devices/lab_pin.sym} 6812 1760 0 0 {name=l393 lab=clk}
C {devices/lab_pin.sym} 6892 1760 0 1 {name=l394 lab=delaynet_0_clk}
C {devices/lab_pin.sym} 7412 1760 0 0 {name=l395 lab=delaynet_0_clk}
C {devices/lab_pin.sym} 7492 1760 0 1 {name=l396 lab=delaynet_1_clk}
C {devices/lab_pin.sym} 212 2030 0 0 {name=l397 lab=rc_4_}
C {devices/lab_pin.sym} 212 2070 0 0 {name=l398 lab=_039_}
C {devices/lab_pin.sym} 212 2110 0 0 {name=l399 lab=rc_5_}
C {devices/lab_pin.sym} 372 2070 0 1 {name=l400 lab=_041_}
C {devices/lab_pin.sym} 812 2030 0 0 {name=l401 lab=good}
C {devices/lab_pin.sym} 812 2070 0 0 {name=l402 lab=_047_}
C {devices/lab_pin.sym} 812 2110 0 0 {name=l403 lab=lock}
C {devices/lab_pin.sym} 972 2070 0 1 {name=l404 lab=_050_}
C {devices/lab_pin.sym} 1412 2030 0 0 {name=l405 lab=_087_}
C {devices/lab_pin.sym} 1412 2070 0 0 {name=l406 lab=net26}
C {devices/lab_pin.sym} 1412 2110 0 0 {name=l407 lab=_069_}
C {devices/lab_pin.sym} 1572 2070 0 1 {name=l408 lab=_070_}
C {devices/lab_pin.sym} 2012 2030 0 0 {name=l409 lab=fbn_3_}
C {devices/lab_pin.sym} 2012 2070 0 0 {name=l410 lab=_073_}
C {devices/lab_pin.sym} 2012 2110 0 0 {name=l411 lab=fbn_4_}
C {devices/lab_pin.sym} 2172 2070 0 1 {name=l412 lab=_075_}
C {devices/lab_pin.sym} 2612 2030 0 0 {name=l413 lab=rc_0_}
C {devices/lab_pin.sym} 2612 2070 0 0 {name=l414 lab=rc_1_}
C {devices/lab_pin.sym} 2612 2110 0 0 {name=l415 lab=_035_}
C {devices/lab_pin.sym} 2772 2070 0 1 {name=l416 lab=_002_}
C {devices/lab_pin.sym} 3212 2030 0 0 {name=l417 lab=rc_0_}
C {devices/lab_pin.sym} 3212 2070 0 0 {name=l418 lab=rc_1_}
C {devices/lab_pin.sym} 3212 2110 0 0 {name=l419 lab=rc_2_}
C {devices/lab_pin.sym} 3372 2070 0 1 {name=l420 lab=_036_}
C {devices/lab_pin.sym} 3812 2030 0 0 {name=l421 lab=rc_4_}
C {devices/lab_pin.sym} 3812 2070 0 0 {name=l422 lab=_039_}
C {devices/lab_pin.sym} 3812 2110 0 0 {name=l423 lab=_082_}
C {devices/lab_pin.sym} 3972 2070 0 1 {name=l424 lab=_040_}
C {devices/lab_pin.sym} 4412 2030 0 0 {name=l425 lab=fl_cnt_0_}
C {devices/lab_pin.sym} 4412 2070 0 0 {name=l426 lab=_051_}
C {devices/lab_pin.sym} 4412 2110 0 0 {name=l427 lab=net31}
C {devices/lab_pin.sym} 4572 2070 0 1 {name=l428 lab=_019_}
C {devices/lab_pin.sym} 5012 2030 0 0 {name=l429 lab=fl_cnt_0_}
C {devices/lab_pin.sym} 5012 2070 0 0 {name=l430 lab=fl_cnt_1_}
C {devices/lab_pin.sym} 5012 2110 0 0 {name=l431 lab=fl_cnt_2_}
C {devices/lab_pin.sym} 5172 2070 0 1 {name=l432 lab=_053_}
C {devices/lab_pin.sym} 5612 2030 0 0 {name=l433 lab=fbn_3_}
C {devices/lab_pin.sym} 5612 2070 0 0 {name=l434 lab=_073_}
C {devices/lab_pin.sym} 5612 2110 0 0 {name=l435 lab=_074_}
C {devices/lab_pin.sym} 5772 2070 0 1 {name=l436 lab=_026_}
C {devices/lab_pin.sym} 6212 2030 0 0 {name=l437 lab=_083_}
C {devices/lab_pin.sym} 6212 2070 0 0 {name=l438 lab=_078_}
C {devices/lab_pin.sym} 6212 2110 0 0 {name=l439 lab=_079_}
C {devices/lab_pin.sym} 6372 2070 0 1 {name=l440 lab=_029_}
C {devices/lab_pin.sym} 6812 2030 0 0 {name=l441 lab=u_sy_ok_d_0_}
C {devices/lab_pin.sym} 6812 2070 0 0 {name=l442 lab=net26}
C {devices/lab_pin.sym} 6812 2110 0 0 {name=l443 lab=_062_}
C {devices/lab_pin.sym} 6812 2150 0 0 {name=l444 lab=_065_}
C {devices/lab_pin.sym} 6972 2090 0 1 {name=l445 lab=_022_}
C {devices/lab_pin.sym} 7412 2030 0 0 {name=l446 lab=rc_0_}
C {devices/lab_pin.sym} 7412 2070 0 0 {name=l447 lab=rc_1_}
C {devices/lab_pin.sym} 7412 2110 0 0 {name=l448 lab=rc_2_}
C {devices/lab_pin.sym} 7412 2150 0 0 {name=l449 lab=_082_}
C {devices/lab_pin.sym} 7572 2090 0 1 {name=l450 lab=_037_}
C {devices/lab_pin.sym} 8012 2030 0 0 {name=l451 lab=rc_0_}
C {devices/lab_pin.sym} 8012 2070 0 0 {name=l452 lab=rc_1_}
C {devices/lab_pin.sym} 8012 2110 0 0 {name=l453 lab=rc_2_}
C {devices/lab_pin.sym} 8012 2150 0 0 {name=l454 lab=rc_3_}
C {devices/lab_pin.sym} 8172 2090 0 1 {name=l455 lab=_038_}
C {devices/lab_pin.sym} 212 2290 0 0 {name=l456 lab=rc_6_}
C {devices/lab_pin.sym} 212 2330 0 0 {name=l457 lab=rc_7_}
C {devices/lab_pin.sym} 212 2370 0 0 {name=l458 lab=_042_}
C {devices/lab_pin.sym} 212 2410 0 0 {name=l459 lab=_082_}
C {devices/lab_pin.sym} 372 2350 0 1 {name=l460 lab=_047_}
C {devices/lab_pin.sym} 812 2290 0 0 {name=l461 lab=fbn_6_}
C {devices/lab_pin.sym} 812 2330 0 0 {name=l462 lab=fbn_5_}
C {devices/lab_pin.sym} 812 2370 0 0 {name=l463 lab=net25}
C {devices/lab_pin.sym} 812 2410 0 0 {name=l464 lab=fbn_7_}
C {devices/lab_pin.sym} 972 2350 0 1 {name=l465 lab=_080_}
C {devices/lab_pin.sym} 1412 2290 0 0 {name=l466 lab=net2}
C {devices/lab_pin.sym} 1412 2330 0 0 {name=l467 lab=net26}
C {devices/lab_pin.sym} 1412 2370 0 0 {name=l468 lab=_062_}
C {devices/lab_pin.sym} 1412 2410 0 0 {name=l469 lab=_068_}
C {devices/lab_pin.sym} 1412 2450 0 0 {name=l470 lab=fbn_8_}
C {devices/lab_pin.sym} 1572 2370 0 1 {name=l471 lab=_031_}
C {devices/lab_pin.sym} 2012 2290 0 0 {name=l472 lab=fbn_8_}
C {devices/lab_pin.sym} 2012 2330 0 0 {name=l473 lab=fbn_9_}
C {devices/lab_pin.sym} 2012 2370 0 0 {name=l474 lab=_059_}
C {devices/lab_pin.sym} 2012 2410 0 0 {name=l475 lab=_060_}
C {devices/lab_pin.sym} 2012 2440 0 0 {name=l476 lab=_089_}
C {devices/lab_pin.sym} 2172 2370 0 1 {name=l477 lab=_066_}
C {devices/lab_pin.sym} 2612 2290 0 0 {name=l478 lab=fbn_8_}
C {devices/lab_pin.sym} 2612 2330 0 0 {name=l479 lab=net2}
C {devices/lab_pin.sym} 2612 2370 0 0 {name=l480 lab=_059_}
C {devices/lab_pin.sym} 2612 2410 0 0 {name=l481 lab=_060_}
C {devices/lab_pin.sym} 2612 2440 0 0 {name=l482 lab=fbn_9_}
C {devices/lab_pin.sym} 2772 2370 0 1 {name=l483 lab=_081_}
C {devices/lab_pin.sym} 3212 2290 0 0 {name=l484 lab=fbn_6_}
C {devices/lab_pin.sym} 3212 2330 0 0 {name=l485 lab=fbn_5_}
C {devices/lab_pin.sym} 3212 2370 0 0 {name=l486 lab=_076_}
C {devices/lab_pin.sym} 3212 2410 0 0 {name=l487 lab=_054_}
C {devices/lab_pin.sym} 3212 2450 0 0 {name=l488 lab=_088_}
C {devices/lab_pin.sym} 3372 2370 0 1 {name=l489 lab=_079_}
C {devices/lab_pin.sym} 3812 2290 0 0 {name=l490 lab=_085_}
C {devices/lab_pin.sym} 3812 2330 0 0 {name=l491 lab=_072_}
C {devices/lab_pin.sym} 3812 2370 0 0 {name=l492 lab=_073_}
C {devices/lab_pin.sym} 3812 2410 0 0 {name=l493 lab=_088_}
C {devices/lab_pin.sym} 3812 2450 0 0 {name=l494 lab=_054_}
C {devices/lab_pin.sym} 3972 2370 0 1 {name=l495 lab=_025_}
C {devices/lab_pin.sym} 4412 2290 0 0 {name=l496 lab=net1}
C {devices/lab_pin.sym} 4412 2330 0 0 {name=l497 lab=net4}
C {devices/lab_pin.sym} 4532 2310 0 1 {name=l498 lab=u_sy_run_d_0_}
C {devices/lab_pin.sym} 5012 2290 0 0 {name=l499 lab=_090_}
C {devices/lab_pin.sym} 5012 2330 0 0 {name=l500 lab=_091_}
C {devices/lab_pin.sym} 5132 2310 0 1 {name=l501 lab=_013_}
C {devices/lab_pin.sym} 5612 2290 0 0 {name=l502 lab=_033_}
C {devices/lab_pin.sym} 5612 2330 0 0 {name=l503 lab=_034_}
C {devices/lab_pin.sym} 5732 2310 0 1 {name=l504 lab=_010_}
C {devices/lab_pin.sym} 6212 2290 0 0 {name=l505 lab=rc_6_}
C {devices/lab_pin.sym} 6212 2330 0 0 {name=l506 lab=_042_}
C {devices/lab_pin.sym} 6332 2310 0 1 {name=l507 lab=_044_}
C {devices/lab_pin.sym} 6812 2290 0 0 {name=l508 lab=net26}
C {devices/lab_pin.sym} 6812 2330 0 0 {name=l509 lab=_081_}
C {devices/lab_pin.sym} 6932 2310 0 1 {name=l510 lab=_032_}
C {devices/lab_pin.sym} 7412 2290 0 0 {name=l511 lab=net12}
C {devices/lab_pin.sym} 7412 2330 0 0 {name=l512 lab=net7}
C {devices/lab_pin.sym} 7412 2370 0 0 {name=l513 lab=net6}
C {devices/lab_pin.sym} 7532 2330 0 1 {name=l514 lab=net11}
C {devices/lab_pin.sym} 8012 2290 0 0 {name=l515 lab=rc_5_}
C {devices/lab_pin.sym} 8012 2330 0 0 {name=l516 lab=rc_4_}
C {devices/lab_pin.sym} 8012 2370 0 0 {name=l517 lab=_039_}
C {devices/lab_pin.sym} 8132 2330 0 1 {name=l518 lab=_042_}
C {devices/lab_pin.sym} 212 2550 0 0 {name=l519 lab=rc_6_}
C {devices/lab_pin.sym} 212 2590 0 0 {name=l520 lab=rc_7_}
C {devices/lab_pin.sym} 212 2630 0 0 {name=l521 lab=_042_}
C {devices/lab_pin.sym} 332 2590 0 1 {name=l522 lab=_045_}
C {devices/lab_pin.sym} 812 2550 0 0 {name=l523 lab=fbn_2_}
C {devices/lab_pin.sym} 812 2590 0 0 {name=l524 lab=fbn_1_}
C {devices/lab_pin.sym} 812 2630 0 0 {name=l525 lab=fbn_0_}
C {devices/lab_pin.sym} 932 2590 0 1 {name=l526 lab=_056_}
C {devices/lab_pin.sym} 1412 2550 0 0 {name=l527 lab=net10}
C {devices/lab_pin.sym} 1412 2590 0 0 {name=l528 lab=net2}
C {devices/lab_pin.sym} 1412 2630 0 0 {name=l529 lab=_054_}
C {devices/lab_pin.sym} 1532 2590 0 1 {name=l530 lab=_069_}
C {devices/lab_pin.sym} 2012 2550 0 0 {name=l531 lab=net26}
C {devices/lab_pin.sym} 2012 2590 0 0 {name=l532 lab=_077_}
C {devices/lab_pin.sym} 2012 2630 0 0 {name=l533 lab=_078_}
C {devices/lab_pin.sym} 2132 2590 0 1 {name=l534 lab=_028_}
C {devices/lab_pin.sym} 2612 2550 0 0 {name=l535 lab=_039_}
C {devices/lab_pin.sym} 2612 2590 0 0 {name=l536 lab=net31}
C {devices/lab_pin.sym} 2612 2630 0 0 {name=l537 lab=_038_}
C {devices/lab_pin.sym} 2732 2590 0 1 {name=l538 lab=_004_}
C {devices/lab_pin.sym} 3212 2550 0 0 {name=l539 lab=_042_}
C {devices/lab_pin.sym} 3212 2590 0 0 {name=l540 lab=net31}
C {devices/lab_pin.sym} 3212 2630 0 0 {name=l541 lab=_041_}
C {devices/lab_pin.sym} 3332 2590 0 1 {name=l542 lab=_006_}
C {devices/lab_pin.sym} 3812 2550 0 0 {name=l543 lab=_044_}
C {devices/lab_pin.sym} 3812 2590 0 0 {name=l544 lab=net31}
C {devices/lab_pin.sym} 3812 2630 0 0 {name=l545 lab=_043_}
C {devices/lab_pin.sym} 3932 2590 0 1 {name=l546 lab=_007_}
C {devices/lab_pin.sym} 4412 2550 0 0 {name=l547 lab=_076_}
C {devices/lab_pin.sym} 4412 2590 0 0 {name=l548 lab=_055_}
C {devices/lab_pin.sym} 4412 2630 0 0 {name=l549 lab=_075_}
C {devices/lab_pin.sym} 4532 2590 0 1 {name=l550 lab=_027_}
C {devices/lab_pin.sym} 5012 2550 0 0 {name=l551 lab=rc_0_}
C {devices/lab_pin.sym} 5012 2590 0 0 {name=l552 lab=rc_1_}
C {devices/lab_pin.sym} 5012 2630 0 0 {name=l553 lab=rc_3_}
C {devices/lab_pin.sym} 5012 2670 0 0 {name=l554 lab=rc_2_}
C {devices/lab_pin.sym} 5132 2610 0 1 {name=l555 lab=_039_}
C {devices/lab_pin.sym} 5612 2550 0 0 {name=l556 lab=fbn_6_}
C {devices/lab_pin.sym} 5612 2590 0 0 {name=l557 lab=fbn_7_}
C {devices/lab_pin.sym} 5612 2630 0 0 {name=l558 lab=fbn_5_}
C {devices/lab_pin.sym} 5612 2670 0 0 {name=l559 lab=fbn_4_}
C {devices/lab_pin.sym} 5732 2610 0 1 {name=l560 lab=_059_}
C {devices/lab_pin.sym} 6212 2550 0 0 {name=l561 lab=fbn_2_}
C {devices/lab_pin.sym} 6212 2590 0 0 {name=l562 lab=fbn_3_}
C {devices/lab_pin.sym} 6212 2630 0 0 {name=l563 lab=fbn_1_}
C {devices/lab_pin.sym} 6212 2670 0 0 {name=l564 lab=fbn_0_}
C {devices/lab_pin.sym} 6332 2610 0 1 {name=l565 lab=_060_}
C {devices/lab_pin.sym} 6812 2550 0 0 {name=l566 lab=net30}
C {devices/lab_pin.sym} 6812 2590 0 0 {name=l567 lab=fl_cnt_1_}
C {devices/lab_pin.sym} 6812 2630 0 0 {name=l568 lab=fl_cnt_2_}
C {devices/lab_pin.sym} 6812 2670 0 0 {name=l569 lab=fl_cnt_0_}
C {devices/lab_pin.sym} 6932 2610 0 1 {name=l570 lab=_000_}
C {devices/lab_pin.sym} 7412 2550 0 0 {name=l571 lab=fbn_9_}
C {devices/lab_pin.sym} 7412 2590 0 0 {name=l572 lab=_064_}
C {devices/lab_pin.sym} 7412 2630 0 0 {name=l573 lab=net10}
C {devices/lab_pin.sym} 7412 2670 0 0 {name=l574 lab=_054_}
C {devices/lab_pin.sym} 7532 2610 0 1 {name=l575 lab=_065_}
C {devices/lab_pin.sym} 8012 2550 0 0 {name=l576 lab=vco}
C {devices/lab_pin.sym} 212 2810 0 0 {name=l577 lab=clk}
C {devices/lab_pin.sym} 812 2810 0 0 {name=l578 lab=clk}
C {devices/lab_pin.sym} 1412 2810 0 0 {name=l579 lab=ena}
C {devices/lab_pin.sym} 2012 2810 0 0 {name=l580 lab=fb_tick}
C {devices/lab_pin.sym} 2612 2810 0 0 {name=l581 lab=rst_n}
C {devices/lab_pin.sym} 3212 2810 0 0 {name=l582 lab=ui_in[0]}
C {devices/lab_pin.sym} 3812 2810 0 0 {name=l583 lab=ui_in[1]}
C {devices/lab_pin.sym} 4412 2810 0 0 {name=l584 lab=ui_in[2]}
C {devices/lab_pin.sym} 5012 2810 0 0 {name=l585 lab=ui_in[3]}
C {devices/lab_pin.sym} 5612 2810 0 0 {name=l586 lab=ui_in[4]}
C {devices/lab_pin.sym} 6212 2810 0 0 {name=l587 lab=fb}
C {devices/lab_pin.sym} 6812 2810 0 0 {name=l588 lab=fb}
C {devices/lab_pin.sym} 6812 2830 0 0 {name=l589 lab=fb_en}
C {devices/lab_pin.sym} 6992 2810 0 1 {name=l590 lab=fb_g}
C {devices/lab_pin.sym} 7412 2810 0 0 {name=l591 lab=clknet_1_0__leaf_clk}
C {devices/lab_pin.sym} 7412 2830 0 0 {name=l592 lab=net30}
C {devices/lab_pin.sym} 7592 2810 0 1 {name=l593 lab=ref_g}
C {devices/lab_pin.sym} 8012 2820 0 0 {name=l594 lab=pre_0_}
C {devices/lab_pin.sym} 8092 2820 0 1 {name=l595 lab=_009_}
C {devices/lab_pin.sym} 212 3080 0 0 {name=l596 lab=net31}
C {devices/lab_pin.sym} 292 3080 0 1 {name=l597 lab=_082_}
C {devices/lab_pin.sym} 812 3080 0 0 {name=l598 lab=fbn_6_}
C {devices/lab_pin.sym} 892 3080 0 1 {name=l599 lab=_083_}
C {devices/lab_pin.sym} 1412 3080 0 0 {name=l600 lab=fbn_4_}
C {devices/lab_pin.sym} 1492 3080 0 1 {name=l601 lab=_084_}
C {devices/lab_pin.sym} 2012 3080 0 0 {name=l602 lab=fbn_2_}
C {devices/lab_pin.sym} 2092 3080 0 1 {name=l603 lab=_085_}
C {devices/lab_pin.sym} 2612 3080 0 0 {name=l604 lab=fbn_3_}
C {devices/lab_pin.sym} 2692 3080 0 1 {name=l605 lab=_086_}
C {devices/lab_pin.sym} 3212 3080 0 0 {name=l606 lab=fbn_0_}
C {devices/lab_pin.sym} 3292 3080 0 1 {name=l607 lab=_087_}
C {devices/lab_pin.sym} 3812 3080 0 0 {name=l608 lab=net10}
C {devices/lab_pin.sym} 3892 3080 0 1 {name=l609 lab=_088_}
C {devices/lab_pin.sym} 4412 3080 0 0 {name=l610 lab=mon_0_}
C {devices/lab_pin.sym} 4492 3080 0 1 {name=l611 lab=_012_}
C {devices/lab_pin.sym} 5012 3080 0 0 {name=l612 lab=net2}
C {devices/lab_pin.sym} 5092 3080 0 1 {name=l613 lab=_089_}
C {devices/lab_pin.sym} 5612 3080 0 0 {name=l614 lab=net8}
C {devices/lab_pin.sym} 5692 3080 0 1 {name=l615 lab=net12}
C {devices/lab_pin.sym} 6212 3080 0 0 {name=l616 lab=net5}
C {devices/lab_pin.sym} 6292 3080 0 1 {name=l617 lab=net18}
C {devices/lab_pin.sym} 6812 3080 0 0 {name=l618 lab=clknet_2_1__leaf_clk_regs}
C {devices/lab_pin.sym} 6892 3080 0 1 {name=l619 lab=net39}
C {devices/lab_pin.sym} 7412 3080 0 0 {name=l620 lab=_056_}
C {devices/lab_pin.sym} 7492 3080 0 1 {name=l621 lab=_057_}
C {devices/lab_pin.sym} 8012 3080 0 0 {name=l622 lab=_067_}
C {devices/lab_pin.sym} 8092 3080 0 1 {name=l623 lab=_068_}
C {devices/lab_pin.sym} 212 3330 0 0 {name=l624 lab=mon_0_}
C {devices/lab_pin.sym} 212 3370 0 0 {name=l625 lab=mon_1_}
C {devices/lab_pin.sym} 332 3350 0 1 {name=l626 lab=_090_}
C {devices/lab_pin.sym} 812 3330 0 0 {name=l627 lab=pre_0_}
C {devices/lab_pin.sym} 812 3370 0 0 {name=l628 lab=pre_1_}
C {devices/lab_pin.sym} 932 3350 0 1 {name=l629 lab=_033_}
C {devices/lab_pin.sym} 1412 3330 0 0 {name=l630 lab=rc_7_}
C {devices/lab_pin.sym} 1412 3370 0 0 {name=l631 lab=_044_}
C {devices/lab_pin.sym} 1532 3350 0 1 {name=l632 lab=_046_}
C {devices/lab_pin.sym} 2012 3330 0 0 {name=l633 lab=net30}
C {devices/lab_pin.sym} 2012 3370 0 0 {name=l634 lab=_045_}
C {devices/lab_pin.sym} 2132 3350 0 1 {name=l635 lab=_048_}
C {devices/lab_pin.sym} 2612 3330 0 0 {name=l636 lab=fl_cnt_1_}
C {devices/lab_pin.sym} 2612 3370 0 0 {name=l637 lab=fl_cnt_2_}
C {devices/lab_pin.sym} 2732 3350 0 1 {name=l638 lab=_051_}
C {devices/lab_pin.sym} 3212 3330 0 0 {name=l639 lab=fbn_6_}
C {devices/lab_pin.sym} 3212 3370 0 0 {name=l640 lab=fbn_7_}
C {devices/lab_pin.sym} 3332 3350 0 1 {name=l641 lab=_058_}
C {devices/lab_pin.sym} 3812 3330 0 0 {name=l642 lab=_059_}
C {devices/lab_pin.sym} 3812 3370 0 0 {name=l643 lab=_060_}
C {devices/lab_pin.sym} 3932 3350 0 1 {name=l644 lab=_061_}
C {devices/lab_pin.sym} 4412 3330 0 0 {name=l645 lab=net26}
C {devices/lab_pin.sym} 4412 3370 0 0 {name=l646 lab=_066_}
C {devices/lab_pin.sym} 4532 3350 0 1 {name=l647 lab=_067_}
C {devices/lab_pin.sym} 5012 3330 0 0 {name=l648 lab=fbn_5_}
C {devices/lab_pin.sym} 5012 3370 0 0 {name=l649 lab=net25}
C {devices/lab_pin.sym} 5132 3350 0 1 {name=l650 lab=_078_}
C {devices/lab_pin.sym} 5612 3330 0 0 {name=l651 lab=fbn_1_}
C {devices/lab_pin.sym} 5612 3370 0 0 {name=l652 lab=fbn_0_}
C {devices/lab_pin.sym} 5612 3410 0 0 {name=l653 lab=_067_}
C {devices/lab_pin.sym} 5732 3370 0 1 {name=l654 lab=_072_}
C {devices/lab_pin.sym} 6212 3330 0 0 {name=l655 lab=fl_cnt_2_}
C {devices/lab_pin.sym} 6212 3370 0 0 {name=l656 lab=fl_cnt_1_}
C {devices/lab_pin.sym} 6212 3410 0 0 {name=l657 lab=fl_cnt_0_}
C {devices/lab_pin.sym} 6332 3370 0 1 {name=l658 lab=_052_}
C {devices/lab_pin.sym} 6812 3330 0 0 {name=l659 lab=_082_}
C {devices/lab_pin.sym} 6812 3370 0 0 {name=l660 lab=rc_0_}
C {devices/lab_pin.sym} 6932 3350 0 1 {name=l661 lab=_001_}
C {devices/lab_pin.sym} 7412 3330 0 0 {name=l662 lab=_036_}
C {devices/lab_pin.sym} 7412 3370 0 0 {name=l663 lab=_037_}
C {devices/lab_pin.sym} 7532 3350 0 1 {name=l664 lab=_003_}
C {devices/lab_pin.sym} 8012 3330 0 0 {name=l665 lab=net31}
C {devices/lab_pin.sym} 8012 3370 0 0 {name=l666 lab=_053_}
C {devices/lab_pin.sym} 8132 3350 0 1 {name=l667 lab=_021_}
C {devices/lab_pin.sym} 212 3590 0 0 {name=l668 lab=_088_}
C {devices/lab_pin.sym} 212 3630 0 0 {name=l669 lab=_054_}
C {devices/lab_pin.sym} 332 3610 0 1 {name=l670 lab=_055_}
C {devices/lab_pin.sym} 812 3590 0 0 {name=l671 lab=_087_}
C {devices/lab_pin.sym} 812 3630 0 0 {name=l672 lab=_066_}
C {devices/lab_pin.sym} 932 3610 0 1 {name=l673 lab=_071_}
C {devices/lab_pin.sym} 1412 3590 0 0 {name=l674 lab=_057_}
C {devices/lab_pin.sym} 1412 3630 0 0 {name=l675 lab=_066_}
C {devices/lab_pin.sym} 1532 3610 0 1 {name=l676 lab=_073_}
C {devices/lab_pin.sym} 2012 3590 0 0 {name=l677 lab=_084_}
C {devices/lab_pin.sym} 2012 3630 0 0 {name=l678 lab=_086_}
C {devices/lab_pin.sym} 2012 3670 0 0 {name=l679 lab=_057_}
C {devices/lab_pin.sym} 2012 3710 0 0 {name=l680 lab=_066_}
C {devices/lab_pin.sym} 2132 3650 0 1 {name=l681 lab=_076_}
C {devices/lab_pin.sym} 2612 3590 0 0 {name=l682 lab=rc_4_}
C {devices/lab_pin.sym} 2612 3630 0 0 {name=l683 lab=_039_}
C {devices/lab_pin.sym} 2612 3670 0 0 {name=l684 lab=_040_}
C {devices/lab_pin.sym} 2772 3630 0 1 {name=l685 lab=_005_}
C {devices/lab_pin.sym} 3212 3590 0 0 {name=l686 lab=rc_0_}
C {devices/lab_pin.sym} 3212 3630 0 0 {name=l687 lab=rc_1_}
C {devices/lab_pin.sym} 3212 3670 0 0 {name=l688 lab=net31}
C {devices/lab_pin.sym} 3372 3630 0 1 {name=l689 lab=_035_}
C {devices/lab_pin.sym} 3812 3590 0 0 {name=l690 lab=fbn_3_}
C {devices/lab_pin.sym} 3812 3630 0 0 {name=l691 lab=_073_}
C {devices/lab_pin.sym} 3812 3670 0 0 {name=l692 lab=_055_}
C {devices/lab_pin.sym} 3972 3630 0 1 {name=l693 lab=_074_}
C {devices/lab_pin.sym} 4412 3590 0 0 {name=l694 lab=rc_7_}
C {devices/lab_pin.sym} 4412 3630 0 0 {name=l695 lab=_044_}
C {devices/lab_pin.sym} 4412 3670 0 0 {name=l696 lab=_047_}
C {devices/lab_pin.sym} 4572 3630 0 1 {name=l697 lab=_008_}
C {devices/lab_pin.sym} 5012 3590 0 0 {name=l698 lab=fbn_2_}
C {devices/lab_pin.sym} 5012 3630 0 0 {name=l699 lab=fbn_3_}
C {devices/lab_pin.sym} 5012 3670 0 0 {name=l700 lab=fbn_1_}
C {devices/lab_pin.sym} 5012 3710 0 0 {name=l701 lab=_063_}
C {devices/lab_pin.sym} 5012 3750 0 0 {name=l702 lab=fbn_8_}
C {devices/lab_pin.sym} 5172 3670 0 1 {name=l703 lab=_064_}
C {devices/lab_pin.sym} 5612 3590 0 0 {name=l704 lab=u_sy_ok_q_0_}
C {devices/lab_pin.sym} 5612 3630 0 0 {name=l705 lab=_046_}
C {devices/lab_pin.sym} 5612 3670 0 0 {name=l706 lab=_049_}
C {devices/lab_pin.sym} 5612 3710 0 0 {name=l707 lab=net30}
C {devices/lab_pin.sym} 5772 3650 0 1 {name=l708 lab=_017_}
C {devices/lab_pin.sym} 6212 3590 0 0 {name=l709 lab=u_sy_ok_q_0_}
C {devices/lab_pin.sym} 6212 3630 0 0 {name=l710 lab=_046_}
C {devices/lab_pin.sym} 6212 3670 0 0 {name=l711 lab=_050_}
C {devices/lab_pin.sym} 6212 3710 0 0 {name=l712 lab=net30}
C {devices/lab_pin.sym} 6372 3650 0 1 {name=l713 lab=_018_}
C {devices/lab_pin.sym} 6812 3590 0 0 {name=l714 lab=fl_cnt_0_}
C {devices/lab_pin.sym} 6812 3630 0 0 {name=l715 lab=fl_cnt_1_}
C {devices/lab_pin.sym} 6812 3670 0 0 {name=l716 lab=_052_}
C {devices/lab_pin.sym} 6812 3710 0 0 {name=l717 lab=_082_}
C {devices/lab_pin.sym} 6972 3650 0 1 {name=l718 lab=_020_}
C {devices/lab_pin.sym} 7412 3590 0 0 {name=l719 lab=fbn_1_}
C {devices/lab_pin.sym} 7412 3630 0 0 {name=l720 lab=_071_}
C {devices/lab_pin.sym} 7412 3670 0 0 {name=l721 lab=_072_}
C {devices/lab_pin.sym} 7412 3710 0 0 {name=l722 lab=net26}
C {devices/lab_pin.sym} 7572 3650 0 1 {name=l723 lab=_024_}
C {devices/lab_pin.sym} 8012 3590 0 0 {name=l724 lab=_058_}
C {devices/lab_pin.sym} 8012 3630 0 0 {name=l725 lab=_078_}
C {devices/lab_pin.sym} 8012 3670 0 0 {name=l726 lab=_080_}
C {devices/lab_pin.sym} 8012 3710 0 0 {name=l727 lab=net26}
C {devices/lab_pin.sym} 8172 3650 0 1 {name=l728 lab=_030_}
C {devices/lab_pin.sym} 212 3850 0 0 {name=l729 lab=mon_0_}
C {devices/lab_pin.sym} 212 3890 0 0 {name=l730 lab=mon_1_}
C {devices/lab_pin.sym} 332 3870 0 1 {name=l731 lab=_091_}
C {devices/lab_pin.sym} 812 3850 0 0 {name=l732 lab=pre_0_}
C {devices/lab_pin.sym} 812 3890 0 0 {name=l733 lab=pre_1_}
C {devices/lab_pin.sym} 932 3870 0 1 {name=l734 lab=_034_}
C {devices/lab_pin.sym} 1412 3850 0 0 {name=l735 lab=rc_6_}
C {devices/lab_pin.sym} 1412 3890 0 0 {name=l736 lab=_042_}
C {devices/lab_pin.sym} 1532 3870 0 1 {name=l737 lab=_043_}
C {devices/lab_pin.sym} 2012 3850 0 0 {name=l738 lab=good}
C {devices/lab_pin.sym} 2012 3890 0 0 {name=l739 lab=_045_}
C {devices/lab_pin.sym} 2132 3870 0 1 {name=l740 lab=_049_}
C {devices/lab_pin.sym} 2612 3850 0 0 {name=l741 lab=fbn_5_}
C {devices/lab_pin.sym} 2612 3890 0 0 {name=l742 lab=net25}
C {devices/lab_pin.sym} 2732 3870 0 1 {name=l743 lab=_077_}
C {devices/lab_pin.sym} 3212 3850 0 0 {name=l744 lab=fb_g}
C {devices/lab_pin.sym} 3212 3890 0 0 {name=l745 lab=flush}
C {devices/lab_pin.sym} 3332 3870 0 1 {name=l746 lab=net15}
C {devices/lab_pin.sym} 3812 3850 0 0 {name=l747 lab=ref_g}
C {devices/lab_pin.sym} 3812 3890 0 0 {name=l748 lab=flush}
C {devices/lab_pin.sym} 3932 3870 0 1 {name=l749 lab=net16}
C {devices/lab_pin.sym} 4412 3850 0 0 {name=l750 lab=fbn_6_}
C {devices/lab_pin.sym} 4412 3890 0 0 {name=l751 lab=fbn_7_}
C {devices/lab_pin.sym} 4412 3930 0 0 {name=l752 lab=fbn_5_}
C {devices/lab_pin.sym} 4412 3970 0 0 {name=l753 lab=fbn_4_}
C {devices/lab_pin.sym} 4532 3910 0 1 {name=l754 lab=_063_}
C {devices/lab_pin.sym} 5012 3850 0 0 {name=l755 lab=mon_2_}
C {devices/lab_pin.sym} 5012 3890 0 0 {name=l756 lab=_090_}
C {devices/lab_pin.sym} 5132 3870 0 1 {name=l757 lab=_014_}
C {devices/lab_pin.sym} 5612 3850 0 0 {name=l758 lab=pre_2_}
C {devices/lab_pin.sym} 5612 3890 0 0 {name=l759 lab=_033_}
C {devices/lab_pin.sym} 5732 3870 0 1 {name=l760 lab=_011_}
C {devices/lab_pin.sym} 6212 3850 0 0 {name=l761 lab=u_sy_win_d_0_}
C {devices/lab_pin.sym} 6212 3890 0 0 {name=l762 lab=_048_}
C {devices/lab_pin.sym} 6332 3870 0 1 {name=l763 lab=_016_}
C {devices/lab_pin.sym} 6812 3850 0 0 {name=l764 lab=fbn_8_}
C {devices/lab_pin.sym} 6812 3890 0 0 {name=l765 lab=_061_}
C {devices/lab_pin.sym} 6932 3870 0 1 {name=l766 lab=_062_}
C {devices/lab_pin.sym} 7412 3850 0 0 {name=l767 lab=_067_}
C {devices/lab_pin.sym} 7412 3890 0 0 {name=l768 lab=_070_}
C {devices/lab_pin.sym} 7532 3870 0 1 {name=l769 lab=_023_}
C {devices/lab_pin.sym} 8012 3850 0 0 {name=l770 lab=win_d}
C {devices/lab_pin.sym} 8012 3890 0 0 {name=l771 lab=u_sy_win_q_0_}
C {devices/lab_pin.sym} 8132 3870 0 1 {name=l772 lab=_054_}
