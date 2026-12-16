# ---------------------------------------------------------------- the RAM macro (dig_ram_sp, u_ram in the wrapper)
# ram_rdata: dig_ram_sp's clk -> rdata is 2.11 ns (min_ff), 3.17 ns (min_tt), 5.72 ns (min_ss) .. 6.45 ns (max_ss)
# in its extracted .lib, from its clk pin, which the wrapper wires straight to wb_clk_i (no clock tree). Max: 7 ns.
# Hold: an SDC delay is one number for every corner, and the RAM's clk -> rdata grows with the corner just like this
# macro's clock insertion delay (1.5 ns ff .. 3.4 ns ss) does, so a constant that is right at ff (2.0 ns) asks for
# hold buffers at ss the real RAM does not need (4 endpoints on the trial-3a netlist), and one right at ss hides ff.
# The hold of ram_rdata is therefore not checked here but with both macros' real corner views
# (kit/caravel/macro_sta.sh, column "hold from RAM": +0.91 ns ff .. +3.18 ns ss) and by the wrapper's sign-off.
set_input_delay -max 7.0 -clock $clocks [get_ports {ram_rdata[*]}]
set_input_delay -min 2.0 -clock $clocks [get_ports {ram_rdata[*]}]
set_false_path -hold -from [get_ports {ram_rdata[*]}]
set_input_transition 0.2 [get_ports {ram_rdata[*]}]
# ram_* outputs drive dig_ram_sp's inputs, whose hold requirement (its .lib, relative to its clk pin, which the
# wrapper wires to wb_clk_i like this macro's) is up to 1.17 ns (ff), 1.78 ns (tt) and 3.27 ns (ss) on wdata,
# 0.74 / 1.07 / 1.84 ns on cs / be. The wrapper's STA times both macros with their nom_tt view only, so the margin
# is made here: every ram_* output arrives at least 1.5 ns after the clock edge at the macro pin in every corner
# (the ff corner binds; tt and ss follow with their slower cells). Since cf_mcu_wb registers the RAM window access,
# every ram_* output is launched by a flop of this macro (no wbs_*_i -> ram_* path, review finding 1).
# Max: 8 ns, as before (dig_ram_sp's setup requirement is in its .lib; 32 ns of the 40 ns period is left).
set_output_delay -max 8.0  -clock $clocks [get_ports {ram_cs ram_we ram_be[*] ram_addr[*] ram_wdata[*]}]
set_output_delay -min -1.5 -clock $clocks [get_ports {ram_cs ram_we ram_be[*] ram_addr[*] ram_wdata[*]}]
set_load 0.03 [get_ports {ram_cs ram_we ram_be[*] ram_addr[*] ram_wdata[*]}]
