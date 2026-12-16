v {xschem version=3.4.5 file_version=1.2
}
G {}
C {devices/vsource.sym} 0 0 0 0 {name=Vdd value="PWL(0 0 10n 0 110n 1.8)" savecurrent=false}
C {devices/vsource.sym} 400 0 0 0 {name=Vref value="PULSE(0 1.8 205n 200p 200p 56.9429n 114.2857n)" savecurrent=false}
C {devices/vsource.sym} 800 0 0 0 {name=Vrst value="PWL(0 0 300n 0 301n 1.8 14.0u 1.8 14.001u 0 14.200u 0 14.201u 1.8)" savecurrent=false}
C {devices/vsource.sym} 1200 0 0 0 {name=Vena value=1.8 savecurrent=false}
C {devices/vsource.sym} 1600 0 0 0 {name=Vlen value="PWL(0 1.8 14.0u 1.8 14.001u 0)" savecurrent=false}
C {devices/vsource.sym} 2000 0 0 0 {name=Vtap value="PWL(0 0 15.5u 0 15.501u 1.8)" savecurrent=false}
C {devices/vsource.sym} 0 400 0 0 {name=Vdiv0 value=0 savecurrent=false}
C {devices/vsource.sym} 400 400 0 0 {name=Vdiv1 value=1.8 savecurrent=false}
C {devices/vsource.sym} 800 400 0 0 {name=Vdiv2 value=0 savecurrent=false}
C {devices/res.sym} 1200 400 0 0 {name=Rpin value=500 m=1}
C {devices/capa.sym} 1600 400 0 0 {name=Cpin value=2p m=1}
C {devices/res.sym} 2000 400 0 0 {name=Rsrc value=50 m=1}
C {devices/vsource.sym} 0 800 0 0 {name=Vua value="PWL(0 0.7 18.0u 0.7 18.001u 0.9 20.5u 0.9 20.501u 1.1)" savecurrent=false}
C {soc_tt_pll/tt_pll/tt_pll.sym} 400 800 0 0 {name=x1}
C {devices/capa.sym} 800 800 0 0 {name=Cuo0 value=5f m=1}
C {devices/capa.sym} 1200 800 0 0 {name=Cuo1 value=5f m=1}
C {devices/capa.sym} 1600 800 0 0 {name=Cuo2 value=5f m=1}
C {devices/capa.sym} 2000 800 0 0 {name=Cuo3 value=5f m=1}
C {devices/capa.sym} 0 1200 0 0 {name=Cuo4 value=5f m=1}
C {devices/capa.sym} 400 1200 0 0 {name=Cuo5 value=5f m=1}
C {devices/capa.sym} 800 1200 0 0 {name=Cuo6 value=5f m=1}
C {devices/capa.sym} 1200 1200 0 0 {name=Cuo7 value=5f m=1}
C {devices/code_shown.sym} 0 -1200 0 0 {name=s1
only_toplevel=false
value="* mode rst: open loop at 14.0 us, tap at 15.5 us with ua[0] = 0.7 V, 0.9 V at 18.0 us, 1.1 V at 20.5 us
.tran 50p 23.000u
.option rshunt=1e12
.meas tran ta07 WHEN v(x1.vco)=0.9 TD=16.000u RISE=1
.meas tran tb07 WHEN v(x1.vco)=0.9 TD=16.000u RISE=61
.meas tran f07 param='60/(tb07-ta07)'
.meas tran m07a WHEN v(uo2)=0.9 TD=16.000u RISE=1
.meas tran m07b WHEN v(uo2)=0.9 TD=16.000u RISE=2
.meas tran f6407 param='64/(m07b-m07a)'
.meas tran vc07 AVG v(x1.xana.vctrl) FROM=16.000u TO=17.900u
.meas tran vu07 AVG v(ua0) FROM=16.000u TO=17.900u
.meas tran err07 param='vc07-vu07'
.meas tran ta09 WHEN v(x1.vco)=0.9 TD=18.500u RISE=1
.meas tran tb09 WHEN v(x1.vco)=0.9 TD=18.500u RISE=61
.meas tran f09 param='60/(tb09-ta09)'
.meas tran m09a WHEN v(uo2)=0.9 TD=18.500u RISE=1
.meas tran m09b WHEN v(uo2)=0.9 TD=18.500u RISE=2
.meas tran f6409 param='64/(m09b-m09a)'
.meas tran vc09 AVG v(x1.xana.vctrl) FROM=18.500u TO=20.400u
.meas tran vu09 AVG v(ua0) FROM=18.500u TO=20.400u
.meas tran err09 param='vc09-vu09'
.meas tran ta11 WHEN v(x1.vco)=0.9 TD=21.000u RISE=1
.meas tran tb11 WHEN v(x1.vco)=0.9 TD=21.000u RISE=61
.meas tran f11 param='60/(tb11-ta11)'
.meas tran m11a WHEN v(uo2)=0.9 TD=21.000u RISE=1
.meas tran m11b WHEN v(uo2)=0.9 TD=21.000u RISE=2
.meas tran f6411 param='64/(m11b-m11a)'
.meas tran vc11 AVG v(x1.xana.vctrl) FROM=21.000u TO=22.900u
.meas tran vu11 AVG v(ua0) FROM=21.000u TO=22.900u
.meas tran err11 param='vc11-vu11'
.meas tran kvco param='(f11-f07)/0.4'
.meas tran kvco64 param='(f6411-f6407)/0.4'
.meas tran upmax MAX v(x1.xana.up) FROM=15.200u TO=23.000u
.meas tran dnmax MAX v(x1.xana.dn) FROM=15.200u TO=23.000u
.meas tran vlock AVG v(x1.xana.vctrl) FROM=13.000u TO=14.0u
.meas tran vz_pre AVG v(x1.xana.vz) FROM=15.200u TO=15.500u"}
C {devices/lab_pin.sym} 0 -30 3 0 {name=l1 lab=VDPWR}
C {devices/lab_pin.sym} 0 30 1 0 {name=l2 lab=0}
C {devices/lab_pin.sym} 400 -30 3 0 {name=l3 lab=clk}
C {devices/lab_pin.sym} 400 30 1 0 {name=l4 lab=0}
C {devices/lab_pin.sym} 800 -30 3 0 {name=l5 lab=rst_n}
C {devices/lab_pin.sym} 800 30 1 0 {name=l6 lab=0}
C {devices/lab_pin.sym} 1200 -30 3 0 {name=l7 lab=ena}
C {devices/lab_pin.sym} 1200 30 1 0 {name=l8 lab=0}
C {devices/lab_pin.sym} 1600 -30 3 0 {name=l9 lab=ui0}
C {devices/lab_pin.sym} 1600 30 1 0 {name=l10 lab=0}
C {devices/lab_pin.sym} 2000 -30 3 0 {name=l11 lab=ui1}
C {devices/lab_pin.sym} 2000 30 1 0 {name=l12 lab=0}
C {devices/lab_pin.sym} 0 370 3 0 {name=l13 lab=ui2}
C {devices/lab_pin.sym} 0 430 1 0 {name=l14 lab=0}
C {devices/lab_pin.sym} 400 370 3 0 {name=l15 lab=ui3}
C {devices/lab_pin.sym} 400 430 1 0 {name=l16 lab=0}
C {devices/lab_pin.sym} 800 370 3 0 {name=l17 lab=ui4}
C {devices/lab_pin.sym} 800 430 1 0 {name=l18 lab=0}
C {devices/lab_pin.sym} 1200 370 3 0 {name=l19 lab=ua0}
C {devices/lab_pin.sym} 1200 430 1 0 {name=l20 lab=uapad}
C {devices/lab_pin.sym} 1600 370 3 0 {name=l21 lab=uapad}
C {devices/lab_pin.sym} 1600 430 1 0 {name=l22 lab=0}
C {devices/lab_pin.sym} 2000 370 3 0 {name=l23 lab=uasrc}
C {devices/lab_pin.sym} 2000 430 1 0 {name=l24 lab=uapad}
C {devices/lab_pin.sym} 0 770 3 0 {name=l25 lab=uasrc}
C {devices/lab_pin.sym} 0 830 1 0 {name=l26 lab=0}
C {devices/lab_pin.sym} 310 730 0 0 {name=l27 lab=clk}
C {devices/lab_pin.sym} 310 750 0 0 {name=l28 lab=rst_n}
C {devices/lab_pin.sym} 310 770 0 0 {name=l29 lab=ena}
C {devices/lab_pin.sym} 310 790 0 0 {name=l30 lab=ui0}
C {devices/lab_pin.sym} 310 810 0 0 {name=l31 lab=ui1}
C {devices/lab_pin.sym} 310 830 0 0 {name=l32 lab=ui2}
C {devices/lab_pin.sym} 310 850 0 0 {name=l33 lab=ui3}
C {devices/lab_pin.sym} 310 870 0 0 {name=l34 lab=ui4}
C {devices/lab_pin.sym} 490 560 3 0 {name=l35 lab=uo0}
C {devices/lab_pin.sym} 490 580 3 0 {name=l36 lab=uo1}
C {devices/lab_pin.sym} 490 600 3 0 {name=l37 lab=uo2}
C {devices/lab_pin.sym} 490 620 3 0 {name=l38 lab=uo3}
C {devices/lab_pin.sym} 490 640 3 0 {name=l39 lab=uo4}
C {devices/lab_pin.sym} 490 660 3 0 {name=l40 lab=uo5}
C {devices/lab_pin.sym} 490 680 3 0 {name=l41 lab=uo6}
C {devices/lab_pin.sym} 490 700 3 0 {name=l42 lab=uo7}
C {devices/lab_pin.sym} 490 720 0 1 {name=l43 lab=nc_x1_uio_out_0_}
C {devices/lab_pin.sym} 490 740 0 1 {name=l44 lab=nc_x1_uio_out_1_}
C {devices/lab_pin.sym} 490 760 0 1 {name=l45 lab=nc_x1_uio_out_2_}
C {devices/lab_pin.sym} 490 780 0 1 {name=l46 lab=nc_x1_uio_out_3_}
C {devices/lab_pin.sym} 490 800 0 1 {name=l47 lab=nc_x1_uio_out_4_}
C {devices/lab_pin.sym} 490 820 0 1 {name=l48 lab=nc_x1_uio_out_5_}
C {devices/lab_pin.sym} 490 840 0 1 {name=l49 lab=nc_x1_uio_out_6_}
C {devices/lab_pin.sym} 490 860 0 1 {name=l50 lab=nc_x1_uio_out_7_}
C {devices/lab_pin.sym} 490 880 0 1 {name=l51 lab=nc_x1_uio_oe_0_}
C {devices/lab_pin.sym} 490 900 1 0 {name=l52 lab=nc_x1_uio_oe_1_}
C {devices/lab_pin.sym} 490 920 1 0 {name=l53 lab=nc_x1_uio_oe_2_}
C {devices/lab_pin.sym} 490 940 1 0 {name=l54 lab=nc_x1_uio_oe_3_}
C {devices/lab_pin.sym} 490 960 1 0 {name=l55 lab=nc_x1_uio_oe_4_}
C {devices/lab_pin.sym} 490 980 1 0 {name=l56 lab=nc_x1_uio_oe_5_}
C {devices/lab_pin.sym} 490 1000 1 0 {name=l57 lab=nc_x1_uio_oe_6_}
C {devices/lab_pin.sym} 490 1020 1 0 {name=l58 lab=nc_x1_uio_oe_7_}
C {devices/lab_pin.sym} 490 1040 1 0 {name=l59 lab=ua0}
C {devices/lab_pin.sym} 400 520 3 0 {name=l60 lab=VDPWR}
C {devices/lab_pin.sym} 400 1080 1 0 {name=l61 lab=0}
C {devices/lab_pin.sym} 800 770 3 0 {name=l62 lab=uo0}
C {devices/lab_pin.sym} 800 830 1 0 {name=l63 lab=0}
C {devices/lab_pin.sym} 1200 770 3 0 {name=l64 lab=uo1}
C {devices/lab_pin.sym} 1200 830 1 0 {name=l65 lab=0}
C {devices/lab_pin.sym} 1600 770 3 0 {name=l66 lab=uo2}
C {devices/lab_pin.sym} 1600 830 1 0 {name=l67 lab=0}
C {devices/lab_pin.sym} 2000 770 3 0 {name=l68 lab=uo3}
C {devices/lab_pin.sym} 2000 830 1 0 {name=l69 lab=0}
C {devices/lab_pin.sym} 0 1170 3 0 {name=l70 lab=uo4}
C {devices/lab_pin.sym} 0 1230 1 0 {name=l71 lab=0}
C {devices/lab_pin.sym} 400 1170 3 0 {name=l72 lab=uo5}
C {devices/lab_pin.sym} 400 1230 1 0 {name=l73 lab=0}
C {devices/lab_pin.sym} 800 1170 3 0 {name=l74 lab=uo6}
C {devices/lab_pin.sym} 800 1230 1 0 {name=l75 lab=0}
C {devices/lab_pin.sym} 1200 1170 3 0 {name=l76 lab=uo7}
C {devices/lab_pin.sym} 1200 1230 1 0 {name=l77 lab=0}
