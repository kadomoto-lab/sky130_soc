# soc_tt_pll sign-off (P1, 2026-12-07)

Cell `soc_tt_pll/tt_um_kadomoto_pll`, target `tt-sky130-analog`, Undine main ae4d681 (PRs #42..#53 merged),
PDK sky130A@8afc8346a57f. Run with `scripts/build_tt_pll.py --steps connect,check,suite,export --fresh`.
Nothing is waived: the script's `WAIVE` and the KLayout LVS `known_gaps` entry were removed in P1.

## tt_connectivity

`POST l/soc_tt_pll/tapeout/tt_um_kadomoto_pll/connectivity` with the ties by design
(`dig_clk_div.div[3]` .. `dig_clk_div.div[15]`, `ana_tgate.A`, cell.pin form):

| ok | errors | warnings | labels | ground labels | power labels | top nets |
|---|---|---|---|---|---|---|
| true | 0 | 0 | 6206 | 1192 | 1185 | 35 |

The same check without `tied` (`expected_ties` in build_tt_pll.py, since the review fixes) flags exactly the 14 ties
by design and nothing else: div[3] .. div[15] of dig_clk_div and one `A` of ana_tgate at 174.150, 14.120, inside
xtap3's window (tile y 8..17), so xtap1 / xtap2's A are not on VGND. Any other flagged label fails the step.

## TT checks (`tt_check`)

| check | result | accepted because |
|---|---|---|
| cellnames | warn: 41 names over 32 characters, 21 of them renamed by the export | PDK device / via cell names; the #51 export prefixes and shortens them (`renamed_cells` 21) |
| tt_metal | warn: 14 labels on a supply | the 14 labels tied to VGND by design (div[15:3] and the T-switch shunt); the check step accepts it only with exactly 14 |
| tt_verilog | manual | the tile's Verilog is TT's analog stub |
| all others | pass | |

## Suite (`reuse: false`, every job fresh)

| entry | job | result |
|---|---|---|
| KLayout sky130A_mr.drc (256 rules) | 20261207-195728-000e | 0 |
| KLayout met_min_ca_density.lydrc | 20261207-195728-001f | 0 |
| KLayout pin_label_purposes_overlapping_drawing.rb.drc | 20261207-195728-0023 | 0 |
| KLayout zeroarea.rb.drc | 20261207-195728-0034 | 0 |
| Magic DRC (full) | 20261207-195728-004c | 0 |
| Magic antenna | 20261207-195728-0050 | 0 violations |
| KLayout LVS (flat, sky130.lvs) | 20261207-195728-0061 | Match: 2682 nets ok, 47 MatchWithWarning, no waiver |
| Magic + Netgen LVS | 20261207-195729-000e | Circuits match uniquely (5330 devices, 2709 nets) |

The 47 KLayout warnings are ambiguous nets resolved by symmetry, not mismatches: the conb_1 HI outputs, the bmr's
unused NC_XBMR_IOUT_N0 / N1, and internal nodes of standard-cell transistor stacks. Before P1 this entry needed a
`known_gaps` waiver (the bulk pins of the flattened schematic); Undine #52 fixed that, and the same layout now
matches as is. An earlier fresh suite the same day (jobs 20261207-195231-000c .. -0072, before the ua[0] diode
became `diode_2`) gave the same results.

## Export

Undine #51 export: `tapeout/tt-sky130-analog/tt_um_kadomoto_pll-20261207-202710/` (export() now runs connect and
check first; 1307 files, one top cell,
sub-cells prefixed `tt_um_kadomoto_pll__`, `renamed_cells` 21, report clean). `python -m kit.tt
libs/soc_tt_pll/tile.yaml repo` built `tapeout/tt_um_kadomoto_pll/` from it (template d774a89a9a5f), SUBMIT.md in the
bundle. Its sign-off entries are the suite jobs above. The GDS is geometrically identical (KLayout LayoutDiff) to
the first P1 export `-200024`; the bytes differ only in time stamps. Precheck: `precheck.md`.
