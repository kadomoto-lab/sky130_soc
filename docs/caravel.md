# A Caravel user-project SoC

Draft of the Undine skill reference `references/caravel.md`. It lives in sky130_soc until it moves into Undine (U5).
The worked example is `libs/soc_cf_mcu` (cf_rv32_mcu: an RV32I microcontroller in `user_project_wrapper`, two
hardened macros, loaded by the management core). The generic scripts are in `kit/caravel/`, the firmware skeleton in
`kit/fw/`, and [`kit/caravel/README.md`](../kit/caravel/README.md) lists every script and `cf.env` key. Read Undine's
guide `docs/guide/tapeout.md` (section "ChipFoundry - Caravel user project") and [long-jobs.md](long-jobs.md) with
this.

## Steps and times

Measured on the example (LibreLane 3.0.17 through Undine, one 2920 x 3520 um wrapper, two macros). K = kit script,
A = agent through Undine's tools, H = the person. The scripts read the design's settings from `libs/<lib>/cf.env`
(see `kit/caravel/cf.env.example`) and `TAPEOUT_DEPS`; every shell script takes `--lib LIB` and `--dry-run`.
`python3` is Undine's Python, as in `kit/README.md`.

| Step | What | Who | Time |
|---|---|---|---|
| derive | `python3 kit/derive.py new-soc LIB --like soc_cf_mcu [--prefix P] [--design NAME]` (changeset with `create_library`; seeds the RTL skeleton cells, `pads.yaml`, `cf.env` from `kit/caravel/cf.env.example` with `CF_WRAPPER_FLOW=<P>_user_project_wrapper`, and the flow recipes renamed to the new prefix, the wrapper's as `flows/<P>_user_project_wrapper.yaml`); commit them before H applies | K, H applies | seconds |
| edit | `pads.yaml`, the core RTL from the skeleton, intents, firmware; `cf.env` (seeded; check every value, the macro runs once they exist) | H + A | design time |
| pads | `python3 -m kit.caravel.pads --lib LIB` (user_defines.v, loader pad header, tb pad model, datasheet table), then `python3 -m kit.caravel.check_pads --lib LIB` (iomux, wrapper and core against `pads.yaml`) | K | seconds |
| fw | `python3 kit/fw/build.py --lib LIB` (programs, `.hex`, loader image header, testbenches from `.sv.in`) | K | seconds |
| sim | `lint_rtl`, `run_rtl_sim` per testbench | A | seconds to minutes |
| pins, SDC | `python3 -m kit.caravel.pins MACRO --lib LIB`, `python3 -m kit.caravel.sdc MACRO --lib LIB` (pin order, boundary SDC from the template's `signoff.sdc`) | K | seconds |
| macros | `check_flow`, `run_librelane` per macro, in a changeset | A | core 20-38 min, RAM 21 min per run; plus tuning runs |
| macro STA | `kit/caravel/macro_sta.sh --lib LIB --run CELL=JOB ...`: the macros wired as the wrapper wires them, with the Caravel boundary, before any wrapper exists | K | minutes |
| rows | a full-row trial wrapper run (cancel it after fill insertion), then `klayout -b -r kit/caravel/rows.py -rd deffile=<the trial's fill-insertion DEF> -rd flow=flows/<P>_user_project_wrapper.yaml` writes `FP_OBSTRUCTIONS` | K + A | about 45 min (the example's trial ran 43 min until cancelled) |
| wrapper | `run_librelane` with the wrapper flow `<P>_user_project_wrapper` | A | 18 min |
| apply | the person applies the changeset | H | - |
| sign-off | `kit/caravel/wrapper_sta.sh --lib LIB --run JOB`, `undine import --prune`, the suite (Magic DRC 26 min, antenna 19 min, LVS against the run netlist 38 min by Undine's guide, 45-97 min in this project's job records, in parallel), the export with the repository tree | A | about 1-1.5 h (the LVS is the longest) |
| gl | `kit/caravel/gl_sim.sh --lib LIB --tb TB --run JOB`, the system tests at gate level | K | 3-8 min each |
| caravel | `kit/caravel/caravel_sim.sh --lib LIB --tree DIR --test NAME`, the Caravel boot test (loader from SPI flash) | K | about 77 min |
| precheck | `kit/caravel/precheck.sh --lib LIB --tree DIR -- --magic-drc` (cf-precheck in ChipFoundry's pinned image; `--lvs` with the template's LVS PDK) | K | about 1 h |

Start the macro runs as soon as the RTL is final, side by side; write the README while they run.

## Wrapper recipe

- **Two big macros, not many small ones.** Small macros miss the wrapper's 180 um met5 stripe pitch, and every
  macro-to-macro net becomes a wrapper wire (no CTS, slew, antenna). One flat logic macro plus the RAM.
- **Re-harden a package macro under your own name** (`cf_mcu_ram` = `dig_ram_sp`): its GDS name would clash with the
  package cell, and the Caravel macro needs `vccd1` / `vssd1` pins.
- **Abutting pins.** Pins line up across a gap only with equal die widths, equal x, and the neighbour's pin order with
  `$1` for its unused slots (`kit/caravel/pins.py`).
- **No logic and no `assign` in the wrapper** (LibreLane's `Checker.NetlistAssignStatements`; the wrapper flow only
  elaborates it). Every wrapper output comes from a macro.
- **Unused `io_in` bits stay unconnected.** Wired to macro pins they get repeaters whose gates float on output pads,
  and cf-precheck's OEB check fails. Leave them as undriven wires.
- **Rows only where repeaters go.** The template's wrapper has no taps, rails, fill or antenna repair, and the pad
  wires are 3-5 mm (slews up to 3.3 ns tt / 4.3 ns ss). Rows over the whole user area made 868k instances and Magic
  DRC did not finish in 28 min. So: a full-row trial run, then `rows.py` keeps 12-row islands around the placed
  repeaters, widened to span a `vccd1` / `vssd1` strap pair (else PSM-0069), 15 um clear of the macros, no piece
  under 20 um (else DPL-0004), and writes the rest as `FP_OBSTRUCTIONS`. Re-run the trial and `rows.py` whenever the
  macros, their pins or the positions change.
- **Repair.** Post-GPL repair only (post-GRT repair stopped with RSZ-0074). Diode-only antenna repair:
  `GRT_ANTENNA_REPAIR_DIODE_ONLY`, `DRT_ANTENNA_REPAIR_DIODE_ONLY` and `DRT_ANTENNA_REPAIR_JUMPER_ONLY: false` (its
  default is true; both true stop with GRT-0294). Jumpers satisfy OpenROAD but show up as Magic antenna findings
  (44 on the example).
- `GRT_LAYER_ADJUSTMENTS` moves long pad wires off met1 / met2.

## Gotchas

Macro timing at the Caravel boundary:
1. Caravel's minimum input delays (0.18 ns `la_data_in` to 1.86 ns) are far below a macro's clock insertion delay
   (1.5-3.4 ns), and the wrapper cannot add hold buffers. Hold buffers inside the macro did not route. Sample every
   Caravel input on the falling edge of `wb_clk_i`: the hold check becomes a half-period one. The testbenches' bus
   models must then drive 1 ns after the rising edge, as Caravel does, or they race the new flops.
2. LibreLane's `base.sdc` (8 ns, min = max) hides problem 1. Write the macro SDC from the template's `signoff.sdc`
   with min and max separately (`kit/caravel/sdc.py`), and clamp input transitions to the macro's limit.
3. In OpenROAD Tcl, `set clocks [create_clock ...]` returns nothing, so every `-clock $clocks` constraint is dropped in
   silence. Use `get_clocks`.
4. Allowing `dlygate4sd3_1` as a hold buffer lets the resizer use it as a fanout buffer on the reset tree (setup
   -4.6 ns at ss).
5. Hold closes at max_ff only if max_ff is in `RSZ_CORNERS`.
6. A flop RAM's input-hold repair margin applies to all of its storage flops (20,399 buffers). Put a false-path hold
   on the RAM's inputs in its SDC and check that interface in the wrapper STA (`wrapper_sta.sh`).
7. Equal-x, equal-width macros with 15 um between them keep the inter-macro nets straight; the wrapper has no clock tree
   between the macros, so leave skew margin (the example runs 40 ns where the package CPU does 20).

Antenna and pins:
8. A long pad wire into a small gate breaks the antenna rule with no rows for diodes. An `inv_16` + `inv_2` input stage
   (`cf_mcu_pin_in`, `(* keep *)`, `DESIGN_REPAIR_BUFFER_INPUT_PORTS: false`, `RSZ_DONT_TOUCH_RX`) raises the pin gate
   area from 0.68 to 4.39 um² (+0.035 pF on the pad wire).
9. Heuristic diodes in the core: threshold 90 um gave 14,965 diodes and routing failed, 500 gave none, 250 gave 5 and
   a clean result.
10. Magic's antenna check counts metal that reaches the gate only through a higher layer. One such finding remained
    on the example (ratio 2157.6, OpenROAD 0); the suite's `process_order` evidence (`not_connected`, `on_gate_um`)
    says which. Confirm with OpenROAD's report before waiving.
11. LibreLane reads every `#` token in a pin-order file as a side; Undine refuses such a file.

Simulation and precheck:
12. Verilator mis-simulates LibreLane netlists (the CPU's first `jal` went to the wrong address). Use Icarus for gate
    level (`gl_sim.sh`); it needs small testbench edits (an unpacked-array localparam, `string.len()`, an enum cast),
    which the script makes on copies.
13. `cf precheck` (the CLI) uploads its results. Run cf-precheck from source in the `mpw_precheck` image
    (`kit/caravel/precheck.sh`, image pinned).
14. Three PDK versions are in play: `8afc8346` (build), `3e0e31dc` (cf-precheck DRC / XOR), `6d4d1178` (the template's
    LVS). Their standard cells differ in 5 of 446 cells, on non-mask layers only.
15. The Caravel boot test runs the loader from flash, about 0.1 ms per RAM-window write: 77 min of wall time, a 160 ms
    timeout. Read progress through housekeeping (`mgmt_gpio_data`): user pads carry the design's signals.
16. Define `MPRJ_IO_PADS` in the wrapper under `ifndef`, so Undine's simulation needs no `defines.v`. Give logic that
    reads the CPU reset as data its own reset-release chain (Verilator SYNCASYNCNET).
17. The firmware's UART divisor follows `--f-clk`; build for the clock the test runs.
18. Keep the generated `.hex` files committed: a checkout without a RISC-V gcc (the Docker image) can still simulate.

Sign-off on Undine main (`ae4d681`):
- The wrapper LVS compares the layout with the powered netlists of the LibreLane run whose GDS is the imported layout
  (Magic + Netgen, flat; 708k devices: 38 min in Undine's guide `docs/guide/tapeout.md`, 45-97 min in this project's
  job records). Two wrapper ports joined by one net cannot be matched: drive each
  port from its own buffer.
- `undine import --prune` deletes the old prefixed standard-cell copies (`SB_`, `KW_`, ...) a new import leaves
  unplaced; nothing else is deleted.
- The export with `template` (a caravel_user_project checkout), `user_defines` and `dv` writes the repository tree
  (`caravel_user_project/`) with sha256 hashes; `SUBMIT.md` gives the cf-precheck command. Undine does not run
  cf-precheck: run `kit/caravel/precheck.sh`.
- Board pulls are the design's to state: inputs without a pull (UART rx, an interrupt pin, open-drain I2C) need them
  on the board.
- The run-netlist LVS leaves fill, tap, decap and antenna-diode cells out of both sides (the example: 708,079 devices,
  no diode class). Only cf-precheck's LVS of the exported tree compares the diode connections; run it
  (`kit/caravel/precheck.sh`), and do not call the two the same result.
- The exported tree's `config.json` MACROS entries have `nl` but no `pnl`, and the export drops exact-duplicate labels
  in standard-cell variants (KLayout XOR against the run's GDS stays 0).
- KLayout 0.29.12 in the `mpw_precheck` image can crash (signal 11) in the FEOL check at a different rule each time;
  rerun that check alone (`kit/caravel/precheck.sh -- klayout_feol`) before suspecting the layout.
- The template's `make verify-*-rtl` compiles SystemVerilog without `-g2012`; use `kit/caravel/caravel_sim.sh`.
- `update_intent` / `set_intent_*` rewrite the whole intent YAML (comments, order): review the diff, not just the
  changed item.
