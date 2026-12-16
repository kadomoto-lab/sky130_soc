# soc_tt_sar

`tt_um_kadomoto_sar8`: an 8-bit, 1 MS/s SAR ADC as a Tiny Tapeout analog tile (1.8 V template, 1x2 tiles, 3 analog
pins). The tile reuses the package cells `ana_cdac8` and `ana_comp_strongarm` (`sky130_ana_ip`) and the hardened
`dig_sar_ctrl` (`sky130_dig_ip`), all at `^0.3.0`. This library adds the cells around them:

- `tt_sar8_glue`, the hardened standard-cell macro between the TT pins and the SAR core;
- `sar_decap`, the on-chip decoupling of the two reference pins;
- `tt_sar8`, the tile's top schematic and layout;
- the `tb_*` testbenches that the intents name.

Status: laid out, signed off clean in Undine for `tt-sky130-analog`, simulated post-layout, exported as a Tiny
Tapeout repository that passes TT's precheck locally (19 / 19 and the docs check). Not submitted. The library is
kit-built (`kit.tt`, plan 6 V1 and the P2b switch): `tile.yaml` and the hooks `assemble.py`, `blocks.py`, `cells.py`,
`benches.py` redraw the published layout XOR-empty on all 38 layers (`evidence/soc_tt_sar/derive-proof.json`); the
phase-2 build scripts are deleted (see Files). The evidence behind
every number below is in [evidence/soc_tt_sar/](../../evidence/soc_tt_sar/); how the design got here (phases,
reviews, the s3 re-spec, job ids) is in [docs/history/soc_tt_sar.md](../../docs/history/soc_tt_sar.md).

![tt_sar8 layout](docs/tt_sar8_layout.png)

*The tile (161 x 225.76 um): the glue strip on the TT pins at the top, the controller below it, the comparator and
the VCM antenna diode on the left at mid height, the C-DAC bottom left, the two `sar_decap` strips under the VREFP
and VCM trunks on the right, the VGND / VDPWR stripes on the right edge, `ua[2..0]` on the bottom edge.*

| | |
|---|---|
| PDK | SKY130A (`sky130_fd_pr`, `sky130_fd_sc_hd`), commit `8afc8346a57f` |
| Supply | VDPWR 1.8 V, VGND |
| Clock | `clk` 10 MHz nominal: one conversion takes 10 clocks, so 1 us (1 MS/s) |
| Analog pins | `ua[2]` = VIN (0 .. VREFP), `ua[1]` = VREFP (1.8 V, from off-chip), `ua[0]` = VCM (VREFP / 2 = 0.9 V, from off-chip) |
| Digital | `ui_in[0]` = start (gated by `ena`; held high, the ADC converts continuously); `uo_out[7:0]` = code; `uio_out[0..3]` = done, busy, sample, cmp (monitors, `uio_oe[3:0]` = 1); `uio[7:4]` tied low |
| Tile | TT 1x2 analog, 161 x 225.76 um |

## Datasheet

Simulated, nominal capacitors, TT analog pin model on every analog pin (see Testbenches). Post-layout is the Magic
C extraction; RC is the extraction with VGND as a resistor network.

| Parameter | Condition | Schematic | Post-layout |
|---|---|---|---|
| Resolution / rate | clk 10 MHz | 8 bit, 1 MS/s, conversion 1.000 us | 1.000 us |
| LSB | VREFP = 1.8 V | 7.03 mV | |
| Analog DC error after a two-point calibration at codes 17 and 240 (s3, <= 0.5 LSB) | tt 27 C (corners) | 0.037 LSB (0.034 .. 0.078 over 9 corners) | 0.166 LSB (0.130 .. 0.204 at ss / ff x -40 / 125 C; RC 0.185) |
| Decision consistency, window of x - code (s17, <= 1.25 LSB) | tt 27 C (corners) | 0.968 LSB (0.94 .. 1.02) | 0.734 LSB (0.71 .. 0.98; RC 1.026) |
| DC code error over 8 test codes, uncalibrated (s4, <= 2 LSB) | tt / ss / ff x -40 / 27 / 125 C | 1 LSB at all 9 points | 1 LSB at tt 27 C (RC 2); <= 2 LSB at the corners run |
| Gain error, uncalibrated (s18, within +-1.5 %) | tt 27 C (corners) | +0.042 % (+0.026 .. +0.077 %) | +0.675 % (+0.645 .. +0.742 %; RC +0.687 %) |
| Uncalibrated analog error (s19, <= 1.5 LSB) | tt 27 C (corners) | 0.12 LSB (0.09 .. 0.19) | 1.084 LSB (1.046 .. 1.147; RC 1.177) |
| DNL, codes 124 .. 132 | tt 27 C, 0.25 LSB steps | every code 4 steps wide, no missing code | the same (full ramp) |
| INL estimate, 8 quantised codes (s9 <= 1 LSB at tt 27 C, s16 <= 1.5 LSB) | tt 27 C (corners) | 0.61 LSB (0.94 at tt / ss -40 C) | 0.50 LSB (RC 1.00; 1.00 at ss 125 C) |
| VREFP error at the bit-6 strobe after the MSB trial (s6 / s7 <= 3.5 mV) | tt 27 C (corners) | 0.33 mV (0.385 at ff 125 C) | 0.49 mV (RC 0.50; 0.52 at ff -40 C) |
| Sampling pedestal spread over the 8 inputs (s12 <= 5.27 mV) | tt 27 C (corners) | 3.84 mV (4.44 at ff 125 C) | 3.48 mV (4.65 at ff 125 C) |
| VIN pin minimum while sampling, later / first conversion (s13 >= -0.3 V) | tt 27 C | -0.110 V / -0.70 V | -0.104 V / -0.70 V (RC -0.060 V later) |
| VDPWR current (s10 <= 200 uA) | tt 27 C | 23.4 uA | 35.8 uA (RC 35.5) |
| VREFP current (s14 <= 6.4 uA at tt 27 C) | tt 27 C | 5.06 uA | 5.93 uA (9.65 uA at ff 125 C) |
| VCM before the first conversion (s11, within 2 mV) | tt 27 C | 0.10 mV | 0.105 mV |
| ena gating, reset, recovery (s15) | tt 27 C | ok | ok |
| VREFP / VCM decoupling on chip | 1 MHz | 11.9 pF / 11.5 pF | (same cell) |

