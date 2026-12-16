# soc_cf_mcu: key numbers

Example C, cf_rv32_mcu (`user_project_wrapper` of Caravel). Signed off on 2026-12-07 and proved again on 2026-12-16
(V2, commit 8968a5d), both on Undine main ae4d681. The layout is the import of wrapper run 20261205-161422-0007 (core
run 20261205-143416-0003, RAM run 20261205-092116-000d). What ran when, and what was reused: `derive-proof.json`.

| What | Result | Source |
|---|---|---|
| Undine suite (2026-12-16, every job fresh): KLayout sky130A_mr / density / pin labels / zero area, Magic DRC | 0 / 0 / 0 / 0, 0 | `signoff.md` |
| Undine suite: Magic antenna | not clean (`passed: false`): 1 accepted finding (wire227/A, met3, ratio 2157.59 > 400), process order `not_connected`; OpenROAD antenna 0 | `signoff.md` |
| Undine suite: Magic + Netgen LVS against the run netlist (#53) | Circuits match uniquely, 708079 devices, 367801 nets | `lvs.out.tail`, `signoff.md` |
| Edge XOR against Caravel's empty wrapper | pass | `signoff.md` |
| cf-precheck 1.4.0 (local, PDK 3e0e31dc, `--magic-drc`, 2026-12-16) | 16 / 16 PASS on the first run | `precheck.md` |
| cf-precheck LVS (PDK 6d4d1178) | PASS, Circuits match uniquely; antenna diodes compared: 345 core, 272 RAM, 116 wrapper | `precheck.md` |
| Wrapper STA, 9 corners | worst setup +7.233 ns (max_ss), worst hold +0.021 ns (max_ff), 0 slew / cap violators | `sta.md` |
| Hold into the RAM, worst | +0.221 ns (max_ff) | `sta.md` |
| Macro STA, 5 corners | PASS, worst setup 7.233, worst hold 0.044 | `sta.md` |
| RTL simulations | tb_cf_mcu_wb 37 + 8 accesses, tb_cf_mcu_iomux 162 vectors, tb_cf_mcu_soc 221838 cycles, tb_cf_mcu_periph 85595 cycles: PASS | `sim/rtl.log` |
| Gate-level simulations (2026-12-16) | tb_cf_mcu_soc 221838 cycles, tb_cf_mcu_periph 85595 cycles: PASS | `sim/gl.log` |
| Caravel boot test on the #53 tree (2026-12-07; not rerun, nothing it reads changed) | PASS: image verified at 64.3 ms, mailbox at 64.7 ms, transcript `hello` / `mb=1234abcd` / `ok`, 1829909 user clocks | `sim/caravel_boot.log` |
| Repository tree (#53 export) against the phase-2 tree | wrapper GDS XOR 0 on 43 layers; RTL, netlists and views identical; 15 files differ in comments, paths or layout of the tree | `tree.md` |
| 2026-12-16 export against the 2026-12-07 export | 149 / 150 files byte-identical; the GDS identical apart from its time stamps | `tree.md` |
