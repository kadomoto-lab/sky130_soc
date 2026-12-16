# cf_mcu_boot

The Caravel-level boot test of cf_rv32_mcu. The management core runs `cf_mcu_boot.c` (the loader) from the SPI
flash model. The loader writes `cf_mcu_image.h` (the CPU's self test, the library's `fw/cpu/main.c`, written by
`kit/fw/build.py`) through the Wishbone RAM window, starts the CPU and answers its mailbox.

`cf_mcu_boot_tb.v` checks:
- the loader's progress word;
- the CPU's UART transcript on io[8] (`hello`, `mb=1234abcd`, `ok`);
- the GPIO done marker 0x3C on io[21..28]. The board loops io[21..28] back to io[29..36].

This folder is the `dv` of the #53 export and becomes `verilog/dv/cf_mcu_boot/` of the caravel_user_project tree.
Run it with `kit/caravel/caravel_sim.sh` (Caravel RTL, mgmt_core_wrapper RTL and the tree's gate-level netlists, in
Icarus Verilog). It takes about 77 minutes.

The template's `make verify-cf_mcu_boot-rtl` would compile the design's RTL
(`verilog/includes/includes.rtl.caravel_user_project`). That RTL is SystemVerilog, which the template's plain
`iverilog` call does not accept: use the script, or add `-g2012` there.
