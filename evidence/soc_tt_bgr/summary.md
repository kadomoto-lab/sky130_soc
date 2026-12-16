# soc_tt_bgr: key numbers

Each row names the file in this folder that holds it. Design: plan 05 V3, a 1x2 TT analog tile derived from the
template docs (`tt_um_kadomoto_bgr`). Schematic campaign: 2026-12-15 on changeset cs-2a2147 (applied as ed35ab3).
TT precheck fix: changeset cs-f8b892, applied as b3b724f. Finish, sign-off, precheck and post-layout on that applied
design: 2026-12-16 (P3b stage 3).

Undine commit: not stated. The server (pid 2101730, port 8710, sky130A@8afc8346a57f, ngspice-47) runs from a source
export without .git, and no commit of the undine-eda clone on this host has the same files (checked by blob hash of
five server files). The jobs below identify the runs.

| number | value | source |
|---|---|---|
| DRC (4 KLayout decks, Magic) / antenna | 0 / 0, fresh | signoff.md |
| KLayout LVS, no waiver | Match: 84 nets ok, 24 MatchWithWarning | signoff.md, lvs.out.tail |
| Netgen LVS | Circuits match uniquely, 142 devices, 86 nets | signoff.md, lvs.out.tail |
| tt_connectivity | ok, 0 errors, 0 warnings, 373 labels, 31 top nets, no ties | signoff.md |
| TT checks | pass; accepted cellnames (>32-character PDK device names), tt_verilog manual | signoff.md |
| export XOR, applied tt_bgr against its export | empty on every layer | signoff.md |
| TT precheck | 19 / 19, documentation check passed | precheck.md |
| tile specs, schematic, tt / ss / ff x -40 / 27 / 125 C | 19 / 19 (cell, spec) met, 153 / 153 (point, spec) rows | specs-schematic.csv |
| VOUT at the pad (s1), schematic | 1.1497 V tt 27 C; worst 1.14161 V (ff 125 C); window 1.12 .. 1.18 V | specs-schematic.csv |
| tempco (s2), schematic | 12.81 ppm/C tt, worst 24.55 ppm/C (ss); limit 60 | specs-schematic.csv |
| tile specs, post-layout tt 27 C (whole tile extracted, mode c) | 13 / 13 met | specs-postlayout.csv |
| VOUT at the pad (s1), post-layout tt 27 C | 1.14981 V (schematic 1.1497 V, +0.1 mV) | specs-postlayout.csv |
| tempco (s2) / line regulation (s3), post-layout tt | 13.18 ppm/C (schematic 12.81) / 1.35 mV/V (1.375) | specs-postlayout.csv |
| VDPWR current running (s_kit_idd), post-layout tt 27 C | 148.0 uA (schematic 181.4 uA; limit 300; cause below) | specs-postlayout.csv |
| VDPWR current, buffer off (s8) / ena low (s_kit_idd_off), post-layout | 35.36 / 34.05 uA (schematic 35.38 / 34.05) | specs-postlayout.csv |
| mux drop pin - pad, 1 MOhm (s11), post-layout | 0.57 mV (schematic 0.58) | specs-postlayout.csv |

## Decisions and workarounds

- **c9, accepted (decision F3, option a).** Disabling the tile (ena low or ui_in[0] = 1) cuts only the buffer's bias:
  the buffer (bgr_vbuf = ana_vbuf), unbiased, still holds ua[0] at about 1.1 .. 1.35 V (1.303 V post-layout tt 27 C,
  20 us after buf_off, tb_tt_bgr_en `v_off`, job 20261216-194030-001a). **ua[0] is not released when disabled; read
  the state on uo_out[0]** (1 = buffer on) and uo_out[1]. The datasheet (libs/soc_tt_bgr/info.md, "How to test" and
  the ui_in[0] pin text) says so. No redesign: releasing the pin would need a supply switch for the buffer.
- **bgr_core: ana_bgr's CC orientation, until sky130_ip fixes ana_bgr.** sky130_ana_ip 0.3.0's ana_bgr draws its
  Miller cap CC with the MIM plates the other way round from its schematic: Magic + Netgen LVS fails on ana_bgr
  alone (job 20261215-003721-0076) and on the tile (cs-955ad3, job 20261215-010435-0075). The tile places
  `bgr_core`: ana_bgr's layout flattened, with ana_bgr's schematic and CC turned 180 degrees (c0 vg, c1 VDD).
  bgr_core alone then matches (Netgen 20261215-013311-0001), so does the tile (20261215-012906-0023 and every run
  since, the sign-off 20261216-193832-0073 included). The circuit is the same capacitor. Once sky130_ip fixes ana_bgr:
  place ana_bgr again, delete bgr_core.
