# kit.tt: Tiny Tapeout analog tiles

`kit.tt` takes one library with a `tile.yaml` (names, pins, info, blocks, macros, ties, sign-off allows, simulation
settings; no geometry) and its own `assemble.py` (the layout as literal Undine tool calls). From these it goes to a
TT project repository that passes TT's precheck. Every layout or library change goes into one changeset, and a person
applies it. The kit never applies a changeset.

```
python -m kit.tt libs/<lib>/tile.yaml <step> [options]
```

## Running the kit

The kit runs in Undine's Python environment: it imports `undine` (pin groups, TT templates, the MCP client) and
needs PyYAML. With Undine's pixi checkout:

```
cd <project checkout>                                     # the folder holding kit/ and libs/
PYTHONPATH=$(pwd):<undine>/server pixi run --manifest-path <undine>/pixi.toml python -m kit.tt libs/<lib>/tile.yaml feasibility
```

In the undine-eda image, `python` is already Undine's. The server is `UNDINE_URL` (default http://127.0.0.1:8710,
started with `--mcp`). Its root must hold this checkout under the name in project.json: `python -m kit.derive
doctor` checks this (kit/env.py). Tests: `python -m pytest kit/tests -q`, with `-m server` for those that need the
server.

## Steps

| Step | Does | Who | Time |
|---|---|---|---|
| `feasibility` | refuses 3.3 V blocks, external parts, too much area, too many nets (below); prints the free-pin table | kit | s |
| `gen` | kit files: `flows/<flow>.pins.cfg`, the marked blocks of `flows/<flow>.yaml`, the generic benches `tb_<cell>_kit_*`, the info.md pin table; seeds the top schematic, symbol, intent (with the kit bench specs `s_kit_*`), info.md and the glue RTL when absent; checks the top's ports and its `ua` pins; offers the kit bench specs an existing top intent lacks (`--kit-specs`: their `add_intent` calls) | kit | s |
| `sim-plan` | prints the `check_specs` calls: pass 1 stand-ins, pass 2 schematic, pass 3 post-layout (after `lvs`, `netgen-lvs` and `extract_parasitics` of each extracted cell, with tile.yaml `sim.postlayout.extract`'s mode / res_nets); longest first, from this project's run times. Pass 3 is the refresh at tt / 27 C (decision 5a) unless `--postlayout full` (the whole corner set, for a re-published layout) | kit, then an agent runs them | hours |
| `prepare` | one changeset: the `blocks` hook, each macro (run_librelane, wait, import_layout; the gate-level schematic for rtl / package macros, a `source: schematic` macro keeps its own), then the `assemble` hook; ends with `changeset N open: review and apply` | kit, then **you apply** | about 1 min, plus LibreLane |
| `finish` | refuses a tile whose `ua` pins TT's precheck would refuse, and unless that changeset is applied; warns while the kit bench specs keep placeholder limits; then tt_connectivity (tied; placed instances not in the schematic are printed as warnings), the TT layout checks (signoff.allow), the sign-off suite (polled until clean and fresh), Undine's export (#51, `top_module`; a scratch tile's bundle is moved to `tapeout/scratch/<lib>/tt-sky130-analog/`), `repo`, `precheck` | kit | ~1 min |
| `repo` | `tapeout/<top_module>/` (a scratch tile: `tapeout/scratch/<lib>/<top_module>/`, kit/tt/place.py): this library's newest clean bundle + ttsky-analog-template (pinned) `.github/ test/ LICENSE .gitignore` + the library's info.md + the layout PNG + README (generated, ending with `libs/<lib>/repo.md`, the library's own notes: kept on every rebuild). Rebuilt from scratch in a sibling folder and swapped in by a rename (a failure, e.g. no datasheet, leaves the old one as it was), so it refuses a folder that is not this tile's TT repository (no kit README, no info.yaml with its top_module) | kit | s |
| `precheck` | TT's precheck on `tapeout/<top_module>/` (a scratch tile: its own repository; pinned image, TT PDK and tt-support-tools: `pins.env`) | kit | ~15 s |
| `mirrors` | the library's package copies against the locked packages (XOR through the whole hierarchy and each copy's instance list, kit/tools/check_mirrors.py) | kit | s |
| `png` | `libs/<lib>/docs/<cell>_layout.png` of the whole hierarchy (kit/tt/layout.py reads every child's cell file; kit/tools/render_layout_png.py) | kit | s |
| `docs` | the info.md pin table (kit block `tt-pins`) and the free-pin table | kit | s |

Options: `--dry-run` (gen: list only what would change, write nothing; prepare: print the tool calls and call
nothing), `--show-blocks` (gen: print the flow blocks, write nothing), `--kit-specs` (gen: print the `add_intent` calls
of the missing kit bench specs, write nothing), `--changeset ID` (prepare: continue this open one; finish: check this
one), `--skip blocks,librelane,assemble` (prepare), `--no-precheck` (finish), `--out` (png file; repo / precheck
folder).

The cheap part takes under a minute (measured on our build server):
- on the blank tile soc_tt_t2b, each kit step takes under 0.4 s and `prepare` 1.1 s;
- its two kit benches took 2 s (a tile with ua pins has a third, the pins bench: 6.5 min on the SAR);
- `finish`'s connectivity and layout checks take 0.3 s, and its eight sign-off jobs under 2 s (`finish` polls the
  suite every 2 s for the first minute, then every 30 s);
- on the examples' scratch tiles, export and `repo` take about 1 s and TT's precheck about 15 s.

Add a person's review of the changeset and, for a tile with macros, LibreLane. Simulation is the slow part. Measured on this project's runs (per run; a call runs its corners in parallel as the server allows):

| Bench | Schematic | Post-layout |
|---|---|---|
| SAR tb_tt_sar8_dc | ~15 min | up to 9.7 h |
| SAR tb_tt_sar8_ramp | ~70 min | ~4.5 h |
| SAR tb_tt_sar8_ctl / vref | ~10 min | ~1.6 h |
| PLL tb_tt_pll_lock* | 8-10 min per corner | ~50 min per corner |

Run the pass-1 calls (stand-ins) first. Within a pass, start the longest call first. Wait as Undine's skill
`references/long-jobs.md` says: fan out, and poll with sleeps of minutes.

## Who owns which file (D8)

- **Kit-owned.** The kit regenerates these and refuses to write over them when someone has edited them since:
  - `flows/<flow>.pins.cfg`: no header, because LibreLane reads `#` lines as sides. Its hash is in the tile library's
    `libs/<lib>/.kit-hashes.json` (keyed by `flows/<flow>.pins.cfg`), not in a project-level file.
  - the benches `tb_<cell>_kit_*` (.sch: hash in `libs/<lib>/.kit-hashes.json`; .intent.yaml: `# generated by` header);
  - a package macro's renamed RTL copy.

  Change tile.yaml and run `gen` again; never edit these files by hand. A committed file that is byte-equal to what
  the kit writes is taken over silently.
- **Kit blocks inside design-owned files:**
  - in `flows/<flow>.yaml`: `head`, `pins` and `sdc`, between
    `# >>> kit.tt <block> (...) sha256:<hash>` and `# <<< kit.tt <block>`;
  - in info.md: the pin table, between `<!-- BEGIN kit block tt-pins ... -->` and `<!-- END kit block tt-pins -->`.

  The rest of each file is yours. A flow from before the kit has no markers, and `gen` leaves it alone:
  `gen --show-blocks` prints the blocks, so you can put them in once.
- **Design-owned.** `gen` seeds these once and only checks them afterwards:
  - the top schematic, its symbol and its intent;
  - info.md;
  - an rtl macro's glue (from `glue_template.sv`);
  - `assemble.py`, `blocks.py` and `cells.py`.

## Hooks

tile.yaml `hooks: {assemble: assemble.py, blocks: blocks.py, cells: cells.py, benches: benches.py}`. Each hook is a
file in the library. `prepare` calls `blocks(ctx)` and `assemble(ctx)`. `cells` and `benches` belong to the library
(it runs them itself; the kit does not call them). `prepare` hardens every macro of tile.yaml itself, between the two
hooks, a `source: schematic` one too (the SAR glue: LibreLane places and routes the schematic's netlist): that
schematic must be in the library before `prepare` (the library's `cells` step), or be written by `blocks(ctx)` into
`ctx.work`. Neither hook hardens a macro.

```python
def assemble(ctx):
    ctx.call("tt_frame", tiles="1x2")                    # lib, cell and a reason are filled in
    ctx.call("place_cell", child="ana_cdac8", child_lib="sky130_ana_ip", x=112, y=5, rot=90, name="x_dac")
    ctx.call("tt_connect_pin", pin="ua[2]", to={"instance": "x_dac", "pin": "VIN"}, layer="met4", width=2.0)
    ctx.call("tt_tie_row")
```

The `ctx` object:

- `ctx.call(tool, **args)` returns the tool's answer, or raises KitError when the tool refuses. Geometry stays
  literal here (D9); `rot` is in degrees.
- `ctx.changeset` is the changeset id.
- `ctx.tile` is the parsed tile.yaml. `ctx.lib` and `ctx.cell` are its library and cell.
- `ctx.work` is the changeset's working copy. Files a hook writes there are part of the changeset.
- `ctx.log(text)` prints a line in the step's output.

A blank tile (`python -m kit.derive new-tile LIB --blank`, from `templates/blank/`) has every output tied low, every
input ignored and nothing placed but an antenna diode on `ua[0]` (an analog tile uses one ua pin at least: `ua` below).
Its `assemble.py` is `tt_frame` (labels clk, rst_n, ena: inputs the schematic has as ports and nothing connects),
`tt_antenna_diode` on `ua[0]` + `tt_connect_pin ua[0]` to it, and `tt_tie_row`.

A blank tile made before the template used `ua[0]` (K-12) has no `ua[0]` port in its top schematic, and neither
`gen` (the schematic is design-owned) nor `tt_antenna_diode` (`ports_added: []`) adds one; `prepare` refuses a tile
that has a layout. To bring it up to date:
1. tile.yaml: `pins.ua: {0: {net: ua0}}` and `sim.sources: {ua0: "0.9"}`; assemble.py as the template's.
2. In one changeset: `add_instance devices/iopin.sym` with `lab=ua[0]` on the top schematic, `sync_symbol`,
   `tt_antenna_diode at [140,20] net ua[0]`, `tt_connect_pin pin ua[0] to <diode_um> to_layer met2`. sync_symbol
   redraws the symbol as a plain box (supplies and `ua[0]` on side E, signals on side N); this is cosmetic.
3. After the apply: delete `libs/<lib>/tb_<cell>_kit_supply/tb_<cell>_kit_supply.sch` and
   `libs/<lib>/tb_<cell>_kit_ena/tb_<cell>_kit_ena.sch`. sync_symbol rewired them, so `gen` would refuse them as
   edited ("would refuse (edited since the kit wrote it)"), and their `ua[0]` would stay floating. Then `gen` (writes
   the supply, ena and pins benches), then `gen --kit-specs` and run the `s_kit_ua0` `add_intent` call it prints in a
   changeset, with a real limit; then `finish`.
Until step 2 is applied, `gen` says "tt_<x>.sym has no pin(s) ['ua[0]']" and skips the schematics.

## What a TT analog tile can hold (feasibility)

- **1.8 V only.** Undine exports for the 1.8 V analog template (`uses_vapwr: false`). A block is refused when:
  - its netlist hierarchy has 5 V devices (`g5v0d10v5`, `g5v0d16v0`, `_05v0_`, `sky130_fd_sc_hvl`), or
  - its intent's notes say it runs from 3.3 V.

  An example: sky130_ana_ip `ana_ldo` (3.3 V in, `g5v0d10v5` pass device).
- **No external parts.** A pin goes through the TT analog mux, about 500 Ohm and 4.5 pF. A required capacitor of nF
  size can sit neither outside nor on chip: on chip it would take more than the free area, at 6.4 fF/um2 (nMOS gate
  under MIM, sar_decap's density). An example: ana_ldo's 0.47-2.2 nF output capacitor.
- **No mA loads.** A block rated for a load of 1 mA or more (the first line of its intent's notes, or a constraint
  about its load / output current) is refused (`load`): the only load outside is behind a ua pin, which drops 0.5 V
  per mA. An example: ana_ldo's 0..10 mA. Other mA figures in the notes (a glitch, a short-circuit current) are not.
- **Area.** The sum of the blocks' bounding boxes (the cell's own prBoundary, else the bounding box of its whole
  hierarchy) and the macros' dies must fit the die: 161 x 225.76 um
  for 1x2, 334.88 x 225.76 um for 2x2. Above 80 % utilisation is a warning.
- **Pins.** ui 8, uo 8, uio 8, ua 6 (Undine's `TT_PIN_GROUPS`); more nets than that are refused.
- **ua pins (`ua`).** At least `ua[0]`, and no gap below the highest used one (pins.py `ua_problems`). info.yaml's
  `analog_pins` is the highest used index + 1. TT's precheck takes `analog_pins: 0` as a digital project and checks
  the LEF against `tt_block_<tiles>_pg.def`, which has no `ua` pins, while `tt_frame` draws `ua[0..7]` and Undine's
  export (`checks/tapeout.py` `_lef`) writes all eight: "Unexpected pin ua[0..7]" (kit_scratch_t2's first blank
  tile). With `analog_pins` >= 1 TT checks against `tt_analog_<tiles>.def` (`ua[0..7]`), and wants `ua[0..n-1]` each
  wired and described: the SAR (3) and the PLL (1) pass. `finish` refuses the same before anything runs.

## Pinned versions (decision 8)

`pins.env` is the one source for precheck.sh, setup_tapeout_deps.sh and Python (`pins_versions.py`). tile.yaml
`precheck: {tt_pdk, template, image, tools}` overrides them per tile.

| Pin | Value (2026-12-07) |
|---|---|
| ttsky-analog-template | d774a89a9a5ff415f9c220ef304ccd0ee45256cc (its workflows use tt-gds-action@ttsky27a) |
| tt-gds-action ttsky27a | c3bc88b5690120c76e1dbd802544452cd36fa40c |
| tt-support-tools | 53ac72e47ea11d042505263ca35e0a7683d12a86 |
| TT PDK (sky130A, ciel) | 0536d02d875c8f67dd7cca3902ac457e62f20005 |
| precheck image | ghcr.io/kadomoto-lab/undine-eda@sha256:58000f0f9c32c3ac8529d3aa809f2a2eba7981c860cc9d0512c4f345503dfed6 (tag sha-ae4d681 = latest = MIN_UNDINE; resolved from the registry, a local podman `latest` can be stale) |

`kit/tools/setup_tapeout_deps.sh` puts these under `TAPEOUT_DEPS` (default ~/tapeout-deps):
- the checkouts of the template and the tools;
- `pdks-tt/`;
- `pylib312/`, the precheck's Python packages for the image's Python 3.12;
- `tt-precheck-venv/`, for the docs check.

It never moves a checkout that is at another commit, unless you pass `--update`.

## Gotchas

- **Passes Undine, fails TT.** TT's precheck uses a newer sky130A than Undine's (0536d02d against 8afc8346). Its DRC
  deck has rules that Undine's lacks (MR_licon.SP.6), so `precheck` is the judge, not the sign-off alone.
- **The export's docs/info.md is a stub** until Undine's U3 (`docs=`) is merged. `repo` puts the library's info.md
  there.
- **pins.cfg takes no comments** (#49): a `#` line is a side directive. So the file has no header, and its hash is in
  `libs/<lib>/.kit-hashes.json`.
- **Undine's cell files hold their children as ghost cells.** A `.oas` alone is the cell's own shapes with empty
  boxes for its children: a picture, an XOR or a bounding box needs the hierarchy resolved (kit/tt/layout.py).
- **`dir::` in a flow resolves against `runs/<job>/`.** The kit writes `dir::../../flows/...` and
  `dir::../../<project path>` (no absolute /home paths).
- **A macro under the TT pin row** sits at `x = first pin centre - 0.46` (the first slot). `gen` prints the x for
  assemble.py: SAR glue 30.36 um, PLL glue 74.52 um.
- **`prepare` refuses** when:
  - the library is not in project.json yet (apply the `new-tile` changeset first; nothing is opened then), unless
    `--create-library` (a library `new-tile --no-changeset` seeded: created in prepare's own changeset, one apply);
  - `--create-library` and another open changeset already creates the library;
  - `--create-library --changeset ID` and ID is not the changeset an earlier `prepare --create-library` recorded
    (`.undine/kit/tt-<lib>.json`: a `new-tile` changeset predates `gen` and is never continued);
  - an earlier prepare's changeset is still open (`--changeset ID` continues it).
- **`gen` refuses** a macro cell or flow that another library's tile.yaml names (flows/ is flat: it would rewrite
  that tile's `flows/<flow>.*`); `new-tile --like` renames the copied macros after the new cell. A library whose
  tile.yaml says `scratch: true` is not counted (the real tile's gen owns the shared flows; the scratch copy's own gen
  still refuses). Only `gen` runs this check: `prepare`, `finish`, `repo` and `precheck` do not.
- **`prepare` is not idempotent.** The assemble hook draws from an empty cell (`tt_frame`, `place_cell` by instance
  name, routes). `prepare` refuses, before opening anything, when the tile cell has a layout already (in the project, or
  in `--changeset`'s working copy). `--skip assemble` re-hardens the macros only; to redraw, delete the cell's layout
  in a changeset first. A small change to a framed tile is a changeset of its own.
- **Kit bench specs.** `gen` seeds `s_kit_idd`, `s_kit_idd_off` and `s_kit_ua<n>` (limits are placeholders: their
  text says "set the limit") into a new top intent only. For an existing intent it prints an offer; `gen --kit-specs`
  prints the `add_intent` calls. `finish` warns while a spec's text still says "set the limit".
- **The pins bench measures no `v(a,b)`.** Under Undine's `.save` list ngspice cannot measure a differential vector
  (jobs 20261209-055458-0000, -060238-000f). `tb_<cell>_kit_pins` measures `v(<net>_src)` and `v(<net>_pin)` on
  their own (`ua<n>_drop` = their averages' difference) and puts the drop on node `kit_ua<n>_drop` with a VCVS for
  `ua<n>_drop_max` / `_min`.
- **A scratch export lands in `tapeout/tt-sky130-analog/` first.** Undine's TT export (#51) takes no output folder, so
  `finish` moves a scratch tile's bundle right after; exporting straight to `tapeout/scratch/<lib>/` needs that
  option in Undine (an issue to file).
- **`xor --changeset`** resolves the hierarchy from the working copy only, never the project: a cell the preview lost
  is "missing" (FAIL). Cells read from `.undine/deps` are listed as a note.
- **`finish` signs off the real design only.** A proposal is never signed off.
