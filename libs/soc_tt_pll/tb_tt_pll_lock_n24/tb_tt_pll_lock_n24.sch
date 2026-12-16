v {xschem version=3.4.5 file_version=1.2
}
G {}
C {devices/vsource.sym} 0 0 0 0 {name=Vdd value="PWL(0 0 10n 0 110n 1.8)" savecurrent=false}
C {devices/vsource.sym} 400 0 0 0 {name=Vref value="PULSE(0 1.8 205n 200p 200p 85.5143n 171.4286n)" savecurrent=false}
C {devices/vsource.sym} 800 0 0 0 {name=Vrst value="PWL(0 0 300n 0 301n 1.8)" savecurrent=false}
C {devices/vsource.sym} 1200 0 0 0 {name=Vena value=1.8 savecurrent=false}
C {devices/vsource.sym} 1600 0 0 0 {name=Vlen value=1.8 savecurrent=false}
C {devices/vsource.sym} 2000 0 0 0 {name=Vtap value=0 savecurrent=false}
C {devices/vsource.sym} 0 400 0 0 {name=Vdiv0 value=1.8 savecurrent=false}
C {devices/vsource.sym} 400 400 0 0 {name=Vdiv1 value=1.8 savecurrent=false}
C {devices/vsource.sym} 800 400 0 0 {name=Vdiv2 value=0 savecurrent=false}
C {devices/res.sym} 1200 400 0 0 {name=Rpin value=500 m=1}
C {devices/capa.sym} 1600 400 0 0 {name=Cpin value=2p m=1}
C {devices/vsource.sym} 2000 400 0 0 {name=Vua value=0 savecurrent=false}
C {devices/res.sym} 0 800 0 0 {name=Rsrc value=50 m=1}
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
value="* reference 5.83333e+06 Hz -> 1.4e+08 Hz at N = 24; locked window 23.0..24.0 us
.tran 50p 24.0u
.meas tran ta WHEN v(x1.vco)=0.9 TD=23.0u RISE=1
.meas tran tb WHEN v(x1.vco)=0.9 TD=23.0u RISE=127
.meas tran fout param='126/(tb-ta)'
.meas tran ferr param='fout/1.4e+08-1'
* frequency-based lock (phase-2 review): the frequency error over 14.5..15.0 us, i.e. how close to the target the VCO is
* at 15.0 us after power-up (the VCTRL settle() of the lock-time specs allows ~1 % of frequency: 5 mV x Kvco)
.meas tran tla WHEN v(x1.vco)=0.9 TD=14.5u RISE=1
.meas tran tlb WHEN v(x1.vco)=0.9 TD=14.5u RISE=64
.meas tran ferr_tl param='63/(tlb-tla)/1.4e+08-1'
.meas tran aferr_tl param='abs(ferr_tl)'
.meas tran vcmax MAX v(x1.xana.vctrl) FROM=23.0u TO=24.0u
.meas tran vcmin MIN v(x1.xana.vctrl) FROM=23.0u TO=24.0u
.meas tran vcavg AVG v(x1.xana.vctrl) FROM=23.0u TO=24.0u
.meas tran vcpp param='vcmax-vcmin'
.meas tran vpmax MAX v(x1.xana.vcp) FROM=23.0u TO=24.0u
.meas tran vpmin MIN v(x1.xana.vcp) FROM=23.0u TO=24.0u
.meas tran vppp param='vpmax-vpmin'
* static phase offset from the PFD outputs: the average of UP - DN over the locked window is (t_up - t_dn) / T * VDD,
* so tpe = avg(UP - DN) / 1.8 * T (positive: REF leads, FB lags). Independent of edge counting; the reset pulses cancel.
.meas tran upavg AVG v(x1.xana.up) FROM=23.0u TO=24.0u
.meas tran dnavg AVG v(x1.xana.dn) FROM=23.0u TO=24.0u
.meas tran tpe param='(upavg-dnavg)/1.8*1.71429e-07'
.meas tran tpe_ps param='abs(tpe)*1e12'
* convergence: rshunt = 1e12 (1.8 pA per node, far below the tgate leakage under test) was added for the cap_var_hvt
* varactors of the first phase-2 filter (they stalled the step); the nMOS C1 does not need it, it stays as a harmless
* guard; trapezoidal keeps the ripple undamped
.option rshunt=1e12
* lock time: the spec's settle(v(x1.xana.vctrl), tol=5m, from=0.3u, target=vcavg) (Undine reads the raw file)
.meas tran vc_start FIND v(x1.xana.vctrl) AT=0.3u
.meas tran idd AVG i(Vdd) FROM=23.0u TO=24.0u"}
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
C {devices/lab_pin.sym} 2000 370 3 0 {name=l23 lab=uapad_src}
C {devices/lab_pin.sym} 2000 430 1 0 {name=l24 lab=0}
C {devices/lab_pin.sym} 0 770 3 0 {name=l25 lab=uapad_src}
C {devices/lab_pin.sym} 0 830 1 0 {name=l26 lab=uapad}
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
