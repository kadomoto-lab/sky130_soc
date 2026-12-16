#!/bin/bash
# kit/tt/precheck.sh: Tiny Tapeout's precheck on a TT project repository, locally, the way the template's GitHub
# actions run it ('gds' job = tt-gds-action/custom_gds, 'precheck' job = tt-gds-action/precheck, the 'docs' workflow's
# info.yaml / docs check), without GitHub. `python -m kit.tt <tile.yaml> precheck` runs it on tapeout/<top_module>/.
#
#     kit/tt/precheck.sh tapeout/tt_um_<handle>_<name>          # -> <repo>/precheck/ (results.md, results.xml, logs)
#
# Pinned (kit/tt/pins.env, decision 8; the environment overrides each): TT_PRECHECK_IMAGE (KLayout, Magic, Python
# 3.12: the undine-eda image by digest), TT_PDK_COMMIT (sky130A as the precheck action pins it), TT_TOOLS_COMMIT
# (tt-support-tools). TAPEOUT_DEPS (default ~/tapeout-deps) holds, set up by kit/tools/setup_tapeout_deps.sh:
#   tt-support-tools/   at TT_TOOLS_COMMIT        pdks-tt/   ciel sky130 at TT_PDK_COMMIT
#   pylib312/           the precheck's Python packages for the image's Python 3.12
#   tt-precheck-venv/   tt-support-tools' requirements (host Python) for tt_tool.py --check-docs
# The image's KLayout / Magic are not the nix ones TT's CI uses: versions.txt says so; the GitHub run is the judge.
#
# One precheck at a time per TAPEOUT_DEPS: tt-support-tools' precheck writes its reports into its own folder
# ($TOOLS/precheck/reports), which every run shares, so a run holds the lock $DEPS/precheck-ws/.lock (flock) from
# its workspace to its last copy. A second run waits for it (PRECHECK_LOCK_WAIT seconds, default 6 h; then exit 4).
# Each run has its own workspace too, $DEPS/precheck-ws/<top>.<pid>, removed at the end (kept with PRECHECK_KEEP=1).
set -euo pipefail
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
set -a; . "$HERE/pins.env"; set +a          # defaults; the caller's environment wins below
REPO=$(realpath "${1:?usage: precheck.sh <TT project repository>}")
DEPS=${TAPEOUT_DEPS:-$HOME/tapeout-deps}
IMAGE=${PRECHECK_IMAGE:-$TT_PRECHECK_IMAGE}
PDK_VERSION=${TT_PDK:-$TT_PDK_COMMIT}
TOOLS_WANT=${TT_TOOLS:-$TT_TOOLS_COMMIT}
TOP=$(sed -n 's/^ *top_module: *"\([^"]*\)".*/\1/p' "$REPO/info.yaml")
[ -n "$TOP" ] || { echo "no top_module in $REPO/info.yaml"; exit 2; }
TOOLS=$DEPS/tt-support-tools
fix="run kit/tools/setup_tapeout_deps.sh (TAPEOUT_DEPS=$DEPS)"
mkdir -p "$DEPS/precheck-ws"
LOCK=$DEPS/precheck-ws/.lock
exec 9>>"$LOCK"
if ! flock -n 9; then
  echo "another precheck holds $LOCK (pid $(cat "$LOCK.pid" 2>/dev/null || echo ?)): waiting up to ${PRECHECK_LOCK_WAIT:-21600} s"
  flock -w "${PRECHECK_LOCK_WAIT:-21600}" 9 || { echo "precheck lock $LOCK still held: try again later"; exit 4; }