External: VREFP = 1.8 V and VCM = 0.9 V from low-impedance sources (decoupled on the board); VIN from a buffer that
can take the sampling kick (the tile-side pin dips to about -0.1 V at each sample start and to -0.70 V at the first
sample after reset, a few ns each). The first code after reset is not specified (discard it). **The tile is specified
after a two-point calibration** (s3): offset and gain (1 LSB of code error in the schematic, 1 to 2 LSB at the bottom
of the range post-layout) depend on the source impedance at `ua[2]` / `ua[0]`, so they are taken out on the bench
with two inputs at codes 17 and 240 and the real source. The procedure is in the datasheet
(`info.md` in this library, published as the TT repository's `docs/info.md`; `kit.tt gen` owns only its pin table,
the `tt-pins` block), section Calibration.

## Tape-out

| Step | Result |
|---|---|
| Layout | `tt_sar8`, layout sha `437c9fbb10d9`, 796 shapes, 8 instances: `x_dac`, `x_cmp`, `x_ctrl`, `x_glue`, `x_dcap_ref`, `x_dcap_cm`, `x_dio_tap`, `x_dio_cm` |
| Metal connectivity | 34 expected connections, 33 top nets, 4761 labels probed: 0 errors (3 accepted: the C-DAC's VREFN label on the VGND net, by design) |
| TT layout checks (Undine) | all pass; `cellnames` warns (55 PDK device sub-cells over 32 characters; TT's own cell-name check passes), `tt_metal` warns (the same VREFN label, accepted), `tt_verilog` is manual (TT's precheck checks the stub) |
| Sign-off, `tt-sky130-analog` | clean, all 8 entries passed and fresh: KLayout `sky130A_mr.drc` (256 rules), `met_min_ca_density`, `pin_label_purposes_overlapping_drawing`, `zeroarea` 0 each; Magic DRC 0; Magic antenna 0 (with the INN diode and the 35 um TOP -> INP met2); KLayout LVS match (1032 nets; 10 with a warning: controller standard-cell internals and the glue's unused `conb_1` HI outputs, floating by design); Magic + Netgen LVS match uniquely (2055 devices, 1039 nets) |
| Export | Undine's bundle with top cell `tt_um_kadomoto_sar8` (one top cell, the own sub-cells prefixed `tt_um_kadomoto_sar8__`, PDK cells and PDK PCell variants such as `vias_gen_w0p5_l13p1_d09430` unprefixed, XOR-equal to the layout on 38 layers), copied into `tapeout/tt_um_kadomoto_sar8/` with the template's workflows, LICENSE, `.gitignore`, the datasheet and a README |
| TT precheck, local | all 19 checks pass, and the docs check |

Physical cells (`diode_2`, taps, decap, fill) are compared without their devices in both LVS runs; the diode's
connection to `ua[0]` is checked in the extraction (see `tt_sar8`, design decisions).

`python -m kit.tt libs/soc_tt_sar/tile.yaml finish` (kit/tt/README.md; last run 2026-12-14 with
`--changeset cs-ea795a`: bundle `tt_um_kadomoto_sar8-20261214-190311`, flattened XOR against the phase-2 bundle
`-20261207-233718` empty on all 38 layers, layout sha unchanged, precheck 19/19; `evidence/soc_tt_sar/derive-proof.json`,
`real_finish`) exports only when every TT check passes or is
an accepted warn / manual (tile.yaml `signoff.allow`, with the reason) and every sign-off entry passed and is fresh;
its `repo` and `precheck` steps build the repository and run `kit/tt/precheck.sh` on it (tt-support-tools, TT's sky130A and the undine-eda image at the kit's pinned
versions, under `TAPEOUT_DEPS`).

The repository's README is generated by the kit (`kit/tt/repo.py`); the tile's own notes that the phase-2 README
of `tapeout/tt_um_kadomoto_sar8/` carried (written by the deleted `scripts/build_tt_sar8.py`) are in
[`repo.md`](repo.md), which `repo` appends to that README on every rebuild: the local-precheck tools versus TT's CI
(KLayout 0.30.12 / Magic 8.3.678 locally, 0.30.4 / 8.3.568 in TT's nix shell; the GitHub `gds` workflow is the
authoritative run), the bundle versus the repository (GDS sub-cell naming, `vendor/`), and how to submit (5 steps,
not done here).

---

## Cells

### `tt_sar8_glue`: TT-facing standard-cell glue

**What it does.** The only logic between the TT pins and the SAR core:

- `cmp_clk = ~clk` (`clkinv_4`), the comparator strobe;
- the controller clock and reset buffered (`clkbuf_4`, `buf_2`);
- `ctrl_start = ui_in[0] & ena` (`and2_2`), so a tile that is not selected never converts;
- the 8 code outputs and the 4 monitors (done, busy, sample, cmp) driven by `buf_4`, sized for the TT output mux;
- `uio_oe[3:0]` high, `uio_oe[7:4]` and `uio_out[7:4]` low: 8 `conb_1` cells, one per tied output.

**How it works.** The schematic is a gate-level netlist of 24 `sky130_fd_sc_hd` cells. LibreLane hardens it straight
from that schematic (`flows/tt_sar8_glue.yaml`, `source: schematic`): no Verilog. The macro is a 120.52 x 16.32 um
strip on the tile's top edge. Its 28 N-edge met4 pins (`flows/tt_sar8_glue.pins.cfg`) land on the TT pin centres
(2.76 um pitch = 3 met4 tracks; dx = 0.000 um for all 28), with 15 empty slots for the unused TT inputs. Its
core-facing pins are on the S edge: the comparator and controller control lines on the left, the code, done, busy
and sample lines on the right, facing the controller's E-edge outputs.

**Design decisions.**

- *Strobe on `~clk`.* `dig_sar_ctrl` samples `cmp` on the rising edge; strobing on the falling edge gives the
  StrongARM and its latch 50 ns to decide (it needs 1.1 ns at ss) and keeps one clock domain.
- *A separate macro* gets LibreLane's STA, DRC, LVS and antenna checks and can be placed against the TT pins.
- *`DIODE_ON_PORTS: in`*: an antenna diode on every input port (the inputs are long tile-level nets); `source:
  schematic` defaults to `none`.
- *One spare slot per edge* in the pin config: LibreLane's `io_place` asserts when the pins fill an edge exactly.

**Results.** Layout: 252 cells (24 logic, the rest decap, tap, fill and 17 `diode_2`), 893 / 1967 um2 cell area /
die, 0 DRC, 0 antenna, 0 slew / cap / fanout violations, 15.4 uW, LibreLane LVS match; Undine KLayout LVS of the
imported layout match (50 nets), Magic DRC 0. The 11 imported `sky130_fd_sc_hd__*` layouts are XOR-identical to the
PDK's GDS cells, so a second copy in another library merges without conflict.

Logic (`check_specs lib=soc_tt_sar cell=tt_sar8_glue`, `tb_tt_sar8_glue`: the glue alone at transistor level, 8 input
vectors of 50 ns covering the start gate's four (ui_in[0], ena) pairs, the reset path, every output buffer into
2 pF, every tie; 9 corners): 3 / 3 met.

| Spec | Limit | Worst (corner) |
|---|---|---|
| s1 wrong output levels over the 8 vectors | 0 | 0 at all 9 corners |
| s2 core-side delays (clk -> cmp_clk both edges, clk -> ctrl_clk, ena -> ctrl_start; 50 fF) | <= 2 ns | 0.28 ns (ss -40 C) |
| s3 dout0 -> uo_out[0] into 2 pF | <= 10 ns | 5.44 ns (ss -40 C); 3.39 ns at tt 27 C |

*Why s3 is 10 ns.* The code and `done` leave through the same `buf_4` into the same load, change together and hold
for the rest of the 1 us conversion; a reader takes the code on `done`, at least one 100 ns clock later. Meeting
5 ns would take `buf_8` / `buf_16` drivers and double the edge current on outputs next to the analog pins.

*In the tile*, all glue power straps are connected: four VGND straps down to a met3 bus at y 208 and on to the VGND
stripe, four of five VPWR straps down to the controller's VPWR met3 bus at y 198.1, and the fifth (x 143.08, boxed
in by S pins below and the `clk` pin above) by a met3 strap east to the VDPWR stripe at y 217.34.

### `sar_decap`: reference decoupling (VREFP and VCM)

**What it does.** A decoupling capacitor from `C` to `VSS`; one on VREFP (`ua[1]`), one on VCM (`ua[0]`). With the TT
analog path's ~500 Ohm it holds each reference during a conversion.

**How it works.** An nMOS gate capacitor (44 x `nfet_01v8` W 6.4 / L 4 um, 1,126 um2 of gate, two columns of 22
fingers, gate on C, source / drain / body on VSS; in inversion at both 1.8 V and 0.9 V) under 4 x `cap_mim_m3_1`
15 x 24.5 um (1,470 um2) in one column.

**Design decisions.**

- *10-12 pF, not 15-20 pF.* The MSB transition takes the C-DAC's charge from VREFP; through 500 Ohm, 12 pF recovers
  with tau ~ 6 ns, about 16 tau per 100 ns bit. What has to settle is the droop before the strobe, and
  `tb_tt_sar8_vref` shows this size meets it. More would not fit the 1x2 floorplan's right column.
- *Finger width 6.4 um*: the sky130 nfet models are binned up to W = 7 um per device (a W 286 / nf 22 device finds
  no bin in ngspice).
- *MOS plus MIM*: MIM alone gives about 3 pF in this strip; stacking it over the gate capacitor about quadruples the
  capacitance per area. *L = 4 um* keeps the channel resistance low (s3).
- *VCM gets the same cell*: it sees the comparator's kickback rather than DAC charge, but one cell means one layout.

**Results** (`check_specs lib=soc_tt_sar cell=sar_decap`, tt 27 C): 3 / 3 met.

| Spec | Limit | Value |
|---|---|---|
| s1 C at 1.8 V (1 MHz) | >= 10 pF | 11.92 pF |
| s2 C at 0.9 V | >= 9 pF | 11.47 pF |
| s3 series resistance of the MOS part at 0.9 V (R_channel / 12, `tb_sar_decap_esr`) | <= 20 Ohm | 12.7 Ohm (4.1 Ohm at 1.8 V) |

s3 measures the channel at Vds = 10 mV because the quasi-static BSIM4 has no channel delay (an AC ESR reads 3 mOhm);
poly gate resistance adds an estimated 2-3 Ohm. Gate tunnelling (~1 pA here) is not modelled (intent context x1).

**Layout** (`blocks.py` `build_sar_decap`, run by `kit.tt prepare`: PDK PCells placed through Undine's tools plus
drawn wiring, the calls of the phase-2 script `scripts/build_sar_decap.py`), 17.1 x 107.9 um:

<img src="docs/sar_decap_layout.png" alt="sar_decap layout" width="90" align="right">

- MOS: each column of 22 fingers is 4 nfet PCells (nf 6, 5, 6, 5) with 5 p-tap strips across both columns (Magic's
  LU.2: every n-diffusion within 15 um of a p-tap).
- MIM: the four bottom plates keep 1.2 um to each other and to the C stacks (capm.2b), a 26.15 um pitch; the PCell's
  bottom plate carries its own met3-met4 contact strip, so a 15 um MIM takes 16.86 um of met3.
- Gate (C): a met1 bar over each column's gate heads, met1-met4 stacks above and below the MIM column, met4 bars and
  a met4 strap over the top plates. VSS: four met2 buses over the source / drain strips, met2 jumpers at the tap rows
  to a bus under the plates' east margin (the only met3 not over capm: capm.8), via2 arrays every 3 um onto each
  bottom plate. Labels C (met4) and VSS (met3).
- Its own sign-off (no target): every DRC deck 0, KLayout LVS match, Magic + Netgen LVS match uniquely.

### `tt_sar8`: the tile

**What it does.** The complete ADC with the tile's ports: `x_glue`; `x_ctrl` (`dig_sar_ctrl`); `x_dac` (`ana_cdac8`:
VREFP = `ua[1]`, VREFN = VGND, VIN = `ua[2]`); `x_cmp` (`ana_comp_strongarm`: INP = the C-DAC top plate, INN = VCM =
`ua[0]`); `x_dcap_ref` and `x_dcap_cm` (`sar_decap`); `x_dio_cm`, a `diode_2` on `ua[0]` at the comparator's INN.

