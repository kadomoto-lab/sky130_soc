// user_project_wrapper of cf_rv32_mcu (library soc_cf_mcu). Structural only:
// the wrapper flow only elaborates it (its repeaters, taps and diodes come from
// LibreLane's repair, not from this file), so it holds the two macros and wires:
//   mprj  cf_mcu_core (flow cf_mcu_core, caravel role macro): CPU, bus
//         fabric, peripherals, Wishbone slave, pin mux; vccd1 / vssd1
//   u_ram cf_mcu_ram  (flow cf_mcu_ram, caravel role macro): 256 x 32 RAM,
//         sky130_dig_ip's dig_ram_sp under this library's name; vccd1 / vssd1
// Every wrapper output is driven by cf_mcu_core (wbs_ack_o / wbs_dat_o,
// la_data_out, io_out, io_oeb, user_irq). Unused inputs: la_data_in[127:48],
// la_oenb, user_clock2, analog_io; supplies vdda1/2, vssa1/2, vccd2, vssd2.
// io_in: only the bits cf_mcu_core uses (its IO_IN_USED: 9, 12, 15, 16, 21-37)
// reach the core; the others (0-8, 10, 11, 13, 14, 17-20: management pads and
// user outputs) stay unconnected in the wrapper. Wired to the core's unused pins
// they were long nets the wrapper's repair buffered, which put a floating
// repeater gate on the io_in of output pads (cf-precheck OEB / CVC: "user input
// connection to user output gpio - undriven", tree of run 20261205-151258-0008).
`default_nettype none
`ifndef MPRJ_IO_PADS
`define MPRJ_IO_PADS 38
`endif

module user_project_wrapper (
`ifdef USE_POWER_PINS
    inout vdda1,        // User area 1 3.3V supply
    inout vdda2,        // User area 2 3.3V supply
    inout vssa1,        // User area 1 analog ground
    inout vssa2,        // User area 2 analog ground
    inout vccd1,        // User area 1 1.8V supply
    inout vccd2,        // User area 2 1.8v supply
    inout vssd1,        // User area 1 digital ground
    inout vssd2,        // User area 2 digital ground
`endif

    // Wishbone Slave ports (WB MI A)
    input wb_clk_i,
    input wb_rst_i,
    input wbs_stb_i,
    input wbs_cyc_i,
    input wbs_we_i,
    input [3:0] wbs_sel_i,
    input [31:0] wbs_dat_i,
    input [31:0] wbs_adr_i,
    output wbs_ack_o,
    output [31:0] wbs_dat_o,

    // Logic Analyzer Signals
    input  [127:0] la_data_in,
    output [127:0] la_data_out,
    input  [127:0] la_oenb,

    // IOs
    input  [`MPRJ_IO_PADS-1:0] io_in,
    output [`MPRJ_IO_PADS-1:0] io_out,
    output [`MPRJ_IO_PADS-1:0] io_oeb,

    // Analog (direct connection to GPIO pad---use with caution)
    inout [`MPRJ_IO_PADS-10:0] analog_io,

    // Independent clock (on independent integer divider)
    input   user_clock2,

    // User maskable interrupt signals
    output [2:0] user_irq
);

wire        ram_cs, ram_we;
wire [3:0]  ram_be;
wire [7:0]  ram_addr;
wire [31:0] ram_wdata, ram_rdata;
// the core's unused io_in pins: wires without a driver (no assign: the wrapper
// netlist must stay assign-free, LibreLane's Checker.NetlistAssignStatements)
wire [8:0] nc_io_in_8_0;
wire [1:0] nc_io_in_11_10;
wire [1:0] nc_io_in_14_13;
wire [3:0] nc_io_in_20_17;

cf_mcu_core mprj (
`ifdef USE_POWER_PINS
    .vccd1(vccd1),
    .vssd1(vssd1),
`endif
    .wb_clk_i(wb_clk_i),
    .wb_rst_i(wb_rst_i),
    .wbs_stb_i(wbs_stb_i),
    .wbs_cyc_i(wbs_cyc_i),
    .wbs_we_i(wbs_we_i),
    .wbs_sel_i(wbs_sel_i),
    .wbs_dat_i(wbs_dat_i),
    .wbs_adr_i(wbs_adr_i),
    .wbs_ack_o(wbs_ack_o),
    .wbs_dat_o(wbs_dat_o),
    .la_data_in(la_data_in[47:0]),
    .la_data_out(la_data_out),
    .io_in({io_in[37:21], nc_io_in_20_17, io_in[16:15], nc_io_in_14_13, io_in[12],
            nc_io_in_11_10, io_in[9], nc_io_in_8_0}),
    .io_out(io_out),
    .io_oeb(io_oeb),
    .user_irq(user_irq),
    .ram_cs(ram_cs),
    .ram_we(ram_we),
    .ram_be(ram_be),
    .ram_addr(ram_addr),
    .ram_wdata(ram_wdata),
    .ram_rdata(ram_rdata)
);

cf_mcu_ram u_ram (
`ifdef USE_POWER_PINS
    .vccd1(vccd1),
    .vssd1(vssd1),
`endif
    .clk(wb_clk_i),
    .cs(ram_cs),
    .we(ram_we),
    .be(ram_be),
    .addr(ram_addr),
    .wdata(ram_wdata),
    .rdata(ram_rdata)
);

endmodule // user_project_wrapper

`default_nettype wire
