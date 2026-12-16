#!/bin/bash
# setup_tapeout_deps.sh: the checkouts and PDKs the tape-out steps need, under TAPEOUT_DEPS (default ~/tapeout-deps),
# at the kit's pinned versions (kit/tt/pins.env). Nothing is installed system-wide. Idempotent: what is there at the
# pinned version is kept; a checkout at another version is left alone and reported unless --update is given.
#
#     kit/tools/setup_tapeout_deps.sh [--update] [--tt] [--caravel]       # default: --tt
#
# TT (python -m kit.tt <tile.yaml> repo / precheck):
#   ttsky-analog-template/  TT_TEMPLATE_COMMIT   (repo.py copies .github/, test/, LICENSE, .gitignore from it)
#   tt-support-tools/       TT_TOOLS_COMMIT      (precheck.py, tt_tool.py --check-docs)
#   pdks-tt/                ciel sky130 TT_PDK_COMMIT: a second sky130A, newer than Undine's: TT's precheck DRC deck
#                           has rules Undine's PDK lacks (MR_licon.SP.6), kit/README "passes Undine, fails TT"
#   pylib312/               precheck/requirements.txt for the precheck image's Python 3.12 (pip --target)
#   tt-precheck-venv/       tt-support-tools' requirements.txt in a host venv (the docs check)
# Caravel (kit/caravel): delegated to kit/caravel/setup_deps.sh when that exists (track T3).
set -euo pipefail
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
KIT=$(dirname "$HERE")
set -a; . "$KIT/tt/pins.env"; set +a
DEPS=${TAPEOUT_DEPS:-$HOME/tapeout-deps}
UPDATE=0; DO_TT=0; DO_CF=0
for a in "$@"; do
  case $a in --update) UPDATE=1;; --tt) DO_TT=1;; --caravel) DO_CF=1;; *) echo "unknown option $a"; exit 2;; esac
done
[ $DO_TT = 0 ] && [ $DO_CF = 0 ] && DO_TT=1
mkdir -p "$DEPS"
problems=0

checkout() {   # checkout <dir> <url> <commit>
  local d=$DEPS/$1 url=$2 want=$3
  if [ ! -d "$d/.git" ]; then
    git clone -q "$url" "$d" && git -C "$d" checkout -q "$want" && echo "cloned $1 at $want"
    return
  fi
  local have; have=$(git -C "$d" rev-parse HEAD)
  if [ "$have" = "$want" ]; then echo "ok      $1 at $want"; return; fi
  if [ $UPDATE = 1 ]; then
    git -C "$d" fetch -q origin && git -C "$d" checkout -q "$want" && echo "updated $1: $have -> $want"
  else
    echo "MISMATCH $1 is at $have, the kit pins $want (rerun with --update to check out the pinned commit)"
    problems=$((problems + 1))
  fi
}

if [ $DO_TT = 1 ]; then
  checkout ttsky-analog-template "$TT_TEMPLATE_URL" "$TT_TEMPLATE_COMMIT"
  checkout tt-support-tools "$TT_TOOLS_URL" "$TT_TOOLS_COMMIT"
  if [ -d "$DEPS/pdks-tt/ciel/sky130/versions/$TT_PDK_COMMIT" ]; then
    echo "ok      pdks-tt sky130 $TT_PDK_COMMIT"
  else
    command -v ciel >/dev/null || { echo "ciel is not on PATH (pip install ciel, or Undine's pixi env has it)"; exit 2; }
    ciel --pdk-root "$DEPS/pdks-tt" enable --pdk sky130 "$TT_PDK_COMMIT" > "$DEPS/ciel-tt-${TT_PDK_COMMIT:0:4}.log" 2>&1 \
      && echo "enabled pdks-tt sky130 $TT_PDK_COMMIT"
  fi
  REQ=$DEPS/tt-support-tools/precheck/requirements.txt
  if [ -d "$DEPS/pylib312" ] && [ -f "$DEPS/pylib312/.kit-req.sha" ] && [ "$(sha256sum < "$REQ")" = "$(cat "$DEPS/pylib312/.kit-req.sha")" ]; then
    echo "ok      pylib312 (precheck requirements)"
  elif [ -d "$DEPS/pylib312" ] && [ $UPDATE = 0 ]; then
    echo "ok?     pylib312 exists (made before the kit: not verified; --update reinstalls it)"
  else
    podman run --rm --security-opt label=disable --userns=keep-id --user "$(id -u):$(id -g)" -v "$HOME:$HOME" -e HOME="$HOME" \
      "$TT_PRECHECK_IMAGE" python3 -m pip install -q --target "$DEPS/pylib312" -r "$REQ" > "$DEPS/pylib312.log" 2>&1
    sha256sum < "$REQ" > "$DEPS/pylib312/.kit-req.sha"; echo "installed pylib312"
  fi
  if [ -x "$DEPS/tt-precheck-venv/bin/python" ]; then
    echo "ok      tt-precheck-venv"
  else
    python3 -m venv "$DEPS/tt-precheck-venv" && "$DEPS/tt-precheck-venv/bin/pip" install -q -r "$DEPS/tt-support-tools/requirements.txt" \
      > "$DEPS/tt-venv.log" 2>&1 && echo "made tt-precheck-venv"
  fi
  podman image exists "$TT_PRECHECK_IMAGE" && echo "ok      image $TT_PRECHECK_IMAGE" \
    || { echo "pulling $TT_PRECHECK_IMAGE"; podman pull -q "$TT_PRECHECK_IMAGE"; }
fi
if [ $DO_CF = 1 ]; then
  if [ -x "$KIT/caravel/setup_deps.sh" ]; then "$KIT/caravel/setup_deps.sh" "$@"; else
    echo "the Caravel part is kit/caravel/setup_deps.sh (track T3): not there yet"; problems=$((problems + 1)); fi
fi
[ $problems = 0 ] || { echo "$problems problem(s): see above"; exit 1; }
echo "tapeout deps ready in $DEPS"
