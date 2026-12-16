# Deriving a design from a reference project

Draft of the Undine skill reference `references/derive.md`. It lives in sky130_soc until it moves into Undine (U5).

A **reference project** (such as sky130_soc) is a normal Undine project in git whose libraries are finished,
signed-off designs. A new design is a **fork** of it: you change the difference and keep the rest. Nothing is renamed
and nothing is copied by hand: the fork keeps the lock (the same package versions, byte for byte) and the git history,
so `git pull upstream` later brings template fixes in through Undine's merge driver.

Read the reference's README and its `kit/README.md` first. They say which steps are cheap (minutes) and which are not
(simulation: hours).

## 1. Fork, name, set up

The person forks or clones the repository into the projects root. Do this yourself only with their OK.

```sh
git clone https://github.com/<you>/sky130_soc  $UNDINE_ROOT/my_soc
cd $UNDINE_ROOT/my_soc
git remote add upstream https://github.com/kadomoto-lab/sky130_soc   # for `git pull upstream` later
python3 kit/derive.py --project my_soc     # name in project.json, git-setup, pkg sync, then doctor
```

Here and below, `python3` stands for Undine's Python on the server's machine (its pixi environment with Undine's
`server/` and the project on `PYTHONPATH`): the exact command line is in `kit/README.md`, "Running the kit".
`--project` also commits the `project.json` change (`--no-commit` leaves it to you).

Without the kit, the same by hand:

1. Set `"name"` in `project.json` to the folder name. Undine finds a project by its folder but names it from
   `project.json`; a mismatch is silent (changesets, URLs and the audit log use the name).
2. `undine git-setup my_soc`. The merge driver and the textconv are local git config and do not travel with a clone.
   Without them, `open_changeset` is refused with `not_set_up`.
3. `undine pkg sync my_soc`, then `undine lib status my_soc` must be clean. Sync installs exactly what `undine.lock`
   pins; it never resolves again.
4. Optional, for a fresh log: `git rm -q history/*.jsonl` (`derive.py --project my_soc --fresh`). Safe, because every
   layout is saved.

## 2. Doctor before any work

`python3 kit/derive.py doctor` runs six checks and prints the fix for each failure:

| # | Check | Fix it prints |
|---|---|---|
| 1 | the server answers at `UNDINE_URL` with MCP on, serves this projects root, has every tool the kit's steps call, and Undine is at or after `MIN_UNDINE` (`kit/env.py`) | start the server, or update Undine (naming the PR of a missing tool) |
| 2 | folder name == `project.json` name | the `"name"` to set |
| 3 | git repository with `merge.undine.driver` configured | `undine git-setup <project>` |
| 4 | dependencies as locked (`lib status` clean) | `undine pkg sync <project>` |
| 5 | `TAPEOUT_DEPS` (default `~/tapeout-deps`) holds the pinned TT template, tt-support-tools, TT's sky130A (and the Caravel template, mgmt_core_wrapper) | `kit/tools/setup_tapeout_deps.sh [--caravel]` |
| 6 | the EDA tools (ngspice, KLayout, Xschem, Netgen, Magic), LibreLane, a container runtime, the pinned images | what to install or pull |

A refusal that names a missing tool or PR means "Undine too old": update it. The kit has no fallback.

## 3. Start blank, then add one block at a time

Do not start from a copy of an example tile: start from a blank tile that already passes everything, and keep it
passing.

```sh
python3 kit/derive.py new-tile soc_tt_bgr --blank --tiles 1x2 --top tt_um_alice_bgr
#   opens a changeset "create soc_tt_bgr" (create_library); writes tile.yaml, assemble.py, info.md, README skeleton
git add libs/soc_tt_bgr && git commit -m "soc_tt_bgr: seed"   # the kit asks for it: a clean project at the apply
#   -> the person applies the changeset
python3 -m kit.tt libs/soc_tt_bgr/tile.yaml prepare    # frame and ties in a changeset; stops: "changeset N open"
#   -> the person applies it
python3 -m kit.tt libs/soc_tt_bgr/tile.yaml finish     # connectivity, checks, suite, export, repo, precheck
```

