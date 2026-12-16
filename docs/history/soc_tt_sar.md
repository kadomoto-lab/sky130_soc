# soc_tt_sar: how `tt_um_kadomoto_sar8` got here

The library README ([libs/soc_tt_sar/README.md](../../libs/soc_tt_sar/README.md)) describes the design as it is and
its current results. This file keeps the way there: the phases, what each review found, the trials that were
dropped, the workarounds that Undine fixes later made unnecessary, and the job ids of the runs behind each step.
Job ids (`YYYYMMDD-HHMMSS-xxxx`) name Undine job folders under `runs/`, which a clone does not have; the current
results are extracted in [evidence/soc_tt_sar/](../../evidence/soc_tt_sar/).

## Timeline

| When | Commit | What |
|---|---|---|
| 2026-12-05 | `9b3be47` | Phase 1: schematics, intents and testbenches (`scripts/gen_tt_sar8_cells.py`), the hardened glue, schematic simulations at 9 corners, the 1x2 floorplan study (`scripts/floorplan_tt_sar8.py`). About 7 h of agent wall time (build 4.1 h, review fixes 2.9 h). |
| 2026-12-05 .. 06 | `ec3b3bf` | Phase 2: `sar_decap` and tile layouts through Undine's HTTP API (`scripts/build_sar_decap.py`, `scripts/build_tt_sar8.py`), sign-off, C and RC extraction, post-layout runs at 5 of 9 corners, TT export and local precheck 19/19. About 19 h, mostly post-layout runs and the review's reruns. |
| 2026-12-06 | `cc8c2cf` | s3 re-specified as the analog error after a two-point calibration (the user's decision), with s16 .. s19 added after the re-spec's review. About 4.5 h. |
| 2026-12-07 | (P1 of the template plan) | Undine main `ae4d681` (#42 .. #53 merged), packages `^0.3.0`: the diode workarounds and the export workarounds dropped from the scripts, the tile re-extracted (C and RC) with Undine's diode fix, the post-layout DC and VREFP tests rerun at tt 27 C, a fresh sign-off suite, the #51 export and TT's precheck again. |

In all, phases 1 to 3 ran 111 DC, 53 VREFP and 20 ramp simulations of the tile. Iteration on the testbenches and the
specs, not the layout flow, made most of them.

## Phase 1 (schematic)

- **TT pin model.** The first testbenches drove the analog pins through 500 Ohm and no capacitance. The review
  asked for TT's whole pad path; every tile bench since has 50 Ohm, 4.5 pF at the pad, 500 Ohm, 0.5 pF at the tile
  pin. Without it phase 1 had misattributed the DC error.
- **Benches.** A `u()` code readout stalled the 45-conversion ramp ("timestep too small" at 45.85 us); the ramp
  reads the code through a `tanh` threshold since. The ramp's last code is left out of its DNL.
- **Glue LibreLane runs.** Two of three runs failed in about 5 s in `io_place`, because the pins filled every slot of
  an edge; one spare slot per edge fixed it (job `20261205-013611-000b` is the hardened glue). The glue s3 limit
  went from 5 ns to 10 ns (README: why).
- **Netgen device count.** Undine's Magic + Netgen LVS of the glue then reported 95 against 24 devices, because it
  extracted flat and counted the decap, tap and diode cells. Undine #45 fixed it; the tile's Magic + Netgen LVS,
  glue included, matches uniquely since.
- **First `sar_decap`.** 52 fingers of W 5 um under 12 MIMs of 11 x 11 um, checked by area only (1,900 um2 needed
  against 1,768 um2). A 16.6 um strip holds one column of 11 um MIMs, and 12 of them need about 150 um of height
  against 106.5 um; the floorplan script got `decap_fit`, a rule-based footprint, and the cell became 44 x W 6.4 /
  L 4 um under 4 MIMs of 15 x 24.5 um.
- Schematic DC run for the DC-accuracy analysis (pedestal and comparator threshold in situ): `20261205-055258-000b`.
  The pedestal and the comparator threshold against the VIN pin's impedance (tt 27 C, schematic):

  | VIN pin | pedestal spread | gain error | first-conv. pin minimum | codes wrong (of 8) |
  |---|---|---|---|---|
  | ideal source through 1 Ohm | 1.58 mV | 0.09 % | +13 mV | 1 |
  | 500 Ohm, no capacitance | 4.70 mV | 0.26 % | -725 mV | 5 |
  | 50 Ohm + 5 pF pad + 500 Ohm + 0.2 pF tile side | 4.35 mV | 0.24 % | -728 mV | 3 |
  | 50 Ohm + 2.5 pF + 500 Ohm + 2.5 pF | 2.64 mV | 0.15 % | -492 mV | 2 |
  | pad model + 2 pF on-chip on VIN | 2.73 mV | 0.16 % | -514 mV | 2 |
  | pad model + 5 pF on-chip on VIN | 2.18 mV | 0.13 % | -354 mV | 0 |

  First ramp: `20261205-070104-0001`.

## Phase 2 (layout, sign-off, post-layout, export)

- **Five opens in the first build.** The analog macros are hand-drawn, so a pin "box" is the bounding box of a
  merged polygon and its centre can lie on no metal. The first build missed the cdac's VDD, VIN, VREFP and TOP and the
  comparator's VDD point; `ttlib.metal_connectivity` found them, and every route ends on `Inst.solid_pt` since (a
  point where the via pad lies wholly on the pin's polygon).
- **`sar_decap` grew** from the floorplan's 16.6 x 106.5 um to 17.1 x 107.9 um: the `mim_cap` PCell carries a
  1.86 um met3-met4 contact strip that `decap_fit` left out, and capm.2b wants 1.2 um between bottom plates. A
  single nf 22 PCell per column was the first try; Magic's LU.2 wants a p-tap within 15 um of every n-diffusion, so
  each column became 4 PCells with 5 p-tap strips. Its own sign-off: build sha `ea82d9ab`, jobs `20261205-085011-*`
  (`-0001`, `-0017`, `-0023`, `-0037`, `-004c`, `-005a`, `-0067`), all clean.
- **The diode model, three versions.** PDK `8afc8346`'s `sky130_fd_sc_hd.spice` gives `diode_2` area 4.347e+11 /
  perimeter 2.64e+06, which under the models' `.option scale=1.0u` is a junction that sank about 0.86 mA at 0.9 V
  and pulled VCM to 0.47 V in the first run. The testbenches then defined a corrected `diode_2` subckt ahead of the
  stdcell include (`STDCELLS`). Post-layout the error came back through Magic, which writes every extracted diode
  as `sky130_fd_pr__diode_pw2nd_05v5` with the same 1e12 / 1e6 values, where the stdcell override cannot reach.
  Phase 2 first modelled those diodes as their 0.68 fF junction capacitance only; the review asked for real
  conduction. Rescaled to 0.4347 um2 on the PDK model, the series resistance (rs = 981 / area = 2.26 kOhm with
  0.68 fF: a 1.5 ps node) stopped the first post-layout DC run (`20261205-175325-0007`, "timestep too small" at
  5.25 us, `x_ctrl.net8`), and so did reruns with gmin 1e-11 (`-193454-000c`) and gear maxord 2 (`-193453-0007`).
  On the same netlist outside Undine the PDK model stops at the same instant at the antenna diode on `dout[2]`
  (`d.x_tile.x4095.d0#internal`), while the capacitor stand-in runs through (`investigations/tt_sar8_review/`, X4 /
  X9). The fix was `DIODE_HDR`: a D element on a copy of the PDK model with rs = 0, which took area / perimeter in
  either spelling. Job `20261205-193452-0006` (with `options.maxstep 0.05n` as well) was the first to finish; the
  phase-2 corner runs, the RC run `20261205-175345-000b` and the ramp / ctl runs ran with rs = 0 and no `maxstep`,
  the C tt 27 C reference `20261206-084744-000e` with `maxstep 0.05n`.
- **Undine gaps met** (worked around in the scripts, each fixed later in Undine):
  - the export wrote KLayout's `$$$CONTEXT_INFO$$$` cell as a second top cell, which failed TT's boundary and analog
    pin checks: `strip_context` rewrote the repository's GDS and prefixed the own sub-cells
    `tt_um_kadomoto_sar8__` (review finding 9), `mark_bundle` marked Undine's bundle `NOT_FOR_SUBMISSION`;
  - the sign-off view looked for a check's job among the project's newest 100 jobs only, so in the shared project
    the clean suite scrolled out within hours: `fresh_suite` reran it right before the export;
  - `ttlib.metal_connectivity` read a via3 over capm as met3-met4 (it is capm-met4), shorting the decap plates in its
    view: the connect step drops those cuts from its copy of the GDS;
  - an unused PCell variant of the first `sar_decap` try (`sky130_fd_pr__nfet_01v8_w6p4_l4p0_nf22_f5d352`) had to be
    removed by hand (`scripts/check_mirrors_tt_sar8.py` lists unreferenced layout-only cells).
- **Phase 2 result before the re-spec.** Post-layout (C extraction `20261205-090714-0001`, layout sha
  `437c9fbb10d9`) the DC test read codes 0, 16, 63, 99, 128, 192, 240, 253: 2 LSB against the old s3 (1 LSB
  uncalibrated at tt 27 C). Clean sign-off suites on that layout: `20261205-090325-*`, `-173350-*`, `-223551-*`,
  `20261206-073726-*`, `-094736-*`.
- **Corners.** ss / ff x -40 / 125 C post-layout (C), DC / VREF (`20261205-` omitted): ss -40 C `175330-000e` /
  `175330-0018`, ss 125 C `175330-002b` / `175331-000b`, ff -40 C `181847-0005` / `182045-000d`, ff 125 C
  `184846-0005` / `184846-001c`. Full post-layout ramp `20261205-175326-0002` (4.6 h), carry ramp
  `20261205-175344-0006` (schematic `-175340-0005`), ctl `20261205-175326-0014`, VREF tt 27 C `20261205-175325-001b`.
- **RC extraction** with VGND as a resistor network: `20261205-154744-000e` (28,263 resistors). DC on it
  `20261205-175345-000b` (3.8 h), VREF `20261205-175335-0000` (2 h 40 min).
- **Kick measures removed.** Phase 1's `kick1..7` / `kick_max` failed in ngspice for want of saved vectors and no
  spec used them; the kick figures come from the saved `vin_pin` / `vin_src` waveforms.

## The s3 re-spec (2026-12-06)

The old s3 was the uncalibrated DC code error at tt 27 C, limit 1 LSB, and it was marginal post-layout: decided by
the simulator's time step, the C run read code 1 at code 2 and the RC run and phase 2's C run read 0. The review
read the analog error below the LSB from the top plate just before each conversion's last strobe
(`investigations/residue_tt_sar8.py`), x = (code | 1) + (v(top) - v(ua[0])) / LSB, and attributed it:

| Run (tt 27 C, `tb_tt_sar8_dc`) | codes | x - (c + 0.5) at codes 2 / 17 / 64 / 100 / 128 / 192 / 240 / 253 (LSB) | gain | residual after a line through codes 2 / 253 |
|---|---|---|---|---|
| schematic (`20261205-175321-0006`) | 1 16 63 100 128 192 240 253 | -0.12 -0.07 -0.08 -0.04 -0.03 -0.02 -0.01 -0.01 | +0.04 % | 0.04 LSB |
| schematic + 29.7 fF top plate to VGND (ngspice, review E1) | 1 16 63 99 128 192 240 253 | -0.85 -0.72 -0.45 -0.21 -0.03 +0.35 +0.64 +0.71 | +0.62 % | 0.04 LSB |
| only `ana_cdac8` extracted (`20261205-134029-000e`; run `-181455-0006`) | 1 16 63 99 128 192 240 253 | -0.91 -0.67 -0.45 -0.39 -0.09 +0.19 +0.44 +0.55 | +0.58 % | 0.15 LSB |
| only `ana_comp_strongarm` extracted (`-181441-0005`; run `-181454-0005`) | 1 16 64 100 128 192 240 253 | -0.19 -0.14 -0.13 -0.05 -0.02 +0.02 +0.07 +0.08 | +0.11 % | 0.04 LSB |
| both extracted, tile routing ideal (`-181454-0011`) | 1 16 63 99 128 192 240 253 | -0.98 -0.73 -0.50 -0.39 -0.08 +0.23 +0.52 +0.62 | +0.64 % | 0.16 LSB |
| whole tile, C (`20261205-193452-0006`) | 1 16 63 99 128 192 240 253 | -1.08 -0.83 -0.58 -0.46 -0.13 +0.20 +0.51 +0.61 | +0.68 % | 0.16 LSB |
| whole tile, RC with the VGND grid (`20261205-175345-000b`) | 0 16 63 99 128 192 240 253 | -1.18 -0.91 -0.66 -0.54 -0.20 +0.14 +0.44 +0.54 | +0.68 % | 0.16 LSB |
| phase 2's C run, capacitor-only diodes (`20261205-114505-0004`) | 0 16 63 99 128 192 240 253 | -1.10 -0.83 -0.58 -0.46 -0.14 +0.21 +0.51 +0.61 | +0.68 % | 0.16 LSB |
| whole tile C, the C-DAC's 25.7 fF removed (review E2) | 1 16 63 99 128 192 240 253 | -0.48 -0.30 -0.26 -0.32 -0.13 -0.11 -0.04 +0.01 | +0.19 % | 0.15 LSB |
| whole tile C, no top-plate capacitance to VGND (review E3) | 1 16 63 99 128 192 240 253 | -0.38 -0.21 -0.22 -0.30 -0.13 -0.16 -0.13 -0.09 | +0.12 % | 0.15 LSB |

So the 2 LSB was a gain error from 29.7 fF of top-plate capacitance to ground, 25.7 fF of it inside the read-only
package cell `ana_cdac8`, plus the comparator's ~0.4 LSB in-situ threshold; a two-point calibration left the C-DAC's
own weight error (its extracted fringe on b5 is 27.7 fF against 12.1 fF on b4). The user chose to re-spec s3 as the
analog error after a two-point calibration (limit 0.5 LSB, all 9 corners) rather than change `ana_cdac8`. The
review of the re-spec moved the calibration points from codes 2 / 253 (which clip on the bench post-layout) to
17 / 240 (residual 0.155 -> 0.166 LSB) and added s16 (INL estimate over corners), s17 (decision consistency), s18
(uncalibrated gain error) and s19 (uncalibrated analog error), so that a regression the calibration would hide
still fails a spec.

The new measures are `.meas` lines only, so `tb_tt_sar8_dc` was rerun twice: schematic at 9 corners (final:
`20261206-` tt -40 / 27 / 125 C `084745-0010` / `084745-002c` / `084746-0001`, ss `090351-0001` / `-0010` / `-0021`,
ff `091954-0009` / `091955-0009` / `091955-001e`; first re-spec runs `063412-000e`, `063413-*`, `064721-*`,
`0703*`) and post-layout C at tt 27 C (`20261206-084744-000e`, before it `20261206-063000-0006`), every code and
value equal to the runs before to the last printed digit. The values of the four post-layout corners and of the RC
run were recomputed from their saved waveforms with `investigations/residue_tt_sar8.py --meas`. Schematic VREF
corners reused (`20261205-` tt -40 C `181554-0002`, tt 125 C `184913-000c`, ss -40 C `191653-0000`, ss 125 C
`193054-001f`, ff -40 C `194456-000c`, ff 125 C `194637-0002`).

## P1 of the template plan (2026-12-07): Undine main `ae4d681`, packages 0.3.0

What changed in the scripts (one line per workaround the merged Undine pull requests made unnecessary):

- `STDCELLS` diode_2 override: dropped. Undine reads `sky130_fd_sc_hd.spice` from a copy with diode_2 at its
  physical size (#49, `simulation/cellfix.py`); the benches keep only the `.include`.
- `DIODE_HDR` unit half (area / perimeter above 1000 read as Magic's 1e12 / 1e6 scale): dropped. Magic extractions
  carry the diodes in microns (#52, `parasitics.diode_geometry`). The rs = 0 half stays: a modelling choice, with
  `maxstep 0.05n` on every P1 post-layout run.
- `strip_context` and `mark_bundle`: dropped. The export writes one top cell with the own sub-cells prefixed
  `tt_um_kadomoto_sar8__` and checks it XOR-equal itself (`gds_written`), and the bundle is submittable (#51).
  The prefixed set changed: `strip_context` prefixed 6 cells (the three macros, `sar_decap`, `tt_sar8_glue` and the
  PCell variant `vias_gen_w0p5_l13p1_d09430`); Undine prefixes 26 (the macros' own sub-cells as well) and keeps the
  PDK's PCell variants unprefixed by design (`checks/tapeout.py` `tt_cell_names`: their names end in a hash of their
  parameters), so `vias_gen_w0p5_l13p1_d09430` keeps its name in the submitted GDS. Accepted.
- `fresh_suite`: dropped (#51: the sign-off view scans every run). `--fresh` on the suite step reruns every check
  when an Undine update changed a checker, as here.
- Absolute paths (`~/sar_work/run.sh`, `~/undine-projects/sky130_soc`, `~/tapeout-deps`, port 8710, the pubJ / pubD
  checkouts): replaced by `kit.env` (UNDINE_URL, UNDINE_ROOT, the project checkout, TAPEOUT_DEPS); the scripts run
  as `kpy scripts/<script>.py` from the project directory (kit/README.md). The precheck step runs
  `kit/tt/precheck.sh` with the kit's pinned image and commits instead of `scripts/tt_precheck.sh`.
- New TT check `tt_metal` (#48) warns about the C-DAC's VREFN label on VGND: accepted in `ALLOW` (by design, the
  same finding the connect step accepts). `cellnames` still warns (55 PDK device sub-cell names over 32
  characters); TT's own `tt_cellnames` passes.

Runs:

- Packages `^0.3.0` (lead track P0b): spot `check_specs` at tt 27 C, 15 / 15 DC specs met with the README's values.
- Re-extraction on the unchanged layout (sha `437c9fbb10d9`): C `20261207-195105-0007` (4992 devices, 893 nets, 18
  diodes brought back to 0.4347 um2 / 2.64 um by Undine; every net capacitance equal to `20261205-090714-0001`), RC
  `20261207-195104-0006` (VGND, 28,266 resistors).
- Post-layout tt 27 C with the new testbenches (`maxstep 0.05n`, `time_limit_s` 43200): DC on C `20261207-195405-0020` (2 h 4 min) and
  VREF on C `-0010`: every value equal to `20261206-084744-000e` / `20261205-175325-001b` (calerr 0.166, cwin 0.734,
  gain +0.675 %, eamax 1.084; 0.489 mV). DC on RC `20261207-195405-0003` (3 h 30 min) and VREF on RC
  `20261207-195404-0001`: 15 / 15 and 2 / 2 met; VREF 0.503 mV as before. The DC run moved slightly against phase 2's
  RC run `20261205-175345-000b` (calerr 0.174 -> 0.185, cwin 1.028 -> 1.026, gain +0.684 -> +0.687 %, eamax 1.176 ->
  1.177, VDPWR 35.1 -> 35.5 uA, VIN pin minimum -0.059 -> -0.060 V). Two inputs differed: that run had no `maxstep`,
  and this RC extraction has three more VGND resistors (28,266 against 28,263; same deck and threshold, the netlists
  otherwise differ by node numbering). The review's question settled it: the same DC test on the new RC extraction
  without `maxstep` (`20261207-233421-000e`, 1 h 56 min) gives phase 2's values (calerr 0.1735, cwin 1.028, gain
  +0.684 %, eamax 1.176, VDPWR 35.11 uA, VREFP 5.938 uA, VIN pin minimum -0.059 V): the shift is the time step, the
  three resistors change nothing measurable. `maxstep 0.05n` stays the reference setting.
- Schematic tt 27 C with the new testbenches: DC `20261207-200034-001e`, VREF `-003e`, ramp `-0053`, ctl `20261207-200035-000c`: 19 / 19 met, every value equal to the re-spec runs (s3 0.037, s17 0.968, s18 +0.042 %, s19 0.12 LSB). Glue at 9 corners `20261207-200034-*` 3 / 3 met (s2 0.28 ns, s3 5.44 ns at ss -40 C); `sar_decap` 3 / 3 met on reused runs (`20261205-055227-0006`, `-055249-000d`).
- Sign-off suite anew (`--fresh`): `20261207-195731-*`, then once more after the review fixes to `build_tt_sar8.py`
  (`ALLOW_DETAIL`, the suite's job check): `20261207-233706-*`, all 8 entries clean, Magic + Netgen 2055 devices / 1039
  nets. Export `tapeout/tt-sky130-analog/tt_um_kadomoto_sar8-20261207-233718` (gds_written: one top cell,
  XOR-equal on 38 layers, 26 sub-cells prefixed). TT precheck 19 / 19 and the docs check on
  `tapeout/tt_um_kadomoto_sar8/` (tt-support-tools `53ac72e`, sky130A `0536d02d`, the pinned undine-eda image).
- Not rerun (decision 5a: the layout did not change): the post-layout corners, the full post-layout ramp, ctl and
  carry ramp; their figures in the README are the phase-2 / re-spec runs above.
