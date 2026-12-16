v {xschem version=3.4.5 file_version=1.2
}
G {}
C {devices/vsource.sym} 0 0 0 0 {name=Vdd value="PWL(0 0 10n 0 60n 1.8)" savecurrent=false}
C {devices/vsource.sym} 400 0 0 0 {name=Vc value="PWL(0n 0 1000n 0 1001n 0.2 2000n 0.2 2001n 0.4 3000n 0.4 3001n 0.5 4000n 0.5 4001n 0.6 5000n 0.6 5001n 0.7 6000n 0.7 6001n 0.9 7000n 0.9 7001n 1.1 8000n 1.1 8001n 1.3 9000n 1.3 9001n 1.5 10000n 1.5 10001n 1.8 11000n 1.8)" savecurrent=false}
C {sky130_ana_ip/ana_vco_cs/ana_vco_cs.sym} 800 0 0 0 {name=xvco}
C {devices/capa.sym} 1200 0 0 0 {name=CL value=10f m=1}
C {devices/code_shown.sym} 0 -1200 0 0 {name=s1
only_toplevel=false
value="* frequency in each window: 20 periods from 400 ns after the step (the window ends inside the step)
.meas tran ta00 WHEN v(out)=0.9 TD=400n RISE=1
.meas tran tb00 WHEN v(out)=0.9 TD=400n RISE=21
.meas tran f00 param='20/(tb00-ta00)'
.meas tran ta02 WHEN v(out)=0.9 TD=1400n RISE=1
.meas tran tb02 WHEN v(out)=0.9 TD=1400n RISE=21
.meas tran f02 param='20/(tb02-ta02)'
.meas tran ta04 WHEN v(out)=0.9 TD=2400n RISE=1
.meas tran tb04 WHEN v(out)=0.9 TD=2400n RISE=21
.meas tran f04 param='20/(tb04-ta04)'
.meas tran ta05 WHEN v(out)=0.9 TD=3400n RISE=1
.meas tran tb05 WHEN v(out)=0.9 TD=3400n RISE=21
.meas tran f05 param='20/(tb05-ta05)'
.meas tran ta06 WHEN v(out)=0.9 TD=4400n RISE=1
.meas tran tb06 WHEN v(out)=0.9 TD=4400n RISE=21
.meas tran f06 param='20/(tb06-ta06)'
.meas tran ta07 WHEN v(out)=0.9 TD=5400n RISE=1
.meas tran tb07 WHEN v(out)=0.9 TD=5400n RISE=21
.meas tran f07 param='20/(tb07-ta07)'
.meas tran ta09 WHEN v(out)=0.9 TD=6400n RISE=1
.meas tran tb09 WHEN v(out)=0.9 TD=6400n RISE=21
.meas tran f09 param='20/(tb09-ta09)'
.meas tran ta11 WHEN v(out)=0.9 TD=7400n RISE=1
.meas tran tb11 WHEN v(out)=0.9 TD=7400n RISE=21
.meas tran f11 param='20/(tb11-ta11)'
.meas tran ta13 WHEN v(out)=0.9 TD=8400n RISE=1
.meas tran tb13 WHEN v(out)=0.9 TD=8400n RISE=21
.meas tran f13 param='20/(tb13-ta13)'
.meas tran ta15 WHEN v(out)=0.9 TD=9400n RISE=1
.meas tran tb15 WHEN v(out)=0.9 TD=9400n RISE=21
.meas tran f15 param='20/(tb15-ta15)'
.meas tran ta18 WHEN v(out)=0.9 TD=10400n RISE=1
.meas tran tb18 WHEN v(out)=0.9 TD=10400n RISE=21
.meas tran f18 param='20/(tb18-ta18)'
.meas tran kvco param='(f11-f07)/0.4'
.meas tran kvco_lo param='(f09-f07)/0.2'
.meas tran kvco_hi param='(f11-f09)/0.2'
.meas tran fmin_low param='min(min(f00,f02),min(f04,f05))'
.tran 20p 11000n"}
C {devices/lab_pin.sym} 0 -30 3 0 {name=l1 lab=VDD}
C {devices/lab_pin.sym} 0 30 1 0 {name=l2 lab=0}
C {devices/lab_pin.sym} 400 -30 3 0 {name=l3 lab=vc}
C {devices/lab_pin.sym} 400 30 1 0 {name=l4 lab=0}
C {devices/lab_pin.sym} 800 -60 3 0 {name=l5 lab=VDD}
C {devices/lab_pin.sym} 730 0 0 0 {name=l6 lab=vc}
C {devices/lab_pin.sym} 870 0 0 1 {name=l7 lab=out}
C {devices/lab_pin.sym} 800 60 1 0 {name=l8 lab=0}
C {devices/lab_pin.sym} 1200 -30 3 0 {name=l9 lab=out}
C {devices/lab_pin.sym} 1200 30 1 0 {name=l10 lab=0}
