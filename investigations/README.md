# investigations/

**Evidence of a decision, not run by the kit.** Each file here was written once to answer one question during the
design of the three examples: why a spec missed, whether a floorplan fits, whether a checker is right. The answer
went into a library README, `docs/history/` or an Undine pull request. The kit (`kit/`) never calls these files and
no build depends on them. They are kept so that a reader can check how a conclusion was reached, and as worked
examples of attribution work for a derived design.

Many of them read Undine job folders (`runs/<job id>/`), which a clone does not have. Read them for the method; to
rerun one, point it at your own runs.

| File | Question | Answer, and where it is written up | Example |
|---|---|---|---|
| `residue_tt_sar8.py` | How large is the SAR's analog conversion error before the comparator, per input, from a `tb_tt_sar8_dc` run (`--meas`: ngspice evaluates the testbench's own s3 `.meas` lines on any run's raw file)? | The post-layout s3 shortfall is mostly `ana_cdac8`'s own top-plate parasitic, a gain error; this led to the s3 re-spec as the error after a two-point calibration (`libs/soc_tt_sar/README.md`, `docs/history/soc_tt_sar.md`) | A |
| `strobe_kick_tt_sar8.py` | How far do the C-DAC top plate and VCM step at each comparator strobe (kickback) in a `tb_tt_sar8_dc` run? | The top plate steps by about -1.7 mV and VCM by about -0.5 mV per strobe, schematic and post-layout alike: the comparator's kickback, which the layout barely changes (`libs/soc_tt_sar/README.md`, "cmp_clk coupling onto VCM and TOP") | A |
| `tt_sar8_review/` | Phase-2 review experiments on the SAR, ngspice run by hand on Undine's netlists: `attrib.sh` / `attrib2.sh` (E1-E3: the top-plate capacitance added to the schematic, or removed from the extraction, with two solver variants), `dio_exp.sh` and `diot.cir` (X4 / X9: why a post-layout DC run stopped at 5.25 us, with other diode models), `check_specs_schematic.json` (the schematic spec results at that time), each experiment's `measures.txt` / `done.txt` | E1-E3: the C-DAC's own top-plate parasitic explains most of the post-layout gain error. X4 / X9: the stop ("timestep too small") comes with the real junction diodes, the PDK model stops at the same instant while the capacitor stand-in runs through; every post-layout DC run since limits the time step to 0.05 ns (`libs/soc_tt_sar/README.md`, `docs/history/soc_tt_sar.md`). Copied from the ignored `tapeout/ttlib/soc_tt_sar-tt_sar8/review/`, which the README cites | A |
| `floorplan_tt_sar8.py` | Does the SAR fit a 1x2 tile (placement, area budget, pin sides, TT pins, a global route plan checked against the macros' real metal, channel use)? | Yes: 71 % of the die, the busiest channel 26 %; its placement and route plan are `libs/soc_tt_sar/assemble.py`'s (`libs/soc_tt_sar/README.md`, "1x2, not 2x2") | A |
| `floorplan_tt_pll.py` | Does the PLL fit a 1x2 tile, and where do its blocks go (phase-1 floorplan study, with a PNG)? | No: superseded by the 2x2 phase-2 layout (`libs/soc_tt_pll/README.md`) | B |
| `tt_pll_flush_skew.tcl` | OpenSTA: when does the flush edge arrive at `ref_pfd` and `fb_pfd` in the hardened glue (ss / tt / ff with SPEF)? | `fb_pfd` arrives 9-24 ps before `ref_pfd`, well inside the +-400 ps window the transistor-level bench covers (`libs/soc_tt_pll/README.md`, "The flush skew in the hardened glue") | B |
| `cf_edge_xor.py` | KLayout re-run of Undine's ChipFoundry edge XOR, with and without the via-erase patch: are the 3,984 via4 differences real? | No: Undine's edge erase left the via4 contacts that Magic's erase removes; 0 differences with the patched boxes, and cf-precheck's own XOR passes. Fixed upstream in Undine #52 (`_CF_MAGIC_ERASE`) (`libs/soc_cf_mcu/README.md`) | C |
| `cf_pdk_stdcell_xor.py` | Do the standard cells embedded in the wrapper GDS (PDK `8afc8346`) differ from the precheck PDK's in any geometry the design uses? | 5 of 446 cells differ, only in tiny areas of non-mask or marker layers; both DRC decks pass the GDS (`libs/soc_cf_mcu/README.md`, "PDK versions") | C |

Notes:

- `floorplan_tt_sar8.py` (moved here from `scripts/` in P2c) and `residue_tt_sar8.py --meas` take the SAR's
  decap geometry and the DC bench's measure lines from `libs/soc_tt_sar/cells.py`; the phase-1 generator
  `scripts/gen_tt_sar8_cells.py` is deleted. `floorplan_tt_sar8.py` carries its own copy of the three `ttlib`
  helpers it used (`snap`, `Xf`, `cell_pins`) and needs nothing from `scripts/`.
- The usage lines inside the Python and Tcl files still say `scripts/<file>` and a local `run.sh` wrapper: run the
  Python files from the repository root as `python3 investigations/<file>` in Undine's pixi environment (see
  `kit/README.md`), and the Tcl file with OpenSTA inside the LibreLane container.
- The shell scripts in `tt_sar8_review/` (`attrib.sh`, `attrib2.sh`, `dio_exp.sh`) are a record, not runnable as
  shipped: they `cd` into the reviewer's own scratch folder and read netlists from specific `runs/<job id>/`
  folders. To repeat an experiment, export the netlists of your own run and edit the paths at the top of the
  script; `diot.cir` loads the PDK's ngspice library as `sky130A/libs.tech/ngspice/sky130.lib.spice` (the reviewer's
  absolute path replaced): point it at your own sky130A.
- Job ids appear only here, in `evidence/` and in `docs/history/` (decision D6). Every job id in this folder names a
  run that is not shipped; the write-up it supports says what the run showed.