**How it works.** `dig_sar_ctrl` (SAMPLE_CYCLES = 2) samples for 2 clocks with D = 1000_0000 (the top plate tracks
VIN through the C-DAC's bootstrapped switch, bottom plates at mid-scale), then decides 8 bits MSB first: the bottom
plates switch, the top plate moves by the trial's weight, the comparator compares it with VCM on clk's falling edge
and the controller takes `cmp` on the next rising edge. On the 10th rising edge it loads `dout` and raises `done`,
and with start high it samples again at once. The code is plain binary: VIN = (code + 0.5) x VREFP / 256.

**Design decisions.**

- *Reference and VCM are off-chip pins* (no on-chip buffer with its own bias and area); *VREFN is VGND* at the C-DAC
  (saves a pin; it has its own met4 line to the VGND stripe, the star point is the C-DAC edge).
- *Antenna diode at INN.* VCM runs ~250 um from its pad to the comparator's INN gate; its other gates are the decap's
  1,126 um2 of nMOS gate (a tiny antenna ratio), so INN is the only exposed gate. The diode sits on the met2 that ends
  at INN (11.3 um of met2 from the diode to INN), so INN is protected from the met2 etch on; a diode at the pad would
  leave INN's met2 unprotected until met4. VIN and VREFP reach only MIM plates and diffusion; TOP reaches INP over
  met2 from the sampling switch's diffusion. *What checks the diode:* neither LVS sees it (Undine drops physical
  cells' devices on both sides); `tt_sar8.ext` merges `sky130_fd_sc_hd__diode_2_0/DIODE` with
  `ana_comp_strongarm_0/INN` (the `ua[0]` net), the Magic antenna check counts it for INN, and the extraction carries
  it as a `sky130_fd_pr__diode_pw2nd_05v5` on `ua[0]`, which the post-layout runs simulate.
- *10 MHz.* The digital side has 50 ns per half cycle, far more than it needs; the specs are written at 10 MHz.
- *No on-chip VIN capacitor.* 5 pF on `ua[2]` would make all 8 DC codes exact in the schematic and cut the pin kick
  to a third, but costs ~2,500 um2 of MIM the 1x2 floorplan does not have. It is the first option for a respin if the
  pin-dependent error matters; it would not fix the post-layout gain error (the C-DAC's top-plate parasitic).
- *1x2, not 2x2.* The blocks use 71 % of the 1x2 die and the busiest channel 26 % (the floorplan study,
  `investigations/floorplan_tt_sar8.py`); the pads and the TT digital pins are in the same place in both.

**Layout** (`assemble.py`, the literal tool calls of the phase-2 build `scripts/build_tt_sar8.py`, on the floorplan
study's placement and route plan, checked against the macros' real metal):

- Placement: `ana_cdac8` R90 at the bottom left (VIN and SAMPLE face the pads); `ana_comp_strongarm` mirrored above
  it (inputs face the top-plate tab and the VCM line); `dig_sar_ctrl` above the C-DAC; the glue on the top edge; the
  decaps at x 117.8 / 135.9; the VCM diode row (`tapvpwrvgnd_1` + `diode_2`) at (35.6, 118.0), its rails tied to the
  comparator's VSS bus and VDD rail.
- Routes: the DAC control lines and SAMPLE down the right of the controller, along its bottom margin and into the
  C-DAC's E-edge D pins through a 9-track met2 channel; the code and status lines up an 11-track met2 column to the
  glue's S pins. Every route on a hand-drawn macro ends on a point where its via pad lies wholly on the pin's merged
  polygon (`ttlib.Inst.solid_pt`).
- TOP leaves the C-DAC's top plate through a met4 tab on its west strip and reaches INP over 35.4 um of 0.2 um met2
  under the comparator. VCM: met4 trunk over `x_dcap_cm`, met3 under the VREFP trunk, met4 again, a met2 riser into
  INN that the diode joins through an li-met2 stack.
- Decaps' VSS: `x_dcap_ref`'s bottom plates reach `x_dcap_cm`'s over met2 jumpers at the five tap rows (capm.2b keeps
  the plates apart), and those reach the VGND stripe over met2 to via stacks at x 155.

**Extraction** (Magic, C): 4992 devices, 893 nets, ports matched. The top plate carries 248.5 fF, 218.9 fF of it to
the C-DAC's own bottom plates (the array's fringe, part of its weights) and 29.7 fF to ground; `ua[1]` 236 fF,
`ua[0]` 217 fF, VDPWR 1.60 pF. The RC extraction resolves VGND as 28,266 resistors (the ground-bounce check).

