# soc_tt_bgr sign-off (P3b stage 3, 2026-12-16)

Cell `soc_tt_bgr/tt_bgr`, top module `tt_um_kadomoto_bgr`, target `tt-sky130-analog`, PDK sky130A@8afc8346a57f
(Undine's). The design is the applied one: prepare changeset cs-2a2147 (ed35ab3) plus the precheck fix changeset
cs-f8b892 (bgr_core psdm split, x_buf = bgr_vbuf), applied by a person as commit b3b724f. Run with
`python -m kit.tt libs/soc_tt_bgr/tile.yaml finish` (no `--changeset`), 2026-12-16 19:38, wall 34.9 s, exit 0:
connectivity, TT checks, the suite, the export, the repository and TT's precheck (`precheck.md`) all pass. Nothing is
waived beyond the two `signoff.allow` entries of tile.yaml below.

## tt_connectivity (`connectivity.tied`: none)

| ok | errors | warnings | labels | ground labels | power labels | top nets |
|---|---|---|---|---|---|---|
| true | 0 | 0 | 373 | 96 | 90 | 31 |

## TT checks (`tt_check`)

| check | result | accepted because (tile.yaml `signoff.allow`) |
|---|---|---|
| cellnames | warn: 13 names longer than 32 characters, 9 sub-cells renamed `tt_um_kadomoto_bgr__<name>` | the long names are PDK PCell / package device sub-cells (`sky130_fd_pr__*`) |
| tt_verilog | manual | the analog stub `project.v` is Undine's; TT's precheck checks it (Verilog syntax: pass) |
| tt_metal | pass: 373 labels, 96 ground, 90 power, 31 top nets | |
| all others (dbu, origin, zero_area, max_metal, tt_top, tt_no_met5, tt_boundary 161 x 225.76 um, tt_cellnames, tt_layers, tt_pins, tt_power, tt_overlap, tt_analog, tt_urpm) | pass | |

The other finish output is tool chatter only: Magic's "RLIMIT_NOFILE is above 1024" and "Calma reading is not
undoable", and the LEF read's "Unknown keyword" messages, all inside TT's precheck.

## Suite (every entry passed and fresh)

| entry | job | result |
|---|---|---|
| KLayout sky130A_mr.drc (256 rules) | 20261216-193832-000f | 0 |
| KLayout met_min_ca_density.lydrc | 20261216-193832-0013 | 0 |
| KLayout pin_label_purposes_overlapping_drawing.rb.drc | 20261216-193832-0025 | 0 |
| KLayout zeroarea.rb.drc | 20261216-193832-0032 | 0 |
| Magic DRC (full) | 20261216-193832-0043 | 0 |
| Magic antenna | 20261216-193832-005a | 0 violations |
| KLayout LVS (flat, sky130.lvs) | 20261216-193832-0061 | Match: 84 nets ok, 24 MatchWithWarning, no waiver |
| Magic + Netgen LVS | 20261216-193832-0073 | Circuits match uniquely (142 devices, 86 nets) |

The 24 KLayout warnings are ambiguous nets resolved by symmetry, not mismatches. LVS details: `lvs.out.tail`.

## Export and XOR

- Undine export `tapeout/tt-sky130-analog/tt_um_kadomoto_bgr-20261216-193839/` (1307 files, zip), one top cell
  `tt_um_kadomoto_bgr`, 30 cells (bgr_vbuf is flat: the ana_vbuf copy and its 7 device cells are gone). `kit.tt repo`
  built `tapeout/tt_um_kadomoto_bgr/` from it (ttsky-analog-template d774a89a9a5f, libs/soc_tt_bgr/info.md); the
  repository's GDS is byte-identical to the export's.
- `python -m kit.tt libs/soc_tt_bgr/tile.yaml xor --against <that export's GDS>` on the applied tt_bgr, 2026-12-16
  19:40: **PASS, empty on every layer** (43 layers, labels equal), exit 0.

## Earlier runs (replaced by the above)

- finish on cs-2a2147 alone (ed35ab3), 2026-12-16 16:49, suite 20261216-164918-0001 .. -007a clean, export
  `-164923` XOR-empty, TT precheck 18 / 19 (KLayout FEOL, 467 x MR_licon.SP.6 in the package cells ana_bgr and
  ana_vbuf; `precheck.md`, summary.md).
- cs-f8b892 before the apply: run_checks on bgr_core, bgr_vbuf and tt_bgr (20261216-170607-* / -170608-*, 20 rows ok)
  and the suite on its working copy (Netgen 20261216-170632-0058, KLayout LVS -0043: the same results as
  above).
