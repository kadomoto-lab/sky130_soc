# kit/caravel: scripts for a Caravel user project

Generic scripts for a ChipFoundry Caravel design (`user_project_wrapper` of chipfoundry/caravel_user_project) built
with Undine. They name no design and no absolute path. Everything design-specific is in one file,
`libs/<lib>/cf.env`, and the external checkouts live under `TAPEOUT_DEPS` (default `~/tapeout-deps`,
`kit/tools/setup_tapeout_deps.sh`). The sign-off is Undine's: `import --prune`, the suite with run-netlist LVS and the
#53 export to a caravel_user_project tree. The kit has no exporter and no netlist converter of its own.

The kit covers only what is generic today. The pad table `libs/<lib>/pads.yaml` generates the pure pad-table copies.
`<prefix>_iomux.sv` and `user_project_wrapper.v` stay hand-written, and `check_pads` compares them with the table.
Macros, die and placement stay in the flow recipes (`flows/*.yaml`) until a second Caravel design exists.

## Steps (plan section 4.2)

K = kit command, A = agent through the Undine skill, H = human.

| Step | Command | Driver | Time |
|---|---|---|---|
| derive | `python -m kit.derive new-soc LIB --like soc_cf_mcu` (RTL skeleton: `python -m kit.caravel.skeleton`) | K, H applies | s |
| edit | pads.yaml, core RTL from the skeleton, intents, fw | H + A | design time |
| pads | `python -m kit.caravel.pads` then `python -m kit.caravel.check_pads` | K | s |
| fw | `python3 kit/fw/build.py` (hex, testbenches, loader image header) | K | s |
| sim | `lint_rtl`, `run_rtl_sim` per testbench | A | s-min |
| pins, SDC | `python -m kit.caravel.pins <macro>`, `python -m kit.caravel.sdc <macro>` | K | s |
| macros | `check_flow`, `run_librelane` per macro (in a changeset) | A | 20-40 min each |
| macro-sta | `kit/caravel/macro_sta.sh` | K | ~2 min |
| rows | trial wrapper run (cancel after fill insertion), then `klayout -b -r kit/caravel/rows.py ...` | K→A | ~30 min |
| wrapper | `run_librelane user_project_wrapper` | A | ~18 min |
| apply | the human applies the changeset | H | - |
| signoff | `kit/caravel/wrapper_sta.sh`, then `import --prune`, suite, #53 export (below) | A | ~40 min |
| gl | `kit/caravel/gl_sim.sh` | K | 3-7 min |
| caravel | `kit/caravel/caravel_sim.sh` | K | ~77 min |
| precheck | `kit/caravel/precheck.sh` (and `--lvs`) | K | ~1 h |

Every command takes `--lib LIB`. It defaults to `$CF_LIB`, else the one library that has a `cf.env`. The shell
scripts also take `--dry-run`, which checks the inputs and prints the container command instead of running it.
A relative `--out` / `--tree` is taken from the current directory; a directory outside `$HOME`, the project and
`TAPEOUT_DEPS` (an `--out`, a run, a PDK) is mounted into the container too (`CF_MOUNTS` adds more). Paths with
blanks are not supported in the OpenSTA scripts (Tcl).

### Where to run

- The Python tools (`pads`, `check_pads`, `pins`, `sdc`, `skeleton`, `kit/fw/build.py`) read YAML, so they need
  PyYAML. Run them in Undine's pixi env from the project root:
  `pixi run --manifest-path $UNDINE_SRC/pixi.toml python -m kit.caravel.pads` (kit/README.md).
  `vpp.py`, `cfenv.py` and `sdc.py` use only the standard library.
- The shell scripts need bash, python3 (standard library) and podman. They run Icarus Verilog and OpenSTA in
  `LIBRELANE_IMAGE`, and the Caravel simulation and cf-precheck in `MPW_PRECHECK_IMAGE`.
- `rows.py` is a KLayout script (`klayout -b`).
- The tests: `python -m pytest kit/tests/test_caravel_*.py` (pixi env). Those that need `TAPEOUT_DEPS` or the
  library's `cf.env` skip without them.

## Pinned images

