#!/bin/bash
# kit/caravel/wrapper_sta.sh: per-corner timing of a hardened user_project_wrapper at its interfaces, from the
# wrapper run's own views (the inputs of LibreLane's multi-corner STA of that run): the wrapper netlist with its SPEF
# of the corner's RC, every macro the run placed as its netlist with its own SPEF of the same RC (hierarchical: each
# macro cell is timed with the corner's liberty), and the SDC LibreLane wrote for the wrapper (the template's
# signoff.sdc, resolved). It adds what LibreLane's summary does not break out, per corner: the worst setup and hold
# overall, the hold into and out of each macro, from the Caravel inputs (wbs_*, la_data_in) and at the outputs
# (wbs_dat_o / wbs_ack_o / la_data_out / user_irq), and the number of max-slew / max-capacitance violators.
#
#   kit/caravel/wrapper_sta.sh [--lib LIB] [--run JOB|DIR] [--corners "c1 c2 ..."] [--out FILE] [--dry-run]
#
# --run    the wrapper's LibreLane run (default CF_WRAPPER_RUN, else the newest finished run of CF_WRAPPER_FLOW)
# --corners LibreLane corner names (default CF_STA_CORNERS, else all 9 of sky130: {nom,min,max}_{tt,ss,ff})
# --out    the report (default $CF_OUT/wrapper_sta_<job>.txt)
# Runs OpenSTA in CF_LIBRELANE_IMAGE (podman); the PDK is the one the run used (its status.json). --out may be
# relative (to the current directory) and anywhere: its directory is mounted. Verdict (kit/caravel/sta_verdict.py,
# appended to the report): exit 0 only when every corner printed its line, no slack on it is negative, OpenSTA printed
# no Error and every corner has 0 max-slew / max-capacitance violators.
set -euo pipefail
source "$(dirname "$0")/lib.sh"
cf_args "$@"; set -- "${CF_ARGS[@]+"${CF_ARGS[@]}"}"
RUN=${CF_WRAPPER_RUN:-}; CORNERS=${CF_STA_CORNERS:-}; OUT=""
while [ $# -gt 0 ]; do case "$1" in
  --run) RUN=$2; shift 2;; --corners) CORNERS=$2; shift 2;; --out) OUT=$2; shift 2;;
  *) cf_die "unknown argument $1";; esac; done
if [ -n "$RUN" ]; then RUN=$(cf_run "$RUN"); else RUN=$(cf_latest_run "$CF_WRAPPER_FLOW"); fi
TOP=user_project_wrapper
F=$RUN/runs/undine/final
M=$RUN/macros
cf_need_file "$F/nl/$TOP.nl.v" "$F/sdc/$TOP.sdc"
CORNERS=${CORNERS:-"nom_tt_025C_1v80 nom_ss_100C_1v60 nom_ff_n40C_1v95 min_tt_025C_1v80 min_ss_100C_1v60 min_ff_n40C_1v95 max_tt_025C_1v80 max_ss_100C_1v60 max_ff_n40C_1v95"}
PDK=$(cf_run_pdk "$RUN")
cf_mount "$RUN" "$PDK"
LIBDIR=$PDK/libs.ref/sky130_fd_sc_hd/lib
OUT=${OUT:-$(cf_abs "$CF_OUT")/wrapper_sta_$(basename "$RUN").txt}
OUT=$(cf_abs_cwd "$OUT")                                   # podman -w needs an absolute path
mkdir -p "$(dirname "$OUT")"
T=$(mktemp -d "$(dirname "$OUT")/.wrapper_sta.XXXXXX")    # next to the report; mounted below if outside $HOME / the project
trap 'rm -rf "$T"' EXIT
cf_mount "$T"

