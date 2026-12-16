# soc_cf_mcu: history

How example C (cf_rv32_mcu, library `soc_cf_mcu`) got to the design the library README describes. Job ids
(`YYYYMMDD-HHMMSS-xxxx`) name Undine job folders under `runs/` of the machine the design was made on; a clone does
not have them. Paths such as `scripts/cf_*.py` and `fw/` are where the files were at the time (section "Template
migration" says where they went).

## Timeline

- **Phase 1** (2026-12-05, 01:16 to about 04:00): RTL, intents, firmware, the system tests, the first hardening of
  the core and of the RAM (then the package cell `dig_ram_sp` itself). Commit 2ae8cf7.
- **Phase 2** (2026-12-05, from 08:36): the RAM under its own name (`cf_mcu_ram`), the antenna input stage, the
  wrapper with row islands, the Undine sign-off suite, the local cf-precheck, the gate-level and Caravel
  simulations. Final wrapper at 16:14, suite at 16:45, LVS done about 18:06, then the Caravel boot test (77 min).
  Commit 11fc5c2. In total 39 LibreLane runs (23 core, 5 RAM, 11 wrapper; 9.7 h of run time), 29 RTL sims, 29
  DRC / antenna jobs (3.7 h) and 4 LVS jobs (5.0 h).
- **Template migration** (2026-12-07): the project became a template (plan 05-templates). The library moved to the
  kit (`kit/caravel`, `kit/fw`), sky130_dig_ip 0.3.0, and Undine main with #47-#53. The layout did not change.

The status line of the phase-2 README:

| Status | wrapper hardened (job **20261205-161422-0007**, core 20261205-143416-0003, RAM 20261205-092116-000d): DRC / LVS / antenna / XOR clean, setup and hold met and 0 max-slew / max-cap at 9 corners; Undine sign-off suite all DRC 0, Magic antenna 1 (a checker false positive, analysed), Magic + Netgen LVS Circuits match uniquely; ChipFoundry precheck (cf-precheck 1.4.0, local) **16 / 16 PASS**; gate-level simulation PASS (both system tests); Caravel boot test **PASS** (loader from SPI flash, CPU transcript and done marker; user project at gate level) |
| Scripts | `scripts/cf_sta_macros.sh`, `cf_wrapper_sta.sh`, `cf_wrapper_rows.py`, `cf_gl_sim.sh`, `cf_export_caravel.py`, `cf_precheck_local.sh`, `cf_build_loader.sh`, `cf_caravel_sim.sh` (+ `caravel_tb/`), `cf_pnl2spice.py`, `cf_edge_xor.py`, `cf_pdk_stdcell_xor.py`, `gen_cf_core_pins.py`; `undine_patches/cf_erase_vias.patch` (proposed Undine fix, not applied) |

## Hardening, phase 1 (superseded)

All runs on kafka with LibreLane 3.0.17 through Undine (`run_librelane`); 9-corner signoff STA. The phase-1 flows
give the first two columns; trial 2 is the run the phase-1 review looked at.

| | dig_ram_sp (phase 1) | cf_mcu_core trial 3 (end of phase 1) | cf_mcu_core trial 2 |
|---|---|---|---|
| Job | 20261205-022713-0007 (same result as 20261205-011632-0007) | 20261205-035103-0003 | 20261205-015254-0003 |
| Die (um) | 878.19 x 888.91 (0.781 mm^2) | 878.19 x 760 (0.667 mm^2) | 700 x 700 (0.49 mm^2) |
| Instances / utilization | 120,316 / 74 % | 136,140 / 45 % (4526 hold buffers) | 89,140 / 59 % |
| Clock | 20 ns | 40 ns | 40 ns |
| Setup WS | +4.87 ns (max_ss) | +10.32 ns (max_ss); tt +15.5 | +6.44 ns (max_ss) |
| Hold WS | +0.127 ns (min_ff) | +0.028 ns (max_ff) | +0.073 ns (max_ff) |
| Boundary constraints | package SDC | Caravel template delays, min and max | base.sdc, 8 ns on every IO |
| Routing / Magic / KLayout DRC | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |
| LVS (netgen) | 0 errors | 0 errors | 0 errors |
| Antenna violations | 0 (263 antenna cells) | 0 (327 antenna cells) | 0 (303 antenna cells) |
| Max slew / cap / fanout | 0 / 0 / 0 | 65 (max_ss; 38 nom_ss, 21 min_ss, 5 max_tt; worst 1.24 ns vs 0.75) / 0 / 0 | 75 (ss) / 0 / 0 |
| Power (tt) | 42 mW | 8.1 mW | 7.2 mW |
| Runtime | 24 min | 17 min | 13 min |

**Both macros together, per corner** (`scripts/cf_sta_macros.sh`: the core's netlist and SPEF of the corner, the
RAM's .lib of the same corner, the Caravel template's boundary delays, wrapper wires ideal). Slack in ns:

| Corner | Setup | Hold | Hold into the RAM | Hold from the RAM | Hold from `la_data_in` | Hold from `wbs_*` |
|---|---|---|---|---|---|---|
| nom_ff | 15.99 | 0.043 | 0.686 | 0.945 | 18.2 | 18.8 |
| nom_tt | 15.50 | 0.231 | 1.247 | 1.501 | 17.4 | 18.0 |
| nom_ss | 10.77 | 0.769 | 2.618 | 3.075 | 15.6 | 16.1 |
| min_ff | 15.97 | 0.054 | 0.674 | 0.910 | 18.2 | 18.8 |
| max_ss | 10.32 | 0.733 | 2.633 | 3.176 | 15.5 | 16.0 |

No Wishbone input reaches a RAM pin. The same script on trial 2 gives hold slacks of -1.47 / -2.18 / -3.97 ns
(ff / tt / max_ss) from `la_data_in`, -0.67 / -1.25 / -2.75 ns from `wbs_*`, and finds the `wbs_dat_i -> wdata`
feed-through (0.12 ns into the RAM at max_ss): review finding 1, now closed.

How trial 3 got there (each a full run):
- **3a** (job 20261205-023105-0001): the template delays, but `set clocks [create_clock ...]` returns nothing in
  OpenROAD's Tcl, so every `-clock $clocks` constraint was dropped (320 unconstrained endpoints) and the run looked
  clean. Now `create_clock` then `get_clocks`.
- **3b / 3c** (20261205-025359-0006 and 20261205-030125-0000 at 600 um high, 20261205-030813-000e at 760 um): global
  routing failed on congestion. The post-CTS hold repair inserted about 6200 buffers (trial 2: 4477 for the
  register-to-register and reset-removal hold at ss that this design always needs; the final run: 4526): the extra
  ~1700 were chains of up to 4 ns at ss on the 112 Caravel inputs, piled up next to the S-edge pins. (3c also took
  the `ram_rdata` hold out of the SDC, see the timing constraints; it was not the cause: 4 endpoints.)
- **3d** (20261205-031237-000d): `dlygate4sd3_1` allowed as hold buffer; it routed, but repair_design used it as a
  fanout buffer on the reset tree (setup -4.57 ns at ss, 626 slews). Reverted.
- **3e** (20261205-033128-0004): the RTL samples every Caravel input on the falling edge (see cf_mcu_core): clean,
  except 188 slew "violations" of 1.5 ps on the input buffers because the input transition was clamped to exactly
  0.75 ns. **3f** (20261205-035103-0003) clamps to 0.7 ns: the table above.

Notes:
- **Pins.** Every `ram_*` pin of the core's LEF is at the x of its `dig_ram_sp` (now `cf_mcu_ram`) pin (largest difference 0.0 um over
  78 pins; both edges have 1909 met2 tracks and 79 slots at 11.04 um). Core sides: N `ram_*`, S Wishbone / LA /
  irq / clock / reset in the wrapper's pin order, E `io_*` by pad index.
