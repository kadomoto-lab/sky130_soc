# soc_tt_bgr

A 1.8 V bandgap reference on ua[0]: a Tiny Tapeout 1x2 analog tile, top module `tt_um_kadomoto_bgr`, cell `tt_bgr`.
Started blank (`python -m kit.derive new-tile soc_tt_bgr --blank --no-changeset`), then one block at a time
(docs/derive.md). This is plan 05 V3: a fourth design from the template's documentation.

## Circuit

| Instance | Cell | Does |
|---|---|---|
| `x_bgr` | `bgr_core` (sky130_ana_ip `ana_bgr`, layout flattened with two psdm boxes split, schematic's CC corrected: Known issues) | ~1.15 V bandgap, ~100 kOhm output resistance, no enable |
| `x_aux` | `bgr_aux` (own, hand-drawn in `blocks.py`) | RC filter VREF -> VF (res_xhigh_po 200 kOhm, nMOS gate C ~2 pF); XMS, the buffer's bias switch (gate EN) |
| `x_buf` | `bgr_vbuf` (sky130_ana_ip `ana_vbuf`, schematic unchanged, layout flattened with its two psdm boxes moved: Known issues) | unity-gain buffer VF -> ua[0] |
| `x_bias` | sky130_ana_ip `ana_ibias_bmr` | the buffer's ~8.5 uA bias (IOUT_P0 through XMS into IBIAS) |
| `x_glue` | `tt_bgr_glue` (RTL, LibreLane) | `on = ena & !ui_in[0]`: EN = on; uo_out[0] = on, uo_out[1] = ena & ui_in[0]; ties uo_out[7:2] |

Disabling (ena low or ui_in[0] high) cuts the buffer's bias (VDPWR current under 50 uA, spec s8) but does not
release ua[0]: ana_vbuf's output stage still holds the pin at 1.1 .. 1.35 V into a 1 MOhm meter, also with IBIAS
shorted to VSS. A pull-down (an nMOS on ua[0], tried in a scratch copy) fights its pMOS (about 1100 uA at ff -40 C).
Releasing the pin would need a supply switch for ana_vbuf: the top intent records this as context c9, uo_out[1]
reports the off state. This is accepted as is (decision F3, option a: no redesign); the datasheet (info.md) says to
read the state on uo_out[0], not on ua[0].

## Files

| File | What | Owner |
|---|---|---|
| `tile.yaml` | names, pins, info, blocks, the glue macro, sign-off allows, simulation settings | you |
| `cells.py` | the schematics, symbols and intents of `bgr_core` (ana_bgr's, CC turned over), `bgr_vbuf` (ana_vbuf's), `bgr_aux`, `tt_bgr_glue` (symbol, intent) and `tt_bgr` (top, specs), and the benches `tb_tt_bgr_*`, `tb_bgr_aux*` (kit/schgen.py); run before `gen` | you |
| `blocks.py` | the layouts of `bgr_core` and `bgr_vbuf` (ana_bgr's and ana_vbuf's, flattened, psdm split, XOR-checked, imported) and of `bgr_aux` (the `blocks` hook of prepare) | you |
| `assemble.py` | the tile's layout as literal tool calls (frame, placement, routes, power, tie row) | you |
| `tt_bgr_glue/tt_bgr_glue.sv` | the glue RTL (seeded by gen from kit/tt/glue_template.sv) | you |
| `info.md` | the datasheet; its pin table is a kit block | you (table: the kit) |
| `tb_tt_bgr_kit_*` | the kit's generic benches | the kit (gen) |

Steps:

    python libs/soc_tt_bgr/cells.py                         # schematics, symbols, intents, benches (what is absent)
    python -m kit.tt libs/soc_tt_bgr/tile.yaml feasibility
    python -m kit.tt libs/soc_tt_bgr/tile.yaml gen
    python -m kit.tt libs/soc_tt_bgr/tile.yaml sim-plan     # run its check_specs calls
    python -m kit.tt libs/soc_tt_bgr/tile.yaml prepare --create-library   # one changeset: library, blocks, glue, layout
    # a person applies it in Undine, then
    python -m kit.tt libs/soc_tt_bgr/tile.yaml finish

## Known issues

- `ana_bgr` (sky130_ana_ip 0.3.0) fails Magic + Netgen LVS on its own (jobs: `evidence/soc_tt_bgr/summary.md`): its
  Miller capacitor CC has the MIM plates the other way round from its schematic (layout top plate on `vg`, schematic `c0` on
  VDD). KLayout LVS matches (it does not tell the plates apart). The tile therefore places `bgr_core`: ana_bgr's layout
  flattened (unchanged but for the psdm split below), with ana_bgr's schematic and CC turned over (c0 vg, c1 VDD), the way soc_tt_pll carries
  `pll_cp` (docs/derive.md section 9). The circuit is the same, so ana_bgr's specs and stand-in hold. The fix belongs
  in the package; then place ana_bgr again and delete bgr_core.
- `ana_bgr` and `ana_vbuf` (sky130_ana_ip 0.3.0) fail TT's precheck (KLayout FEOL, MR_licon.SP.6: poly licon and
  psdm must not overlap; TT's sky130A is newer than Undine's, whose sign-off passes them): ana_bgr draws two psdm
  boxes over its pfet rows' gate contacts (462 contacts), ana_vbuf two (overlapping) ones over its output pfets' (40). `bgr_core`
  and `bgr_vbuf` replace those boxes by ones that leave the contact rows out (blocks.py `PSDM_SPLIT`, checked
  XOR-equal to the package on every other layer), as soc_tt_pll's `pll_cp` does for `ana_cp`. bgr_vbuf's schematic
  and symbol are ana_vbuf's unchanged; bgr_vbuf has no specs of its own (ana_vbuf is characterised in sky130_ip; the
  tile's specs cover it in circuit). Delete both copies once the package has the fix.
- Pass 1 of sim-plan cannot use `ana_ibias_bmr_beh`: its unused ideal current outputs (IOUT_N0/N1/P1 are open in this
  tile) leave no DC path and the operating point fails. Use `ana_bgr_beh` alone.
