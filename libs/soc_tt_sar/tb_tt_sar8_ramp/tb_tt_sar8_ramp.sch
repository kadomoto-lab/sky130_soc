v {xschem version=3.4.5 file_version=1.2
}
G {}
T {tb_tt_sar8_ramp: tt_sar8 code-transition sweep (DNL) around the major carry (written by libs/soc_tt_sar/cells.py)} -400 -200 0 0 0.5 0.5 {}
C {soc_tt_sar/tt_sar8/tt_sar8.sym} 0 0 0 0 {name=x_tile}
C {devices/vsource.sym} 600 0 0 0 {name=Vdd value=1.8 savecurrent=false}
C {devices/vsource.sym} 600 300 0 0 {name=Vrp value=1.8 savecurrent=false}
C {devices/res.sym} 750 300 0 0 {name=Rsrp value=50 m=1}
C {devices/capa.sym} 850 300 0 0 {name=Cprp value=4.5p m=1}
C {devices/res.sym} 900 300 0 0 {name=Rrp value=500 m=1}
C {devices/capa.sym} 1000 300 0 0 {name=Ctrp value=0.5p m=1}
C {devices/vsource.sym} 600 600 0 0 {name=Vcm value=0.9 savecurrent=false}
C {devices/res.sym} 750 600 0 0 {name=Rscm value=50 m=1}
C {devices/capa.sym} 850 600 0 0 {name=Cpcm value=4.5p m=1}
C {devices/res.sym} 900 600 0 0 {name=Rcm value=500 m=1}
C {devices/capa.sym} 1000 600 0 0 {name=Ctcm value=0.5p m=1}
C {devices/vsource.sym} 600 900 0 0 {name=Vin value="PWL(0 0.864844 850.0n 0.864844 851.0n 0.866602 1850.0n 0.866602 1851.0n 0.868359 2850.0n 0.868359 2851.0n 0.870117 3850.0n 0.870117 3851.0n 0.871875 4850.0n 0.871875 4851.0n 0.873633 5850.0n 0.873633 5851.0n 0.875391 6850.0n 0.875391 6851.0n 0.877148 7850.0n 0.877148 7851.0n 0.878906 8850.0n 0.878906 8851.0n 0.880664 9850.0n 0.880664 9851.0n 0.882422 10850.0n 0.882422 10851.0n 0.884180 11850.0n 0.884180 11851.0n 0.885938 12850.0n 0.885938 12851.0n 0.887695 13850.0n 0.887695 13851.0n 0.889453 14850.0n 0.889453 14851.0n 0.891211 15850.0n 0.891211 15851.0n 0.892969 16850.0n 0.892969 16851.0n 0.894727 17850.0n 0.894727 17851.0n 0.896484 18850.0n 0.896484 18851.0n 0.898242 19850.0n 0.898242 19851.0n 0.900000 20850.0n 0.900000 20851.0n 0.901758 21850.0n 0.901758 21851.0n 0.903516 22850.0n 0.903516 22851.0n 0.905273 23850.0n 0.905273 23851.0n 0.907031 24850.0n 0.907031 24851.0n 0.908789 25850.0n 0.908789 25851.0n 0.910547 26850.0n 0.910547 26851.0n 0.912305 27850.0n 0.912305 27851.0n 0.914062 28850.0n 0.914062 28851.0n 0.915820 29850.0n 0.915820 29851.0n 0.917578 30850.0n 0.917578 30851.0n 0.919336 31850.0n 0.919336 31851.0n 0.921094 32850.0n 0.921094 32851.0n 0.922852 33850.0n 0.922852 33851.0n 0.924609 34850.0n 0.924609 34851.0n 0.926367 35850.0n 0.926367 35851.0n 0.928125 36850.0n 0.928125 36851.0n 0.929883 37850.0n 0.929883 37851.0n 0.931641 38850.0n 0.931641 38851.0n 0.933398 39850.0n 0.933398 39851.0n 0.935156 40850.0n 0.935156 40851.0n 0.936914 41850.0n 0.936914 41851.0n 0.938672 42850.0n 0.938672 42851.0n 0.940430 43850.0n 0.940430 43851.0n 0.942188)" savecurrent=false}
C {devices/res.sym} 750 900 0 0 {name=Rsin value=50 m=1}
C {devices/capa.sym} 850 900 0 0 {name=Cpin value=4.5p m=1}
C {devices/res.sym} 900 900 0 0 {name=Rin value=500 m=1}
C {devices/capa.sym} 1000 900 0 0 {name=Ctin value=0.5p m=1}
C {devices/vsource.sym} 1200 0 0 0 {name=Vclk value="PULSE(0 1.8 50n 0.2n 0.2n 49.8n 100n)" savecurrent=false}
C {devices/vsource.sym} 1200 300 0 0 {name=Vrst value="PWL(0 0 150n 0 150.2n 1.8)" savecurrent=false}
C {devices/vsource.sym} 1200 600 0 0 {name=Vena value=1.8 savecurrent=false}
C {devices/vsource.sym} 1200 900 0 0 {name=Vui0 value=1.8 savecurrent=false}
C {devices/capa.sym} 1500 0 0 0 {name=Cuo0 value=1p m=1}
C {devices/capa.sym} 1650 0 0 0 {name=Cuo1 value=1p m=1}
C {devices/capa.sym} 1800 0 0 0 {name=Cuo2 value=1p m=1}
C {devices/capa.sym} 1950 0 0 0 {name=Cuo3 value=1p m=1}
C {devices/capa.sym} 2100 0 0 0 {name=Cuo4 value=1p m=1}
C {devices/capa.sym} 2250 0 0 0 {name=Cuo5 value=1p m=1}
C {devices/capa.sym} 2400 0 0 0 {name=Cuo6 value=1p m=1}
C {devices/capa.sym} 2550 0 0 0 {name=Cuo7 value=1p m=1}
C {devices/capa.sym} 1500 300 0 0 {name=Cuio0 value=1p m=1}
C {devices/capa.sym} 1650 300 0 0 {name=Cuio1 value=1p m=1}
C {devices/capa.sym} 1800 300 0 0 {name=Cuio2 value=1p m=1}
C {devices/capa.sym} 1950 300 0 0 {name=Cuio3 value=1p m=1}
C {devices/bsource.sym} 1500 600 0 0 {name=Bcode VAR=V FUNC=1*0.5*(1+tanh(20*(v(uo0)-0.9)))+2*0.5*(1+tanh(20*(v(uo1)-0.9)))+4*0.5*(1+tanh(20*(v(uo2)-0.9)))+8*0.5*(1+tanh(20*(v(uo3)-0.9)))+16*0.5*(1+tanh(20*(v(uo4)-0.9)))+32*0.5*(1+tanh(20*(v(uo5)-0.9)))+64*0.5*(1+tanh(20*(v(uo6)-0.9)))+128*0.5*(1+tanh(20*(v(uo7)-0.9)))}
C {devices/capa.sym} 1800 600 0 0 {name=Ccode value=1f m=1}
C {devices/code_shown.sym} -400 1600 0 0 {name=s0
only_toplevel=false
place=header
value="* sky130_fd_pr__diode_pw2nd_05v5 as a real junction diode with rs = 0 (scripts/gen_tt_sar8_cells.py, DIODE_HDR)
.subckt sky130_fd_pr__diode_pw2nd_05v5 N P area=0.4347 perim=2.64
D0 N P dpw2nd_05v5_rs0 area=\{area\} pj=\{perim\}
.ends
.lib $::UNDINE_MODEL_LIB tt
* the PDK's sky130_fd_pr__diode_pw2nd_05v5 model (libs.ref/sky130_fd_pr/spice) with rs = 0
.model dpw2nd_05v5_rs0 d level=3 tlevc=1 area=1e12
+ cj='0.0013459*1e-12*sky130_fd_pr__nfet_01v8__ajunction_mult' mj=0.44 pb=0.729
+ cjsw='3.6001e-011*1e-6*sky130_fd_pr__nfet_01v8__pjunction_mult' mjsw=0.0009 php=0.2
+ cta=0.000792 ctp=1e-005 tpb=0.0012287 tphp=0 js=2.75e-015 jsw=6e-016 n=1.2928 rs=0
+ ik='1.3e-009/1e-12' ikr='0/1e-12' bv=11.7 ibv=0.00106 trs=0 eg=1.05 xti=2.0 tref=30 tcv=0
+ gap1=0.000473 gap2=1110.0"}
C {devices/code_shown.sym} 0 1600 0 0 {name=s1
only_toplevel=false
value="* ramp: VIN from code 123.0 to 134.0 in 0.25 LSB steps, one conversion per step (45 conversions)
.tran 0.1n 45350n
.options method=gear reltol=1e-3
.include $::SKYWATER_STDCELLS/sky130_fd_sc_hd.spice
.save v(code) v(vin_pin) v(uio0)
.meas tran r0 FIND v(code) AT=1300.0n
.meas tran r1 FIND v(code) AT=2300.0n
.meas tran r2 FIND v(code) AT=3300.0n
.meas tran r3 FIND v(code) AT=4300.0n
.meas tran r4 FIND v(code) AT=5300.0n
.meas tran r5 FIND v(code) AT=6300.0n
.meas tran r6 FIND v(code) AT=7300.0n
.meas tran r7 FIND v(code) AT=8300.0n
.meas tran r8 FIND v(code) AT=9300.0n
.meas tran r9 FIND v(code) AT=10300.0n
.meas tran r10 FIND v(code) AT=11300.0n
.meas tran r11 FIND v(code) AT=12300.0n
.meas tran r12 FIND v(code) AT=13300.0n
.meas tran r13 FIND v(code) AT=14300.0n
.meas tran r14 FIND v(code) AT=15300.0n
.meas tran r15 FIND v(code) AT=16300.0n
.meas tran r16 FIND v(code) AT=17300.0n
.meas tran r17 FIND v(code) AT=18300.0n
.meas tran r18 FIND v(code) AT=19300.0n
.meas tran r19 FIND v(code) AT=20300.0n
.meas tran r20 FIND v(code) AT=21300.0n
.meas tran r21 FIND v(code) AT=22300.0n
.meas tran r22 FIND v(code) AT=23300.0n
.meas tran r23 FIND v(code) AT=24300.0n
.meas tran r24 FIND v(code) AT=25300.0n
.meas tran r25 FIND v(code) AT=26300.0n
.meas tran r26 FIND v(code) AT=27300.0n
.meas tran r27 FIND v(code) AT=28300.0n
.meas tran r28 FIND v(code) AT=29300.0n
.meas tran r29 FIND v(code) AT=30300.0n
.meas tran r30 FIND v(code) AT=31300.0n
.meas tran r31 FIND v(code) AT=32300.0n
.meas tran r32 FIND v(code) AT=33300.0n
.meas tran r33 FIND v(code) AT=34300.0n
.meas tran r34 FIND v(code) AT=35300.0n
.meas tran r35 FIND v(code) AT=36300.0n
.meas tran r36 FIND v(code) AT=37300.0n
.meas tran r37 FIND v(code) AT=38300.0n
.meas tran r38 FIND v(code) AT=39300.0n
.meas tran r39 FIND v(code) AT=40300.0n
.meas tran r40 FIND v(code) AT=41300.0n
.meas tran r41 FIND v(code) AT=42300.0n
.meas tran r42 FIND v(code) AT=43300.0n
.meas tran r43 FIND v(code) AT=44300.0n
.meas tran r44 FIND v(code) AT=45300.0n
.meas tran w124 param='((abs(r0-124)<0.5)+(abs(r1-124)<0.5)+(abs(r2-124)<0.5)+(abs(r3-124)<0.5)+(abs(r4-124)<0.5)+(abs(r5-124)<0.5)+(abs(r6-124)<0.5)+(abs(r7-124)<0.5)+(abs(r8-124)<0.5)+(abs(r9-124)<0.5)+(abs(r10-124)<0.5)+(abs(r11-124)<0.5)+(abs(r12-124)<0.5)+(abs(r13-124)<0.5)+(abs(r14-124)<0.5)+(abs(r15-124)<0.5)+(abs(r16-124)<0.5)+(abs(r17-124)<0.5)+(abs(r18-124)<0.5)+(abs(r19-124)<0.5)+(abs(r20-124)<0.5)+(abs(r21-124)<0.5)+(abs(r22-124)<0.5)+(abs(r23-124)<0.5)+(abs(r24-124)<0.5)+(abs(r25-124)<0.5)+(abs(r26-124)<0.5)+(abs(r27-124)<0.5)+(abs(r28-124)<0.5)+(abs(r29-124)<0.5)+(abs(r30-124)<0.5)+(abs(r31-124)<0.5)+(abs(r32-124)<0.5)+(abs(r33-124)<0.5)+(abs(r34-124)<0.5)+(abs(r35-124)<0.5)+(abs(r36-124)<0.5)+(abs(r37-124)<0.5)+(abs(r38-124)<0.5)+(abs(r39-124)<0.5)+(abs(r40-124)<0.5)+(abs(r41-124)<0.5)+(abs(r42-124)<0.5)+(abs(r43-124)<0.5)+(abs(r44-124)<0.5))/4-1'
.meas tran w125 param='((abs(r0-125)<0.5)+(abs(r1-125)<0.5)+(abs(r2-125)<0.5)+(abs(r3-125)<0.5)+(abs(r4-125)<0.5)+(abs(r5-125)<0.5)+(abs(r6-125)<0.5)+(abs(r7-125)<0.5)+(abs(r8-125)<0.5)+(abs(r9-125)<0.5)+(abs(r10-125)<0.5)+(abs(r11-125)<0.5)+(abs(r12-125)<0.5)+(abs(r13-125)<0.5)+(abs(r14-125)<0.5)+(abs(r15-125)<0.5)+(abs(r16-125)<0.5)+(abs(r17-125)<0.5)+(abs(r18-125)<0.5)+(abs(r19-125)<0.5)+(abs(r20-125)<0.5)+(abs(r21-125)<0.5)+(abs(r22-125)<0.5)+(abs(r23-125)<0.5)+(abs(r24-125)<0.5)+(abs(r25-125)<0.5)+(abs(r26-125)<0.5)+(abs(r27-125)<0.5)+(abs(r28-125)<0.5)+(abs(r29-125)<0.5)+(abs(r30-125)<0.5)+(abs(r31-125)<0.5)+(abs(r32-125)<0.5)+(abs(r33-125)<0.5)+(abs(r34-125)<0.5)+(abs(r35-125)<0.5)+(abs(r36-125)<0.5)+(abs(r37-125)<0.5)+(abs(r38-125)<0.5)+(abs(r39-125)<0.5)+(abs(r40-125)<0.5)+(abs(r41-125)<0.5)+(abs(r42-125)<0.5)+(abs(r43-125)<0.5)+(abs(r44-125)<0.5))/4-1'
.meas tran w126 param='((abs(r0-126)<0.5)+(abs(r1-126)<0.5)+(abs(r2-126)<0.5)+(abs(r3-126)<0.5)+(abs(r4-126)<0.5)+(abs(r5-126)<0.5)+(abs(r6-126)<0.5)+(abs(r7-126)<0.5)+(abs(r8-126)<0.5)+(abs(r9-126)<0.5)+(abs(r10-126)<0.5)+(abs(r11-126)<0.5)+(abs(r12-126)<0.5)+(abs(r13-126)<0.5)+(abs(r14-126)<0.5)+(abs(r15-126)<0.5)+(abs(r16-126)<0.5)+(abs(r17-126)<0.5)+(abs(r18-126)<0.5)+(abs(r19-126)<0.5)+(abs(r20-126)<0.5)+(abs(r21-126)<0.5)+(abs(r22-126)<0.5)+(abs(r23-126)<0.5)+(abs(r24-126)<0.5)+(abs(r25-126)<0.5)+(abs(r26-126)<0.5)+(abs(r27-126)<0.5)+(abs(r28-126)<0.5)+(abs(r29-126)<0.5)+(abs(r30-126)<0.5)+(abs(r31-126)<0.5)+(abs(r32-126)<0.5)+(abs(r33-126)<0.5)+(abs(r34-126)<0.5)+(abs(r35-126)<0.5)+(abs(r36-126)<0.5)+(abs(r37-126)<0.5)+(abs(r38-126)<0.5)+(abs(r39-126)<0.5)+(abs(r40-126)<0.5)+(abs(r41-126)<0.5)+(abs(r42-126)<0.5)+(abs(r43-126)<0.5)+(abs(r44-126)<0.5))/4-1'
.meas tran w127 param='((abs(r0-127)<0.5)+(abs(r1-127)<0.5)+(abs(r2-127)<0.5)+(abs(r3-127)<0.5)+(abs(r4-127)<0.5)+(abs(r5-127)<0.5)+(abs(r6-127)<0.5)+(abs(r7-127)<0.5)+(abs(r8-127)<0.5)+(abs(r9-127)<0.5)+(abs(r10-127)<0.5)+(abs(r11-127)<0.5)+(abs(r12-127)<0.5)+(abs(r13-127)<0.5)+(abs(r14-127)<0.5)+(abs(r15-127)<0.5)+(abs(r16-127)<0.5)+(abs(r17-127)<0.5)+(abs(r18-127)<0.5)+(abs(r19-127)<0.5)+(abs(r20-127)<0.5)+(abs(r21-127)<0.5)+(abs(r22-127)<0.5)+(abs(r23-127)<0.5)+(abs(r24-127)<0.5)+(abs(r25-127)<0.5)+(abs(r26-127)<0.5)+(abs(r27-127)<0.5)+(abs(r28-127)<0.5)+(abs(r29-127)<0.5)+(abs(r30-127)<0.5)+(abs(r31-127)<0.5)+(abs(r32-127)<0.5)+(abs(r33-127)<0.5)+(abs(r34-127)<0.5)+(abs(r35-127)<0.5)+(abs(r36-127)<0.5)+(abs(r37-127)<0.5)+(abs(r38-127)<0.5)+(abs(r39-127)<0.5)+(abs(r40-127)<0.5)+(abs(r41-127)<0.5)+(abs(r42-127)<0.5)+(abs(r43-127)<0.5)+(abs(r44-127)<0.5))/4-1'
.meas tran w128 param='((abs(r0-128)<0.5)+(abs(r1-128)<0.5)+(abs(r2-128)<0.5)+(abs(r3-128)<0.5)+(abs(r4-128)<0.5)+(abs(r5-128)<0.5)+(abs(r6-128)<0.5)+(abs(r7-128)<0.5)+(abs(r8-128)<0.5)+(abs(r9-128)<0.5)+(abs(r10-128)<0.5)+(abs(r11-128)<0.5)+(abs(r12-128)<0.5)+(abs(r13-128)<0.5)+(abs(r14-128)<0.5)+(abs(r15-128)<0.5)+(abs(r16-128)<0.5)+(abs(r17-128)<0.5)+(abs(r18-128)<0.5)+(abs(r19-128)<0.5)+(abs(r20-128)<0.5)+(abs(r21-128)<0.5)+(abs(r22-128)<0.5)+(abs(r23-128)<0.5)+(abs(r24-128)<0.5)+(abs(r25-128)<0.5)+(abs(r26-128)<0.5)+(abs(r27-128)<0.5)+(abs(r28-128)<0.5)+(abs(r29-128)<0.5)+(abs(r30-128)<0.5)+(abs(r31-128)<0.5)+(abs(r32-128)<0.5)+(abs(r33-128)<0.5)+(abs(r34-128)<0.5)+(abs(r35-128)<0.5)+(abs(r36-128)<0.5)+(abs(r37-128)<0.5)+(abs(r38-128)<0.5)+(abs(r39-128)<0.5)+(abs(r40-128)<0.5)+(abs(r41-128)<0.5)+(abs(r42-128)<0.5)+(abs(r43-128)<0.5)+(abs(r44-128)<0.5))/4-1'
.meas tran w129 param='((abs(r0-129)<0.5)+(abs(r1-129)<0.5)+(abs(r2-129)<0.5)+(abs(r3-129)<0.5)+(abs(r4-129)<0.5)+(abs(r5-129)<0.5)+(abs(r6-129)<0.5)+(abs(r7-129)<0.5)+(abs(r8-129)<0.5)+(abs(r9-129)<0.5)+(abs(r10-129)<0.5)+(abs(r11-129)<0.5)+(abs(r12-129)<0.5)+(abs(r13-129)<0.5)+(abs(r14-129)<0.5)+(abs(r15-129)<0.5)+(abs(r16-129)<0.5)+(abs(r17-129)<0.5)+(abs(r18-129)<0.5)+(abs(r19-129)<0.5)+(abs(r20-129)<0.5)+(abs(r21-129)<0.5)+(abs(r22-129)<0.5)+(abs(r23-129)<0.5)+(abs(r24-129)<0.5)+(abs(r25-129)<0.5)+(abs(r26-129)<0.5)+(abs(r27-129)<0.5)+(abs(r28-129)<0.5)+(abs(r29-129)<0.5)+(abs(r30-129)<0.5)+(abs(r31-129)<0.5)+(abs(r32-129)<0.5)+(abs(r33-129)<0.5)+(abs(r34-129)<0.5)+(abs(r35-129)<0.5)+(abs(r36-129)<0.5)+(abs(r37-129)<0.5)+(abs(r38-129)<0.5)+(abs(r39-129)<0.5)+(abs(r40-129)<0.5)+(abs(r41-129)<0.5)+(abs(r42-129)<0.5)+(abs(r43-129)<0.5)+(abs(r44-129)<0.5))/4-1'
.meas tran w130 param='((abs(r0-130)<0.5)+(abs(r1-130)<0.5)+(abs(r2-130)<0.5)+(abs(r3-130)<0.5)+(abs(r4-130)<0.5)+(abs(r5-130)<0.5)+(abs(r6-130)<0.5)+(abs(r7-130)<0.5)+(abs(r8-130)<0.5)+(abs(r9-130)<0.5)+(abs(r10-130)<0.5)+(abs(r11-130)<0.5)+(abs(r12-130)<0.5)+(abs(r13-130)<0.5)+(abs(r14-130)<0.5)+(abs(r15-130)<0.5)+(abs(r16-130)<0.5)+(abs(r17-130)<0.5)+(abs(r18-130)<0.5)+(abs(r19-130)<0.5)+(abs(r20-130)<0.5)+(abs(r21-130)<0.5)+(abs(r22-130)<0.5)+(abs(r23-130)<0.5)+(abs(r24-130)<0.5)+(abs(r25-130)<0.5)+(abs(r26-130)<0.5)+(abs(r27-130)<0.5)+(abs(r28-130)<0.5)+(abs(r29-130)<0.5)+(abs(r30-130)<0.5)+(abs(r31-130)<0.5)+(abs(r32-130)<0.5)+(abs(r33-130)<0.5)+(abs(r34-130)<0.5)+(abs(r35-130)<0.5)+(abs(r36-130)<0.5)+(abs(r37-130)<0.5)+(abs(r38-130)<0.5)+(abs(r39-130)<0.5)+(abs(r40-130)<0.5)+(abs(r41-130)<0.5)+(abs(r42-130)<0.5)+(abs(r43-130)<0.5)+(abs(r44-130)<0.5))/4-1'
.meas tran w131 param='((abs(r0-131)<0.5)+(abs(r1-131)<0.5)+(abs(r2-131)<0.5)+(abs(r3-131)<0.5)+(abs(r4-131)<0.5)+(abs(r5-131)<0.5)+(abs(r6-131)<0.5)+(abs(r7-131)<0.5)+(abs(r8-131)<0.5)+(abs(r9-131)<0.5)+(abs(r10-131)<0.5)+(abs(r11-131)<0.5)+(abs(r12-131)<0.5)+(abs(r13-131)<0.5)+(abs(r14-131)<0.5)+(abs(r15-131)<0.5)+(abs(r16-131)<0.5)+(abs(r17-131)<0.5)+(abs(r18-131)<0.5)+(abs(r19-131)<0.5)+(abs(r20-131)<0.5)+(abs(r21-131)<0.5)+(abs(r22-131)<0.5)+(abs(r23-131)<0.5)+(abs(r24-131)<0.5)+(abs(r25-131)<0.5)+(abs(r26-131)<0.5)+(abs(r27-131)<0.5)+(abs(r28-131)<0.5)+(abs(r29-131)<0.5)+(abs(r30-131)<0.5)+(abs(r31-131)<0.5)+(abs(r32-131)<0.5)+(abs(r33-131)<0.5)+(abs(r34-131)<0.5)+(abs(r35-131)<0.5)+(abs(r36-131)<0.5)+(abs(r37-131)<0.5)+(abs(r38-131)<0.5)+(abs(r39-131)<0.5)+(abs(r40-131)<0.5)+(abs(r41-131)<0.5)+(abs(r42-131)<0.5)+(abs(r43-131)<0.5)+(abs(r44-131)<0.5))/4-1'
.meas tran w132 param='((abs(r0-132)<0.5)+(abs(r1-132)<0.5)+(abs(r2-132)<0.5)+(abs(r3-132)<0.5)+(abs(r4-132)<0.5)+(abs(r5-132)<0.5)+(abs(r6-132)<0.5)+(abs(r7-132)<0.5)+(abs(r8-132)<0.5)+(abs(r9-132)<0.5)+(abs(r10-132)<0.5)+(abs(r11-132)<0.5)+(abs(r12-132)<0.5)+(abs(r13-132)<0.5)+(abs(r14-132)<0.5)+(abs(r15-132)<0.5)+(abs(r16-132)<0.5)+(abs(r17-132)<0.5)+(abs(r18-132)<0.5)+(abs(r19-132)<0.5)+(abs(r20-132)<0.5)+(abs(r21-132)<0.5)+(abs(r22-132)<0.5)+(abs(r23-132)<0.5)+(abs(r24-132)<0.5)+(abs(r25-132)<0.5)+(abs(r26-132)<0.5)+(abs(r27-132)<0.5)+(abs(r28-132)<0.5)+(abs(r29-132)<0.5)+(abs(r30-132)<0.5)+(abs(r31-132)<0.5)+(abs(r32-132)<0.5)+(abs(r33-132)<0.5)+(abs(r34-132)<0.5)+(abs(r35-132)<0.5)+(abs(r36-132)<0.5)+(abs(r37-132)<0.5)+(abs(r38-132)<0.5)+(abs(r39-132)<0.5)+(abs(r40-132)<0.5)+(abs(r41-132)<0.5)+(abs(r42-132)<0.5)+(abs(r43-132)<0.5)+(abs(r44-132)<0.5))/4-1'
.meas tran dnlmax param='max(max(max(max(max(max(max(max(abs(w124),abs(w125)),abs(w126)),abs(w127)),abs(w128)),abs(w129)),abs(w130)),abs(w131)),abs(w132))'"}
C {devices/lab_pin.sym} -90 -60 0 0 {name=l1 lab=clk}
C {devices/lab_pin.sym} -90 -40 0 0 {name=l2 lab=rst_n}
C {devices/lab_pin.sym} -90 -20 0 0 {name=l3 lab=ena}
C {devices/lab_pin.sym} -90 0 0 0 {name=l4 lab=ui0}
C {devices/lab_pin.sym} -90 20 0 0 {name=l5 lab=vcm_pin}
C {devices/lab_pin.sym} -90 40 0 0 {name=l6 lab=vrefp_pin}
C {devices/lab_pin.sym} -90 60 0 0 {name=l7 lab=vin_pin}
C {devices/lab_pin.sym} 90 -230 3 0 {name=l8 lab=uo0}
C {devices/lab_pin.sym} 90 -210 3 0 {name=l9 lab=uo1}
C {devices/lab_pin.sym} 90 -190 3 0 {name=l10 lab=uo2}
C {devices/lab_pin.sym} 90 -170 3 0 {name=l11 lab=uo3}
C {devices/lab_pin.sym} 90 -150 3 0 {name=l12 lab=uo4}
C {devices/lab_pin.sym} 90 -130 3 0 {name=l13 lab=uo5}
C {devices/lab_pin.sym} 90 -110 3 0 {name=l14 lab=uo6}
C {devices/lab_pin.sym} 90 -90 0 1 {name=l15 lab=uo7}
C {devices/lab_pin.sym} 90 -70 0 1 {name=l16 lab=uio0}
C {devices/lab_pin.sym} 90 -50 0 1 {name=l17 lab=uio1}
C {devices/lab_pin.sym} 90 -30 0 1 {name=l18 lab=uio2}
C {devices/lab_pin.sym} 90 -10 0 1 {name=l19 lab=uio3}
C {devices/lab_pin.sym} 90 10 0 1 {name=l20 lab=nc_uio4}
C {devices/lab_pin.sym} 90 30 0 1 {name=l21 lab=nc_uio5}
C {devices/lab_pin.sym} 90 50 0 1 {name=l22 lab=nc_uio6}
C {devices/lab_pin.sym} 90 70 0 1 {name=l23 lab=nc_uio7}
C {devices/lab_pin.sym} 90 90 0 1 {name=l24 lab=nc_oe0}
C {devices/lab_pin.sym} 90 110 1 0 {name=l25 lab=nc_oe1}
C {devices/lab_pin.sym} 90 130 1 0 {name=l26 lab=nc_oe2}
C {devices/lab_pin.sym} 90 150 1 0 {name=l27 lab=nc_oe3}
C {devices/lab_pin.sym} 90 170 1 0 {name=l28 lab=nc_oe4}
C {devices/lab_pin.sym} 90 190 1 0 {name=l29 lab=nc_oe5}
C {devices/lab_pin.sym} 90 210 1 0 {name=l30 lab=nc_oe6}
C {devices/lab_pin.sym} 90 230 1 0 {name=l31 lab=nc_oe7}
C {devices/lab_pin.sym} 0 -280 3 0 {name=l32 lab=VDPWR}
C {devices/lab_pin.sym} 0 280 1 0 {name=l33 lab=0}
C {devices/lab_pin.sym} 600 -30 3 0 {name=l34 lab=VDPWR}
C {devices/lab_pin.sym} 600 30 1 0 {name=l35 lab=0}
C {devices/lab_pin.sym} 600 270 3 0 {name=l36 lab=vrefp_src}
C {devices/lab_pin.sym} 600 330 1 0 {name=l37 lab=0}
C {devices/lab_pin.sym} 750 270 3 0 {name=l38 lab=vrefp_src}
C {devices/lab_pin.sym} 750 330 1 0 {name=l39 lab=vrefp_pad}
C {devices/lab_pin.sym} 850 270 3 0 {name=l40 lab=vrefp_pad}
C {devices/lab_pin.sym} 850 330 1 0 {name=l41 lab=0}
C {devices/lab_pin.sym} 900 270 3 0 {name=l42 lab=vrefp_pad}
C {devices/lab_pin.sym} 900 330 1 0 {name=l43 lab=vrefp_pin}
C {devices/lab_pin.sym} 1000 270 3 0 {name=l44 lab=vrefp_pin}
C {devices/lab_pin.sym} 1000 330 1 0 {name=l45 lab=0}
C {devices/lab_pin.sym} 600 570 3 0 {name=l46 lab=vcm_src}
C {devices/lab_pin.sym} 600 630 1 0 {name=l47 lab=0}
C {devices/lab_pin.sym} 750 570 3 0 {name=l48 lab=vcm_src}
C {devices/lab_pin.sym} 750 630 1 0 {name=l49 lab=vcm_pad}
C {devices/lab_pin.sym} 850 570 3 0 {name=l50 lab=vcm_pad}
C {devices/lab_pin.sym} 850 630 1 0 {name=l51 lab=0}
C {devices/lab_pin.sym} 900 570 3 0 {name=l52 lab=vcm_pad}
C {devices/lab_pin.sym} 900 630 1 0 {name=l53 lab=vcm_pin}
C {devices/lab_pin.sym} 1000 570 3 0 {name=l54 lab=vcm_pin}
C {devices/lab_pin.sym} 1000 630 1 0 {name=l55 lab=0}
C {devices/lab_pin.sym} 600 870 3 0 {name=l56 lab=vin_src}
C {devices/lab_pin.sym} 600 930 1 0 {name=l57 lab=0}
C {devices/lab_pin.sym} 750 870 3 0 {name=l58 lab=vin_src}
C {devices/lab_pin.sym} 750 930 1 0 {name=l59 lab=vin_pad}
C {devices/lab_pin.sym} 850 870 3 0 {name=l60 lab=vin_pad}
C {devices/lab_pin.sym} 850 930 1 0 {name=l61 lab=0}
C {devices/lab_pin.sym} 900 870 3 0 {name=l62 lab=vin_pad}
C {devices/lab_pin.sym} 900 930 1 0 {name=l63 lab=vin_pin}
C {devices/lab_pin.sym} 1000 870 3 0 {name=l64 lab=vin_pin}
C {devices/lab_pin.sym} 1000 930 1 0 {name=l65 lab=0}
C {devices/lab_pin.sym} 1200 -30 3 0 {name=l66 lab=clk}
C {devices/lab_pin.sym} 1200 30 1 0 {name=l67 lab=0}
C {devices/lab_pin.sym} 1200 270 3 0 {name=l68 lab=rst_n}
C {devices/lab_pin.sym} 1200 330 1 0 {name=l69 lab=0}
C {devices/lab_pin.sym} 1200 570 3 0 {name=l70 lab=ena}
C {devices/lab_pin.sym} 1200 630 1 0 {name=l71 lab=0}
C {devices/lab_pin.sym} 1200 870 3 0 {name=l72 lab=ui0}
C {devices/lab_pin.sym} 1200 930 1 0 {name=l73 lab=0}
C {devices/lab_pin.sym} 1500 -30 3 0 {name=l74 lab=uo0}
C {devices/lab_pin.sym} 1500 30 1 0 {name=l75 lab=0}
C {devices/lab_pin.sym} 1650 -30 3 0 {name=l76 lab=uo1}
C {devices/lab_pin.sym} 1650 30 1 0 {name=l77 lab=0}
C {devices/lab_pin.sym} 1800 -30 3 0 {name=l78 lab=uo2}
C {devices/lab_pin.sym} 1800 30 1 0 {name=l79 lab=0}
C {devices/lab_pin.sym} 1950 -30 3 0 {name=l80 lab=uo3}
C {devices/lab_pin.sym} 1950 30 1 0 {name=l81 lab=0}
C {devices/lab_pin.sym} 2100 -30 3 0 {name=l82 lab=uo4}
C {devices/lab_pin.sym} 2100 30 1 0 {name=l83 lab=0}
C {devices/lab_pin.sym} 2250 -30 3 0 {name=l84 lab=uo5}
C {devices/lab_pin.sym} 2250 30 1 0 {name=l85 lab=0}
C {devices/lab_pin.sym} 2400 -30 3 0 {name=l86 lab=uo6}
C {devices/lab_pin.sym} 2400 30 1 0 {name=l87 lab=0}
C {devices/lab_pin.sym} 2550 -30 3 0 {name=l88 lab=uo7}
C {devices/lab_pin.sym} 2550 30 1 0 {name=l89 lab=0}
C {devices/lab_pin.sym} 1500 270 3 0 {name=l90 lab=uio0}
C {devices/lab_pin.sym} 1500 330 1 0 {name=l91 lab=0}
C {devices/lab_pin.sym} 1650 270 3 0 {name=l92 lab=uio1}
C {devices/lab_pin.sym} 1650 330 1 0 {name=l93 lab=0}
C {devices/lab_pin.sym} 1800 270 3 0 {name=l94 lab=uio2}
C {devices/lab_pin.sym} 1800 330 1 0 {name=l95 lab=0}
C {devices/lab_pin.sym} 1950 270 3 0 {name=l96 lab=uio3}
C {devices/lab_pin.sym} 1950 330 1 0 {name=l97 lab=0}
C {devices/lab_pin.sym} 1500 570 3 0 {name=l98 lab=code}
C {devices/lab_pin.sym} 1500 630 1 0 {name=l99 lab=0}
C {devices/lab_pin.sym} 1800 570 3 0 {name=l100 lab=code}
C {devices/lab_pin.sym} 1800 630 1 0 {name=l101 lab=0}
