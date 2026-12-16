"""`sim-plan`: the check_specs calls that verify a tile, in the order to run them (newcomer critique L4).

Pass 1 runs the top's specs with the stand-ins the blocks declare (their intents' stand_in rules, sky130_ip 0.3.0:
e.g. ana_cdac8_beh) as substitute: minutes instead of hours, to find bench and spec mistakes first (tile.yaml's
sim.stand_ins are named variant sets the library's benches use, not substitutes). Pass 2 is the schematic at
transistor level, pass 3 post-layout (sim.postlayout.extracted, default the top; with sim.postlayout_options and
sim.postlayout.conditions), after lvs, netgen-lvs and extract_parasitics of each extracted cell (with its
sim.postlayout.extract settings: mode, res_nets, cthresh_ff, res_threshold_ohm). Pass 3 is by default the refresh of decision 5a: every top spec at tt / 27 C only, one
call per testbench. `--postlayout full` (for a re-published layout) plans the whole set instead: the
sim.corners.postlayout points, else each spec's own corners. Within a pass the longest calls come first, from the median
time of this project's finished runs of each testbench (runs/*/status.json); unknown ones last.

The kit only prints the calls: an agent runs them (MCP / `undine call check_specs ...`) and waits as Undine's skill
references/long-jobs.md says (start the longest first, fan out, poll with sleeps of minutes).
"""
from __future__ import annotations

import json
import statistics
from collections import defaultdict
from pathlib import Path

import yaml

from kit import params as P
from kit.tt import pins as tp
from kit.tt.feasibility import cell_dir


def _intent(d: Path | None) -> dict:
    if d is None:
        return {}
    f = d / f"{d.name}.intent.yaml"
    try:
        return yaml.safe_load(f.read_text()) or {} if f.is_file() else {}
    except yaml.YAMLError:
        return {}


def stand_ins(tile: P.Tile) -> dict[str, str]:
    """{lib/cell: lib/stand-in} of the tile's blocks (their stand_in rules) and macros' intents."""
    out = {}
    cells = dict(tile.blocks)
    cells.update({m.cell: f"{tile.lib}/{m.cell}" for m in tile.macros})
    for libcell in cells.values():
        for it in _intent(cell_dir(tile, libcell)).get("items") or []:
            rule = (it or {}).get("rule") or {}
            if rule.get("type") == "stand_in" and rule.get("cell"):
                out.setdefault(libcell, rule["cell"])
    return out


def run_times(project_dir: Path, lib: str) -> dict[tuple[str, bool], list[float]]:
    """{(testbench, post-layout?): [seconds of each finished run]} of the project's runs of library lib."""
    out: dict[tuple[str, bool], list[float]] = defaultdict(list)
    runs = project_dir / "runs"
    if not runs.is_dir():
        return out
    for st in runs.glob("*/status.json"):
        try:
            d = json.loads(st.read_text())
        except (ValueError, OSError):
            continue
        if d.get("kind") != "sim" or d.get("lib") != lib or d.get("state") != "done":
            continue
        if not d.get("started") or not d.get("finished"):
            continue
        ext = bool((d.get("inputs") or {}).get("extracted") or d.get("extracted"))
        out[(d.get("cell"), ext)].append(float(d["finished"]) - float(d["started"]))
    return out


def _fmt_t(s: float | None) -> str:
    if s is None:
        return "time unknown"
    return f"~{s / 60:.0f} min" if s < 5400 else f"~{s / 3600:.1f} h"


def specs_of(tile: P.Tile) -> list[tuple[str, dict]]:
    """(cell, spec item) of the tile's own cells with specs: the top, the macros, own-library blocks."""
    cells = [tile.cell] + [m.cell for m in tile.macros]
    cells += [lc.split("/")[1] for lc in tile.blocks.values() if lc.split("/")[0] == tile.lib]
    out, seen = [], set()
    for c in cells:
        if c in seen:
            continue
        seen.add(c)
        for it in _intent(tile.lib_dir / c).get("items") or []:
            if isinstance(it, dict) and it.get("kind") == "spec" and isinstance(it.get("spec"), dict) \
                    and it["spec"].get("testbench"):
                out.append((c, it))
    return out


