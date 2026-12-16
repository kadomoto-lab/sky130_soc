# soc_tt_pll: history (example B, tt_um_kadomoto_pll)

How the PLL tile got to its current state. The design and its current results are in
[`libs/soc_tt_pll/README.md`](../../libs/soc_tt_pll/README.md); the numbers behind them are in
[`evidence/soc_tt_pll/`](../../evidence/soc_tt_pll/). Job ids (`YYYYMMDD-HHMMSS-xxxx`) name Undine job folders under
`runs/`, which a clone does not have: they are references for the record.

## Timeline

| when | phase | what |
|---|---|---|
| 2026-12-05, about 3 h | phase 1 | architecture, floorplan study (1x2, `investigations/floorplan_tt_pll.py`), loop design (`scripts/loop_tt_pll.py`), schematics, stand-ins, glue RTL and its first hardening; a review followed |
| 2026-12-05, 08:30-12:30 | phase 2 build | the review fixes (PFD flush, T-switch, div clamp, new filter), 2x2 tile, block and tile layouts until every suite was clean |
| 2026-12-05, about 0.5 h | phase 2 review | nine findings (below) |
| 2026-12-05, 13:00-15:50 | phase 2 fix | rc extraction, the post-layout campaign over 5 corners x 3 temperatures, LVS waiver proof, export, TT precheck 19/19 |
| 2026-12-07 | P0b | sky130_ip 0.2.0 -> 0.3.0: no layout or schematic changed; 22 lock specs at tt 27 C reproduce |
| 2026-12-07 | P1 (Undine main ae4d681, #42-#53 merged) | the workarounds the merged PRs made unnecessary removed (next section); fresh sign-off with KLayout LVS unwaived; #51 export; precheck 19/19; post-layout lock smoke at tt 27 C |

Agent wall time over phases 1 and 2: about 10.5 h. The 945 simulation jobs of those phases add up to 234 CPU-hours
(median lock run 7 min; the longest stopped at the 60-min run limit). Every DRC / LVS / PEX job took 15 s or less,
each LibreLane run of the glue about a minute. Simulation, not layout, was the critical path.

## P1 (2026-12-07): workarounds removed after Undine #48-#53

Each line is what went, the PR that made it unnecessary, and what replaced it.

- **KLayout LVS waiver** (#52). Undine's `flatten_spice` renamed only the first two nodes of an R element, so the
  bulk of every 3-terminal poly resistor (ana_ibias_bmr R1, ana_vco_cs RDEG, pll_lf R1 / R3) kept the subcircuit's
  literal `VSS` in the flat reference. #52 fixed it upstream; the fresh suite's flat KLayout LVS now matches with
  no waiver (job 20261207-195728-0061: Match, 2682 nets matched, 47 matched with a warning: the ambiguous
  unconnected conb_1 HI outputs, the bias block's two unused current outputs and symmetric series nodes inside
  standard cells). `WAIVE`, the suite's `known_gaps` and `scripts/undine_patches/flatten_spice_bulk.patch` are
  deleted. The first unwaived run (20261207-195231-0063, before the diode change below) matched too.
- **pll_ant_diode / pll_diode_beh** (#49). The PDK's standard-cell SPICE wrote diode_2's junction as area=4.347e+11
  perim=2.64e+06, a junction 1e12 times too large under the device library's `.option scale=1.0u`; the tile
  therefore placed the antenna diode in a wrapper cell (pll_ant_diode) that the benches replaced with
  pll_diode_beh (the same `diode_pw2nd_05v5` at area 0.4347, perim 2.64; phase 1's first stand-in was 1e12 too
  small instead, review finding 6). #49's corrected standard-cell copy writes exactly that device
  (`XD0 VNB DIODE sky130_fd_pr__diode_pw2nd_05v5 perim=2.64 area=0.4347`), so the top schematic now places
  `sky130_fd_sc_hd__diode_2` itself and the testbenches no longer substitute it. The netlists are electrically
  the same as before: the tt 27 C lock run gives the same numbers to the last digit as the P0b run with the stand-in
  (ferr -1.92237e-5, VCTRL settle 6.668 us, ripple 0.303 mV, phase offset 47.2 ps). The two cells are deleted in
  changeset cs-d95a8e (left open for a person to apply).
- **Metal connectivity** (#48). `scripts/pll_conn.py` (ttlib's check with three corrections: via3 on capm joined to
  the MIM top plate, standard-cell labels skipped, the VGND ties checked at a hard-coded point) is replaced by
  Undine's `tt_connectivity` with the ties as `tied` (0 errors, 6206 labels, 35 top nets). Phase 2 had first run
  ttlib's check, which gave 134 false "signal on VGND" errors.
- **TT export** (#51). The script's `strip_context` (rewrite the GDS without `$$$CONTEXT_INFO$$$`, which TT's
  precheck read as a second top cell), its copy of the bundle into a repository layout (with a fallback to the SAR's
  exported repository for the template files) and the bundle README are gone: Undine's export writes one top cell,
  prefixes the 21 sub-cells `tt_um_kadomoto_pll__` and adds SUBMIT.md; `kit.tt repo` builds `tapeout/<top>/` from
  the bundle and the pinned ttsky-analog-template. Phase 2's final suite also had to be rerun with `reuse: false`,
  because Undine's sign-off lookup only saw a project's newest 100 runs (#51 scans all of them).
- **Paths.** The glue flow's SDC paths are `dir::` relative to the run folder; the generators find the project from
  their own location; ttlib takes the Undine on PYTHONPATH.
- **One VALUES module.** `scripts/pll_values.py` holds the filter, decap and loop values that gen_tt_pll.py,
  gen_tt_pll_intent.py, loop_tt_pll.py and build_tt_pll.py each had a copy of; regenerating gives byte-identical
  files.
- **Post-layout smoke** on Undine main, the phase-2 extraction of pll_ana (20261205-143723-000a, mode rc) and
  Cvco 16f: job 20261207-195730-0028, tt 27 C, s1..s5 and s46 6 / 6 met, the same values as phase 2's
  20261205-143737-0019 (ferr 9.58e-6, settle 7.47 us, ripple 0.233 mV, phase offset 125 ps, ferr_tl -5.39e-6;
  frequency within 0.01 % after 9.65 us). It ran in 870 s against 2976 s in phase 2.

- **P1 review fixes.** `tt_connectivity`'s `tied` is by cell.pin, so it also exempted the A of xtap1 / xtap2 (the
  same ana_tgate cell), and the export accepted tt_metal's warning without a count. The connect step now also runs
  tt_connectivity without `tied` and requires exactly the 14 designed ties (div[15:3]; ana_tgate A only inside
  xtap3's y window), the check step accepts tt_metal only with 14 labels, and export() runs connect and check first.
  Rerun: connect / check, export `tt_um_kadomoto_pll-20261207-202710` (geometrically the same GDS) and TT precheck
  19 / 19 on it. The post-layout section of the README moved to `evidence/soc_tt_pll/summary.md`.

Not changed: the layout (no cell was rebuilt), the specs, pll_cp (the ana_cp psdm defect is still in sky130_ip
0.3.0).

## Phase 2 sign-off record (2026-12-05)

| run | jobs | result |
|---|---|---|
| pll_lf suite | DRC 20261205-101249-*, KLayout LVS 20261205-102045-0006, Netgen 20261205-102045-0016 | clean, both LVS match |
| pll_decap suite | 20261205-095447-* | clean |
| pll_cp suite (schematic, symbol, intent) | 20261205-132553-* | clean, both LVS match |
| pll_ana suite | KLayout DRC 20261205-110550-000c / 001e / 002e / 003a, Magic DRC 0047; KLayout LVS 20261205-132553-0071, Netgen 20261205-132553-0085 | clean, both LVS match |
| tile metal connectivity | `scripts/pll_conn.py` | 0 errors (177 labels, 27 VGND ties verified) |
| tile KLayout DRC (4 decks) | 20261205-154503-000f / 0017 / 0025 / 003c | 0 |
| tile Magic DRC / antenna | 20261205-154503-0043 / 0056 | 0 / 0 violations |
| tile Magic + Netgen LVS | 20261205-154503-007d | circuits match uniquely |
| tile KLayout LVS (flat) | 20261205-154503-006d | mismatch, waived (the flatten_spice bug) |
| tile KLayout LVS, corrected flat reference | 20261205-112534-0006 | match |
| tile KLayout LVS, deep mode | 20261205-131402-000c | every analog sub-cell matches; deep mode cannot pair the glue's standard cells |
| TT precheck | export 20261205-154840 | 19 / 19, docs check passes |

The waiver proof: Undine's own `flatten_spice`, run offline on the hierarchical reference, reproduced the failing
reference byte for byte; the patch (an R / C / D / L element's nodes are every token before its value or model)
flattened it into exactly the hand-corrected netlist, with which the same flat run matched.

Other phase-2 sign-off fixes, still in the design: pll_cp (ana_cp's 30 gate contacts sat inside one psdm box,
MR_licon.SP.6 of TT's newer deck; the box is split at y 32.20 / 32.59, and since phase 2 pll_cp has a schematic,
symbol and intent of its own); the export carried the template's `.github/` and `test/` and the vendor licences.

The glue was hardened in run 20261205-085045-0009 (seven LibreLane runs in all; run 20261205-020955-000e was clean
but had 41 max-slew violations at ss 100 C, fixed with 30 % slew / cap margins, fanout 8 and no x1 buffers).

## Phase-1 review findings and their fixes

1. **PFD left on after power-up, rst_n or an unlocked opening, and the u_fb_gate runt.** Fixed by the flush. RTL
   bench: 136 checks pass (job 20261205-084953-0005: power-up with UP forced, 8 rst_n pulses, 8 unlocked openings,
   ena = 0). Transistor-level flush (tb_pll_pfd_flush, job 20261205-085726-0009): UP = DN = 2.2e-7 V for any skew
   within +-400 ps, from the states 0 / UP / DN. Kvco benches from power-up, after an unlocked opening and after
   rst_n: 322 MHz/V, VCTRL - ua[0] < 1 mV, UP / DN 0.2 uV (s34..s45).
2. **Tap leakage (s8).** Fixed with the T-switch. The phase-1 single tgate leaked about 1 uA at 125 C with the pin at
   1.8 V (4.6 to 7.7 ns of phase offset: ff 125 C at 1.8 V 4587 ps, fs 125 C 7681 ps); now 93 ps worst over 30 points.
3. **div range.** div is clamped to 2..4 in the glue; lock is simulated at N = 24 / 32 and fref 6.9 / 10.6 MHz.
4. **R / C spread.** The new filter (C1 50 -> 91 pF, C2 2.9 -> 2.33 pF, R1 13 -> 11 kOhm, R3 10 -> 7 kOhm) keeps the
   sampled phase margin >= 40.6 deg in every spread case; tile s26..s33 lock within 9.98 us.
5. **Floorplan.** Resolved by the 2x2 layout; the 1x2 study is in `investigations/floorplan_tt_pll.py`.
6. **diode_2 stand-in** 1e12 too small. Fixed (area 0.4347, perim 2.64), and retired in P1 (above).
7. **Overclaims.** tb_pll_loop_ac described as a linear model with the real pll_lf; bias +-20 % lock time and ripple
   became specs (s16..s19).
8. **Glue import.** The hardened GDS imported, the gate schematic regenerated with `gen_gatesch.py --no-symbol`.

The first phase-2 C1 was a cap_var_hvt varactor. It was dropped because Undine's KLayout LVS has no cap_var mapping
(pll_lf could not match) and its model stalled ngspice at tt 125 C; `sky130_fd_pr__cap_var_hvt_w100_l8_nf1_68d0b0`
is left over in the library from it.

**Kvco, 322 vs 310 MHz/V.** Phase 1's tb_pll_vco used 400 ns steps and counted 20 periods from 200 ns into each
step; at 0.7 V (82 MHz) those 20 periods last 245 ns, so the window ran 44 ns into the 0.9 V step, f(0.7 V) read
89.1 instead of 81.8 MHz, and Kvco came out 310 instead of 327.5 MHz/V. tb_pll_vco now uses 1 us steps and a window
from 400 ns (242 .. 376 MHz/V over corners, 327.5 at tt); the remaining 1.7 % to the tile's 322 MHz/V is the tile's
load on the VCO.

## Phase-2 review findings and their fixes

1. **Flat KLayout LVS mismatch.** Proven an Undine bug and waived (above); fixed upstream by #52 and unwaived in P1.
2. **Post-layout coverage.** New rc extraction of pll_ana (job 20261205-143723-000a, VCTRL / VZ / VCP / UP / DN / mid
   as resistor networks, res_threshold 0.1), the vco load of the glue stand-in from the tile extraction (job
   20261205-133044-000d, mode c: vco 30.1 fF, 17.7 fF inside pll_ana; the rest plus the glue's input is about
   16 fF), all lock benches over 5 corners x 3 temperatures (about 335 runs, 13-14 h of CPU), Kvco and N = 32 over
   tt / ss / ff x 3 temperatures, s8 at 125 C over 5 corners; frequency lock times from the waveforms
   (`scripts/tt_pll_flock.py`). The per-point results are `evidence/soc_tt_pll/specs-postlayout.csv` and
   `flock-postlayout.txt`. The cold lock missed the 10 us targets post-layout; the cause was measured (acquisition
   slew: the pump's UP current at 1.4 V is within 0.3 % of its 0.9 V value at ss -40 C, and the extracted VCO at
   ss -40 C, job 20261205-143808-0009, needs VCTRL 1.1..1.26 V). Decision: the supported clk range is 6.9..9.5 MHz,
   the 10 us targets are schematic results, the datasheet states the post-layout lock times.
3. **Flush needs rst_n or a loop_en 1 -> 0 after power-up** (its counter has no power-on value). Documented; RTL
   unchanged.
4. **N = 24 / 32 over temperature.** s49..s54, s58, s59 and the worst stack s55..s57 added; met in the schematic (worst
   stack job 20261205-133516-0010: 22.8 us to 0.01 %).
5. **Flush skew in the real glue.** OpenSTA with SPEF (`investigations/tt_pll_flush_skew.tcl`): fb_pfd arrives
   24.1 ps earlier than ref_pfd at ss 100 C (13.1 ps tt, 8.8 ps ff -40 C), inside the +-400 ps bench window.
6. **Connectivity check with 134 waived errors.** Replaced by pll_conn.py (0 errors), and in P1 by Undine's
   tt_connectivity.
7. **pll_cp verified only as a layout copy.** It got a schematic, symbol and intent; both LVS tools match it.
8. **vco load in the stand-in** taken from the tile extraction (16 fF); s8 rerun post-layout.
9. **Spec loosening, export completeness.** pll_lf s2 restored to 0.35 (met at 0.406); the export carried `test/`
   and the vendor licences.

## Library housekeeping still open

Importing a GDS copies every cell into the library, and only a changeset a person applies can delete one, so these
unused cells stay until then (none is in the tile's GDS): `ana_cp` and `ana_ota_5t` (copies pll_cp replaced),
`sky130_fd_pr__cap_var_hvt_w100_l8_nf1_68d0b0` (the dropped varactor C1) and the 21 device / via sub-cells only they
place. A changeset with `delete_cell` for the three, then `delete_unused_cells`, removes them; `gen_tt_pll_intent.py
imported` then writes no intents for them.
