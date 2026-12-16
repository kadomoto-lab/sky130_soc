# kit/caravel/lib.sh: sourced by the Caravel scripts (bash). Finds the project, reads libs/<lib>/cf.env and gives
# the helpers the scripts share. Nothing here names a design or an absolute path: everything comes from cf.env,
# TAPEOUT_DEPS (default ~/tapeout-deps) and the defaults below.
#
#   source "$(dirname "$0")/lib.sh"; cf_args "$@"; set -- "${CF_ARGS[@]}"
#
# Common options of every script: --lib LIB (default: $CF_LIB, else the one library with a cf.env), --dry-run
# (print the container commands instead of running them; inputs are still checked).

KIT_CARAVEL=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
PRJ=$(cd "$KIT_CARAVEL/../.." && pwd)
TAPEOUT_DEPS=${TAPEOUT_DEPS:-$HOME/tapeout-deps}
DRY=0
# the pinned container images: kit/env.py (MPW_PRECHECK_IMAGE, LIBRELANE_IMAGE, by digest); cf.env may override them
_pins=$(cd "$PRJ" && PYTHONPATH="$PRJ" python3 -m kit.env pins 2>/dev/null | grep -E '^(MPW_PRECHECK_IMAGE|LIBRELANE_IMAGE)=[A-Za-z0-9./:@_-]+$' || true)
eval "$_pins"
[ -n "${MPW_PRECHECK_IMAGE:-}" ] && [ -n "${LIBRELANE_IMAGE:-}" ] || { echo "kit/caravel/lib.sh: python3 -m kit.env pins gave no image pins" >&2; exit 2; }

