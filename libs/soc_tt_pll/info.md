## How it works

An integer-N charge-pump PLL that multiplies the Tiny Tapeout clock by 16, 24 or 32. With `clk` = 8.75 MHz and the
default setting it locks a ring VCO to 140 MHz: in 9.7 us at tt 27 C and within 14.4 us over every corner and
-40 .. 125 C (post-layout simulation, frequency within 0.01 %).

- `clk` is the reference (REF). It reaches a tri-state phase-frequency detector (`ana_pfd`) through a glitch-free
  clock gate.
- The PFD drives a charge pump (`pll_cp`, the package's `ana_cp` with one implant box split; 16.6 uA at tt 27 C,
  biased by `ana_ibias_bmr`) into a third-order passive loop filter: C1 = 91 pF (nMOS gate capacitance under MIM) in
  series with R1 = 11 kOhm, C2 = 2.3 pF, and R3 = 7 kOhm with C3 = 0.49 pF.
- The filter output VCTRL tunes a current-starved ring VCO (`ana_vco_cs`, about 270 MHz/V around 0.9 V after layout).
- A digital glue macro (`tt_pll_glue`, hardened with LibreLane) divides the VCO by 8 (dclk). The divider
  `dig_clk_div` then divides dclk by `div`, so the feedback runs at VCO / (8 x div).
- The glue also contains:
  - a lock detector (256 REF cycles per window, +-0.4 %);
  - the VCO / 8 and VCO / 64 monitors;
  - a paired-edge stop and a PFD flush. When the loop opens they leave the PFD with UP = DN = 0, from any state.
- A T-switch of three transmission gates connects the filter's C1 node (VZ) to `ua[0]`. It is closed only when
  `ui_in[1]` = 1. When it is open, its middle node is held at VGND, so a voltage on the pin cannot leak into the
  filter.

![layout](tt_pll_layout.png)

The tile is 2x2 (334.88 x 225.76 um). From left to right: the glue under its TT pins, `dig_clk_div` below it, the
VDPWR / VGND met4 stripes, then the analog block. In the analog block the filter sits at the bottom right and the
PFD, CP, bias and VCO above it. VCTRL and VZ are shielded by VGND metal.

## How to test

**Settings**

| input | function |
|---|---|
| `clk` | reference, 6.9 .. 9.5 MHz (8.75 MHz nominal); see the limits below for 9.5 .. 10.6 MHz |
| `rst_n` | pulse it after power-up (it starts the PFD flush, see the open-loop test) |
| `ui_in[0]` | loop_en: 1 closes the loop; 0 opens it (REF and FB stop on paired edges, then the PFD is flushed) |
| `ui_in[1]` | tap: 1 connects VZ to `ua[0]` |
| `ui_in[4:2]` | div: 2, 3, 4 give N = 16, 24, 32. 0 and 1 act as 2, and 5..7 act as 4 |

The supported operating range is N = 16 with `clk` 6.9 .. 9.5 MHz (VCO 110 .. 152 MHz). N = 24 and 32 at 140 MHz
also lock, more slowly (up to 22 us at N = 32 in the cold). Higher N is not selectable: the filter does not have the
margin for it.

**Outputs**

| output | signal |
|---|---|
| `uo_out[0]` | FB at the PFD (VCO / N) |
| `uo_out[1]` | VCO / 8 (17.5 MHz at 140 MHz) |
| `uo_out[2]` | VCO / 64 (2.19 MHz at 140 MHz) |
| `uo_out[3]` | lock |
| `uo_out[4]` | REF at the PFD |
| `uo_out[5]` | run (the loop is closed) |

**Closed loop**

1. Set `clk` = 8.75 MHz, `ui_in` = 0b0000_1001 (loop_en = 1, tap = 0, div = 2), and pulse `rst_n`.
2. Within about 15 us `uo_out[2]` runs at 140 MHz / 64 = 2.1875 MHz. `uo_out[3]` (lock) goes high after two good
   windows of 256 REF cycles (743 REF cycles, 85 us, in the RTL bench).
3. To check the locked frequency, measure `uo_out[2]` with a frequency counter: it must be exactly clk x 16 / 64.
   The REF and FB edges on `uo_out[4]` and `uo_out[0]` show the loop's phase.

With the tap off (`ui_in[1]` = 0), `ua[0]` may float or be held anywhere from 0 to 1.8 V. With the pin at 1.8 V and
125 C, the static phase offset stays at or below 185 ps post-layout (93 ps in the schematic over all five corners and
-40 .. 125 C with the pin at 0 or 1.8 V). With the tap on, the pin loads C1 directly: probe VZ only with a
high-impedance probe.

**Open-loop VCO gain (Kvco)**

1. Hold `ui_in[0]` = 0 and pulse `rst_n` (or take `ui_in[0]` from 1 to 0). Six REF cycles later the glue sends one
   REF and one FB edge together to the PFD, which leaves both pump outputs off from any state. The flush counter
   starts from a reset release or from the loop opening; it has no power-on value, so without one of the two it may
   not fire.
