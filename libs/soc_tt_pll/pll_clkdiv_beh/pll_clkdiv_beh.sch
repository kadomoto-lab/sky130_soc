v {xschem version=3.4.5 file_version=1.2
}
G {}
C {devices/ipin.sym} -600 0 0 0 {name=p1 lab=clk}
C {devices/ipin.sym} -600 30 0 0 {name=p2 lab=rst_n}
C {devices/ipin.sym} -600 60 0 0 {name=p3 lab=en}
C {devices/ipin.sym} -600 90 0 0 {name=p4 lab=div[15]}
C {devices/ipin.sym} -600 120 0 0 {name=p5 lab=div[14]}
C {devices/ipin.sym} -600 150 0 0 {name=p6 lab=div[13]}
C {devices/ipin.sym} -600 180 0 0 {name=p7 lab=div[12]}
C {devices/ipin.sym} -600 210 0 0 {name=p8 lab=div[11]}
C {devices/ipin.sym} -600 240 0 0 {name=p9 lab=div[10]}
C {devices/ipin.sym} -600 270 0 0 {name=p10 lab=div[9]}
C {devices/ipin.sym} -600 300 0 0 {name=p11 lab=div[8]}
C {devices/ipin.sym} -600 330 0 0 {name=p12 lab=div[7]}
C {devices/ipin.sym} -600 360 0 0 {name=p13 lab=div[6]}
C {devices/ipin.sym} -600 390 0 0 {name=p14 lab=div[5]}
C {devices/ipin.sym} -600 420 0 0 {name=p15 lab=div[4]}
C {devices/ipin.sym} -600 450 0 0 {name=p16 lab=div[3]}
C {devices/ipin.sym} -600 480 0 0 {name=p17 lab=div[2]}
C {devices/ipin.sym} -600 510 0 0 {name=p18 lab=div[1]}
C {devices/ipin.sym} -600 540 0 0 {name=p19 lab=div[0]}
C {devices/opin.sym} -400 570 0 0 {name=p20 lab=clk_out}
C {devices/opin.sym} -400 600 0 0 {name=p21 lab=tick}
C {devices/iopin.sym} -400 630 0 0 {name=p22 lab=VPWR}
C {devices/iopin.sym} -400 660 0 0 {name=p23 lab=VGND}
C {devices/vsource.sym} -1200 0 0 0 {name=Va0 value=0 savecurrent=false}
C {devices/vsource.sym} -1200 40 0 0 {name=Va1 value=0 savecurrent=false}
C {devices/vsource.sym} -1200 80 0 0 {name=Va2 value=0 savecurrent=false}
C {devices/res.sym} -1600 120 0 0 {name=Rdv3 value=1G m=1}
C {devices/res.sym} -1600 160 0 0 {name=Rdv4 value=1G m=1}
C {devices/res.sym} -1600 200 0 0 {name=Rdv5 value=1G m=1}
C {devices/res.sym} -1600 240 0 0 {name=Rdv6 value=1G m=1}
C {devices/res.sym} -1600 280 0 0 {name=Rdv7 value=1G m=1}
C {devices/res.sym} -1600 320 0 0 {name=Rdv8 value=1G m=1}
C {devices/res.sym} -1600 360 0 0 {name=Rdv9 value=1G m=1}
C {devices/res.sym} -1600 400 0 0 {name=Rdv10 value=1G m=1}
C {devices/res.sym} -1600 440 0 0 {name=Rdv11 value=1G m=1}
C {devices/res.sym} -1600 480 0 0 {name=Rdv12 value=1G m=1}
C {devices/res.sym} -1600 520 0 0 {name=Rdv13 value=1G m=1}
C {devices/res.sym} -1600 560 0 0 {name=Rdv14 value=1G m=1}
C {devices/res.sym} -1600 600 0 0 {name=Rdv15 value=1G m=1}
C {devices/code_shown.sym} 0 -1200 0 0 {name=beh
only_toplevel=false
value="* dig_clk_div behavioural stand-in (div < 8)
aadc [clk rst_n en dv0 dv1 dv2] [clk_d rstn_d en_d d0 d1 d2] adcb
ainr rstn_d nrst_d dinv
al0 [en_d c0 c1 c2 d0 d1 d2] n0 lut0
al1 [en_d c0 c1 c2 d0 d1 d2] n1 lut1
al2 [en_d c0 c1 c2 d0 d1 d2] n2 lut2
alq [en_d c0 c1 c2 d0 d1 d2 q] nq lutq
alt [en_d c0 c1 c2] nt lutt
af0 n0 clk_d NULL nrst_d c0 nc0 dff
af1 n1 clk_d NULL nrst_d c1 nc1 dff
af2 n2 clk_d NULL nrst_d c2 nc2 dff
afq nq clk_d NULL nrst_d q nq_b dff
aft nt clk_d NULL nrst_d t nt_b dff
adac [q t] [clk_out tick] dacb
.model lut0 d_lut(table_values=\\"01000000000000000100000000000000010000000000000001000000000000000100010000000000010001000000000001000100010000000100010001000000\\")
.model lut1 d_lut(table_values=\\"00000000000000000000000000000000000000000000000000010000000000000001010000000000000101000000000000010100000000000001010000010000\\")
.model lut2 d_lut(table_values=\\"00000000000000000000000000000000000000000000000000000000000000000000000000000000000000010000000000000001010000000000000101010000\\")
.model lutq d_lut(table_values=\\"0100000000000000010000000000000001000000000000000100000000000000010000000000000001000000000000000100000000000000010000000000000001000101010101010100010101010101010001010101010101000101010101010101000101010101010100010101010101010100010101010101010001010101\\")
.model lutt d_lut(table_values=\\"0100000000000000\\")
.model adcb adc_bridge(in_low=0.7 in_high=1.1)
.model dacb dac_bridge(out_low=0 out_high=1.8 t_rise=100p t_fall=100p)
.model dinv d_inverter(rise_delay=20p fall_delay=20p)
.model dand d_and(rise_delay=30p fall_delay=30p)
.model dbuf d_buffer(rise_delay=20p fall_delay=20p)
.model dpu d_pullup
.model dpd d_pulldown
.model dff d_dff(clk_delay=150p set_delay=150p reset_delay=150p rise_delay=10p fall_delay=10p)
.model dtff d_tff(clk_delay=150p set_delay=150p reset_delay=150p rise_delay=10p fall_delay=10p)
.model dlat d_dlatch(data_delay=100p enable_delay=100p set_delay=100p reset_delay=100p rise_delay=10p fall_delay=10p)"}
C {devices/lab_pin.sym} -1200 -30 3 0 {name=l1 lab=div[0]}
C {devices/lab_pin.sym} -1200 30 1 0 {name=l2 lab=dv0}
C {devices/lab_pin.sym} -1200 10 3 0 {name=l3 lab=div[1]}
C {devices/lab_pin.sym} -1200 70 1 0 {name=l4 lab=dv1}
C {devices/lab_pin.sym} -1200 50 3 0 {name=l5 lab=div[2]}
C {devices/lab_pin.sym} -1200 110 1 0 {name=l6 lab=dv2}
C {devices/lab_pin.sym} -1600 90 3 0 {name=l7 lab=div[3]}
C {devices/lab_pin.sym} -1600 150 1 0 {name=l8 lab=VGND}
C {devices/lab_pin.sym} -1600 130 3 0 {name=l9 lab=div[4]}
C {devices/lab_pin.sym} -1600 190 1 0 {name=l10 lab=VGND}
C {devices/lab_pin.sym} -1600 170 3 0 {name=l11 lab=div[5]}
C {devices/lab_pin.sym} -1600 230 1 0 {name=l12 lab=VGND}
C {devices/lab_pin.sym} -1600 210 3 0 {name=l13 lab=div[6]}
C {devices/lab_pin.sym} -1600 270 1 0 {name=l14 lab=VGND}
C {devices/lab_pin.sym} -1600 250 3 0 {name=l15 lab=div[7]}
C {devices/lab_pin.sym} -1600 310 1 0 {name=l16 lab=VGND}
C {devices/lab_pin.sym} -1600 290 3 0 {name=l17 lab=div[8]}
C {devices/lab_pin.sym} -1600 350 1 0 {name=l18 lab=VGND}
C {devices/lab_pin.sym} -1600 330 3 0 {name=l19 lab=div[9]}
C {devices/lab_pin.sym} -1600 390 1 0 {name=l20 lab=VGND}
C {devices/lab_pin.sym} -1600 370 3 0 {name=l21 lab=div[10]}
C {devices/lab_pin.sym} -1600 430 1 0 {name=l22 lab=VGND}
C {devices/lab_pin.sym} -1600 410 3 0 {name=l23 lab=div[11]}
C {devices/lab_pin.sym} -1600 470 1 0 {name=l24 lab=VGND}
C {devices/lab_pin.sym} -1600 450 3 0 {name=l25 lab=div[12]}
C {devices/lab_pin.sym} -1600 510 1 0 {name=l26 lab=VGND}
C {devices/lab_pin.sym} -1600 490 3 0 {name=l27 lab=div[13]}
C {devices/lab_pin.sym} -1600 550 1 0 {name=l28 lab=VGND}
C {devices/lab_pin.sym} -1600 530 3 0 {name=l29 lab=div[14]}
C {devices/lab_pin.sym} -1600 590 1 0 {name=l30 lab=VGND}
C {devices/lab_pin.sym} -1600 570 3 0 {name=l31 lab=div[15]}
C {devices/lab_pin.sym} -1600 630 1 0 {name=l32 lab=VGND}