- **The 65 slews** are ss-only (5 at max_tt), on mux select nets inside the core, all under the 1.5 ns liberty limit,
  and the STA includes them. The dig_ram_sp settings remove the rest; a hard zero would need a larger die or a 100 um
  maximum wire length.
- **RAM interface hold.** `dig_ram_sp`'s inputs need up to 1.17 / 1.78 / 3.27 ns of hold (ff / tt / ss, wdata, from
  its run's .lib) and the wrapper times each macro with its nom_tt view only, so the core SDC asks every `ram_*`
  output to arrive at least 1.5 ns after the clock edge. With the window registered in `cf_mcu_wb` all of them are
  flop-launched; the margin into the RAM is +0.67 ns (ff) .. +2.63 ns (ss) before wrapper-wire skew (the table).
- **dig_ram_sp** was run again only to prove the flow with relative paths (`dir::../../flows/...`): every metric is
  identical to its phase-1 run.

## Hardening, phase 2: how the core got there

**How the core got there** (`flows/cf_mcu_core.yaml` header):
- trial 4 (the 65 ss slews of phase 1): 4a (20261205-083603-000e, re-run as 20261205-085714-0003) also excludes
  `nor2_1` / `nor2_2` / `nand2_1` as the RAM flow does: 36 slews, worst 1.00 ns; 4b (50 % repair margins) stalled in
  repair_design (45 min, 63 GB, cancelled), 4c (65 % density, 100 um wires) failed global routing;
