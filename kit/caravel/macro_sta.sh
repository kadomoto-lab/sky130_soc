#!/bin/bash
# kit/caravel/macro_sta.sh: multi-corner STA of the hardened macros together, wired as user_project_wrapper.v wires
# them, before the wrapper exists (minutes instead of a wrapper run). Each macro is its final netlist with its own SPEF
# of the corner's RC (or, with --lib-view CELL, its extracted .lib of the corner); the top is the wrapper RTL itself
# (preprocessed: no power pins), at its ports the Caravel boundary of the template's signoff.sdc (kit/caravel/sdc.py
# --sta), the clock ideal up to the macro pins (the wrapper wires are not modelled: there is no wrapper SPEF yet).
# Per corner: the worst setup and hold overall, the hold into and out of each macro, and the hold from the Caravel
# inputs (la_data_in, wbs_*).
#
#   kit/caravel/macro_sta.sh [--lib LIB] [--run CELL=JOB|DIR]... [--lib-view CELL]... [--corners "..."] [--out F]
#                            [--dry-run]
#
# The macros: CF_MACROS ("cell[:flow] ...", default the cells the wrapper RTL instantiates that have a flow in flows/).
# Their runs: --run, else CF_MACRO_RUN_<cell>, else the newest finished run of the macro's flow.
# The period: CF_CLOCK_PERIOD (ns, required). Corners: CF_MACRO_STA_CORNERS, else nom ff/tt/ss, min_ff, max_ss.
# Runs OpenSTA in CF_LIBRELANE_IMAGE; the PDK is the one the first macro run used. --out may be relative (to the
# current directory) and anywhere: its directory is mounted. Verdict (kit/caravel/sta_verdict.py, appended to the
# report): exit 0 only when every corner printed its line, no slack on it is negative and OpenSTA printed no Error.
set -euo pipefail
source "$(dirname "$0")/lib.sh"
cf_args "$@"; set -- "${CF_ARGS[@]+"${CF_ARGS[@]}"}"
declare -A RUNS=() LIBVIEW=()
CORNERS=${CF_MACRO_STA_CORNERS:-"nom_ff_n40C_1v95 nom_tt_025C_1v80 nom_ss_100C_1v60 min_ff_n40C_1v95 max_ss_100C_1v60"}
OUT=""
while [ $# -gt 0 ]; do case "$1" in
  --run) RUNS[${2%%=*}]=${2#*=}; shift 2;; --lib-view) LIBVIEW[$2]=1; shift 2;;
  --corners) CORNERS=$2; shift 2;; --out) OUT=$2; shift 2;;
  *) cf_die "unknown argument $1";; esac; done
[ -n "${CF_CLOCK_PERIOD:-}" ] || cf_die "CF_CLOCK_PERIOD (ns) is not set in libs/$LIB/cf.env"
WV=$(cf_abs "$CF_WRAPPER_V")
TSDC=$CF_TEMPLATE/openlane/user_project_wrapper/signoff.sdc
cf_need_file "$WV" "$TSDC"
OUT=${OUT:-$(cf_abs "$CF_OUT")/macro_sta.txt}
OUT=$(cf_abs_cwd "$OUT")                                   # podman -w needs an absolute path
mkdir -p "$(dirname "$OUT")"
T=$(mktemp -d "$(dirname "$OUT")/.macro_sta.XXXXXX")    # next to the report; mounted below if outside $HOME / the project
trap 'rm -rf "$T"' EXIT
cf_mount "$T"
python3 "$KIT_CARAVEL/vpp.py" pp "$WV" > "$T/top.v"
python3 "$KIT_CARAVEL/sdc.py" --sta --period "$CF_CLOCK_PERIOD" --ports-from "$T/top.v" --module user_project_wrapper \
  --template-sdc "$TSDC" --clock-port "$CF_CLOCK_PORT" > "$T/top.sdc"

MACROS=${CF_MACROS:-}
if [ -z "$MACROS" ]; then
  for c in $(grep -oE '^\s*[A-Za-z_][A-Za-z0-9_]*\s+[A-Za-z_][A-Za-z0-9_]*\s*\($' "$T/top.v" | awk '{print $1}'); do
    [ -f "$PRJ/flows/$c.yaml" ] && MACROS+="$c "
  done