- **bgr_core / bgr_vbuf: psdm off the gate contacts (MR_licon.SP.6), until sky130_ip fixes ana_bgr and ana_vbuf.**
  TT's precheck deck (sky130A 0536d02d) forbids psdm over poly contacts; Undine's does not, so the first finish
  (cs-2a2147 alone, 2026-12-16 16:49) passed the suite and failed TT's KLayout FEOL with 467 violations, 18 / 19.
  blocks.py `PSDM_SPLIT` changes four psdm boxes (bgr_core split around its two contact rows, bgr_vbuf = ana_vbuf
  flattened with its two boxes moved up 0.34 um); every other layer stays XOR-equal to the package (checked in
  `copy_gds`). bgr_vbuf's schematic and symbol are ana_vbuf's unchanged. Changeset cs-f8b892, applied as b3b724f;
  precheck now 19 / 19. The post-layout numbers before the fix (ed35ab3), on cs-f8b892 before the apply and on the
  applied design are identical to the last digit (specs-postlayout.csv), so the change is electrically neutral.

## Running current: schematic 181.4 uA, layout 148.0 uA (explained)

The running supply current is 18 % lower post-layout than in the schematic at tt 27 C (148.0 against 181.4 uA; the
schematic steady state in tb_tt_bgr_en is also 181.4 uA, job 20261216-171043-000e), on every layout. The off
current (bandgap + bias generator) agrees to 0.05 %, so the difference is in the buffer.

Cause: ana_vbuf's schematic (bgr_vbuf's too) draws wide single devices, its layout draws them as fingers of the same
total width (M7 W=80 against 10 x W=8, M6 4 x W=60 against 12 x W=20, M1..M4 W=24 against 4 x W=6, M5 W=16 against
2 x W=8). sky130's MOSFET models are binned by W, so the two are not the same device model. Above all the class-A
sink M7 is an exact 10:1 mirror of M8 (W=8) only in the layout. Check (hand ngspice runs of job
20261216-171043-000e's netlist, schematic otherwise unchanged, 2026-12-16):

| buffer devices in the netlist | idd_on (running) | idd_off | v_on |
|---|---|---|---|
| as in the schematic | 181.383 uA | 35.378 uA | 1.14970 V |
| M7 as 10 x W=8 only | 151.153 uA | 35.354 uA | 1.15005 V |
| all seven as the layout's fingers | **148.044 uA** | 35.370 uA | 1.14981 V |

The fingered schematic gives the post-layout values to the last digit (148.044 uA, 1.14981 V), so the difference is
device modelling in the package schematic, not the layout (no parasitic resistance in mode c). The layout's
148 uA is the better figure; the schematic campaign's s_kit_idd values (specs-schematic.csv, all corners) overstate
the running current, on the safe side of the 300 uA limit. The package's ana_vbuf ("quiescent
~160 uA") has the same schematic; reported for sky130_ip.

## Derive timing (plan 05 V3)

- new-tile (2026-12-15 00:23:23) to the first open changeset (cs-955ad3): 41 min 08 s.
- **new-tile to the changeset to apply (cs-2a2147, prepare done 01:28:57): 1 h 05 min (1 h 05 min 34 s).**
- Earlier, a pre-restart attempt on 2026-12-14 took about 20 min more and is not counted.
- Precheck fix (2026-12-16): first finish 22.3 s (16:49:17, exit 2 at precheck); diagnosis and fix until cs-f8b892
  opened 16:56:36 (about 7 min); after the apply, finish 34.9 s (19:38, exit 0, precheck 19 / 19); extraction mode c
  and post-layout pass 3 (8 check_specs calls in parallel) 19:40:20 .. 19:40:54.

## Jobs

| what | job |
|---|---|
| finish suite (8 entries) | 20261216-193832-000f .. -0073 (signoff.md) |
| export | tt_um_kadomoto_bgr-20261216-193839 |
| extraction mode c, applied design | 20261216-194020-000d |
| post-layout check_specs, applied design | 20261216-194027-000c .. -194032-001d (specs-postlayout.csv) |
| post-layout check_specs, cs-f8b892 before the apply (extraction 20261216-170734-000a) | 20261216-170742-0007 .. -170746-002c (specs-postlayout.csv) |
| first finish, cs-2a2147 alone (suite / export) | 20261216-164918-0001 .. -007a / tt_um_kadomoto_bgr-20261216-164923 |
| cs-f8b892 run_checks before the apply | 20261216-170607-000c .. -170608-002e |
| schematic campaign (pass 2) | 20261215-013023-0005 .. -013110-000a (specs-schematic.csv) |
