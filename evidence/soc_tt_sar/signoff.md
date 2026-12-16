# soc_tt_sar / tt_sar8: sign-off, TT checks, metal connectivity, export

Source: `scripts/build_tt_sar8.py --steps connect` and then `--steps check,suite,export,precheck --fresh` (rerun after the review fixes) on 2026-12-07, Undine main `ae4d681`,
packages sky130_ana_ip / sky130_dig_ip 0.3.0, PDK sky130A `8afc8346a57f`. Layout sha `437c9fbb10d9` (unchanged since
phase 2). Tools as report.json records them: KLayout 0.30.4, Magic 8.3.678, Netgen 1.5.272.

## Sign-off suite, target tt-sky130-analog (run anew, no reuse: jobs 20261207-233706-*)

| Check | Job | Passed | Fresh | Result |
|---|---|---|---|---|
| KLayout sky130A_mr.drc (256 rules) | -000d | yes | yes | 0 |
| KLayout met_min_ca_density.lydrc | -001a | yes | yes | 0 |
| KLayout pin_label_purposes_overlapping_drawing.rb.drc | -0020 | yes | yes | 0 |
| KLayout zeroarea.rb.drc | -0039 | yes | yes | 0 |
| Magic DRC | -0049 | yes | yes | 0 |
| Magic antenna | -005d | yes | yes | 0 violations (600+ gates analysed) |
| KLayout LVS (sky130.lvs) | -0069 | yes | yes | Match: 1032 nets ok, 10 nets with a warning (dig_sar_ctrl standard-cell internals, the glue's unused conb_1 HI outputs) |
| Magic + Netgen LVS | -007b | yes | yes | Circuits match uniquely: 2055 devices, 1039 nets (lvs.out.tail) |

## TT layout checks (Undine, report.json of the export)

| Check | Status | Detail |
|---|---|---|
| dbu | pass | dbu = 0.001 um |
| cellnames | warn (accepted) | 55 names longer than 32 characters (the PDK PCell / package device sub-cells, sky130_fd_pr__*); 26 sub-cells are named tt_um_kadomoto_sar8__<name> in the GDS |
| origin | pass | bbox 0.0,0.0 to 161.0,225.76 um |
| zero_area, max_metal | pass | |
| tt_top | pass | top_module = 'tt_um_kadomoto_sar8' |
| tt_no_met5, tt_cellnames, tt_layers, tt_pins, tt_power, tt_overlap, tt_analog, tt_urpm | pass | |
| tt_boundary | pass | 161 x 225.76 um, prBoundary 235/4 present |
| tt_metal | warn (accepted) | signal label VREFN of ana_cdac8 at 111.300,113.700 is on the VGND net (VREFN is VGND by design) |
| tt_verilog | manual (accepted) | the bundle's stub declares the ports; TT's precheck checks it (Verilog syntax check, precheck.md) |
| gds_written | pass | top cell tt_um_kadomoto_sar8, XOR-equal to the layout on 38 layers; 26 sub-cells renamed to tt_um_kadomoto_sar8__<name> |

## Metal connectivity (scripts/build_tt_sar8.py --steps connect)

On a copy of the layout with the via3 cuts over capm removed (there via3 is the MIM top-plate contact):
4761 labels probed, 33 top nets, 34 expected connections, 0 errors. Accepted (3, one finding seen three ways): the
C-DAC's VREFN label on the VGND net (`signal label VREFN of ana_cdac8 ... on the VGND net`, the same for
`x_dac@package`, and `x_dac.VREFN reaches top label(s) ['VGND'] it was not routed to`).

## Export

Bundle `tapeout/tt-sky130-analog/tt_um_kadomoto_sar8-20261207-233718` (1307 files with vendor/). The build script
accepted it: no failing check, every warn / manual named in ALLOW with the status and detail ALLOW_DETAIL expects, all 8 sign-off entries passed and fresh. Copied
into `tapeout/tt_um_kadomoto_sar8/` with the template's `.github/workflows/{gds,docs}.yaml`, LICENSE and
`.gitignore` (ttsky-analog-template at kit.env's pinned commit), `docs/info.md` (the datasheet,
scripts/tt_sar8_docs/info.md), `docs/tt_sar8_layout.png`, README.md and `vendor/`.

## Kit finish (P2c, 2026-12-14)

`python -m kit.tt libs/soc_tt_sar/tile.yaml finish --changeset cs-ea795a` after cs-ea795a was applied (3deaff9: the
8 top instances bound to their schematic names, geometry unchanged): tt_connectivity ok (tied `x_dac.VREFN`; one
warning, `x_dio_tap` placed but not in the schematic: the VCM diode row's `tapvpwrvgnd_1`, a physical cell); the TT
layout checks as above (the same 3 accepted: `cellnames`, `tt_metal`, `tt_verilog`); the sign-off suite reused the 8
jobs 20261207-233706-* above, all passed and fresh (`changed: []`: their input layout sha `437c9fbb10d9` is the
current one); export `tapeout/tt-sky130-analog/tt_um_kadomoto_sar8-20261214-190311` (1307 files, report.json layout
sha `437c9fbb10d9`); `repo` rebuilt `tapeout/tt_um_kadomoto_sar8/` (README generated + `libs/soc_tt_sar/repo.md`,
`docs/info.md` from `libs/soc_tt_sar/info.md` with the kit pin table); precheck 19/19 (precheck.md). The new
bundle's GDS, flattened, XORs empty against the 20261207-233718 one on all 38 layers, labels included (the records
are the same multiset, in another order). derive-proof.json `real_finish`.