REFRESH = [["tt", 27]]          # decision 5a: the post-layout refresh runs at tt / 27 C
POSTLAYOUT = ("refresh", "full")


def plan(tile: P.Tile, postlayout: str = "refresh") -> list[dict]:
    """Every call: {pass, args (check_specs arguments), testbench, runs, est_s}. postlayout: 'refresh' (tt / 27 C,
    decision 5a) or 'full' (tile.yaml's sim.corners.postlayout, else each spec's own corners)."""
    if postlayout not in POSTLAYOUT:
        raise ValueError(f"postlayout: one of {', '.join(POSTLAYOUT)}")
    times = run_times(tile.project_dir, tile.lib)
    med = {k: statistics.median(v) for k, v in times.items() if v}
    sim = tile.sim
    corners = sim.get("corners") or {}
    groups: dict[tuple, list[str]] = defaultdict(list)
    for cell, it in specs_of(tile):
        sp = it["spec"]
        cs = tuple(sp.get("corners") or [])            # a spec's own corners, else its own default (Undine's)
        ts = tuple(sp.get("temps") or [])
        groups[(cell, sp["testbench"], cs, ts)].append(str(it["id"]))
    calls = []
    sub = stand_ins(tile)
    for (cell, tbn, cs, ts), ids in groups.items():
        base = {"lib": tile.lib, "cell": cell, "ids": ids}
        if cs:
            base["corners"] = list(cs)
        if ts:
            base["temps"] = list(ts)
        n = max(1, len(cs)) * max(1, len(ts))
        if sub and cell == tile.cell:
            calls.append({"pass": 1, "args": {**base, "substitute": dict(sub)}, "testbench": tbn, "runs": n,
                          "est_s": None})
        calls.append({"pass": 2, "args": base, "testbench": tbn, "runs": n, "est_s": med.get((tbn, False))})
    pl = sim.get("postlayout") or {}
    points = corners.get("postlayout") if isinstance(corners, dict) else None
    if postlayout == "refresh":
        points = REFRESH
    if pl and not (isinstance(points, list) and points):     # post-layout at each spec's own corners
        ext = list(pl.get("extracted") or [f"{tile.lib}/{tile.cell}"])
        cond = {k: list(v) if isinstance(v, list) else [v] for k, v in (pl.get("conditions") or {}).items()}
        opts = sim.get("postlayout_options") or {}
        if opts.get("maxstep"):
            cond["options.maxstep"] = [str(opts["maxstep"])]
        for (cell, tbn, cs, ts), ids in groups.items():
            if cell != tile.cell:
                continue
            a = {"lib": tile.lib, "cell": cell, "ids": ids, "extracted": ext}
            if cs:
                a["corners"] = list(cs)
            if ts:
                a["temps"] = list(ts)
            if cond:
                a["conditions"] = cond
            if opts.get("time_limit_s"):
                a["time_limit_s"] = opts["time_limit_s"]
            calls.append({"pass": 3, "args": a, "testbench": tbn, "runs": max(1, len(cs)) * max(1, len(ts)),
                          "est_s": med.get((tbn, True))})
    elif isinstance(points, list) and points:
        ext = list(pl.get("extracted") or [f"{tile.lib}/{tile.cell}"])
        opts = sim.get("postlayout_options") or {}
        cond = {k: list(v) if isinstance(v, list) else [v] for k, v in (pl.get("conditions") or {}).items()}
        if opts.get("maxstep"):
            cond["options.maxstep"] = [str(opts["maxstep"])]
        per_tb: dict[str, list[str]] = defaultdict(list)
        for (c, tbn, _, _), ids in groups.items():
            if c == tile.cell:
                per_tb[tbn] += ids
        tops = [(tile.cell, tbn, ids) for tbn, ids in per_tb.items()]
        for corner, temp in points:
            for cell, tbn, ids in tops:
                a = {"lib": tile.lib, "cell": cell, "ids": ids, "corners": [corner], "temps": [temp], "extracted": ext}
                if cond:
                    a["conditions"] = cond
                if opts.get("time_limit_s"):
                    a["time_limit_s"] = opts["time_limit_s"]
                calls.append({"pass": 3, "args": a, "testbench": tbn, "runs": 1, "est_s": med.get((tbn, True))})
    calls.sort(key=lambda c: (c["pass"], c["est_s"] is None, -(c["est_s"] or 0.0), c["testbench"]))
    return calls


