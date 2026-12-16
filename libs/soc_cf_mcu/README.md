# soc_cf_mcu

Example C of the sky130_soc project: **cf_rv32_mcu**, an RV32I microcontroller in the ChipFoundry Caravel user
area (`user_project_wrapper`, 2920 x 3520 um), built from the `sky130_dig_ip` 0.3.0 cells. The Caravel management
core loads the program over Wishbone, starts the CPU and talks to it through a mailbox. The CPU has a UART, GPIO,
SPI and I2C masters, a timer with 4 PWM outputs, a watchdog, an interrupt controller, and 12 configuration and 4
status bytes on the logic analyzer.

| | |
|---|---|
| Top | `user_project_wrapper` (structural): `cf_mcu_core` (macro `mprj`) + `cf_mcu_ram` (macro `u_ram`, sky130_dig_ip's `dig_ram_sp` under this library's name) |
| Clock | `wb_clk_i`, one domain, 40 ns (Caravel runs it at 10-40 MHz) |
| Supplies | vccd1 / vssd1 only |
| Pads | `pads.yaml`, the one pad table: `kit/caravel/pads.py` writes `caravel_dv/user_defines.v`, the testbench board and `docs/pads.md` from it; `kit/caravel/check_pads.py` checks the iomux, the core and the wrapper against it |
| Firmware | `fw/cpu` (CPU programs, built by `kit/fw/build.py`); `caravel_dv/` (the management-core loader and its Caravel test) |
| Flows | `flows/cf_mcu_core.yaml`, `flows/cf_mcu_ram.yaml` (caravel role macro), `flows/user_project_wrapper.yaml` (caravel role wrapper) |
| Configuration | `cf.env`: the settings of `kit/caravel` and `kit/fw/build.py` for this design |
| Status | Layout final, not submitted. Undine sign-off on main: DRC 0, LVS match, 1 Magic antenna finding (metal reached only through a higher layer; OpenROAD 0); cf-precheck 16 / 16 PASS on the #53 tree; setup and hold met, 0 max-slew / max-cap at 9 corners; RTL, gate-level and Caravel boot simulations PASS. Numbers: `evidence/soc_cf_mcu/summary.md` |
| Build path | the kit (`kit/caravel`, `kit/fw`) and Undine's sign-off and export; no design-specific script |

```
                     user_project_wrapper (2920 x 3520)
   +--------------------------------------------------------------+
   |        u_ram: cf_mcu_ram 256 x 32 at (1021, 925), S-edge pins |
   |                        | ram_cs/we/be/addr/wdata  ^ rdata     |
   |                        v                          |           |
   |  io[8..37] <-> mprj: cf_mcu_core at (1021, 150) (N: ram_*, E: io_*, S: wb/la/irq)
   +--------------------------------------------------------------+
     wb_clk_i, wb_rst_i, wbs_*  la_data_in[47:0], la_data_out[127:0], user_irq[2:0]
```