The blank tile has every output tied low and every input ignored, no blocks and no glue. It is meant to sign off,
export and pass the TT precheck in under a minute of machine time (kit/README.md "Run times"). Then, per block: edit
`tile.yaml` (pins, blocks, macros), `assemble.py` (placement, routes) and the cells (specs through `add_intent`), run
`feasibility`, `gen`, `sim-plan`, commit what `gen` wrote, `prepare`, the person applies, `finish`.

`--like soc_tt_sar` starts from an example's `tile.yaml` and `assemble.py` instead (a real derivative, e.g. the same
ADC with other pins). It never copies cells, and it renames the example's macros after the new cell
(`tt_sar8_glue` -> `<cell>_glue`): `flows/` is flat, and `gen` refuses a macro cell or flow another library names.
References to the example library's own cells (`blocks:` such as `soc_tt_sar/sar_decap`, `sim.postlayout.extracted`,
`sim.stand_ins`) are moved to the new library: your `blocks` hook builds them. `gen` seeds the new macro's flow with
the example flow's settings (the SAR glue's `BOTTOM_MARGIN_MULT: 1`: its 6-row die does not come out with the default 2).
The copied `assemble.py` routes with literal `add_box` batches only because the examples must stay XOR-equal to their
published layouts; a new tile should route with Undine's TT tools instead: `tt_connect_pin` (pin to the TT pin, with
`hop` for the antenna), `tt_power` (stripes and supply straps), `tt_antenna_diode` (a diode row for a net that
reaches a gate from a pin; join the net at the `diode_um` it answers), `tt_tie_row` (tied outputs). The blank tile's
`assemble.py` calls `tt_frame` and `tt_tie_row` and shows the others in its docstring.

One apply per tile: `new-tile ... --no-changeset` seeds the files and opens nothing; after `gen` and a commit,
`kit.tt <tile.yaml> prepare --create-library` creates the library as the first call of its own changeset, so the
person applies the library and its layout once (a scratch tile, a migration). A changeset's working copy is the
project as it was when the changeset opened, which is why the files must be on disk and committed first.

A Caravel SoC starts with `derive.py new-soc LIB --like soc_cf_mcu`; see [caravel.md](caravel.md).

## 4. Changesets: you propose, the person applies

- Layout and libraries change only in changesets. One changeset per step (`create_library`, `prepare`; or one for
  both, `prepare --create-library`), each with a clear title. You never apply one: the person adopts it in Undine's review (Adopt). Do not call the HTTP `apply`
  endpoint yourself, even when you could reach it.
  Wait with `wait_for(events=["changeset"])`; do not poll.
- `finish` refuses while the `prepare` changeset is still open. That is the gate, not an error to work around.
- Files the kit generates on disk (benches, `pins.cfg`, flow blocks, the `info.md` pin table) are a git diff the person
  reviews and commits. Kit-owned files carry a `generated by ..., do not edit` header and a hash; `gen` refuses to
  overwrite one that was edited. Change its source (`tile.yaml`) instead.
- Design-owned files (the top schematic, the top intent with its specs, your cores) are seeded once and then yours:
  edit them with `add_intent`, the UI or by hand. `gen` afterwards only checks them against `tile.yaml` and prints the
  difference.

## 5. Change only the difference

- **Names.** Keep the library's neutral cell names. The TT name is `top_module: tt_um_<handle>_<x>` in `tile.yaml`;
  the export names the GDS top cell and prefixes own sub-cells `<top>__`. Never rename cells (there is no tool, and
  OASIS strings cannot be edited with sed).
- **Requirements.** A new requirement is `add_intent` with the person's words in `request`. Never relax a `must` or a
  spec in silence: propose it.
