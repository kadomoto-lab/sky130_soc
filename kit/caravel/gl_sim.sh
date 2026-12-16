#!/bin/bash
# kit/caravel/gl_sim.sh: gate-level simulation of a hardened user_project_wrapper with Icarus Verilog (the one in
# CF_LIBRELANE_IMAGE, through podman) and the PDK's functional standard-cell models (primitives.v + sky130_fd_sc_hd.v
# with FUNCTIONAL and UNIT_DELAY=#1: 1 ns clock-to-q on every flop, zero-delay logic).
#
#   kit/caravel/gl_sim.sh [--lib LIB] [--tb TB] [--run JOB|DIR] [--nl CELL=FILE]... [--out DIR] [--dry-run]
#
# --run    the wrapper's LibreLane run: its final netlist and the netlists of every macro it placed
#          (macros/<flow>/*.nl.v): the whole wrapper at gate level. Default CF_WRAPPER_RUN, else the newest finished
#          run of CF_WRAPPER_FLOW.
# --nl     a pilot: CELL from that netlist, the wrapper and every other cell from RTL (CF_GL_RTL, project-relative
#          globs); repeat for several cells. The PDK is then $PDK_ROOT/sky130A (default ~/.ciel/sky130A).
# --tb     the testbench libs/<lib>/<TB>/<TB>.sv (default the first of CF_GL_TBS); compiled with -DGL, which leaves
#          out a testbench's RTL-only hierarchical monitors. Extra sources per testbench: CF_GL_EXTRA_<TB>
#          (project-relative, e.g. a board model from .undine/deps).
# --out    default $CF_OUT/gl_sim/<TB>
# Pass: the simulation log has no "FAIL" / "Error" line and ends with the testbench's pass message (CF_GL_PASS,
# default "PASS"); the exit status says so.
#
# Why Icarus and not Undine's run_rtl_sim (Verilator): Verilator mis-simulates these netlists (a CPU's first jal went
# to the wrong target). Why no SDF: Icarus annotates only cell delays, and the timed models are many times slower; the
# multi-corner STA of the run covers timing. Icarus needs three testbench edits, made on copies (CF_GL_REPLACE for
# design-specific ones, "old=>new" entries separated by ";;"): an unpacked-array localparam becomes a variable,
# EXPECT.len() of a string localparam becomes its number.
set -euo pipefail
source "$(dirname "$0")/lib.sh"
cf_args "$@"; set -- "${CF_ARGS[@]+"${CF_ARGS[@]}"}"
TB=""; RUN=${CF_WRAPPER_RUN:-}; OUT=""; declare -A NL=()
while [ $# -gt 0 ]; do case "$1" in
  --tb) TB=$2; shift 2;; --run) RUN=$2; shift 2;; --nl) NL[${2%%=*}]=$(realpath "${2#*=}"); shift 2;;
  --out) OUT=$2; shift 2;; *) cf_die "unknown argument $1";; esac; done
