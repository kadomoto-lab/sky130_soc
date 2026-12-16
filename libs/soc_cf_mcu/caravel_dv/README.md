# cf_rv32_mcu: booting the user CPU from the Caravel management core

The user CPU (`dig_cpu_rv32i` in `cf_mcu_core`) has no ROM and no flash boot. Its 1 KiB RAM (`cf_mcu_ram`,
sky130_dig_ip's `dig_ram_sp`, 256 x 32, a separate macro) is filled by the Caravel management core over the user-area Wishbone bus while the CPU is
held in reset. This folder holds that loader, its Caravel-level test and the pad configuration. It is what the
#53 export puts into the caravel_user_project tree: `user_defines.v` as `verilog/rtl/user_defines.v` and
`cf_mcu_boot/` as `verilog/dv/cf_mcu_boot/`.

| File | What |
|---|---|
| `cf_mcu_boot/cf_mcu_boot.c` | the loader: management-core firmware (pads, LA, load, verify, run, mailbox) |
| `cf_mcu_boot/cf_mcu_image.h` | the CPU program as a C array; **generated** by `kit/fw/build.py` from `../fw/cpu/main.c` (do not edit) |
| `cf_mcu_boot/cf_mcu_boot_tb.v` | the Caravel-level testbench of the loader (below) |
| `cf_mcu_boot/Makefile`, `README.md` | the test's Makefile (the template's includes) and description |
| `user_defines.v` | the power-on pad modes; **generated** by `kit/caravel/pads.py` from `../pads.yaml` (do not edit); the export's `user_defines` |

## The Wishbone interface (`cf_mcu_wb`, base 0x3000_0000)

| Address | Register | Access | Meaning |
|---|---|---|---|
| 0x3000_0000-0x3000_03FF | RAM window | R/W, byte selects | RAM word `(addr >> 2) & 0xFF`. Only while the CPU is held; while it runs, reads give 0, writes are dropped and STATUS.RAM_BUSY is set. Two wait states (the access is registered before it reaches the RAM). 0x3000_0400-0x3000_0FFF is unmapped (read 0, writes dropped), so an image larger than 1 KiB cannot overwrite its own start |
| 0x3000_1000 | CTRL | R/W | [0] RUN: 1 releases the CPU (2 clocks later, from 0x0); 0 holds the CPU and all its peripherals but the watchdog. Resets to 0 |
| 0x3000_1004 | STATUS | R, W1C [1], [2], [4] | [0] CPU_RUNNING, [1] WDT_SEEN, [2] OUT_VALID, [3] IN_PENDING, [4] RAM_BUSY |
| 0x3000_1008 | MBOX_OUT | R | last word the CPU wrote to its MBOX_OUT (0x4000_8000) |
| 0x3000_100C | MBOX_IN | R/W | word for the CPU (it reads it at 0x4000_8004); a write with at least one byte select sets IN_PENDING (CPU IRQ line 7) |
| 0x3000_1010 | ID | R | 0xCF3C_0100 |

Every access is acknowledged after one wait state (two for a RAM window access while the CPU is held), also to
unmapped offsets (read 0), so a wrong address never hangs the management core. `user_irq[0]` = OUT_VALID, `user_irq[1]` = WDT_SEEN, `user_irq[2]` = 0.

## The loader flow

1. **Pads.** `user_defines.v` sets the power-on modes of io[8..37]; `cf_mcu_boot.c` writes the same modes and
   applies them (`reg_mprj_xfer`), so a test can change them at run time.
2. **Wishbone on**: `reg_wb_enable = 1`.
3. **LA inputs** of the core: la[31:0] are the 4 STAT bytes (`dig_apb_regbank`, read by the CPU at 0x4000_6100..),
   la[47:32] are gpio_in[31:16]. The management core drives them with `reg_la0/1_oenb = reg_la0/1_iena = 0` and
   `reg_la0/1_data`. The core's outputs on the LA: la[95:0] = the 12 CFG bytes, la[127:96] = gpio_out[31:0].
4. **Check**: ID = 0xCF3C_0100 and STATUS.CPU_RUNNING = 0 (CTRL.RUN resets to 0 with `wb_rst_i`).
5. **Load**: write the image word by word to 0x3000_0000 + 4 i (`cf_mcu_image.h`, CF_MCU_IMAGE_WORDS words), then
   read it back and compare. Partial-word writes work (byte selects).
6. **Run**: CTRL = 1. The CPU leaves reset two clocks later and starts at 0x0. From then on the window is closed.
7. **Talk**: the CPU writes MBOX_OUT, which raises `user_irq[0]`; the management core reads MBOX_OUT and clears
   OUT_VALID by writing 4 to STATUS; it answers through MBOX_IN. The self-test firmware (`../fw/cpu/main.c`) reports
   0x600D_xxxx (xxxx = la[47:32]) on success or 0xBAD0_00ee, then sends the STAT word as a second message.
