# tt_pll_glue SDC (PnR and sign-off): four clocks, asynchronous to one another except dclk, which is generated.
#   clk  - the TT clock = the PLL reference. 20 ns (TT's 50 MHz maximum; the design point is ~8.75 MHz, 114 ns).
#   vco  - the VCO: 2.5 ns (400 MHz; the VCO reaches ~380 MHz at VCTRL = 1.8 V, ff / -40 C).
#   dclk - VCO / 8, the prescaler MSB through u_dclk_buf (a named clkbuf_4 in the RTL): clocks this macro's dclk
#          domain and, outside, dig_clk_div (whose clk_out comes back as fb, its tick as fb_tick).
#   fb   - the divider output: only clocks the FB gate latch (u_fb_gate); asynchronous to clk by nature.
# The level crossings are synchronised (dig_sync2) or are clock gates whose enable timing is set by design
# (u_ref_gate: run from the clk domain; u_fb_gate: fb_en, clk domain, latched in the fb gate): clock groups asynchronous.
create_clock -name clk -period 20.0 [get_ports clk]
create_clock -name vco -period 2.5 [get_ports vco]
create_clock -name fb -period 20.0 [get_ports fb]
create_generated_clock -name dclk -source [get_ports vco] -divide_by 8 [get_pins u_dclk_buf/X]
set_clock_groups -asynchronous -group {clk} -group {vco dclk} -group {fb}
set_clock_uncertainty 0.15 [all_clocks]
set_clock_transition 0.15 [all_clocks]
set_propagated_clock [all_clocks]

set_max_fanout $::env(MAX_FANOUT_CONSTRAINT) [current_design]
if { [info exists ::env(MAX_TRANSITION_CONSTRAINT)] } {
    set_max_transition $::env(MAX_TRANSITION_CONSTRAINT) [current_design]
}
set_driving_cell -lib_cell sky130_fd_sc_hd__inv_2 -pin Y [all_inputs]
set_load 0.03 [all_outputs]

# TT inputs (ena, rst_n, ui_in): asynchronous, synchronised inside (loop_en / ena -> run, the resets) or static
# (tap_en, div: set while the loop is open). No timing to the TT pins.
set_false_path -from [get_ports {ena rst_n ui_in[*]}]
# monitors and static outputs: no timing
set_false_path -to [get_ports {uo_out[*] tap_en tap_en_n div[*]}]
# dig_clk_div: its tick is a dclk-domain output (flop to flop through the macro edge), drst_n / den go to its flops.
# 30 % of the dclk period (20 ns) each side for the wires and the other macro's clk-to-q / setup.
set_input_delay 6.0 -clock dclk [get_ports fb_tick]
set_output_delay 6.0 -clock dclk [get_ports {drst_n den}]
# the PFD inputs are clock outputs of the gates (and of the flush ORs, whose REF / FB skew the tile checks): no data timing
set_false_path -to [get_ports {ref_pfd fb_pfd}]