TB=${TB:-$(echo "${CF_GL_TBS:-}" | awk '{print $1}')}
[ -n "$TB" ] || cf_die "name the testbench (--tb, or CF_GL_TBS in cf.env)"
TBSRC=$PRJ/libs/$LIB/$TB/$TB.sv
cf_need_file "$TBSRC"
SRC=()
if [ ${#NL[@]} -eq 0 ]; then
  if [ -n "$RUN" ]; then RUN=$(cf_run "$RUN"); else RUN=$(cf_latest_run "$CF_WRAPPER_FLOW"); fi
  WNL=$RUN/runs/undine/final/nl/user_project_wrapper.nl.v
  cf_need_file "$WNL"
  SRC+=("$WNL")
  for f in "$RUN"/macros/*/*.nl.v; do [ -f "$f" ] && SRC+=("$f"); done
  PDK=$(cf_run_pdk "$RUN")
  WHAT="wrapper run $(basename "$RUN") (gate level: $(cd "$RUN/macros" 2>/dev/null && ls | tr '\n' ' '))"
else
  [ -n "${CF_GL_RTL:-}" ] || cf_die "a pilot (--nl) needs CF_GL_RTL: the RTL of the wrapper and the other cells"
  for g in $CF_GL_RTL; do
    for f in $(cd "$PRJ" && ls $g 2>/dev/null); do
      m=$(basename "$f" .sv); m=${m%.v}
      [ -n "${NL[$m]:-}" ] && continue
      SRC+=("$PRJ/$f")
    done
  done
  for c in "${!NL[@]}"; do SRC+=("${NL[$c]}"); done
  PDK=${PDK_ROOT:-$HOME/.ciel}/sky130A
  WHAT="pilot (gate level: ${!NL[*]}; the rest RTL)"
fi
HD=$PDK/libs.ref/sky130_fd_sc_hd/verilog
OUT=${OUT:-$(cf_abs "$CF_OUT")/gl_sim/$TB}
mkdir -p "$OUT"; OUT=$(realpath "$OUT")
cf_mount "$OUT" "$PDK" ${RUN:+"$RUN"}
for f in "${NL[@]+"${NL[@]}"}"; do cf_mount "$(dirname "$f")"; done
EXTRA_VAR=CF_GL_EXTRA_$TB
copies=("$TBSRC")
for f in ${!EXTRA_VAR:-}; do copies+=("$(cf_abs "$f")"); done
cf_need_file "${copies[@]}"
# Icarus edits on copies of the testbench and the extra sources (the originals stay untouched)
python3 - "$OUT" "${CF_GL_REPLACE:-}" "${copies[@]}" <<'EOP'
import os, re, sys
out, repl, files = sys.argv[1], sys.argv[2], sys.argv[3:]
pairs = [tuple(x.split("=>", 1)) for x in repl.split(";;") if "=>" in x]
for i, f in enumerate(files):
    s = open(f).read()
    if i == 0:   # the testbench
        s = re.sub(r"localparam\s+logic\s*\[31:0\]\s*(\w+)\s*\[(\w+)\]\s*=\s*'\{",
                   lambda m: f"logic [31:0] {m.group(1)} [0:{m.group(2)}-1];\n  initial {m.group(1)} = '{{", s, count=1)
        m = re.search(r'localparam string\s+EXPECT\s*=\s*"((?:[^"\\]|\\.)*)"', s)
        if m:
            s = s.replace("EXPECT.len()", str(len(m.group(1).encode().decode("unicode_escape"))))
    for a, b in pairs:
        s = s.replace(a, b)
    open(os.path.join(out, os.path.basename(f)), "w").write(s)
EOP
for f in "${copies[@]}"; do SRC+=("$OUT/$(basename "$f")"); done
echo "$WHAT, tb $TB" | tee "$OUT/what.txt"
printf '%s\n' "${SRC[@]}" > "$OUT/sources.txt"
cf_need_file "$HD/primitives.v" "$HD/sky130_fd_sc_hd.v"
QSRC=$(printf '%q ' "$HD/primitives.v" "$HD/sky130_fd_sc_hd.v" "${SRC[@]}")    # quoted for the bash -c string
cf_podman "$CF_LIBRELANE_IMAGE" -w "$OUT" -- "
  iverilog -V 2>&1 | head -1
  iverilog -g2012 -DGL -DFUNCTIONAL '-DUNIT_DELAY=#1' -s $TB -o sim.vvp $QSRC > build.log 2>&1 || { tail -40 build.log; exit 1; }
  start=\$(date +%s); vvp -n sim.vvp > sim.log 2>&1; echo elapsed \$(( \$(date +%s) - start )) s > time.log"
[ "$DRY" = 1 ] && exit 0
tail -5 "$OUT/sim.log"
cat "$OUT/time.log"
PASS=${CF_GL_PASS:-PASS}
if grep -qE '\bFAIL|^Error|ERROR' "$OUT/sim.log" || ! grep -q "$PASS" "$OUT/sim.log"; then
  echo "gl_sim: $TB FAILED ($OUT/sim.log)"; exit 1
fi
echo "gl_sim: $TB passed ($OUT/sim.log)"
