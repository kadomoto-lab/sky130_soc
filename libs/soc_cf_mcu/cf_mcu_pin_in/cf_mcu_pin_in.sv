// cf_mcu_pin_in: the first stage of every Caravel input of cf_mcu_core that arrives over a long wrapper wire, an
// antenna-protection input stage (per bit: sky130_fd_sc_hd__inv_16, then sky130_fd_sc_hd__inv_2; y = a).
//
// Why: the wrapper is only elaborated (no rows), so nothing at the wrapper level can protect a gate from the charge
// its pad wire collects during manufacture (antenna rule). The only protection is inside the macro, at the pin:
// LibreLane's port diode (DIODE_ON_PORTS in, one diode_2: 0.43 um2 of diffusion) and the gate area of the first
// cell. The first wrapper run (job 20261205-094806-000e) found 16 pins over the limit, partial ratio up to 2.12x the
// allowed 2774 (io_in[24]: from the top-left pad around both macros to the core's E edge, about 2.4 mm of met4;
// wbs_* from the bottom-left pins on met5), with the input buffer LibreLane inserts (buf_4, 0.25 um2 of gate) as
// the first cell. inv_16 has 3.96 um2 of gate (sky130_fd_sc_hd LEF), so with the diode the pin's gate area goes from
// 0.68 to 4.39 um2 and the worst ratio from 2.12x to 0.33x of the limit. A buf_16 (1.49 um2) would give 0.75x,
// too close for the next route. The inv_2 restores the polarity; its input load is the inv_16's only load.
// The flow keeps these cells as they are (RSZ_DONT_TOUCH_RX u_ant_big) and does not buffer the input ports
// (DESIGN_REPAIR_BUFFER_INPUT_PORTS false), so the inv_16 stays the pin's first and only gate.
`default_nettype none

module cf_mcu_pin_in #(
  parameter int W = 1
) (
  input  wire [W-1:0] a,     // from the macro pin (the wrapper wire)
  output wire [W-1:0] y      // = a, to the logic
);
  wire [W-1:0] n;
  for (genvar i = 0; i < W; i++) begin : g_bit
    (* keep *) sky130_fd_sc_hd__inv_16 u_ant_big (.A(a[i]), .Y(n[i]));
    (* keep *) sky130_fd_sc_hd__inv_2  u_ant_inv (.A(n[i]), .Y(y[i]));
  end
endmodule

`default_nettype wire
