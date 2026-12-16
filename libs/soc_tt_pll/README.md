# soc_tt_pll — tt_um_kadomoto_pll (example B)

An integer-N charge-pump PLL as a Tiny Tapeout 2x2 analog tile (1.8 V template, one analog pin), built from the
`sky130_ana_ip` / `sky130_dig_ip` packages (^0.3.0) plus the cells of this library. Handle `kadomoto`; the tile
cell is `tt_pll` (decision D4), exported as the top cell `tt_um_kadomoto_pll` (tile.yaml `top_module`). Built by the
kit: `python -m kit.tt libs/soc_tt_pll/tile.yaml <step>` (kit/README.md).

Status: **ready for submission, not submitted.**

- Signed off for target `tt-sky130-analog` on Undine main with nothing waived: DRC, antenna, KLayout LVS and Netgen
  LVS clean, TT checks pass (accepted: cell-name length, the stub Verilog, the labels tied to VGND by design).
- Undine's TT export (one top cell, sub-cells prefixed) is in `tapeout/tt_um_kadomoto_pll/`, and TT's own precheck
  passes locally (19 / 19 and the docs check). The kit's `finish` of 2026-12-14 rebuilt it from the kit-drawn layout,
  XOR-empty against the phase-2 export on all 42 layers (`evidence/soc_tt_pll/derive-proof.json`, `switch`).
- 62 / 62 tile specs are met (schematic). Post-layout (5 corners x -40 / 27 / 125 C) the loop locks everywhere in the
  supported range (`clk` 6.9 .. 9.5 MHz), but slower in the cold than the schematic's 10 us targets: the frequency is
  within 0.01 % after at most 15.2 us. At 10.6 MHz it locks except at ss -40 C (20..25 us).

The results behind these lines: [`evidence/soc_tt_pll/`](../../evidence/soc_tt_pll/). How the tile got here (phases,
review findings, removed workarounds, job ids): [`docs/history/soc_tt_pll.md`](../../docs/history/soc_tt_pll.md).

![layout](docs/tt_pll_layout.png)

## Datasheet

| | |
|---|---|
| function | integer-N PLL: VCO = N x clk, N = 8 x div = 16 / 24 / 32 |
| reference | `clk`, 6.9 .. 9.5 MHz at N = 16 (8.75 MHz nominal: 140 MHz). 10.6 MHz locks except at ss -40 C (20..25 us) |
| lock time (frequency within 0.01 %, from power-up, VCTRL = 0) | post-layout: 9.7 us at tt 27 C; <= 11.5 us at 27 / 125 C; <= 14.4 us (8.75 MHz) / 15.2 us (9.5 MHz) at -40 C, all 5 corners. Schematic <= 11.4 us. N = 32: <= 21.5 us post-layout |
| lock time (VCTRL within 5 mV) | post-layout <= 9.8 us at 8.75 MHz, <= 12.1 us at 9.5 MHz; schematic <= 8.2 us |
| frequency error when locked | <= 3.9e-5 post-layout, 2.2e-5 schematic (the 1 us simulation window; the loop is exact on average) |
| VCTRL ripple | <= 0.83 mV post-layout, <= 0.48 mV schematic, peak to peak (spec 5 mV) |
| static phase offset | <= 204 ps post-layout, <= 93 ps schematic (spec 500 ps); ua[0] at 1.8 V and 125 C: <= 185 ps post-layout |
| Kvco | post-layout 271 MHz/V at tt 27 C, 196 (ss -40 C) .. 309 (ff 27 C) MHz/V; schematic 322 MHz/V (open loop through ua[0], 0.7 .. 1.1 V) |
| charge pump | 16.6 uA at tt 27 C (12.7 .. 21.0 uA over -40 .. 125 C); UP current at 1.4 V within 2 % of its 0.9 V value at every checked corner (0.3 % at ss -40 C) |
| loop | fc 287 .. 887 kHz, phase margin >= 57 deg continuous, >= 46 deg with the sampling lag (N = 16) |
| supply | VDPWR 1.8 V; 15.2 pF on-chip decoupling |
| area | 2x2 tiles, 334.88 x 225.76 um |

**Pins**