fi
echo $$ > "$LOCK.pid"
WS=$DEPS/precheck-ws/$TOP.$$
[ "${PRECHECK_KEEP:-0}" = 1 ] || trap 'rm -rf "$WS"' EXIT
test -d "$DEPS/pdks-tt/ciel/sky130/versions/$PDK_VERSION" || { echo "sky130A $PDK_VERSION missing in $DEPS/pdks-tt: $fix"; exit 2; }
test -d "$TOOLS/precheck" || { echo "no tt-support-tools in $TOOLS: $fix"; exit 2; }
TOOLS_HEAD=$(git -C "$TOOLS" rev-parse HEAD)
[ "$TOOLS_HEAD" = "$TOOLS_WANT" ] || { echo "tt-support-tools is at $TOOLS_HEAD, the kit pins $TOOLS_WANT: $fix"; exit 2; }
podman image exists "$IMAGE" || { echo "image $IMAGE is not here: podman pull $IMAGE"; exit 2; }
rm -rf "$WS"; mkdir -p "$WS/tt_submission" "$WS/docs"
# gds job
cp "$REPO/info.yaml" "$WS/"; cp "$REPO/LICENSE" "$WS/" 2>/dev/null || true; cp -r "$REPO/docs/." "$WS/docs/"
cp "$REPO/gds/$TOP.gds" "$WS/tt_submission/$TOP.gds"
cp "$REPO/lef/$TOP.lef" "$WS/tt_submission/$TOP.lef"
cp "$REPO/src/project.v" "$WS/tt_submission/$TOP.v"
echo '{"PDK": "sky130A"}' > "$WS/tt_submission/pdk.json"
echo "{\"app\": \"custom_gds action (local, kit/tt/precheck.sh)\", \"repo\": \"$TOP\", \"commit\": \"local\"}" > "$WS/tt_submission/commit_id.json"
find "$TOOLS/precheck/reports" -mindepth 1 ! -name .gitignore -delete 2>/dev/null || true; mkdir -p "$TOOLS/precheck/reports"
set +e
podman run --rm --security-opt label=disable --userns=keep-id --user "$(id -u):$(id -g)" -v "$HOME:$HOME" -e HOME="$HOME" \
  -e PDK_ROOT="$DEPS/pdks-tt" -e PDK=sky130A -e PYTHONPATH="$DEPS/pylib312" -e PATH="$DEPS/pylib312/bin:/opt/undine/.pixi/envs/default/bin:/usr/bin:/bin" \
  -w "$TOOLS/precheck" "$IMAGE" bash -c "
    set -e
    strm2oas $WS/tt_submission/$TOP.gds $WS/tt_submission/$TOP.oas >/dev/null
    klayout -v; echo | magic -dnull -noconsole --version | tail -1
    python3 precheck.py --gds $WS/tt_submission/$TOP.gds --tech sky130A" 2>&1 | tee "$WS/precheck.log"
rc=${PIPESTATUS[0]}; set -e
mkdir -p "$REPO/precheck"; rm -rf "$REPO/precheck/"*
cp "$TOOLS/precheck/reports/results.md" "$TOOLS/precheck/reports/results.xml" "$REPO/precheck/" 2>/dev/null || true
cp "$WS/precheck.log" "$REPO/precheck/precheck.log"
{ echo "tt-support-tools $TOOLS_HEAD"; echo "sky130A $PDK_VERSION"; echo "image $IMAGE"
  grep -E "^KLayout|^8\." "$WS/precheck.log" | head -2 || true; } > "$REPO/precheck/versions.txt"
NIXV=$(tr -d '\n ' < "$TOOLS/precheck/tool-versions.json" 2>/dev/null || true)
cat >> "$REPO/precheck/versions.txt" <<__EOF
NOTE: the KLayout and Magic above are the image's, not the ones TT's CI runs. The 'precheck' job
(tt-gds-action/precheck) enters tt-support-tools' precheck/default.nix (precheck/tool-versions.json: $NIXV).
The decks and scripts are TT's own at the commit above; the GitHub 'gds' / 'precheck' runs are the authoritative result.
__EOF
# the 'docs' workflow's check (tt_tool.py --check-docs on info.yaml and docs/info.md), with the tools' own venv
if [ -x "$DEPS/tt-precheck-venv/bin/python" ]; then
  (cd "$REPO" && "$DEPS/tt-precheck-venv/bin/python" "$TOOLS/tt_tool.py" --check-docs --pdk sky130A) 2>&1 | tee "$REPO/precheck/check-docs.log"
  drc=${PIPESTATUS[0]}
  [ "$drc" = 0 ] || { echo "docs check failed"; [ "$rc" = 0 ] && rc=3; }
else
  echo "docs check skipped: no $DEPS/tt-precheck-venv ($fix)"
fi
echo "precheck exit $rc"; exit $rc