- trial 5 (the wrapper's antenna violations, below): `cf_mcu_pin_in` on every Caravel input. Job
  20261205-100953-0005 was clean but for one reg-to-reg hold path at max_ff (-0.005 ns); a 0.1 ns post-GRT hold
  margin alone (20261205-104246-0009) changed nothing, because max_ff was not a resizer corner; with
  `RSZ_CORNERS` + max_ff_n40C_1v95 (20261205-110654-000d) it closes (+0.011 ns);
- trial 6 (phase-2 review: Undine's Magic antenna finding on net2165): heuristic diode insertion at 250 um (see the
  core section), job 20261205-135656-000e, re-run as the final **20261205-143416-0003** with identical metrics:
  Magic antenna 0, setup +7.23 ns, hold +0.021 ns.

**The core's ss slews (48 pins, about 15 nets) are left, with reasons.** They are only at the ss corners (0 at tt
and ff), on nets driven by weak inverting gates (o21ai / a31oi / xnor2 / nand4 and their wire buffers) after
detailed routing, worst 1.066 ns (`_11013_/Y` -> `wire2683` / `fanout2680`) against the 0.75 ns the core flow
imposes on itself. That is 30 % below the 1.5 ns `max_transition` of the liberty and of the template's sign-off SDC,
so inside the characterized tables. The STA times every one of them (setup +7.23 ns at max_ss), and the wrapper's
STA with the template SDC, which times every cell of the core with the corner's liberty, reports 0 slew violators
at every corner. Excluding more weak cells or larger repair margins made the die unroutable or the resizer unbounded
(trials 4b / 4c, phase-1 3b / 3c). The die cannot grow: its width fixes the RAM's position and the N-edge pins
generated against it. **Why the count moves between runs** (36 / 45 / 53 / 48): it is the number of pins over
0.75 ns after detailed routing on a few marginal nets, and each fan-out pin counts. Trial 4a had 36; trial 5's
`cf_mcu_pin_in` (274 more cells, utilization 44.9 -> 46.1 %) gave 45 (20261205-100953-0005); making max_ff a resizer
corner (110654) gave 53, since hold buffers lengthen some ss nets; trial 6's 5 diodes moved routes again: 48.

## The wrapper runs

**Wrapper runs.**
1. 20261205-094806-000e: clean except **16 antenna violations** on core input pins (io_in[24] 2.12x on met4, io_in
   9 / 12 / 21 / 25-29 / 36 / 37, wbs_cyc_i, wbs_dat_i[1,4,5], wbs_adr_i[5]): the pad wires are up to ~3 mm long,
   and the jumper-only repair of the wrapper flow (no rows, no diodes) cannot fix a gate that small. Fixed in the
   core (`cf_mcu_pin_in`).
2. 20261205-112952-0000 (core 110654-000d): antenna 0, DRC / LVS / XOR clean, setup / hold met; precheck 16 / 16
   PASS. Left: max slew on pad wires (io_out[23] 3.51 ns at tt behind a buf_12, 2.9 mm of it on met2).
3. 20261205-122032-0008 (phase-2 delivery): `GRT_LAYER_ADJUSTMENTS` moves the long wires off met1 / met2; worst pad
   wire still 3.26 ns at tt (io_out[21]), 4.28 ns at max_ss.
4. 20261205-134351-0005: rows everywhere plus repair; post-GRT repair stopped (RSZ-0074), so it is off now.
5. 20261205-134845-0004: rows everywhere, post-GPL repair only: 0 slews, antenna 0, but 868k instances; cancelled in
   Magic DRC after 28 min (container stopped). Its DEF is the input of `scripts/cf_wrapper_rows.py`.
6. Pilots of the row islands: 20261205-143438-000a (PSM-0069 floating islands, DPL-0004 slivers: fixed in the
   script), 20261205-144151-000d (old core): clean, Magic DRC in 17 min.
7. 20261205-151258-0008 (core 143416-0003): DRC / LVS / XOR / OpenROAD antenna / power grid clean, 0 max slew /
   cap / fanout, but two problems found after it. (a) Undine's Magic antenna check (job 20261205-154244-0000)
   flagged 44 repeater inputs (ratios 400-2266). On each one the router's antenna repair had broken the long metal
   off the gate with a short jumper to a higher layer (net252: 6 um of met3 at `wire253/A`, a 20 um hop on met5,
   then 960 um of met3 and 343 um of met2 to the core's `io_oeb[37]`; net47: 6 um of met1, a 20 um met3 hop, then
   930 um of met1). OpenROAD's partial-area check, which follows the process order, gives 14.9 on met3 for net252
   and 0 violations overall; Magic counts the metal behind the hop. (b) cf-precheck's OEB (CVC) check failed:
   "user input connection to user output gpio - undriven" on GPIO 6, 8, 10, 11, 13, 14, 17-20. Those pads' io_in
   went to core pins that the core leaves unused, the long nets got repeaters, and a repeater gate on the io_in of
   an output pad floats.