# the macros the run placed: macros/<flow>/<cell>.nl.v, instance names from the wrapper netlist
MACRO_LINES=""
for d in "$M"/*/; do
  [ -d "$d" ] || continue
  for nl in "$d"*.nl.v; do
    cell=$(basename "$nl" .nl.v)
    inst=$(grep -E "^\s*$cell\s+[A-Za-z_][A-Za-z0-9_]*\s*\(" "$F/nl/$TOP.nl.v" | head -1 | awk '{print $2}' || true)
    [ -n "$inst" ] || { echo "note: $cell is not instantiated in $TOP" >&2; continue; }
    MACRO_LINES+="$cell $inst $d"$'\n'
  done
done
[ -n "$MACRO_LINES" ] || cf_die "no macros under $M"

{
echo "# wrapper_sta: $(basename "$RUN") ($TOP), PDK $PDK, image $CF_LIBRELANE_IMAGE"
echo "$MACRO_LINES" | sed '/^$/d; s/^/# macro: /'
} > "$OUT"
for corner in $CORNERS; do
  rc=${corner%%_*}; lib=${corner#*_}
  {
    echo "read_liberty $LIBDIR/sky130_fd_sc_hd__${lib}.lib"
    echo "$MACRO_LINES" | while read -r cell inst d; do if [ -n "$cell" ]; then echo "read_verilog $d$cell.nl.v"; fi; done
    echo "read_verilog $F/nl/$TOP.nl.v"
    echo "link_design $TOP"
    echo "read_spef $F/spef/$rc/$TOP.$rc.spef"
    echo "$MACRO_LINES" | while read -r cell inst d; do if [ -n "$cell" ]; then echo "read_spef -path $inst ${d}spef_${rc}_$cell.$rc.spef"; fi; done
    echo "read_sdc $F/sdc/$TOP.sdc"
    cat <<'EOT'
proc ws {args} { set p [lindex [eval find_timing_paths $args -sort_by_slack -group_path_count 1] 0]; if {$p == ""} {return "none"}; return [format %.3f [get_property $p slack]] }
proc dirpins {inst dir} { set r {}; foreach p [get_pins $inst/*] { if {[get_property $p direction] == $dir} { lappend r $p } }; return $r }
set ins [get_ports {wbs_adr_i[*] wbs_dat_i[*] wbs_sel_i[*] wbs_we_i wbs_cyc_i wbs_stb_i la_data_in[*]}]
set outs [get_ports {wbs_dat_o[*] wbs_ack_o la_data_out[*] user_irq[*]}]
EOT
    echo "set corner $corner"
    echo "set macros {$(echo "$MACRO_LINES" | awk 'NF {printf "%s ", $2}')}"
    cat <<'EOT'
set line [format "%-18s setup %7s hold %7s | in: setup %7s hold %7s | out: setup %7s hold %7s" $corner \
  [ws -path_delay max] [ws -path_delay min] \
  [ws -path_delay max -from $ins] [ws -path_delay min -from $ins] [ws -path_delay max -to $outs] [ws -path_delay min -to $outs]]
foreach inst $macros {
  set mi [dirpins $inst input]; set mo [dirpins $inst output]
  append line [format " | %s: hold-> %7s hold<- %7s" $inst \
    [expr {[llength $mi] ? [ws -path_delay min -through $mi] : "none"}] \
    [expr {[llength $mo] ? [ws -path_delay min -through $mo] : "none"}]]
}
puts $line
report_check_types -max_slew -max_capacitance -violators > chk.rpt
set fh [open chk.rpt]; set nv [regexp -all {VIOLATED} [read $fh]]; close $fh
puts "$corner slew/cap violators: $nv"
EOT
  } > "$T/run_$corner.tcl"
done
cf_podman "$CF_LIBRELANE_IMAGE" -w "$T" -- "
  for c in $CORNERS; do sta -no_splash -exit run_\$c.tcl 2>&1 | grep -E 'setup|violator|Error' || true; done" | tee -a "$OUT"
[ "$DRY" = 1 ] && exit 0
echo "wrapper_sta: report $OUT"
# the verdict: every corner reported, no negative slack, no OpenSTA error, 0 slew/cap violators; exit 1 otherwise
python3 "$KIT_CARAVEL/sta_verdict.py" --name wrapper_sta --corners "$CORNERS" --violators "$OUT" | tee -a "$OUT"