2. Set `ui_in[1]` = 1 and drive `ua[0]` from a low-impedance source at 0.7, 0.9 and 1.1 V. The pin path is about
   500 Ohm, and C1 is 91 pF, so wait at least 5 us at each voltage.
3. Read `uo_out[2]` (VCO / 64). Kvco = 64 x (f(1.1 V) - f(0.7 V)) / 0.4 V. Post-layout simulation gives 271 MHz/V at
   tt 27 C (f = 69.9 / 121.0 / 178.2 MHz), 196 MHz/V at ss -40 C and 309 MHz/V at ff 27 C. VCTRL follows the pin
   within 1 mV.

**Simulated performance**

Schematic: 62 specs, all met; transistor level for the analog parts, the glue and the divider as event-driven
models. Post-layout: the analog block extracted with R and C, the same benches.

| | schematic, worst over tt / ss / ff, -40 / 27 / 125 C | post-layout, worst over 5 corners, -40 / 27 / 125 C | spec |
|---|---|---|---|
| lock: frequency within 0.01 %, `clk` 8.75 MHz | 11.0 us | 14.4 us (sf -40 C); 9.7 us at tt 27 C | |
| lock: frequency within 0.01 %, `clk` 6.9 / 9.5 MHz | 11.4 / 11.4 us | 13.0 / 15.2 us | |
| lock: VCTRL within 5 mV, 8.75 MHz | 8.2 us | 9.8 us | 10 us |
| frequency error when locked (at 20 us) | 2.2e-5 | 3.9e-5 | 1e-4 |
| VCTRL ripple, peak to peak | 0.35 mV (0.48 mV with the bias 20 % high) | 0.83 mV | 5 mV |
| static phase offset | 93 ps | 204 ps | 500 ps |
| Kvco through ua[0], 0.7 .. 1.1 V (tt 27 C) | 322 MHz/V | 271 MHz/V (196 .. 309 over corners) | 200 .. 450 MHz/V |

The loop also locks at N = 24 and 32 (N = 32: 0.01 % within 21.5 us post-layout at ss -40 C), with the bias current
20 % low or high, and with the filter's R +-20 % and C +-10 % (schematic; the slowest stack, N = 32 at ss -40 C with
the bias 20 % low and R x 0.8 / C x 0.9, reaches 0.01 % after 22.8 us).

**Limits**

- **Lock time in the cold.** The acquisition charges C1 (91 pF) to VCTRL = 1.1 .. 1.26 V with a charge-pump current
  of about 13.7 uA at -40 C, which takes at least 8 us. Post-layout the frequency is within 0.01 % after up to
  14.4 us (8.75 MHz) or 15.2 us (9.5 MHz) at -40 C; at 27 C and above, within 11.5 us.
- **`clk` above 9.5 MHz.** At 10.6 MHz (VCO 169.6 MHz) the loop locks at every corner except ss -40 C, where it
  reaches 0.01 % only after 20 .. 25 us (VCTRL 1.27 V). The charge pump is not the limit (its UP current at 1.4 V is
  within 0.3 % of its 0.9 V value at ss -40 C); the slow corner of the extracted VCO needs that high a VCTRL.
- The lock detector needs at least two windows of 256 REF cycles (about 60 us), so in practice `uo_out[3]` rises long
  after the loop has settled.

## External hardware

None for closed-loop operation: a frequency counter or logic analyser on `uo_out[2]` (VCO / 64) and `uo_out[3]`
(lock). For the open-loop Kvco measurement, a voltage source on `ua[0]` (0.7 .. 1.1 V).

## Pins

<!-- BEGIN kit block tt-pins: generated by kit.tt gen from libs/soc_tt_pll/tile.yaml, do not edit (kit sha256 b7b3c42e119a84a6) -->
| Pin | Net | Description |
|---|---|---|
| `ui_in[0]` | `loop_en` | loop_en (1: closed loop; 0: open loop, PFD flushed) |
| `ui_in[1]` | `tap` | tap: VZ (loop filter) T-switch to ua[0] |
| `ui_in[2]` | `div[0]` | div[0] |
| `ui_in[3]` | `div[1]` | div[1] |
| `ui_in[4]` | `div[2]` | div[2] (div clamped to 2..4: N = 8 x div) |
| `uo_out[0]` | `fb_pfd` | FB at the PFD |
| `uo_out[1]` | `dclk` | VCO / 8 |
| `uo_out[2]` | `mon64` | VCO / 64 |
| `uo_out[3]` | `lock` | lock |
| `uo_out[4]` | `ref_pfd` | REF at the PFD |
| `uo_out[5]` | `run` | run (loop running) |
| `uo_out[6]` | tied low | |
| `uo_out[7]` | tied low | |
| `uio[0]` | tied low | |
| `uio[1]` | tied low | |
| `uio[2]` | tied low | |
| `uio[3]` | tied low | |
| `uio[4]` | tied low | |
| `uio[5]` | tied low | |
| `uio[6]` | tied low | |
| `uio[7]` | tied low | |
| `ua[0]` | `ua0` | VZ (loop-filter C1 node) through the T-switch when ui_in[1] = 1 |
<!-- END kit block tt-pins -->