## Testbenches

Every tile testbench has these conditions:

- The tile at transistor level, with the glue and `dig_sar_ctrl` as their `sky130_fd_sc_hd` gate netlists.
- VDPWR = 1.8 V; `clk` 10 MHz; `rst_n` released at 150 ns; `ena` and `ui_in[0]` high (except in `tb_tt_sar8_ctl`);
  1 pF on each output.
- VREFP (1.8 V), VCM (0.9 V) and VIN from ideal sources through the **TT analog pin model**: 50 Ohm source, 4.5 pF at
  the pad, 500 Ohm mux, 0.5 pF at the tile pin (TT specifies the pad-to-`ua[]` path as < 500 Ohm, < 5 pF; most of
  the capacitance on the pad side is the pessimistic split for the sampling switch).
- `code` = sum 2^i u(uo_out[i] - 0.9) (a `tanh` threshold in the ramp, which the step function stalled).
- A header code block that defines `sky130_fd_pr__diode_pw2nd_05v5` ahead of the model library as a real junction
  diode on a copy of the PDK model with rs = 0 (`DIODE_HDR` in `benches.py`): with the PDK's
  series resistance the 0.43 um2 antenna diodes leave a 1.5 ps node that stops the post-layout transient. rs = 0
  matters only above ~10 uA of forward current, which no diode here carries. The testbench reads the model library
  itself so that the header comes first (Undine sets its corner).
