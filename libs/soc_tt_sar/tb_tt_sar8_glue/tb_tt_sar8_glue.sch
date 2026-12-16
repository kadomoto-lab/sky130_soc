v {xschem version=3.4.5 file_version=1.2
}
G {}
T {tb_tt_sar8_glue: tt_sar8_glue logic and delays at transistor level (written by libs/soc_tt_sar/cells.py)} -400 -200 0 0 0.5 0.5 {}
C {soc_tt_sar/tt_sar8_glue/tt_sar8_glue.sym} 0 0 0 0 {name=x_glue}
C {devices/vsource.sym} 600 0 0 0 {name=Vdd value=1.8 savecurrent=false}
C {devices/vsource.sym} 900 0 0 0 {name=Vclk value="PWL(0 0.0 50.0n 0.0 50.2n 1.8 100.0n 1.8 100.2n 0.0 150.0n 0.0 150.2n 1.8 200.0n 1.8 200.2n 0.0 250.0n 0.0 250.2n 1.8 300.0n 1.8 300.2n 0.0 350.0n 0.0 350.2n 1.8)" savecurrent=false}
C {devices/vsource.sym} 1050 0 0 0 {name=Vrst_n value="PWL(0 0.0 50.0n 0.0 50.2n 1.8 100.0n 1.8 100.2n 0.0 150.0n 0.0 150.2n 1.8 200.0n 1.8 200.2n 1.8 250.0n 1.8 250.2n 0.0 300.0n 0.0 300.2n 1.8 350.0n 1.8 350.2n 1.8)" savecurrent=false}
C {devices/vsource.sym} 1200 0 0 0 {name=Vena value="PWL(0 0.0 50.0n 0.0 50.2n 0.0 100.0n 0.0 100.2n 1.8 150.0n 1.8 150.2n 1.8 200.0n 1.8 200.2n 0.0 250.0n 0.0 250.2n 1.8 300.0n 1.8 300.2n 1.8 350.0n 1.8 350.2n 0.0)" savecurrent=false}
C {devices/vsource.sym} 1350 0 0 0 {name=Vui_in0 value="PWL(0 0.0 50.0n 0.0 50.2n 1.8 100.0n 1.8 100.2n 0.0 150.0n 0.0 150.2n 1.8 200.0n 1.8 200.2n 0.0 250.0n 0.0 250.2n 1.8 300.0n 1.8 300.2n 1.8 350.0n 1.8 350.2n 1.8)" savecurrent=false}
C {devices/vsource.sym} 1500 0 0 0 {name=Vdone value="PWL(0 0.0 50.0n 0.0 50.2n 1.8 100.0n 1.8 100.2n 0.0 150.0n 0.0 150.2n 1.8 200.0n 1.8 200.2n 0.0 250.0n 0.0 250.2n 1.8 300.0n 1.8 300.2n 0.0 350.0n 0.0 350.2n 1.8)" savecurrent=false}
C {devices/vsource.sym} 1650 0 0 0 {name=Vbusy value="PWL(0 0.0 50.0n 0.0 50.2n 0.0 100.0n 0.0 100.2n 1.8 150.0n 1.8 150.2n 1.8 200.0n 1.8 200.2n 0.0 250.0n 0.0 250.2n 0.0 300.0n 0.0 300.2n 1.8 350.0n 1.8 350.2n 1.8)" savecurrent=false}
C {devices/vsource.sym} 1800 0 0 0 {name=Vsample value="PWL(0 0.0 50.0n 0.0 50.2n 1.8 100.0n 1.8 100.2n 0.0 150.0n 0.0 150.2n 1.8 200.0n 1.8 200.2n 0.0 250.0n 0.0 250.2n 0.0 300.0n 0.0 300.2n 1.8 350.0n 1.8 350.2n 0.0)" savecurrent=false}
C {devices/vsource.sym} 1950 0 0 0 {name=Vcmp value="PWL(0 0.0 50.0n 0.0 50.2n 0.0 100.0n 0.0 100.2n 1.8 150.0n 1.8 150.2n 1.8 200.0n 1.8 200.2n 0.0 250.0n 0.0 250.2n 1.8 300.0n 1.8 300.2n 0.0 350.0n 0.0 350.2n 0.0)" savecurrent=false}
C {devices/vsource.sym} 900 300 0 0 {name=Vdout0 value="PWL(0 0.0 50.0n 0.0 50.2n 1.8 100.0n 1.8 100.2n 0.0 150.0n 0.0 150.2n 1.8 200.0n 1.8 200.2n 0.0 250.0n 0.0 250.2n 1.8 300.0n 1.8 300.2n 0.0 350.0n 0.0 350.2n 0.0)" savecurrent=false}
C {devices/vsource.sym} 1050 300 0 0 {name=Vdout1 value="PWL(0 0.0 50.0n 0.0 50.2n 0.0 100.0n 0.0 100.2n 1.8 150.0n 1.8 150.2n 1.8 200.0n 1.8 200.2n 0.0 250.0n 0.0 250.2n 1.8 300.0n 1.8 300.2n 0.0 350.0n 0.0 350.2n 0.0)" savecurrent=false}
C {devices/vsource.sym} 1200 300 0 0 {name=Vdout2 value="PWL(0 0.0 50.0n 0.0 50.2n 1.8 100.0n 1.8 100.2n 0.0 150.0n 0.0 150.2n 1.8 200.0n 1.8 200.2n 0.0 250.0n 0.0 250.2n 1.8 300.0n 1.8 300.2n 0.0 350.0n 0.0 350.2n 1.8)" savecurrent=false}
C {devices/vsource.sym} 1350 300 0 0 {name=Vdout3 value="PWL(0 0.0 50.0n 0.0 50.2n 0.0 100.0n 0.0 100.2n 1.8 150.0n 1.8 150.2n 1.8 200.0n 1.8 200.2n 0.0 250.0n 0.0 250.2n 1.8 300.0n 1.8 300.2n 0.0 350.0n 0.0 350.2n 1.8)" savecurrent=false}
C {devices/vsource.sym} 1500 300 0 0 {name=Vdout4 value="PWL(0 0.0 50.0n 0.0 50.2n 1.8 100.0n 1.8 100.2n 0.0 150.0n 0.0 150.2n 1.8 200.0n 1.8 200.2n 0.0 250.0n 0.0 250.2n 0.0 300.0n 0.0 300.2n 1.8 350.0n 1.8 350.2n 1.8)" savecurrent=false}
C {devices/vsource.sym} 1650 300 0 0 {name=Vdout5 value="PWL(0 0.0 50.0n 0.0 50.2n 0.0 100.0n 0.0 100.2n 1.8 150.0n 1.8 150.2n 1.8 200.0n 1.8 200.2n 0.0 250.0n 0.0 250.2n 0.0 300.0n 0.0 300.2n 1.8 350.0n 1.8 350.2n 1.8)" savecurrent=false}
C {devices/vsource.sym} 1800 300 0 0 {name=Vdout6 value="PWL(0 0.0 50.0n 0.0 50.2n 1.8 100.0n 1.8 100.2n 0.0 150.0n 0.0 150.2n 1.8 200.0n 1.8 200.2n 0.0 250.0n 0.0 250.2n 0.0 300.0n 0.0 300.2n 1.8 350.0n 1.8 350.2n 0.0)" savecurrent=false}
C {devices/vsource.sym} 1950 300 0 0 {name=Vdout7 value="PWL(0 0.0 50.0n 0.0 50.2n 0.0 100.0n 0.0 100.2n 1.8 150.0n 1.8 150.2n 1.8 200.0n 1.8 200.2n 0.0 250.0n 0.0 250.2n 0.0 300.0n 0.0 300.2n 1.8 350.0n 1.8 350.2n 0.0)" savecurrent=false}
C {devices/capa.sym} 900 900 0 0 {name=Ccmp_clk value=50f m=1}
C {devices/capa.sym} 1050 900 0 0 {name=Cctrl_clk value=50f m=1}
C {devices/capa.sym} 1200 900 0 0 {name=Cctrl_rst_n value=50f m=1}
C {devices/capa.sym} 1350 900 0 0 {name=Cctrl_start value=50f m=1}
C {devices/capa.sym} 900 1200 0 0 {name=Cuo_out0 value=2p m=1}
C {devices/capa.sym} 1050 1200 0 0 {name=Cuo_out1 value=2p m=1}
C {devices/capa.sym} 1200 1200 0 0 {name=Cuo_out2 value=2p m=1}
C {devices/capa.sym} 1350 1200 0 0 {name=Cuo_out3 value=2p m=1}
C {devices/capa.sym} 1500 1200 0 0 {name=Cuo_out4 value=2p m=1}
C {devices/capa.sym} 1650 1200 0 0 {name=Cuo_out5 value=2p m=1}
C {devices/capa.sym} 1800 1200 0 0 {name=Cuo_out6 value=2p m=1}
C {devices/capa.sym} 1950 1200 0 0 {name=Cuo_out7 value=2p m=1}
C {devices/capa.sym} 2100 1200 0 0 {name=Cuio_out0 value=2p m=1}
C {devices/capa.sym} 2250 1200 0 0 {name=Cuio_out1 value=2p m=1}
C {devices/capa.sym} 2400 1200 0 0 {name=Cuio_out2 value=2p m=1}
C {devices/capa.sym} 2550 1200 0 0 {name=Cuio_out3 value=2p m=1}
C {devices/capa.sym} 900 1500 0 0 {name=Cuio_out4 value=2p m=1}
C {devices/capa.sym} 1050 1500 0 0 {name=Cuio_out5 value=2p m=1}
C {devices/capa.sym} 1200 1500 0 0 {name=Cuio_out6 value=2p m=1}
C {devices/capa.sym} 1350 1500 0 0 {name=Cuio_out7 value=2p m=1}
C {devices/capa.sym} 1500 1500 0 0 {name=Cuio_oe0 value=2p m=1}
C {devices/capa.sym} 1650 1500 0 0 {name=Cuio_oe1 value=2p m=1}
C {devices/capa.sym} 1800 1500 0 0 {name=Cuio_oe2 value=2p m=1}
C {devices/capa.sym} 1950 1500 0 0 {name=Cuio_oe3 value=2p m=1}
C {devices/capa.sym} 2100 1500 0 0 {name=Cuio_oe4 value=2p m=1}
C {devices/capa.sym} 2250 1500 0 0 {name=Cuio_oe5 value=2p m=1}
C {devices/capa.sym} 2400 1500 0 0 {name=Cuio_oe6 value=2p m=1}
C {devices/capa.sym} 2550 1500 0 0 {name=Cuio_oe7 value=2p m=1}
C {devices/code_shown.sym} 0 2000 0 0 {name=s1
only_toplevel=false
value="* 8 input vectors of 50 ns; each output is checked 2 ns before the end of each vector (bad = number of wrong levels, 0.5 V / 1.3 V thresholds)
.tran 0.02n 400n
.include $::SKYWATER_STDCELLS/sky130_fd_sc_hd.spice
.meas tran v_cmp_clk_0 FIND v(cmp_clk) AT=48.0n
.meas tran v_ctrl_clk_0 FIND v(ctrl_clk) AT=48.0n
.meas tran v_ctrl_rst_n_0 FIND v(ctrl_rst_n) AT=48.0n
.meas tran v_ctrl_start_0 FIND v(ctrl_start) AT=48.0n
.meas tran v_uo_out0_0 FIND v(uo_out0) AT=48.0n
.meas tran v_uo_out1_0 FIND v(uo_out1) AT=48.0n
.meas tran v_uo_out2_0 FIND v(uo_out2) AT=48.0n
.meas tran v_uo_out3_0 FIND v(uo_out3) AT=48.0n
.meas tran v_uo_out4_0 FIND v(uo_out4) AT=48.0n
.meas tran v_uo_out5_0 FIND v(uo_out5) AT=48.0n
.meas tran v_uo_out6_0 FIND v(uo_out6) AT=48.0n
.meas tran v_uo_out7_0 FIND v(uo_out7) AT=48.0n
.meas tran v_uio_out0_0 FIND v(uio_out0) AT=48.0n
.meas tran v_uio_out1_0 FIND v(uio_out1) AT=48.0n
.meas tran v_uio_out2_0 FIND v(uio_out2) AT=48.0n
.meas tran v_uio_out3_0 FIND v(uio_out3) AT=48.0n
.meas tran v_uio_out4_0 FIND v(uio_out4) AT=48.0n
.meas tran v_uio_out5_0 FIND v(uio_out5) AT=48.0n
.meas tran v_uio_out6_0 FIND v(uio_out6) AT=48.0n
.meas tran v_uio_out7_0 FIND v(uio_out7) AT=48.0n
.meas tran v_uio_oe0_0 FIND v(uio_oe0) AT=48.0n
.meas tran v_uio_oe1_0 FIND v(uio_oe1) AT=48.0n
.meas tran v_uio_oe2_0 FIND v(uio_oe2) AT=48.0n
.meas tran v_uio_oe3_0 FIND v(uio_oe3) AT=48.0n
.meas tran v_uio_oe4_0 FIND v(uio_oe4) AT=48.0n
.meas tran v_uio_oe5_0 FIND v(uio_oe5) AT=48.0n
.meas tran v_uio_oe6_0 FIND v(uio_oe6) AT=48.0n
.meas tran v_uio_oe7_0 FIND v(uio_oe7) AT=48.0n
.meas tran v_cmp_clk_1 FIND v(cmp_clk) AT=98.0n
.meas tran v_ctrl_clk_1 FIND v(ctrl_clk) AT=98.0n
.meas tran v_ctrl_rst_n_1 FIND v(ctrl_rst_n) AT=98.0n
.meas tran v_ctrl_start_1 FIND v(ctrl_start) AT=98.0n
.meas tran v_uo_out0_1 FIND v(uo_out0) AT=98.0n
.meas tran v_uo_out1_1 FIND v(uo_out1) AT=98.0n
.meas tran v_uo_out2_1 FIND v(uo_out2) AT=98.0n
.meas tran v_uo_out3_1 FIND v(uo_out3) AT=98.0n
.meas tran v_uo_out4_1 FIND v(uo_out4) AT=98.0n
.meas tran v_uo_out5_1 FIND v(uo_out5) AT=98.0n
.meas tran v_uo_out6_1 FIND v(uo_out6) AT=98.0n
.meas tran v_uo_out7_1 FIND v(uo_out7) AT=98.0n
.meas tran v_uio_out0_1 FIND v(uio_out0) AT=98.0n
.meas tran v_uio_out1_1 FIND v(uio_out1) AT=98.0n
.meas tran v_uio_out2_1 FIND v(uio_out2) AT=98.0n
.meas tran v_uio_out3_1 FIND v(uio_out3) AT=98.0n
.meas tran v_uio_out4_1 FIND v(uio_out4) AT=98.0n
.meas tran v_uio_out5_1 FIND v(uio_out5) AT=98.0n
.meas tran v_uio_out6_1 FIND v(uio_out6) AT=98.0n
.meas tran v_uio_out7_1 FIND v(uio_out7) AT=98.0n
.meas tran v_uio_oe0_1 FIND v(uio_oe0) AT=98.0n
.meas tran v_uio_oe1_1 FIND v(uio_oe1) AT=98.0n
.meas tran v_uio_oe2_1 FIND v(uio_oe2) AT=98.0n
.meas tran v_uio_oe3_1 FIND v(uio_oe3) AT=98.0n
.meas tran v_uio_oe4_1 FIND v(uio_oe4) AT=98.0n
.meas tran v_uio_oe5_1 FIND v(uio_oe5) AT=98.0n
.meas tran v_uio_oe6_1 FIND v(uio_oe6) AT=98.0n
.meas tran v_uio_oe7_1 FIND v(uio_oe7) AT=98.0n
.meas tran v_cmp_clk_2 FIND v(cmp_clk) AT=148.0n
.meas tran v_ctrl_clk_2 FIND v(ctrl_clk) AT=148.0n
.meas tran v_ctrl_rst_n_2 FIND v(ctrl_rst_n) AT=148.0n
.meas tran v_ctrl_start_2 FIND v(ctrl_start) AT=148.0n
.meas tran v_uo_out0_2 FIND v(uo_out0) AT=148.0n
.meas tran v_uo_out1_2 FIND v(uo_out1) AT=148.0n
.meas tran v_uo_out2_2 FIND v(uo_out2) AT=148.0n
.meas tran v_uo_out3_2 FIND v(uo_out3) AT=148.0n
.meas tran v_uo_out4_2 FIND v(uo_out4) AT=148.0n
.meas tran v_uo_out5_2 FIND v(uo_out5) AT=148.0n
.meas tran v_uo_out6_2 FIND v(uo_out6) AT=148.0n
.meas tran v_uo_out7_2 FIND v(uo_out7) AT=148.0n
.meas tran v_uio_out0_2 FIND v(uio_out0) AT=148.0n
.meas tran v_uio_out1_2 FIND v(uio_out1) AT=148.0n
.meas tran v_uio_out2_2 FIND v(uio_out2) AT=148.0n
.meas tran v_uio_out3_2 FIND v(uio_out3) AT=148.0n
.meas tran v_uio_out4_2 FIND v(uio_out4) AT=148.0n
.meas tran v_uio_out5_2 FIND v(uio_out5) AT=148.0n
.meas tran v_uio_out6_2 FIND v(uio_out6) AT=148.0n
.meas tran v_uio_out7_2 FIND v(uio_out7) AT=148.0n
.meas tran v_uio_oe0_2 FIND v(uio_oe0) AT=148.0n
.meas tran v_uio_oe1_2 FIND v(uio_oe1) AT=148.0n
.meas tran v_uio_oe2_2 FIND v(uio_oe2) AT=148.0n
.meas tran v_uio_oe3_2 FIND v(uio_oe3) AT=148.0n
.meas tran v_uio_oe4_2 FIND v(uio_oe4) AT=148.0n
.meas tran v_uio_oe5_2 FIND v(uio_oe5) AT=148.0n
.meas tran v_uio_oe6_2 FIND v(uio_oe6) AT=148.0n
.meas tran v_uio_oe7_2 FIND v(uio_oe7) AT=148.0n
.meas tran v_cmp_clk_3 FIND v(cmp_clk) AT=198.0n
.meas tran v_ctrl_clk_3 FIND v(ctrl_clk) AT=198.0n
.meas tran v_ctrl_rst_n_3 FIND v(ctrl_rst_n) AT=198.0n
.meas tran v_ctrl_start_3 FIND v(ctrl_start) AT=198.0n
.meas tran v_uo_out0_3 FIND v(uo_out0) AT=198.0n
.meas tran v_uo_out1_3 FIND v(uo_out1) AT=198.0n
.meas tran v_uo_out2_3 FIND v(uo_out2) AT=198.0n
.meas tran v_uo_out3_3 FIND v(uo_out3) AT=198.0n
.meas tran v_uo_out4_3 FIND v(uo_out4) AT=198.0n
.meas tran v_uo_out5_3 FIND v(uo_out5) AT=198.0n
.meas tran v_uo_out6_3 FIND v(uo_out6) AT=198.0n
.meas tran v_uo_out7_3 FIND v(uo_out7) AT=198.0n
.meas tran v_uio_out0_3 FIND v(uio_out0) AT=198.0n
.meas tran v_uio_out1_3 FIND v(uio_out1) AT=198.0n
.meas tran v_uio_out2_3 FIND v(uio_out2) AT=198.0n
.meas tran v_uio_out3_3 FIND v(uio_out3) AT=198.0n
.meas tran v_uio_out4_3 FIND v(uio_out4) AT=198.0n
.meas tran v_uio_out5_3 FIND v(uio_out5) AT=198.0n
.meas tran v_uio_out6_3 FIND v(uio_out6) AT=198.0n
.meas tran v_uio_out7_3 FIND v(uio_out7) AT=198.0n
.meas tran v_uio_oe0_3 FIND v(uio_oe0) AT=198.0n
.meas tran v_uio_oe1_3 FIND v(uio_oe1) AT=198.0n
.meas tran v_uio_oe2_3 FIND v(uio_oe2) AT=198.0n
.meas tran v_uio_oe3_3 FIND v(uio_oe3) AT=198.0n
.meas tran v_uio_oe4_3 FIND v(uio_oe4) AT=198.0n
.meas tran v_uio_oe5_3 FIND v(uio_oe5) AT=198.0n
.meas tran v_uio_oe6_3 FIND v(uio_oe6) AT=198.0n
.meas tran v_uio_oe7_3 FIND v(uio_oe7) AT=198.0n
.meas tran v_cmp_clk_4 FIND v(cmp_clk) AT=248.0n
.meas tran v_ctrl_clk_4 FIND v(ctrl_clk) AT=248.0n
.meas tran v_ctrl_rst_n_4 FIND v(ctrl_rst_n) AT=248.0n
.meas tran v_ctrl_start_4 FIND v(ctrl_start) AT=248.0n
.meas tran v_uo_out0_4 FIND v(uo_out0) AT=248.0n
.meas tran v_uo_out1_4 FIND v(uo_out1) AT=248.0n
.meas tran v_uo_out2_4 FIND v(uo_out2) AT=248.0n
.meas tran v_uo_out3_4 FIND v(uo_out3) AT=248.0n
.meas tran v_uo_out4_4 FIND v(uo_out4) AT=248.0n
.meas tran v_uo_out5_4 FIND v(uo_out5) AT=248.0n
.meas tran v_uo_out6_4 FIND v(uo_out6) AT=248.0n
.meas tran v_uo_out7_4 FIND v(uo_out7) AT=248.0n
.meas tran v_uio_out0_4 FIND v(uio_out0) AT=248.0n
.meas tran v_uio_out1_4 FIND v(uio_out1) AT=248.0n
.meas tran v_uio_out2_4 FIND v(uio_out2) AT=248.0n
.meas tran v_uio_out3_4 FIND v(uio_out3) AT=248.0n
.meas tran v_uio_out4_4 FIND v(uio_out4) AT=248.0n
.meas tran v_uio_out5_4 FIND v(uio_out5) AT=248.0n
.meas tran v_uio_out6_4 FIND v(uio_out6) AT=248.0n
.meas tran v_uio_out7_4 FIND v(uio_out7) AT=248.0n
.meas tran v_uio_oe0_4 FIND v(uio_oe0) AT=248.0n
.meas tran v_uio_oe1_4 FIND v(uio_oe1) AT=248.0n
.meas tran v_uio_oe2_4 FIND v(uio_oe2) AT=248.0n
.meas tran v_uio_oe3_4 FIND v(uio_oe3) AT=248.0n
.meas tran v_uio_oe4_4 FIND v(uio_oe4) AT=248.0n
.meas tran v_uio_oe5_4 FIND v(uio_oe5) AT=248.0n
.meas tran v_uio_oe6_4 FIND v(uio_oe6) AT=248.0n
.meas tran v_uio_oe7_4 FIND v(uio_oe7) AT=248.0n
.meas tran v_cmp_clk_5 FIND v(cmp_clk) AT=298.0n
.meas tran v_ctrl_clk_5 FIND v(ctrl_clk) AT=298.0n
.meas tran v_ctrl_rst_n_5 FIND v(ctrl_rst_n) AT=298.0n
.meas tran v_ctrl_start_5 FIND v(ctrl_start) AT=298.0n
.meas tran v_uo_out0_5 FIND v(uo_out0) AT=298.0n
.meas tran v_uo_out1_5 FIND v(uo_out1) AT=298.0n
.meas tran v_uo_out2_5 FIND v(uo_out2) AT=298.0n
.meas tran v_uo_out3_5 FIND v(uo_out3) AT=298.0n
.meas tran v_uo_out4_5 FIND v(uo_out4) AT=298.0n
.meas tran v_uo_out5_5 FIND v(uo_out5) AT=298.0n
.meas tran v_uo_out6_5 FIND v(uo_out6) AT=298.0n
.meas tran v_uo_out7_5 FIND v(uo_out7) AT=298.0n
.meas tran v_uio_out0_5 FIND v(uio_out0) AT=298.0n
.meas tran v_uio_out1_5 FIND v(uio_out1) AT=298.0n
.meas tran v_uio_out2_5 FIND v(uio_out2) AT=298.0n
.meas tran v_uio_out3_5 FIND v(uio_out3) AT=298.0n
.meas tran v_uio_out4_5 FIND v(uio_out4) AT=298.0n
.meas tran v_uio_out5_5 FIND v(uio_out5) AT=298.0n
.meas tran v_uio_out6_5 FIND v(uio_out6) AT=298.0n
.meas tran v_uio_out7_5 FIND v(uio_out7) AT=298.0n
.meas tran v_uio_oe0_5 FIND v(uio_oe0) AT=298.0n
.meas tran v_uio_oe1_5 FIND v(uio_oe1) AT=298.0n
.meas tran v_uio_oe2_5 FIND v(uio_oe2) AT=298.0n
.meas tran v_uio_oe3_5 FIND v(uio_oe3) AT=298.0n
.meas tran v_uio_oe4_5 FIND v(uio_oe4) AT=298.0n
.meas tran v_uio_oe5_5 FIND v(uio_oe5) AT=298.0n
.meas tran v_uio_oe6_5 FIND v(uio_oe6) AT=298.0n
.meas tran v_uio_oe7_5 FIND v(uio_oe7) AT=298.0n
.meas tran v_cmp_clk_6 FIND v(cmp_clk) AT=348.0n
.meas tran v_ctrl_clk_6 FIND v(ctrl_clk) AT=348.0n
.meas tran v_ctrl_rst_n_6 FIND v(ctrl_rst_n) AT=348.0n
.meas tran v_ctrl_start_6 FIND v(ctrl_start) AT=348.0n
.meas tran v_uo_out0_6 FIND v(uo_out0) AT=348.0n
.meas tran v_uo_out1_6 FIND v(uo_out1) AT=348.0n
.meas tran v_uo_out2_6 FIND v(uo_out2) AT=348.0n
.meas tran v_uo_out3_6 FIND v(uo_out3) AT=348.0n
.meas tran v_uo_out4_6 FIND v(uo_out4) AT=348.0n
.meas tran v_uo_out5_6 FIND v(uo_out5) AT=348.0n
.meas tran v_uo_out6_6 FIND v(uo_out6) AT=348.0n
.meas tran v_uo_out7_6 FIND v(uo_out7) AT=348.0n
.meas tran v_uio_out0_6 FIND v(uio_out0) AT=348.0n
.meas tran v_uio_out1_6 FIND v(uio_out1) AT=348.0n
.meas tran v_uio_out2_6 FIND v(uio_out2) AT=348.0n
.meas tran v_uio_out3_6 FIND v(uio_out3) AT=348.0n
.meas tran v_uio_out4_6 FIND v(uio_out4) AT=348.0n
.meas tran v_uio_out5_6 FIND v(uio_out5) AT=348.0n
.meas tran v_uio_out6_6 FIND v(uio_out6) AT=348.0n
.meas tran v_uio_out7_6 FIND v(uio_out7) AT=348.0n
.meas tran v_uio_oe0_6 FIND v(uio_oe0) AT=348.0n
.meas tran v_uio_oe1_6 FIND v(uio_oe1) AT=348.0n
.meas tran v_uio_oe2_6 FIND v(uio_oe2) AT=348.0n
.meas tran v_uio_oe3_6 FIND v(uio_oe3) AT=348.0n
.meas tran v_uio_oe4_6 FIND v(uio_oe4) AT=348.0n
.meas tran v_uio_oe5_6 FIND v(uio_oe5) AT=348.0n
.meas tran v_uio_oe6_6 FIND v(uio_oe6) AT=348.0n
.meas tran v_uio_oe7_6 FIND v(uio_oe7) AT=348.0n
.meas tran v_cmp_clk_7 FIND v(cmp_clk) AT=398.0n
.meas tran v_ctrl_clk_7 FIND v(ctrl_clk) AT=398.0n
.meas tran v_ctrl_rst_n_7 FIND v(ctrl_rst_n) AT=398.0n
.meas tran v_ctrl_start_7 FIND v(ctrl_start) AT=398.0n
.meas tran v_uo_out0_7 FIND v(uo_out0) AT=398.0n
.meas tran v_uo_out1_7 FIND v(uo_out1) AT=398.0n
.meas tran v_uo_out2_7 FIND v(uo_out2) AT=398.0n
.meas tran v_uo_out3_7 FIND v(uo_out3) AT=398.0n
.meas tran v_uo_out4_7 FIND v(uo_out4) AT=398.0n
.meas tran v_uo_out5_7 FIND v(uo_out5) AT=398.0n
.meas tran v_uo_out6_7 FIND v(uo_out6) AT=398.0n
.meas tran v_uo_out7_7 FIND v(uo_out7) AT=398.0n
.meas tran v_uio_out0_7 FIND v(uio_out0) AT=398.0n
.meas tran v_uio_out1_7 FIND v(uio_out1) AT=398.0n
.meas tran v_uio_out2_7 FIND v(uio_out2) AT=398.0n
.meas tran v_uio_out3_7 FIND v(uio_out3) AT=398.0n
.meas tran v_uio_out4_7 FIND v(uio_out4) AT=398.0n
.meas tran v_uio_out5_7 FIND v(uio_out5) AT=398.0n
.meas tran v_uio_out6_7 FIND v(uio_out6) AT=398.0n
.meas tran v_uio_out7_7 FIND v(uio_out7) AT=398.0n
.meas tran v_uio_oe0_7 FIND v(uio_oe0) AT=398.0n
.meas tran v_uio_oe1_7 FIND v(uio_oe1) AT=398.0n
.meas tran v_uio_oe2_7 FIND v(uio_oe2) AT=398.0n
.meas tran v_uio_oe3_7 FIND v(uio_oe3) AT=398.0n
.meas tran v_uio_oe4_7 FIND v(uio_oe4) AT=398.0n
.meas tran v_uio_oe5_7 FIND v(uio_oe5) AT=398.0n
.meas tran v_uio_oe6_7 FIND v(uio_oe6) AT=398.0n
.meas tran v_uio_oe7_7 FIND v(uio_oe7) AT=398.0n
.meas tran bad0 param='(v_cmp_clk_0<1.3)+(v_ctrl_clk_0>0.5)+(v_ctrl_rst_n_0>0.5)+(v_ctrl_start_0>0.5)+(v_uo_out0_0>0.5)+(v_uo_out1_0>0.5)+(v_uo_out2_0>0.5)+(v_uo_out3_0>0.5)+(v_uo_out4_0>0.5)+(v_uo_out5_0>0.5)+(v_uo_out6_0>0.5)+(v_uo_out7_0>0.5)+(v_uio_out0_0>0.5)+(v_uio_out1_0>0.5)+(v_uio_out2_0>0.5)+(v_uio_out3_0>0.5)+(v_uio_out4_0>0.5)+(v_uio_out5_0>0.5)+(v_uio_out6_0>0.5)+(v_uio_out7_0>0.5)+(v_uio_oe0_0<1.3)+(v_uio_oe1_0<1.3)+(v_uio_oe2_0<1.3)+(v_uio_oe3_0<1.3)'
.meas tran bad1 param='(v_uio_oe4_0>0.5)+(v_uio_oe5_0>0.5)+(v_uio_oe6_0>0.5)+(v_uio_oe7_0>0.5)+(v_cmp_clk_1>0.5)+(v_ctrl_clk_1<1.3)+(v_ctrl_rst_n_1<1.3)+(v_ctrl_start_1>0.5)+(v_uo_out0_1<1.3)+(v_uo_out1_1>0.5)+(v_uo_out2_1<1.3)+(v_uo_out3_1>0.5)+(v_uo_out4_1<1.3)+(v_uo_out5_1>0.5)+(v_uo_out6_1<1.3)+(v_uo_out7_1>0.5)+(v_uio_out0_1<1.3)+(v_uio_out1_1>0.5)+(v_uio_out2_1<1.3)+(v_uio_out3_1>0.5)+(v_uio_out4_1>0.5)+(v_uio_out5_1>0.5)+(v_uio_out6_1>0.5)+(v_uio_out7_1>0.5)'
.meas tran bad2 param='(v_uio_oe0_1<1.3)+(v_uio_oe1_1<1.3)+(v_uio_oe2_1<1.3)+(v_uio_oe3_1<1.3)+(v_uio_oe4_1>0.5)+(v_uio_oe5_1>0.5)+(v_uio_oe6_1>0.5)+(v_uio_oe7_1>0.5)+(v_cmp_clk_2<1.3)+(v_ctrl_clk_2>0.5)+(v_ctrl_rst_n_2>0.5)+(v_ctrl_start_2>0.5)+(v_uo_out0_2>0.5)+(v_uo_out1_2<1.3)+(v_uo_out2_2>0.5)+(v_uo_out3_2<1.3)+(v_uo_out4_2>0.5)+(v_uo_out5_2<1.3)+(v_uo_out6_2>0.5)+(v_uo_out7_2<1.3)+(v_uio_out0_2>0.5)+(v_uio_out1_2<1.3)+(v_uio_out2_2>0.5)+(v_uio_out3_2<1.3)'
.meas tran bad3 param='(v_uio_out4_2>0.5)+(v_uio_out5_2>0.5)+(v_uio_out6_2>0.5)+(v_uio_out7_2>0.5)+(v_uio_oe0_2<1.3)+(v_uio_oe1_2<1.3)+(v_uio_oe2_2<1.3)+(v_uio_oe3_2<1.3)+(v_uio_oe4_2>0.5)+(v_uio_oe5_2>0.5)+(v_uio_oe6_2>0.5)+(v_uio_oe7_2>0.5)+(v_cmp_clk_3>0.5)+(v_ctrl_clk_3<1.3)+(v_ctrl_rst_n_3<1.3)+(v_ctrl_start_3<1.3)+(v_uo_out0_3<1.3)+(v_uo_out1_3<1.3)+(v_uo_out2_3<1.3)+(v_uo_out3_3<1.3)+(v_uo_out4_3<1.3)+(v_uo_out5_3<1.3)+(v_uo_out6_3<1.3)+(v_uo_out7_3<1.3)'
.meas tran bad4 param='(v_uio_out0_3<1.3)+(v_uio_out1_3<1.3)+(v_uio_out2_3<1.3)+(v_uio_out3_3<1.3)+(v_uio_out4_3>0.5)+(v_uio_out5_3>0.5)+(v_uio_out6_3>0.5)+(v_uio_out7_3>0.5)+(v_uio_oe0_3<1.3)+(v_uio_oe1_3<1.3)+(v_uio_oe2_3<1.3)+(v_uio_oe3_3<1.3)+(v_uio_oe4_3>0.5)+(v_uio_oe5_3>0.5)+(v_uio_oe6_3>0.5)+(v_uio_oe7_3>0.5)+(v_cmp_clk_4<1.3)+(v_ctrl_clk_4>0.5)+(v_ctrl_rst_n_4<1.3)+(v_ctrl_start_4>0.5)+(v_uo_out0_4>0.5)+(v_uo_out1_4>0.5)+(v_uo_out2_4>0.5)+(v_uo_out3_4>0.5)'
.meas tran bad5 param='(v_uo_out4_4>0.5)+(v_uo_out5_4>0.5)+(v_uo_out6_4>0.5)+(v_uo_out7_4>0.5)+(v_uio_out0_4>0.5)+(v_uio_out1_4>0.5)+(v_uio_out2_4>0.5)+(v_uio_out3_4>0.5)+(v_uio_out4_4>0.5)+(v_uio_out5_4>0.5)+(v_uio_out6_4>0.5)+(v_uio_out7_4>0.5)+(v_uio_oe0_4<1.3)+(v_uio_oe1_4<1.3)+(v_uio_oe2_4<1.3)+(v_uio_oe3_4<1.3)+(v_uio_oe4_4>0.5)+(v_uio_oe5_4>0.5)+(v_uio_oe6_4>0.5)+(v_uio_oe7_4>0.5)+(v_cmp_clk_5>0.5)+(v_ctrl_clk_5<1.3)+(v_ctrl_rst_n_5>0.5)+(v_ctrl_start_5<1.3)'
.meas tran bad6 param='(v_uo_out0_5<1.3)+(v_uo_out1_5<1.3)+(v_uo_out2_5<1.3)+(v_uo_out3_5<1.3)+(v_uo_out4_5>0.5)+(v_uo_out5_5>0.5)+(v_uo_out6_5>0.5)+(v_uo_out7_5>0.5)+(v_uio_out0_5<1.3)+(v_uio_out1_5>0.5)+(v_uio_out2_5>0.5)+(v_uio_out3_5<1.3)+(v_uio_out4_5>0.5)+(v_uio_out5_5>0.5)+(v_uio_out6_5>0.5)+(v_uio_out7_5>0.5)+(v_uio_oe0_5<1.3)+(v_uio_oe1_5<1.3)+(v_uio_oe2_5<1.3)+(v_uio_oe3_5<1.3)+(v_uio_oe4_5>0.5)+(v_uio_oe5_5>0.5)+(v_uio_oe6_5>0.5)+(v_uio_oe7_5>0.5)'
.meas tran bad7 param='(v_cmp_clk_6<1.3)+(v_ctrl_clk_6>0.5)+(v_ctrl_rst_n_6<1.3)+(v_ctrl_start_6<1.3)+(v_uo_out0_6>0.5)+(v_uo_out1_6>0.5)+(v_uo_out2_6>0.5)+(v_uo_out3_6>0.5)+(v_uo_out4_6<1.3)+(v_uo_out5_6<1.3)+(v_uo_out6_6<1.3)+(v_uo_out7_6<1.3)+(v_uio_out0_6>0.5)+(v_uio_out1_6<1.3)+(v_uio_out2_6<1.3)+(v_uio_out3_6>0.5)+(v_uio_out4_6>0.5)+(v_uio_out5_6>0.5)+(v_uio_out6_6>0.5)+(v_uio_out7_6>0.5)+(v_uio_oe0_6<1.3)+(v_uio_oe1_6<1.3)+(v_uio_oe2_6<1.3)+(v_uio_oe3_6<1.3)'
.meas tran bad8 param='(v_uio_oe4_6>0.5)+(v_uio_oe5_6>0.5)+(v_uio_oe6_6>0.5)+(v_uio_oe7_6>0.5)+(v_cmp_clk_7>0.5)+(v_ctrl_clk_7<1.3)+(v_ctrl_rst_n_7<1.3)+(v_ctrl_start_7>0.5)+(v_uo_out0_7>0.5)+(v_uo_out1_7>0.5)+(v_uo_out2_7<1.3)+(v_uo_out3_7<1.3)+(v_uo_out4_7<1.3)+(v_uo_out5_7<1.3)+(v_uo_out6_7>0.5)+(v_uo_out7_7>0.5)+(v_uio_out0_7<1.3)+(v_uio_out1_7<1.3)+(v_uio_out2_7>0.5)+(v_uio_out3_7>0.5)+(v_uio_out4_7>0.5)+(v_uio_out5_7>0.5)+(v_uio_out6_7>0.5)+(v_uio_out7_7>0.5)'
.meas tran bad9 param='(v_uio_oe0_7<1.3)+(v_uio_oe1_7<1.3)+(v_uio_oe2_7<1.3)+(v_uio_oe3_7<1.3)+(v_uio_oe4_7>0.5)+(v_uio_oe5_7>0.5)+(v_uio_oe6_7>0.5)+(v_uio_oe7_7>0.5)'
.meas tran bad param='bad0+bad1+bad2+bad3+bad4+bad5+bad6+bad7+bad8+bad9'
.meas tran t_cmpclk TRIG v(clk) VAL=0.9 RISE=1 TARG v(cmp_clk) VAL=0.9 FALL=1
.meas tran t_ctrlclk TRIG v(clk) VAL=0.9 RISE=1 TARG v(ctrl_clk) VAL=0.9 RISE=1
.meas tran t_cmpclk_r TRIG v(clk) VAL=0.9 FALL=1 TARG v(cmp_clk) VAL=0.9 RISE=1
.meas tran t_uo TRIG v(dout0) VAL=0.9 RISE=1 TARG v(uo_out0) VAL=0.9 RISE=1
.meas tran t_start TRIG v(ena) VAL=0.9 RISE=2 TARG v(ctrl_start) VAL=0.9 RISE=1
.meas tran tpd_max param='max(max(t_cmpclk,t_cmpclk_r),max(t_ctrlclk,t_start))'
.meas tran idd AVG i(Vdd) FROM=0 TO=400n"}
C {devices/lab_pin.sym} -90 -150 3 0 {name=l1 lab=clk}
C {devices/lab_pin.sym} -90 -130 3 0 {name=l2 lab=rst_n}
C {devices/lab_pin.sym} -90 -110 3 0 {name=l3 lab=ena}
C {devices/lab_pin.sym} -90 -90 0 0 {name=l4 lab=ui_in0}
C {devices/lab_pin.sym} -90 -70 0 0 {name=l5 lab=dout0}
C {devices/lab_pin.sym} -90 -50 0 0 {name=l6 lab=dout1}
C {devices/lab_pin.sym} -90 -30 0 0 {name=l7 lab=dout2}
C {devices/lab_pin.sym} -90 -10 0 0 {name=l8 lab=dout3}
C {devices/lab_pin.sym} -90 10 0 0 {name=l9 lab=dout4}
C {devices/lab_pin.sym} -90 30 0 0 {name=l10 lab=dout5}
C {devices/lab_pin.sym} -90 50 0 0 {name=l11 lab=dout6}
C {devices/lab_pin.sym} -90 70 0 0 {name=l12 lab=dout7}
C {devices/lab_pin.sym} -90 90 0 0 {name=l13 lab=done}
C {devices/lab_pin.sym} -90 110 1 0 {name=l14 lab=busy}
C {devices/lab_pin.sym} -90 130 1 0 {name=l15 lab=sample}
C {devices/lab_pin.sym} -90 150 1 0 {name=l16 lab=cmp}
C {devices/lab_pin.sym} 90 -270 3 0 {name=l17 lab=cmp_clk}
C {devices/lab_pin.sym} 90 -250 3 0 {name=l18 lab=ctrl_clk}
C {devices/lab_pin.sym} 90 -230 3 0 {name=l19 lab=ctrl_rst_n}
C {devices/lab_pin.sym} 90 -210 3 0 {name=l20 lab=ctrl_start}
C {devices/lab_pin.sym} 90 -190 3 0 {name=l21 lab=uo_out0}
C {devices/lab_pin.sym} 90 -170 3 0 {name=l22 lab=uo_out1}
C {devices/lab_pin.sym} 90 -150 3 0 {name=l23 lab=uo_out2}
C {devices/lab_pin.sym} 90 -130 3 0 {name=l24 lab=uo_out3}
C {devices/lab_pin.sym} 90 -110 3 0 {name=l25 lab=uo_out4}
C {devices/lab_pin.sym} 90 -90 0 1 {name=l26 lab=uo_out5}
C {devices/lab_pin.sym} 90 -70 0 1 {name=l27 lab=uo_out6}
C {devices/lab_pin.sym} 90 -50 0 1 {name=l28 lab=uo_out7}
C {devices/lab_pin.sym} 90 -30 0 1 {name=l29 lab=uio_out0}
C {devices/lab_pin.sym} 90 -10 0 1 {name=l30 lab=uio_out1}
C {devices/lab_pin.sym} 90 10 0 1 {name=l31 lab=uio_out2}
C {devices/lab_pin.sym} 90 30 0 1 {name=l32 lab=uio_out3}
C {devices/lab_pin.sym} 90 50 0 1 {name=l33 lab=uio_out4}
C {devices/lab_pin.sym} 90 70 0 1 {name=l34 lab=uio_out5}
C {devices/lab_pin.sym} 90 90 0 1 {name=l35 lab=uio_out6}
C {devices/lab_pin.sym} 90 110 1 0 {name=l36 lab=uio_out7}
C {devices/lab_pin.sym} 90 130 1 0 {name=l37 lab=uio_oe0}
C {devices/lab_pin.sym} 90 150 1 0 {name=l38 lab=uio_oe1}
C {devices/lab_pin.sym} 90 170 1 0 {name=l39 lab=uio_oe2}
C {devices/lab_pin.sym} 90 190 1 0 {name=l40 lab=uio_oe3}
C {devices/lab_pin.sym} 90 210 1 0 {name=l41 lab=uio_oe4}
C {devices/lab_pin.sym} 90 230 1 0 {name=l42 lab=uio_oe5}
C {devices/lab_pin.sym} 90 250 1 0 {name=l43 lab=uio_oe6}
C {devices/lab_pin.sym} 90 270 1 0 {name=l44 lab=uio_oe7}
C {devices/lab_pin.sym} 0 -320 3 0 {name=l45 lab=VPWR}
C {devices/lab_pin.sym} 0 320 1 0 {name=l46 lab=0}
C {devices/lab_pin.sym} 600 -30 3 0 {name=l47 lab=VPWR}
C {devices/lab_pin.sym} 600 30 1 0 {name=l48 lab=0}
C {devices/lab_pin.sym} 900 -30 3 0 {name=l49 lab=clk}
C {devices/lab_pin.sym} 900 30 1 0 {name=l50 lab=0}
C {devices/lab_pin.sym} 1050 -30 3 0 {name=l51 lab=rst_n}
C {devices/lab_pin.sym} 1050 30 1 0 {name=l52 lab=0}
C {devices/lab_pin.sym} 1200 -30 3 0 {name=l53 lab=ena}
C {devices/lab_pin.sym} 1200 30 1 0 {name=l54 lab=0}
C {devices/lab_pin.sym} 1350 -30 3 0 {name=l55 lab=ui_in0}
C {devices/lab_pin.sym} 1350 30 1 0 {name=l56 lab=0}
C {devices/lab_pin.sym} 1500 -30 3 0 {name=l57 lab=done}
C {devices/lab_pin.sym} 1500 30 1 0 {name=l58 lab=0}
C {devices/lab_pin.sym} 1650 -30 3 0 {name=l59 lab=busy}
C {devices/lab_pin.sym} 1650 30 1 0 {name=l60 lab=0}
C {devices/lab_pin.sym} 1800 -30 3 0 {name=l61 lab=sample}
C {devices/lab_pin.sym} 1800 30 1 0 {name=l62 lab=0}
C {devices/lab_pin.sym} 1950 -30 3 0 {name=l63 lab=cmp}
C {devices/lab_pin.sym} 1950 30 1 0 {name=l64 lab=0}
C {devices/lab_pin.sym} 900 270 3 0 {name=l65 lab=dout0}
C {devices/lab_pin.sym} 900 330 1 0 {name=l66 lab=0}
C {devices/lab_pin.sym} 1050 270 3 0 {name=l67 lab=dout1}
C {devices/lab_pin.sym} 1050 330 1 0 {name=l68 lab=0}
C {devices/lab_pin.sym} 1200 270 3 0 {name=l69 lab=dout2}
C {devices/lab_pin.sym} 1200 330 1 0 {name=l70 lab=0}
C {devices/lab_pin.sym} 1350 270 3 0 {name=l71 lab=dout3}
C {devices/lab_pin.sym} 1350 330 1 0 {name=l72 lab=0}
C {devices/lab_pin.sym} 1500 270 3 0 {name=l73 lab=dout4}
C {devices/lab_pin.sym} 1500 330 1 0 {name=l74 lab=0}
C {devices/lab_pin.sym} 1650 270 3 0 {name=l75 lab=dout5}
C {devices/lab_pin.sym} 1650 330 1 0 {name=l76 lab=0}
C {devices/lab_pin.sym} 1800 270 3 0 {name=l77 lab=dout6}
C {devices/lab_pin.sym} 1800 330 1 0 {name=l78 lab=0}
C {devices/lab_pin.sym} 1950 270 3 0 {name=l79 lab=dout7}
C {devices/lab_pin.sym} 1950 330 1 0 {name=l80 lab=0}
C {devices/lab_pin.sym} 900 870 3 0 {name=l81 lab=cmp_clk}
C {devices/lab_pin.sym} 900 930 1 0 {name=l82 lab=0}
C {devices/lab_pin.sym} 1050 870 3 0 {name=l83 lab=ctrl_clk}
C {devices/lab_pin.sym} 1050 930 1 0 {name=l84 lab=0}
C {devices/lab_pin.sym} 1200 870 3 0 {name=l85 lab=ctrl_rst_n}
C {devices/lab_pin.sym} 1200 930 1 0 {name=l86 lab=0}
C {devices/lab_pin.sym} 1350 870 3 0 {name=l87 lab=ctrl_start}
C {devices/lab_pin.sym} 1350 930 1 0 {name=l88 lab=0}
C {devices/lab_pin.sym} 900 1170 3 0 {name=l89 lab=uo_out0}
C {devices/lab_pin.sym} 900 1230 1 0 {name=l90 lab=0}
C {devices/lab_pin.sym} 1050 1170 3 0 {name=l91 lab=uo_out1}
C {devices/lab_pin.sym} 1050 1230 1 0 {name=l92 lab=0}
C {devices/lab_pin.sym} 1200 1170 3 0 {name=l93 lab=uo_out2}
C {devices/lab_pin.sym} 1200 1230 1 0 {name=l94 lab=0}
C {devices/lab_pin.sym} 1350 1170 3 0 {name=l95 lab=uo_out3}
C {devices/lab_pin.sym} 1350 1230 1 0 {name=l96 lab=0}
C {devices/lab_pin.sym} 1500 1170 3 0 {name=l97 lab=uo_out4}
C {devices/lab_pin.sym} 1500 1230 1 0 {name=l98 lab=0}
C {devices/lab_pin.sym} 1650 1170 3 0 {name=l99 lab=uo_out5}
C {devices/lab_pin.sym} 1650 1230 1 0 {name=l100 lab=0}
C {devices/lab_pin.sym} 1800 1170 3 0 {name=l101 lab=uo_out6}
C {devices/lab_pin.sym} 1800 1230 1 0 {name=l102 lab=0}
C {devices/lab_pin.sym} 1950 1170 3 0 {name=l103 lab=uo_out7}
C {devices/lab_pin.sym} 1950 1230 1 0 {name=l104 lab=0}
C {devices/lab_pin.sym} 2100 1170 3 0 {name=l105 lab=uio_out0}
C {devices/lab_pin.sym} 2100 1230 1 0 {name=l106 lab=0}
C {devices/lab_pin.sym} 2250 1170 3 0 {name=l107 lab=uio_out1}
C {devices/lab_pin.sym} 2250 1230 1 0 {name=l108 lab=0}
C {devices/lab_pin.sym} 2400 1170 3 0 {name=l109 lab=uio_out2}
C {devices/lab_pin.sym} 2400 1230 1 0 {name=l110 lab=0}
C {devices/lab_pin.sym} 2550 1170 3 0 {name=l111 lab=uio_out3}
C {devices/lab_pin.sym} 2550 1230 1 0 {name=l112 lab=0}
C {devices/lab_pin.sym} 900 1470 3 0 {name=l113 lab=uio_out4}
C {devices/lab_pin.sym} 900 1530 1 0 {name=l114 lab=0}
C {devices/lab_pin.sym} 1050 1470 3 0 {name=l115 lab=uio_out5}
C {devices/lab_pin.sym} 1050 1530 1 0 {name=l116 lab=0}
C {devices/lab_pin.sym} 1200 1470 3 0 {name=l117 lab=uio_out6}
C {devices/lab_pin.sym} 1200 1530 1 0 {name=l118 lab=0}
C {devices/lab_pin.sym} 1350 1470 3 0 {name=l119 lab=uio_out7}
C {devices/lab_pin.sym} 1350 1530 1 0 {name=l120 lab=0}
C {devices/lab_pin.sym} 1500 1470 3 0 {name=l121 lab=uio_oe0}
C {devices/lab_pin.sym} 1500 1530 1 0 {name=l122 lab=0}
C {devices/lab_pin.sym} 1650 1470 3 0 {name=l123 lab=uio_oe1}
C {devices/lab_pin.sym} 1650 1530 1 0 {name=l124 lab=0}
C {devices/lab_pin.sym} 1800 1470 3 0 {name=l125 lab=uio_oe2}
C {devices/lab_pin.sym} 1800 1530 1 0 {name=l126 lab=0}
C {devices/lab_pin.sym} 1950 1470 3 0 {name=l127 lab=uio_oe3}
C {devices/lab_pin.sym} 1950 1530 1 0 {name=l128 lab=0}
C {devices/lab_pin.sym} 2100 1470 3 0 {name=l129 lab=uio_oe4}
C {devices/lab_pin.sym} 2100 1530 1 0 {name=l130 lab=0}
C {devices/lab_pin.sym} 2250 1470 3 0 {name=l131 lab=uio_oe5}
C {devices/lab_pin.sym} 2250 1530 1 0 {name=l132 lab=0}
C {devices/lab_pin.sym} 2400 1470 3 0 {name=l133 lab=uio_oe6}
C {devices/lab_pin.sym} 2400 1530 1 0 {name=l134 lab=0}
C {devices/lab_pin.sym} 2550 1470 3 0 {name=l135 lab=uio_oe7}
C {devices/lab_pin.sym} 2550 1530 1 0 {name=l136 lab=0}