| pin | function |
|---|---|
| ui_in[0] | loop_en. At 0, REF and FB stop on paired edges, the divider is held, and the PFD is flushed six REF cycles later |
| ui_in[1] | tap: the T-switch connects VZ (the C1 node of the filter) to ua[0] |
| ui_in[4:2] | div, clamped to 2..4: 0 and 1 give 2, and 5..7 give 4 |
| uo_out[0] | FB at the PFD |
| uo_out[1] | VCO / 8 |
| uo_out[2] | VCO / 64 |
| uo_out[3] | lock (2 good windows of 256 REF cycles, +-0.4 %) |
| uo_out[4] | REF at the PFD |
| uo_out[5] | run |
| uo_out[7:6], uio_out, uio_oe | tied to 0 (one conb_1 each) |
| ua[0] | VZ through the T-switch when ui_in[1] = 1 (a diode_2 antenna diode on the pin) |

**Usage.**

- Closed loop: loop_en = 1, tap = 0, div = 2, and `clk` at 8.75 MHz; pulse rst_n. Read uo_out[2] = 2.1875 MHz and lock.
- Open-loop Kvco: loop_en = 0 and tap = 1, then force ua[0] to 0.7 / 0.9 / 1.1 V and read uo_out[2].
  - First pulse rst_n, or take ui_in[0] from 1 to 0: the flush fires six REF cycles after a reset release or a
    loop opening. Its counter has no power-on value, so after power-up without a reset it may never fire.
  - With that, it works from any PFD state: after power-up with loop_en = 0 and a reset, after rst_n mid-operation,
    and after opening a loop that never locked (specs s34..s45).
  - Wait at least 5 us per step: 500 Ω times 91 pF.
- With the tap off, ua[0] may float or sit anywhere from 0 to 1.8 V. The T-switch grounds its middle node, so no
  leakage reaches VZ (s8: <= 93 ps at all 15 corner and temperature points with the pin at 0 V or 1.8 V; post-layout
  at 125 C with the pin at 1.8 V: <= 185 ps at all 5 corners).

