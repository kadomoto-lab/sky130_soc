## How it works

An 8-bit charge-redistribution SAR ADC converting at 1 MS/s with a 10 MHz clock.

- A binary-weighted MIM C-DAC (`ana_cdac8`, 5.1 pF top plate) samples VIN (`ua[2]`) on its top plate through a
  bootstrapped switch for 2 clock cycles, with the bottom plates at mid-scale.
- A StrongARM comparator (`ana_comp_strongarm`) compares the top plate with VCM (`ua[0]`) on each falling clock edge.
- The SAR logic (`dig_sar_ctrl`) decides 8 bits MSB first, switching the bottom plates between VREFP (`ua[1]`) and
  VGND, and presents the code on `uo_out[7:0]` with `done` on the 10th rising edge. With `ui_in[0]` held high it
  converts continuously.
- VREFP and VCM each have an on-chip decoupling capacitor of nMOS gate capacitance under MIM: 11.9 pF at 1.8 V
  (VREFP) and 11.5 pF at 0.9 V (VCM).

The output code is plain binary: VIN = (code + 0.5) x VREFP / 256, LSB = 7.03 mV for VREFP = 1.8 V.

![layout](tt_sar8_layout.png)

## How to test

1. Apply VREFP = 1.8 V to `ua[1]` and VCM = 0.9 V (VREFP / 2) to `ua[0]` from low-impedance sources, each decoupled
   with 100 nF or more at the board. Apply the input (0 .. VREFP) to `ua[2]`.
2. Run the clock at 10 MHz (1 MS/s). Lower clock rates also work.
3. Release `rst_n`, then hold `ui_in[0]` (start) high: the ADC converts continuously. `uio_out[0]` (done) pulses
   at the end of each conversion; read `uo_out[7:0]` on its rising edge. `uio_out[1]` is busy, `uio_out[2]` is the
   sampling phase, `uio_out[3]` the comparator decision (for bring-up).
4. Discard the first code after reset: the first sample starts from code 0x00, and its kick drives the `ua[2]` pin
   down to about -0.7 V (see External hardware).
5. Calibrate offset and gain before using the codes (see Calibration below). The tile is specified after this
   two-point calibration; uncalibrated it is a 2 LSB converter.

## Calibration (required)

Uncalibrated, the simulated DC error is up to 2 LSB at the bottom of the range post-layout: a gain error of
+0.65 .. +0.74 % (most of it the C-DAC's own top-plate parasitic, pivoting at mid-scale) plus an offset from the
sampling pedestal and the comparator's threshold (about 0.4 LSB). Offset and gain both depend on the source
impedance at `ua[2]` and `ua[0]`: across the source models simulated, the gain moved by 0.1 .. 0.2 % and the
comparator's threshold between +2.0 and +3.8 mV (a few tenths of an LSB of offset). So they are taken out on the
bench, with the source you measure with:

1. Set up as above (same VREFP, VCM, clock, source and cabling as in use). Use two inputs well inside the range:
   V_lo = 17.5 x VREFP / 256 (123.0 mV for VREFP = 1.8 V, the centre of code 17) and V_hi = 240.5 x VREFP / 256
   (1.6910 V, code 240). Measure both, and VREFP, with a DMM. Do not calibrate at the very ends: post-layout the
   input at code 2 reads code 0 or 1 (its error is about -1.4 LSB with the threshold), so averaged codes near 0 or 255 are
   clipped and bias the result.
2. At each input take the mean code with sub-LSB resolution: average at least 1000 conversions with about 0.5 LSB
   rms or more of noise, or a triangular dither of 1 .. 4 LSB peak to peak, on the input; check that none of the
   conversions reads 0 or 255. With a quiet source, step the input in 0.1 LSB steps instead and find the input V
   where the code toggles half of the time between k - 1 and k (k = 17 at the bottom, k = 240 at the top), and use
   that V with m = k - 0.5. A single conversion is not enough: its rounding would tilt the correction by up to
   0.5 LSB.
3. With x = V / LSB - 0.5 (LSB = VREFP / 256; the ideal mean code at input V) and m the mean codes:
   gain g = (m_hi - m_lo) / (x_hi - x_lo), offset o = m_lo - g x x_lo.
4. Correct every code: x_est = (code - o) / g, i.e. VIN = (x_est + 0.5) x LSB (round x_est for an 8-bit code).
   Expected in simulation at tt 27 C, post-layout: g = 1.006, and o = -1.0 .. -1.3 LSB (an analog offset of
   -0.93 LSB plus the comparator's threshold, which the post-layout codes only bracket between 0.1 and 0.4 LSB).
   In the schematic: g = 1.0003 and o = -0.52 LSB (-0.08 LSB analog plus a threshold of 0.43 .. 0.46 LSB).
5. Redo it when the source, VREFP, VCM, the clock or the temperature change notably: over the simulated corners the
   gain moves by about 0.1 %, and the offset moves with the pin impedance.

What is left after the calibration (simulated, nominal capacitors): an analog error of at most 0.17 LSB at tt 27 C
and 0.13 .. 0.20 LSB at the ss / ff, -40 / 125 C corners post-layout, over the whole range (the inputs at codes 2
and 253, outside the calibration points, included); 0.04 LSB in the schematic at tt 27 C and at most 0.08 LSB over
its 9 corners. It is the C-DAC's extracted bit weights, and the tile's spec bounds it at 0.5 LSB. On top of it come
the comparator threshold's variation from one decision to the next (at least 0.02 .. 0.04 LSB in the simulations,
bounded at 0.25 LSB by the spec), the C-DAC's capacitor mismatch (not simulated here: see the `ana_cdac8` package
results), and the code's own 0.5 LSB rounding.

