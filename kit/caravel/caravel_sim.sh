#!/bin/bash
# kit/caravel/caravel_sim.sh: Caravel-level simulation of a design: the management core runs a test's firmware (the
# loader of the user CPU, for example) from the SPI flash model, and the test's testbench checks the result. This is
# the template's `make verify-<test>-rtl` (mgmt_core_wrapper's dv/make/sim.makefile: iverilog -DFUNCTIONAL -DSIM
# -DUSE_POWER_PINS -DUNIT_DELAY=#1 -f includes.rtl.caravel ...) with the user project at gate level (its RTL is
# SystemVerilog that Icarus does not take whole) and without the template's docker / venv set-up.
#
#   kit/caravel/caravel_sim.sh [--lib LIB] [--tree DIR] [--test NAME] [--out DIR] [--dry-run]
#
# --tree  the caravel_user_project tree of the #53 export (default: the newest
#         tapeout/chipfoundry-caravel/user_project_wrapper-*/caravel_user_project). Its verilog/dv/<test>/ holds the
#         test (copied there by the export's `dv`): <test>.c (the management firmware) with the headers it includes,
#         <test>_tb.v; its verilog/gl/*.v are the netlists simulated (every one of them).
# --test  default CF_DV_TEST, else <prefix>_boot
# --out   default $CF_OUT/caravel_sim
# Step 1 builds the firmware as cpu.makefile does (mgmt_core_wrapper's crt0_vex.S, isr.c, sections.lds; the hex
# rebased from @10 to @00 for spiflash.v) with the RISC-V gcc CF_GCC_PREFIX (default riscv-none-elf- on PATH, else the
# xPack under $TAPEOUT_DEPS or ~/opt/xpack). Step 2 compiles and runs in CF_PRECHECK_IMAGE (its iverilog and its golden
# Caravel /opt/caravel) with the precheck PDK CF_PDK_PRECHECK. Pass: "Passed" in the log (the template's convention).
# A boot test can take more than an hour: the loader runs from flash (~0.1 ms per Wishbone access).
set -euo pipefail
source "$(dirname "$0")/lib.sh"
cf_args "$@"; set -- "${CF_ARGS[@]+"${CF_ARGS[@]}"}"
TREE=""; TEST=${CF_DV_TEST:-${CF_PREFIX}_boot}; OUT=""
while [ $# -gt 0 ]; do case "$1" in
  --tree) TREE=$2; shift 2;; --test) TEST=$2; shift 2;; --out) OUT=$2; shift 2;;
  *) cf_die "unknown argument $1";; esac; done
[ -n "$TEST" ] || cf_die "name the test (--test, or CF_DV_TEST in cf.env)"
if [ -z "$TREE" ]; then
  TREE=$(ls -d "$PRJ"/tapeout/chipfoundry-caravel/user_project_wrapper-*/caravel_user_project 2>/dev/null | sort | tail -1 || true)
  [ -n "$TREE" ] || cf_die "no exported tree under tapeout/chipfoundry-caravel: export with template (#53) or pass --tree"
  echo "caravel_sim: tree $TREE" >&2
fi
TREE=$(realpath "$TREE")
DV=$TREE/verilog/dv/$TEST
cf_need_file "$DV/$TEST.c" "$DV/${TEST}_tb.v"
GL=("$TREE"/verilog/gl/*.v)
[ -f "${GL[0]}" ] || cf_die "no netlists in $TREE/verilog/gl"
OUT=${OUT:-$(cf_abs "$CF_OUT")/caravel_sim}
mkdir -p "$OUT"; OUT=$(realpath "$OUT")
cf_mount "$OUT" "$TREE" "$CF_MCW" "$(dirname "$CF_PDK_PRECHECK")"
GCC=${CF_GCC_PREFIX:-}
if [ -z "$GCC" ]; then
  if command -v riscv-none-elf-gcc >/dev/null; then GCC=riscv-none-elf-
  else
    g=$(ls -d "$TAPEOUT_DEPS"/xpack-riscv-none-elf-gcc-*/bin "$HOME"/opt/xpack/xpack-riscv-none-elf-gcc-*/bin 2>/dev/null | sort | tail -1 || true)
    [ -n "$g" ] || cf_die "no RISC-V gcc: set CF_GCC_PREFIX"
    GCC=$g/riscv-none-elf-
  fi
fi
V=$CF_MCW/verilog; F=$V/dv/firmware
cf_need_file "$F/crt0_vex.S" "$F/isr.c" "$F/sections.lds"
cf_need_dir "$CF_PDK_PRECHECK"

# 1. the firmware, as cpu.makefile builds a test's (flash image at 0x1000_0000 -> @00000000 for spiflash.v)
build=("${GCC}gcc" -g "-I$F" "-I$V/dv/generated" "-I$V/dv" "-I$V/common" "-I$DV" -march=rv32i_zicsr -mabi=ilp32
       -D__vexriscv__ "-Wl,-Bstatic,-T,$F/sections.lds,--strip-debug" -ffreestanding -nostdlib
       -o "$OUT/$TEST.elf" "$F/crt0_vex.S" "$F/isr.c" "$DV/$TEST.c")
"${build[@]}" 2> "$OUT/gcc.log" || { cat "$OUT/gcc.log"; exit 1; }
"${GCC}objcopy" -O verilog "$OUT/$TEST.elf" "$OUT/$TEST.hex"
sed -i 's/^@10/@00/' "$OUT/$TEST.hex"
"${GCC}size" "$OUT/$TEST.elf" | tail -1

# 2. the user project's file list (gate level) and the testbench
printf -- '-v %s\n' "${GL[@]}" > "$OUT/includes.user"
cp "$DV/${TEST}_tb.v" "$OUT/"

# 3. compile and run in the precheck image (its iverilog and its /opt/caravel)
PDKR=$(dirname "$CF_PDK_PRECHECK")
cf_podman "$CF_PRECHECK_IMAGE" -w "$OUT" -e "VERILOG_PATH=$V" -e CARAVEL_PATH=/opt/caravel/verilog -e "PDK_ROOT=$PDKR" \
  -e "PDK=$(basename "$CF_PDK_PRECHECK")" -- "
  iverilog -V 2>&1 | head -1
  iverilog -Ttyp -DFUNCTIONAL -DSIM -DUSE_POWER_PINS '-DUNIT_DELAY=#1' -DGL_USER \
    -f \$VERILOG_PATH/includes/includes.rtl.caravel -f includes.user -o $TEST.vvp ${TEST}_tb.v > build.log 2>&1 \
    || { tail -30 build.log; exit 1; }
  start=\$(date +%s); vvp -n $TEST.vvp > sim.log 2>&1; echo elapsed \$(( \$(date +%s) - start )) s > time.log"
[ "$DRY" = 1 ] && exit 0
grep -E "Monitor|progress" "$OUT/sim.log" | tail -12 || true
cat "$OUT/time.log"
grep -q "Passed" "$OUT/sim.log" && echo "caravel_sim: $TEST passed" || { echo "caravel_sim: $TEST FAILED ($OUT/sim.log)"; exit 1; }