The TT datasheet [`info.md`](info.md) (the exported repository's `docs/info.md`) has the test procedure.

## Cells

| cell | kind | what |
|---|---|---|
| `tt_pll` | schematic, symbol, layout | the tile (exported as `tt_um_kadomoto_pll`) |
| `pll_ana` | layout | the analog block: pll_lf, pll_decap, bmr, pll_cp, PFD, VCO, the 3 T-switch tgates, with the VDD / VSS straps and the VCTRL / VZ shields |
| `pll_lf` | schematic, symbol, layout | 3rd-order passive loop filter: nMOS + MIM C1, MIM C2 / C3, xhigh-poly R1 / R3 |
| `pll_decap` | schematic, symbol, layout | 15.2 pF supply decoupling (nMOS gate caps, 2 x 24 fingers W 10 L 4) |
| `pll_cp` | schematic, symbol, layout | `sky130_ana_ip/ana_cp` with one psdm box split (TT precheck MR_licon.SP.6, a package defect); schematic and symbol copied from ana_cp, so it is LVS'd as itself |
| `tt_pll_glue` | RTL, gate-level schematic, symbol, flow, layout | the digital glue macro |
| `pll_glue_beh`, `pll_glue_beh_nopair` | schematic (XSPICE) | event-driven stand-ins of the glue (with / without the paired-edge stop; both flush) |
| `pll_clkdiv_beh` | schematic (XSPICE) | stand-in of `dig_clk_div` (sky130_ip 0.3.0 has none) |
| `pll_bmr_m20`, `pll_bmr_p20` | schematic | `ana_ibias_bmr` with the bias current -20 % / +20 % |
| `pll_lf_r08c09` .. `pll_lf_r12c11` | schematic | pll_lf with R x 0.8 / 1.2 and C x 0.9 / 1.1 (process-spread stand-ins) |
| `tb_tt_pll_glue` | RTL testbench | the glue with dig_clk_div's RTL and a tri-state PFD model |
| `tb_tt_pll_lock`, `_n24`, `_n32`, `_f69`, `_f95`, `_f106` | testbench | closed-loop lock from VCTRL = 0 (N = 16 / 24 / 32; fref 6.9 / 9.5 / 10.6 MHz); ferr over the last 1 us, ferr_tl over 9.5..10 us (14.5..15 us at N = 24 / 32) |
| `tb_tt_pll_kvco`, `_pu`, `_unlocked`, `_rst` | testbench | open-loop Kvco after a locked opening, from power-up, after an unlocked opening, after rst_n |
| `tb_pll_pfd_flush` | testbench | ana_pfd: the flush (REF and FB together, -400..+400 ps skew) from the states 0 / UP / DN |
| `tb_pll_icp`, `tb_pll_vco`, `tb_pll_lf_cv`, `tb_pll_loop_ac`, `tb_pll_decap`, `tb_pll_decap_leak` | testbench | block characterisation |

The other cells came with imported layouts and are not design cells: device / via sub-cells, the glue's standard
cells, layout-only package copies (`ana_*`, `dig_clk_div`, each with an intent saying so) and a few unused leftovers
(`docs/history/soc_tt_pll.md`, "Library housekeeping").

## How it works

```
clk (REF) -> tt_pll_glue - ref_pfd -> ana_pfd - UP/DN -> pll_cp - vcp -> pll_lf - vctrl -> ana_vco_cs -+
                ^           fb_pfd ->                     ^ ibias          | vz                     | vco
                |                                  ana_ibias_bmr      T-switch -- ua[0] (+diode_2)
                +-- fb <- dig_clk_div (/div) <- dclk = VCO/8 <- tt_pll_glue prescaler <-----------+
```

**Glue** (`tt_pll_glue/tt_pll_glue.sv`, hardened with `flows/tt_pll_glue.yaml`).

- **VCO domain:** a /8 prescaler (dclk) and the /64 monitor.
- **REF domain:** run = loop_en & ena, synchronised; the REF clock gate (dlclkp); fb_en, run on the falling edge,
  which gates FB with a second dlclkp.
- **Paired-edge stop:** the last REF edge and its paired FB edge pass, and the next ones are blocked.
- **PFD flush:** six REF cycles after run falls, and six after every reset release while the loop is open, one
  `flush` pulse drives an OR gate on each PFD input. A tri-state PFD that gets a REF and an FB edge together ends
  with UP = DN = 0 from any state. It covers what the paired-edge stop does not: power-up with loop_en = 0, a TT
  rst_n pulse (which resets run / fb_en asynchronously), opening a loop that never locked, and a runt pulse of
  `u_fb_gate`, whose fb_en is asynchronous to fb. ana_pfd's integration constraint (flush REF and FB together) is met
  this way.
- **div clamp:** div is held to 2..4 (N = 16, 24, 32). The filter has no margin beyond N = 32.
- **Lock detector:** 27 flops; only single bits cross domains.
- **tap_en / tap_en_n** drive the T-switch.

**T-switch.** Three `ana_tgate`: two in series, VZ to mid to ua[0], driven by tap_en; one from mid to VGND, driven
by tap_en_n. When the tap is off, mid is held at 0 V, so a voltage on the pin cannot leak into VZ.

## pll_lf — loop filter

| element | value | implementation |
|---|---|---|
| C1 | 90.4 pF at 0.9 V (35 pF at 0 V) | 4 rows of nfet_01v8 W 20 L 4 x 33 fingers (gate = VZ, S/D/B = VSS; 79.5 pF) plus 6 MIMs of 30 x 30 µm over them (11 pF) |
| C2 | 2.33 pF | MIM 34 x 34 |
| C3 | 0.49 pF | MIM 15.5 x 15.5 |
| R1 | 11.0 kΩ | `res_xhigh_po_1p41`, L 7.59 µm |
| R3 | 7.0 kΩ | `res_xhigh_po_1p41`, L 4.77 µm |

The filter's corners are fz = 160 kHz, fp2 = 6.37 MHz and fp3 = 46.4 MHz. The layout is 148 x 108.7 µm. The values
live once, in `cells.py` (`VALUES`).

**Why these values.** Undine's corners do not move the poly sheet resistance or the MIM capacitance, so the process
spread is covered with stand-ins: R ±20 % and C ±10 %, uncorrelated. These values keep the sampled phase margin at or
above 40.6° in every spread case, over K = 2362..8352 and fref 6.9..10.6 MHz (`loop.py`, and
tb_pll_loop_ac with the four stand-ins). The resistors are 1.41 µm wide, for matching; 7.59 µm of xhigh_po is 5.4
squares, away from the contact-dominated regime.

**Why nMOS and not a varactor.** Undine's KLayout LVS has no device mapping for cap_var_*, and its model stalled
ngspice ("timestep too small") at tt 125 °C. nfet_01v8 at L 4 gives nearly the same capacitance per area at 0.9 V
(6.0 against 6.4 pF per 800 µm² at tt; 5.6..6.4 pF over every corner and temperature).

check_specs pll_lf: **13 / 13 met.**

| spec | measured |
|---|---|
| s1 total C at VCP (0.9 V) | 93.2 pF |
| s2 C(0 V) / C(0.9 V) | 0.41 |
| s3 PM, continuous (K min / nom / max) | >= 57.4° |
| s4 PM with the sampling lag (fref 6.9..10.6 MHz) | >= 46.3° |
| s5 unity-gain frequency | 287 kHz .. 1.1 MHz |
| s6 / s8 / s10 / s12: PM continuous with the R / C spread | 47.4 / 51.1 / 61.5 / 64.2° |
| s7 / s9 / s11 / s13: PM sampled with the R / C spread | 40.6 / 44.7 / 41.6 / 40.6° |

Loop analysis (`loop.py`), sampled PM, K min .. max: N = 16 at 6.9 / 8.75 / 10.6 MHz 49.9..46.0 /
51.5..50.9 / 52.5..54.1°; N = 24 at 5.83 MHz 43.7..49.2°; N = 32 at 4.38 MHz 37.8..46.3° (the least margin; tile
spec s10 covers it).

## pll_decap

nfet_01v8 W 10 L 4, 2 x 24 fingers, gate = VDD, giving 15.2 pF. Leakage is 0.18 nA at 125 °C (specs 2 / 2).

## Layout and floorplan (2x2)

The tile is 334.88 x 225.76 µm.

- The glue (77.28 x 70.72 µm) sits under its TT pins at x 74.52, y 155.
- `dig_clk_div` is turned a quarter clockwise right below it (x 74.5..154.5, y 60..140), so its inputs face up. The
  glue's 6 S pins drop on met4, each runs along its own met4 channel track (y 147 - k) and enters its divider pin
  through a short met3 drop (a 66 µm met3 track into the divider's gates gave antenna ratios up to 795).
  div[15:3] go to one met3 bar and on to the VGND stripe. clk_out / tick return to the glue's W pins west of the
  divider.
- The VGND / VDPWR met4 stripes are at x 156 / 159, and there is no met5.
- `pll_ana` (161.2 x 212 µm) sits at x 163: pll_lf over the decap rows at the bottom, the T-switch tgates on its
  left; bmr, pll_cp, PFD and VCO above. The glue's E pins are at the heights of pll_ana's W pins and run straight
  across on met3, under the stripes.
- ua[0] runs on met2 from pll_ana's UA pin to the pin drop, with the antenna diode_2 next to it.

**Shields.** VCTRL leaves the filter on a short met3 bar to the VCO, beside a VSS met3 shield; VZ runs on met2 from
the filter to the T-switch under a VSS met3 shield; inside pll_lf a VSS met4 plane covers the filter outside the MIM
top-plate straps. Extracted coupling (mode c): VZ 955.6 fF in total, 6.5 fF of it to other nets; VCTRL 69.4 fF,
1.6 fF to other nets and none to any clock; VCP 84.9 fF, 6.2 fF to the CP's own buffer tail.

## Verification

**Sign-off:** `python -m kit.tt libs/soc_tt_pll/tile.yaml finish` (tt_connectivity, the TT checks, the suite, export,
`repo`, `precheck`); the last run, 2026-12-14: suite jobs 20261214-190205-*, export
`tt_um_kadomoto_pll-20261214-190338` (`evidence/soc_tt_pll/derive-proof.json`, `switch`). The phase-2 record, made
with the legacy build script (deleted at the switch; in git history), is `evidence/soc_tt_pll/signoff.md`.
Undine's `tt_connectivity` with the ties by design (div[15:3], the T-switch shunt) has 0 errors, and without them it
flags exactly those 14 labels (xtap3's A only, by position); the TT checks pass (warnings accepted: >32-character PDK
cell names, `tt_metal` only with exactly the 14 tied labels; manual: the stub Verilog); the
suite (4 KLayout DRC decks, Magic DRC, Magic antenna, flat KLayout LVS, Magic + Netgen LVS) passes fresh. TT precheck
of `tapeout/tt_um_kadomoto_pll/`: `evidence/soc_tt_pll/precheck.md`.

**Tile specs (schematic, mixed mode).** The glue and the divider run as XSPICE stand-ins; everything analog is
transistor level; ua[0] is modelled as 500 Ω + 2 pF to its source; the supply ramps from 0, so every lock starts at
VCTRL = 0. check_specs tt_pll (then named tt_um_kadomoto_pll): **62 / 62 met.**

| specs | what | worst |
|---|---|---|
| s1..s4 | lock at tt / ss / ff, -40 / 27 / 125 °C | ferr 2.2e-5, lock 8.15 µs, ripple 0.35 mV, phase offset 93 ps |
| s5 | VCTRL starts at 0 | 1.0 mV |
| s6, s16, s17 / s7, s18, s19 | bias -20 % / +20 % (tt / ss / ff x 3 temps) | ferr 1.2e-5, lock 8.86 µs / ripple 0.48 mV, lock 7.70 µs |
| s8, s9 | T-switch off, ua[0] at 0 / 1.8 V, 5 corners x 3 temps | phase offset 93 ps, ferr 2.4e-5 |
| s10, s20 | N = 32 / 24 at 140 MHz | ferr within 1e-4 |
| s21..s25 | fref 6.9 / 10.6 MHz | lock 7.76 / 8.71 µs, ripple 0.42 mV |
| s26..s33 | filter spread R x 0.8 / 1.2, C x 0.9 / 1.1 | lock <= 9.98 µs |
| s11..s15, s34..s45 | open-loop Kvco after a locked opening, from power-up, after an unlocked opening, after rst_n | 322 MHz/V, VCTRL - ua[0] = -0.15 mV, UP / DN 0.2 µV |
| s46 / s47 / s48 / s62 | ferr in the 9.5..10 µs window, 8.75 / 6.9 / 10.6 / 9.5 MHz (within 1e-3) | 2.9e-4 / -3.6e-4 / 8.1e-4 / 3.5e-4 |
| s49..s54, s58, s59 | N = 24 / 32: lock <= 15 µs, ferr, phase offset, ripple | met (N = 32 lock <= 12.5 µs) |
| s55..s57 | worst stack: N = 32, ss -40 °C, bias -20 %, R x 0.8 / C x 0.9 | ferr -4.0e-5, lock 16.8 µs, ripple 0.13 mV |
| s60, s61 | fref 9.5 MHz | met |

Frequency lock times (`measures.py` flock: within 0.01 % over 1 µs windows, worst over tt / ss / ff x 3 temps):
8.75 MHz 10.95 µs, 6.9 MHz 11.35, 9.5 MHz 11.40, 10.6 MHz 12.35, N = 24 14.55, N = 32 16.2, bias -20 % 13.2 µs; the
worst stack 22.8 µs (18.75 µs to 0.1 %). The flush on transistor level (tb_pll_pfd_flush) leaves UP and DN at
2.2e-7 V for any skew within ±400 ps; in the hardened glue (OpenSTA with SPEF) the flush edges arrive within 24 ps of
each other.

**Post-layout.** pll_ana is extracted with R and C (VCTRL, VZ, VCP, UP, DN and mid as resistor networks) and
simulated in the tile benches in place of its schematic, with the glue stand-in's vco load set to the tile's (Cvco 16f).
The loop locks at every point of the lock benches (8.75, 6.9, 9.5, 10.6 MHz x 5 corners x -40 / 27 / 125 °C) except
10.6 MHz at ss -40 °C, but slower in the cold: frequency within 0.01 % after 9.65 µs at tt 27 °C, <= 11.45 µs at
27 / 125 °C, <= 15.2 µs at -40 °C (N = 32: 21.45 µs). The cause is acquisition slew (C1 charged at ~13 µA), not
charge-pump headroom. **Decision:** the supported reference range is 6.9..9.5 MHz; 10.6 MHz is a documented limit;
the 10 µs lock / ferr targets are schematic results and the datasheet gives the post-layout lock times. Per-spec
worst cases, the lock-time table and the slew argument: [`evidence/soc_tt_pll/summary.md`](../../evidence/soc_tt_pll/summary.md)
("Post-layout detail").

**Which run the numbers come from.** The spec numbers above (schematic and post-layout) are phase 2's campaigns. The
P1 change of the ua[0] diode (the PLL's own diode cells replaced by `sky130_stdcells/diode_2`) was checked equivalent
at netlist level (the same pw2nd device, area 0.4347, perim 2.64, on ua[0] / VGND) and by tt 27 °C reruns that repeat
phase 2's values (schematic lock, s8 / s9, post-layout lock; `evidence/soc_tt_pll/summary.md`). After the kit
redrew the layout (D4, XOR-empty), the post-layout tt 27 °C lock smoke was repeated on it (sim-plan pass 3's LVS and
rc extraction of `pll_ana`, then s1..s5, s46 of its `tb_tt_pll_lock` call; job 20261214-190327-0000): 6 / 6 met, lock
within 0.01 % after 9.65 µs as published (`evidence/soc_tt_pll/derive-proof.json`, `switch`; logs in
`evidence/soc_tt_pll/switch/`).

**Stand-ins (simulation only).** `pll_glue_beh` models the glue cycle by cycle (/8 and /64, the run synchroniser,
both clock gates, the flush, the div clamp, tap_en / tap_en_n, a `Cvco` load on vco: 10 fF, 16 fF post-layout); it
does not model the lock detector (uo_out[3] = 0), which the RTL bench checks. `pll_clkdiv_beh` stands in for
dig_clk_div (div < 8). `pll_bmr_m20` / `_p20` scale the bias through the core resistor; `pll_lf_rXXcYY` scale the
filter. The ua[0] diode_2 is simulated as itself (Undine corrects its junction size). sky130_ip 0.3.0's
`ana_*_beh` stand-ins are pin-identical to the PLL's analog blocks and could speed up exploration runs; the specs
above are transistor level.

## Limitations

1. **ana_cp's psdm** is a package defect (sky130_ip); pll_cp is the stop-gap until the package fixes it.
2. **Lock time in the cold, post-layout:** up to 14.35 µs at 8.75 MHz and 15.2 µs at 9.5 MHz at -40 °C (10 µs only in
   the schematic); 10.6 MHz at ss -40 °C needs 20..25 µs; N = 32 at ss -40 °C 21.45 µs. A fix would be a larger CP
   current (or a smaller C1) with the filter redesigned around it.
3. **Kvco at ss -40 °C post-layout is 196 MHz/V**, 2 % under the 200 MHz/V design bound; the loop still locks there.
4. **The stand-ins:** the lock detector and the glue's real gate delays at the PFD inputs are not in the tile
   simulations; STA of the hardened glue gives the REF / FB path skew.
5. **Process spread of the poly and MIM** is covered by stand-ins (R ±20 %, C ±10 %), not by PDK corner models.
6. **Not simulated:** VCO supply pushing, phase noise and spurs. The VCO runs from VDPWR, which other tiles share,
   with 15.2 pF of local decoupling.
7. **N = 32** has the least margin: sampled PM 37.8° at K min.
8. **Pre-silicon only;** TT's CI (the GitHub `gds` / `precheck` runs) has not run on it.

## Files

- `<cell>/<cell>.sch`, `.sym`, `.intent.yaml` for each cell; the layouts `pll_cp`, `pll_lf`, `pll_decap`, `pll_ana`,
  `tt_pll` (`.oas`), `tt_pll_glue/tt_pll_glue.oas` (the hardened glue) and the layout-only package and PDK copies
  they place.
- `tile.yaml`: the library's parameter file for `kit.tt` (names, pins, info, the glue macro, ties, sign-off allows,
  simulation and post-layout settings: `sim.postlayout.extract` gives pll_ana's rc extraction). Its hooks, each run
  from the project folder in Undine's environment (kit/README.md, "Running the kit"):
  - `cells.py`: every schematic, symbol and testbench here, and `VALUES`, the one place of the device and loop values
    (`blocks.py`, `intents.py` and `loop.py` import them): `kpy libs/soc_tt_pll/cells.py [--lib LIB] [--project DIR]
    [cell ...]`;
  - `intents.py`: the design intents and specs: `kpy libs/soc_tt_pll/intents.py [--lib LIB] [--project DIR] [group ...]`;
  - `blocks.py`: the own analog layouts (pll_cp, pll_lf, pll_decap, pll_ana), run by `kit.tt ... prepare`;
  - `assemble.py`: the tile's placement and routes, run by `kit.tt ... prepare` after blocks and the glue;
  - `loop.py`: the linear loop analysis (system python3 with numpy / scipy);
  - `measures.py`: the frequency-based lock time (`flock`) of lock runs, from their raw files.
- `info.md`: the datasheet (the TT repository's `docs/info.md`); the pin table is `kit.tt gen`'s block.
- `tb_tt_pll_kit_{supply,ena,pins}`: the kit's generic tile benches (`kit.tt gen`, kit-owned: hashes in
  `.kit-hashes.json`).
- `docs/tt_pll_layout.png` (`kit.tt ... png`); `floorplan_tt_pll.png` is the phase-1 floorplan study's picture
  (`investigations/floorplan_tt_pll.py`).
- `tt_pll_glue/tt_pll_glue.sv` (the glue RTL), `flows/tt_pll_glue.yaml` (its `head`, `pins` and `sdc` blocks are
  `kit.tt gen`'s), `flows/tt_pll_glue.pins.cfg` (kit-owned), `flows/tt_pll_glue.sdc`: the glue's LibreLane flow.
  `kit.tt ... prepare` writes the glue's gate-level schematic from the LibreLane netlist (`kit/gatesch.py`).
- `repo.md`: the tile's own notes for the TT repository (library cell and top cell, local precheck vs TT's CI, bundle
  vs repository, how to submit); `kit.tt ... repo` appends them to the generated
  `tapeout/tt_um_kadomoto_pll/README.md` on every rebuild.
- Build path: `kit.tt` (`python -m kit.tt libs/soc_tt_pll/tile.yaml feasibility | gen | sim-plan | prepare | finish
  | xor | repo | precheck | png | mirrors`, kit/tt/README.md). The layout was drawn by `prepare` in changeset
  cs-89c4f4 (applied, 32c2997), XOR-empty against the phase-2 export. The phase-2 scripts `scripts/build_tt_pll.py`,
  `gen_tt_pll.py`, `gen_tt_pll_intent.py`, `pll_values.py`, `loop_tt_pll.py`, `tt_pll_flock.py` and
  `build_pll_cp.py` were deleted at the switch (P2c); they are in git history before it. Their replacements:
  `blocks.py` + `assemble.py` (layouts), `cells.py` (schematics, values), `intents.py`, `loop.py`, `measures.py`.
- Outputs, not committed: `tapeout/tt_um_kadomoto_pll/` (the TT repository, with `precheck/`), Undine's bundle under
  `tapeout/tt-sky130-analog/`; the committed records are in `evidence/soc_tt_pll/`.

## To derive, change ...

- **Another multiplication or reference:** `VALUES` in `cells.py` (fref, loop K), the div clamp in `tt_pll_glue.sv`,
  the lock benches' fref / N variants in `cells.py`, then rerun `loop.py` and the pll_lf / tile specs.
- **Another filter:** `VALUES["lf"]` in `cells.py` (the schematics and `blocks.py` read it), then the pll_lf layout in
  `blocks.py` (MIM positions and the resistor band are coordinates) and the spread stand-ins.
- **Pins:** `tile.yaml` pins (then `kit.tt ... gen`: pins.cfg, the flow's blocks, the datasheet's pin table, the kit
  benches), the glue's ports, the top schematic (`cells.py`), and the routes in `assemble.py`.
- **The analog blocks:** pll_ana's placement in `blocks.py`; any package block with a `_beh` stand-in can run as it
  in exploration (`substitute`).
- **The handle / top name:** `top_module` in tile.yaml (the library cell stays `tt_pll`).