Simulated performance (tt corner, 27 C, with the TT analog pin model of 500 Ohm and 5 pF):

| | schematic | post-layout (C extracted) |
|---|---|---|
| conversion time | 1.000 us | 1.000 us |
| DC error after the two-point calibration (analog, spec <= 0.5 LSB) | 0.04 LSB (<= 0.08 LSB over the corners) | 0.17 LSB (0.13 .. 0.20 LSB at ss / ff, -40 / 125 C) |
| DC code error, uncalibrated (8 test codes; <= 2 LSB over corners) | 1 LSB | 1 .. 2 LSB (code 2 sits on the 2-code boundary) |
| gain error, uncalibrated | +0.04 % | +0.68 % (+0.65 .. +0.74 % at the corners) |
| DNL, codes 124 .. 132 (0.25 LSB steps) | within +-0.25 LSB | within +-0.25 LSB, no missing code |
| INL estimate (8 single quantised codes, end-point line) | 0.61 LSB | 0.5 .. 1.0 LSB (mostly quantisation; analog residual above) |
| VDPWR current | 23.4 uA | 35.8 uA |
| VREFP current | 5.06 uA | 5.93 uA (9.7 uA at ff 125 C) |

## External hardware

- A 1.8 V reference for VREFP and a 0.9 V buffer (or divider with a buffer) for VCM.
- A signal source for VIN with low output impedance (an op-amp buffer). At the start of each sample the C-DAC's
  5.1 pF and the bootstrap circuit draw their charge through the TT analog mux, and the tile-side `ua[2]` pin dips
  for a few ns: 230 .. 490 mV below the source, to about -0.1 V at worst (-0.25 V at ss -40 C) in normal operation.
  The first conversion after every reset starts from code 0x00 and the pin goes down to -0.70 V (-0.82 V at
  ss -40 C) for a few ns, which briefly forward-biases the junctions on the pin (the sampling switch and the TT mux),
  current-limited by the mux's ~500 Ohm. Keep the source able to sink that pulse, and discard that code.
- A logic analyzer or microcontroller to capture `uo_out` on `done`.

## Pins

<!-- BEGIN kit block tt-pins: generated by kit.tt gen from libs/soc_tt_sar/tile.yaml, do not edit (kit sha256 6600cb185995a675) -->
| Pin | Net | Description |
|---|---|---|
| `ui_in[0]` | `start` | start (gated by ena; hold high for continuous conversion) |
| `uo_out[0]` | `code[0]` | code bit 0 |
| `uo_out[1]` | `code[1]` | code bit 1 |
| `uo_out[2]` | `code[2]` | code bit 2 |
| `uo_out[3]` | `code[3]` | code bit 3 |
| `uo_out[4]` | `code[4]` | code bit 4 |
| `uo_out[5]` | `code[5]` | code bit 5 |
| `uo_out[6]` | `code[6]` | code bit 6 |
| `uo_out[7]` | `code[7]` | code bit 7 |
| `uio[0]` | `done` | done (output) |
| `uio[1]` | `busy` | busy (output) |
| `uio[2]` | `sample` | sample (output) |
| `uio[3]` | `cmp` | cmp: comparator decision (output) |
| `uio[4]` | tied low | |
| `uio[5]` | tied low | |
| `uio[6]` | tied low | |
| `uio[7]` | tied low | |
| `ua[0]` | `vcm` | VCM: 0.9 V (VREFP / 2) from off-chip |
| `ua[1]` | `vrefp` | VREFP: 1.8 V reference from off-chip |
| `ua[2]` | `vin` | VIN: 0 .. VREFP |
<!-- END kit block tt-pins -->
