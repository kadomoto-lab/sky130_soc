// tt_bgr_glue: the TT-facing glue macro of soc_tt_bgr/tt_bgr (seeded once by `python -m kit.tt <tile.yaml> gen` from
// kit/tt/glue_template.sv; this file is yours now: the kit never rewrites it).
//
// The pattern both examples use (kit/README, "Glue macro"):
// - every TT input that reaches the core is gated by ena (TT holds ena low while another design is selected);
// - one sky130_fd_sc_hd__conb_1 per tied output: no tie net is shared, so a flat LVS cannot short two of them;
// - a sky130_fd_sc_hd__buf_4 drives each TT output (the TT output mux and its route are ~1-2 pF);
// - the N-edge ports are the TT pins (flows/tt_bgr_glue.pins.cfg puts them on the TT pin pitch), the others face the
//   core on the edges tile.yaml's sides name.
// Hardened by LibreLane (flows/tt_bgr_glue.yaml); `prepare` runs it and imports the layout into its changeset.
`default_nettype none

module tt_bgr_glue (
    output wire [7:0] uo_out,
    input  wire ena,       // TT ena (E edge, routed from the template pin)
    input  wire buf_off,   // ui_in[0] (E edge, routed from the template pin)
    output wire bias_en    // to bgr_aux EN: the buffer's bias switch (W edge)
);
    // ---- ena gating of the inputs the core uses
    wire off_g = buf_off & ena;          // buf_off as the tile sees it while selected
    wire on = ena & ~buf_off;            // buffer biased: selected and not switched off

    // ---- the core-facing logic: give each driven TT output its _d wire
    wire uo_out_1_d;  // drive uo_out[1]
    wire uo_out_0_d;  // drive uo_out[0]
    assign uo_out_0_d = on;              // status: buf_on
    assign uo_out_1_d = off_g;           // monitor: off_req
    (* keep *) sky130_fd_sc_hd__buf_2 bbuf (.A(on), .X(bias_en));   // to the analog switch gate

    // ---- tied outputs: one tie cell each
    wire unused_hi_uo_out_7, unused_hi_uo_out_6, unused_hi_uo_out_5, unused_hi_uo_out_4, unused_hi_uo_out_3, unused_hi_uo_out_2;
    (* keep *) sky130_fd_sc_hd__conb_1 tie_uo_out_7 (.LO(uo_out[7]), .HI(unused_hi_uo_out_7));
    (* keep *) sky130_fd_sc_hd__conb_1 tie_uo_out_6 (.LO(uo_out[6]), .HI(unused_hi_uo_out_6));
    (* keep *) sky130_fd_sc_hd__conb_1 tie_uo_out_5 (.LO(uo_out[5]), .HI(unused_hi_uo_out_5));
    (* keep *) sky130_fd_sc_hd__conb_1 tie_uo_out_4 (.LO(uo_out[4]), .HI(unused_hi_uo_out_4));
    (* keep *) sky130_fd_sc_hd__conb_1 tie_uo_out_3 (.LO(uo_out[3]), .HI(unused_hi_uo_out_3));
    (* keep *) sky130_fd_sc_hd__conb_1 tie_uo_out_2 (.LO(uo_out[2]), .HI(unused_hi_uo_out_2));

    // ---- output drivers
    (* keep *) sky130_fd_sc_hd__buf_4 obuf_uo_out_1 (.A(uo_out_1_d), .X(uo_out[1]));
    (* keep *) sky130_fd_sc_hd__buf_4 obuf_uo_out_0 (.A(uo_out_0_d), .X(uo_out[0]));
endmodule

`default_nettype wire