8. **Reload**: CTRL = 0 holds the CPU again (and every peripheral but the watchdog: the watchdog runs on the power-on
   reset so its TIMEOUT flag survives a watchdog reset); go back to 5.

The clock is `wb_clk_i` (the management core's clock). The CPU firmware is built for a given clock
(`CF_FW_F_CLK` in `../cf.env` or `kit/fw/build.py --f-clk`, default 10 MHz, the Caravel board's crystal): its UART divisor depends on it.

## Pad modes in the submission (`user_defines.v`)

ChipFoundry's precheck reads `verilog/rtl/user_defines.v` of the submitted `caravel_user_project` tree and rejects a
pad left at `GPIO_MODE_INVALID`; the template (also the copy `setup_tapeout_deps.sh` fetches, `$TAPEOUT_DEPS/caravel_user_project`) still
has INVALID for io[5..37]. The #53 export copies `user_defines.v` (its `user_defines` parameter) over the template's file (cf-precheck's
GPIO Defines check passes on the exported tree). Modes: io[5..7] management (its UART and IRQ), io[8] / io[10..11] /
io[13..14] / io[17..20] user output, io[9] / io[12] / io[37] user input (no pull), io[15..16] (I2C) and io[21..36]
(GPIO) user bidirectional. Caravel's bidirectional mode has no pull-up, so the I2C lines need pull-ups on the board.
The io_in of the management pads and of the user outputs (io[0..8], 10, 11, 13, 14, 17-20) is not connected in the
user area (the wrapper wires only the core's used io_in bits).

**Board pulls.** The inputs are configured without pull, and the design does not use Caravel's user-mode pulls
(they need `io_oeb` low from the user project, which would turn into a driver if the management core
reprogrammed the pad). The board gives the levels: io[37] (ext_irq) a pull-down, io[9] (uart_rxd) a pull-up, io[12]
(spi_miso) a pull when no SPI device drives it, io[15] / io[16] the I2C pull-ups, and pulls on any of io[21..36]
(GPIO, inputs after reset) that are left open. With the delivered firmware a floating ext_irq does no harm (only
the timer interrupt is enabled), but a program that enables it needs the pull-down.

## Building the loader

`kit/caravel/caravel_sim.sh` compiles `cf_mcu_boot/cf_mcu_boot.c` for the management SoC (VexRiscv) against
mgmt_core_wrapper's `crt0_vex.S`, `isr.c`, `sections.lds` and headers (`CF_MCW`, default
`$TAPEOUT_DEPS/mgmt_core_wrapper`) with any `riscv*-elf-gcc` (`CF_GCC_PREFIX`, default the xPack 15.2.0):
`-march=rv32i_zicsr -mabi=ilp32 -D__vexriscv__ -ffreestanding -nostdlib`, as cpu.makefile does. Result: 2776 bytes
of text; the only warnings are the `reg_debug_1/2` redefinitions inside Caravel's own `defs.h` (0x300F_FFF8 / FC,
unmapped in `cf_mcu_wb`, so harmless). `--dry-run` builds the loader and stops before the simulation.

## Where this is verified

- `tb_cf_mcu_soc` (Undine `run_rtl_sim`) does steps 4-8 with a Wishbone BFM on `user_project_wrapper`, the same
  sequence as `cf_mcu_boot.c`, and checks the UART transcript, the pads, the LA and the mailbox.
- `tb_cf_mcu_soc` and `tb_cf_mcu_periph` also pass at gate level (`kit/caravel/gl_sim.sh`: 221,838 and 85,595
  cycles, the RTL counts).
- `tb_cf_mcu_periph` loads `../fw/cpu/periph.c` the same way and checks SPI, I2C and the watchdog path the management
  core sees: `user_irq[1]`, STATUS.WDT_SEEN (W1C) and the CPU's restart after the watchdog reset.
- `cf_mcu_boot.c` itself runs in a Caravel-level test, `kit/caravel/caravel_sim.sh` (testbench
  `cf_mcu_boot/cf_mcu_boot_tb.v`): Caravel and the management SoC at RTL running this loader from the SPI flash
  model, the user project as the gate-level netlists of the exported tree. It checks the loader's progress word
  (0xAB60 start, 0xAB61 loaded and verified, 0xAB62 mailbox 0x600D_xxxx; 0xAB6F_000n failure), the user CPU's UART
  transcript on io[8] and the done marker 0x3C on io[28:21] (GPIO looped back to io[29:36], io[9] high, io[37] low).
  Result: **PASS**: 0xAB61 at 64.3 ms, 0xAB62 at 64.7 ms, the 21-character transcript, done marker, `$finish` at
  73.2 ms (1,829,909 user clocks; 77 min of wall time in Icarus 14; `evidence/soc_cf_mcu/sim/caravel_boot.log`).
  The loader runs from the SPI flash, so each RAM-window access takes about 0.1 ms at 25 MHz.