8. **20261205-161422-0007** (final): the wrapper RTL connects only the io_in bits the core uses (see
   user_project_wrapper), and antenna repair uses diodes only (`GRT_ANTENNA_REPAIR_DIODE_ONLY`,
   `DRT_ANTENNA_REPAIR_DIODE_ONLY`, `DRT_ANTENNA_REPAIR_JUMPER_ONLY false`: its default is true, and both at once
   stop drt.tcl with GRT-0294, run 20261205-160610-000f). 348 repeaters (37 fewer: the unused io_in nets), 116
   antenna diodes, DRC / LVS / XOR / antenna / power grid clean, 0 max slew / cap / fanout at 9 corners, setup
   +7.23 ns, hold +0.021 ns. The legalization after the post-GPL repair reports total / average / max
   displacement 41,656 / 4.7 / 1,391.6 um: most repeaters land in the islands, a few that repair_design put where
   there are no rows are moved to the nearest island (the max). Every timing and slew number is measured after
   that, on the routed design (0 violators); detailed placement afterwards moves nothing (0.0 um).

**Pad-wire transitions: fixed.** Phase-2 delivery (run 3) left io[14..27] at up to 3.3 ns (tt) / 4.3 ns (ss) against
the template's 1.5 ns. With the repeaters of run 8 every wrapper net, pad wires included, is under 1.5 ns at all 9
corners (LibreLane's STA and `scripts/cf_wrapper_sta.sh` agree: 0 violators).

## Gate level, as first run

- **Gate level** (`scripts/cf_gl_sim.sh --wrapper-run <job>`): both system tests on the wrapper's final netlist and
  the two macro netlists the run used, compiled with `-DGL`, which leaves out the RTL-only hierarchical monitors
  (`dut.mprj.irq_lines`, `br_err`, `mem_addr`, the timer-interrupt count) and the waveform dump; the port-level
  checks stay (MBOX_OUT error bits 4 and 1 / 2 report a bad interrupt or bus error from the firmware itself).
  Icarus Verilog 13 (the LibreLane container's) with the PDK's functional cell models, `UNIT_DELAY=#1` (1 ns
  clock-to-q, zero-delay logic). Wrapper job 20261205-161422-0007: **tb_cf_mcu_soc PASS, 221,838 cycles; tb_cf_mcu_periph PASS, 85,595 cycles**, both the RTL cycle counts exactly (outputs in `tapeout/cf_rv32_mcu/gl_sim_161422/`). Run time 8 min / 3 min. No SDF run: Icarus
  annotates cell delays but not interconnect from an SDF and its timed cell models are much slower, so it would add
  little to the multi-corner STA, which is the timing evidence. Verilator (5.052, Undine's) was tried first and is not usable for these netlists: it ran the
  CPU's first `jal` (0x0c4000ef at 0x28) to 0xac instead of 0xec, which Icarus gets right on the same netlists.
- **The loader** `fw/mgmt/cf_mcu_loader.c` compiles for the management SoC (`scripts/cf_build_loader.sh`: xPack
  gcc 15.2.0, `-march=rv32i_zicsr -mabi=ilp32 -D__vexriscv__`, mgmt_core_wrapper's `crt0_vex.S`, `isr.c`,
  `sections.lds` and headers): 2776 bytes of text, the only warnings are `reg_debug_1/2` redefinitions inside
  Caravel's own `defs.h`. The export puts it into `verilog/dv/cf_mcu_boot/` of the submission tree with a Makefile;
  **Caravel boot test** (`scripts/cf_caravel_sim.sh`, testbench `scripts/caravel_tb/cf_mcu_boot_tb.v`, copied by the export to `verilog/dv/cf_mcu_boot/`): Caravel and the management SoC at RTL (the precheck image's `/opt/caravel`, mgmt_core_wrapper) run the loader from the SPI flash model; the user project is the exported tree's gate-level netlists. On the tree of run 20261205-161422-0007: **PASS**, loader progress 0xAB60 at 1.5 ms, 0xAB61 (image written and verified) at 64.3 ms, 0xAB62 (mailbox 0x600D_xxxx) at 64.7 ms, the transcript `hello\nmb=1234abcd\nok\n` on io[8], done marker 0x3C on io[28:21], `$finish` at 73.2 ms (1,829,909 user clocks; Icarus 14, 77 min wall). The loader runs from flash, about 0.1 ms per RAM-window access, so the testbench's timeout is 160 ms.

## Sign-off and precheck in phase 2 (before #52 / #53)

**Undine sign-off suite** (`POST .../tapeout/user_project_wrapper/suite`, target `chipfoundry-caravel`, on the
wrapper GDS of job 20261205-161422-0007 imported once into the cleaned library, see "Library layout"):

| Check | Job | Result |
|---|---|---|
| KLayout sky130A_mr.drc (256 rules) | 20261205-164510-0001 | 0 |
| KLayout met_min_ca_density | 20261205-164511-000f | 0 |
| KLayout pin_label_purposes_overlapping_drawing | 20261205-164511-0019 | 0 |
| KLayout zeroarea | 20261205-164512-0000 | 0 |
| Magic DRC | 20261205-164512-0011 | 0 |
| Magic antenna | 20261205-164512-002c | 1 (`wire227/A`, metal3 2157.6 > 400: a checker false positive, below) |
| Magic + Netgen LVS (`netgen-lvs` with `scripts/cf_pnl2spice.py`'s reference) | 20261205-164516-0005 | **Circuits match uniquely** (708,660 devices, 367,801 nets on both sides) |

**LVS in Undine.** Undine has no schematic of the wrapper (its views are RTL and layout), so the suite skips LVS.
Its Magic + Netgen endpoint (`POST /api/p/sky130_soc/netgen-lvs` with `schematic_file`) takes a SPICE reference
instead: `scripts/cf_pnl2spice.py --run runs/20261205-161422-0007` writes one from the powered netlists of the run
(the wrapper's and both macros' `.pnl.v`) to `tapeout/cf_rv32_mcu/undine_lvs/user_project_wrapper_ref.spice`.
Undine strips the devices of the physical cells (decap, fill, tap, diode) only for cells with the PDK's names (`profile.stdcell`, a full match), and LibreLane's stream-out gives each macro's cells a random prefix (`SB_...`, `KW_...`), so the macros' decap and diode devices stay in the layout; the reference keeps those cells for the macros and leaves them out for the wrapper's own (PDK-named) ones (`--physical macros`, the default). Without that (job 20261205-154253-0007 on the 151258 layout) netgen saw 253k MOS (126.5k each of nfet and pfet: the decap capacitors) and 579 diodes more in the layout; with it: job 20261205-154435-0007 (151258 layout) and **job 20261205-164516-0005 on the final import: Circuits match uniquely, 708,660 devices / 367,801 nets**. The comparison is flat (Undine extracts with `ext2spice hierarchy off`) and takes 75-80 min. LibreLane's own netgen LVS of the run and cf-precheck's LVS (with both the 3e0e31dc and the 6d4d1178 PDK) match too. The reference is in `tapeout/cf_rv32_mcu/undine_lvs/` with the job's `lvs.out`.

**ChipFoundry precheck, local** (`scripts/cf_precheck_local.sh --magic-drc`: cf-precheck 1.4.0 from its source
checkout in ChipFoundry's `mpw_precheck` image, golden Caravel `/opt/caravel`, PDK sky130A 3e0e31dc; `cf precheck`
itself is not used because it uploads the results). Tree: `tapeout/cf_rv32_mcu/caravel_user_project` from
`scripts/cf_export_caravel.py --job 20261205-161422-0007`. Result: **16 / 16 PASS** (`.cf/project.json` `passed: true`; `precheck_results/05_DEC_2026___07_44_39/`).

| Check | Result | Check | Result |
|---|---|---|---|
| Top Cell | PASS | GPIO Defines | PASS |
| XOR | PASS | Magic DRC (`--magic-drc`) | PASS |
| Klayout FEOL | PASS | Klayout BEOL | PASS |
| Klayout Offgrid | PASS | Klayout Metal Density | PASS |
| Klayout Pin Label | PASS | Klayout ZeroArea | PASS |
| Spike Check | PASS | Illegal Cellname | PASS |
| OpenRAM SRAM | PASS | LVS (Circuits match uniquely) | PASS |
| OEB (CVC) | PASS | ROM Image | PASS |

OEB (CVC) warns only "GPIO 15 / 16: user output fixed at vssd": by design, I2C drives the pad through `io_oeb`
with `io_out` 0. The tree of run 20261205-151258-0008 failed OEB ("user input connection to user output gpio -
undriven" on GPIO 6, 8, 10, 11, 13, 14, 17-20: the repeaters on the unused io_in nets), fixed in the wrapper RTL.
Earlier trees (runs 112952-0000, 122032-0008) passed 16 / 16 (archived in `tapeout/cf_rv32_mcu/precheck_archive/`).

**Undine export** (`POST .../tapeout/user_project_wrapper/export`, golden `user_project_wrapper_empty.gds` of the
precheck image's Caravel, md5 d9739fc3): refused, "failing checks: Edge of the wrapper matches Caravel's empty user_project_wrapper (XOR) (71/44: 3984
differences)", on the final import as on the earlier ones. (Without `golden_gds` the edge check is only "manual" and
the export goes through; that bundle was deleted, since it skipped the comparison.) This is a gap in Undine's mirror of cf-precheck's edge XOR,
not a layout problem. All the differences are via4 (71/44) inside the four boxes where cf-precheck's
`erase_box.tcl` erases metal4 (top / bottom) or metal5 (left / right), i.e. where the user's straps meet the rings.
Magic's `erase metal4/5` also removes the via4 contacts on those metals, but Undine's `CF_ERASE`
(`server/undine/checks/tapeout.py`) erases only 71/20 and 72/20. `scripts/cf_edge_xor.py` (KLayout) re-implements
Undine's check: 3,984 differences with `CF_ERASE` as it is (the same on the GDS of runs 122032, 151258 and the
final 161422), **0** with the boxes of
`scripts/undine_patches/cf_erase_vias.patch` (71/44 on all four edges, 70/44 on top / bottom), the proposed upstream
fix; cf-precheck's own XOR passes the same GDS. The patch is not applied (the server is not ours to change), and
`allow_fail: true` was not used, so no Undine bundle exists; the submission tree is `scripts/cf_export_caravel.py`'s.

### PDK versions (phase-2 text)

- LibreLane hardened everything with sky130A **8afc8346** (`~/.ciel`); cf-precheck runs with **3e0e31dc** (its
  ciel-releases pin, `~/tapeout-deps/pdks`); the template's `OPEN_PDKS_COMMIT_LVS` is **6d4d1178**
  (`~/tapeout-deps/pdks-lvs`).
- The wrapper GDS embeds the standard cells of 8afc8346. `scripts/cf_pdk_stdcell_xor.py` XORs every cell of
  sky130_fd_sc_hd between 8afc8346 and 3e0e31dc layer by layer: of 446 cells 5 differ, all in tiny areas of
  non-mask or marker layers: and2_0 (95/20, 0.059 um^2), and4b_2 (66/20, 0.0064 um^2), conb_1 (95/20, 0.082 um^2),
  macro_sparecell (95/20), o211a_2 (66/20 and 66/44). Of these the design uses conb_1, and4b_2 and o211a_2. The
  KLayout and Magic DRC decks of both versions pass the GDS (LibreLane with 8afc8346, cf-precheck with 3e0e31dc).
- cf-precheck's LVS with the template's LVS PDK, 6d4d1178 (`CF_PDK=.../6d4d1178.../sky130A
scripts/cf_precheck_local.sh <tree copy> lvs`, on a hard-linked copy of the final tree): **PASS, "Circuits match
uniquely"** (pdks.info: Open PDKs 6d4d1178; archived in
`tapeout/cf_rv32_mcu/precheck_archive/lvs_pdk_6d4d1178_run161422/`).

### Library layout: the manual cleanup before #53

The library holds one layout import, of the final wrapper GDS (job 20261205-161422-0007, `POST
/l/soc_cf_mcu/import`, done once into an emptied library): `user_project_wrapper`, `cf_mcu_core`, `cf_mcu_ram`, the
standard-cell copies LibreLane's stream-out gives each macro under a random prefix (`SB_sky130_fd_sc_hd__*`, 99 in
the core; `KW_sky130_fd_sc_hd__*`, 44 in the RAM; the prefix keeps the macro's cells apart from the wrapper's), and
the 13 cells the wrapper places itself under their PDK names (`sky130_fd_sc_hd__buf_*`, taps, fill, decap,
`sky130_ef_sc_hd__decap_12`). The prefixed sets of earlier imports (`A2_`, `C8_`, `IG_`, `UL_`, 286 cells) and the 108
unprefixed copies were removed before the first import, and that import's `PC_` / `U9_` sets (run 151258) before
this one (none was tracked in git; backups in `~/tapeout-deps/scratch/lib_backup_1542` and `lib_backup_151258` on
kafka). A new hardening run should be imported the same way: remove
the old prefixed sets and the three `.oas` files, `POST /l/soc_cf_mcu/reload`, then import.

### Undine gaps met in phase 2

- **Undine gaps** met here: (1) the ChipFoundry edge XOR keeps the via4 cuts cf-precheck's Magic erase removes, so
  the Undine export refuses a wrapper that cf-precheck passes (fix proposed in `scripts/undine_patches/
  cf_erase_vias.patch`, not applied; no Undine bundle written); (2) no LVS of the wrapper in the suite (no
  schematic); the netgen endpoint works with a SPICE reference, but strips the devices of physical cells only
  under their PDK names, not under LibreLane's per-macro prefixes (handled in `scripts/cf_pnl2spice.py`), and a
  flat Magic + Netgen LVS of the whole wrapper (709k devices) takes 75-80 min; (3) the Magic antenna check counts
  metal behind a layer change (above); (4) a flow cannot override pin sides (`ports:`), so
  the RAM got a cell of its own; (5) every GDS import brings the macros' prefixed standard-cell copies (see "Library
  layout").


## Template migration (2026-12-07)

The project became a template (plan 05-templates, track T6). The hardened layout, the runs it came from and the RTL
of the hardened cells did not change; only where files live, which tool writes them, and how the sign-off is done.
Undine main ae4d681 (with #47-#53).

### Moves

- `fw/cpu` -> `libs/soc_cf_mcu/fw/cpu`; its `build.py`, `crt0.S`, `link.ld` deleted: `kit/fw/build.py` with the
  kit's `crt0.S` builds byte-identical `fw.hex` / `periph.hex`.
- `fw/mgmt/cf_mcu_loader.c`, `cf_mcu_image.h` and `scripts/caravel_tb/cf_mcu_boot_tb.v` ->
  `libs/soc_cf_mcu/caravel_dv/cf_mcu_boot/` (`cf_mcu_boot.c`, `cf_mcu_image.h`, `cf_mcu_boot_tb.v`), with a README of
  our own and the template's per-test Makefile (its Efabless SPDX header kept); `fw/mgmt/user_defines.v` and its
  README -> `caravel_dv/`.
- `flows/dig_ram_sp_pnr.sdc` -> `flows/cf_mcu_ram_pnr.sdc`; `flows/dig_ram_sp.yaml`, `dig_ram_sp_signoff.sdc` (dead
  since the RAM became `cf_mcu_ram`) and `dig_ram_sp.pin_order.cfg` (identical to `cf_mcu_ram.pin_order.cfg`)
  deleted.
- `scripts/cf_edge_xor.py` and `cf_pdk_stdcell_xor.py` -> `investigations/` (evidence of a decision, not run by the kit).
- The RTL comments of the hardened cells still name the old paths (`fw/mgmt/user_defines.v` in `cf_mcu_iomux.sv`):
  editing them would change the sources the runs were made from.

### What the kit or Undine does now, compared with the legacy scripts

| What | Before | Now | Comparison |
|---|---|---|---|
| `caravel_dv/user_defines.v` | hand-written | `kit/caravel/pads.py` from `pads.yaml` | the same `define`s (only the comments differ) |
| tb board (`fw/cpu/tb_pads.svh`, `@TB_PADS@`) | inline in `tb_cf_mcu_soc.sv` | `pads.py` | same behaviour: RTL and gate-level tests pass with the same cycle counts |
| `docs/pads.md` | - | `pads.py` | new |
| `flows/cf_mcu_core.pin_order.cfg` | `scripts/gen_cf_core_pins.py` | `kit/caravel/pins.py` (`CF_PINS_cf_mcu_core`) | byte-identical |
| `flows/cf_mcu_core_{signoff,pnr}.sdc` | hand-written | `kit/caravel/sdc.py` + `cf_mcu_core_extra.sdc` | the same commands (one `set_load` port list in another order) |
| `fw.hex`, `periph.hex`, `cf_mcu_image.h`, the system tbs | `fw/cpu/build.py` | `kit/fw/build.py` | hex identical |
| `FP_OBSTRUCTIONS` | `scripts/cf_wrapper_rows.py` | `kit/caravel/rows.py` | on the trial run's DEF (20261205-134845-0004) the block is byte-identical to the one the final run used |
| the wrapper's `MACROS` block | hand-written | derived by Undine from `caravel.macros` (#49) | `check_flow`'s block equals the run's `config.json` |
| macro STA | `scripts/cf_sta_macros.sh` | `kit/caravel/macro_sta.sh` | the same hold slacks at all 5 corners; setup at ff 0.017 ns higher (16.057 against 16.040 nom_ff, 16.037 against 16.021 min_ff), the same at tt / ss |
| wrapper STA | `scripts/cf_wrapper_sta.sh` | `kit/caravel/wrapper_sta.sh` | every slack the same at all 9 corners, 0 violators |
| gate level | `scripts/cf_gl_sim.sh` | `kit/caravel/gl_sim.sh` | both system tests PASS with the same cycle counts (221838, 85595), 2026-12-07 |
| Caravel boot test | `scripts/cf_build_loader.sh`, `cf_caravel_sim.sh` | `kit/caravel/caravel_sim.sh` on the #53 tree | PASS with the same progress times, transcript and 1,829,909 user clocks (4244 s wall), 2026-12-07 |
| LVS reference | `scripts/cf_pnl2spice.py` | the suite's run-netlist LVS (#53) | Circuits match uniquely, the same 367801 nets; the physical cells (fill, tap, decap, antenna diode) are left out of both sides, so 708079 devices instead of 708660 and no diode class (`evidence/soc_cf_mcu/signoff.md`) |
| edge XOR | failed (3984 via4 differences); `scripts/undine_patches/cf_erase_vias.patch` proposed | Undine's erase takes the vias (#52) | pass |
| repository tree | `scripts/cf_export_caravel.py` | Undine's export (#53) | wrapper GDS XOR 0 on all 43 layers (duplicate labels dropped), RTL / netlists / views identical, new layout of `verilog/rtl/` (`evidence/soc_cf_mcu/tree.md`) |
| precheck | `scripts/cf_precheck_local.sh` | `kit/caravel/precheck.sh` | 16 / 16 PASS on the #53 tree (Klayout FEOL on the third run: KLayout crashed twice); LVS with the LVS PDK PASS |

The design-specific scripts above and the patch were deleted after these comparisons. `scripts/gen_cf_core_pins.py`
(it read the deleted `flows/dig_ram_sp.pin_order.cfg`; `kit/caravel/pins.py` replaces it) is left to the lead's
cleanup of `scripts/`.

### Sign-off on Undine main

Suite (target `chipfoundry-caravel`, reuse off): KLayout 20261207-195131-0000 / -001d / -002c, 20261207-195132-0001
(all 0); Magic DRC 20261207-195132-0010 (0); Magic antenna 20261207-195133-0001 (1 finding, wire227/A, reported by
#52's process-order evidence as not connected to the gate while metal3 is etched); LVS 20261207-195133-0019 (Circuits
match uniquely, 2302 s). Export `tapeout/chipfoundry-caravel/user_project_wrapper-20261207-203220`; cf-precheck 16 / 16 PASS (`precheck_results/07_DEC_2026___11_32_51`, FEOL from `___11_59_07`) and its LVS with the LVS PDK PASS (`caravel_user_project.lvs`).
Simulations run again: the four RTL tests (after the moves), both gate-level tests with `kit/caravel/gl_sim.sh` (to compare it with `scripts/cf_gl_sim.sh`; the netlists did not change) and the Caravel boot test with `kit/caravel/caravel_sim.sh` on the #53 tree (to compare it with `scripts/cf_caravel_sim.sh`; `user_project_wrapper.v` did not change). The proof of `import --prune` is changeset
cs-e4ab49 (left open, nothing to apply: `evidence/soc_cf_mcu/signoff.md`).

### Detail moved out of the README

- **Core pins, phase-1 trial 2**: an 8.74 um pitch against the RAM's 11.04 um gave jogs of up to 94 um, all inside
  the 15 um gap; the final pin order gives both edges the same 1909 met2 tracks and 79 slots (24 tracks, 11.04 um).
- **Diode insertion in the core**: heuristic threshold 250 um gave 5 diodes (74 antenna diodes in all, Magic antenna
  0 on the core); 90 put in 14,965 diodes and failed global routing; 500 put in none and left one Magic finding.
- **The wrapper's Magic antenna finding.** net226 runs from the core's `io_out[37]` to the repeater `wire227`. At the
  gate the route is li1 -> met1 -> met2 -> a 0.2 um met3 stub -> 52 um of met4 -> 58 um of met3 -> 365 um of met2 ->
  883 um of met3 (y = 144.5 um) -> ... -> met4 -> the core pin. Magic's antenna rectangle, at (1907.7, 144.3) um, lies
  on the far met3, which reaches the gate only through met4: when metal3 is etched it is not on the gate; when metal4
  is etched, the same step connects the core's output driver, whose diffusion protects the gate. OpenROAD's
  partial-area check reports 0. Diode-only repair had removed the jumpers behind 43 of the 44 such findings; this one
  is the router's own layer change.
- **Boot timing**: the loader starts (0xAB60) at 1.5 ms, has written and verified the image (0xAB61) at 64.3 ms, gets
  the mailbox (0xAB62) at 64.7 ms; `$finish` at 73.2 ms, 1,829,909 user clocks, Icarus 14, 77 min wall; the loader is
  2776 bytes of text.
- **Wrapper rows**: the full-row trial had 868k instances (740k fill, 123k taps) and Magic read that GDS for more than
  28 min in one DRC step; the final run has 3,074 taps and 31,817 instances.
- **Wrapper output file**: `scripts/cf_wrapper_sta.sh` wrote `tapeout/cf_rv32_mcu/wrapper_sta_20261205-161422-0007.txt`
  (not committed); the numbers are in `evidence/soc_cf_mcu/sta.md`.