`kit/env.py` holds the pins, and `python3 -m kit.env pins` prints them. `lib.sh` reads them from there, and `cf.env`
may override them with `CF_PRECHECK_IMAGE` and `CF_LIBRELANE_IMAGE`.

- `MPW_PRECHECK_IMAGE = docker.io/chipfoundry/mpw_precheck@sha256:14e87a52...0841`: ChipFoundry's precheck image, by
  digest. It holds iverilog and the RISC-V gcc for the Caravel simulation, and the golden Caravel in `/opt/caravel`.
- `LIBRELANE_IMAGE = ghcr.io/librelane/librelane@sha256:24640bd6...` (LibreLane 3.0.17): Icarus and OpenSTA.

## The files

| File | Does |
|---|---|
| `pads.py` | pads.yaml → `user_defines.v` (the #53 export's user_defines), the loader's pad-mode header (`<prefix>_pads_setup()`), the testbench pad model, the datasheet pin table. `--check` compares without writing. |
| `gencheck.py` | the `--check` of pads, pins, sdc and fw: up to date, DIFFERS, missing, or "not kit-owned yet, same content apart from its leading comment (adopt it once: --adopt)" (consistent; exit 0). |
| `check_pads.py` | checks iomux.sv (io_out / io_oeb / io_in per pad), the core's `IO_IN_USED`, the wrapper's io wiring and user_defines.v against pads.yaml. Exit 0 = consistent, 1 = differences, 2 = cannot check: an unreadable style, a file named or set in cf.env that does not exist, or no file at all (an unset key falls back to its default location and is skipped with a note when nothing is there). |
| `pins.py` | a macro's LibreLane pin order: `S=caravel` (the template DEF's edge order), `E=pads` (io_in/out/oeb per pad), `N=mirror:FILE` (a neighbour macro's side, with prefix and virtual slots). |
| `sdc.py` | the macro's signoff and PnR SDC: the template's Caravel boundary (input/output delays, loads, transitions clamped by `CF_SDC_MAX_INPUT_TRANSITION`) on the macro's ports, plus `flows/<macro>_extra.sdc`. `--sta` writes the top SDC of macro_sta.sh. |
| `rows.py` | the row-islands `FP_OBSTRUCTIONS` block of the wrapper flow (below). |
| `macro_sta.sh` | multi-corner STA of the hardened macros wired as the wrapper RTL wires them, before the wrapper exists. Exit 1 (and a FAIL line) on a negative slack, a missing corner or an OpenSTA error. |
| `wrapper_sta.sh` | per-corner interface timing of a wrapper run (setup and hold overall, at the Caravel ports, into and out of each macro, slew and cap violators). Exit 1 (and a FAIL line) on a negative slack, a missing corner, an OpenSTA error or a slew/cap violator. |
| `gl_sim.sh` | a gate-level simulation of the wrapper run (or of a pilot: `--nl CELL=FILE`) with Icarus and the PDK's functional models. |
| `caravel_sim.sh` | builds the loader (`verilog/dv/<test>/<test>.c`, management-core firmware) and runs the full-chip Caravel simulation of an exported tree with the user project at gate level. "Passed" in the log means pass. |
| `precheck.sh` | cf-precheck from the local checkout `CF_PRECHECK_SRC`, in the pinned image. Nothing is uploaded: `cf precheck` of chipfoundry-cli is not used. `--lvs` runs the lvs check alone with the LVS PDK, on a hard-linked copy of the tree (its `.cf/` copied, not linked, so the full run's `.cf/project.json` stays). |
| `skeleton.py`, `rtl/*.in` | the RTL skeleton of a new SoC (`<prefix>_pin_in`, `_wb`, `_ram`, `_iomux`, `_core`) and its pads.yaml. Seeded once, design-owned afterwards. |
| `sta_verdict.py` | the PASS / FAIL of the two STA reports (standard library). |
| `lib.sh`, `cfenv.py`, `vpp.py` | shared code: reading cf.env (bash and Python see the same values and defaults), and a small Verilog preprocessor and port reader. |
| `cf.env.example` | every key, with soc_cf_mcu's values. |
| `../fw/` | `crt0.S`, `link.ld.in`, `loader.c.in` and `build.py`: builds the user-CPU programs into `.hex`, the testbenches (`@IMAGE@`, `@TB_PADS@`, ...) and the loader's image header, and `--seed-loader DIR` seeds the management-core loader. `@TB_PADS@` is the default board (pads.yaml's `tb:` levels and loopbacks), rendered only into the templates that have the line. |

Generated files are kit-owned through `kit/owners.py`: each has a header with its generator and hash, and a file
that was edited by hand is refused. The `.cfg` and `.hex` files have no header (LibreLane reads `#` lines as sides),
so their hashes are kept in `.kit-hashes.json`. The first run over files written before the kit needs `--adopt`, once.

### The testbench pad model (`@TB_PADS@`)

A testbench template (`<tb>.sv.in` in `CF_FW_DIR`) gets the pads.yaml board by a line `  @TB_PADS@` in place of its
inline pad model. Use it only in a testbench whose board is that default board (soc_cf_mcu: `tb_cf_mcu_soc` only).
A testbench with a board of its own keeps its inline model and has no `@TB_PADS@` line: `tb_cf_mcu_periph` drives
MISO from ~MOSI, has an I2C slave on io[15]/[16] and no gpio loopback, and the default board would give it MISO 0, a
pulled-up I2C bus with no slave and the gpio loopback.

## cf.env keys

`libs/<lib>/cf.env` is bash (`KEY=value`, sourced with `set -a`). While it is read, `PRJ`, `LIB` and `TAPEOUT_DEPS`
are set. A relative path is taken from the project root. Do not write absolute `/home` paths: use `$TAPEOUT_DEPS`,
`$HOME` or a project-relative path. `cf.env.example` has every key with soc_cf_mcu's values.

| Key | Read by | Default |
|---|---|---|
| `CF_DESIGN` | all (output folder) | the library |
| `CF_PREFIX` | pads, skeleton, fw | the library |
| `CF_CLOCK_PORT` | sdc, macro_sta | `wb_clk_i` |
| `CF_CLOCK_PERIOD` | macro_sta (ns) | required |
| `CF_MACROS` | macro_sta (`cell[:flow] ...`) | wrapper cells that have a flow |
| `CF_WRAPPER_FLOW` | gl_sim, wrapper_sta | `user_project_wrapper` |
| `CF_WRAPPER_V` | check_pads, macro_sta | `libs/$LIB/user_project_wrapper/user_project_wrapper.v` |
| `CF_WRAPPER_RUN` | gl_sim, wrapper_sta | the newest finished wrapper run (with a warning) |
| `CF_MACRO_RUN_<cell>` | macro_sta | the newest finished run of the macro's flow |
| `CF_PADS` | pads, check_pads, fw | `libs/$LIB/pads.yaml` |
| `CF_IOMUX`, `CF_CORE` | check_pads | `libs/$LIB/<prefix>_iomux/…`, `<prefix>_core/…` |
| `CF_USER_DEFINES`, `CF_PADS_HEADER`, `CF_TB_PADS`, `CF_DATASHEET` | pads (outputs) | unset = not written |
| `CF_PINS_<macro>`, `CF_PINS_OUT_<macro>` | pins | -, `flows/<macro>.pin_order.cfg` |
| `CF_SDC_MAX_INPUT_TRANSITION`, `CF_SDC_RESET_DRIVER` | sdc | no clamp, `sky130_fd_sc_hd__inv_2` |
| `CF_FW_DIR`, `CF_FW_PROGRAMS`, `CF_RAM_WORDS` | fw | required |
| `CF_FW_F_CLK`, `CF_FW_BAUD` | fw | 10 MHz, 9600 |
| `CF_FW_IMAGE_HEADER`, `CF_FW_BUILD` | fw | -, `$CF_OUT/fw` |
| `CF_MGMT_ID`, `CF_WB_BASE`, `CF_LOADER_FLAG` | fw `--seed-loader` | -, `0x30000000`, `0xAB6` |
| `CF_GCC_PREFIX` | fw, caravel_sim | PATH, then the xPack under `$TAPEOUT_DEPS` or `~/opt/xpack` |
| `CF_GL_TBS`, `CF_GL_PASS`, `CF_GL_EXTRA_<tb>`, `CF_GL_REPLACE`, `CF_GL_RTL` | gl_sim | -, `PASS`, -, -, - |
| `CF_DV_TEST` | caravel_sim, fw | `<prefix>_boot` |
| `CF_STA_CORNERS`, `CF_MACRO_STA_CORNERS` | wrapper_sta, macro_sta | all 9; nom ff/tt/ss, min_ff, max_ss |
| `CF_TEMPLATE` | pins, sdc, macro_sta | `$TAPEOUT_DEPS/caravel_user_project` |
| `CF_MCW` | caravel_sim | `$TAPEOUT_DEPS/mgmt_core_wrapper` |
| `CF_PRECHECK_SRC` | precheck | `$TAPEOUT_DEPS/src/cf-precheck` |
| `CF_PDK_PRECHECK`, `CF_PDK_LVS` | precheck, caravel_sim | `$TAPEOUT_DEPS/pdks{,-lvs}/sky130A`, else the one `ciel/sky130/versions/*/sky130A` there |
| `CF_PRECHECK_IMAGE`, `CF_LIBRELANE_IMAGE` | the containers | kit/env.py pins |
| `CF_RUNS`, `CF_OUT`, `CF_DEPS`, `CF_MOUNTS` | all | `runs`, `tapeout/$CF_DESIGN`, `.undine/deps`, - |

## Row islands (rows.py)

A wrapper whose resizer puts repeaters or diodes on the long pad, Wishbone or LA wires needs standard-cell rows.
Rows over the whole 2920 x 3520 µm user area give ~870k instances (mostly fillers and taps). Magic then reads them for
more than half an hour in every DRC step of LibreLane, the sign-off and cf-precheck. So keep rows only where cells go:

1. Run the wrapper flow once with rows everywhere: the trial run. Cancel it after fill insertion.
2. Run
   `klayout -b -r kit/caravel/rows.py -rd deffile=runs/<trial>/runs/undine/<nn>-openroad-fillinsertion/user_project_wrapper.def -rd flow=flows/user_project_wrapper.yaml`.
   It keeps rows only in boxes around the cells the trial placed. Each box spans the nearest vccd1 / vssd1 met4 strap
   pair, is 12 rows high and is kept 15 µm clear of the macros. Pieces narrower than 20 µm are dropped. All else
   becomes the block between `# BEGIN FP_OBSTRUCTIONS` and `# END FP_OBSTRUCTIONS` of the flow. Use `-rd out=F` to
   write the block to a file instead.
3. Run the wrapper flow for real. The repeaters land in the same places, because the macro pins and the wrapper pins
   do not move.

Rerun the trial whenever the macros, their pins or their positions change. soc_cf_mcu: 407 cells, 168 boxes,
0.28 mm² of rows.

## Sign-off with Undine (#53)

After the human has applied the changeset with the wrapper run:

1. `wrapper_sta.sh --run <job>`: the interface timing per corner (the report goes to `$CF_OUT/`).
2. Import the run with pruning, so the layout holds only the run's cells: `import --prune`.
3. Run the suite. Its LVS is run-netlist LVS of the wrapper against the run's netlist.
4. The #53 export, `POST /api/p/<project>/l/<lib>/tapeout/user_project_wrapper/export` with
   `{"target": "chipfoundry-caravel", "params": {"template": "$TAPEOUT_DEPS/caravel_user_project",
   "run": "<job>", "user_defines": "<CF_USER_DEFINES>", "dv": ["<the caravel_dv/<test> folder>"]}}`.
   It writes `tapeout/chipfoundry-caravel/user_project_wrapper-<time>/caravel_user_project`.
5. `caravel_sim.sh` and `precheck.sh` take the newest such tree by default (`--tree` to choose).

## Not here (deferred until a second Caravel design)

- `soc.yaml` (macros, die, placement): these stay in the flow recipes.
- A generated iomux or wrapper: these are hand-written and checked by `check_pads`.
