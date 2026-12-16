#!/bin/bash
# kit/caravel/precheck.sh: ChipFoundry's precheck (cf-precheck) run locally on the caravel_user_project tree of the
# #53 export, inside ChipFoundry's image pinned by digest (CF_PRECHECK_IMAGE). Nothing is uploaded: `cf precheck`
# (chipfoundry-cli) is NOT used, because it uploads its results afterwards; cf-precheck itself has no network code.
# cf-precheck is installed from the local checkout CF_PRECHECK_SRC into the throw-away container; the golden Caravel
# is the image's /opt/caravel; the PDK is the one the template pins for the precheck (CF_PDK_PRECHECK), or with --lvs
# the one its LVS uses (CF_PDK_LVS: cf-precheck's lvs check is then run alone, on a hard-linked copy of the tree so
# the two runs' precheck_results do not mix; the copy's .cf/ is a real copy, because cf-precheck rewrites
# .cf/project.json in place and would otherwise overwrite the full run's record in the tree).
#
#   kit/caravel/precheck.sh [--lib LIB] [--tree DIR] [--lvs] [--dry-run] [-- cf-precheck args, e.g. --magic-drc]
#
# --tree  default: the newest tapeout/chipfoundry-caravel/user_project_wrapper-*/caravel_user_project
# Results: <tree>/precheck_results/<timestamp>/ (logs/precheck.log, outputs/reports/). About an hour with --magic-drc.
set -euo pipefail
source "$(dirname "$0")/lib.sh"
cf_args "$@"; set -- "${CF_ARGS[@]+"${CF_ARGS[@]}"}"
TREE=""; LVS=0; EXTRA=()
while [ $# -gt 0 ]; do case "$1" in
  --tree) TREE=$2; shift 2;; --lvs) LVS=1; shift;; --) shift; EXTRA+=("$@"); break;;
  *) EXTRA+=("$1"); shift;; esac; done
if [ -z "$TREE" ]; then
  TREE=$(ls -d "$PRJ"/tapeout/chipfoundry-caravel/user_project_wrapper-*/caravel_user_project 2>/dev/null | sort | tail -1 || true)
  [ -n "$TREE" ] || cf_die "no exported tree under tapeout/chipfoundry-caravel: export with template (#53) or pass --tree"
  echo "precheck: tree $TREE" >&2
fi
TREE=$(realpath "$TREE")
cf_need_file "$TREE/gds/user_project_wrapper.gds"
cf_need_dir "$CF_PRECHECK_SRC"
PDK=$CF_PDK_PRECHECK
if [ "$LVS" = 1 ]; then
  PDK=$CF_PDK_LVS
  L=$TREE.lvs
  if [ "$DRY" = 1 ]; then echo "DRY-RUN: cp -al $TREE $L; cp -a $TREE/.cf $L/.cf (unlinked)"
  else
    rm -rf "$L"; cp -al "$TREE" "$L"
    rm -rf "$L/.cf"; [ ! -d "$TREE/.cf" ] || cp -a "$TREE/.cf" "$L/.cf"
  fi
  TREE=$L
  EXTRA=(lvs "${EXTRA[@]+"${EXTRA[@]}"}")
fi
cf_need_dir "$PDK"
cf_mount "$TREE" "$PDK" "$CF_PRECHECK_SRC"     # (when outside $HOME, the project and TAPEOUT_DEPS)
args=""
[ ${#EXTRA[@]} -eq 0 ] || args=$(printf ' %q' "${EXTRA[@]}")
cf_podman "$CF_PRECHECK_IMAGE" -e HOME=/root -- "
  pip3 install -q --no-deps '$CF_PRECHECK_SRC' 2>&1 | tail -2 || pip3 install -q '$CF_PRECHECK_SRC'
  cf-precheck -i '$TREE' -p '$PDK' -c /opt/caravel$args"
