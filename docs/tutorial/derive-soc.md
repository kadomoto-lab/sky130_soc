# Start your own SoC from a reference design

Draft of the Undine tutorial `docs/tutorials/derive-soc.md`. It lives in sky130_soc until it moves into Undine (U5).

In this tutorial you start a new Tiny Tapeout analog tile from the reference project
[sky130_soc](https://github.com/kadomoto-lab/sky130_soc) instead of from an empty project. You fork the project, make a
blank tile that already passes sign-off and Tiny Tapeout's precheck, and then add one block at a time with an agent.
The example is a bandgap reference with a 1.8 V buffer on `ua[0]` (`soc_tt_bgr`).

When you finish, you have:

- your own copy of sky130_soc, with the three example designs and the same package versions;
- a library `soc_tt_bgr` with a 1x2 tile exported as `tt_um_<you>_bgr`;
- a clean sign-off, the TT repository in `tapeout/tt_um_<you>_bgr/` and a local TT precheck of 19/19.

You change only the difference: the tile's pins, blocks and specs. The frame, the pins, the power, the checks, the
export and the precheck come from the project's kit.

## Before you start

You need:

- Undine at or after commit `ae4d681` (the merge of #53), with the sky130A PDK and the verification tools. See
  [Install](../getting-started/install.md).
- LibreLane, if your tile has a digital macro (the Docker image has none).
- The tapeout dependencies under `~/tapeout-deps` (the second sky130A that TT's precheck uses, tt-support-tools, the
  ttsky-analog-template): run `kit/tools/setup_tapeout_deps.sh` once per machine, after the clone below.
- An agent connected to Undine (see [Work with an agent](agent.md)), and the Undine server running.

The kit's commands run in Undine's Python environment on the machine of the server; `kit/README.md` of the project
says how.

## 1. Fork and set up the project

Fork `kadomoto-lab/sky130_soc` on GitHub, then clone your fork into the projects root under the name you want:

```sh
git clone https://github.com/<you>/sky130_soc  $UNDINE_ROOT/my_soc
cd $UNDINE_ROOT/my_soc
git remote add upstream https://github.com/kadomoto-lab/sky130_soc
python3 kit/derive.py --project my_soc
```

`--project` writes the name into `project.json`, runs `undine git-setup` (so that changesets and merges work in this
clone) and `undine pkg sync` (the packages exactly as `undine.lock` pins them), then runs `doctor`. Each line of the
doctor's report that fails says how to fix it. Run `python3 kit/derive.py doctor` again until it is clean.

!!! note "Keep the examples"
    The examples are about 10 MB. Keeping them lets `git pull upstream` bring template fixes without conflicts.
    `derive.py drop LIB --yes` removes one, but later upstream changes to it will then conflict.

## 2. Make a blank tile

```sh
python3 kit/derive.py new-tile soc_tt_bgr --blank --tiles 1x2 --top tt_um_<you>_bgr
```

This opens a changeset "create soc_tt_bgr" and writes `libs/soc_tt_bgr/tile.yaml`, `assemble.py`, `info.md` and a
README skeleton. Commit these files first, as the kit's message asks, so the project is clean when the changeset
is applied:

```sh
git add libs/soc_tt_bgr && git commit -m "soc_tt_bgr: blank tile"
```

Then open Undine, review the changeset and **Adopt** it. Undine never applies a changeset for you, and the kit never
does either.

`tile.yaml` holds the tile's names, pins, blocks and specs, with no coordinates. `top_module` is the name Tiny
Tapeout sees; the library's cells keep their own names.

## 3. Prove the blank tile

```sh
python3 -m kit.tt libs/soc_tt_bgr/tile.yaml prepare
```

`prepare` draws the frame and ties every unused output in one changeset, then stops with "changeset N open: review
and apply". Adopt it in Undine, then:

```sh
python3 -m kit.tt libs/soc_tt_bgr/tile.yaml finish
```

`finish` checks the tile's metal connectivity, runs the checks and the sign-off suite, exports the bundle, builds the
TT repository in `tapeout/tt_um_<you>_bgr/` and runs the precheck. It refuses while the `prepare` changeset is still
open. A blank tile should take a few minutes and end with 19/19 (an expectation: this path is new).

## 4. Check the idea fits

Edit `tile.yaml`: the blocks (`sky130_ana_ip/ana_bgr`, `sky130_ana_ip/ana_vbuf`) and `ua[0]` for the output. Then:

```sh
python3 -m kit.tt libs/soc_tt_bgr/tile.yaml feasibility
```

It refuses what a 1.8 V TT analog tile cannot hold: a 3.3 V supply or 3.3 V devices, blocks that do not fit the
area, more nets than pins. It warns about what it can only read from the intents: parts that must be off-chip (a large
low-ESR capacitor) and a load of milliamps through the 500 Ω analog pin. Take the warnings as seriously as the
refusals, and fix the idea before drawing anything.

## 5. Add the blocks with the agent

Ask the agent, for example: "Add the bandgap and the buffer to soc_tt_bgr. The buffered reference on ua[0] must be
1.12 to 1.18 V at 27 °C and drive the 500 Ω analog pin." The agent follows the skill reference `derive.md`:

- it records your requirement with `add_intent`, in your words, and never relaxes a spec without asking;
- it runs `python3 -m kit.tt libs/soc_tt_bgr/tile.yaml gen`, which writes the benches with Tiny Tapeout's pin model and
  seeds the top schematic and intent (files on disk: you see them in `git diff`);
- it runs `sim-plan` and starts the printed `check_specs` calls side by side, with stand-ins first;
- it writes the placement and the routes in `assemble.py`, runs `prepare`, and tells you which changeset to review.

You adopt each changeset, then the agent runs `finish`. Commit the files the kit and the agent wrote once you have read
the diff.

## 6. Post-layout and submission

After sign-off, the agent extracts the tile and runs the post-layout specs from `sim-plan`. This is the slow part:
on the examples a post-layout run took from 15 minutes to almost 10 hours per corner. `kit/README.md` has the table;
plan which corners you need before starting.

The repository in `tapeout/tt_um_<you>_bgr/` is what you push to your Tiny Tapeout project. Its `README.md` says where
each part came from; what to do on the Tiny Tapeout side is in the export bundle's `SUBMIT.md`
(`tapeout/tt-sky130-analog/tt_um_<you>_bgr-<time>/SUBMIT.md`). A passing local precheck is not the final word: Tiny Tapeout's GitHub action is.

## What you did

You derived a design without renaming anything: the fork kept the lock and the history, the blank tile was clean from
the start, and each change went through a changeset you reviewed. To pull fixes of the reference later:

```sh
git pull upstream master
```

For a Caravel SoC, start with `python3 kit/derive.py new-soc LIB --like soc_cf_mcu` and read `docs/caravel.md` of the
project.
