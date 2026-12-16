# kit: derive a new design from sky130_soc

The kit is the part of this repository a new design reuses: it holds what the three examples share and nothing that
belongs to one of them (it imports nothing from `libs/`). A new design is one library with a slim `tile.yaml` and its
own plain-Python hooks; the kit does the frame, pins, ties, benches, checks, export, repository and precheck.

The step-by-step guide for an agent is [`docs/derive.md`](../docs/derive.md) (the draft of Undine's skill reference),
for a person the tutorial [`docs/tutorial/derive-soc.md`](../docs/tutorial/derive-soc.md)
([日本語](../docs/tutorial/derive-soc.ja.md)). Caravel: [`docs/caravel.md`](../docs/caravel.md). The parts have
their own READMEs with more detail: [`kit/tt/README.md`](tt/README.md) (the tile steps) and
[`kit/caravel/README.md`](caravel/README.md) (the Caravel scripts, every `cf.env` key, row islands).

| Part | State at this commit |
|---|---|
| `kit.derive`: `--project`, `doctor`, `new-tile --blank / --like`, `new-soc`, `drop` | implemented |
| `kit.tt`: `feasibility`, `gen`, `sim-plan`, `docs`, `mirrors`, `png` | implemented |
| `kit.tt`: `prepare`, `finish`, `repo`, `precheck` | implemented and run end to end: `prepare`, then `finish` (sign-off, export, `repo`, precheck 19 / 19) on the examples' scratch copies `soc_tt_sar_k` / `soc_tt_pll_k` (`tapeout/scratch/`, removed in P2c) and on both examples themselves (`soc_tt_sar`, `soc_tt_pll`: `tapeout/<top>/`, 2026-12-14); the blank-tile proof `soc_tt_t2b` (project kit_scratch_t2) passes `finish` up to the export, and 19 / 19 with its `ua[0]` changeset on a copy |
| `kit/caravel`, `kit/fw` | implemented (scripts and `pads.yaml` copies; no `soc.yaml`) |
| The examples | `soc_tt_sar`: built by `kit.tt` (its hooks `cells.py`, `blocks.py`, `benches.py`, `assemble.py`; the kit's layout XORs empty against the published GDS, and its `finish` rebuilt `tapeout/tt_um_kadomoto_sar8/`, precheck 19 / 19). `soc_tt_pll`: built by `kit.tt` (its hooks `cells.py`, `intents.py`, `blocks.py`, `assemble.py`; cell `tt_pll`, TT name `tt_um_kadomoto_pll`; the kit's layout XORs empty against the published GDS, and its `finish` rebuilt `tapeout/tt_um_kadomoto_pll/`, precheck 19 / 19). `soc_tt_sar_k`, `soc_tt_pll_k`: scratch copies (`scratch: true`) that proved the kit rebuilds each tile (V1), removed in P2c. `soc_cf_mcu`: built with `kit/caravel` and `kit/fw` and exported with Undine's Caravel export (#53); `scripts/cf_*` are gone |

## Deriving, in short

```sh
git clone https://github.com/<you>/sky130_soc $UNDINE_ROOT/my_soc && cd $UNDINE_ROOT/my_soc
git remote add upstream https://github.com/kadomoto-lab/sky130_soc
python3 kit/derive.py --project my_soc                     # name, git-setup, pkg sync, doctor
python3 kit/derive.py new-tile soc_tt_x --blank --tiles 1x2 --top tt_um_<you>_x
git add libs/soc_tt_x && git commit -m "soc_tt_x: seed"     # the kit asks for this: a clean project before the apply
#   person: apply the changeset "create soc_tt_x" in Undine
python3 -m kit.tt libs/soc_tt_x/tile.yaml prepare           # frame and ties; stops with the changeset open
#   person: apply it
python3 -m kit.tt libs/soc_tt_x/tile.yaml finish            # sign-off, export, tapeout/<top>/, precheck 19/19
```

**One apply per tile** (a scratch library, a migration): seed without a changeset and let `prepare` create the library
in its own changeset, so the person applies once:

```sh
python3 kit/derive.py new-tile soc_tt_x --like soc_tt_sar --top tt_um_<you>_x --cell tt_x --no-changeset  # files only
python3 -m kit.tt libs/soc_tt_x/tile.yaml gen
git add libs/soc_tt_x flows && git commit -m "soc_tt_x: seed"
python3 -m kit.tt libs/soc_tt_x/tile.yaml prepare --create-library   # create_library + blocks, macros, assembly
#   person: apply it (once)
python3 -m kit.tt libs/soc_tt_x/tile.yaml finish                     # refuses until that changeset is applied
```

A changeset's working copy is the project as it is when the changeset opens, so the library's files and what `gen`
wrote must be on disk before `prepare` opens it: that is why this route does not continue `new-tile`'s changeset.
`prepare --create-library` refuses when another open changeset already creates the library (apply or discard it);
`--create-library --changeset ID` continues only the changeset an earlier `prepare --create-library` of this tile
opened (its state file records it), never a `new-tile` one.

`flows/` is flat and macro cells are found by name, so `new-tile --like` renames the example's macros after the new
cell (`tt_sar8_glue` -> `tt_x_glue`, also in `assemble.py` and the `rtl`/`sdc` paths of tile.yaml), and `gen`
refuses a macro cell or flow that another library's tile.yaml names (it would rewrite that tile's `flows/<flow>.*`).
Give a renamed RTL macro its own `.sdc` (the example's is not copied).

Before the apply, `xor --changeset ID --against tapeout/<top>/gds/<top>.gds` compares the preview with the published
layout. With `--changeset` the hierarchy is resolved from the working copy only (a cell the preview lost is listed
as missing: FAIL); cells read from dependency packages are listed as a note.

Then add one block at a time: `tile.yaml` (pins, blocks, macros), `assemble.py` (placement, routes), the cells and
their specs (`add_intent`); `feasibility`, `gen`, `sim-plan` (run its calls), commit, `prepare`, apply, `finish`. Keep the
example libraries in a fork: `git pull upstream master` then merges template fixes without conflicts.

## Requirements

- **Undine at or after `MIN_UNDINE` = `ae4d681`** (kadomoto-lab/undine-eda main with #42-#53 merged; `kit/env.py`).
  `doctor` checks it (git ancestry in a checkout, else the features #47-#53 added) and names the PR a missing tool or
  feature came with. There is no compatibility layer.
- The Undine server running, reachable at `UNDINE_URL` (default `http://127.0.0.1:8710`), and the kit run on the same
  machine: it writes generated files into the project directory.
- For `precheck` and `repo`: the tapeout dependencies under `TAPEOUT_DEPS` (default `~/tapeout-deps`), installed once
  per machine by `kit/tools/setup_tapeout_deps.sh`: the second sky130A (`0536d02d`) that Tiny Tapeout's precheck
  uses, tt-support-tools with its Python requirements, the pinned ttsky-analog-template; for Caravel also
  caravel_user_project, mgmt_core_wrapper, the golden empty wrapper GDS, cf-precheck, and the PDKs `3e0e31dc` and
  `6d4d1178`.
- LibreLane (for macros) and podman (precheck images). Neither is in the Undine Docker image.

## Running the kit

The kit is Python 3 with the standard library and PyYAML, and imports `undine` for the TT pin table. Run it in Undine's
pixi environment, from the project directory, with Undine's server sources on `PYTHONPATH`:

```sh
UNDINE_SRC=~/undine/undine-eda              # an Undine checkout at or after MIN_UNDINE
cd $UNDINE_ROOT/my_soc
PYTHONPATH=$UNDINE_SRC/server:$PWD pixi run --manifest-path $UNDINE_SRC/pixi.toml -q python -m kit.tt libs/<lib>/tile.yaml <step>
```

When the pixi environment belongs to another checkout than the Undine sources the server runs, point `PYTHONPATH` at
the server's sources and `--manifest-path` at the environment's `pixi.toml`. A shell function saves typing:

```sh
kpy() { PYTHONPATH=$UNDINE_SRC/server:$PWD pixi run --manifest-path $UNDINE_SRC/pixi.toml -q python "$@"; }
kpy kit/derive.py doctor
kpy -m kit.tt libs/soc_tt_sar/tile.yaml feasibility
```

In this README and in `docs/`, `python3 kit/...` and `python3 -m kit...` stand for that command line. (`--help` works
with any Python 3; the steps need Undine's.)

Environment: `UNDINE_URL` (default `http://127.0.0.1:8710`), `UNDINE_ROOT` (default: the folder holding this
checkout), `UNDINE_PROJECT` (default: this checkout's folder name, not `sky130_soc`: Undine finds a project by its
folder, and `project.json`'s name must equal it), `TAPEOUT_DEPS` (default `~/tapeout-deps`),
`UNDINE_AGENT` (the agent name of the kit's tool calls, default `kit`), `UNDINE_IMAGE`, `MPW_PRECHECK_IMAGE`,
`LIBRELANE_IMAGE` (override the pinned images).

Interface for scripts (`kit/env.py`): `PROJECT` is the checkout folder's name (`UNDINE_PROJECT` overrides it), so a
fork is addressed by its own folder. `call(tool, **args)` goes over MCP, to the server's `/mcp` through Undine's own
client (`undine.client.Undine`, token from `<root>/mcp-token`), not over the HTTP API as the deleted `scripts/ttlib.py` did: a
changeset belongs to an MCP session, so the writes of one process go into the changeset it opened
(`changeset_open`) or continued (`use_changeset`); the session ends when the process exits, which saves the
changeset's working copy. `http`, `wait_job` and `changeset_state` read jobs and changesets over the HTTP API
(`/api/p/<PROJECT>/...`).

Tests: `python3 -m pytest kit/tests` (seconds, no server). Tests marked `server` need a running Undine.

## Commands

Every command below exists in this checkout. `kit.derive`, `kit.tt`, the `kit.caravel` modules, `kit/fw/build.py`
and the Python tools in `kit/tools/` print `--help` (in Undine's environment: some import KLayout's or Undine's
modules); the shell scripts, the KLayout scripts (`rows.py`, `render_layout_png.py`) and `kit.env` document their
options in their header comment instead.

Project and library chores (`kit/derive.py`, also `python3 -m kit.derive`):

| Command | Does |
|---|---|
| `python3 kit/derive.py --project NAME [--fresh] [--no-commit]` | a fresh fork: `project.json` name (must equal the folder), commit, `undine git-setup`, `undine pkg sync`, then `doctor`; `--fresh` drops `history/*.jsonl` |
| `python3 kit/derive.py doctor [--json]` | six checks, each with its fix: server / tools / `MIN_UNDINE`, name == folder, git-setup, deps synced, `TAPEOUT_DEPS`, EDA tools and images |
| `python3 kit/derive.py new-tile LIB --blank [--tiles 1x2] [--top tt_um_<h>_<x>] [--cell C] [--author A] [--title T] [--dry-run]` | opens a changeset with `create_library`, seeds `tile.yaml`, `assemble.py`, `info.md`, `README.md` (every output tied, nothing placed but an antenna diode on `ua[0]`); then you commit the seeded files and the person applies |
| `python3 kit/derive.py new-tile LIB --like soc_tt_sar\|soc_tt_pll [...]` | the same from an example's `tile.yaml` and `assemble.py`; cells are never copied |
| `python3 kit/derive.py new-tile LIB (--blank\|--like EX) --no-changeset [...]` | seeds the same files and opens nothing: `prepare --create-library` then creates the library in its changeset (one apply per tile) |
| `python3 kit/derive.py new-soc LIB --like soc_cf_mcu [--prefix P] [--design NAME] [--id 0x..] [--ram-words N] [--dry-run]` | a Caravel library: the rendered RTL skeleton cells (`<P>_pin_in`, `_wb`, `_ram`, `_iomux`, `_core`), `pads.yaml`, `cf.env` from `kit/caravel/cf.env.example` (prefix, `CF_DESIGN`, `CF_WRAPPER_FLOW` set), the flow recipes renamed to the prefix, the wrapper flow as `flows/<prefix>_user_project_wrapper.yaml`; kit-owned flow files (pin order) are listed to regenerate, not copied |
| `python3 kit/derive.py drop LIB --yes` | removes a library; later upstream changes to it will conflict |

TT tile steps (`python3 -m kit.tt libs/<lib>/tile.yaml STEP`), in the order of a design:

| Step | Does | Writes |
|---|---|---|
| `feasibility` | the limits below; the pin table with free pins; area use. Exit 2 when refused | nothing |
| `gen [--dry-run] [--show-blocks] [--kit-specs]` | the kit's files from `tile.yaml`; seeds the design-owned ones once, then only checks them and prints the differences. `--dry-run` lists only what would change (nothing: "dry run: nothing would change") and writes nothing; `--show-blocks` prints the flow blocks and writes nothing; for an existing top intent without the kit bench specs `gen` prints an offer, and `--kit-specs` prints their `add_intent` calls (placeholder limits) to run in a changeset: gen never edits an existing intent. Refuses a macro cell / flow another library's `tile.yaml` names, unless that library is `scratch: true` | kit-owned: `flows/<flow>.pins.cfg`, the marked blocks of `flows/<flow>.yaml`, a re-hardened package macro's RTL copy, the generic benches `tb_<cell>_kit_*`, the `info.md` pin table block. Seeded: top schematic, top intent, `info.md`, a new flow, a glue RTL from `kit/tt/glue_template.sv` |
| `sim-plan` | the `check_specs` calls: pass 1 with stand-ins, pass 2 schematic, pass 3 post-layout (first, per extracted cell: `lvs`, `netgen-lvs`, then `extract_parasitics` with `sim.postlayout.extract`'s settings), longest first by this project's run times | nothing (an agent runs them) |
| `prepare [--changeset ID] [--create-library] [--skip blocks,librelane,assemble]` | feasibility, then in one changeset: (`--create-library`: `create_library` first, for a library `new-tile --no-changeset` seeded) the `blocks` hook, each macro (`run_librelane`, import, gate-level schematic), the `assemble` hook. Stops: "changeset N open: review and apply". Not idempotent: refuses (nothing opened) when the tile cell has a layout already, unless `--skip assemble` | the changeset only |
| `finish [--changeset ID] [--no-precheck]` | refuses until the person applied that changeset; `tt_connectivity` with `connectivity.tied`, the TT checks (warnings pass only when `signoff.allow` names them), the sign-off suite, the export with `top_module`, `repo`, `precheck`. Refuses first a tile TT's precheck would refuse on its analog pins (`ua`, below). Warns while the top intent's kit bench specs keep their placeholder limits. A scratch tile (below) moves its bundle out of `tapeout/tt-sky130-analog/` right after the export | `tapeout/`; a scratch tile `tapeout/scratch/<lib>/` |
| `repo [--out DIR]` | `tapeout/<top>/` from the newest clean bundle of this library (bundles whose `report.json` names another library are skipped), the pinned ttsky-analog-template (`.github/`, `test/`, LICENSE) and the library's `info.md` (the bundle's is a stub); the generated README.md ends with `libs/<lib>/repo.md` (the library's own notes, design-owned, kept on every rebuild). Refuses another library's repository | `tapeout/<top>/`; a scratch tile `tapeout/scratch/<lib>/<top>/` |
| `precheck [--out DIR]` | Tiny Tapeout's precheck and docs check on `tapeout/<top>/`, pinned image, TT's sky130A and tt-support-tools | `tapeout/<top>/precheck/`; a scratch tile `tapeout/scratch/<lib>/<top>/precheck/` |
| `mirrors` | XOR of the library's package copies against the locked packages | nothing |
| `xor --against GDS [--changeset ID] [--cell C] [--against-cell C] [--ignore L/D,...]` | the cell (default the tile's; with `--changeset` the changeset's working copy, its preview) against a GDS / OASIS file or `REV:PATH` of the repository, both flattened, XOR per layer plus text labels; names do not matter. Exit 0 when empty on every layer, 1 with the per-layer counts | nothing |
| `png [--out F]` | a layout picture for the docs (KLayout) | the PNG |
| `docs` | the `info.md` pin table and the free-pin table | `info.md` block |

A library's hooks are plain functions of one argument `ctx` (`kit/tt/prepare.py`): `ctx.call(tool, **args)` fills in
`lib`, `cell` and a `reason`. `assemble.py` is literal tool calls, e.g.
`ctx.call("place_cell", child="ana_cdac8", child_lib="sky130_ana_ip", x=112, y=5, rot=90, name="x_dac")`
(`rot` in degrees).

Caravel (`docs/caravel.md` has the order and times; settings in `libs/<lib>/cf.env`, see `kit/caravel/cf.env.example`):
`python3 -m kit.caravel.pads`, `python3 -m kit.caravel.check_pads`, `python3 -m kit.caravel.pins`,
`python3 -m kit.caravel.sdc`, `python3 -m kit.caravel.skeleton`, `python3 kit/fw/build.py`,
`klayout -b -r kit/caravel/rows.py ...`, and `kit/caravel/{macro_sta,wrapper_sta,gl_sim,caravel_sim,precheck}.sh`.

Tools: `kit/tools/setup_tapeout_deps.sh [--tt] [--caravel] [--update]` (the pinned tape-out dependencies),
`kit/tools/check_mirrors.py`, `kit/tools/render_layout_png.py`, `kit/tools/check_licenses.py`,
`kit/tools/prepublish.py` (the pre-publish checklist). `python3 -m kit.env pins` prints the pinned versions as shell
assignments.

File ownership (one owner per file): a kit-owned file carries a `generated by ...; do not edit` header (files without
a comment syntax, such as `pins.cfg`, have their hash in `libs/<lib>/.kit-hashes.json`; a flow's kit blocks carry it in
their markers), and the kit refuses to overwrite one that was edited. Everything else is the design's. Layout and
library changes go only through changesets, which the person applies; the kit never applies one.

## What a TT analog tile can hold

`feasibility` refuses a design that breaks the supply, area or pin limits below, and warns (prints, does not refuse)
on utilisation above 80 %, on an external part or a large capacitance an intent names, and on a mA load an intent
names:

| Limit | Value |
|---|---|
| Supply | 1.8 V only. Undine exports for the 1.8 V template (`uses_vapwr: false`): no 3.3 V supply kind and no `g5v0d10v5` device in any placed cell |
| Area | 1x2 = 161 x 225.76 um (0.036 mm²), 2x2 = 334.88 x 225.76 um, minus two 2 um stripes and the pin rows. The block boxes must fit; above 80 % `tt_floorplan` warns |
| Capacitance | MIM alone about 2 fF/um², nMOS gate under MIM at best 6.4 fF/um² (`feasibility`'s figure): 10-20 pF of decap fits beside the blocks; 1 nF needs at least 0.16 mm² |
| Analog pins | 1 to 6 `ua[n]`, used from `ua[0]` without gaps (`analog_pins` = the highest used + 1): with none TT's precheck takes the project as digital, whose template has no `ua` pins, while `tt_frame` draws and Undine's export writes `ua[0..7]` (precheck: "Unexpected pin ua[0..7]"); a gap fails TT's analog pin check. Each reaches the pad through about 500 Ω (mux) and 4.5 pF (pad). No low-ESR external capacitor and no mA load through a pin (warned, not refused: the kit cannot measure a load) |
| Digital pins | `ui` 8 inputs, `uo` 8 outputs, `uio` 8 bidirectional (counts from Undine's `TT_PIN_GROUPS`) |

So a bandgap plus a 1.8 V buffer on `ua[0]` fits (`ana_bgr` + `ana_vbuf`); `ana_ldo` (3.3 V in, 1 nF low-ESR
capacitor off-chip) does not. A design with more outputs than `uo` + `uio` reads them out serially: a shift register
in the glue macro on one `uo` pin with a `ui` clock, at the cost of one more macro edge and bench.

## tile.yaml reference

`libs/<lib>/tile.yaml` holds a tile's names, pins, info, macros, blocks, ties, sign-off allows, simulation and
precheck settings. It holds **no geometry**: placement, stripes, pads, diodes, power and routes are literal tool calls
in the library's `assemble.py`. `kit/params.py` refuses unknown keys and any geometry key (`at`, `x`, `y`, `rot`,
`mirror`, `stripes`, `routes`, `pads`, `diodes`, `layer`, `width`, `hop`, `run_y`, ...); the only sizes allowed are a
macro's `die` and `sides`, which are LibreLane inputs. Examples: `libs/soc_tt_sar/tile.yaml`, `libs/soc_tt_pll/tile.yaml`.

Conventions: bus ranges `name[a:b]` expand from a to b in that order; pin ranges `"0..7"` with `{i}`, `{i-2}`,
`{i+1}` in the values.

| Key | Required | Value |
|---|---|---|
| `kind` | yes | `tt-analog-tile` |
| `project` | no | the Undine project (default: `UNDINE_PROJECT`, else this checkout's folder name) |
| `lib` | yes | the library; must be the folder `tile.yaml` sits in |
| `cell` | yes | the tile's cell in the library: a neutral name (`tt_sar8`) |
| `top_module` | yes | the TT name, `tt_um_<handle>_<name>`: the export's top cell |
| `tiles` | yes | `1x2` or `2x2` |
| `info` | yes | `title`, `author`, `language` (default Analog), `clock_hz` (whole Hz, 0 = no clock), `description`, `datasheet` (a file in the library, `info.md`), `discord` |
| `pins` | yes | `ui`, `uo`, `uio`, `ua`: index or range -> pin (below); `unused_inputs: ignore` (the only value); `unused_outputs: tie0` (default) or `tie1` for every output not listed |
| `macros` | no | LibreLane-hardened cells (below) |
| `blocks` | no | `- instance: lib/cell`, names only: `feasibility` reads their intents and layout boxes, `assemble.py` places them |
| `hooks` | no | `{assemble, cells, blocks, benches}`: Python files in the library folder |
| `connectivity` | no | `tied`: labels tied to a supply or each other on purpose (`x_dac.VREFN`, `"xdiv.div[15:3]"`), for `tt_connectivity`; `ground`, `power`: extra supply label names |
| `signoff` | no | `target` (default `tt-sky130-analog`); `allow: {check: reason}` for warnings accepted, each with its reason |
| `sim` | no | below |
| `precheck` | no | `tt_pdk`, `template`, `image`, `tools`: overrides of the kit's pinned versions (normally `{}`) |
| `scratch` | no | `true`: a scratch copy that never tapes out its `top_module` (below); default false |

**Scratch tiles.** A `top_module` names TT's repository `tapeout/<top>/` and Undine's bundles
`tapeout/tt-sky130-analog/<top>-<stamp>/`, so a scratch copy of a real tile (same `top_module`, plan V1) must not
write them (`kit/tt/place.py`). A library is scratch when its `tile.yaml` says `scratch: true`, or when another
library under `libs/` has the same `top_module` and the published `tapeout/<top>/report.json` names that other library.
With the same `top_module` in two libraries, no published repository (a fresh clone: `tapeout/` is not in git) and
neither saying `scratch: true`, `finish`, `repo` and `precheck` refuse. A scratch tile's output:

| What | Where |
|---|---|
| export bundle (+ `.zip`) | Undine writes `tapeout/tt-sky130-analog/<top>-<stamp>/` (#51 takes no output folder: an Undine issue to file; until then the kit moves it); `finish` moves it to `tapeout/scratch/<lib>/tt-sky130-analog/` right after, and refuses unless its `report.json` names the library |
| TT repository | `tapeout/scratch/<lib>/<top>/` (README marked "Scratch, not for submission"); `tapeout/<top>/` is refused, also with `--out` |
| precheck results | `tapeout/scratch/<lib>/<top>/precheck/` |

A **pin** is `{net, desc}` (`dir: in | out | inout` on `uio`), `tie0` / `tie1` (outputs only), `{tie: 0, desc}`, or
`ignore` (an unused input). A net may sit on one pin only (except `inout`). Indices beyond the group's size (Undine's `TT_PIN_GROUPS`:
8, 8, 8, 6) are refused with the free-pin table.

A **macro** entry:

| Key | Value |
|---|---|
| `cell` | the macro's cell (a new name for a re-hardened package cell) |
| exactly one of `rtl`, `from`, `source` | `rtl: <file>` RTL in the library (seeded once from `kit/tt/glue_template.sv`); `from: <package lib>/<cell>` with `params` (the package RTL copied under `cell`); `source: schematic` (a standard-cell schematic in the library, hardened without synthesis) |
| `die` | `[width, height]` um, the LibreLane die |
| `flow` | the flow name in `flows/` (default: the macro's cell name) |
| `sdc` | an SDC file, relative to the library folder |
| `period_ns` or `clock` | `period_ns: 20` (port `clk`), or `clock: {port, period_ns}` / `{port: none}` |
| `tt_pins` | the TT pins the macro carries on its N edge (`uo_out`, `"ui_in[0:4]"`, `clk`, `rst_n`, `ena`, ...) |
| `sides` | per edge, `{N|S|E|W: [pins] | {pins: [...], min_distance: um}}`: the core-facing pins, in order (`$N` virtual slots) |
| `pin_style` | `regex` (RTL ports, default) or `plain` (schematic bit names; default for `source: schematic`) |

**sim**:

| Key | Value |
|---|---|
| `pin_model` | `tt_default` (50 Ω, 4.5 pF, 500 Ω, 0.5 pF) or `{r_src, c_pad, r_mux, c_tile}` |
| `supply` | VDPWR's source (default `1.8`; a PWL for a power-up bench) |
| `sources` | `{ua net: source}` for every used analog pin |
| `inputs` | `{ui / uio input net: source}` (default 0) |
| `loads` | `digital_pf` per used output (default 1.0); `outputs: all` loads tied outputs too |
| `reset_release_ns` | when `rst_n` rises (default 150) |
| `corners` | `postlayout: [[corner, temp], ...]`: the post-layout points `sim-plan` uses (without it, each spec's own corners). Other entries (`schematic: {models, temps}`, the PLL's named lists) are recorded for the person and the library's own benches; `sim-plan` reads only `postlayout` and takes the schematic corners from each spec |
| `postlayout` | `extracted: [lib/cell, ...]` (default the tile), `conditions: {param: [values]}`, `extract: {lib/cell: {mode: c \| rc, res_nets: [net, ...], cthresh_ff, res_threshold_ohm}}`: `extract_parasitics`' settings per extracted cell (default mode c; `res_nets` and `res_threshold_ohm` with rc only), which `sim-plan` prints in pass 3 |
| `postlayout_options` | `maxstep`, `time_limit_s` for the post-layout calls |
| `stand_ins` | `{name: [lib/cell, ...]}`: named variant sets the library's own benches read (R/C-scaled cells, behavioural models). Not read by `sim-plan`: its pass 1 takes the stand-ins the blocks' intents declare |
| `vectors` | design data the library's own benches read (the SAR's codes) |

## Run times: plan the simulations

`prepare` and `finish` are the cheap part. Measured on our build server:
- a blank tile (soc_tt_t2b): kit steps under 0.4 s each (`prepare` 1.1 s), its two kit benches 2 s, sign-off jobs
  under 2 s (`finish` polls them every 2 s for the first minute, then every 30 s);
- export and `repo`: about 1 s;
- TT's precheck: about 15 s (the examples' scratch tiles).

From `new-tile` to precheck that is under a minute plus the review (the blank tile's precheck failed 18/19 on its
`ua` pins until the template used `ua[0]`, K-12; the new template's assembly passed connectivity, the TT checks, DRC,
antenna and both LVS runs on a temporary Undine server, but has not run through `finish` yet). A real tile adds LibreLane (measured: the
examples' glue macros harden in 25 s and 1 min; their sign-off jobs take seconds each). Simulation is the critical
path. The table gives the wall time of one run per bench and corner, from the job records of the two TT examples
(finished jobs only; Undine ran about 3 simulations side by side). Use it to choose corners and `time_limit_s`
before starting: the default limit is 1 h, the maximum 12 h.

**SAR (`soc_tt_sar`, transistor-level tile)**

| Bench | Schematic, per corner | Post-layout (C extraction, `maxstep 0.05n`) |
|---|---|---|
| `tb_tt_sar8_dc` (8 conversions) | 12-25 min; tt -40 °C up to 72 min | tt 27: 1.6-2.0 h; ss / ff at -40 / 125 °C: 41-52 min; **ff -40 °C: 9.7 h** |
| `tb_tt_sar8_vref` | 7-13 min; tt -40 °C up to 1.7 h | tt 27: 1.5-1.6 h; ss / ff: 25-27 min; **ff -40 °C: 9.0 h** |
| `tb_tt_sar8_ramp` (123..134 LSB in 1/4 LSB) | 56 min-1.9 h | tt 27: **4.6 h** (the only finished one) |
| `tb_tt_sar8_ramp_carry` | 17-21 min | 1.6-1.9 h |
| `tb_tt_sar8_ctl` | 9-10 min | tt 27: 1.4-1.9 h |
| `tb_tt_sar8_glue`, `tb_sar_decap*` | 6 s; under 1 s | - |

**PLL (`soc_tt_pll`, glue and divider as stand-ins)**

| Bench | Schematic, per corner | Post-layout (`pll_ana` RC-extracted) |
|---|---|---|
| `tb_tt_pll_lock` (8.75 MHz, N 16) | 4-10 min | 13-54 min; 22 of 58 runs stopped at the 1 h default limit |
| `tb_tt_pll_lock_f69` / `_f95` / `_f106`, `_n24` / `_n32` | 5-12 min | 15-58 min; 54 of 128 runs stopped at 1 h |
| `tb_tt_pll_kvco` (and `_pu`, `_rst`, `_unlocked`) | 3-11 min | 15-56 min |
| block benches (`vco`, `icp`, `lf_cv`, `loop_ac`, `decap`) | under 1 min; `pfd_flush` 6 min | - |

Totals: the PLL's 945 simulation jobs took 234 CPU-hours, the SAR's 218 jobs 149 CPU-hours. One 9-corner schematic
pass of the SAR tile is 1.5-2 h of wall time. Sign-off jobs of a tile (DRC, LVS, extraction) take seconds each.

What this means for a new tile: explore with block benches and stand-ins (minutes), run the transistor-level tile
once per corner to confirm, then post-layout only at the corners you need (`sim.corners.postlayout`), each with a
`time_limit_s` from the table. `sim-plan` prints the calls by pass (stand-ins, schematic, post-layout) and within a
pass longest first, by the median of this project's finished runs of each bench.

## Gotchas

- **Passes Undine, fails TT.** Tiny Tapeout's precheck runs a second sky130A (`0536d02d`) whose DRC deck is newer than
  Undine's PDK (`8afc8346`) and has rules Undine's suite lacks, e.g. `MR_licon.SP.6` (the package's `ana_cp` breaks it;
  the PLL places a fixed copy, `pll_cp`). Always run `precheck`. Its KLayout and Magic are not TT CI's: the GitHub
  `gds` action decides.
- **The person applies every changeset.** `prepare` stops with the changeset open; `finish` refuses until it is
  applied. The kit never applies.
- **`precheck` runs one at a time** per `TAPEOUT_DEPS` (a lock on `precheck-ws/.lock`; tt-support-tools writes its
  reports into its own folder): a second run waits (`PRECHECK_LOCK_WAIT`, default 6 h). Each run has its own
  workspace, `precheck-ws/<top>.<pid>`, removed afterwards (`PRECHECK_KEEP=1` keeps it).
- **Kit-owned files** (header `generated by ...; do not edit`) are hash-guarded: an edited one makes `gen` refuse.
  Change `tile.yaml` instead. Design-owned files (top schematic, top intent, cores) are seeded once and then only
  checked.
- **Never rename cells.** Set `top_module`; the export names the top `tt_um_...` and prefixes own sub-cells `<top>__`.
- **Package copies** in a library (93 folders in `soc_tt_sar`) are layout-only copies of placed package macros. Never
  edit them; after a package update that changes a layout, place again. `mirrors` checks them.
- **TT pin model in every tile bench** (50 Ω, 4.5 pF, 500 Ω, 0.5 pF), or an error lands on the wrong block.
- **Post-layout runs stall at antenna diodes** without `maxstep 0.05n`; extractions made before Undine `ae4d681` have
  the Magic diode unit error and must be redone.
- **An analog tile uses `ua[0]`.** `analog_pins: 0` makes TT's precheck check the LEF against the digital template
  (no `ua` pins), but `tt_frame` always draws `ua[0..7]` and Undine's export writes them: `feasibility` and `finish`
  refuse such a tile (`ua`); the blank template puts an antenna diode on `ua[0]`. The SAR (`ua[0..2]`, analog_pins 3)
  and the PLL (`ua[0]`, 1) pass because TT then uses the analog template, which has `ua[0..7]`.
- **`prepare` is not idempotent.** Its assemble hook draws from an empty cell; on a tile that has a layout it refuses
  (`--skip assemble` re-hardens the macros only). A change to a framed tile is a changeset of its own.
- **Glue `pins.cfg`**: one spare slot per edge, `$N` virtual slots at 2.76 um for the TT pitch, no `#` comments.
- More in [`docs/derive.md`](../docs/derive.md) section 10 and [`docs/caravel.md`](../docs/caravel.md).
