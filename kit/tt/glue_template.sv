// {{MODULE}}: the TT-facing glue macro of {{TILE}} (seeded once by `python -m kit.tt <tile.yaml> gen` from
// kit/tt/glue_template.sv; this file is yours now: the kit never rewrites it).
//
// The pattern both examples use (kit/README, "Glue macro"):
// - every TT input that reaches the core is gated by ena (TT holds ena low while another design is selected);
// - one sky130_fd_sc_hd__conb_1 per tied output: no tie net is shared, so a flat LVS cannot short two of them;
// - a sky130_fd_sc_hd__buf_4 drives each TT output (the TT output mux and its route are ~1-2 pF);
// - the N-edge ports are the TT pins (flows/{{MODULE}}.pins.cfg puts them on the TT pin pitch), the others face the
//   core on the edges tile.yaml's sides name.
// Hardened by LibreLane (flows/{{MODULE}}.yaml); `prepare` runs it and imports the layout into its changeset.
`default_nettype none

module {{MODULE}} (
{{PORTS}}
);
    // ---- ena gating of the inputs the core uses (example: wire start_g = ui_in[0] & ena;)

    // ---- the core-facing logic: give each driven TT output its _d wire
{{DRIVEN}}

    // ---- tied outputs: one tie cell each
{{TIES}}

    // ---- output drivers
{{BUFS}}
endmodule

`default_nettype wire
