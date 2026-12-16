v {xschem version=3.4.5 file_version=1.2
}
G {}
T {tb_tt_sar8_dc: tt_sar8 DC conversions at tt 27 C (8 codes 2 .. 253), clk 10 MHz, 500 Ohm analog pins (written by libs/soc_tt_sar/cells.py)} -400 -200 0 0 0.5 0.5 {}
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
C {devices/vsource.sym} 600 900 0 0 {name=Vin value="PWL(0 0.017578 850.0n 0.017578 851.0n 0.123047 1850.0n 0.123047 1851.0n 0.453516 2850.0n 0.453516 2851.0n 0.706641 3850.0n 0.706641 3851.0n 0.903516 4850.0n 0.903516 4851.0n 1.353516 5850.0n 1.353516 5851.0n 1.691016 6850.0n 1.691016 6851.0n 1.782422)" savecurrent=false}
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
C {devices/bsource.sym} 1500 600 0 0 {name=Bcode VAR=V FUNC=1*u(v(uo0)-0.9)+2*u(v(uo1)-0.9)+4*u(v(uo2)-0.9)+8*u(v(uo3)-0.9)+16*u(v(uo4)-0.9)+32*u(v(uo5)-0.9)+64*u(v(uo6)-0.9)+128*u(v(uo7)-0.9)}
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
value="* DC inputs at code centres: codes [2, 17, 64, 100, 128, 192, 240, 253] (VIN = (code + 0.5) * 1.8 / 256), one per conversion
.tran 0.1n 8350n
.options method=gear reltol=1e-3
.include $::SKYWATER_STDCELLS/sky130_fd_sc_hd.spice
.save v(code) v(uio0) v(uio1) v(uio2) v(uio3) v(clk) v(vin_pin) v(vin_src) v(vrefp_pin) v(vcm_pin) v(x_tile.top) i(Vdd) i(Vrp)
.meas tran c0 FIND v(code) AT=1300.0n
.meas tran c1 FIND v(code) AT=2300.0n
.meas tran c2 FIND v(code) AT=3300.0n
.meas tran c3 FIND v(code) AT=4300.0n
.meas tran c4 FIND v(code) AT=5300.0n
.meas tran c5 FIND v(code) AT=6300.0n
.meas tran c6 FIND v(code) AT=7300.0n
.meas tran c7 FIND v(code) AT=8300.0n
.meas tran errmax param='max(max(max(max(max(max(max(abs(c0-2),abs(c1-17)),abs(c2-64)),abs(c3-100)),abs(c4-128)),abs(c5-192)),abs(c6-240)),abs(c7-253))'
.meas tran cmax param='max(max(max(max(max(max(max(c0,c1),c2),c3),c4),c5),c6),c7)'
.meas tran range_ok param='(c0<=3)*(c7>=252)'
.meas tran inlmax param='max(max(max(max(max(max(max(abs(c0-(c0+(c7-c0)*(2-2)/251)),abs(c1-(c0+(c7-c0)*(17-2)/251))),abs(c2-(c0+(c7-c0)*(64-2)/251))),abs(c3-(c0+(c7-c0)*(100-2)/251))),abs(c4-(c0+(c7-c0)*(128-2)/251))),abs(c5-(c0+(c7-c0)*(192-2)/251))),abs(c6-(c0+(c7-c0)*(240-2)/251))),abs(c7-(c0+(c7-c0)*(253-2)/251)))'
.meas tran td2 WHEN v(uio0)=0.9 RISE=2
.meas tran td3 WHEN v(uio0)=0.9 RISE=3
.meas tran tconv param='td3-td2'
.meas tran idd AVG i(Vdd) FROM=1250n TO=8250n
.meas tran iddabs param='-idd'
.meas tran irp AVG i(Vrp) FROM=1250n TO=8250n
.meas tran irefabs param='abs(irp)'
.meas tran ped0 FIND v(x_tile.top) AT=455.0n
.meas tran pedv0 param='ped0-0.017578'
.meas tran ped1 FIND v(x_tile.top) AT=1455.0n
.meas tran pedv1 param='ped1-0.123047'
.meas tran ped2 FIND v(x_tile.top) AT=2455.0n
.meas tran pedv2 param='ped2-0.453516'
.meas tran ped3 FIND v(x_tile.top) AT=3455.0n
.meas tran pedv3 param='ped3-0.706641'
.meas tran ped4 FIND v(x_tile.top) AT=4455.0n
.meas tran pedv4 param='ped4-0.903516'
.meas tran ped5 FIND v(x_tile.top) AT=5455.0n
.meas tran pedv5 param='ped5-1.353516'
.meas tran ped6 FIND v(x_tile.top) AT=6455.0n
.meas tran pedv6 param='ped6-1.691016'
.meas tran ped7 FIND v(x_tile.top) AT=7455.0n
.meas tran pedv7 param='ped7-1.782422'
.meas tran ped_hi param='max(max(max(max(max(max(max(pedv0,pedv1),pedv2),pedv3),pedv4),pedv5),pedv6),pedv7)'
.meas tran ped_lo param='min(min(min(min(min(min(min(pedv0,pedv1),pedv2),pedv3),pedv4),pedv5),pedv6),pedv7)'
.meas tran ped_spread param='ped_hi-ped_lo'
.meas tran ped_abs param='max(abs(ped_hi),abs(ped_lo))'
.meas tran vin_min MIN v(vin_pin) FROM=1250n TO=8250n
.meas tran vin_max MAX v(vin_pin) FROM=1250n TO=8250n
.meas tran vin_min0 MIN v(vin_pin) FROM=250n TO=450n
.meas tran vcm0 AVG v(vcm_pin) FROM=100n TO=150n
.meas tran vcm0_err param='abs(vcm0-0.9)'
* s3 / s17: analog DC error before the last strobe, its residual after a two-point calibration at codes 17 and 240, and the codes' consistency with it
.meas tran vtop0 FIND v(x_tile.top) AT=1199.0n
.meas tran vcms0 FIND v(vcm_pin) AT=1199.0n
.meas tran ea0 param='(vtop0-vcms0)/0.00703125+floor(c0/2+0.25)*2+1-2.5'
.meas tran vtop1 FIND v(x_tile.top) AT=2199.0n
.meas tran vcms1 FIND v(vcm_pin) AT=2199.0n
.meas tran ea1 param='(vtop1-vcms1)/0.00703125+floor(c1/2+0.25)*2+1-17.5'
.meas tran vtop2 FIND v(x_tile.top) AT=3199.0n
.meas tran vcms2 FIND v(vcm_pin) AT=3199.0n
.meas tran ea2 param='(vtop2-vcms2)/0.00703125+floor(c2/2+0.25)*2+1-64.5'
.meas tran vtop3 FIND v(x_tile.top) AT=4199.0n
.meas tran vcms3 FIND v(vcm_pin) AT=4199.0n
.meas tran ea3 param='(vtop3-vcms3)/0.00703125+floor(c3/2+0.25)*2+1-100.5'
.meas tran vtop4 FIND v(x_tile.top) AT=5199.0n
.meas tran vcms4 FIND v(vcm_pin) AT=5199.0n
.meas tran ea4 param='(vtop4-vcms4)/0.00703125+floor(c4/2+0.25)*2+1-128.5'
.meas tran vtop5 FIND v(x_tile.top) AT=6199.0n
.meas tran vcms5 FIND v(vcm_pin) AT=6199.0n
.meas tran ea5 param='(vtop5-vcms5)/0.00703125+floor(c5/2+0.25)*2+1-192.5'
.meas tran vtop6 FIND v(x_tile.top) AT=7199.0n
.meas tran vcms6 FIND v(vcm_pin) AT=7199.0n
.meas tran ea6 param='(vtop6-vcms6)/0.00703125+floor(c6/2+0.25)*2+1-240.5'
.meas tran vtop7 FIND v(x_tile.top) AT=8199.0n
.meas tran vcms7 FIND v(vcm_pin) AT=8199.0n
.meas tran ea7 param='(vtop7-vcms7)/0.00703125+floor(c7/2+0.25)*2+1-253.5'
.meas tran gain_pct param='100*(ea7-ea0)/251'
.meas tran eamax param='max(max(max(max(max(max(max(abs(ea0),abs(ea1)),abs(ea2)),abs(ea3)),abs(ea4)),abs(ea5)),abs(ea6)),abs(ea7))'
.meas tran ecal0 param='ea0-(ea1+(ea6-ea1)*(-15)/223)'
.meas tran ecal1 param='ea1-(ea1+(ea6-ea1)*(0)/223)'
.meas tran ecal2 param='ea2-(ea1+(ea6-ea1)*(47)/223)'
.meas tran ecal3 param='ea3-(ea1+(ea6-ea1)*(83)/223)'
.meas tran ecal4 param='ea4-(ea1+(ea6-ea1)*(111)/223)'
.meas tran ecal5 param='ea5-(ea1+(ea6-ea1)*(175)/223)'
.meas tran ecal6 param='ea6-(ea1+(ea6-ea1)*(223)/223)'
.meas tran ecal7 param='ea7-(ea1+(ea6-ea1)*(236)/223)'
.meas tran calerr param='max(max(max(max(max(abs(ecal0),abs(ecal2)),abs(ecal3)),abs(ecal4)),abs(ecal5)),abs(ecal7))'
.meas tran w0 param='ea0+2.5-c0'
.meas tran w1 param='ea1+17.5-c1'
.meas tran w2 param='ea2+64.5-c2'
.meas tran w3 param='ea3+100.5-c3'
.meas tran w4 param='ea4+128.5-c4'
.meas tran w5 param='ea5+192.5-c5'
.meas tran w6 param='ea6+240.5-c6'
.meas tran w7 param='ea7+253.5-c7'
.meas tran cwin param='max(max(max(max(max(max(max(w0,w1),w2),w3),w4),w5),w6),w7)-min(min(min(min(min(min(min(w0,w1),w2),w3),w4),w5),w6),w7)'"}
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
