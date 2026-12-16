# flush_skew.tcl: OpenSTA, the flush edge's arrival at ref_pfd and fb_pfd (phase-2 review finding 5).
# Both PFD inputs get their flush edge from the one flop _217_ (Q = flush) through u_ref_or / u_fb_or and the output
# buffers that CTS / resizing put behind them; the SDC false-paths both ports, so no LibreLane check sees this skew.
set run $::env(RUN)
set pdk $::env(PDKLIB)
foreach {corner lib spef} {
    ss_100C_1v60 sky130_fd_sc_hd__ss_100C_1v60.lib max
    tt_025C_1v80 sky130_fd_sc_hd__tt_025C_1v80.lib nom
    ff_n40C_1v95 sky130_fd_sc_hd__ff_n40C_1v95.lib min } {
  sta::clear_sta
  read_liberty $pdk/$lib
  read_verilog $run/final/nl/tt_pll_glue.nl.v
  link_design tt_pll_glue
  read_spef $run/final/spef/$spef/tt_pll_glue.$spef.spef
  create_clock -name clk -period 20 [get_ports clk]
  set_propagated_clock [get_clocks clk]
  # the tile's met3 runs to pll_ana's REF / FB pins (straight, ~10 um) and the PFD input: ~10 fF each
  set_load 0.010 [get_ports {ref_pfd fb_pfd}]
  puts "=== corner $corner (spef $spef)"
  foreach p {ref_pfd fb_pfd} {
    foreach mm {max min} {
      report_checks -unconstrained -path_delay $mm -through [get_pins _217_/Q] -rise_to [get_ports $p] -format full -digits 4
    }
  }
}
exit