- **New libraries** come from `create_library` in a changeset (`derive.py new-tile` does it). New flows sit directly in
  `flows/` (Undine reads only there) and start with their library's cell prefix.
- **Package copies.** Placing a package macro copies it and everything under it into your library. Never edit those
  copies; refresh them (place again) when a package update changes the layout. `kit.tt ... mirrors` checks them.

## 6. What a TT analog tile can hold (feasibility rules)

`python3 -m kit.tt tile.yaml feasibility` refuses a design that breaks the supply, area or pin limits, and warns
(does not refuse) on utilisation above 80 %, on external parts or large capacitances and on mA loads an intent
names: the kit reads words, not circuits. Check all of them in your head before the person commits to an
architecture.

| Limit | Why |
|---|---|
| 1.8 V only: no 3.3 V supply kind, no `g5v0d10v5` devices in any placed cell | Undine exports for the 1.8 V template only (`uses_vapwr: false`) |
| Area: 1x2 = 161 x 225.76 um, 2x2 = 334.88 x 225.76 um, minus the stripes (2 um each) and the pin rows; the sum of the blocks' and macros' boxes must fit (above 80 % warns, `tt_floorplan`'s `max_utilisation`) | the tile is the die |
| On-chip capacitance: MIM alone is about 2 fF/um², nMOS gate under MIM at best about 6.4 fF/um² (the kit's figure). 10-20 pF fits beside the blocks; 1 nF needs at least 0.16 mm², and a 1x2 tile is 0.036 mm² | the tile is the die |
| No external low-ESR parts, no mA loads through `ua[n]`: each analog pin reaches the pad through about 500 Ω and 4.5 pF (pin model below); warned only | the TT analog mux |
| Pins: `ui` 8, `uo` 8, `uio` 8, `ua` up to 6 (counts from Undine's `TT_PIN_GROUPS`). Nets beyond that need a serial readout | the template |

So a bandgap plus a 1.8 V buffer on `ua[0]` fits; an LDO with a 1 nF external capacitor does not.

## 7. A new analog block (own layout)

Follow `libs/soc_tt_sar/blocks.py` (`sar_decap`) and `libs/soc_tt_pll/blocks.py` (`pll_cp`, loop filter, decap,
`pll_ana`; both examples' legacy layout scripts are gone: `blocks.py` is them): one function per block, the geometry
table at the top, asserts on pin alignment, then the block's own sign-off suite before the tile uses it. Draw with
the layout tools in a changeset (PCells, `route`, labels, `sync_symbol`).

Rules these blocks met:
- LU.2: a p-tap within 15 um of every n-diffusion. Split long MOS capacitor columns and add tap strips.
- capm.2b: 1.2 um between MIM bottom plates. The MIM PCell carries a 1.86 um met3-met4 contact strip, so a rule-based
  footprint estimate is too small.
- nfet bins stop at W 7 um per finger: use fingers.
- `res_xhigh_po` PCell `len` is L - 0.12 um.
- Never draw a parent shape on a MIM bottom plate: KLayout's hierarchical extraction then pulls the MIMs out of the child.
- No varactors (`cap_var_*`): Undine's KLayout LVS has no mapping, and the ngspice model stalls at tt 125 °C. Use nMOS
  gate capacitors.
- A hand-drawn macro has no pin shapes. A pin's box centre may lie off the metal; route to a point wholly on the pin's
  metal (the SAR's first build had five opens from this).
- Antenna: run long tracks on met4 and drop to a small gate with a short met3/met2 piece (`tt_connect_pin` `hop`).

A digital glue block is an RTL macro (`macros:` in `tile.yaml`): the kit's glue template (`ena` gating, one `conb_1`
per tied output, `buf_4` outputs), hardened with LibreLane in the `prepare` changeset, imported, and given a
gate-level schematic (`kit/gatesch.py`, without a symbol: it keeps your hand-ordered one). A package macro with other
parameters is hardened again under its own name (`cell: tt_sar10_ctrl`, `from: sky130_dig_ip/dig_sar_ctrl`,
`params: {N: 10}`: the kit copies the package RTL under the new module name).

LibreLane glue rules: leave one spare slot per edge (`io_place` asserts when the pins fill every slot); N-edge pins on
the TT pitch need the macro at the right x and `$N` virtual slots at `@min_distance=2.76` (3 met4 tracks); no `#`
comments in `pins.cfg`; `source: schematic` defaults `DIODE_ON_PORTS` to none, so set `in`; `RT_MAX_LAYER met4`, no met5.
`gen` writes `pins.cfg` and the flow's marked blocks from `tile.yaml`.

## 8. Simulation: plan it, it is the critical path

`python3 -m kit.tt tile.yaml sim-plan` prints the `check_specs` calls (schematic, then post-layout with `extracted`,
`conditions`, `options.maxstep`, `time_limit_s`), stand-ins first, longest first. Run them as printed, side by side,
and wait with `wait_for`; follow [long-jobs.md](long-jobs.md). Pass 1 uses the stand-ins the blocks' intents
declare; tile.yaml's `sim.stand_ins` are variant sets for the library's own benches, and only
`sim.corners.postlayout` changes where pass 3 runs. Measured run times per bench and corner are in the
reference's `kit/README.md`: a post-layout SAR DC run took 40 min to 9.7 h depending on the corner.

- Every tile bench carries the TT analog pin model: source 50 Ω, pad 4.5 pF, mux 500 Ω, tile side 0.5 pF
  (`kit/tt/tb.py`). Without it, an error is blamed on the wrong block.
- Explore with block benches and stand-ins (`substitute`; sky130_ip 0.3.0 has `_beh` cells such as
  `ana_cdac8_beh`, `ana_comp_strongarm_beh`). Run the transistor-level tile only to confirm, and say which figures
  came from a model. `substitute` cannot reach inside an extracted cell: worst-stack runs with stand-ins are
  schematic-only.
- Corner spread Undine's corners do not move (poly sheet resistance, MIM capacitance): use R/C-scaled stand-in cells.
- Time limits: the default is 1 h, at most 12 h. Set `time_limit_s` from the start for a long transient: post-layout
  PLL lock runs took 13-58 min and many were stopped at the 1 h default.
- Post-layout transients stall ("timestep too small") at antenna diodes; `options: {maxstep: 0.05n}` gets through.
- Long transients: read a digital code with `tanh` rather than a step function; leave the last code out of a ramp's
  DNL; `.option rshunt=1e12` in PLL lock benches.
- Converter specs: a code-error spec over a few conversions moves in whole LSBs. Measure an analog quantity
  (the top-plate voltage before the last decision) instead, and give a calibrated spec its uncalibrated guard specs
  and a decision-consistency spec (the SAR's s3, s4, s17-s19).
- PLL: a `settle(vctrl, 5 mV)` lock time is weak (about 1 % in frequency); measure the frequency in windows.
  A stand-in's load set from the tile extraction (the PLL glue's `Cvco`) goes into `conditions`.

## 9. Sign-off, export, precheck

`finish` runs `tt_connectivity` with the ties made on purpose (`connectivity.tied` in `tile.yaml`), `run_checks`, the
sign-off suite (`tt-sky130-analog`), and the export with `top_module`. `repo` builds `tapeout/<top>/` from the bundle
and the pinned ttsky-analog-template (keep its `.github/`; the bundle's `docs/info.md` is a stub, so the library's
`info.md` is copied in). `precheck` runs Tiny Tapeout's precheck locally: 19/19 is the bar.

A scratch copy of a tile (the same `top_module` as a real one) never writes `tapeout/<top>/`: set `scratch: true` in
its `tile.yaml` (also inferred when the published `tapeout/<top>/report.json` names the other library), and `finish`
puts its bundle, repository and precheck under `tapeout/scratch/<lib>/` (kit/README.md, "Scratch tiles").

**Passes Undine, fails TT.** TT's precheck uses a **second sky130A** (`0536d02d`) whose DRC deck is newer than
Undine's PDK (`8afc8346`): it has rules Undine's suite does not, for example `MR_licon.SP.6`, which the package's
`ana_cp` breaks (the PLL carries a fixed copy, `pll_cp`). Only the local precheck catches this, so always run it
(`kit/tools/setup_tapeout_deps.sh` installs the second PDK under `~/tapeout-deps`). Its KLayout and Magic are not
TT CI's: the GitHub `gds` run is the judge.

## 10. Gotchas still valid

- Place package macros before any PDK standard cell; a place that copies a cell under a taken name renames it
  (`fill_1$1`), and the answer warns.
- An import copies every cell of the GDS into the library. `undine import --prune` deletes the standard-cell copies
  of an earlier import that nothing places any more (#53); any other cell needs `delete_cell` in a changeset.
- The HTTP API cannot replace a schematic; the kit writes design-owned schematics as files once (seed) and the server
  imports them.
- Old Magic extractions have the diode_2 unit error (fixed for new extractions): extract again before trusting a
  post-layout figure made before Undine main `ae4d681`. A lost diode fix shows as a pin at 0.47 V.
- LVS cannot see `diode_2`, taps, decap and fill (physical cells are dropped on both sides). A diode's connection is
  proven only by the extraction and the antenna check; `tt_connectivity` catches the opens a substrate-tied LVS hides.
- A via3 on `capm` is the MIM's top contact (handled by `tt_connectivity`). A label tied to a supply on purpose
  (the SAR's VREFN on VGND) goes into `connectivity.tied`.
- PFD without reset (`ana_pfd`): it needs a flush with one REF and one FB edge within ±400 ps; the glue's flush
  counter has no power-on value, so the bench pulses `rst_n` first.
- A zero-delay gate-level simulation of a hardened glue proves logic only; use STA with SPEF for skews.
- A route must end on a solid point of the pin's shape (`solid_pt`), not on the label or the bounding-box centre.
  `rot` counts quarter turns.
- `check_specs` reuses finished runs per set of spec ids: ask again with the same arguments to collect, and expect a
  rerun after any change to a `.meas` line.
- `tt_metal` (#48) warns on every label that sits on another net by design. List the ties in `connectivity.tied`
  (`cell.pin`, buses as `"xdiv.div[15:3]"`) and accept the warning in `signoff.allow` only with the expected count;
  a new label on a supply is then a finding, not noise.
- After an Undine update that changes a checker, rerun the sign-off suite fresh (`reuse: false`); a reused clean
  entry is from the old checker.
- PLL: measure the static phase offset as the average of UP - DN over the locked window, and the lock time as a
  frequency window (`flock`), not as a `settle` on VCTRL.
- A TT analog tile uses `ua[0]` at least, with no gap below its highest used ua pin: with `analog_pins: 0` TT's
  precheck checks the LEF against the digital template, while `tt_frame` and the export carry `ua[0..7]` ("Unexpected
  pin ua[..]"). `feasibility` and `finish` refuse such a tile (rule `ua`); the blank template puts `ua[0]` on an
  antenna diode. A blank tile made before that rule: `kit/tt/README.md`, "A blank tile".
- `prepare` runs `assemble.py` once: it refuses a tile that already has a layout (`--skip assemble` still works).
  Change a framed tile's layout with the layout tools in a changeset.
- `gen` never edits an existing intent. For the kit bench specs (`s_kit_*`) it prints an offer; `gen --kit-specs`
  prints their `add_intent` calls, with placeholder limits, to run in a changeset after setting real limits. `finish`
  warns while the placeholders stay.
- A tile's own repository notes go in `libs/<lib>/repo.md` (examples: `libs/soc_tt_sar/repo.md`,
  `libs/soc_tt_pll/repo.md`); `repo` appends it to the generated `tapeout/<top>/README.md` on every rebuild. Edit
  that file, not the generated README.
