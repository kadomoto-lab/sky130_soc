# soc_tt_sar: key numbers

Each row names the file in this folder that holds it. Sign-off, export, precheck and the tt 27 C runs: 2026-12-07,
Undine main ae4d681, packages sky130_ana_ip / sky130_dig_ip 0.3.0, PDK sky130A 8afc8346a57f, layout sha
437c9fbb10d9 (unchanged since phase 2). Post-layout: C extraction 20261207-195105-0007, RC extraction (VGND as a
resistor network) 20261207-195104-0006, the tt 27 C runs with `options.maxstep 0.05n`. The four post-layout corners,
the full ramp, the carry ramp and ctl are phase-2 runs of the same layout (2026-12-05), without `maxstep`.

| number | value | source |
|---|---|---|
| DRC (4 KLayout decks, Magic) / antenna | 0 / 0 violations, fresh | signoff.md |
| KLayout LVS | Match, 1032 nets ok, 10 with a warning | signoff.md |
| Netgen LVS | Circuits match uniquely, 2055 devices, 1039 nets | signoff.md, lvs.out.tail |
| metal connectivity | 0 errors, 3 accepted (the C-DAC's VREFN label on VGND) | signoff.md |
| TT checks | pass; accepted cellnames (55 names), tt_metal (VREFN on VGND), tt_verilog manual | signoff.md |
| TT precheck | 19 / 19, docs check passed | precheck.md |
| tile specs, schematic, tt 27 C | 19 / 19 met | specs-schematic.csv |
| tile specs, post-layout tt 27 C (C and RC) | 15 / 15 DC and 2 / 2 VREF met on each | specs-postlayout.csv |
| s3 analog DC error after the two-point calibration at codes 17 / 240 (spec 0.5 LSB) | 0.17 LSB (0.166) post-layout C at tt 27 C, 0.185 LSB RC; 0.13 .. 0.20 LSB (0.130 .. 0.204) at the 4 other corners run; schematic 0.037 LSB (0.034 .. 0.078 over 9 corners) | specs-postlayout.csv, specs-schematic.csv |
| s4 uncalibrated code error (spec 2 LSB) | post-layout errmax 1 at tt 27 C (C; 2 on RC), ss -40 C, ff -40 C; 2 at ss / ff 125 C: <= 2 LSB at the 5 corners run; schematic 1 LSB at all 9 corners | specs-postlayout.csv, specs-schematic.csv |
| s17 / s18 / s19 at tt 27 C, post-layout C | cwin 0.734 LSB, gain +0.675 %, eamax 1.084 LSB; RC 1.026 LSB, +0.687 %, 1.177 LSB | specs-postlayout.csv |
| DNL, codes 124 .. 132 (s8) | every code 4 steps of 0.25 LSB wide (dnlmax 0): within +-0.25 LSB, the step size; post-layout full ramp and carry ramp, tt 27 C; schematic the same | specs-postlayout.csv, specs-schematic.csv |
| supply currents, continuous conversion, post-layout C, tt 27 C | VDPWR 35.8 uA, VREFP 5.93 uA (schematic 23.4 / 5.06 uA) | specs-postlayout.csv, specs-schematic.csv |
| VREFP error at the bit-6 strobe (s6 / s7, spec 3.5 mV) | 0.489 mV (C), 0.503 mV (RC); schematic 0.33 mV | specs-postlayout.csv, specs-schematic.csv |
| glue (9 corners) / sar_decap | 3 / 3 met each: glue s2 0.28 ns, s3 5.44 ns at ss -40 C; decap 11.92 pF, 11.47 pF, 12.67 Ohm | blocks.csv |

The C runs repeat the runs before the Undine update to the printed digits (DC 20261206-084744-000e: calerr 0.166,
cwin 0.734, gain +0.675 %, eamax 1.084; VREF 0.489 mV): Undine's diode fixes give the netlist the geometry the
scripts' workarounds gave it. The RC DC run moved slightly against phase 2's RC run 20261205-175345-000b
(recomputed with `investigations/residue_tt_sar8.py --meas`): calerr 0.174 -> 0.185 LSB, cwin 1.028 -> 1.026, gain
+0.684 -> +0.687 %, eamax 1.176 -> 1.177, VDPWR 35.1 -> 35.5 uA. The cause is the time step: phase 2's RC run had no
`maxstep`, and the same DC test on the current RC extraction without `maxstep` (20261207-233421-000e, rows
`pex_rc_nomaxstep` in specs-postlayout.csv) gives phase 2's values (calerr 0.1735, cwin 1.028, gain +0.684 %, eamax
1.176, VDPWR 35.11 uA), although this extraction has 3 more VGND resistors (28,266 against 28,263). The phase-2
corner rows were run without `maxstep` too: their s3 may differ by about that much (0.011 LSB at tt 27 C on RC).
VREF RC 0.503 mV as before. Every spec keeps its margin.

## Files

| File | What |
|---|---|
| `signoff.md` | the sign-off suite (run anew), the TT layout checks, metal connectivity, the export bundle |
| `lvs.out.tail` | the end of Netgen's `lvs.out` from the suite's Magic + Netgen LVS |
| `precheck.md` | TT's precheck on `tapeout/tt_um_kadomoto_sar8/` (19 / 19) and the docs check |
| `specs-schematic.csv` | `.meas` values of the schematic DC / VREF runs at the 9 corners (the re-spec runs, 2026-12-05 / 06), then the tt 27 C rerun of DC / VREF / ramp / ctl with the current testbenches (2026-12-07) |
| `specs-postlayout.csv` | `.meas` values of the post-layout runs: tt 27 C DC / VREF on the current C (`pex_c`) and RC (`pex_rc`) extractions, and DC on RC without `maxstep` (`pex_rc_nomaxstep`); the phase-2 corners, full ramp, carry ramp and ctl; rows with state `recomputed` are s3 / s17 / s18 / s19 of the four corners, recomputed from their saved waveforms by `investigations/residue_tt_sar8.py --meas` (the corner runs predate those `.meas` lines) |
| `blocks.csv` | the block specs: `tt_sar8_glue` at 9 corners, `sar_decap` |
| `sim/<job>.log` | short copies of the 2026-12-07 runs' ngspice logs (header, warnings, `.meas` results, tail), the RC run without `maxstep` included |

CSV columns (`specs-*.csv`): job, testbench, view, corner, temp_c, measure, value, state, seconds (the job's run time).
Measures: c0 .. c7 the codes at the inputs 2, 17, 64, 100, 128, 192, 240, 253 (code centres, LSB), cmax, errmax (s4),
calerr (s3), cwin (s17), gain_pct (s18), eamax (s19), inlmax (s9 / s16), tconv (s2), iddabs (s10), vcm0_err (s11),
ped_hi / ped_lo / ped_spread (s12), vin_min / vin_min0 (s13, later / first conversion), irefabs (s14), range_ok
(s5), vref_err (s6 / s7), w127 / w128 / dnlmax (s8), ctl_ok (s15).
