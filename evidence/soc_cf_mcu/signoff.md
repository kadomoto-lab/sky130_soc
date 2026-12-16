# soc_cf_mcu sign-off (P3 / V2, rerun 2026-12-16)

Cell `soc_cf_mcu/user_project_wrapper`, target `chipfoundry-caravel` (wrapper `digital`), Undine main ae4d681 (PRs
#42..#53 merged), PDK sky130A@8afc8346a57f, project commit 8968a5d. The layout is the library's import of the wrapper
run 20261205-161422-0007 (core run 20261205-143416-0003, RAM run 20261205-092116-000d); it did not change in the
template migration (layout sha256 `b2a9c46e...29c08` in every job below and in the 2026-12-07 jobs).

## Suite (`reuse: false`, every job fresh)

`POST .../tapeout/user_project_wrapper/suite` with `{"target": "chipfoundry-caravel", "reuse": false}` at 19:58;
the last job (LVS) ended at 20:45 (2835 s wall for the suite).

| entry | job | result | s |
|---|---|---|---|
| KLayout sky130A_mr.drc (256 rules) | 20261216-195820-000d | 0 | 402 |
| KLayout met_min_ca_density.lydrc | 20261216-195821-0002 | 0 | 23 |
| KLayout pin_label_purposes_overlapping_drawing.rb.drc | 20261216-195821-0012 | 0 | 12 |
| KLayout zeroarea.rb.drc | 20261216-195822-0007 | 0 | 4 |
| Magic DRC | 20261216-195822-0016 | 0 | 1934 |
| Magic antenna | 20261216-195822-002c | 1 finding (`passed: false` in `report.json`), accepted: process order `not_connected` (below) | 1334 |
| Magic + Netgen LVS, reference: the powered netlists of run 20261205-161422-0007 (#53) | 20261216-195823-0002 | Circuits match uniquely: 708079 devices, 367801 nets, 633 symmetries (`lvs.out.tail`) | 2832 |

Tools: KLayout 0.30.4, Magic 8.3.678, Netgen 1.5.272. Every job has the same input key (design, PDK, deck, tools,
options) as its 2026-12-07 counterpart (20261207-195131-0000, -001d, -002c, 20261207-195132-0001, -0010,
20261207-195133-0001, -0019), and the results are the same: the LVS report `lvs.out` and the reference netlist are
identical to the 2026-12-07 ones line for line. The 2026-12-16 jobs ran on server process 2101730, the 2026-12-07
jobs on an earlier one (134580); the equal input keys, not the process, tie the two runs.

## Magic antenna: the one finding

`wire227/A into wire227: antenna ratio 2157.59 > 400 on metal3`. Undine's process-order evidence (#52):
`antenna_rect: not_connected`, 2.23 um of the net on the gate's side of metal3, 21783.85 um on the net. The reported
rectangle (1907.685, 144.335 um) lies on the far met3 of net226 (core `io_out[37]` -> repeater `wire227`), which
reaches the gate only through met4: it is not on the gate while metal3 is etched, and when metal4 is etched the same
step connects the core's output driver, whose diffusion protects the gate. OpenROAD's antenna check of the run (the
one LibreLane's repair follows) reports 0 violations (`signoff/user_project_wrapper/antenna_summary.rpt` of the
exported tree). The suite lists it as failed; it is accepted with that evidence, as the phase-2 sign-off did.

## Run-netlist LVS (#53) compared with the phase-2 LVS (`scripts/cf_pnl2spice.py` reference, deleted in a720918)

| | phase 2, job 20261205-164516-0005 | #53, job 20261216-195823-0002 |
|---|---|---|
| reference | SPICE written by the phase-2 converter from the run's `.pnl.v` | the suite's own, from the same run's `.pnl.v` |
| verdict | Circuits match uniquely | Circuits match uniquely |
| nets | 367801 = 367801 | 367801 = 367801 |
| devices (after parallel merging) | 708660 = 708660 | 708079 = 708079 |
| nfet / pfet before merging | 590436 / 645246 | 463930 / 518740 |
| `sky130_fd_pr__diode_pw2nd_05v5` | 617 -> 579 | not compared |

The difference is by design: the #53 LVS leaves the cells a run adds for the layout alone (fill, tap, decap, antenna
diode) out of both sides, in the macros too, also under LibreLane's per-macro prefixes (`SB_`, `KW_`). In the
reference of phase 2 those were netlisted: the 126506 decaps (84902 in the core, 41604 in the RAM) gave the 126506
extra nfets and pfets, which merge in parallel into one nfet and one pfet, and the 617 antenna diodes (345 in the
core, 272 in the RAM) merged into 579: 579 + 2 = the 581 devices of difference. The nets are the same. So the #53 LVS
does not check the connection of the antenna diodes and decaps; cf-precheck's LVS of the exported tree, which
compares with `verilog/gl` and keeps them, does (`precheck.md`).

## Layout checks of the target (golden GDS: Caravel's `user_project_wrapper_empty.gds`)

The export's own checks (`POST .../tapeout/user_project_wrapper/export`, 2026-12-16 20:52, `tree.md`):

| check | result |
|---|---|
| dbu, zero area, max metal, no `#` / `/` in cell names | pass |
| cell names | warn: 2 names over 32 characters |
| prBoundary covers 0,0 to 2920,3520 um | pass |
| nothing beyond the power rings | pass |
| **edge XOR against the empty wrapper** | **pass** (phase 2: 3984 via4 differences, because Undine's erase kept the vias; #52 takes them as Magic's erase in cf-precheck does) |
| GPIO defines, io_oeb (CVC) | manual (cf-precheck: both PASS, `precheck.md`) |
| `cf_tree_run`: the tree's views come from the run of this layout | pass |

## Library layout and `import --prune` (#53)

Not rerun: `import --prune` writes the design, and the library already holds only the run's cells. The proof was
changeset cs-e4ab49 (2026-12-07; discarded on 2026-12-08 once it had shown the result, as intended, so it changed
nothing): importing run 20261205-161422-0007 again with replace and prune changed no cell; importing the older run
20261205-151258-0008 added 143 prefixed standard-cell copies (`stdcell_copies` 143) and listed the 143 `SB_` / `KW_`
copies of 161422 as no longer placed; importing 161422 again with `prune: true` deleted the 143 copies of 151258
(`pruned` 143). The library ended with the same 169 cells as the manual cleanup of phase 2; a flat per-layer XOR
(labels included) of the three re-written `.oas` files against the library shows no difference. The suite and the
export above ran on the library as it is (not on a changeset).
