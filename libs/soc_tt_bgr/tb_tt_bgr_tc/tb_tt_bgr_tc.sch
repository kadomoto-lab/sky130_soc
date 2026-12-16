v {xschem version=3.4.5 file_version=1.2
}
G {}
C {soc_tt_bgr/tt_bgr/tt_bgr.sym} 0 0 0 0 {name=x_tile}
C {devices/vsource.sym} 600 0 0 0 {name=Vdd value=1.8 savecurrent=false}
C {devices/vsource.sym} 600 300 0 0 {name=Vvout value=0 savecurrent=false}
C {devices/res.sym} 750 300 0 0 {name=Rsvout value=1Meg m=1}
C {devices/capa.sym} 850 300 0 0 {name=Cpvout value=4.5p m=1}
C {devices/res.sym} 900 300 0 0 {name=Rmvout value=500 m=1}
C {devices/capa.sym} 1000 300 0 0 {name=Ctvout value=0.5p m=1}
C {devices/vsource.sym} 1200 0 0 0 {name=Vclk value=0 savecurrent=false}
C {devices/vsource.sym} 1200 300 0 0 {name=Vrst value="PWL(0 0 150n 0 150.2n 1.8)" savecurrent=false}
C {devices/vsource.sym} 1200 600 0 0 {name=Vena value=1.8 savecurrent=false}
C {devices/vsource.sym} 1200 900 0 0 {name=Vui0 value=0 savecurrent=false}
C {devices/capa.sym} 1500 0 0 0 {name=Cuo0 value=1p m=1}
C {devices/capa.sym} 1650 0 0 0 {name=Cuo1 value=1p m=1}
C {devices/code_shown.sym} -400 1600 0 0 {name=s1
only_toplevel=false
value=".dc temp -40 125 5
.meas dc v27 FIND v(vout_pad) AT=27
.meas dc vmax MAX v(vout_pad)
.meas dc vmin MIN v(vout_pad)
.meas dc vm40 FIND v(vout_pad) AT=-40
.meas dc v125 FIND v(vout_pad) AT=125"}
C {devices/lab_pin.sym} -90 -30 0 0 {name=l1 lab=clk}
C {devices/lab_pin.sym} -90 -10 0 0 {name=l2 lab=rst_n}
C {devices/lab_pin.sym} -90 10 0 0 {name=l3 lab=ena}
C {devices/lab_pin.sym} -90 30 0 0 {name=l4 lab=ui0}
C {devices/lab_pin.sym} 90 -230 3 0 {name=l5 lab=uo0}
C {devices/lab_pin.sym} 90 -210 3 0 {name=l6 lab=uo1}
C {devices/lab_pin.sym} 90 -190 3 0 {name=l7 lab=nc_uo2}
C {devices/lab_pin.sym} 90 -170 3 0 {name=l8 lab=nc_uo3}
C {devices/lab_pin.sym} 90 -150 3 0 {name=l9 lab=nc_uo4}
C {devices/lab_pin.sym} 90 -130 3 0 {name=l10 lab=nc_uo5}
C {devices/lab_pin.sym} 90 -110 3 0 {name=l11 lab=nc_uo6}
C {devices/lab_pin.sym} 90 -90 0 1 {name=l12 lab=nc_uo7}
C {devices/lab_pin.sym} 90 -70 0 1 {name=l13 lab=nc_uio0}
C {devices/lab_pin.sym} 90 -50 0 1 {name=l14 lab=nc_uio1}
C {devices/lab_pin.sym} 90 -30 0 1 {name=l15 lab=nc_uio2}
C {devices/lab_pin.sym} 90 -10 0 1 {name=l16 lab=nc_uio3}
C {devices/lab_pin.sym} 90 10 0 1 {name=l17 lab=nc_uio4}
C {devices/lab_pin.sym} 90 30 0 1 {name=l18 lab=nc_uio5}
C {devices/lab_pin.sym} 90 50 0 1 {name=l19 lab=nc_uio6}
C {devices/lab_pin.sym} 90 70 0 1 {name=l20 lab=nc_uio7}
C {devices/lab_pin.sym} 90 90 0 1 {name=l21 lab=nc_oe0}
C {devices/lab_pin.sym} 90 110 1 0 {name=l22 lab=nc_oe1}
C {devices/lab_pin.sym} 90 130 1 0 {name=l23 lab=nc_oe2}
C {devices/lab_pin.sym} 90 150 1 0 {name=l24 lab=nc_oe3}
C {devices/lab_pin.sym} 90 170 1 0 {name=l25 lab=nc_oe4}
C {devices/lab_pin.sym} 90 190 1 0 {name=l26 lab=nc_oe5}
C {devices/lab_pin.sym} 90 210 1 0 {name=l27 lab=nc_oe6}
C {devices/lab_pin.sym} 90 230 1 0 {name=l28 lab=nc_oe7}
C {devices/lab_pin.sym} -10 270 1 0 {name=l29 lab=vout_pin}
C {devices/lab_pin.sym} 0 -270 3 0 {name=l30 lab=VDPWR}
C {devices/lab_pin.sym} 10 270 1 0 {name=l31 lab=0}
C {devices/lab_pin.sym} 600 -30 3 0 {name=l32 lab=VDPWR}
C {devices/lab_pin.sym} 600 30 1 0 {name=l33 lab=0}
C {devices/lab_pin.sym} 600 270 3 0 {name=l34 lab=vout_src}
C {devices/lab_pin.sym} 600 330 1 0 {name=l35 lab=0}
C {devices/lab_pin.sym} 750 270 3 0 {name=l36 lab=vout_src}
C {devices/lab_pin.sym} 750 330 1 0 {name=l37 lab=vout_pad}
C {devices/lab_pin.sym} 850 270 3 0 {name=l38 lab=vout_pad}
C {devices/lab_pin.sym} 850 330 1 0 {name=l39 lab=0}
C {devices/lab_pin.sym} 900 270 3 0 {name=l40 lab=vout_pad}
C {devices/lab_pin.sym} 900 330 1 0 {name=l41 lab=vout_pin}
C {devices/lab_pin.sym} 1000 270 3 0 {name=l42 lab=vout_pin}
C {devices/lab_pin.sym} 1000 330 1 0 {name=l43 lab=0}
C {devices/lab_pin.sym} 1200 -30 3 0 {name=l44 lab=clk}
C {devices/lab_pin.sym} 1200 30 1 0 {name=l45 lab=0}
C {devices/lab_pin.sym} 1200 270 3 0 {name=l46 lab=rst_n}
C {devices/lab_pin.sym} 1200 330 1 0 {name=l47 lab=0}
C {devices/lab_pin.sym} 1200 570 3 0 {name=l48 lab=ena}
C {devices/lab_pin.sym} 1200 630 1 0 {name=l49 lab=0}
C {devices/lab_pin.sym} 1200 870 3 0 {name=l50 lab=ui0}
C {devices/lab_pin.sym} 1200 930 1 0 {name=l51 lab=0}
C {devices/lab_pin.sym} 1500 -30 3 0 {name=l52 lab=uo0}
C {devices/lab_pin.sym} 1500 30 1 0 {name=l53 lab=0}
C {devices/lab_pin.sym} 1650 -30 3 0 {name=l54 lab=uo1}
C {devices/lab_pin.sym} 1650 30 1 0 {name=l55 lab=0}