def extract_calls(tile: P.Tile) -> list[tuple[str, dict]]:
    """Pass 3's preparation, per extracted cell (sim.postlayout.extracted, default the top): ('lvs', {lib, cell}),
    ('netgen-lvs', {lib, cell}) (the server's HTTP routes: extract_parasitics names devices and inner nets after the
    schematic once an LVS of the same layout matched), then ('extract_parasitics', {lib, cell, mode, res_nets, ...})
    with the cell's sim.postlayout.extract settings (default: Undine's, mode c)."""
    pl = tile.sim.get("postlayout") or {}
    ext = list(pl.get("extracted") or [f"{tile.lib}/{tile.cell}"])
    settings = pl.get("extract") or {}
    out = []
    for e in ext:
        lib, cell = e.split("/")
        out += [("lvs", {"lib": lib, "cell": cell}), ("netgen-lvs", {"lib": lib, "cell": cell}),
                ("extract_parasitics", {"lib": lib, "cell": cell, **dict(settings.get(e) or {})})]
    return out


PASS = {1: "stand-ins (behavioural blocks: find bench and spec mistakes first)",
        2: "schematic, transistor level",
        3: "post-layout (LVS and extract first, as listed; then these)"}


def text(tile: P.Tile, postlayout: str = "refresh") -> str:
    calls = plan(tile, postlayout)
    out = [f"# sim-plan of {tile.lib}/{tile.cell}: {len(calls)} check_specs calls. Run each pass's calls in parallel, "
           "longest first; wait as references/long-jobs.md says.", "# times: median of this project's finished runs "
           "of the testbench (per run; a call runs its corners x temps in parallel as the server allows)"]
    cur = None
    for c in calls:
        if c["pass"] != cur:
            cur = c["pass"]
            out += ["", f"## pass {cur}: {PASS[cur]}"]
            if cur == 3:
                out.append("# corners: " + ("tt / 27 C only, the post-layout refresh (decision 5a); `--postlayout "
                                            "full` gives the whole set, for a re-published layout"
                                            if postlayout == "refresh" else
                                            "the full set (tile.yaml sim.corners.postlayout, else each spec's own "
                                            "corners): for a re-published layout"))
                out.append("# first, per extracted cell: both LVS runs (HTTP POST /api/p/<project>/lvs and "
                           "/netgen-lvs, kit.env.http; wait on each job), then extract_parasitics with "
                           "tile.yaml sim.postlayout.extract's settings")
                out += [f"{tool} {json.dumps(args)}" for tool, args in extract_calls(tile)]
        out.append(f"check_specs {json.dumps(c['args'])}   # {c['testbench']}: {_fmt_t(c['est_s'])} per run, "
                   f"{c['runs']} run{'s' if c['runs'] != 1 else ''}")
    if not calls:
        out.append("(no specs with a testbench in the tile's intents yet: add them with add_intent)")
    return "\n".join(out) + "\n"


def run(tile_path, postlayout: str = "refresh") -> str:
    return text(tp.load(tile_path), postlayout)
