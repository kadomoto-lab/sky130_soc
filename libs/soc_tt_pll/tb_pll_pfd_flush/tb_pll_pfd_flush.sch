v {xschem version=3.4.5 file_version=1.2
}
G {}
C {devices/vsource.sym} 0 0 0 0 {name=Vdd value=1.8 savecurrent=false}
C {devices/vsource.sym} 400 0 0 0 {name=Vr0m400 value="PWL(0 0 50n 0 50.1n 1.8 70n 1.8 70.1n 0)" savecurrent=false}
C {devices/vsource.sym} 800 0 0 0 {name=Vf0m400 value="PWL(0 0 49.6000n 0 49.7000n 1.8 70n 1.8 70.1n 0)" savecurrent=false}
C {devices/res.sym} 1200 0 0 0 {name=Rr0m400 value=300 m=1}
C {devices/res.sym} 1600 0 0 0 {name=Rf0m400 value=300 m=1}
C {sky130_ana_ip/ana_pfd/ana_pfd.sym} 2000 0 0 0 {name=x0m400}
C {devices/capa.sym} 0 400 0 0 {name=Cu0m400 value=5f m=1}
C {devices/capa.sym} 400 400 0 0 {name=Cd0m400 value=5f m=1}
C {devices/vsource.sym} 800 400 0 0 {name=Vrum400 value="PWL(0 0 10n 0 10.1n 1.8 15n 1.8 15.1n 0 50n 0 50.1n 1.8 70n 1.8 70.1n 0)" savecurrent=false}
C {devices/vsource.sym} 1200 400 0 0 {name=Vfum400 value="PWL(0 0 49.6000n 0 49.7000n 1.8 70n 1.8 70.1n 0)" savecurrent=false}
C {devices/res.sym} 1600 400 0 0 {name=Rrum400 value=300 m=1}
C {devices/res.sym} 2000 400 0 0 {name=Rfum400 value=300 m=1}
C {sky130_ana_ip/ana_pfd/ana_pfd.sym} 0 800 0 0 {name=xum400}
C {devices/capa.sym} 400 800 0 0 {name=Cuum400 value=5f m=1}
C {devices/capa.sym} 800 800 0 0 {name=Cdum400 value=5f m=1}
C {devices/vsource.sym} 1200 800 0 0 {name=Vrdm400 value="PWL(0 0 50n 0 50.1n 1.8 70n 1.8 70.1n 0)" savecurrent=false}
C {devices/vsource.sym} 1600 800 0 0 {name=Vfdm400 value="PWL(0 0 10n 0 10.1n 1.8 15n 1.8 15.1n 0 49.6000n 0 49.7000n 1.8 70n 1.8 70.1n 0)" savecurrent=false}
C {devices/res.sym} 2000 800 0 0 {name=Rrdm400 value=300 m=1}
C {devices/res.sym} 0 1200 0 0 {name=Rfdm400 value=300 m=1}
C {sky130_ana_ip/ana_pfd/ana_pfd.sym} 400 1200 0 0 {name=xdm400}
C {devices/capa.sym} 800 1200 0 0 {name=Cudm400 value=5f m=1}
C {devices/capa.sym} 1200 1200 0 0 {name=Cddm400 value=5f m=1}
C {devices/vsource.sym} 1600 1200 0 0 {name=Vr0m300 value="PWL(0 0 50n 0 50.1n 1.8 70n 1.8 70.1n 0)" savecurrent=false}
C {devices/vsource.sym} 2000 1200 0 0 {name=Vf0m300 value="PWL(0 0 49.7000n 0 49.8000n 1.8 70n 1.8 70.1n 0)" savecurrent=false}
C {devices/res.sym} 0 1600 0 0 {name=Rr0m300 value=300 m=1}
C {devices/res.sym} 400 1600 0 0 {name=Rf0m300 value=300 m=1}
C {sky130_ana_ip/ana_pfd/ana_pfd.sym} 800 1600 0 0 {name=x0m300}
C {devices/capa.sym} 1200 1600 0 0 {name=Cu0m300 value=5f m=1}
C {devices/capa.sym} 1600 1600 0 0 {name=Cd0m300 value=5f m=1}
C {devices/vsource.sym} 2000 1600 0 0 {name=Vrum300 value="PWL(0 0 10n 0 10.1n 1.8 15n 1.8 15.1n 0 50n 0 50.1n 1.8 70n 1.8 70.1n 0)" savecurrent=false}
C {devices/vsource.sym} 0 2000 0 0 {name=Vfum300 value="PWL(0 0 49.7000n 0 49.8000n 1.8 70n 1.8 70.1n 0)" savecurrent=false}
C {devices/res.sym} 400 2000 0 0 {name=Rrum300 value=300 m=1}
C {devices/res.sym} 800 2000 0 0 {name=Rfum300 value=300 m=1}
C {sky130_ana_ip/ana_pfd/ana_pfd.sym} 1200 2000 0 0 {name=xum300}
C {devices/capa.sym} 1600 2000 0 0 {name=Cuum300 value=5f m=1}
C {devices/capa.sym} 2000 2000 0 0 {name=Cdum300 value=5f m=1}
C {devices/vsource.sym} 0 2400 0 0 {name=Vrdm300 value="PWL(0 0 50n 0 50.1n 1.8 70n 1.8 70.1n 0)" savecurrent=false}
C {devices/vsource.sym} 400 2400 0 0 {name=Vfdm300 value="PWL(0 0 10n 0 10.1n 1.8 15n 1.8 15.1n 0 49.7000n 0 49.8000n 1.8 70n 1.8 70.1n 0)" savecurrent=false}
C {devices/res.sym} 800 2400 0 0 {name=Rrdm300 value=300 m=1}
C {devices/res.sym} 1200 2400 0 0 {name=Rfdm300 value=300 m=1}
C {sky130_ana_ip/ana_pfd/ana_pfd.sym} 1600 2400 0 0 {name=xdm300}
C {devices/capa.sym} 2000 2400 0 0 {name=Cudm300 value=5f m=1}
C {devices/capa.sym} 0 2800 0 0 {name=Cddm300 value=5f m=1}
C {devices/vsource.sym} 400 2800 0 0 {name=Vr0m200 value="PWL(0 0 50n 0 50.1n 1.8 70n 1.8 70.1n 0)" savecurrent=false}
C {devices/vsource.sym} 800 2800 0 0 {name=Vf0m200 value="PWL(0 0 49.8000n 0 49.9000n 1.8 70n 1.8 70.1n 0)" savecurrent=false}
C {devices/res.sym} 1200 2800 0 0 {name=Rr0m200 value=300 m=1}
C {devices/res.sym} 1600 2800 0 0 {name=Rf0m200 value=300 m=1}
C {sky130_ana_ip/ana_pfd/ana_pfd.sym} 2000 2800 0 0 {name=x0m200}
C {devices/capa.sym} 0 3200 0 0 {name=Cu0m200 value=5f m=1}
C {devices/capa.sym} 400 3200 0 0 {name=Cd0m200 value=5f m=1}
C {devices/vsource.sym} 800 3200 0 0 {name=Vrum200 value="PWL(0 0 10n 0 10.1n 1.8 15n 1.8 15.1n 0 50n 0 50.1n 1.8 70n 1.8 70.1n 0)" savecurrent=false}
C {devices/vsource.sym} 1200 3200 0 0 {name=Vfum200 value="PWL(0 0 49.8000n 0 49.9000n 1.8 70n 1.8 70.1n 0)" savecurrent=false}
C {devices/res.sym} 1600 3200 0 0 {name=Rrum200 value=300 m=1}
C {devices/res.sym} 2000 3200 0 0 {name=Rfum200 value=300 m=1}
C {sky130_ana_ip/ana_pfd/ana_pfd.sym} 0 3600 0 0 {name=xum200}
C {devices/capa.sym} 400 3600 0 0 {name=Cuum200 value=5f m=1}
C {devices/capa.sym} 800 3600 0 0 {name=Cdum200 value=5f m=1}
C {devices/vsource.sym} 1200 3600 0 0 {name=Vrdm200 value="PWL(0 0 50n 0 50.1n 1.8 70n 1.8 70.1n 0)" savecurrent=false}
C {devices/vsource.sym} 1600 3600 0 0 {name=Vfdm200 value="PWL(0 0 10n 0 10.1n 1.8 15n 1.8 15.1n 0 49.8000n 0 49.9000n 1.8 70n 1.8 70.1n 0)" savecurrent=false}
C {devices/res.sym} 2000 3600 0 0 {name=Rrdm200 value=300 m=1}
C {devices/res.sym} 0 4000 0 0 {name=Rfdm200 value=300 m=1}
C {sky130_ana_ip/ana_pfd/ana_pfd.sym} 400 4000 0 0 {name=xdm200}
C {devices/capa.sym} 800 4000 0 0 {name=Cudm200 value=5f m=1}
C {devices/capa.sym} 1200 4000 0 0 {name=Cddm200 value=5f m=1}
C {devices/vsource.sym} 1600 4000 0 0 {name=Vr0m150 value="PWL(0 0 50n 0 50.1n 1.8 70n 1.8 70.1n 0)" savecurrent=false}
C {devices/vsource.sym} 2000 4000 0 0 {name=Vf0m150 value="PWL(0 0 49.8500n 0 49.9500n 1.8 70n 1.8 70.1n 0)" savecurrent=false}
C {devices/res.sym} 0 4400 0 0 {name=Rr0m150 value=300 m=1}
C {devices/res.sym} 400 4400 0 0 {name=Rf0m150 value=300 m=1}
C {sky130_ana_ip/ana_pfd/ana_pfd.sym} 800 4400 0 0 {name=x0m150}
C {devices/capa.sym} 1200 4400 0 0 {name=Cu0m150 value=5f m=1}
C {devices/capa.sym} 1600 4400 0 0 {name=Cd0m150 value=5f m=1}
C {devices/vsource.sym} 2000 4400 0 0 {name=Vrum150 value="PWL(0 0 10n 0 10.1n 1.8 15n 1.8 15.1n 0 50n 0 50.1n 1.8 70n 1.8 70.1n 0)" savecurrent=false}
C {devices/vsource.sym} 0 4800 0 0 {name=Vfum150 value="PWL(0 0 49.8500n 0 49.9500n 1.8 70n 1.8 70.1n 0)" savecurrent=false}
C {devices/res.sym} 400 4800 0 0 {name=Rrum150 value=300 m=1}
C {devices/res.sym} 800 4800 0 0 {name=Rfum150 value=300 m=1}
C {sky130_ana_ip/ana_pfd/ana_pfd.sym} 1200 4800 0 0 {name=xum150}
C {devices/capa.sym} 1600 4800 0 0 {name=Cuum150 value=5f m=1}
C {devices/capa.sym} 2000 4800 0 0 {name=Cdum150 value=5f m=1}
C {devices/vsource.sym} 0 5200 0 0 {name=Vrdm150 value="PWL(0 0 50n 0 50.1n 1.8 70n 1.8 70.1n 0)" savecurrent=false}
C {devices/vsource.sym} 400 5200 0 0 {name=Vfdm150 value="PWL(0 0 10n 0 10.1n 1.8 15n 1.8 15.1n 0 49.8500n 0 49.9500n 1.8 70n 1.8 70.1n 0)" savecurrent=false}
C {devices/res.sym} 800 5200 0 0 {name=Rrdm150 value=300 m=1}
C {devices/res.sym} 1200 5200 0 0 {name=Rfdm150 value=300 m=1}
C {sky130_ana_ip/ana_pfd/ana_pfd.sym} 1600 5200 0 0 {name=xdm150}
C {devices/capa.sym} 2000 5200 0 0 {name=Cudm150 value=5f m=1}
C {devices/capa.sym} 0 5600 0 0 {name=Cddm150 value=5f m=1}
C {devices/vsource.sym} 400 5600 0 0 {name=Vr0m100 value="PWL(0 0 50n 0 50.1n 1.8 70n 1.8 70.1n 0)" savecurrent=false}
C {devices/vsource.sym} 800 5600 0 0 {name=Vf0m100 value="PWL(0 0 49.9000n 0 50.0000n 1.8 70n 1.8 70.1n 0)" savecurrent=false}
C {devices/res.sym} 1200 5600 0 0 {name=Rr0m100 value=300 m=1}
C {devices/res.sym} 1600 5600 0 0 {name=Rf0m100 value=300 m=1}
C {sky130_ana_ip/ana_pfd/ana_pfd.sym} 2000 5600 0 0 {name=x0m100}
C {devices/capa.sym} 0 6000 0 0 {name=Cu0m100 value=5f m=1}
C {devices/capa.sym} 400 6000 0 0 {name=Cd0m100 value=5f m=1}
C {devices/vsource.sym} 800 6000 0 0 {name=Vrum100 value="PWL(0 0 10n 0 10.1n 1.8 15n 1.8 15.1n 0 50n 0 50.1n 1.8 70n 1.8 70.1n 0)" savecurrent=false}
C {devices/vsource.sym} 1200 6000 0 0 {name=Vfum100 value="PWL(0 0 49.9000n 0 50.0000n 1.8 70n 1.8 70.1n 0)" savecurrent=false}
C {devices/res.sym} 1600 6000 0 0 {name=Rrum100 value=300 m=1}
C {devices/res.sym} 2000 6000 0 0 {name=Rfum100 value=300 m=1}
C {sky130_ana_ip/ana_pfd/ana_pfd.sym} 0 6400 0 0 {name=xum100}
C {devices/capa.sym} 400 6400 0 0 {name=Cuum100 value=5f m=1}
C {devices/capa.sym} 800 6400 0 0 {name=Cdum100 value=5f m=1}
C {devices/vsource.sym} 1200 6400 0 0 {name=Vrdm100 value="PWL(0 0 50n 0 50.1n 1.8 70n 1.8 70.1n 0)" savecurrent=false}
C {devices/vsource.sym} 1600 6400 0 0 {name=Vfdm100 value="PWL(0 0 10n 0 10.1n 1.8 15n 1.8 15.1n 0 49.9000n 0 50.0000n 1.8 70n 1.8 70.1n 0)" savecurrent=false}
C {devices/res.sym} 2000 6400 0 0 {name=Rrdm100 value=300 m=1}
C {devices/res.sym} 0 6800 0 0 {name=Rfdm100 value=300 m=1}
C {sky130_ana_ip/ana_pfd/ana_pfd.sym} 400 6800 0 0 {name=xdm100}
C {devices/capa.sym} 800 6800 0 0 {name=Cudm100 value=5f m=1}
C {devices/capa.sym} 1200 6800 0 0 {name=Cddm100 value=5f m=1}
C {devices/vsource.sym} 1600 6800 0 0 {name=Vr0m50 value="PWL(0 0 50n 0 50.1n 1.8 70n 1.8 70.1n 0)" savecurrent=false}
C {devices/vsource.sym} 2000 6800 0 0 {name=Vf0m50 value="PWL(0 0 49.9500n 0 50.0500n 1.8 70n 1.8 70.1n 0)" savecurrent=false}
C {devices/res.sym} 0 7200 0 0 {name=Rr0m50 value=300 m=1}
C {devices/res.sym} 400 7200 0 0 {name=Rf0m50 value=300 m=1}
C {sky130_ana_ip/ana_pfd/ana_pfd.sym} 800 7200 0 0 {name=x0m50}
C {devices/capa.sym} 1200 7200 0 0 {name=Cu0m50 value=5f m=1}
C {devices/capa.sym} 1600 7200 0 0 {name=Cd0m50 value=5f m=1}
C {devices/vsource.sym} 2000 7200 0 0 {name=Vrum50 value="PWL(0 0 10n 0 10.1n 1.8 15n 1.8 15.1n 0 50n 0 50.1n 1.8 70n 1.8 70.1n 0)" savecurrent=false}
C {devices/vsource.sym} 0 7600 0 0 {name=Vfum50 value="PWL(0 0 49.9500n 0 50.0500n 1.8 70n 1.8 70.1n 0)" savecurrent=false}
C {devices/res.sym} 400 7600 0 0 {name=Rrum50 value=300 m=1}
C {devices/res.sym} 800 7600 0 0 {name=Rfum50 value=300 m=1}
C {sky130_ana_ip/ana_pfd/ana_pfd.sym} 1200 7600 0 0 {name=xum50}
C {devices/capa.sym} 1600 7600 0 0 {name=Cuum50 value=5f m=1}
C {devices/capa.sym} 2000 7600 0 0 {name=Cdum50 value=5f m=1}
C {devices/vsource.sym} 0 8000 0 0 {name=Vrdm50 value="PWL(0 0 50n 0 50.1n 1.8 70n 1.8 70.1n 0)" savecurrent=false}
C {devices/vsource.sym} 400 8000 0 0 {name=Vfdm50 value="PWL(0 0 10n 0 10.1n 1.8 15n 1.8 15.1n 0 49.9500n 0 50.0500n 1.8 70n 1.8 70.1n 0)" savecurrent=false}
C {devices/res.sym} 800 8000 0 0 {name=Rrdm50 value=300 m=1}
C {devices/res.sym} 1200 8000 0 0 {name=Rfdm50 value=300 m=1}
C {sky130_ana_ip/ana_pfd/ana_pfd.sym} 1600 8000 0 0 {name=xdm50}
C {devices/capa.sym} 2000 8000 0 0 {name=Cudm50 value=5f m=1}
C {devices/capa.sym} 0 8400 0 0 {name=Cddm50 value=5f m=1}
C {devices/vsource.sym} 400 8400 0 0 {name=Vr0p0 value="PWL(0 0 50n 0 50.1n 1.8 70n 1.8 70.1n 0)" savecurrent=false}
C {devices/vsource.sym} 800 8400 0 0 {name=Vf0p0 value="PWL(0 0 50.0000n 0 50.1000n 1.8 70n 1.8 70.1n 0)" savecurrent=false}
C {devices/res.sym} 1200 8400 0 0 {name=Rr0p0 value=300 m=1}
C {devices/res.sym} 1600 8400 0 0 {name=Rf0p0 value=300 m=1}
C {sky130_ana_ip/ana_pfd/ana_pfd.sym} 2000 8400 0 0 {name=x0p0}
C {devices/capa.sym} 0 8800 0 0 {name=Cu0p0 value=5f m=1}
C {devices/capa.sym} 400 8800 0 0 {name=Cd0p0 value=5f m=1}
C {devices/vsource.sym} 800 8800 0 0 {name=Vrup0 value="PWL(0 0 10n 0 10.1n 1.8 15n 1.8 15.1n 0 50n 0 50.1n 1.8 70n 1.8 70.1n 0)" savecurrent=false}
C {devices/vsource.sym} 1200 8800 0 0 {name=Vfup0 value="PWL(0 0 50.0000n 0 50.1000n 1.8 70n 1.8 70.1n 0)" savecurrent=false}
C {devices/res.sym} 1600 8800 0 0 {name=Rrup0 value=300 m=1}
C {devices/res.sym} 2000 8800 0 0 {name=Rfup0 value=300 m=1}
C {sky130_ana_ip/ana_pfd/ana_pfd.sym} 0 9200 0 0 {name=xup0}
C {devices/capa.sym} 400 9200 0 0 {name=Cuup0 value=5f m=1}
C {devices/capa.sym} 800 9200 0 0 {name=Cdup0 value=5f m=1}
C {devices/vsource.sym} 1200 9200 0 0 {name=Vrdp0 value="PWL(0 0 50n 0 50.1n 1.8 70n 1.8 70.1n 0)" savecurrent=false}
C {devices/vsource.sym} 1600 9200 0 0 {name=Vfdp0 value="PWL(0 0 10n 0 10.1n 1.8 15n 1.8 15.1n 0 50.0000n 0 50.1000n 1.8 70n 1.8 70.1n 0)" savecurrent=false}
C {devices/res.sym} 2000 9200 0 0 {name=Rrdp0 value=300 m=1}
C {devices/res.sym} 0 9600 0 0 {name=Rfdp0 value=300 m=1}
C {sky130_ana_ip/ana_pfd/ana_pfd.sym} 400 9600 0 0 {name=xdp0}
C {devices/capa.sym} 800 9600 0 0 {name=Cudp0 value=5f m=1}
C {devices/capa.sym} 1200 9600 0 0 {name=Cddp0 value=5f m=1}
C {devices/vsource.sym} 1600 9600 0 0 {name=Vr0p50 value="PWL(0 0 50n 0 50.1n 1.8 70n 1.8 70.1n 0)" savecurrent=false}
C {devices/vsource.sym} 2000 9600 0 0 {name=Vf0p50 value="PWL(0 0 50.0500n 0 50.1500n 1.8 70n 1.8 70.1n 0)" savecurrent=false}
C {devices/res.sym} 0 10000 0 0 {name=Rr0p50 value=300 m=1}
C {devices/res.sym} 400 10000 0 0 {name=Rf0p50 value=300 m=1}
C {sky130_ana_ip/ana_pfd/ana_pfd.sym} 800 10000 0 0 {name=x0p50}
C {devices/capa.sym} 1200 10000 0 0 {name=Cu0p50 value=5f m=1}
C {devices/capa.sym} 1600 10000 0 0 {name=Cd0p50 value=5f m=1}
C {devices/vsource.sym} 2000 10000 0 0 {name=Vrup50 value="PWL(0 0 10n 0 10.1n 1.8 15n 1.8 15.1n 0 50n 0 50.1n 1.8 70n 1.8 70.1n 0)" savecurrent=false}
C {devices/vsource.sym} 0 10400 0 0 {name=Vfup50 value="PWL(0 0 50.0500n 0 50.1500n 1.8 70n 1.8 70.1n 0)" savecurrent=false}
C {devices/res.sym} 400 10400 0 0 {name=Rrup50 value=300 m=1}
C {devices/res.sym} 800 10400 0 0 {name=Rfup50 value=300 m=1}
C {sky130_ana_ip/ana_pfd/ana_pfd.sym} 1200 10400 0 0 {name=xup50}
C {devices/capa.sym} 1600 10400 0 0 {name=Cuup50 value=5f m=1}
C {devices/capa.sym} 2000 10400 0 0 {name=Cdup50 value=5f m=1}
C {devices/vsource.sym} 0 10800 0 0 {name=Vrdp50 value="PWL(0 0 50n 0 50.1n 1.8 70n 1.8 70.1n 0)" savecurrent=false}
C {devices/vsource.sym} 400 10800 0 0 {name=Vfdp50 value="PWL(0 0 10n 0 10.1n 1.8 15n 1.8 15.1n 0 50.0500n 0 50.1500n 1.8 70n 1.8 70.1n 0)" savecurrent=false}
C {devices/res.sym} 800 10800 0 0 {name=Rrdp50 value=300 m=1}
C {devices/res.sym} 1200 10800 0 0 {name=Rfdp50 value=300 m=1}
C {sky130_ana_ip/ana_pfd/ana_pfd.sym} 1600 10800 0 0 {name=xdp50}
C {devices/capa.sym} 2000 10800 0 0 {name=Cudp50 value=5f m=1}
C {devices/capa.sym} 0 11200 0 0 {name=Cddp50 value=5f m=1}
C {devices/vsource.sym} 400 11200 0 0 {name=Vr0p100 value="PWL(0 0 50n 0 50.1n 1.8 70n 1.8 70.1n 0)" savecurrent=false}
C {devices/vsource.sym} 800 11200 0 0 {name=Vf0p100 value="PWL(0 0 50.1000n 0 50.2000n 1.8 70n 1.8 70.1n 0)" savecurrent=false}
C {devices/res.sym} 1200 11200 0 0 {name=Rr0p100 value=300 m=1}
C {devices/res.sym} 1600 11200 0 0 {name=Rf0p100 value=300 m=1}
C {sky130_ana_ip/ana_pfd/ana_pfd.sym} 2000 11200 0 0 {name=x0p100}
C {devices/capa.sym} 0 11600 0 0 {name=Cu0p100 value=5f m=1}
C {devices/capa.sym} 400 11600 0 0 {name=Cd0p100 value=5f m=1}
C {devices/vsource.sym} 800 11600 0 0 {name=Vrup100 value="PWL(0 0 10n 0 10.1n 1.8 15n 1.8 15.1n 0 50n 0 50.1n 1.8 70n 1.8 70.1n 0)" savecurrent=false}
C {devices/vsource.sym} 1200 11600 0 0 {name=Vfup100 value="PWL(0 0 50.1000n 0 50.2000n 1.8 70n 1.8 70.1n 0)" savecurrent=false}
C {devices/res.sym} 1600 11600 0 0 {name=Rrup100 value=300 m=1}
C {devices/res.sym} 2000 11600 0 0 {name=Rfup100 value=300 m=1}
C {sky130_ana_ip/ana_pfd/ana_pfd.sym} 0 12000 0 0 {name=xup100}
C {devices/capa.sym} 400 12000 0 0 {name=Cuup100 value=5f m=1}
C {devices/capa.sym} 800 12000 0 0 {name=Cdup100 value=5f m=1}
C {devices/vsource.sym} 1200 12000 0 0 {name=Vrdp100 value="PWL(0 0 50n 0 50.1n 1.8 70n 1.8 70.1n 0)" savecurrent=false}
C {devices/vsource.sym} 1600 12000 0 0 {name=Vfdp100 value="PWL(0 0 10n 0 10.1n 1.8 15n 1.8 15.1n 0 50.1000n 0 50.2000n 1.8 70n 1.8 70.1n 0)" savecurrent=false}
C {devices/res.sym} 2000 12000 0 0 {name=Rrdp100 value=300 m=1}
C {devices/res.sym} 0 12400 0 0 {name=Rfdp100 value=300 m=1}
C {sky130_ana_ip/ana_pfd/ana_pfd.sym} 400 12400 0 0 {name=xdp100}
C {devices/capa.sym} 800 12400 0 0 {name=Cudp100 value=5f m=1}
C {devices/capa.sym} 1200 12400 0 0 {name=Cddp100 value=5f m=1}
C {devices/vsource.sym} 1600 12400 0 0 {name=Vr0p150 value="PWL(0 0 50n 0 50.1n 1.8 70n 1.8 70.1n 0)" savecurrent=false}
C {devices/vsource.sym} 2000 12400 0 0 {name=Vf0p150 value="PWL(0 0 50.1500n 0 50.2500n 1.8 70n 1.8 70.1n 0)" savecurrent=false}
C {devices/res.sym} 0 12800 0 0 {name=Rr0p150 value=300 m=1}
C {devices/res.sym} 400 12800 0 0 {name=Rf0p150 value=300 m=1}
C {sky130_ana_ip/ana_pfd/ana_pfd.sym} 800 12800 0 0 {name=x0p150}
C {devices/capa.sym} 1200 12800 0 0 {name=Cu0p150 value=5f m=1}
C {devices/capa.sym} 1600 12800 0 0 {name=Cd0p150 value=5f m=1}
C {devices/vsource.sym} 2000 12800 0 0 {name=Vrup150 value="PWL(0 0 10n 0 10.1n 1.8 15n 1.8 15.1n 0 50n 0 50.1n 1.8 70n 1.8 70.1n 0)" savecurrent=false}
C {devices/vsource.sym} 0 13200 0 0 {name=Vfup150 value="PWL(0 0 50.1500n 0 50.2500n 1.8 70n 1.8 70.1n 0)" savecurrent=false}
C {devices/res.sym} 400 13200 0 0 {name=Rrup150 value=300 m=1}
C {devices/res.sym} 800 13200 0 0 {name=Rfup150 value=300 m=1}
C {sky130_ana_ip/ana_pfd/ana_pfd.sym} 1200 13200 0 0 {name=xup150}
C {devices/capa.sym} 1600 13200 0 0 {name=Cuup150 value=5f m=1}
C {devices/capa.sym} 2000 13200 0 0 {name=Cdup150 value=5f m=1}
C {devices/vsource.sym} 0 13600 0 0 {name=Vrdp150 value="PWL(0 0 50n 0 50.1n 1.8 70n 1.8 70.1n 0)" savecurrent=false}
C {devices/vsource.sym} 400 13600 0 0 {name=Vfdp150 value="PWL(0 0 10n 0 10.1n 1.8 15n 1.8 15.1n 0 50.1500n 0 50.2500n 1.8 70n 1.8 70.1n 0)" savecurrent=false}
C {devices/res.sym} 800 13600 0 0 {name=Rrdp150 value=300 m=1}
C {devices/res.sym} 1200 13600 0 0 {name=Rfdp150 value=300 m=1}
C {sky130_ana_ip/ana_pfd/ana_pfd.sym} 1600 13600 0 0 {name=xdp150}
C {devices/capa.sym} 2000 13600 0 0 {name=Cudp150 value=5f m=1}
C {devices/capa.sym} 0 14000 0 0 {name=Cddp150 value=5f m=1}
C {devices/vsource.sym} 400 14000 0 0 {name=Vr0p200 value="PWL(0 0 50n 0 50.1n 1.8 70n 1.8 70.1n 0)" savecurrent=false}
C {devices/vsource.sym} 800 14000 0 0 {name=Vf0p200 value="PWL(0 0 50.2000n 0 50.3000n 1.8 70n 1.8 70.1n 0)" savecurrent=false}
C {devices/res.sym} 1200 14000 0 0 {name=Rr0p200 value=300 m=1}
C {devices/res.sym} 1600 14000 0 0 {name=Rf0p200 value=300 m=1}
C {sky130_ana_ip/ana_pfd/ana_pfd.sym} 2000 14000 0 0 {name=x0p200}
C {devices/capa.sym} 0 14400 0 0 {name=Cu0p200 value=5f m=1}
C {devices/capa.sym} 400 14400 0 0 {name=Cd0p200 value=5f m=1}
C {devices/vsource.sym} 800 14400 0 0 {name=Vrup200 value="PWL(0 0 10n 0 10.1n 1.8 15n 1.8 15.1n 0 50n 0 50.1n 1.8 70n 1.8 70.1n 0)" savecurrent=false}
C {devices/vsource.sym} 1200 14400 0 0 {name=Vfup200 value="PWL(0 0 50.2000n 0 50.3000n 1.8 70n 1.8 70.1n 0)" savecurrent=false}
C {devices/res.sym} 1600 14400 0 0 {name=Rrup200 value=300 m=1}
C {devices/res.sym} 2000 14400 0 0 {name=Rfup200 value=300 m=1}
C {sky130_ana_ip/ana_pfd/ana_pfd.sym} 0 14800 0 0 {name=xup200}
C {devices/capa.sym} 400 14800 0 0 {name=Cuup200 value=5f m=1}
C {devices/capa.sym} 800 14800 0 0 {name=Cdup200 value=5f m=1}
C {devices/vsource.sym} 1200 14800 0 0 {name=Vrdp200 value="PWL(0 0 50n 0 50.1n 1.8 70n 1.8 70.1n 0)" savecurrent=false}
C {devices/vsource.sym} 1600 14800 0 0 {name=Vfdp200 value="PWL(0 0 10n 0 10.1n 1.8 15n 1.8 15.1n 0 50.2000n 0 50.3000n 1.8 70n 1.8 70.1n 0)" savecurrent=false}
C {devices/res.sym} 2000 14800 0 0 {name=Rrdp200 value=300 m=1}
C {devices/res.sym} 0 15200 0 0 {name=Rfdp200 value=300 m=1}
C {sky130_ana_ip/ana_pfd/ana_pfd.sym} 400 15200 0 0 {name=xdp200}
C {devices/capa.sym} 800 15200 0 0 {name=Cudp200 value=5f m=1}
C {devices/capa.sym} 1200 15200 0 0 {name=Cddp200 value=5f m=1}
C {devices/vsource.sym} 1600 15200 0 0 {name=Vr0p300 value="PWL(0 0 50n 0 50.1n 1.8 70n 1.8 70.1n 0)" savecurrent=false}
C {devices/vsource.sym} 2000 15200 0 0 {name=Vf0p300 value="PWL(0 0 50.3000n 0 50.4000n 1.8 70n 1.8 70.1n 0)" savecurrent=false}
C {devices/res.sym} 0 15600 0 0 {name=Rr0p300 value=300 m=1}
C {devices/res.sym} 400 15600 0 0 {name=Rf0p300 value=300 m=1}
C {sky130_ana_ip/ana_pfd/ana_pfd.sym} 800 15600 0 0 {name=x0p300}
C {devices/capa.sym} 1200 15600 0 0 {name=Cu0p300 value=5f m=1}
C {devices/capa.sym} 1600 15600 0 0 {name=Cd0p300 value=5f m=1}
C {devices/vsource.sym} 2000 15600 0 0 {name=Vrup300 value="PWL(0 0 10n 0 10.1n 1.8 15n 1.8 15.1n 0 50n 0 50.1n 1.8 70n 1.8 70.1n 0)" savecurrent=false}
C {devices/vsource.sym} 0 16000 0 0 {name=Vfup300 value="PWL(0 0 50.3000n 0 50.4000n 1.8 70n 1.8 70.1n 0)" savecurrent=false}
C {devices/res.sym} 400 16000 0 0 {name=Rrup300 value=300 m=1}
C {devices/res.sym} 800 16000 0 0 {name=Rfup300 value=300 m=1}
C {sky130_ana_ip/ana_pfd/ana_pfd.sym} 1200 16000 0 0 {name=xup300}
C {devices/capa.sym} 1600 16000 0 0 {name=Cuup300 value=5f m=1}
C {devices/capa.sym} 2000 16000 0 0 {name=Cdup300 value=5f m=1}
C {devices/vsource.sym} 0 16400 0 0 {name=Vrdp300 value="PWL(0 0 50n 0 50.1n 1.8 70n 1.8 70.1n 0)" savecurrent=false}
C {devices/vsource.sym} 400 16400 0 0 {name=Vfdp300 value="PWL(0 0 10n 0 10.1n 1.8 15n 1.8 15.1n 0 50.3000n 0 50.4000n 1.8 70n 1.8 70.1n 0)" savecurrent=false}
C {devices/res.sym} 800 16400 0 0 {name=Rrdp300 value=300 m=1}
C {devices/res.sym} 1200 16400 0 0 {name=Rfdp300 value=300 m=1}
C {sky130_ana_ip/ana_pfd/ana_pfd.sym} 1600 16400 0 0 {name=xdp300}
C {devices/capa.sym} 2000 16400 0 0 {name=Cudp300 value=5f m=1}
C {devices/capa.sym} 0 16800 0 0 {name=Cddp300 value=5f m=1}
C {devices/vsource.sym} 400 16800 0 0 {name=Vr0p400 value="PWL(0 0 50n 0 50.1n 1.8 70n 1.8 70.1n 0)" savecurrent=false}
C {devices/vsource.sym} 800 16800 0 0 {name=Vf0p400 value="PWL(0 0 50.4000n 0 50.5000n 1.8 70n 1.8 70.1n 0)" savecurrent=false}
C {devices/res.sym} 1200 16800 0 0 {name=Rr0p400 value=300 m=1}
C {devices/res.sym} 1600 16800 0 0 {name=Rf0p400 value=300 m=1}
C {sky130_ana_ip/ana_pfd/ana_pfd.sym} 2000 16800 0 0 {name=x0p400}
C {devices/capa.sym} 0 17200 0 0 {name=Cu0p400 value=5f m=1}
C {devices/capa.sym} 400 17200 0 0 {name=Cd0p400 value=5f m=1}
C {devices/vsource.sym} 800 17200 0 0 {name=Vrup400 value="PWL(0 0 10n 0 10.1n 1.8 15n 1.8 15.1n 0 50n 0 50.1n 1.8 70n 1.8 70.1n 0)" savecurrent=false}
C {devices/vsource.sym} 1200 17200 0 0 {name=Vfup400 value="PWL(0 0 50.4000n 0 50.5000n 1.8 70n 1.8 70.1n 0)" savecurrent=false}
C {devices/res.sym} 1600 17200 0 0 {name=Rrup400 value=300 m=1}
C {devices/res.sym} 2000 17200 0 0 {name=Rfup400 value=300 m=1}
C {sky130_ana_ip/ana_pfd/ana_pfd.sym} 0 17600 0 0 {name=xup400}
C {devices/capa.sym} 400 17600 0 0 {name=Cuup400 value=5f m=1}
C {devices/capa.sym} 800 17600 0 0 {name=Cdup400 value=5f m=1}
C {devices/vsource.sym} 1200 17600 0 0 {name=Vrdp400 value="PWL(0 0 50n 0 50.1n 1.8 70n 1.8 70.1n 0)" savecurrent=false}
C {devices/vsource.sym} 1600 17600 0 0 {name=Vfdp400 value="PWL(0 0 10n 0 10.1n 1.8 15n 1.8 15.1n 0 50.4000n 0 50.5000n 1.8 70n 1.8 70.1n 0)" savecurrent=false}
C {devices/res.sym} 2000 17600 0 0 {name=Rrdp400 value=300 m=1}
C {devices/res.sym} 0 18000 0 0 {name=Rfdp400 value=300 m=1}
C {sky130_ana_ip/ana_pfd/ana_pfd.sym} 400 18000 0 0 {name=xdp400}
C {devices/capa.sym} 800 18000 0 0 {name=Cudp400 value=5f m=1}
C {devices/capa.sym} 1200 18000 0 0 {name=Cddp400 value=5f m=1}
C {devices/code_shown.sym} 0 -1200 0 0 {name=s1
only_toplevel=false
value=".tran 5p 100n
.meas tran up0m400 FIND v(up0m400) AT=99n
.meas tran dn0m400 FIND v(dn0m400) AT=99n
.meas tran upum400 FIND v(upum400) AT=99n
.meas tran dnum400 FIND v(dnum400) AT=99n
.meas tran updm400 FIND v(updm400) AT=99n
.meas tran dndm400 FIND v(dndm400) AT=99n
.meas tran worst_m400 param='max(max(max(up0m400,dn0m400),max(upum400,dnum400)),max(updm400,dndm400))'
.meas tran up0m300 FIND v(up0m300) AT=99n
.meas tran dn0m300 FIND v(dn0m300) AT=99n
.meas tran upum300 FIND v(upum300) AT=99n
.meas tran dnum300 FIND v(dnum300) AT=99n
.meas tran updm300 FIND v(updm300) AT=99n
.meas tran dndm300 FIND v(dndm300) AT=99n
.meas tran worst_m300 param='max(max(max(up0m300,dn0m300),max(upum300,dnum300)),max(updm300,dndm300))'
.meas tran up0m200 FIND v(up0m200) AT=99n
.meas tran dn0m200 FIND v(dn0m200) AT=99n
.meas tran upum200 FIND v(upum200) AT=99n
.meas tran dnum200 FIND v(dnum200) AT=99n
.meas tran updm200 FIND v(updm200) AT=99n
.meas tran dndm200 FIND v(dndm200) AT=99n
.meas tran worst_m200 param='max(max(max(up0m200,dn0m200),max(upum200,dnum200)),max(updm200,dndm200))'
.meas tran up0m150 FIND v(up0m150) AT=99n
.meas tran dn0m150 FIND v(dn0m150) AT=99n
.meas tran upum150 FIND v(upum150) AT=99n
.meas tran dnum150 FIND v(dnum150) AT=99n
.meas tran updm150 FIND v(updm150) AT=99n
.meas tran dndm150 FIND v(dndm150) AT=99n
.meas tran worst_m150 param='max(max(max(up0m150,dn0m150),max(upum150,dnum150)),max(updm150,dndm150))'
.meas tran up0m100 FIND v(up0m100) AT=99n
.meas tran dn0m100 FIND v(dn0m100) AT=99n
.meas tran upum100 FIND v(upum100) AT=99n
.meas tran dnum100 FIND v(dnum100) AT=99n
.meas tran updm100 FIND v(updm100) AT=99n
.meas tran dndm100 FIND v(dndm100) AT=99n
.meas tran worst_m100 param='max(max(max(up0m100,dn0m100),max(upum100,dnum100)),max(updm100,dndm100))'
.meas tran up0m50 FIND v(up0m50) AT=99n
.meas tran dn0m50 FIND v(dn0m50) AT=99n
.meas tran upum50 FIND v(upum50) AT=99n
.meas tran dnum50 FIND v(dnum50) AT=99n
.meas tran updm50 FIND v(updm50) AT=99n
.meas tran dndm50 FIND v(dndm50) AT=99n
.meas tran worst_m50 param='max(max(max(up0m50,dn0m50),max(upum50,dnum50)),max(updm50,dndm50))'
.meas tran up0p0 FIND v(up0p0) AT=99n
.meas tran dn0p0 FIND v(dn0p0) AT=99n
.meas tran upup0 FIND v(upup0) AT=99n
.meas tran dnup0 FIND v(dnup0) AT=99n
.meas tran updp0 FIND v(updp0) AT=99n
.meas tran dndp0 FIND v(dndp0) AT=99n
.meas tran worst_p0 param='max(max(max(up0p0,dn0p0),max(upup0,dnup0)),max(updp0,dndp0))'
.meas tran up0p50 FIND v(up0p50) AT=99n
.meas tran dn0p50 FIND v(dn0p50) AT=99n
.meas tran upup50 FIND v(upup50) AT=99n
.meas tran dnup50 FIND v(dnup50) AT=99n
.meas tran updp50 FIND v(updp50) AT=99n
.meas tran dndp50 FIND v(dndp50) AT=99n
.meas tran worst_p50 param='max(max(max(up0p50,dn0p50),max(upup50,dnup50)),max(updp50,dndp50))'
.meas tran up0p100 FIND v(up0p100) AT=99n
.meas tran dn0p100 FIND v(dn0p100) AT=99n
.meas tran upup100 FIND v(upup100) AT=99n
.meas tran dnup100 FIND v(dnup100) AT=99n
.meas tran updp100 FIND v(updp100) AT=99n
.meas tran dndp100 FIND v(dndp100) AT=99n
.meas tran worst_p100 param='max(max(max(up0p100,dn0p100),max(upup100,dnup100)),max(updp100,dndp100))'
.meas tran up0p150 FIND v(up0p150) AT=99n
.meas tran dn0p150 FIND v(dn0p150) AT=99n
.meas tran upup150 FIND v(upup150) AT=99n
.meas tran dnup150 FIND v(dnup150) AT=99n
.meas tran updp150 FIND v(updp150) AT=99n
.meas tran dndp150 FIND v(dndp150) AT=99n
.meas tran worst_p150 param='max(max(max(up0p150,dn0p150),max(upup150,dnup150)),max(updp150,dndp150))'
.meas tran up0p200 FIND v(up0p200) AT=99n
.meas tran dn0p200 FIND v(dn0p200) AT=99n
.meas tran upup200 FIND v(upup200) AT=99n
.meas tran dnup200 FIND v(dnup200) AT=99n
.meas tran updp200 FIND v(updp200) AT=99n
.meas tran dndp200 FIND v(dndp200) AT=99n
.meas tran worst_p200 param='max(max(max(up0p200,dn0p200),max(upup200,dnup200)),max(updp200,dndp200))'
.meas tran up0p300 FIND v(up0p300) AT=99n
.meas tran dn0p300 FIND v(dn0p300) AT=99n
.meas tran upup300 FIND v(upup300) AT=99n
.meas tran dnup300 FIND v(dnup300) AT=99n
.meas tran updp300 FIND v(updp300) AT=99n
.meas tran dndp300 FIND v(dndp300) AT=99n
.meas tran worst_p300 param='max(max(max(up0p300,dn0p300),max(upup300,dnup300)),max(updp300,dndp300))'
.meas tran up0p400 FIND v(up0p400) AT=99n
.meas tran dn0p400 FIND v(dn0p400) AT=99n
.meas tran upup400 FIND v(upup400) AT=99n
.meas tran dnup400 FIND v(dnup400) AT=99n
.meas tran updp400 FIND v(updp400) AT=99n
.meas tran dndp400 FIND v(dndp400) AT=99n
.meas tran worst_p400 param='max(max(max(up0p400,dn0p400),max(upup400,dnup400)),max(updp400,dndp400))'
.meas tran upu_pre FIND v(upup0) AT=40n
.meas tran dnd_pre FIND v(dndp0) AT=40n"}
C {devices/lab_pin.sym} 0 -30 3 0 {name=l1 lab=VDD}
C {devices/lab_pin.sym} 0 30 1 0 {name=l2 lab=0}
C {devices/lab_pin.sym} 400 -30 3 0 {name=l3 lab=rs0m400}
C {devices/lab_pin.sym} 400 30 1 0 {name=l4 lab=0}
C {devices/lab_pin.sym} 800 -30 3 0 {name=l5 lab=fs0m400}
C {devices/lab_pin.sym} 800 30 1 0 {name=l6 lab=0}
C {devices/lab_pin.sym} 1200 -30 3 0 {name=l7 lab=rs0m400}
C {devices/lab_pin.sym} 1200 30 1 0 {name=l8 lab=r0m400}
C {devices/lab_pin.sym} 1600 -30 3 0 {name=l9 lab=fs0m400}
C {devices/lab_pin.sym} 1600 30 1 0 {name=l10 lab=f0m400}
C {devices/lab_pin.sym} 2000 -60 3 0 {name=l11 lab=VDD}
C {devices/lab_pin.sym} 1940 -10 0 0 {name=l12 lab=r0m400}
C {devices/lab_pin.sym} 1940 10 0 0 {name=l13 lab=f0m400}
C {devices/lab_pin.sym} 2060 -10 0 1 {name=l14 lab=up0m400}
C {devices/lab_pin.sym} 2060 10 0 1 {name=l15 lab=dn0m400}
C {devices/lab_pin.sym} 2000 60 1 0 {name=l16 lab=0}
C {devices/lab_pin.sym} 0 370 3 0 {name=l17 lab=up0m400}
C {devices/lab_pin.sym} 0 430 1 0 {name=l18 lab=0}
C {devices/lab_pin.sym} 400 370 3 0 {name=l19 lab=dn0m400}
C {devices/lab_pin.sym} 400 430 1 0 {name=l20 lab=0}
C {devices/lab_pin.sym} 800 370 3 0 {name=l21 lab=rsum400}
C {devices/lab_pin.sym} 800 430 1 0 {name=l22 lab=0}
C {devices/lab_pin.sym} 1200 370 3 0 {name=l23 lab=fsum400}
C {devices/lab_pin.sym} 1200 430 1 0 {name=l24 lab=0}
C {devices/lab_pin.sym} 1600 370 3 0 {name=l25 lab=rsum400}
C {devices/lab_pin.sym} 1600 430 1 0 {name=l26 lab=rum400}
C {devices/lab_pin.sym} 2000 370 3 0 {name=l27 lab=fsum400}
C {devices/lab_pin.sym} 2000 430 1 0 {name=l28 lab=fum400}
C {devices/lab_pin.sym} 0 740 3 0 {name=l29 lab=VDD}
C {devices/lab_pin.sym} -60 790 0 0 {name=l30 lab=rum400}
C {devices/lab_pin.sym} -60 810 0 0 {name=l31 lab=fum400}
C {devices/lab_pin.sym} 60 790 0 1 {name=l32 lab=upum400}
C {devices/lab_pin.sym} 60 810 0 1 {name=l33 lab=dnum400}
C {devices/lab_pin.sym} 0 860 1 0 {name=l34 lab=0}
C {devices/lab_pin.sym} 400 770 3 0 {name=l35 lab=upum400}
C {devices/lab_pin.sym} 400 830 1 0 {name=l36 lab=0}
C {devices/lab_pin.sym} 800 770 3 0 {name=l37 lab=dnum400}
C {devices/lab_pin.sym} 800 830 1 0 {name=l38 lab=0}
C {devices/lab_pin.sym} 1200 770 3 0 {name=l39 lab=rsdm400}
C {devices/lab_pin.sym} 1200 830 1 0 {name=l40 lab=0}
C {devices/lab_pin.sym} 1600 770 3 0 {name=l41 lab=fsdm400}
C {devices/lab_pin.sym} 1600 830 1 0 {name=l42 lab=0}
C {devices/lab_pin.sym} 2000 770 3 0 {name=l43 lab=rsdm400}
C {devices/lab_pin.sym} 2000 830 1 0 {name=l44 lab=rdm400}
C {devices/lab_pin.sym} 0 1170 3 0 {name=l45 lab=fsdm400}
C {devices/lab_pin.sym} 0 1230 1 0 {name=l46 lab=fdm400}
C {devices/lab_pin.sym} 400 1140 3 0 {name=l47 lab=VDD}
C {devices/lab_pin.sym} 340 1190 0 0 {name=l48 lab=rdm400}
C {devices/lab_pin.sym} 340 1210 0 0 {name=l49 lab=fdm400}
C {devices/lab_pin.sym} 460 1190 0 1 {name=l50 lab=updm400}
C {devices/lab_pin.sym} 460 1210 0 1 {name=l51 lab=dndm400}
C {devices/lab_pin.sym} 400 1260 1 0 {name=l52 lab=0}
C {devices/lab_pin.sym} 800 1170 3 0 {name=l53 lab=updm400}
C {devices/lab_pin.sym} 800 1230 1 0 {name=l54 lab=0}
C {devices/lab_pin.sym} 1200 1170 3 0 {name=l55 lab=dndm400}
C {devices/lab_pin.sym} 1200 1230 1 0 {name=l56 lab=0}
C {devices/lab_pin.sym} 1600 1170 3 0 {name=l57 lab=rs0m300}
C {devices/lab_pin.sym} 1600 1230 1 0 {name=l58 lab=0}
C {devices/lab_pin.sym} 2000 1170 3 0 {name=l59 lab=fs0m300}
C {devices/lab_pin.sym} 2000 1230 1 0 {name=l60 lab=0}
C {devices/lab_pin.sym} 0 1570 3 0 {name=l61 lab=rs0m300}
C {devices/lab_pin.sym} 0 1630 1 0 {name=l62 lab=r0m300}
C {devices/lab_pin.sym} 400 1570 3 0 {name=l63 lab=fs0m300}
C {devices/lab_pin.sym} 400 1630 1 0 {name=l64 lab=f0m300}
C {devices/lab_pin.sym} 800 1540 3 0 {name=l65 lab=VDD}
C {devices/lab_pin.sym} 740 1590 0 0 {name=l66 lab=r0m300}
C {devices/lab_pin.sym} 740 1610 0 0 {name=l67 lab=f0m300}
C {devices/lab_pin.sym} 860 1590 0 1 {name=l68 lab=up0m300}
C {devices/lab_pin.sym} 860 1610 0 1 {name=l69 lab=dn0m300}
C {devices/lab_pin.sym} 800 1660 1 0 {name=l70 lab=0}
C {devices/lab_pin.sym} 1200 1570 3 0 {name=l71 lab=up0m300}
C {devices/lab_pin.sym} 1200 1630 1 0 {name=l72 lab=0}
C {devices/lab_pin.sym} 1600 1570 3 0 {name=l73 lab=dn0m300}
C {devices/lab_pin.sym} 1600 1630 1 0 {name=l74 lab=0}
C {devices/lab_pin.sym} 2000 1570 3 0 {name=l75 lab=rsum300}
C {devices/lab_pin.sym} 2000 1630 1 0 {name=l76 lab=0}
C {devices/lab_pin.sym} 0 1970 3 0 {name=l77 lab=fsum300}
C {devices/lab_pin.sym} 0 2030 1 0 {name=l78 lab=0}
C {devices/lab_pin.sym} 400 1970 3 0 {name=l79 lab=rsum300}
C {devices/lab_pin.sym} 400 2030 1 0 {name=l80 lab=rum300}
C {devices/lab_pin.sym} 800 1970 3 0 {name=l81 lab=fsum300}
C {devices/lab_pin.sym} 800 2030 1 0 {name=l82 lab=fum300}
C {devices/lab_pin.sym} 1200 1940 3 0 {name=l83 lab=VDD}
C {devices/lab_pin.sym} 1140 1990 0 0 {name=l84 lab=rum300}
C {devices/lab_pin.sym} 1140 2010 0 0 {name=l85 lab=fum300}
C {devices/lab_pin.sym} 1260 1990 0 1 {name=l86 lab=upum300}
C {devices/lab_pin.sym} 1260 2010 0 1 {name=l87 lab=dnum300}
C {devices/lab_pin.sym} 1200 2060 1 0 {name=l88 lab=0}
C {devices/lab_pin.sym} 1600 1970 3 0 {name=l89 lab=upum300}
C {devices/lab_pin.sym} 1600 2030 1 0 {name=l90 lab=0}
C {devices/lab_pin.sym} 2000 1970 3 0 {name=l91 lab=dnum300}
C {devices/lab_pin.sym} 2000 2030 1 0 {name=l92 lab=0}
C {devices/lab_pin.sym} 0 2370 3 0 {name=l93 lab=rsdm300}
C {devices/lab_pin.sym} 0 2430 1 0 {name=l94 lab=0}
C {devices/lab_pin.sym} 400 2370 3 0 {name=l95 lab=fsdm300}
C {devices/lab_pin.sym} 400 2430 1 0 {name=l96 lab=0}
C {devices/lab_pin.sym} 800 2370 3 0 {name=l97 lab=rsdm300}
C {devices/lab_pin.sym} 800 2430 1 0 {name=l98 lab=rdm300}
C {devices/lab_pin.sym} 1200 2370 3 0 {name=l99 lab=fsdm300}
C {devices/lab_pin.sym} 1200 2430 1 0 {name=l100 lab=fdm300}
C {devices/lab_pin.sym} 1600 2340 3 0 {name=l101 lab=VDD}
C {devices/lab_pin.sym} 1540 2390 0 0 {name=l102 lab=rdm300}
C {devices/lab_pin.sym} 1540 2410 0 0 {name=l103 lab=fdm300}
C {devices/lab_pin.sym} 1660 2390 0 1 {name=l104 lab=updm300}
C {devices/lab_pin.sym} 1660 2410 0 1 {name=l105 lab=dndm300}
C {devices/lab_pin.sym} 1600 2460 1 0 {name=l106 lab=0}
C {devices/lab_pin.sym} 2000 2370 3 0 {name=l107 lab=updm300}
C {devices/lab_pin.sym} 2000 2430 1 0 {name=l108 lab=0}
C {devices/lab_pin.sym} 0 2770 3 0 {name=l109 lab=dndm300}
C {devices/lab_pin.sym} 0 2830 1 0 {name=l110 lab=0}
C {devices/lab_pin.sym} 400 2770 3 0 {name=l111 lab=rs0m200}
C {devices/lab_pin.sym} 400 2830 1 0 {name=l112 lab=0}
C {devices/lab_pin.sym} 800 2770 3 0 {name=l113 lab=fs0m200}
C {devices/lab_pin.sym} 800 2830 1 0 {name=l114 lab=0}
C {devices/lab_pin.sym} 1200 2770 3 0 {name=l115 lab=rs0m200}
C {devices/lab_pin.sym} 1200 2830 1 0 {name=l116 lab=r0m200}
C {devices/lab_pin.sym} 1600 2770 3 0 {name=l117 lab=fs0m200}
C {devices/lab_pin.sym} 1600 2830 1 0 {name=l118 lab=f0m200}
C {devices/lab_pin.sym} 2000 2740 3 0 {name=l119 lab=VDD}
C {devices/lab_pin.sym} 1940 2790 0 0 {name=l120 lab=r0m200}
C {devices/lab_pin.sym} 1940 2810 0 0 {name=l121 lab=f0m200}
C {devices/lab_pin.sym} 2060 2790 0 1 {name=l122 lab=up0m200}
C {devices/lab_pin.sym} 2060 2810 0 1 {name=l123 lab=dn0m200}
C {devices/lab_pin.sym} 2000 2860 1 0 {name=l124 lab=0}
C {devices/lab_pin.sym} 0 3170 3 0 {name=l125 lab=up0m200}
C {devices/lab_pin.sym} 0 3230 1 0 {name=l126 lab=0}
C {devices/lab_pin.sym} 400 3170 3 0 {name=l127 lab=dn0m200}
C {devices/lab_pin.sym} 400 3230 1 0 {name=l128 lab=0}
C {devices/lab_pin.sym} 800 3170 3 0 {name=l129 lab=rsum200}
C {devices/lab_pin.sym} 800 3230 1 0 {name=l130 lab=0}
C {devices/lab_pin.sym} 1200 3170 3 0 {name=l131 lab=fsum200}
C {devices/lab_pin.sym} 1200 3230 1 0 {name=l132 lab=0}
C {devices/lab_pin.sym} 1600 3170 3 0 {name=l133 lab=rsum200}
C {devices/lab_pin.sym} 1600 3230 1 0 {name=l134 lab=rum200}
C {devices/lab_pin.sym} 2000 3170 3 0 {name=l135 lab=fsum200}
C {devices/lab_pin.sym} 2000 3230 1 0 {name=l136 lab=fum200}
C {devices/lab_pin.sym} 0 3540 3 0 {name=l137 lab=VDD}
C {devices/lab_pin.sym} -60 3590 0 0 {name=l138 lab=rum200}
C {devices/lab_pin.sym} -60 3610 0 0 {name=l139 lab=fum200}
C {devices/lab_pin.sym} 60 3590 0 1 {name=l140 lab=upum200}
C {devices/lab_pin.sym} 60 3610 0 1 {name=l141 lab=dnum200}
C {devices/lab_pin.sym} 0 3660 1 0 {name=l142 lab=0}
C {devices/lab_pin.sym} 400 3570 3 0 {name=l143 lab=upum200}
C {devices/lab_pin.sym} 400 3630 1 0 {name=l144 lab=0}
C {devices/lab_pin.sym} 800 3570 3 0 {name=l145 lab=dnum200}
C {devices/lab_pin.sym} 800 3630 1 0 {name=l146 lab=0}
C {devices/lab_pin.sym} 1200 3570 3 0 {name=l147 lab=rsdm200}
C {devices/lab_pin.sym} 1200 3630 1 0 {name=l148 lab=0}
C {devices/lab_pin.sym} 1600 3570 3 0 {name=l149 lab=fsdm200}
C {devices/lab_pin.sym} 1600 3630 1 0 {name=l150 lab=0}
C {devices/lab_pin.sym} 2000 3570 3 0 {name=l151 lab=rsdm200}
C {devices/lab_pin.sym} 2000 3630 1 0 {name=l152 lab=rdm200}
C {devices/lab_pin.sym} 0 3970 3 0 {name=l153 lab=fsdm200}
C {devices/lab_pin.sym} 0 4030 1 0 {name=l154 lab=fdm200}
C {devices/lab_pin.sym} 400 3940 3 0 {name=l155 lab=VDD}
C {devices/lab_pin.sym} 340 3990 0 0 {name=l156 lab=rdm200}
C {devices/lab_pin.sym} 340 4010 0 0 {name=l157 lab=fdm200}
C {devices/lab_pin.sym} 460 3990 0 1 {name=l158 lab=updm200}
C {devices/lab_pin.sym} 460 4010 0 1 {name=l159 lab=dndm200}
C {devices/lab_pin.sym} 400 4060 1 0 {name=l160 lab=0}
C {devices/lab_pin.sym} 800 3970 3 0 {name=l161 lab=updm200}
C {devices/lab_pin.sym} 800 4030 1 0 {name=l162 lab=0}
C {devices/lab_pin.sym} 1200 3970 3 0 {name=l163 lab=dndm200}
C {devices/lab_pin.sym} 1200 4030 1 0 {name=l164 lab=0}
C {devices/lab_pin.sym} 1600 3970 3 0 {name=l165 lab=rs0m150}
C {devices/lab_pin.sym} 1600 4030 1 0 {name=l166 lab=0}
C {devices/lab_pin.sym} 2000 3970 3 0 {name=l167 lab=fs0m150}
C {devices/lab_pin.sym} 2000 4030 1 0 {name=l168 lab=0}
C {devices/lab_pin.sym} 0 4370 3 0 {name=l169 lab=rs0m150}
C {devices/lab_pin.sym} 0 4430 1 0 {name=l170 lab=r0m150}
C {devices/lab_pin.sym} 400 4370 3 0 {name=l171 lab=fs0m150}
C {devices/lab_pin.sym} 400 4430 1 0 {name=l172 lab=f0m150}
C {devices/lab_pin.sym} 800 4340 3 0 {name=l173 lab=VDD}
C {devices/lab_pin.sym} 740 4390 0 0 {name=l174 lab=r0m150}
C {devices/lab_pin.sym} 740 4410 0 0 {name=l175 lab=f0m150}
C {devices/lab_pin.sym} 860 4390 0 1 {name=l176 lab=up0m150}
C {devices/lab_pin.sym} 860 4410 0 1 {name=l177 lab=dn0m150}
C {devices/lab_pin.sym} 800 4460 1 0 {name=l178 lab=0}
C {devices/lab_pin.sym} 1200 4370 3 0 {name=l179 lab=up0m150}
C {devices/lab_pin.sym} 1200 4430 1 0 {name=l180 lab=0}
C {devices/lab_pin.sym} 1600 4370 3 0 {name=l181 lab=dn0m150}
C {devices/lab_pin.sym} 1600 4430 1 0 {name=l182 lab=0}
C {devices/lab_pin.sym} 2000 4370 3 0 {name=l183 lab=rsum150}
C {devices/lab_pin.sym} 2000 4430 1 0 {name=l184 lab=0}
C {devices/lab_pin.sym} 0 4770 3 0 {name=l185 lab=fsum150}
C {devices/lab_pin.sym} 0 4830 1 0 {name=l186 lab=0}
C {devices/lab_pin.sym} 400 4770 3 0 {name=l187 lab=rsum150}
C {devices/lab_pin.sym} 400 4830 1 0 {name=l188 lab=rum150}
C {devices/lab_pin.sym} 800 4770 3 0 {name=l189 lab=fsum150}
C {devices/lab_pin.sym} 800 4830 1 0 {name=l190 lab=fum150}
C {devices/lab_pin.sym} 1200 4740 3 0 {name=l191 lab=VDD}
C {devices/lab_pin.sym} 1140 4790 0 0 {name=l192 lab=rum150}
C {devices/lab_pin.sym} 1140 4810 0 0 {name=l193 lab=fum150}
C {devices/lab_pin.sym} 1260 4790 0 1 {name=l194 lab=upum150}
C {devices/lab_pin.sym} 1260 4810 0 1 {name=l195 lab=dnum150}
C {devices/lab_pin.sym} 1200 4860 1 0 {name=l196 lab=0}
C {devices/lab_pin.sym} 1600 4770 3 0 {name=l197 lab=upum150}
C {devices/lab_pin.sym} 1600 4830 1 0 {name=l198 lab=0}
C {devices/lab_pin.sym} 2000 4770 3 0 {name=l199 lab=dnum150}
C {devices/lab_pin.sym} 2000 4830 1 0 {name=l200 lab=0}
C {devices/lab_pin.sym} 0 5170 3 0 {name=l201 lab=rsdm150}
C {devices/lab_pin.sym} 0 5230 1 0 {name=l202 lab=0}
C {devices/lab_pin.sym} 400 5170 3 0 {name=l203 lab=fsdm150}
C {devices/lab_pin.sym} 400 5230 1 0 {name=l204 lab=0}
C {devices/lab_pin.sym} 800 5170 3 0 {name=l205 lab=rsdm150}
C {devices/lab_pin.sym} 800 5230 1 0 {name=l206 lab=rdm150}
C {devices/lab_pin.sym} 1200 5170 3 0 {name=l207 lab=fsdm150}
C {devices/lab_pin.sym} 1200 5230 1 0 {name=l208 lab=fdm150}
C {devices/lab_pin.sym} 1600 5140 3 0 {name=l209 lab=VDD}
C {devices/lab_pin.sym} 1540 5190 0 0 {name=l210 lab=rdm150}
C {devices/lab_pin.sym} 1540 5210 0 0 {name=l211 lab=fdm150}
C {devices/lab_pin.sym} 1660 5190 0 1 {name=l212 lab=updm150}
C {devices/lab_pin.sym} 1660 5210 0 1 {name=l213 lab=dndm150}
C {devices/lab_pin.sym} 1600 5260 1 0 {name=l214 lab=0}
C {devices/lab_pin.sym} 2000 5170 3 0 {name=l215 lab=updm150}
C {devices/lab_pin.sym} 2000 5230 1 0 {name=l216 lab=0}
C {devices/lab_pin.sym} 0 5570 3 0 {name=l217 lab=dndm150}
C {devices/lab_pin.sym} 0 5630 1 0 {name=l218 lab=0}
C {devices/lab_pin.sym} 400 5570 3 0 {name=l219 lab=rs0m100}
C {devices/lab_pin.sym} 400 5630 1 0 {name=l220 lab=0}
C {devices/lab_pin.sym} 800 5570 3 0 {name=l221 lab=fs0m100}
C {devices/lab_pin.sym} 800 5630 1 0 {name=l222 lab=0}
C {devices/lab_pin.sym} 1200 5570 3 0 {name=l223 lab=rs0m100}
C {devices/lab_pin.sym} 1200 5630 1 0 {name=l224 lab=r0m100}
C {devices/lab_pin.sym} 1600 5570 3 0 {name=l225 lab=fs0m100}
C {devices/lab_pin.sym} 1600 5630 1 0 {name=l226 lab=f0m100}
C {devices/lab_pin.sym} 2000 5540 3 0 {name=l227 lab=VDD}
C {devices/lab_pin.sym} 1940 5590 0 0 {name=l228 lab=r0m100}
C {devices/lab_pin.sym} 1940 5610 0 0 {name=l229 lab=f0m100}
C {devices/lab_pin.sym} 2060 5590 0 1 {name=l230 lab=up0m100}
C {devices/lab_pin.sym} 2060 5610 0 1 {name=l231 lab=dn0m100}
C {devices/lab_pin.sym} 2000 5660 1 0 {name=l232 lab=0}
C {devices/lab_pin.sym} 0 5970 3 0 {name=l233 lab=up0m100}
C {devices/lab_pin.sym} 0 6030 1 0 {name=l234 lab=0}
C {devices/lab_pin.sym} 400 5970 3 0 {name=l235 lab=dn0m100}
C {devices/lab_pin.sym} 400 6030 1 0 {name=l236 lab=0}
C {devices/lab_pin.sym} 800 5970 3 0 {name=l237 lab=rsum100}
C {devices/lab_pin.sym} 800 6030 1 0 {name=l238 lab=0}
C {devices/lab_pin.sym} 1200 5970 3 0 {name=l239 lab=fsum100}
C {devices/lab_pin.sym} 1200 6030 1 0 {name=l240 lab=0}
C {devices/lab_pin.sym} 1600 5970 3 0 {name=l241 lab=rsum100}
C {devices/lab_pin.sym} 1600 6030 1 0 {name=l242 lab=rum100}
C {devices/lab_pin.sym} 2000 5970 3 0 {name=l243 lab=fsum100}
C {devices/lab_pin.sym} 2000 6030 1 0 {name=l244 lab=fum100}
C {devices/lab_pin.sym} 0 6340 3 0 {name=l245 lab=VDD}
C {devices/lab_pin.sym} -60 6390 0 0 {name=l246 lab=rum100}
C {devices/lab_pin.sym} -60 6410 0 0 {name=l247 lab=fum100}
C {devices/lab_pin.sym} 60 6390 0 1 {name=l248 lab=upum100}
C {devices/lab_pin.sym} 60 6410 0 1 {name=l249 lab=dnum100}
C {devices/lab_pin.sym} 0 6460 1 0 {name=l250 lab=0}
C {devices/lab_pin.sym} 400 6370 3 0 {name=l251 lab=upum100}
C {devices/lab_pin.sym} 400 6430 1 0 {name=l252 lab=0}
C {devices/lab_pin.sym} 800 6370 3 0 {name=l253 lab=dnum100}
C {devices/lab_pin.sym} 800 6430 1 0 {name=l254 lab=0}
C {devices/lab_pin.sym} 1200 6370 3 0 {name=l255 lab=rsdm100}
C {devices/lab_pin.sym} 1200 6430 1 0 {name=l256 lab=0}
C {devices/lab_pin.sym} 1600 6370 3 0 {name=l257 lab=fsdm100}
C {devices/lab_pin.sym} 1600 6430 1 0 {name=l258 lab=0}
C {devices/lab_pin.sym} 2000 6370 3 0 {name=l259 lab=rsdm100}
C {devices/lab_pin.sym} 2000 6430 1 0 {name=l260 lab=rdm100}
C {devices/lab_pin.sym} 0 6770 3 0 {name=l261 lab=fsdm100}
C {devices/lab_pin.sym} 0 6830 1 0 {name=l262 lab=fdm100}
C {devices/lab_pin.sym} 400 6740 3 0 {name=l263 lab=VDD}
C {devices/lab_pin.sym} 340 6790 0 0 {name=l264 lab=rdm100}
C {devices/lab_pin.sym} 340 6810 0 0 {name=l265 lab=fdm100}
C {devices/lab_pin.sym} 460 6790 0 1 {name=l266 lab=updm100}
C {devices/lab_pin.sym} 460 6810 0 1 {name=l267 lab=dndm100}
C {devices/lab_pin.sym} 400 6860 1 0 {name=l268 lab=0}
C {devices/lab_pin.sym} 800 6770 3 0 {name=l269 lab=updm100}
C {devices/lab_pin.sym} 800 6830 1 0 {name=l270 lab=0}
C {devices/lab_pin.sym} 1200 6770 3 0 {name=l271 lab=dndm100}
C {devices/lab_pin.sym} 1200 6830 1 0 {name=l272 lab=0}
C {devices/lab_pin.sym} 1600 6770 3 0 {name=l273 lab=rs0m50}
C {devices/lab_pin.sym} 1600 6830 1 0 {name=l274 lab=0}
C {devices/lab_pin.sym} 2000 6770 3 0 {name=l275 lab=fs0m50}
C {devices/lab_pin.sym} 2000 6830 1 0 {name=l276 lab=0}
C {devices/lab_pin.sym} 0 7170 3 0 {name=l277 lab=rs0m50}
C {devices/lab_pin.sym} 0 7230 1 0 {name=l278 lab=r0m50}
C {devices/lab_pin.sym} 400 7170 3 0 {name=l279 lab=fs0m50}
C {devices/lab_pin.sym} 400 7230 1 0 {name=l280 lab=f0m50}
C {devices/lab_pin.sym} 800 7140 3 0 {name=l281 lab=VDD}
C {devices/lab_pin.sym} 740 7190 0 0 {name=l282 lab=r0m50}
C {devices/lab_pin.sym} 740 7210 0 0 {name=l283 lab=f0m50}
C {devices/lab_pin.sym} 860 7190 0 1 {name=l284 lab=up0m50}
C {devices/lab_pin.sym} 860 7210 0 1 {name=l285 lab=dn0m50}
C {devices/lab_pin.sym} 800 7260 1 0 {name=l286 lab=0}
C {devices/lab_pin.sym} 1200 7170 3 0 {name=l287 lab=up0m50}
C {devices/lab_pin.sym} 1200 7230 1 0 {name=l288 lab=0}
C {devices/lab_pin.sym} 1600 7170 3 0 {name=l289 lab=dn0m50}
C {devices/lab_pin.sym} 1600 7230 1 0 {name=l290 lab=0}
C {devices/lab_pin.sym} 2000 7170 3 0 {name=l291 lab=rsum50}
C {devices/lab_pin.sym} 2000 7230 1 0 {name=l292 lab=0}
C {devices/lab_pin.sym} 0 7570 3 0 {name=l293 lab=fsum50}
C {devices/lab_pin.sym} 0 7630 1 0 {name=l294 lab=0}
C {devices/lab_pin.sym} 400 7570 3 0 {name=l295 lab=rsum50}
C {devices/lab_pin.sym} 400 7630 1 0 {name=l296 lab=rum50}
C {devices/lab_pin.sym} 800 7570 3 0 {name=l297 lab=fsum50}
C {devices/lab_pin.sym} 800 7630 1 0 {name=l298 lab=fum50}
C {devices/lab_pin.sym} 1200 7540 3 0 {name=l299 lab=VDD}
C {devices/lab_pin.sym} 1140 7590 0 0 {name=l300 lab=rum50}
C {devices/lab_pin.sym} 1140 7610 0 0 {name=l301 lab=fum50}
C {devices/lab_pin.sym} 1260 7590 0 1 {name=l302 lab=upum50}
C {devices/lab_pin.sym} 1260 7610 0 1 {name=l303 lab=dnum50}
C {devices/lab_pin.sym} 1200 7660 1 0 {name=l304 lab=0}
C {devices/lab_pin.sym} 1600 7570 3 0 {name=l305 lab=upum50}
C {devices/lab_pin.sym} 1600 7630 1 0 {name=l306 lab=0}
C {devices/lab_pin.sym} 2000 7570 3 0 {name=l307 lab=dnum50}
C {devices/lab_pin.sym} 2000 7630 1 0 {name=l308 lab=0}
C {devices/lab_pin.sym} 0 7970 3 0 {name=l309 lab=rsdm50}
C {devices/lab_pin.sym} 0 8030 1 0 {name=l310 lab=0}
C {devices/lab_pin.sym} 400 7970 3 0 {name=l311 lab=fsdm50}
C {devices/lab_pin.sym} 400 8030 1 0 {name=l312 lab=0}
C {devices/lab_pin.sym} 800 7970 3 0 {name=l313 lab=rsdm50}
C {devices/lab_pin.sym} 800 8030 1 0 {name=l314 lab=rdm50}
C {devices/lab_pin.sym} 1200 7970 3 0 {name=l315 lab=fsdm50}
C {devices/lab_pin.sym} 1200 8030 1 0 {name=l316 lab=fdm50}
C {devices/lab_pin.sym} 1600 7940 3 0 {name=l317 lab=VDD}
C {devices/lab_pin.sym} 1540 7990 0 0 {name=l318 lab=rdm50}
C {devices/lab_pin.sym} 1540 8010 0 0 {name=l319 lab=fdm50}
C {devices/lab_pin.sym} 1660 7990 0 1 {name=l320 lab=updm50}
C {devices/lab_pin.sym} 1660 8010 0 1 {name=l321 lab=dndm50}
C {devices/lab_pin.sym} 1600 8060 1 0 {name=l322 lab=0}
C {devices/lab_pin.sym} 2000 7970 3 0 {name=l323 lab=updm50}
C {devices/lab_pin.sym} 2000 8030 1 0 {name=l324 lab=0}
C {devices/lab_pin.sym} 0 8370 3 0 {name=l325 lab=dndm50}
C {devices/lab_pin.sym} 0 8430 1 0 {name=l326 lab=0}
C {devices/lab_pin.sym} 400 8370 3 0 {name=l327 lab=rs0p0}
C {devices/lab_pin.sym} 400 8430 1 0 {name=l328 lab=0}
C {devices/lab_pin.sym} 800 8370 3 0 {name=l329 lab=fs0p0}
C {devices/lab_pin.sym} 800 8430 1 0 {name=l330 lab=0}
C {devices/lab_pin.sym} 1200 8370 3 0 {name=l331 lab=rs0p0}
C {devices/lab_pin.sym} 1200 8430 1 0 {name=l332 lab=r0p0}
C {devices/lab_pin.sym} 1600 8370 3 0 {name=l333 lab=fs0p0}
C {devices/lab_pin.sym} 1600 8430 1 0 {name=l334 lab=f0p0}
C {devices/lab_pin.sym} 2000 8340 3 0 {name=l335 lab=VDD}
C {devices/lab_pin.sym} 1940 8390 0 0 {name=l336 lab=r0p0}
C {devices/lab_pin.sym} 1940 8410 0 0 {name=l337 lab=f0p0}
C {devices/lab_pin.sym} 2060 8390 0 1 {name=l338 lab=up0p0}
C {devices/lab_pin.sym} 2060 8410 0 1 {name=l339 lab=dn0p0}
C {devices/lab_pin.sym} 2000 8460 1 0 {name=l340 lab=0}
C {devices/lab_pin.sym} 0 8770 3 0 {name=l341 lab=up0p0}
C {devices/lab_pin.sym} 0 8830 1 0 {name=l342 lab=0}
C {devices/lab_pin.sym} 400 8770 3 0 {name=l343 lab=dn0p0}
C {devices/lab_pin.sym} 400 8830 1 0 {name=l344 lab=0}
C {devices/lab_pin.sym} 800 8770 3 0 {name=l345 lab=rsup0}
C {devices/lab_pin.sym} 800 8830 1 0 {name=l346 lab=0}
C {devices/lab_pin.sym} 1200 8770 3 0 {name=l347 lab=fsup0}
C {devices/lab_pin.sym} 1200 8830 1 0 {name=l348 lab=0}
C {devices/lab_pin.sym} 1600 8770 3 0 {name=l349 lab=rsup0}
C {devices/lab_pin.sym} 1600 8830 1 0 {name=l350 lab=rup0}
C {devices/lab_pin.sym} 2000 8770 3 0 {name=l351 lab=fsup0}
C {devices/lab_pin.sym} 2000 8830 1 0 {name=l352 lab=fup0}
C {devices/lab_pin.sym} 0 9140 3 0 {name=l353 lab=VDD}
C {devices/lab_pin.sym} -60 9190 0 0 {name=l354 lab=rup0}
C {devices/lab_pin.sym} -60 9210 0 0 {name=l355 lab=fup0}
C {devices/lab_pin.sym} 60 9190 0 1 {name=l356 lab=upup0}
C {devices/lab_pin.sym} 60 9210 0 1 {name=l357 lab=dnup0}
C {devices/lab_pin.sym} 0 9260 1 0 {name=l358 lab=0}
C {devices/lab_pin.sym} 400 9170 3 0 {name=l359 lab=upup0}
C {devices/lab_pin.sym} 400 9230 1 0 {name=l360 lab=0}
C {devices/lab_pin.sym} 800 9170 3 0 {name=l361 lab=dnup0}
C {devices/lab_pin.sym} 800 9230 1 0 {name=l362 lab=0}
C {devices/lab_pin.sym} 1200 9170 3 0 {name=l363 lab=rsdp0}
C {devices/lab_pin.sym} 1200 9230 1 0 {name=l364 lab=0}
C {devices/lab_pin.sym} 1600 9170 3 0 {name=l365 lab=fsdp0}
C {devices/lab_pin.sym} 1600 9230 1 0 {name=l366 lab=0}
C {devices/lab_pin.sym} 2000 9170 3 0 {name=l367 lab=rsdp0}
C {devices/lab_pin.sym} 2000 9230 1 0 {name=l368 lab=rdp0}
C {devices/lab_pin.sym} 0 9570 3 0 {name=l369 lab=fsdp0}
C {devices/lab_pin.sym} 0 9630 1 0 {name=l370 lab=fdp0}
C {devices/lab_pin.sym} 400 9540 3 0 {name=l371 lab=VDD}
C {devices/lab_pin.sym} 340 9590 0 0 {name=l372 lab=rdp0}
C {devices/lab_pin.sym} 340 9610 0 0 {name=l373 lab=fdp0}
C {devices/lab_pin.sym} 460 9590 0 1 {name=l374 lab=updp0}
C {devices/lab_pin.sym} 460 9610 0 1 {name=l375 lab=dndp0}
C {devices/lab_pin.sym} 400 9660 1 0 {name=l376 lab=0}
C {devices/lab_pin.sym} 800 9570 3 0 {name=l377 lab=updp0}
C {devices/lab_pin.sym} 800 9630 1 0 {name=l378 lab=0}
C {devices/lab_pin.sym} 1200 9570 3 0 {name=l379 lab=dndp0}
C {devices/lab_pin.sym} 1200 9630 1 0 {name=l380 lab=0}
C {devices/lab_pin.sym} 1600 9570 3 0 {name=l381 lab=rs0p50}
C {devices/lab_pin.sym} 1600 9630 1 0 {name=l382 lab=0}
C {devices/lab_pin.sym} 2000 9570 3 0 {name=l383 lab=fs0p50}
C {devices/lab_pin.sym} 2000 9630 1 0 {name=l384 lab=0}
C {devices/lab_pin.sym} 0 9970 3 0 {name=l385 lab=rs0p50}
C {devices/lab_pin.sym} 0 10030 1 0 {name=l386 lab=r0p50}
C {devices/lab_pin.sym} 400 9970 3 0 {name=l387 lab=fs0p50}
C {devices/lab_pin.sym} 400 10030 1 0 {name=l388 lab=f0p50}
C {devices/lab_pin.sym} 800 9940 3 0 {name=l389 lab=VDD}
C {devices/lab_pin.sym} 740 9990 0 0 {name=l390 lab=r0p50}
C {devices/lab_pin.sym} 740 10010 0 0 {name=l391 lab=f0p50}
C {devices/lab_pin.sym} 860 9990 0 1 {name=l392 lab=up0p50}
C {devices/lab_pin.sym} 860 10010 0 1 {name=l393 lab=dn0p50}
C {devices/lab_pin.sym} 800 10060 1 0 {name=l394 lab=0}
C {devices/lab_pin.sym} 1200 9970 3 0 {name=l395 lab=up0p50}
C {devices/lab_pin.sym} 1200 10030 1 0 {name=l396 lab=0}
C {devices/lab_pin.sym} 1600 9970 3 0 {name=l397 lab=dn0p50}
C {devices/lab_pin.sym} 1600 10030 1 0 {name=l398 lab=0}
C {devices/lab_pin.sym} 2000 9970 3 0 {name=l399 lab=rsup50}
C {devices/lab_pin.sym} 2000 10030 1 0 {name=l400 lab=0}
C {devices/lab_pin.sym} 0 10370 3 0 {name=l401 lab=fsup50}
C {devices/lab_pin.sym} 0 10430 1 0 {name=l402 lab=0}
C {devices/lab_pin.sym} 400 10370 3 0 {name=l403 lab=rsup50}
C {devices/lab_pin.sym} 400 10430 1 0 {name=l404 lab=rup50}
C {devices/lab_pin.sym} 800 10370 3 0 {name=l405 lab=fsup50}
C {devices/lab_pin.sym} 800 10430 1 0 {name=l406 lab=fup50}
C {devices/lab_pin.sym} 1200 10340 3 0 {name=l407 lab=VDD}
C {devices/lab_pin.sym} 1140 10390 0 0 {name=l408 lab=rup50}
C {devices/lab_pin.sym} 1140 10410 0 0 {name=l409 lab=fup50}
C {devices/lab_pin.sym} 1260 10390 0 1 {name=l410 lab=upup50}
C {devices/lab_pin.sym} 1260 10410 0 1 {name=l411 lab=dnup50}
C {devices/lab_pin.sym} 1200 10460 1 0 {name=l412 lab=0}
C {devices/lab_pin.sym} 1600 10370 3 0 {name=l413 lab=upup50}
C {devices/lab_pin.sym} 1600 10430 1 0 {name=l414 lab=0}
C {devices/lab_pin.sym} 2000 10370 3 0 {name=l415 lab=dnup50}
C {devices/lab_pin.sym} 2000 10430 1 0 {name=l416 lab=0}
C {devices/lab_pin.sym} 0 10770 3 0 {name=l417 lab=rsdp50}
C {devices/lab_pin.sym} 0 10830 1 0 {name=l418 lab=0}
C {devices/lab_pin.sym} 400 10770 3 0 {name=l419 lab=fsdp50}
C {devices/lab_pin.sym} 400 10830 1 0 {name=l420 lab=0}
C {devices/lab_pin.sym} 800 10770 3 0 {name=l421 lab=rsdp50}
C {devices/lab_pin.sym} 800 10830 1 0 {name=l422 lab=rdp50}
C {devices/lab_pin.sym} 1200 10770 3 0 {name=l423 lab=fsdp50}
C {devices/lab_pin.sym} 1200 10830 1 0 {name=l424 lab=fdp50}
C {devices/lab_pin.sym} 1600 10740 3 0 {name=l425 lab=VDD}
C {devices/lab_pin.sym} 1540 10790 0 0 {name=l426 lab=rdp50}
C {devices/lab_pin.sym} 1540 10810 0 0 {name=l427 lab=fdp50}
C {devices/lab_pin.sym} 1660 10790 0 1 {name=l428 lab=updp50}
C {devices/lab_pin.sym} 1660 10810 0 1 {name=l429 lab=dndp50}
C {devices/lab_pin.sym} 1600 10860 1 0 {name=l430 lab=0}
C {devices/lab_pin.sym} 2000 10770 3 0 {name=l431 lab=updp50}
C {devices/lab_pin.sym} 2000 10830 1 0 {name=l432 lab=0}
C {devices/lab_pin.sym} 0 11170 3 0 {name=l433 lab=dndp50}
C {devices/lab_pin.sym} 0 11230 1 0 {name=l434 lab=0}
C {devices/lab_pin.sym} 400 11170 3 0 {name=l435 lab=rs0p100}
C {devices/lab_pin.sym} 400 11230 1 0 {name=l436 lab=0}
C {devices/lab_pin.sym} 800 11170 3 0 {name=l437 lab=fs0p100}
C {devices/lab_pin.sym} 800 11230 1 0 {name=l438 lab=0}
C {devices/lab_pin.sym} 1200 11170 3 0 {name=l439 lab=rs0p100}
C {devices/lab_pin.sym} 1200 11230 1 0 {name=l440 lab=r0p100}
C {devices/lab_pin.sym} 1600 11170 3 0 {name=l441 lab=fs0p100}
C {devices/lab_pin.sym} 1600 11230 1 0 {name=l442 lab=f0p100}
C {devices/lab_pin.sym} 2000 11140 3 0 {name=l443 lab=VDD}
C {devices/lab_pin.sym} 1940 11190 0 0 {name=l444 lab=r0p100}
C {devices/lab_pin.sym} 1940 11210 0 0 {name=l445 lab=f0p100}
C {devices/lab_pin.sym} 2060 11190 0 1 {name=l446 lab=up0p100}
C {devices/lab_pin.sym} 2060 11210 0 1 {name=l447 lab=dn0p100}
C {devices/lab_pin.sym} 2000 11260 1 0 {name=l448 lab=0}
C {devices/lab_pin.sym} 0 11570 3 0 {name=l449 lab=up0p100}
C {devices/lab_pin.sym} 0 11630 1 0 {name=l450 lab=0}
C {devices/lab_pin.sym} 400 11570 3 0 {name=l451 lab=dn0p100}
C {devices/lab_pin.sym} 400 11630 1 0 {name=l452 lab=0}
C {devices/lab_pin.sym} 800 11570 3 0 {name=l453 lab=rsup100}
C {devices/lab_pin.sym} 800 11630 1 0 {name=l454 lab=0}
C {devices/lab_pin.sym} 1200 11570 3 0 {name=l455 lab=fsup100}
C {devices/lab_pin.sym} 1200 11630 1 0 {name=l456 lab=0}
C {devices/lab_pin.sym} 1600 11570 3 0 {name=l457 lab=rsup100}
C {devices/lab_pin.sym} 1600 11630 1 0 {name=l458 lab=rup100}
C {devices/lab_pin.sym} 2000 11570 3 0 {name=l459 lab=fsup100}
C {devices/lab_pin.sym} 2000 11630 1 0 {name=l460 lab=fup100}
C {devices/lab_pin.sym} 0 11940 3 0 {name=l461 lab=VDD}
C {devices/lab_pin.sym} -60 11990 0 0 {name=l462 lab=rup100}
C {devices/lab_pin.sym} -60 12010 0 0 {name=l463 lab=fup100}
C {devices/lab_pin.sym} 60 11990 0 1 {name=l464 lab=upup100}
C {devices/lab_pin.sym} 60 12010 0 1 {name=l465 lab=dnup100}
C {devices/lab_pin.sym} 0 12060 1 0 {name=l466 lab=0}
C {devices/lab_pin.sym} 400 11970 3 0 {name=l467 lab=upup100}
C {devices/lab_pin.sym} 400 12030 1 0 {name=l468 lab=0}
C {devices/lab_pin.sym} 800 11970 3 0 {name=l469 lab=dnup100}
C {devices/lab_pin.sym} 800 12030 1 0 {name=l470 lab=0}
C {devices/lab_pin.sym} 1200 11970 3 0 {name=l471 lab=rsdp100}
C {devices/lab_pin.sym} 1200 12030 1 0 {name=l472 lab=0}
C {devices/lab_pin.sym} 1600 11970 3 0 {name=l473 lab=fsdp100}
C {devices/lab_pin.sym} 1600 12030 1 0 {name=l474 lab=0}
C {devices/lab_pin.sym} 2000 11970 3 0 {name=l475 lab=rsdp100}
C {devices/lab_pin.sym} 2000 12030 1 0 {name=l476 lab=rdp100}
C {devices/lab_pin.sym} 0 12370 3 0 {name=l477 lab=fsdp100}
C {devices/lab_pin.sym} 0 12430 1 0 {name=l478 lab=fdp100}
C {devices/lab_pin.sym} 400 12340 3 0 {name=l479 lab=VDD}
C {devices/lab_pin.sym} 340 12390 0 0 {name=l480 lab=rdp100}
C {devices/lab_pin.sym} 340 12410 0 0 {name=l481 lab=fdp100}
C {devices/lab_pin.sym} 460 12390 0 1 {name=l482 lab=updp100}
C {devices/lab_pin.sym} 460 12410 0 1 {name=l483 lab=dndp100}
C {devices/lab_pin.sym} 400 12460 1 0 {name=l484 lab=0}
C {devices/lab_pin.sym} 800 12370 3 0 {name=l485 lab=updp100}
C {devices/lab_pin.sym} 800 12430 1 0 {name=l486 lab=0}
C {devices/lab_pin.sym} 1200 12370 3 0 {name=l487 lab=dndp100}
C {devices/lab_pin.sym} 1200 12430 1 0 {name=l488 lab=0}
C {devices/lab_pin.sym} 1600 12370 3 0 {name=l489 lab=rs0p150}
C {devices/lab_pin.sym} 1600 12430 1 0 {name=l490 lab=0}
C {devices/lab_pin.sym} 2000 12370 3 0 {name=l491 lab=fs0p150}
C {devices/lab_pin.sym} 2000 12430 1 0 {name=l492 lab=0}
C {devices/lab_pin.sym} 0 12770 3 0 {name=l493 lab=rs0p150}
C {devices/lab_pin.sym} 0 12830 1 0 {name=l494 lab=r0p150}
C {devices/lab_pin.sym} 400 12770 3 0 {name=l495 lab=fs0p150}
C {devices/lab_pin.sym} 400 12830 1 0 {name=l496 lab=f0p150}
C {devices/lab_pin.sym} 800 12740 3 0 {name=l497 lab=VDD}
C {devices/lab_pin.sym} 740 12790 0 0 {name=l498 lab=r0p150}
C {devices/lab_pin.sym} 740 12810 0 0 {name=l499 lab=f0p150}
C {devices/lab_pin.sym} 860 12790 0 1 {name=l500 lab=up0p150}
C {devices/lab_pin.sym} 860 12810 0 1 {name=l501 lab=dn0p150}
C {devices/lab_pin.sym} 800 12860 1 0 {name=l502 lab=0}
C {devices/lab_pin.sym} 1200 12770 3 0 {name=l503 lab=up0p150}
C {devices/lab_pin.sym} 1200 12830 1 0 {name=l504 lab=0}
C {devices/lab_pin.sym} 1600 12770 3 0 {name=l505 lab=dn0p150}
C {devices/lab_pin.sym} 1600 12830 1 0 {name=l506 lab=0}
C {devices/lab_pin.sym} 2000 12770 3 0 {name=l507 lab=rsup150}
C {devices/lab_pin.sym} 2000 12830 1 0 {name=l508 lab=0}
C {devices/lab_pin.sym} 0 13170 3 0 {name=l509 lab=fsup150}
C {devices/lab_pin.sym} 0 13230 1 0 {name=l510 lab=0}
C {devices/lab_pin.sym} 400 13170 3 0 {name=l511 lab=rsup150}
C {devices/lab_pin.sym} 400 13230 1 0 {name=l512 lab=rup150}
C {devices/lab_pin.sym} 800 13170 3 0 {name=l513 lab=fsup150}
C {devices/lab_pin.sym} 800 13230 1 0 {name=l514 lab=fup150}
C {devices/lab_pin.sym} 1200 13140 3 0 {name=l515 lab=VDD}
C {devices/lab_pin.sym} 1140 13190 0 0 {name=l516 lab=rup150}
C {devices/lab_pin.sym} 1140 13210 0 0 {name=l517 lab=fup150}
C {devices/lab_pin.sym} 1260 13190 0 1 {name=l518 lab=upup150}
C {devices/lab_pin.sym} 1260 13210 0 1 {name=l519 lab=dnup150}
C {devices/lab_pin.sym} 1200 13260 1 0 {name=l520 lab=0}
C {devices/lab_pin.sym} 1600 13170 3 0 {name=l521 lab=upup150}
C {devices/lab_pin.sym} 1600 13230 1 0 {name=l522 lab=0}
C {devices/lab_pin.sym} 2000 13170 3 0 {name=l523 lab=dnup150}
C {devices/lab_pin.sym} 2000 13230 1 0 {name=l524 lab=0}
C {devices/lab_pin.sym} 0 13570 3 0 {name=l525 lab=rsdp150}
C {devices/lab_pin.sym} 0 13630 1 0 {name=l526 lab=0}
C {devices/lab_pin.sym} 400 13570 3 0 {name=l527 lab=fsdp150}
C {devices/lab_pin.sym} 400 13630 1 0 {name=l528 lab=0}
C {devices/lab_pin.sym} 800 13570 3 0 {name=l529 lab=rsdp150}
C {devices/lab_pin.sym} 800 13630 1 0 {name=l530 lab=rdp150}
C {devices/lab_pin.sym} 1200 13570 3 0 {name=l531 lab=fsdp150}
C {devices/lab_pin.sym} 1200 13630 1 0 {name=l532 lab=fdp150}
C {devices/lab_pin.sym} 1600 13540 3 0 {name=l533 lab=VDD}
C {devices/lab_pin.sym} 1540 13590 0 0 {name=l534 lab=rdp150}
C {devices/lab_pin.sym} 1540 13610 0 0 {name=l535 lab=fdp150}
C {devices/lab_pin.sym} 1660 13590 0 1 {name=l536 lab=updp150}
C {devices/lab_pin.sym} 1660 13610 0 1 {name=l537 lab=dndp150}
C {devices/lab_pin.sym} 1600 13660 1 0 {name=l538 lab=0}
C {devices/lab_pin.sym} 2000 13570 3 0 {name=l539 lab=updp150}
C {devices/lab_pin.sym} 2000 13630 1 0 {name=l540 lab=0}
C {devices/lab_pin.sym} 0 13970 3 0 {name=l541 lab=dndp150}
C {devices/lab_pin.sym} 0 14030 1 0 {name=l542 lab=0}
C {devices/lab_pin.sym} 400 13970 3 0 {name=l543 lab=rs0p200}
C {devices/lab_pin.sym} 400 14030 1 0 {name=l544 lab=0}
C {devices/lab_pin.sym} 800 13970 3 0 {name=l545 lab=fs0p200}
C {devices/lab_pin.sym} 800 14030 1 0 {name=l546 lab=0}
C {devices/lab_pin.sym} 1200 13970 3 0 {name=l547 lab=rs0p200}
C {devices/lab_pin.sym} 1200 14030 1 0 {name=l548 lab=r0p200}
C {devices/lab_pin.sym} 1600 13970 3 0 {name=l549 lab=fs0p200}
C {devices/lab_pin.sym} 1600 14030 1 0 {name=l550 lab=f0p200}
C {devices/lab_pin.sym} 2000 13940 3 0 {name=l551 lab=VDD}
C {devices/lab_pin.sym} 1940 13990 0 0 {name=l552 lab=r0p200}
C {devices/lab_pin.sym} 1940 14010 0 0 {name=l553 lab=f0p200}
C {devices/lab_pin.sym} 2060 13990 0 1 {name=l554 lab=up0p200}
C {devices/lab_pin.sym} 2060 14010 0 1 {name=l555 lab=dn0p200}
C {devices/lab_pin.sym} 2000 14060 1 0 {name=l556 lab=0}
C {devices/lab_pin.sym} 0 14370 3 0 {name=l557 lab=up0p200}
C {devices/lab_pin.sym} 0 14430 1 0 {name=l558 lab=0}
C {devices/lab_pin.sym} 400 14370 3 0 {name=l559 lab=dn0p200}
C {devices/lab_pin.sym} 400 14430 1 0 {name=l560 lab=0}
C {devices/lab_pin.sym} 800 14370 3 0 {name=l561 lab=rsup200}
C {devices/lab_pin.sym} 800 14430 1 0 {name=l562 lab=0}
C {devices/lab_pin.sym} 1200 14370 3 0 {name=l563 lab=fsup200}
C {devices/lab_pin.sym} 1200 14430 1 0 {name=l564 lab=0}
C {devices/lab_pin.sym} 1600 14370 3 0 {name=l565 lab=rsup200}
C {devices/lab_pin.sym} 1600 14430 1 0 {name=l566 lab=rup200}
C {devices/lab_pin.sym} 2000 14370 3 0 {name=l567 lab=fsup200}
C {devices/lab_pin.sym} 2000 14430 1 0 {name=l568 lab=fup200}
C {devices/lab_pin.sym} 0 14740 3 0 {name=l569 lab=VDD}
C {devices/lab_pin.sym} -60 14790 0 0 {name=l570 lab=rup200}
C {devices/lab_pin.sym} -60 14810 0 0 {name=l571 lab=fup200}
C {devices/lab_pin.sym} 60 14790 0 1 {name=l572 lab=upup200}
C {devices/lab_pin.sym} 60 14810 0 1 {name=l573 lab=dnup200}
C {devices/lab_pin.sym} 0 14860 1 0 {name=l574 lab=0}
C {devices/lab_pin.sym} 400 14770 3 0 {name=l575 lab=upup200}
C {devices/lab_pin.sym} 400 14830 1 0 {name=l576 lab=0}
C {devices/lab_pin.sym} 800 14770 3 0 {name=l577 lab=dnup200}
C {devices/lab_pin.sym} 800 14830 1 0 {name=l578 lab=0}
C {devices/lab_pin.sym} 1200 14770 3 0 {name=l579 lab=rsdp200}
C {devices/lab_pin.sym} 1200 14830 1 0 {name=l580 lab=0}
C {devices/lab_pin.sym} 1600 14770 3 0 {name=l581 lab=fsdp200}
C {devices/lab_pin.sym} 1600 14830 1 0 {name=l582 lab=0}
C {devices/lab_pin.sym} 2000 14770 3 0 {name=l583 lab=rsdp200}
C {devices/lab_pin.sym} 2000 14830 1 0 {name=l584 lab=rdp200}
C {devices/lab_pin.sym} 0 15170 3 0 {name=l585 lab=fsdp200}
C {devices/lab_pin.sym} 0 15230 1 0 {name=l586 lab=fdp200}
C {devices/lab_pin.sym} 400 15140 3 0 {name=l587 lab=VDD}
C {devices/lab_pin.sym} 340 15190 0 0 {name=l588 lab=rdp200}
C {devices/lab_pin.sym} 340 15210 0 0 {name=l589 lab=fdp200}
C {devices/lab_pin.sym} 460 15190 0 1 {name=l590 lab=updp200}
C {devices/lab_pin.sym} 460 15210 0 1 {name=l591 lab=dndp200}
C {devices/lab_pin.sym} 400 15260 1 0 {name=l592 lab=0}
C {devices/lab_pin.sym} 800 15170 3 0 {name=l593 lab=updp200}
C {devices/lab_pin.sym} 800 15230 1 0 {name=l594 lab=0}
C {devices/lab_pin.sym} 1200 15170 3 0 {name=l595 lab=dndp200}
C {devices/lab_pin.sym} 1200 15230 1 0 {name=l596 lab=0}
C {devices/lab_pin.sym} 1600 15170 3 0 {name=l597 lab=rs0p300}
C {devices/lab_pin.sym} 1600 15230 1 0 {name=l598 lab=0}
C {devices/lab_pin.sym} 2000 15170 3 0 {name=l599 lab=fs0p300}
C {devices/lab_pin.sym} 2000 15230 1 0 {name=l600 lab=0}
C {devices/lab_pin.sym} 0 15570 3 0 {name=l601 lab=rs0p300}
C {devices/lab_pin.sym} 0 15630 1 0 {name=l602 lab=r0p300}
C {devices/lab_pin.sym} 400 15570 3 0 {name=l603 lab=fs0p300}
C {devices/lab_pin.sym} 400 15630 1 0 {name=l604 lab=f0p300}
C {devices/lab_pin.sym} 800 15540 3 0 {name=l605 lab=VDD}
C {devices/lab_pin.sym} 740 15590 0 0 {name=l606 lab=r0p300}
C {devices/lab_pin.sym} 740 15610 0 0 {name=l607 lab=f0p300}
C {devices/lab_pin.sym} 860 15590 0 1 {name=l608 lab=up0p300}
C {devices/lab_pin.sym} 860 15610 0 1 {name=l609 lab=dn0p300}
C {devices/lab_pin.sym} 800 15660 1 0 {name=l610 lab=0}
C {devices/lab_pin.sym} 1200 15570 3 0 {name=l611 lab=up0p300}
C {devices/lab_pin.sym} 1200 15630 1 0 {name=l612 lab=0}
C {devices/lab_pin.sym} 1600 15570 3 0 {name=l613 lab=dn0p300}
C {devices/lab_pin.sym} 1600 15630 1 0 {name=l614 lab=0}
C {devices/lab_pin.sym} 2000 15570 3 0 {name=l615 lab=rsup300}
C {devices/lab_pin.sym} 2000 15630 1 0 {name=l616 lab=0}
C {devices/lab_pin.sym} 0 15970 3 0 {name=l617 lab=fsup300}
C {devices/lab_pin.sym} 0 16030 1 0 {name=l618 lab=0}
C {devices/lab_pin.sym} 400 15970 3 0 {name=l619 lab=rsup300}
C {devices/lab_pin.sym} 400 16030 1 0 {name=l620 lab=rup300}
C {devices/lab_pin.sym} 800 15970 3 0 {name=l621 lab=fsup300}
C {devices/lab_pin.sym} 800 16030 1 0 {name=l622 lab=fup300}
C {devices/lab_pin.sym} 1200 15940 3 0 {name=l623 lab=VDD}
C {devices/lab_pin.sym} 1140 15990 0 0 {name=l624 lab=rup300}
C {devices/lab_pin.sym} 1140 16010 0 0 {name=l625 lab=fup300}
C {devices/lab_pin.sym} 1260 15990 0 1 {name=l626 lab=upup300}
C {devices/lab_pin.sym} 1260 16010 0 1 {name=l627 lab=dnup300}
C {devices/lab_pin.sym} 1200 16060 1 0 {name=l628 lab=0}
C {devices/lab_pin.sym} 1600 15970 3 0 {name=l629 lab=upup300}
C {devices/lab_pin.sym} 1600 16030 1 0 {name=l630 lab=0}
C {devices/lab_pin.sym} 2000 15970 3 0 {name=l631 lab=dnup300}
C {devices/lab_pin.sym} 2000 16030 1 0 {name=l632 lab=0}
C {devices/lab_pin.sym} 0 16370 3 0 {name=l633 lab=rsdp300}
C {devices/lab_pin.sym} 0 16430 1 0 {name=l634 lab=0}
C {devices/lab_pin.sym} 400 16370 3 0 {name=l635 lab=fsdp300}
C {devices/lab_pin.sym} 400 16430 1 0 {name=l636 lab=0}
C {devices/lab_pin.sym} 800 16370 3 0 {name=l637 lab=rsdp300}
C {devices/lab_pin.sym} 800 16430 1 0 {name=l638 lab=rdp300}
C {devices/lab_pin.sym} 1200 16370 3 0 {name=l639 lab=fsdp300}
C {devices/lab_pin.sym} 1200 16430 1 0 {name=l640 lab=fdp300}
C {devices/lab_pin.sym} 1600 16340 3 0 {name=l641 lab=VDD}
C {devices/lab_pin.sym} 1540 16390 0 0 {name=l642 lab=rdp300}
C {devices/lab_pin.sym} 1540 16410 0 0 {name=l643 lab=fdp300}
C {devices/lab_pin.sym} 1660 16390 0 1 {name=l644 lab=updp300}
C {devices/lab_pin.sym} 1660 16410 0 1 {name=l645 lab=dndp300}
C {devices/lab_pin.sym} 1600 16460 1 0 {name=l646 lab=0}
C {devices/lab_pin.sym} 2000 16370 3 0 {name=l647 lab=updp300}
C {devices/lab_pin.sym} 2000 16430 1 0 {name=l648 lab=0}
C {devices/lab_pin.sym} 0 16770 3 0 {name=l649 lab=dndp300}
C {devices/lab_pin.sym} 0 16830 1 0 {name=l650 lab=0}
C {devices/lab_pin.sym} 400 16770 3 0 {name=l651 lab=rs0p400}
C {devices/lab_pin.sym} 400 16830 1 0 {name=l652 lab=0}
C {devices/lab_pin.sym} 800 16770 3 0 {name=l653 lab=fs0p400}
C {devices/lab_pin.sym} 800 16830 1 0 {name=l654 lab=0}
C {devices/lab_pin.sym} 1200 16770 3 0 {name=l655 lab=rs0p400}
C {devices/lab_pin.sym} 1200 16830 1 0 {name=l656 lab=r0p400}
C {devices/lab_pin.sym} 1600 16770 3 0 {name=l657 lab=fs0p400}
C {devices/lab_pin.sym} 1600 16830 1 0 {name=l658 lab=f0p400}
C {devices/lab_pin.sym} 2000 16740 3 0 {name=l659 lab=VDD}
C {devices/lab_pin.sym} 1940 16790 0 0 {name=l660 lab=r0p400}
C {devices/lab_pin.sym} 1940 16810 0 0 {name=l661 lab=f0p400}
C {devices/lab_pin.sym} 2060 16790 0 1 {name=l662 lab=up0p400}
C {devices/lab_pin.sym} 2060 16810 0 1 {name=l663 lab=dn0p400}
C {devices/lab_pin.sym} 2000 16860 1 0 {name=l664 lab=0}
C {devices/lab_pin.sym} 0 17170 3 0 {name=l665 lab=up0p400}
C {devices/lab_pin.sym} 0 17230 1 0 {name=l666 lab=0}
C {devices/lab_pin.sym} 400 17170 3 0 {name=l667 lab=dn0p400}
C {devices/lab_pin.sym} 400 17230 1 0 {name=l668 lab=0}
C {devices/lab_pin.sym} 800 17170 3 0 {name=l669 lab=rsup400}
C {devices/lab_pin.sym} 800 17230 1 0 {name=l670 lab=0}
C {devices/lab_pin.sym} 1200 17170 3 0 {name=l671 lab=fsup400}
C {devices/lab_pin.sym} 1200 17230 1 0 {name=l672 lab=0}
C {devices/lab_pin.sym} 1600 17170 3 0 {name=l673 lab=rsup400}
C {devices/lab_pin.sym} 1600 17230 1 0 {name=l674 lab=rup400}
C {devices/lab_pin.sym} 2000 17170 3 0 {name=l675 lab=fsup400}
C {devices/lab_pin.sym} 2000 17230 1 0 {name=l676 lab=fup400}
C {devices/lab_pin.sym} 0 17540 3 0 {name=l677 lab=VDD}
C {devices/lab_pin.sym} -60 17590 0 0 {name=l678 lab=rup400}
C {devices/lab_pin.sym} -60 17610 0 0 {name=l679 lab=fup400}
C {devices/lab_pin.sym} 60 17590 0 1 {name=l680 lab=upup400}
C {devices/lab_pin.sym} 60 17610 0 1 {name=l681 lab=dnup400}
C {devices/lab_pin.sym} 0 17660 1 0 {name=l682 lab=0}
C {devices/lab_pin.sym} 400 17570 3 0 {name=l683 lab=upup400}
C {devices/lab_pin.sym} 400 17630 1 0 {name=l684 lab=0}
C {devices/lab_pin.sym} 800 17570 3 0 {name=l685 lab=dnup400}
C {devices/lab_pin.sym} 800 17630 1 0 {name=l686 lab=0}
C {devices/lab_pin.sym} 1200 17570 3 0 {name=l687 lab=rsdp400}
C {devices/lab_pin.sym} 1200 17630 1 0 {name=l688 lab=0}
C {devices/lab_pin.sym} 1600 17570 3 0 {name=l689 lab=fsdp400}
C {devices/lab_pin.sym} 1600 17630 1 0 {name=l690 lab=0}
C {devices/lab_pin.sym} 2000 17570 3 0 {name=l691 lab=rsdp400}
C {devices/lab_pin.sym} 2000 17630 1 0 {name=l692 lab=rdp400}
C {devices/lab_pin.sym} 0 17970 3 0 {name=l693 lab=fsdp400}
C {devices/lab_pin.sym} 0 18030 1 0 {name=l694 lab=fdp400}
C {devices/lab_pin.sym} 400 17940 3 0 {name=l695 lab=VDD}
C {devices/lab_pin.sym} 340 17990 0 0 {name=l696 lab=rdp400}
C {devices/lab_pin.sym} 340 18010 0 0 {name=l697 lab=fdp400}
C {devices/lab_pin.sym} 460 17990 0 1 {name=l698 lab=updp400}
C {devices/lab_pin.sym} 460 18010 0 1 {name=l699 lab=dndp400}
C {devices/lab_pin.sym} 400 18060 1 0 {name=l700 lab=0}
C {devices/lab_pin.sym} 800 17970 3 0 {name=l701 lab=updp400}
C {devices/lab_pin.sym} 800 18030 1 0 {name=l702 lab=0}
C {devices/lab_pin.sym} 1200 17970 3 0 {name=l703 lab=dndp400}
C {devices/lab_pin.sym} 1200 18030 1 0 {name=l704 lab=0}