- Post-layout runs: `extracted: soc_tt_sar/tt_sar8`, `options.maxstep 0.05n`, `time_limit_s` 43200 (the tt 27 C
  runs; the phase-2 corner, ramp and ctl runs in the tables below ran without `maxstep`).

| Testbench | What it measures |
|---|---|
| `tb_tt_sar8_dc` | 8 conversions at VIN = (c + 0.5) LSB for c = 2, 17, 64, 100, 128, 192, 240, 253. `errmax`, `cmax`, `range_ok`, `inlmax`, `tconv`, `iddabs`, `irefabs`; the pedestal per input (`pedv0..7`, `ped_spread`), the VIN pin minimum while sampling (`vin_min`, `vin_min0`), `vcm0_err`; the analog error before the last strobe `ea0..7`, `gain_pct` (s18), `eamax` (s19), the residuals after the line through codes 17 and 240 `ecal0..7` and `calerr` (s3), x - code per conversion `w0..7` and its window `cwin` (s17) |
| `tb_tt_sar8_vref` | One conversion at VIN = 2.5 LSB, where the MSB trial draws the most charge from VREFP: `vref_err` at the bit-6 strobe, VREFP before / minimum / at the end, VCM swing, the charge drawn |
| `tb_tt_sar8_ramp` | 45 conversions over VIN = 123 .. 134 LSB in 0.25 LSB steps (the 127 -> 128 carry in the middle): code widths of 124 .. 132, `dnlmax` |
| `tb_tt_sar8_ramp_carry` | 11 conversions over 126.75 .. 129.25 LSB: the widths of codes 127 and 128, a 1.5 h post-layout check of the carry (intent item x3) |
| `tb_tt_sar8_ctl` | ena low for 1.2 us (no conversion may start), a conversion, `rst_n` pulsed low mid-conversion (busy and code clear), a conversion after the release: `ctl_ok` |
| `tb_tt_sar8_glue` | the glue alone (its section) |
| `tb_sar_decap`, `tb_sar_decap_esr` | the decap's capacitance at 1 MHz (1.8 V, 0.9 V bias); its nfet channel resistance at Vds = 10 mV |
| `tb_tt_sar8_kit_supply`, `_ena`, `_pins` | the kit's generic tile benches (written by `kit.tt gen`, do not edit): VDPWR current running / with `ena` low, each analog pin's drop across the TT pin model. No spec uses them yet (tt_sar8's intent predates them, gen seeds `s_kit_*` only into a new intent). Schematic tt 27 C, 2026-12-09: `idd` 26.5 uA, `idd_off` 10.2 uA; the pins bench's `.meas v(a,b)` fails in ngspice (a kit item), the drops read off its raw file are 0.000 / 4.81 / 0.020 mV on `ua[0..2]` (`evidence/soc_tt_sar/derive-proof.json`, `switch.kit_benches`) |

## Results

### Specs of `tt_sar8`

`check_specs lib=soc_tt_sar cell=tt_sar8`: schematic 19 / 19 met (DC at all 9 corners); post-layout at tt 27 C the
17 DC and VREF specs met on both the C and the RC extraction, s8 and s15 from the post-layout full ramp and ctl runs
(the same layout). Values and job ids: `evidence/soc_tt_sar/` (`summary.md`, `specs-*.csv`).

| Spec | Limit | Schematic (worst; tt 27 C) | Post-layout C, tt 27 C (RC) |
|---|---|---|---|
| s1 largest code | >= 253 | 253 | 253 |
| s2 conversion time | 1.0 us +- 10 ns | 1.000 us | 1.000 us |
| s3 analog DC error after calibration at codes 17 / 240 (`calerr`), 9 corners | <= 0.5 LSB | 0.078 LSB (ff 125 C); 0.037 | 0.166 LSB (0.185) |
| s4 DC code error, uncalibrated, 9 corners | <= 2 LSB | 1 LSB at every point | 1 LSB (2) |
| s5 input range | codes <= 3 at 17.6 mV, >= 252 at 1.7824 V | ok | ok |
| s6 VREFP error at the bit-6 strobe | <= 3.5 mV | 0.33 mV | 0.49 mV (0.50) |
| s7 the same over tt / ss / ff x -40 / 125 C | <= 3.5 mV | 0.385 mV (ff 125 C) | 0.52 mV (ff -40 C, corners run) |
| s8 DNL, codes 124 .. 132 | <= 0.5 LSB | every code 4 steps wide (dnlmax 0) | the same (full ramp, 4.6 h) |
| s9 INL estimate, 8 quantised codes | <= 1 LSB | 0.61 LSB | 0.498 LSB (0.996) |
| s10 VDPWR current | <= 200 uA | 23.4 uA (29.5 at ff 125 C) | 35.8 uA (35.5) |
| s11 VCM before the first conversion | within 2 mV | 0.10 mV | 0.105 mV |
| s12 pedestal spread, 9 corners | <= 5.27 mV | 4.44 mV (ff 125 C); 3.84 | 3.48 mV (3.69) |
| s13 VIN pin minimum while sampling | >= -0.3 V | -0.110 V | -0.104 V (-0.060 V) |
| s14 VREFP current | <= 6.4 uA | 5.06 uA | 5.93 uA (5.92) |
| s15 ena / reset / recovery | 1 | 1 | 1 |
| s16 INL estimate, 9 corners | <= 1.5 LSB | 0.94 LSB (tt / ss -40 C) | 0.498 LSB |
| s17 decision consistency (`cwin`), 9 corners | <= 1.25 LSB | 1.023 LSB (ff 125 C); 0.968 | 0.734 LSB (1.026) |
| s18 gain error, uncalibrated (`gain_pct`), 9 corners | within +-1.5 % | +0.077 % (ss 125 C); +0.042 | +0.675 % (+0.687 %) |
| s19 uncalibrated analog error (`eamax`), 9 corners | <= 1.5 LSB | 0.188 LSB (ss 125 C); 0.12 | 1.084 LSB (1.177) |

The schematic values at each of the 9 corners (codes, s3 / s17 / s18 / s19, INL estimate, pedestal, VIN pin
minimum, currents) are in `evidence/soc_tt_sar/specs-schematic.csv`. Near a tt-only limit: the VREFP current at
ff 125 C (8.03 uA), the VIN pin minimum at ss -40 C (-0.250 V) and the INL estimate at tt / ss -40 C (0.94 LSB).

Post-layout (C extraction), the DC and VREFP tests at 5 of the 9 points:

| Point | Codes | errmax | s3 / s17 / s18 / s19 | INL est. | pedestal spread | VIN min, later / first | VREFP current | VDPWR current | VREFP err. at strobe |
|---|---|---|---|---|---|---|---|---|---|
| tt 27 C | 1 16 63 99 128 192 240 253 | 1 | 0.166 / 0.734 / +0.675 % / 1.084 | 0.50 | 3.48 mV | -0.104 / -0.702 V | 5.93 uA | 35.8 uA | 0.489 mV |
| ss -40 C | 1 16 63 99 128 192 240 253 | 1 | 0.130 / 0.712 / +0.645 % / 1.046 | 0.50 | 2.75 mV | -0.163 / -0.760 V | 5.85 uA | 35.2 uA | 0.469 mV |
| ss 125 C | 0 16 63 99 128 192 240 253 | 2 | 0.204 / 0.983 / +0.698 % / 1.147 | 1.00 | 3.72 mV | -0.053 / -0.574 V | 5.94 uA | 36.4 uA | 0.464 mV |
| ff -40 C | 1 16 63 99 128 192 240 253 | 1 | 0.149 / 0.757 / +0.677 % / 1.082 | 0.50 | 3.69 mV | -0.136 / -0.779 V | 5.91 uA | 34.8 uA | 0.524 mV |
| ff 125 C | 0 16 63 99 127 192 240 253 | 2 | 0.196 / 0.713 / +0.742 % / 1.068 | 0.88 | 4.65 mV | -0.046 / -0.612 V | 9.65 uA | 42.6 uA | 0.489 mV |

The tt 27 C row is from the current testbenches on the current extraction; the four corner rows are from the
phase-2 runs of the same layout, with s3 / s17 / s18 / s19 recomputed from their saved waveforms
(`investigations/residue_tt_sar8.py --meas`). Two limits specified only at tt 27 C would be broken at corners: the
VREFP current reaches 9.65 uA at ff 125 C (a 5.3 mV DC drop over the pin path, a gain error the calibration takes
out), and the 8-code INL estimate is 0.996 LSB at ss 125 C (quantisation; s16 allows 1.5 LSB over corners).

### Why s3 is specified after a calibration

Uncalibrated, the post-layout code error is 1 to 2 LSB at the bottom of the range. The analog error before the
comparator (x = (code | 1) + (v(top) - v(ua[0])) / LSB, read 1 ns before each conversion's last strobe) shows why:

1. *A gain error from the C-DAC's own top-plate parasitic.* With top-plate sampling, a capacitance Cp from the top
   plate to ground scales every DAC step by Ca / (Ca + Cp): the extracted 29.7 fF on the 5.1 pF array is a 0.58 %
   gain error, pivoting at mid-scale. 25.7 fF of it is inside `ana_cdac8` (a read-only package cell); the
   comparator's parasitics add -0.07 LSB at code 2, the tile's routing -0.10 LSB, the VGND grid an offset of
   -0.08 LSB. At code 2 the analog error is -1.08 LSB (C) and -1.18 LSB (RC); with the comparator's in-situ threshold
   of about 0.4 LSB that is right at the point where a code-centre input reads two codes low.
2. *A two-point calibration removes it* to the C-DAC's own weight error: its extracted fringe on the top plate is
   not binary-weighted (b5 27.7 fF against b4 12.1 fF and b6 54.7 fF), about 0.15 LSB on bit 5. With the calibration
   points at codes 17 and 240 (the end codes would clip on the bench) that is 0.166 LSB.
3. *What would fix it in hardware* belongs to `ana_cdac8`: a smaller top-plate parasitic or a gain-trimmed array. A
   VIN capacitor in the tile would not help (it reduces the pedestal and the pin kick, not the gain).

Why the analog error and 0.5 LSB: with 8 single conversions at code centres the code error moves in whole LSBs and
cannot resolve a sub-LSB limit; the analog error is quantisation-free, and 0.5 LSB is the usual INL bound at this
resolution. s3 sees nothing of the comparator's decisions, so the codes keep their own checks: s4 (uncalibrated code
error, 2 LSB), s18 (gain error, +-1.5 %) and s19 (uncalibrated analog error, 1.5 LSB) catch a regression the
calibration would hide; s9 / s16 bound the quantised INL estimate; s17 checks that every code agrees with x up to one
common comparator threshold (window at most 1.25 LSB: a code width plus 0.25 LSB of threshold variation).

### DC accuracy in the schematic, and the pin

The schematic codes for the low inputs come out one low. Two analog terms explain it (tt 27 C):

- **Sampling pedestal, VIN-dependent**: -2.14 mV at VIN = 2.5 LSB to +1.70 mV at 253.5 LSB, a straight line to
  0.18 mV (an offset of -2.1 mV plus +0.21 % of gain): the bootstrapped switch's charge injection and kick through
  500 Ohm (the package documents under 0.5 mV with an ideal source). It depends on the pin: a 1.58 mV spread and
  1 wrong code of 8 with an ideal source, 4.70 mV and 5 with 500 Ohm alone, 2.18 mV and none with 5 pF on-chip on
  VIN (the variants are in docs/history/soc_tt_sar.md, phase 1).

- **Comparator threshold in situ**: about +3.1 mV (0.44 LSB) from the strobe decisions, against ~+1 mV with ideal
  sources in the package: the top plate is a floating 5.1 pF node while INN sits on the 11.5 pF decap, and each
  strobe kicks them differently. It moves between +2.0 and +3.8 mV across the pin variants (an offset for a given
  source, which the calibration takes), and much less from decision to decision (s17).

**VIN pin kick.** When sampling starts, the 5.1 pF top plate and the bootstrap circuit draw their charge through the
500 Ohm mux: the tile-side pin dips 230 .. 490 mV below the source (tau ~ 3 ns, settled long before the 200 ns sample
ends), to -0.110 V at worst (s13). The first conversion after reset starts from code 0x00 and dips to -0.70 V
(-0.82 V at ss -40 C), briefly forward-biasing the sampling switch's junction, so the first code is not specified.
Resetting the bottom plates to mid-scale would fix it, in `dig_sar_ctrl`'s reset state (a package cell).

**Coupling and ground bounce.** `cmp_clk` couples 0.50 fF to the top plate and 0.17 fF to `ua[0]` (0.02 LSB, the
same at every strobe: an offset). The strobe step on the top plate (-1.7 mV) and on VCM (-0.5 mV) is the
comparator's kickback, schematic and post-layout alike (`investigations/strobe_kick_tt_sar8.py`). With VGND as a
resistor network, the VREFP error at the strobe changes by 0.01 mV and the DC test shifts by an offset of -0.08 LSB:
nothing measurable at the strobe. The TT power grid beyond the tile's stripes is not modelled.

## Limitations

- **Calibration required.** Uncalibrated, the post-layout code error is 1 to 2 LSB at the bottom of the range (s4's
  2 LSB holds at every point run); a user has to calibrate (datasheet: two inputs at codes 17 and 240, averaged
  codes or code transitions with no code at 0 or 255, the correction formula). The specs do not cover capacitor
  mismatch, threshold variation below s17's resolution, or the accuracy of the bench's own calibration points.
- **Post-layout corners: 5 of 9.** The post-layout DC and VREFP tests ran at tt 27 C and ss / ff x -40 / 125 C, not at
  tt -40 / 125 C or ss / ff 27 C (each takes 1.5 to 10 h on the extracted tile); the full post-layout ramp ran at
  tt 27 C only. The corner runs predate the current testbenches (the same circuit; the tt 27 C rerun on the C
  extraction reproduced its phase-2 values) and ran without `maxstep`, which moves s3 by about 0.01 LSB (at tt 27 C on
  the RC extraction calerr 0.174 without it, 0.185 with it).
- **DC accuracy depends on the pin.** The pedestal and the comparator's in-situ threshold depend on the impedance at
  `ua[2]` and `ua[0]`, which TT only bounds (< 500 Ohm, < 5 pF): calibrate with the real source.
- **First conversion after reset**: its code is not specified (discard it), and its pin kick is the largest.
- **No mismatch in any tile simulation**: DNL / INL are for nominal capacitors (the C-DAC's mismatch results are the
  package's).
- **Monitors on `uio_out`.** `sample` and `cmp` toggle at the clock rate next to the analog pins; they are there for
  bring-up, and a bitstream-side switch was left out to keep the glue combinational.
- **The diode model is a choice.** `DIODE_HDR` sets the antenna diodes' series resistance to 0 (forward currents above
  ~10 uA are not limited by it; none flows here). Undine's own recommendation is the PDK model with a smaller
  `maxstep`; the tt 27 C post-layout runs use `maxstep 0.05n` as well.
- **Layout-only package copies.** Placing a package macro copied it, with the cells under it, into this library so
  that `tt_sar8.oas` is self-contained (`ana_cdac8`, `ana_comp_strongarm`, `dig_sar_ctrl` and about 90 standard-cell,
  PCell-variant and via cells: 92 of the library's 104 folders). They are generated, never edited here.
  `python -m kit.tt libs/soc_tt_sar/tile.yaml mirrors` XORs the package copies against the locked packages (88
  copies, 0 differences); refresh
  them (place again) if a package update ever changes a macro layout (0.3.0 did not).
- **Local precheck tools are not TT CI's.** The local precheck runs KLayout 0.30.12 and Magic 8.3.678 from the
  undine-eda image; TT's `precheck` job uses tt-support-tools' nix shell (KLayout 0.30.4, Magic 8.3.568).
  `precheck/versions.txt` says so; the GitHub `gds` workflow after pushing is the authoritative run.

## Files

- `<cell>/<cell>.sch`, `.sym`, `.intent.yaml` for each cell; `tt_sar8_glue/tt_sar8_glue.oas` (the hardened glue),
  `sar_decap/sar_decap.oas`, `tt_sar8/tt_sar8.oas`, and the layout-only package and PDK copies they place.
- `tile.yaml`: the library's parameter file for `kit.tt`; its hooks: `assemble.py` (the tile's placement and routes),
  `blocks.py` (`sar_decap`'s layout), `cells.py` (every schematic, symbol, intent seed and testbench here:
  `kpy libs/soc_tt_sar/cells.py [--check] [--cells glue,decap,top,tb]`), `benches.py` (the N-bit ADC benches).
- `info.md`: the datasheet (the TT repository's `docs/info.md`); the pin table is `kit.tt gen`'s block.
- `tb_tt_sar8_kit_{supply,ena,pins}`: the kit's generic tile benches (`kit.tt gen`, kit-owned: hashes in
  `.kit-hashes.json`).
- `docs/tt_sar8_layout.png`, `docs/sar_decap_layout.png` (`kit/tools/render_layout_png.py`).
- `flows/tt_sar8_glue.yaml` (its `head` and `pins` blocks are `kit.tt gen`'s), `flows/tt_sar8_glue.pins.cfg`
  (kit-owned): the glue's LibreLane flow.
- Build path: `kit.tt` (`python -m kit.tt libs/soc_tt_sar/tile.yaml feasibility | gen | sim-plan | prepare | finish
  | mirrors | png`, kit/tt/README.md). `finish` needs tt_sar8's top instances bound to the schematic (the phase-2
  build placed them unnamed): changeset cs-ea795a (applied, 3deaff9) names them, geometry unchanged. The phase-2 scripts `scripts/build_tt_sar8.py`, `scripts/build_sar_decap.py`,
  `scripts/check_mirrors_tt_sar8.py` and `scripts/tt_sar8_docs/` were deleted at the switch (the datasheet moved
  here as `info.md`); they are in git history before it. The retired phase-1 generator `scripts/gen_tt_sar8_cells.py`
  was deleted in P2c, once its last two importers read `cells.py` instead (same values and measure lines).
- `repo.md`: the tile's own notes for the TT repository (local precheck vs TT's CI, bundle vs repository, how to
  submit); `kit.tt ... repo` appends them to the generated `tapeout/tt_um_kadomoto_sar8/README.md` on every rebuild.