# _cf_pdk BASE: BASE/sky130A, else the one ciel install BASE/ciel/sky130/versions/<commit>/sky130A
_cf_pdk() {
  local base=$1 v
  if [ -e "$base/sky130A" ]; then echo "$base/sky130A"; return; fi
  v=("$base"/ciel/sky130/versions/*/sky130A)
  if [ ${#v[@]} -eq 1 ] && [ -d "${v[0]}" ]; then echo "${v[0]}"; else echo "$base/sky130A"; fi
}

cf_die() { echo "$(basename "$0"): $*" >&2; exit 2; }

# cf_args "$@": takes --lib and --dry-run, loads cf.env, leaves the other arguments in CF_ARGS
cf_args() {
  CF_ARGS=()
  local lib=${CF_LIB:-}
  while [ $# -gt 0 ]; do
    case "$1" in
      --lib) lib=$2; shift 2;;
      --dry-run) DRY=1; shift;;
      *) CF_ARGS+=("$1"); shift;;
    esac
  done
  if [ -z "$lib" ]; then
    local found=("$PRJ"/libs/*/cf.env)
    [ ${#found[@]} -eq 1 ] && [ -f "${found[0]}" ] || cf_die "name the library (--lib): one libs/<lib>/cf.env expected"
    lib=$(basename "$(dirname "${found[0]}")")
  fi
  [ -f "$PRJ/libs/$lib/cf.env" ] || cf_die "libs/$lib/cf.env not found (see kit/caravel/cf.env.example)"
  LIB=$lib
  export PRJ LIB TAPEOUT_DEPS
  set -a
  # shellcheck disable=SC1090
  . "$PRJ/libs/$LIB/cf.env"
  set +a
  CF_DESIGN=${CF_DESIGN:-$LIB}
  CF_PREFIX=${CF_PREFIX:-$LIB}
  CF_CLOCK_PORT=${CF_CLOCK_PORT:-wb_clk_i}
  CF_WRAPPER_FLOW=${CF_WRAPPER_FLOW:-user_project_wrapper}
  CF_WRAPPER_V=${CF_WRAPPER_V:-libs/$LIB/user_project_wrapper/user_project_wrapper.v}
  CF_TEMPLATE=${CF_TEMPLATE:-$TAPEOUT_DEPS/caravel_user_project}
  CF_MCW=${CF_MCW:-$TAPEOUT_DEPS/mgmt_core_wrapper}
  CF_PRECHECK_SRC=${CF_PRECHECK_SRC:-$TAPEOUT_DEPS/src/cf-precheck}
  CF_PDK_PRECHECK=${CF_PDK_PRECHECK:-$(_cf_pdk "$TAPEOUT_DEPS/pdks")}
  CF_PDK_LVS=${CF_PDK_LVS:-$(_cf_pdk "$TAPEOUT_DEPS/pdks-lvs")}
  CF_PRECHECK_IMAGE=${CF_PRECHECK_IMAGE:-$MPW_PRECHECK_IMAGE}
  CF_LIBRELANE_IMAGE=${CF_LIBRELANE_IMAGE:-$LIBRELANE_IMAGE}
  CF_RUNS=${CF_RUNS:-runs}
  CF_OUT=${CF_OUT:-tapeout/$CF_DESIGN}
  CF_DEPS=${CF_DEPS:-.undine/deps}
}

# cf_abs PATH: absolute (a relative path is taken from the project)
cf_abs() { case "$1" in /*) echo "$1";; "") echo "";; *) echo "$PRJ/$1";; esac; }

# cf_run JOB|PATH: the run directory of a LibreLane job (a job id under $CF_RUNS, or a path)
cf_run() {
  local r=$1
  if [ -d "$r" ]; then (cd "$r" && pwd); return; fi
  [ -d "$(cf_abs "$CF_RUNS")/$r" ] || cf_die "no LibreLane run $r (under $CF_RUNS, or give its path)"
  echo "$(cf_abs "$CF_RUNS")/$r"
}

# cf_latest_run FLOW: the newest finished run of FLOW under $CF_RUNS (a warning names it: pass the run you imported)
cf_latest_run() {
  local d
  d=$(python3 - "$(cf_abs "$CF_RUNS")" "$1" <<'EOP'
import json, os, sys
root, flow = sys.argv[1], sys.argv[2]
best = None
for d in sorted(os.listdir(root)) if os.path.isdir(root) else []:
    try:
        s = json.load(open(os.path.join(root, d, "status.json")))
    except (OSError, ValueError):
        continue
    if s.get("flow") == flow and s.get("state") == "done" and s.get("kind", "librelane") == "librelane":
        best = d
print(best or "")
EOP
)
  [ -n "$d" ] || cf_die "no finished run of flow $1 under $CF_RUNS: pass --run"
  echo "$(basename "$0"): using the newest finished run of $1: $d (pass --run to choose)" >&2
  echo "$(cf_abs "$CF_RUNS")/$d"
}

# cf_run_pdk RUNDIR: the PDK variant directory the run used (--pdk-root of its command, + /sky130A); else $PDK_ROOT
cf_run_pdk() {
  python3 - "$1" "${PDK_ROOT:-$HOME/.ciel}" <<'EOP'
import json, os, sys
run, fallback = sys.argv[1], sys.argv[2]
try:
    s = json.load(open(os.path.join(run, "status.json")))
    cmd = s.get("command", "").split()
    root = cmd[cmd.index("--pdk-root") + 1]
    pdk = cmd[cmd.index("--pdk") + 1] if "--pdk" in cmd else "sky130A"
except (OSError, ValueError, IndexError):
    root, pdk = fallback, "sky130A"
print(os.path.join(root, pdk))
EOP
}

# cf_podman IMAGE [podman options --] CMD...: runs CMD (a bash -c string) in IMAGE with $HOME, the project,
# TAPEOUT_DEPS and the extra mounts in CF_MOUNTS visible at the same paths. --dry-run prints it.
cf_podman() {
  local img=$1; shift
  local opts=()
  while [ $# -gt 0 ] && [ "$1" != "--" ]; do opts+=("$1"); shift; done
  [ "${1:-}" = "--" ] && shift
  local mounts=() m seen=":"
  for m in "$HOME" "$PRJ" "$(readlink -f "$TAPEOUT_DEPS" 2>/dev/null || echo "$TAPEOUT_DEPS")" ${CF_MOUNTS:-}; do
    [ -e "$m" ] || continue
    case "$seen" in *":$m:"*) continue;; esac
    case "$m/" in "$HOME"/*) [ "$m" != "$HOME" ] && continue;; esac
    seen="$seen$m:"; mounts+=(-v "$m:$m")
  done
  local cmd=(podman run --rm --security-opt label=disable "${mounts[@]}" "${opts[@]}" "$img" bash -c "$*")
  if [ "$DRY" = 1 ]; then
    printf 'DRY-RUN:'; printf ' %q' "${cmd[@]}"; echo
    return 0
  fi
  "${cmd[@]}"
}

# cf_abs_cwd PATH: absolute, a relative PATH taken from the current directory (a command-line --out / --tree)
cf_abs_cwd() { case "$1" in /*) echo "$1";; "") echo "";; *) echo "$PWD/$1";; esac; }

# cf_mount DIR...: makes DIR visible in the container at the same path (cf_podman mounts $HOME, the project and
# TAPEOUT_DEPS; an --out, a run or a PDK elsewhere must be added)
cf_mount() { local d; for d in "$@"; do [ -n "$d" ] && CF_MOUNTS="${CF_MOUNTS:-} $d"; done; }

cf_need_file() { for f in "$@"; do [ -f "$f" ] || cf_die "missing $f"; done; }
cf_need_dir() { for f in "$@"; do [ -d "$f" ] || cf_die "missing directory $f"; done; }