![user_project_wrapper of cf_rv32_mcu, LibreLane's render of the final wrapper run](docs/user_project_wrapper.png)

`cf_mcu_core` is the lower magenta block and `cf_mcu_ram` the one above it; around them the met4 / met5 power grid,
the pad wires, and the small row islands on the vccd1 / vssd1 straps that hold the 348 pad-wire repeaters.

## Why this architecture

- **Two macros, not twelve.** One macro per package cell misses the wrapper's 180 um met5 stripe pitch and turns every
  macro-to-macro net into a wrapper wire (slew, antenna, no CTS there). So the logic is one flat macro, `cf_mcu_core`,
  synthesized from our fabric plus the dependency RTL of the 11 cells (Undine takes it from
  `.undine/deps/sky130_dig_ip`). Only the RAM, a big regular array, is a separate macro.
- **The RAM is the package's `dig_ram_sp` RTL hardened again as `cf_mcu_ram`**: its pins face the core, its inputs get
  port diodes, and the own name keeps the package's cell name out of the GDS. It is a flop RAM (0.78 mm^2, 42 mW);
  OpenRAM / DFFRAM is the real-chip choice, but neither is a package of this project.
- **No boot ROM.** The management core writes the RAM through a Wishbone window while the CPU is held in reset
  (`cf_mcu_wb`): cheaper than a ROM, and the program can change without a respin.
- **Same address map as `dig_soc_top`**, so `sky130_ip`'s firmware headers carry over, plus the SYS slot (mailbox) at
  0x4000_8000, decoded before the APB bridge (`dig_apb_bridge` has at most 8 slots).

## cf_mcu_core

The logic macro: `dig_cpu_rv32i` (reset PC 0x0), `dig_apb_bridge` (8 slots at 0x4000_0000), the peripherals, the
RAM port, `cf_mcu_wb`, `cf_mcu_iomux`, and the resets.

**How it works.** The CPU bus is decoded three ways: below 0x400 the RAM port (one wait state, the `dig_soc_top`
glue), 0x4000_8xxx the SYS slot of `cf_mcu_wb`, everything else the APB bridge (unmapped addresses read 0). The RAM
port leaves on the N edge; a mux gives it to the Wishbone window while the CPU is in reset.

**Resets.** `wb_rst_i` goes through `dig_reset_sync` to `por_n` (Wishbone slave, watchdog). `sys_rst_n`, for
everything else, is low while `por_n` is low, while CTRL.RUN is 0 and for the watchdog's 16-clock pulse, and is
released from a flop two clocks later. The watchdog stays on `por_n` so its TIMEOUT flag survives the reset it causes.
A second identical release chain (`cpu_q`) feeds the logic that reads the CPU's reset state as data, which keeps
Verilator's SYNCASYNCNET away; synthesis merges the two.

**Every output driven.** `la_data_out[95:0]` are the 12 CFG bytes of `dig_apb_regbank`, `la_data_out[127:96]`
`gpio_out[31:0]`; `la_data_in[31:0]` are the 4 STAT bytes, `la_data_in[47:32]` `gpio_in[31:16]`. The wrapper is only
elaborated and has no tie cell, so every wrapper output, the constant `io_out` / `io_oeb` bits and `user_irq[2]`
included, comes out of this macro.

**Pins.** The sides come from the intent; the order is `flows/cf_mcu_core.pin_order.cfg`, written by
`kit/caravel/pins.py` from `CF_PINS_cf_mcu_core`:
- **N** (`mirror:` the RAM's S-edge order, a virtual pin in the slot of the RAM's `clk`): both dies are 878.19 um
  wide, so equal spacing puts each `ram_*` pin at the x of its RAM pin and the 78 nets go straight across the 15 um gap;
- **S** (`caravel`): the order of the same pins along the wrapper's bottom edge, so the fan-out does not cross itself;
- **E** (`pads`): by pad index, each pad's `io_in` / `io_out` / `io_oeb` together.

**Antenna.** Every used Caravel input (120 Wishbone / LA bits and the 17 used `io_in` bits) enters through
`cf_mcu_pin_in` (inv_16 then inv_2), kept by `RSZ_DONT_TOUCH_RX`; the pad wires are up to ~3 mm long and a small gate
at the end of one breaks the antenna rule. `DIODE_ON_PORTS in`, and heuristic diode insertion at 250 um
(`HEURISTIC_ANTENNA_THRESHOLD`; 90 failed global routing, 500 left a Magic finding): 74 diodes, Magic antenna 0.

**Timing constraints** (`flows/cf_mcu_core_{signoff,pnr}.sdc`, written by `kit/caravel/sdc.py`, plus
`flows/cf_mcu_core_extra.sdc` for the RAM interface). The boundary is Caravel's: the template's input delays (min
0.18-1.86 ns, max 1.87-4.74 ns), output delays, the 0.19 pF load, and the input transitions clamped to 0.7 ns
(`CF_SDC_MAX_INPUT_TRANSITION`, the core's own limit minus a wire stub).

The core's clock insertion delay (1.5 ns ff .. 3.4 ns ss) is far above Caravel's minimum input delays, and the
wrapper cannot insert hold buffers (on 112 inputs they did not route). So **every Caravel input (`wbs_*_i`,
`la_data_in`) is sampled on the falling edge of `wb_clk_i`** first: Caravel launches on the rising edge, the cycle
behaviour is unchanged, and the boundary hold check becomes a half-period one. Toward the RAM, `ram_rdata` has a
7.0 ns max delay (the RAM's clk-to-rdata is 2.11 ns min_ff .. 6.45 ns max_ss) and its hold is left to the wrapper STA
(both macros' real corner views); every `ram_*` output
arrives at least 1.5 ns after the clock.

**Design decisions.** 40 ns, not the package's 20 ns: the CPU closes at ss only above 24 ns, and `wb_clk_i` reaches
both macros with no clock tree between them. 12 CFG bytes: 96 plus the 32 GPIO outputs fill the 128 LA lines.
`gpio[31:16]` have no pads; through the LA they give the management core a 16-bit parallel channel to the CPU.

**Verification.** `tb_cf_mcu_soc` and `tb_cf_mcu_periph` at RTL and gate level; timing with the RAM per corner in
the wrapper. Lint is clean in this library's RTL; the one warning (`SYNCASYNCNET` on `dig_reset_sync.sr`) is in the
dependency and waived by the package intent.

## cf_mcu_wb

The management core's side: a Wishbone (classic) slave at 0x3000_0000 with the RAM window, CTRL, STATUS, the mailbox
and ID, and the CPU's SYS slot (register map in the datasheet below).
- **Registers:** one wait state; `wbs_dat_o` is 0 outside the ack cycle. Every access is acknowledged, unmapped ones
  too: the management core has no bus timeout in the user area. Address bits above 15 are not decoded.
- **RAM window:** two wait states, registered, so `wbs_*` never reach the RAM pins combinationally (that left 0.3 ns of
  hold at ss). It decodes exactly 1 KiB, 0x000-0x3FF (0x400-0xFFF is unmapped: no alias, so a too-large image cannot
  overwrite its own start), and is open only
  while the CPU is in reset; otherwise an access is acknowledged, dropped, and sets STATUS.RAM_BUSY.
- **STATUS / mailbox:** write-1-to-clear, an event wins over a clear in the same cycle; flags are never cleared by a
  read. An MBOX_IN write with no byte select is a no-op. `user_irq[0]` = OUT_VALID, `user_irq[1]` = WDT_SEEN.

**Verification.** `tb_cf_mcu_wb` (PASS, 37 Wishbone and 8 SYS accesses): reset values, ack timing, byte selects,
window gating and RAM_BUSY, no alias, CTRL, WDT_SEEN, both mailbox directions, set-wins-over-W1C, SYS timing. Lint
clean.

## cf_mcu_iomux

The fixed pin map on the Caravel pads (combinational; `io_oeb` active low). The table is `pads.yaml`; the generated
[`docs/pads.md`](docs/pads.md) adds the power-on modes and board pulls.

| Pad | Signal | Pad | Signal |
|---|---|---|---|
| io[0..7] | management (out 0, oeb 1 here) | io[15] | i2c_scl (open drain) |
| io[8] | uart_txd | io[16] | i2c_sda (open drain) |
| io[9] | uart_rxd | io[17..20] | pwm[0..3] |
| io[10] | spi_sclk | io[21..36] | gpio[0..15] (bidirectional, per-bit OE) |
| io[11] | spi_mosi | io[37] | ext_irq |
| io[12] | spi_miso | | |
| io[13], io[14] | spi_cs_n[0], spi_cs_n[1] | | |

io[0..7] stay with the management core, as on every Caravel board. I2C is open drain (`io_out` 0, `io_oeb = ~oe`):
the pad only pulls low and the board's pull-ups make the high level. `cf_mcu_iomux.sv` and `user_project_wrapper.v`
stay hand-written; `python3 -m kit.caravel.check_pads` compares them, the core's `IO_IN_USED` and `user_defines.v`
with `pads.yaml`.

**Verification.** `tb_cf_mcu_iomux` (PASS, 162 vectors): a walking 1 and 0 over every input against the table, the
I2C pads never driving a 1. Through the pads: `tb_cf_mcu_soc` and `tb_cf_mcu_periph`. Lint clean.

## user_project_wrapper

Structural: `mprj` (`cf_mcu_core`) and `u_ram` (`cf_mcu_ram`), both on vccd1 / vssd1; `wb_clk_i` clocks both.
- Only the io_in bits the core uses (`IO_IN_USED`) are wired. The others get undriven `nc_io_in_*` wires: wired to
  unused core pins they got repeaters, and a repeater gate on an output pad's io_in fails cf-precheck's OEB check.
- No `assign` (LibreLane's netlist check refuses them) and no logic (the wrapper flow only elaborates).

**Placement** (`flows/user_project_wrapper.yaml`): the core at (1021, 150), the RAM at (1021, 925), 15 um above it at
the same x, so each RAM pin sits above its core pin; the two x locations must stay equal. Both macros are larger
than the met5 stripe pitch, so their met4 straps always cross a vccd1 / vssd1 stripe pair.

**Flow variables.** `ERROR_ON_PDN_VIOLATIONS true`, `CLOCK_PERIOD 40`; no `MACROS` block: Undine derives it from
`caravel.macros` (each macro with its .lib of every corner, netlist and SPEF, so LibreLane's 9-corner STA times every
cell of both macros); `check_flow` shows it. `GRT_LAYER_ADJUSTMENTS` moves the long pad wires off met1 / met2.

**Rows and repeaters.** The pad wires are up to 5 mm long; without standard-cell rows the max transition reached
4.3 ns at ss against the template's 1.5 ns. The flow has taps, endcaps, rails, fill and decap, the resizer after
global placement (`DESIGN_REPAIR_MAX_WIRE_LENGTH 1000`; post-GRT repair off), and diode-only antenna repair (jumpers
pass OpenROAD's check but show up as Magic antenna findings). Rows over the whole area gave 868k instances that Magic
could not read in reasonable time, so rows exist only where repeaters go: `FP_OBSTRUCTIONS` between the
`# BEGIN / END FP_OBSTRUCTIONS` markers, written by `kit/caravel/rows.py` from a full-row trial run (168 boxes,
0.28 mm^2). The final run placed 348 repeaters and 116 diodes inside them, 0 max-slew / max-cap / max-fanout at all 9
corners. The trial and `rows.py` must be repeated if the macros, their pins or the floorplan change.

## cf_mcu_ram

`sky130_dig_ip`'s `dig_ram_sp` (256 x 32 flop RAM, byte enables, synchronous read) unchanged, wrapped as
`cf_mcu_ram` with `vccd1` / `vssd1` pins. Hardened under the package name, its GDS, LEF and netlist would carry
`dig_ram_sp` and clash with or shadow the package cell. Flow (`flows/cf_mcu_ram.yaml`): the package flow's settings
plus a fixed 878.19 x 888.91 um die, every signal pin on the S edge (`flows/cf_mcu_ram.pin_order.cfg`),
`DIODE_ON_PORTS in`, the PnR SDC `flows/cf_mcu_ram_pnr.sdc`, and the sign-off SDC `flows/cf_mcu_ram_signoff.sdc`
without the input-port hold check (the wrapper STA checks it with real views; a hold repair margin instead hit all
8192 storage flops).

## cf_mcu_pin_in

`cf_mcu_pin_in #(W)`: per bit an `inv_16` (`u_ant_big`, 3.96 um^2 of gate) then an `inv_2`, `y = a`, the antenna
input stage of the core. With the port diode the pin's gate area goes from 0.68 to 4.39 um^2 and the worst wrapper
wire from 2.12x to about 0.33x of its antenna limit (a `buf_16`, 1.49 um^2, would have left 0.75x). `(* keep *)` keeps yosys from merging the pair. It instantiates standard cells, so
RTL simulation needs the PDK's cell models (Undine's `run_rtl_sim` reads them). Lint clean.

## Firmware and testbenches

- **CPU programs.** `python3 kit/fw/build.py` builds the `CF_FW_PROGRAMS` of `cf.env` from `fw/cpu` with the kit's
  `crt0.S` and a 1 KiB link map (`riscv-none-elf-gcc` 15.2.0; any `riscv*-elf-gcc` with `rv32i_zicsr` works):
  `main.c` (204 words) gives `fw/cpu/fw.hex`, `caravel_dv/cf_mcu_boot/cf_mcu_image.h` and `tb_cf_mcu_soc.sv`;
  `periph.c` (186 words) gives `fw/cpu/periph.hex` and `tb_cf_mcu_periph.sv`. The testbenches come from
  `fw/cpu/<tb>.sv.in` (`@TB_PADS@` is the board of `pads.yaml`). Generated files carry a header and are hash-guarded:
  edit the sources and run it again; `--check` tells whether they are current. The `.hex` files stay committed, so a
  checkout without gcc can simulate. The UART divisor follows `CF_FW_F_CLK` and `CF_FW_BAUD` (10 MHz, 9600: +0.16 %).
- **`tb_cf_mcu_soc`**: the wrapper with a Wishbone BFM doing what the loader does (ID, load, verify, run, mailbox both
  ways, reload), a UART decoder, the pad model with a GPIO loopback, checks of LA, PWM, timer interrupts and every
  used pad's direction. PASS, 221,838 cycles.
- **`tb_cf_mcu_periph`**: SPI (MISO = ~MOSI, a byte per chip select), I2C (a `dig_i2c_slave` at 0x50 written, read
  back, and an absent address NACKs), and a watchdog expiry (`user_irq[1]`, WDT_SEEN, the CPU's restart). PASS,
  85,595 cycles.
- **Gate level** (`kit/caravel/gl_sim.sh`): both system tests on the wrapper's and both macros' final netlists,
  Icarus Verilog with the PDK's functional models, `UNIT_DELAY=#1`. PASS with exactly the RTL cycle counts. No SDF
  (Icarus annotates no interconnect); the multi-corner STA is the timing evidence. Verilator mis-executes these
  netlists (a `jal` to the wrong target), so it is not used.
- **Caravel boot test** (`kit/caravel/caravel_sim.sh`, `caravel_dv/cf_mcu_boot`): Caravel and the management SoC at
  RTL run the loader `cf_mcu_boot.c` from the SPI flash model, with the exported tree's gate-level user project.
  PASS: image written and verified at 64.3 ms, mailbox answer at 64.7 ms, the transcript `hello\nmb=1234abcd\nok\n`
  on io[8], done marker 0x3C on io[28:21], `$finish` at 73.2 ms (71 min wall).

## Hardening results

LibreLane 3.0.17 through Undine (`run_librelane`), 9-corner sign-off STA. The trials that led here are in
`docs/history/soc_cf_mcu.md`.

| | cf_mcu_core | cf_mcu_ram | user_project_wrapper |
|---|---|---|---|
| Die (um) | 878.19 x 760 | 878.19 x 888.91 | 2920 x 3520 (template) |
| Instances / utilization | 134,777 / 46 % | 120,104 / 74 % | 31,817 (2 macros, 348 repeaters, 116 diodes) |
| Clock | 40 ns | 20 ns | 40 ns |
| Setup / hold WS | +7.23 (max_ss) / +0.021 ns (max_ff) | +4.82 / +0.107 ns | +7.23 / +0.021 ns |
| Routing / Magic / KLayout DRC, LVS, OpenROAD antenna | 0 | 0 | 0 |
| Max slew / cap / fanout | 48 pins at ss over the core's own 0.75 ns (worst 1.07 ns) / 0 / 0 | 0 / 0 / 0 | **0 / 0 / 0 at all 9 corners** |
| Power (nom tt) | 8.6 mW | 42 mW (20 ns) | 29.9 mW (whole wrapper) |

**The core's ss slews** are left: weak inverting gates at ss only, worst 1.066 ns against the 0.75 ns the core flow
imposes on itself, 30 % below the 1.5 ns of the liberty and the template SDC. The STA times them, and the wrapper's
STA reports 0 slew violators. Larger repair margins made the die unroutable, and the die cannot grow (its width fixes
the RAM's position and the N-edge pins).

## Timing in the wrapper, per corner

`kit/caravel/wrapper_sta.sh` (OpenSTA in the LibreLane container): the wrapper netlist and SPEF of the corner's RC,
both macros as netlists with their own SPEF, the template's sign-off SDC (0.25 ns uncertainty, 5 % early / late
derate included). Slack in ns; the overall numbers equal LibreLane's STA of the run. The script writes
`$CF_OUT/wrapper_sta_<run>.txt` (here `tapeout/cf_rv32_mcu/wrapper_sta_20261205-161422-0007.txt`, not committed);
the numbers are kept in `evidence/soc_cf_mcu/sta.md`.

| Corner | Setup | Hold | Hold into the RAM | Hold RAM -> core | Caravel inputs setup / hold | Outputs setup / hold | Slew / cap |
|---|---|---|---|---|---|---|---|
| nom_tt | 15.33 | 0.256 | 0.510 | 1.389 | 15.33 / 16.17 | 28.33 / 1.784 | 0 |
| nom_ss | 7.80 | 0.811 | 1.322 | 2.832 | 16.18 / 14.12 | 22.59 / 4.186 | 0 |
| nom_ff | 14.96 | 0.044 | 0.228 | 0.832 | 14.96 / 17.02 | 30.63 / 0.796 | 0 |
| min_tt | 15.31 | 0.273 | 0.515 | 1.332 | 15.31 / 16.24 | 28.53 / 1.694 | 0 |
| min_ss | 8.37 | 0.810 | 1.322 | 2.734 | 16.14 / 14.23 | 22.92 / 4.043 | 0 |
| min_ff | 14.94 | 0.056 | 0.231 | 0.792 | 14.94 / 17.08 | 30.79 / 0.728 | 0 |
| max_tt | 15.37 | 0.223 | 0.501 | 1.441 | 15.37 / 16.08 | 28.10 / 1.884 | 0 |
| max_ss | 7.23 | 0.789 | 1.309 | 2.920 | 16.23 / 14.00 | 22.25 / 4.337 | 0 |
| max_ff | 14.99 | 0.021 | 0.221 | 0.870 | 14.99 / 16.95 | 30.46 / 0.874 | 0 |

The worst hold (+0.021 ns, max_ff) is reg-to-reg inside the core; the half-period sampling leaves the Caravel inputs
about 14 ns. Before any wrapper exists, `kit/caravel/macro_sta.sh` times the two macros wired as the wrapper wires
them with ideal wires.

## Sign-off and precheck

**Undine sign-off suite** (target `chipfoundry-caravel`, on the wrapper layout in the library;
`evidence/soc_cf_mcu/signoff.md`):

| Check | Result |
|---|---|
| KLayout sky130A_mr.drc, met_min_ca_density, pin_label_purposes_overlapping_drawing, zeroarea | 0 |
| Magic DRC | 0 |
| Magic antenna | 1 finding (`wire227/A`, met3, ratio 2157.59 > 400): process order `not_connected` |
| Magic + Netgen LVS against the run netlist | Circuits match uniquely (708,079 devices, 367,801 nets) |
| Quick checks with Caravel's empty wrapper as golden GDS: prBoundary, ring edge, cell names, **edge XOR** | pass (2 cell names over 32 characters: a warning) |

- **LVS of a wrapper hardened from RTL.** There is no schematic, so the suite compares the layout with the powered
  netlists of the run the layout was imported from (the wrapper's `.pnl.v` and both macros'). The cells a run adds for the layout alone (fill, tap, decap, antenna diode) are left out of both
  sides, so the antenna diodes' connections are checked by cf-precheck's LVS of the exported tree (below), not here.
- **Magic antenna.** The finding is on net226 (core `io_out[37]` -> repeater `wire227`): the far met3 reaches the gate
  only through met4, so it is not on the gate while metal3 is etched, and when metal4 is etched the core's output
  driver protects the gate. Undine's process-order evidence (#52) says so, and OpenROAD's antenna check of the run
  reports 0. Accepted with that evidence; the suite still lists it.
- **The edge XOR** against Caravel's empty wrapper passes, with the vias on the erased metal erased too, as cf-precheck
  does.
- **Library layout.** One import of the wrapper run's GDS: the three design cells, the standard-cell copies LibreLane
  gives each macro under a prefix (`SB_`, 99 in the core; `KW_`, 44 in the RAM), and the 13 cells the wrapper places
  itself. A new run is imported with `undine import --prune`, which deletes the old run's prefixed copies that no
  cell places any more.

**The repository tree** (Undine's export, target `chipfoundry-caravel`, with `template` =
`$TAPEOUT_DEPS/caravel_user_project`, `run` = `CF_WRAPPER_RUN`, `user_defines` = `caravel_dv/user_defines.v`, `dv` =
`caravel_dv/cf_mcu_boot`) writes `tapeout/chipfoundry-caravel/user_project_wrapper-<time>/caravel_user_project`: the
template without its example, the GDS, the run's views and powered netlists, the macros' RTL, `user_defines.v` and
the boot test, with a sha256 per file in `report.json`. Against the tree of the phase-2 exporter: the wrapper GDS has XOR 0 on all 43 layers, the RTL, netlists, LEF,
DEF, SPEF and libs are identical, and `user_defines.v` has the same defines (`evidence/soc_cf_mcu/tree.md`).

**ChipFoundry precheck, local** (`kit/caravel/precheck.sh`: cf-precheck in ChipFoundry's `mpw_precheck` image pinned
by digest, golden Caravel, PDK sky130A 3e0e31dc; `cf precheck` is not used because it uploads the results):
**16 / 16 PASS** (`evidence/soc_cf_mcu/precheck.md`).

| Check | Result | Check | Result |
|---|---|---|---|
| Top Cell, GPIO Defines, XOR | PASS | Klayout Pin Label, ZeroArea | PASS |
| Magic DRC | PASS | Spike Check, Illegal Cellname | PASS |
| Klayout FEOL | PASS (passed on the third run: KLayout 0.29.12 crashed twice) | OpenRAM SRAM, ROM Image | PASS |
| Klayout BEOL, Offgrid, Metal Density | PASS | LVS, OEB | PASS |

OEB (CVC) warns only "GPIO 15 / 16: user output fixed at vssd": by design (open-drain I2C). cf-precheck's LVS with the template's LVS PDK (6d4d1178): **PASS, Circuits match uniquely**, the antenna
diodes of the core, the RAM and the wrapper included.

**PDK versions.** LibreLane hardened with sky130A 8afc8346, cf-precheck runs 3e0e31dc. Of the 446 cells of
sky130_fd_sc_hd, 5 differ between them, all in tiny areas of non-mask or marker layers
(`investigations/cf_pdk_stdcell_xor.py`); the KLayout and Magic DRC decks of both versions pass the GDS.

## Datasheet

**Pins (Caravel user area).** The pads with power-on modes and board pulls: [`docs/pads.md`](docs/pads.md).

| Signal | Dir | Use |
|---|---|---|
| `wb_clk_i` | in | the only clock (10-40 MHz; firmware built for 10 MHz) |
| `wb_rst_i` | in | power-on reset (synchronized); CTRL.RUN = 0 after it |
| `wbs_*` | Wishbone slave | 0x3000_0000: RAM window, CTRL, STATUS, mailbox, ID |
| `la_data_in[31:0]` / `[47:32]` | in | 4 STAT bytes (CPU 0x4000_6100..) / gpio_in[31:16]; `[127:48]` unused |
| `la_data_out[95:0]` / `[127:96]` | out | 12 CFG bytes (CPU 0x4000_6000..) / gpio_out[31:0] |
| `user_irq[0]` / `[1]` / `[2]` | out | OUT_VALID / WDT_SEEN / 0 |

**Memory map (CPU).** RAM 0x0000_0000-0x0000_03FF (1 KiB, reset PC 0); APB at 0x4000_0000 + n x 0x1000: 0 UART,
1 GPIO, 2 SPI, 3 I2C, 4 TIMER / PWM, 5 WDT, 6 CFG (STAT at +0x100), 7 IRQCTL; SYS 0x4000_8000: MBOX_OUT +0, MBOX_IN
+4. IRQs: 0 UART, 1 GPIO, 2 SPI, 3 I2C, 4 TIMER, 5 WDT warning, 6 ext_irq (io[37]), 7 mailbox.

**Memory map (management core).** 0x3000_0000-0x3000_03FF RAM window (CPU held only), CTRL 0x3000_1000 ([0] RUN),
STATUS 0x3000_1004 ([0] CPU_RUNNING, [1] WDT_SEEN, [2] OUT_VALID, [3] IN_PENDING, [4] RAM_BUSY; W1C 1 / 2 / 4),
MBOX_OUT 0x3000_1008, MBOX_IN 0x3000_100C, ID 0x3000_1010 = 0xCF3C_0100.

**Loading firmware** (`caravel_dv/cf_mcu_boot/cf_mcu_boot.c`, `caravel_dv/README.md`): set the pads and
`reg_wb_enable = 1`; check ID and STATUS.CPU_RUNNING = 0; write the image (`cf_mcu_image.h`) to 0x3000_0000 + 4 i and
read it back; CTRL = 1 starts the CPU at 0x0 and closes the window; talk through MBOX_OUT (`user_irq[0]`, clear with
STATUS = 4) and MBOX_IN; CTRL = 0 to reload. From flash each window access takes about 0.1 ms, so loading the 204-word
image takes about 63 ms.

**Electrical.** vccd1 / vssd1 (1.8 V); 29.9 mW for the whole wrapper at nom tt, 40 ns.

**Board.** The design puts no pull on any pad (Caravel's user-mode pulls need `io_oeb` low, which would become a
driver if the management core reprogrammed the pad). The board must give io[37] (ext_irq) a pull-down, io[9]
(uart_rxd) a pull-up, io[15] / io[16] the I2C pull-ups, and io[12] (spi_miso) and open gpio pins a pull. A floating
ext_irq is harmless to the delivered firmware, which enables only the timer interrupt.

## Limitations

- **Thin hold margins at ff**: +0.021 ns reg-to-reg in the core, +0.221 ns into the RAM (+1.31 ns at ss), after the
  template's 0.25 ns uncertainty and 5 % derate; no further on-chip-variation margin.
- **Core ss slews** (48 pins, worst 1.07 ns against the core's own 0.75 ns; below the 1.5 ns liberty and template
  limit), timed by the STA.
- **One Magic antenna finding** in the wrapper (`wire227/A`, met3): accepted on the process-order evidence and
  OpenROAD's 0, not routed away.
- **Row islands are tied to this floorplan**: a new full-row trial and `rows.py` when macros, pins or positions change.
- **Gate level is functional only** (unit delay, no SDF).
- **Not submitted**: `cf precheck` / `cf push` were not run; the repository tree is local (`tapeout/`, not committed).
- **Flop RAM**: 0.78 mm^2 and 42 mW for 1 KiB.
- The loader sets the pad modes itself (the same modes as `pads.yaml`, not generated from it).

## Files

| Path | What |
|---|---|
| `cf_mcu_core`, `cf_mcu_wb`, `cf_mcu_iomux`, `cf_mcu_pin_in`, `cf_mcu_ram`, `user_project_wrapper` | RTL and intent; the layout cells come from the wrapper run's GDS |
| `tb_cf_mcu_wb`, `tb_cf_mcu_iomux`; `tb_cf_mcu_soc`, `tb_cf_mcu_periph` | unit testbenches; system testbenches (generated from `fw/cpu/*.sv.in`) |
| `SB_*`, `KW_*`, `sky130_*` | standard-cell copies the wrapper GDS brings (layout only) |
| `pads.yaml`, `cf.env` | the pad table; the settings of `kit/caravel` and `kit/fw/build.py` |
| `fw/cpu` | CPU program sources, `.hex` images, testbench templates, generated `tb_pads.svh` |
| `caravel_dv/` | `user_defines.v` (generated) and the boot test `cf_mcu_boot/` (loader, image header, testbench, Makefile) |
| `docs/` | `pads.md` (generated), `user_project_wrapper.png` |
| `../../flows/cf_mcu_*`, `user_project_wrapper.yaml` | LibreLane recipes, SDCs and pin orders (the core's generated) |
| `../../evidence/soc_cf_mcu/` | the results behind the numbers above |
| `../../docs/history/soc_cf_mcu.md` | how the design got here: trials, earlier runs, job ids |

## To derive, change ...

`python3 kit/derive.py new-soc LIB --like soc_cf_mcu` seeds a new library (`docs/caravel.md`, `kit/caravel/README.md`).
- **Name, prefix, ID:** `CF_DESIGN`, `CF_PREFIX`, `CF_MGMT_ID` in `cf.env`; the ID parameter of `<prefix>_wb`.
- **Pads:** `pads.yaml`, then `python3 -m kit.caravel.pads`; edit `<prefix>_iomux.sv`, the core's `IO_IN_USED` and the
  wrapper's io wiring until `check_pads` is green.
- **Clock:** `CF_CLOCK_PERIOD`, `clock.period_ns` of the macro flows, `CLOCK_PERIOD` of the wrapper flow; `CF_FW_F_CLK`.
- **RAM size:** `CF_RAM_WORDS`, `RAM_AW` of `<prefix>_wb`, the RAM's `WORDS`; then the RAM die and the core's width
  (equal) and the core's N-edge pins (`kit/caravel/pins.py`).
- **Macros, dies, placement:** `flows/<prefix>_*.yaml`, `caravel.macros` of the wrapper flow; keep abutting macros
  equally wide and at the same x. Then a new full-row trial and `rows.py`.
- **Firmware:** `fw/cpu/*.c`, `CF_FW_PROGRAMS`, the templates `fw/cpu/<tb>.sv.in`.
- **Caravel test:** `caravel_dv/<test>/` and `CF_DV_TEST`; `kit/fw/build.py --seed-loader` seeds a new loader.
- **Runs:** `CF_WRAPPER_RUN`, `CF_MACRO_RUN_<cell>` name the runs the published layout came from; change them with
  every import.
