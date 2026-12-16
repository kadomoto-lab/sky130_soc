v {xschem version=3.4.5 file_version=1.2
}
G {}
C {devices/ipin.sym} -600 0 0 0 {name=p1 lab=clk}
C {devices/ipin.sym} -600 30 0 0 {name=p2 lab=rst_n}
C {devices/ipin.sym} -600 60 0 0 {name=p3 lab=ena}
C {devices/ipin.sym} -600 90 0 0 {name=p4 lab=ui_in[4]}
C {devices/ipin.sym} -600 120 0 0 {name=p5 lab=ui_in[3]}
C {devices/ipin.sym} -600 150 0 0 {name=p6 lab=ui_in[2]}
C {devices/ipin.sym} -600 180 0 0 {name=p7 lab=ui_in[1]}
C {devices/ipin.sym} -600 210 0 0 {name=p8 lab=ui_in[0]}
C {devices/opin.sym} -400 240 0 0 {name=p9 lab=uo_out[7]}
C {devices/opin.sym} -400 270 0 0 {name=p10 lab=uo_out[6]}
C {devices/opin.sym} -400 300 0 0 {name=p11 lab=uo_out[5]}
C {devices/opin.sym} -400 330 0 0 {name=p12 lab=uo_out[4]}
C {devices/opin.sym} -400 360 0 0 {name=p13 lab=uo_out[3]}
C {devices/opin.sym} -400 390 0 0 {name=p14 lab=uo_out[2]}
C {devices/opin.sym} -400 420 0 0 {name=p15 lab=uo_out[1]}
C {devices/opin.sym} -400 450 0 0 {name=p16 lab=uo_out[0]}
C {devices/ipin.sym} -600 480 0 0 {name=p17 lab=vco}
C {devices/ipin.sym} -600 510 0 0 {name=p18 lab=fb}
C {devices/ipin.sym} -600 540 0 0 {name=p19 lab=fb_tick}
C {devices/opin.sym} -400 570 0 0 {name=p20 lab=ref_pfd}
C {devices/opin.sym} -400 600 0 0 {name=p21 lab=fb_pfd}
C {devices/opin.sym} -400 630 0 0 {name=p22 lab=dclk}
C {devices/opin.sym} -400 660 0 0 {name=p23 lab=drst_n}
C {devices/opin.sym} -400 690 0 0 {name=p24 lab=den}
C {devices/opin.sym} -400 720 0 0 {name=p25 lab=div[2]}
C {devices/opin.sym} -400 750 0 0 {name=p26 lab=div[1]}
C {devices/opin.sym} -400 780 0 0 {name=p27 lab=div[0]}
C {devices/opin.sym} -400 810 0 0 {name=p28 lab=tap_en}
C {devices/opin.sym} -400 840 0 0 {name=p29 lab=tap_en_n}
C {devices/iopin.sym} -400 870 0 0 {name=p30 lab=VPWR}
C {devices/iopin.sym} -400 900 0 0 {name=p31 lab=VGND}
C {devices/vsource.sym} -1200 0 0 0 {name=Va0 value=0 savecurrent=false}
C {devices/vsource.sym} -1200 40 0 0 {name=Va1 value=0 savecurrent=false}
C {devices/vsource.sym} -1200 80 0 0 {name=Va2 value=0 savecurrent=false}
C {devices/vsource.sym} -1200 120 0 0 {name=Va3 value=0 savecurrent=false}
C {devices/vsource.sym} -1200 160 0 0 {name=Va4 value=0 savecurrent=false}
C {devices/vsource.sym} -1200 200 0 0 {name=Va5 value=0 savecurrent=false}
C {devices/vsource.sym} -1200 240 0 0 {name=Va6 value=0 savecurrent=false}
C {devices/vsource.sym} -1200 280 0 0 {name=Va7 value=0 savecurrent=false}
C {devices/vsource.sym} -1200 320 0 0 {name=Va8 value=0 savecurrent=false}
C {devices/vsource.sym} -1200 360 0 0 {name=Va9 value=0 savecurrent=false}
C {devices/vsource.sym} -1200 400 0 0 {name=Va10 value=0 savecurrent=false}
C {devices/vsource.sym} -1200 440 0 0 {name=Va11 value=0 savecurrent=false}
C {devices/vsource.sym} -1200 480 0 0 {name=Va12 value=0 savecurrent=false}
C {devices/vsource.sym} -1200 520 0 0 {name=Va13 value=0 savecurrent=false}
C {devices/vsource.sym} -1200 560 0 0 {name=Va14 value=0 savecurrent=false}
C {devices/vsource.sym} -1200 600 0 0 {name=Va15 value=0 savecurrent=false}
C {devices/capa.sym} -1600 900 0 0 {name=Cvco value=10f m=1}
C {devices/code_shown.sym} 0 -1200 0 0 {name=beh
only_toplevel=false
value="* tt_pll_glue behavioural stand-in
aadc [clk rst_n ena u0 u1 u2 u3 u4 vco fb fb_tick] [clk_d rstn_d ena_d u0_d u1_d u2_d u3_d u4_d vco_d fb_d tick_d] adcb
apu d_one dpu
apd d_zero dpd
ainr rstn_d nrst_d dinv
* VCO domain: /8 prescaler (dclk) and /64 monitor
ap0 d_one vco_d NULL nrst_d p0 np0 dtff
ap1 d_one np0 NULL nrst_d p1 np1 dtff
ap2 d_one np1 NULL nrst_d p2 np2 dtff
am0 d_one np2 NULL nrst_d m0 nm0 dtff
am1 d_one nm0 NULL nrst_d m1 nm1 dtff
am2 d_one nm1 NULL nrst_d m2 nm2 dtff
* reference domain: loop_en & ena, 2-flop synchroniser -> run
aand0 [u0_d ena_d] req_d dand
as1 req_d clk_d NULL nrst_d s1 ns1 dff
as2 s1 clk_d NULL nrst_d run_d nrun_d dff
* REF gate (dlclkp: latch transparent while clk is low)
ainc clk_d nclk_d dinv
arl run_d nclk_d NULL nrst_d rl_d nrl_d dlat
ara [clk_d rl_d] refg_d dand
* fb_en: run on the falling clk edge; FB gate (latch transparent while fb is low)
afe run_d nclk_d NULL nrst_d fben_d nfben_d dff
ainf fb_d nfb_d dinv
afbl fben_d nfb_d NULL nrst_d fbl_d nfbl_d dlat
afba [fb_d fbl_d] fbg_d dand
* PFD flush: f0..f6 count REF cycles with run = 0 (cleared while run = 1 or in reset); flush = f5 & !f6
aflr [run_d nrst_d] flrst_d dor
af0 d_one clk_d NULL flrst_d f0 nf0 dff
af1 f0 clk_d NULL flrst_d f1 nf1 dff
af2 f1 clk_d NULL flrst_d f2 nf2 dff
af3 f2 clk_d NULL flrst_d f3 nf3 dff
af4 f3 clk_d NULL flrst_d f4 nf4 dff
af5 f4 clk_d NULL flrst_d f5 nf5 dff
af6 f5 clk_d NULL flrst_d f6 nf6 dff
afl [f5 nf6] flush_d dand
aorr [refg_d flush_d] refp_d dor
aorf [fbg_d flush_d] fbp_d dor
* dclk domain: reset release and divider enable (2-flop synchronisers)
ar1 d_one p2 NULL nrst_d r1 nr1 dff
ar2 r1 p2 NULL nrst_d drstn_d ndrstn_d dff
ae1 run_d p2 NULL nrst_d e1 ne1 dff
ae2 e1 p2 NULL nrst_d den_d nden_d dff
* div = ui_in[4:2] clamped to 2..4; tap_en_n
acl0 [u2_d u3_d u4_d] c0_d lutc0
acl1 [u2_d u3_d u4_d] c1_d lutc1
acl2 [u2_d u3_d u4_d] c2_d lutc2
aint u1_d nu1_d dinv
adac [refp_d fbp_d p2 drstn_d den_d u1_d nu1_d c2_d c1_d c0_d fbp_d p2 m2 d_zero refp_d run_d d_zero d_zero] [ref_pfd fb_pfd dclk drst_n den tap_en tap_en_n dv2 dv1 dv0 o0 o1 o2 o3 o4 o5 o6 o7] dacb
.model lutc0 d_lut(table_values=\\"00010000\\")
.model lutc1 d_lut(table_values=\\"11110000\\")
.model lutc2 d_lut(table_values=\\"00001111\\")
.model dor d_or(rise_delay=30p fall_delay=30p)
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
C {devices/lab_pin.sym} -1200 -30 3 0 {name=l1 lab=ui_in[0]}
C {devices/lab_pin.sym} -1200 30 1 0 {name=l2 lab=u0}
C {devices/lab_pin.sym} -1200 10 3 0 {name=l3 lab=ui_in[1]}
C {devices/lab_pin.sym} -1200 70 1 0 {name=l4 lab=u1}
C {devices/lab_pin.sym} -1200 50 3 0 {name=l5 lab=ui_in[2]}
C {devices/lab_pin.sym} -1200 110 1 0 {name=l6 lab=u2}
C {devices/lab_pin.sym} -1200 90 3 0 {name=l7 lab=ui_in[3]}
C {devices/lab_pin.sym} -1200 150 1 0 {name=l8 lab=u3}
C {devices/lab_pin.sym} -1200 130 3 0 {name=l9 lab=ui_in[4]}
C {devices/lab_pin.sym} -1200 190 1 0 {name=l10 lab=u4}
C {devices/lab_pin.sym} -1200 170 3 0 {name=l11 lab=uo_out[0]}
C {devices/lab_pin.sym} -1200 230 1 0 {name=l12 lab=o0}
C {devices/lab_pin.sym} -1200 210 3 0 {name=l13 lab=uo_out[1]}
C {devices/lab_pin.sym} -1200 270 1 0 {name=l14 lab=o1}
C {devices/lab_pin.sym} -1200 250 3 0 {name=l15 lab=uo_out[2]}
C {devices/lab_pin.sym} -1200 310 1 0 {name=l16 lab=o2}
C {devices/lab_pin.sym} -1200 290 3 0 {name=l17 lab=uo_out[3]}
C {devices/lab_pin.sym} -1200 350 1 0 {name=l18 lab=o3}
C {devices/lab_pin.sym} -1200 330 3 0 {name=l19 lab=uo_out[4]}
C {devices/lab_pin.sym} -1200 390 1 0 {name=l20 lab=o4}
C {devices/lab_pin.sym} -1200 370 3 0 {name=l21 lab=uo_out[5]}
C {devices/lab_pin.sym} -1200 430 1 0 {name=l22 lab=o5}
C {devices/lab_pin.sym} -1200 410 3 0 {name=l23 lab=uo_out[6]}
C {devices/lab_pin.sym} -1200 470 1 0 {name=l24 lab=o6}
C {devices/lab_pin.sym} -1200 450 3 0 {name=l25 lab=uo_out[7]}
C {devices/lab_pin.sym} -1200 510 1 0 {name=l26 lab=o7}
C {devices/lab_pin.sym} -1200 490 3 0 {name=l27 lab=div[0]}
C {devices/lab_pin.sym} -1200 550 1 0 {name=l28 lab=dv0}
C {devices/lab_pin.sym} -1200 530 3 0 {name=l29 lab=div[1]}
C {devices/lab_pin.sym} -1200 590 1 0 {name=l30 lab=dv1}
C {devices/lab_pin.sym} -1200 570 3 0 {name=l31 lab=div[2]}
C {devices/lab_pin.sym} -1200 630 1 0 {name=l32 lab=dv2}
C {devices/lab_pin.sym} -1600 870 3 0 {name=l33 lab=vco}
C {devices/lab_pin.sym} -1600 930 1 0 {name=l34 lab=VGND}
