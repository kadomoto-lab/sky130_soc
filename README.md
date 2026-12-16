# sky130_soc

Three tape-out-ready sky130 designs built with [Undine](https://github.com/kadomoto-lab/undine-eda) (AI agents doing
the design work, a human reviewing and applying every change) from the [sky130_ip](https://github.com/kadomoto-lab/sky130_ip)
packages: an 8-bit SAR ADC and an integer-N PLL as Tiny Tapeout analog tiles, and an RV32I microcontroller in the
ChipFoundry Caravel user area. The repository is also a **template**: fork it, and a new SoC only makes the
difference, not a design from zero.

[日本語](README.ja.md)

## Status, said plainly

- **Nothing has been submitted or fabricated.** There is no silicon and no measurement; every number below is from
  simulation.
- **"Tape-out-ready" means**: Undine's sign-off suite for the target passes, with the exceptions stated per design
  (A and B: clean, no waiver; C: DRC 0 and LVS match, one Magic antenna finding accepted as a false positive); the
  Tiny Tapeout precheck passes locally, 19 of 19 checks (A, B); the ChipFoundry precheck passes locally, 16 of 16,
  and its LVS of the exported tree matches (C). The shuttles' own CI has not run these designs; the local TT precheck uses the Undine image's
  KLayout and Magic, not the versions TT's CI uses.
- **Pre-silicon simulation only**, at the corners each table states: schematic simulations over tt / ss / ff x
  -40 / 27 / 125 C, post-layout at a stated subset.
- **Decisions the designer (the human) took**, which the results depend on:
  - SAR: the DC accuracy spec (s3) is the error *after a two-point calibration* at codes 17 and 240; uncalibrated
    the tile promises 2 LSB (s4). The reason: the gain error comes from the package C-DAC's own top-plate
    parasitic, and the bench has to calibrate the pin impedance out anyway.
  - SAR: post-layout runs cover 5 of the 9 corners (tt 27 C, ss / ff x -40 / 125 C); each takes 1.5 to 10 hours.
  - SAR: the C-DAC's VREFN is tied to VGND by design.
  - PLL: the supported reference range is 6.9 to 9.5 MHz, and the 10 us lock-time targets hold in the schematic
    only; post-layout the loop locks everywhere in that range, more slowly in the cold.
  - MCU: the one Magic antenna finding (`wire227/A`) is accepted as a false positive of Magic's check (analysed in
    the library README; OpenROAD's check and cf-precheck pass).
- **Build path per library.** Both Tiny Tapeout tiles are built by the kit (`kit.tt` `prepare` / `finish`; their
  legacy scripts are deleted). Each tile's kit `finish` ran on the real library on 2026-12-14:
  - **SAR**, after cs-ea795a: sign-off suite 8/8 fresh, TT precheck 19 / 19, the new export XOR-empty against the
    published one on 38 layers (layout unchanged, so no post-layout refresh).
  - **PLL**, after cs-89c4f4 (tile cell `tt_pll`, TT name still `tt_um_kadomoto_pll`): suite 8/8 fresh, TT precheck
    19 / 19, XOR-empty on 42 layers; its post-layout tt 27 C lock run repeats the published lock time
    (`evidence/soc_tt_pll/derive-proof.json`, `switch`).

  So `tapeout/tt_um_kadomoto_sar8/` and `tapeout/tt_um_kadomoto_pll/` are the kit's repositories. The MCU has its own
  path: the kit's Caravel scripts and Undine's Caravel export. The scratch copies `soc_tt_sar_k` and `soc_tt_pll_k`
  (`scratch: true`), which proved the kit rebuilds each tile, are removed.

  | Library | Built by |
  |---|---|
  | `soc_tt_sar` | `kit.tt` (`libs/soc_tt_sar/tile.yaml` and its hooks; kit finish 2026-12-14, `evidence/soc_tt_sar/derive-proof.json` `real_finish`) |
  | `soc_tt_pll` | `kit.tt` (`libs/soc_tt_pll/tile.yaml` and its hooks, cell `tt_pll`, TT name `tt_um_kadomoto_pll`; kit finish 2026-12-14, `evidence/soc_tt_pll/derive-proof.json` `switch`) |
  | `soc_cf_mcu` | its own: `kit/caravel`, `kit/fw` (LibreLane flows in `flows/`, settings in `libs/soc_cf_mcu/cf.env`) |

## The three designs

| | A: `tt_um_kadomoto_sar8` | B: `tt_um_kadomoto_pll` | C: `cf_rv32_mcu` |
|---|---|---|---|
| Target | Tiny Tapeout analog, 1x2 tiles, 1.8 V | Tiny Tapeout analog, 2x2 tiles, 1.8 V | ChipFoundry Caravel user project (`user_project_wrapper`) |
| Function | 8-bit charge-redistribution SAR ADC, 10 MHz clock, 1 MS/s, code on `uo_out` | integer-N charge-pump PLL, VCO = 8 x div x clk (N = 16 / 24 / 32) | RV32I MCU: UART, GPIO, SPI and I2C masters, timer with 4 PWM, watchdog, interrupt controller, mailbox to the management core, 1 KiB RAM |
| Library | [`libs/soc_tt_sar`](libs/soc_tt_sar/README.md) | [`libs/soc_tt_pll`](libs/soc_tt_pll/README.md) | [`libs/soc_cf_mcu`](libs/soc_cf_mcu/README.md) |
| Sign-off | Undine `tt-sky130-analog` suite clean, no waiver; TT precheck 19 / 19 (local) | Undine `tt-sky130-analog` suite clean, no waiver; TT precheck 19 / 19 (local) | Undine `chipfoundry-caravel` suite: DRC 0, LVS match, Magic antenna 1 (`wire227/A`, accepted false positive); cf-precheck 16 / 16 and its LVS (local) |

Key results, each with its source in [`evidence/`](evidence/README.md):

| | Result | Conditions | Source |
|---|---|---|---|
| A | analog DC error after the two-point calibration 0.17 LSB (spec 0.5 LSB) | post-layout, tt 27 C; 0.13 .. 0.20 LSB at the 4 other corners run | [summary](evidence/soc_tt_sar/summary.md) |
| A | uncalibrated code error <= 2 LSB (s4) | post-layout, the 5 corners run; 1 LSB at all 9 schematic corners | [summary](evidence/soc_tt_sar/summary.md) |
| A | DNL within +-0.25 LSB (the step size), codes 124 .. 132 | post-layout full ramp, tt 27 C | [summary](evidence/soc_tt_sar/summary.md) |
| A | VDPWR 35.8 uA, VREFP 5.93 uA | post-layout, tt 27 C, continuous conversion | [summary](evidence/soc_tt_sar/summary.md) |
| B | 62 / 62 tile specs met | schematic (the lock specs at tt / ss / ff x -40 / 27 / 125 C) | [summary](evidence/soc_tt_pll/summary.md) |
| B | lock (frequency within 0.01 %) <= 15.2 us; 9.65 us at tt 27 C | post-layout, all 5 corners x -40 / 27 / 125 C, clk 6.9 .. 9.5 MHz | [summary](evidence/soc_tt_pll/summary.md) |
| B | VCTRL ripple <= 0.83 mV, static phase offset <= 204 ps | post-layout | [summary](evidence/soc_tt_pll/summary.md) |
| C | setup and hold met, 0 slew / cap violations, 40 ns clock | wrapper STA, 9 corners, extracted parasitics | [sta](evidence/soc_cf_mcu/sta.md) |
| C | gate-level system tests PASS; Caravel boot test PASS (program loaded from SPI flash by the management core, CPU transcript and done marker) | Icarus, functional models, user project at gate level | [sim](evidence/soc_cf_mcu/sim/) |
| C | Magic + Netgen LVS: circuits match uniquely | whole wrapper against the LibreLane run's netlist (fill, tap, decap and antenna diode cells left out on both sides); cf-precheck's LVS of the exported tree, diodes included, matches too | [lvs](evidence/soc_cf_mcu/lvs.out.tail), [signoff](evidence/soc_cf_mcu/signoff.md), [precheck](evidence/soc_cf_mcu/precheck.md) |

<table><tr>
<td><img src="libs/soc_tt_sar/docs/tt_sar8_layout.png" alt="tt_sar8 tile layout" width="260"></td>
<td><img src="libs/soc_tt_pll/docs/tt_pll_layout.png" alt="PLL tile layout" width="300"></td>
<td><img src="libs/soc_cf_mcu/docs/user_project_wrapper.png" alt="cf_rv32_mcu user_project_wrapper" width="220"></td>
</tr><tr><td>A: 161 x 225.76 um</td><td>B: 334.88 x 225.76 um</td><td>C: 2920 x 3520 um</td></tr></table>

## How it was built

Each design was made in Undine by an agent through Undine's tools (schematics, specs as intents, simulations,
layout, LibreLane hardening, sign-off, export), with the human reviewing and applying each changeset. Agent wall
time: about 7 + 19 + 4.5 h for A (phase 1, phase 2, the s3 re-spec), 10.5 h for B, 1.5 days for C
([history](docs/history/)). **Simulation, not layout, was the critical path**: a post-layout DC run of the SAR
takes up to 9.7 h, the PLL's simulations added up to 234 CPU-hours. The full stories, review findings and job ids
are in [`docs/history/`](docs/history/README.md); one-off analyses that support a decision are in
[`investigations/`](investigations/README.md). Commit hashes cited there and in `evidence/` are from the
development history before publication, squashed into the first public commit
([why](docs/history/README.md#commit-hashes)).

## Use it as a template

The template is the repository itself (fork it), with a small kit in `kit/` for what the examples share and one
library per design. See [`kit/README.md`](kit/README.md) for the details and the Undine tutorial for a guided walk
(TODO(link): `derive-soc.md` once it is in Undine's docs).

```
git clone https://github.com/<you>/sky130_soc  $UNDINE_ROOT/my_soc
cd $UNDINE_ROOT/my_soc
python3 kit/derive.py --project my_soc            # name, git-setup, pkg sync, then doctor
python3 kit/derive.py new-tile soc_tt_bgr --blank --tiles 1x2 --top tt_um_alice_bgr
#   -> opens a changeset "create soc_tt_bgr"; you review and apply it in Undine
python3 -m kit.tt libs/soc_tt_bgr/tile.yaml prepare   # blank tile: frame, ties -> changeset open; you apply it
python3 -m kit.tt libs/soc_tt_bgr/tile.yaml finish    # check, sign-off, export, precheck 19/19
# then add one block at a time: tile.yaml (pins, blocks, macros), assemble.py (placement, routes), specs (add_intent)
python3 -m kit.tt libs/soc_tt_bgr/tile.yaml feasibility
python3 -m kit.tt libs/soc_tt_bgr/tile.yaml sim-plan  # prints the check_specs calls for the agent
```

The kit never applies a changeset: every layout or library change waits for you (Undine's review step). Files the
kit generates carry a "generated, do not edit" header and are hash-guarded; files that belong to the design (the top
schematic, its specs, the cores) are written once and afterwards only checked.

**What a TT analog tile can hold.** The kit's `feasibility` step refuses a design that does not fit: only the
1.8 V template is supported (no 3.3 V supply, no g5v0d10v5 devices); the analog pins go through about 500 Ohm and a
few pF, so no low-ESR external capacitor or mA load is possible through `ua`; on-chip capacitors cost area
(about 0.5 mm^2 per nF of MIM); the blocks must fit the tile (about 161 x 225 um per 1x2); the nets must fit the
pins (8 `ui`, 8 `uo`, 8 `uio`, 6 `ua`). A bandgap with a 1.8 V buffer fits; an LDO with an external capacitor
does not.

| Step | Who | Time |
|---|---|---|
| derive (`new-tile`), apply | kit, human | seconds |
| blank proof (`prepare`, apply, `finish`) | kit, human | minutes |
| edit: pins, blocks, macros, placement, specs | human + agent | design time |
| `feasibility`, `gen` | kit | seconds |
| simulations (`sim-plan`, run by the agent) | agent | 0.5-2 h per schematic pass |
| `prepare` (blocks, macros, assembly in one changeset), apply | kit / agent, human | about 1 min + LibreLane |
| `finish` (connectivity, checks, sign-off, export) | kit / agent | minutes |
| post-layout extraction and simulations | agent | 1.5-10 h |
| `repo`, `precheck` | kit | minutes |

The cheap part should take about ten minutes plus LibreLane (expected, not yet measured on a blank tile); simulation is the critical path, so run stand-ins first and
the longest post-layout runs early. For a Caravel design (`kit/derive.py new-soc LIB --like soc_cf_mcu`), the kit
provides the generic scripts (pads table, pins, boundary SDC, row islands, STA, gate-level and Caravel simulation,
precheck); see `kit/README.md`.

## Requirements

- **Undine** at or after commit `ae4d681` (`MIN_UNDINE` in `kit/env.py`; the first tagged release with Undine
  PRs #42-#53 once there is one). `python3 kit/derive.py doctor` checks it and names what is missing.
- **PDK**: sky130A at open_pdks commit `8afc8346`, installed with ciel (`undine pdk fetch`).
- **Packages**: `sky130_ana_ip` and `sky130_dig_ip` from sky130_ip, installed by `undine pkg sync`.
- **Tape-out tools**, fetched by `kit/tools/setup_tapeout_deps.sh` into `~/tapeout-deps` (`TAPEOUT_DEPS`), at the
  commits pinned in `kit/env.py`: a second sky130A build `0536d02d` for the TT precheck (its newer DRC deck has rules,
  such as MR_licon.SP.6, that the build Undine uses does not: a cell can pass Undine and fail TT's CI), tt-support-tools and the ttsky-analog-template, the
  Caravel user-project template and mgmt_core_wrapper, the golden Caravel GDS, cf-precheck and the precheck PDK
  builds, and a RISC-V GCC (`riscv*-elf-gcc` with `rv32i_zicsr`) for the MCU firmware.
- **Container images** for the prechecks and LibreLane, pinned by digest in `kit/env.py` (the TT precheck image
  also in `kit/tt/pins.env`).
- **In the Undine image** (once it ships this project): viewing, DRC / LVS, simulations, sign-off and export work;
  LibreLane, the prechecks, the Caravel simulation and the RISC-V GCC do not run there. RTL simulation of the MCU
  works because the firmware hex files are committed.

## Repository layout

```
README.md, README.ja.md, LICENSE, NOTICE
project.json, undine.lock        the Undine project: PDK pin, packages, the three libraries
kit/                             the template kit (no design names; imports nothing from libs/)
libs/soc_tt_sar|soc_tt_pll|soc_cf_mcu/   one library per design: cells, intents, testbenches, layouts, README
flows/                           LibreLane flow recipes (Undine reads flows only here)
evidence/<lib>/                  extracts of the results the READMEs cite
investigations/                  one-off analyses behind decisions (not run by the kit)
docs/history/                    how each design got here (phases, reviews, job ids)
history/                         Undine's operation logs of the edits
```

Not in git: `runs/` (Undine job folders), `tapeout/` (exports and precheck trees), `.undine/` (installed packages),
`llm/`.

## Limitations

- No silicon, no measurement, no shuttle CI run (see Status).
- **A**: specified after a two-point calibration on the bench (procedure in the tile's datasheet); 5 of 9
  post-layout corners run; the first code after reset is not specified (discard it); the VIN pin dips to about
  -0.1 V at each sample start, so drive it from a buffer that can take the kick; no mismatch in the tile
  simulations (the C-DAC's mismatch results are the package's).
- **B**: in the cold the loop locks in up to 15.2 us post-layout, not the schematic's 10 us; 10.6 MHz does not lock
  in time at ss -40 C; pulse `rst_n` after power-up (the flush counter has no power-on value); `pll_cp` carries a
  local fix of a package defect in `ana_cp` until sky130_ip fixes it; VCO supply pushing, phase noise and spurs are
  not simulated; the poly and MIM spread is covered by +-20 % / +-10 % stand-ins, not corner models.
- **C**: the RAM is a flop RAM (0.78 mm^2, 42 mW for 1 KiB), not an SRAM macro; hold margins at the ff corners are
  thin (about 0.02 ns reg-to-reg); gate-level simulation is functional (unit delay, no SDF); the board must provide
  the pull-ups and pull-downs the datasheet lists.

The limitation numbers are the library READMEs' (their Limitations sections); the measured ones are also in
`evidence/<lib>/summary.md`.

## License and attribution

Apache License 2.0 ([LICENSE](LICENSE)). The repository contains layout copies of sky130_ip package cells and of
SkyWater SKY130 PDK cells, both Apache-2.0; the Tiny Tapeout and Caravel templates are fetched, not committed. See
[NOTICE](NOTICE) for the full list, and `python3 -m kit.tools.check_licenses` for the check.

## Citing

If you use these designs or the template, please cite the repository:

```
@misc{sky130_soc,
  title        = {sky130\_soc: tape-out-ready sky130 example designs and template, built with Undine},
  author       = {{kadomoto-lab}},
  year         = {2026},
  howpublished = {\url{https://github.com/kadomoto-lab/sky130_soc}}
}
```