fi
[ -n "$MACROS" ] || cf_die "no macros: set CF_MACROS"
LINES=""; PDK=""
for m in $MACROS; do
  cell=${m%%:*}; flow=${m#*:}; [ "$flow" = "$m" ] && flow=$cell
  inst=$(grep -E "^\s*$cell\s+[A-Za-z_][A-Za-z0-9_]*\s*\(" "$T/top.v" | head -1 | awk '{print $2}' || true)
  [ -n "$inst" ] || cf_die "$cell is not instantiated in $CF_WRAPPER_V"
  var=CF_MACRO_RUN_$cell
  r=${RUNS[$cell]:-${!var:-}}
  if [ -n "$r" ]; then r=$(cf_run "$r"); else r=$(cf_latest_run "$flow"); fi
  cf_need_file "$r/runs/undine/final/nl/$cell.nl.v"
  [ -n "$PDK" ] || PDK=$(cf_run_pdk "$r")
  cf_mount "$r"
  LINES+="$cell $inst $r/runs/undine/final ${LIBVIEW[$cell]:-0}"$'\n'
done
LIBDIR=$PDK/libs.ref/sky130_fd_sc_hd/lib
cf_mount "$PDK"
{
echo "# macro_sta: $CF_WRAPPER_V at ${CF_CLOCK_PERIOD} ns, PDK $PDK, image $CF_LIBRELANE_IMAGE"
echo "$LINES" | sed '/^$/d; s/^/# macro: /'
} > "$OUT"
for corner in $CORNERS; do
  rc=${corner%%_*}; lib=${corner#*_}
  {
    echo "read_liberty $LIBDIR/sky130_fd_sc_hd__${lib}.lib"
    echo "$LINES" | while read -r cell inst fin lv; do
      [ -n "$cell" ] || continue
      if [ "$lv" = 1 ]; then echo "read_liberty $fin/lib/$corner/${cell}__$corner.lib"; else echo "read_verilog $fin/nl/$cell.nl.v"; fi
    done
    echo "read_verilog $T/top.v"
    echo "link_design user_project_wrapper"
    echo "$LINES" | while read -r cell inst fin lv; do
      if [ -n "$cell" ] && [ "$lv" = 0 ]; then echo "read_spef -path $inst $fin/spef/$rc/$cell.$rc.spef"; fi
    done
    echo "read_sdc $T/top.sdc"
    echo "set corner $corner"
    echo "set macros {$(echo "$LINES" | awk 'NF {printf "%s ", $2}')}"
    cat <<'EOT'
proc ws {args} { set p [lindex [eval find_timing_paths $args -sort_by_slack -group_path_count 1] 0]; if {$p == ""} {return "none"}; return [format %.3f [get_property $p slack]] }
proc dirpins {inst dir} { set r {}; foreach p [get_pins $inst/*] { if {[get_property $p direction] == $dir} { lappend r $p } }; return $r }
set line [format "%-18s setup %7s hold %7s | from la_data_in %7s wbs_* %7s" $corner \
  [ws -path_delay max] [ws -path_delay min] \
  [ws -path_delay min -from [get_ports {la_data_in[*]}]] \
  [ws -path_delay min -from [get_ports {wbs_adr_i[*] wbs_dat_i[*] wbs_sel_i[*] wbs_we_i wbs_cyc_i wbs_stb_i}]]]
foreach inst $macros {
  set mi [dirpins $inst input]; set mo [dirpins $inst output]
  append line [format " | %s: hold-> %7s hold<- %7s" $inst \
    [expr {[llength $mi] ? [ws -path_delay min -through $mi] : "none"}] \
    [expr {[llength $mo] ? [ws -path_delay min -through $mo] : "none"}]]
}
puts $line
EOT
  } > "$T/run_$corner.tcl"
done
cf_podman "$CF_LIBRELANE_IMAGE" -w "$T" -- "
  for c in $CORNERS; do sta -no_splash -exit run_\$c.tcl 2>&1 | grep -v '^Warning: .*\(not found\|instance\)' | grep -E 'setup|Error' || true; done" | tee -a "$OUT"
[ "$DRY" = 1 ] && exit 0
echo "macro_sta: report $OUT"
# the verdict: every corner reported, no negative slack, no OpenSTA error; exit 1 otherwise
python3 "$KIT_CARAVEL/sta_verdict.py" --name macro_sta --corners "$CORNERS" "$OUT" | tee -a "$OUT"
