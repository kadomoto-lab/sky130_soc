// cf_mcu_ram: the 1 KiB program / data RAM of cf_rv32_mcu, hardened as a Caravel macro of its own.
//
// What: sky130_dig_ip's dig_ram_sp (256 x 32 flop RAM, byte enables, synchronous read, one cycle
// latency) unchanged, under a name of this library and with the Caravel user-area supplies
// vccd1 / vssd1 as its power pins.
//
// Why a cell of its own instead of hardening dig_ram_sp directly (phase 1):
//  - the hardened macro's GDS / LEF / netlist would carry the cell name dig_ram_sp, which is the
//    name of the package cell: imported into soc_cf_mcu it would shadow the dependency's cell
//    (a second, different layout of the same name in the project), and the wrapper's GDS would
//    contain it too. Under its own name there is no clash anywhere (Undine import, the wrapper
//    GDS, the precheck's cell list);
//  - its supply pins are vccd1 / vssd1 like cf_mcu_core's (caravel role macro), so the wrapper's
//    PDN hooks both macros up the same way, without a pin-name mapping.
// The logic is the package's RTL (Undine takes dig_ram_sp.sv from .undine/deps/sky130_dig_ip);
// synthesis flattens it, so the macro is the same flop array as the package cell.
`default_nettype none

module cf_mcu_ram (
`ifdef USE_POWER_PINS
    inout  wire        vccd1,   // 1.8 V user-area supply
    inout  wire        vssd1,   // user-area ground
`endif
    input  wire        clk,
    input  wire        cs,
    input  wire        we,
    input  wire [3:0]  be,
    input  wire [7:0]  addr,
    input  wire [31:0] wdata,
    output wire [31:0] rdata
);

  dig_ram_sp #(.WORDS(256), .DW(32)) u_mem (
    .clk  (clk),
    .cs   (cs),
    .we   (we),
    .be   (be),
    .addr (addr),
    .wdata(wdata),
    .rdata(rdata)
  );

endmodule

`default_nettype wire