- `investigations/floorplan_tt_sar8.py` (the 1x2 floorplan study; its placement and route plan are `assemble.py`'s;
  it reads `sar_decap`'s geometry from `cells.py`), `investigations/residue_tt_sar8.py` (`--meas` takes the bench's
  measure lines from `cells.py`), `investigations/strobe_kick_tt_sar8.py`, `investigations/tt_sar8_review/`: the
  floorplan study, the s3 attribution and the review's experiments (evidence of a decision, not run by any build).
- Outputs, not committed: `tapeout/tt_um_kadomoto_sar8/` (the TT repository, with `precheck/`), Undine's bundle under
  `tapeout/tt-sky130-analog/`, the build's working evidence under `tapeout/ttlib/`; the committed extracts are in
  `evidence/soc_tt_sar/`.

## To derive, change ...

- **Another converter on the same package cells**: the DC test vectors and calibration codes (`DC_CODES`,
  `CAL_CODES`), the clock (`T_CLK`, `clock_hz`), the pin map (`PARAMS`, the glue's ports and `pins.cfg`), the specs in
  `top_intent()`. The pin model, `tb_common` and the calibrated / sampling measures carry over unchanged; keep the
  uncalibrated guard specs (s4, s18, s19) and a decision-consistency spec (s17) beside any calibrated one.
- **A different resolution** (e.g. 10 bit): a new C-DAC (design work: `ana_cdac8` is 8 bit), `dig_sar_ctrl` re-hardened
  with `N` (a `macros:` entry with `from:` and `params:`), the glue's code outputs, and the floorplan (a 2x2 tile).
- **An own analog helper cell**: copy `blocks.py`'s `build_sar_decap` pattern (PCells through the tools, a geometry
  table at the top, LU.2 taps, capm.2b plate spacing, nfet W binning, routes ending on solid pin points), not the cell.
- **The tile**: `top_module`, `tiles`, `info` texts and `signoff.allow` in `tile.yaml`;
  never rename cells for the export.
