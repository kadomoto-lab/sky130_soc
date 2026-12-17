"""`finish`: sign-off and export of a tile whose prepare changeset a person has applied.

    python -m kit.tt libs/<lib>/tile.yaml finish [--changeset ID] [--no-precheck]

Refuses unless the changeset of the last `prepare` (<project>/.undine/kit/tt-<lib>.json, or --changeset) is applied:
the kit never signs off a proposal (D8). Then, on the real design:

1. tt_connectivity with tile.yaml's connectivity.tied (supplies on the stripes, no shorts, schematic nets on one
   metal net each): any problem stops here; placed instances bound to no schematic instance (not_in_schematic) and
   its warnings are printed;
2. the TT target's layout checks (POST .../tapeout/<cell>/check): a fail stops; a warn / manual stops unless
   signoff.allow names it, with the reason (printed);
3. the sign-off suite (POST .../suite, reusing fresh jobs), polled until no check is queued or running; every check
   must have passed and be fresh;
4. Undine's TT export (#51: one top cell, top_module, info.yaml from export_params) into
   tapeout/tt-sky130-analog/<top>-<stamp>/;
5. `repo` (tapeout/<top>/, the repository TT builds) and, unless --no-precheck, `precheck`.

A scratch tile (kit/tt/place.py: tile.yaml `scratch: true`, or another library owns its top_module) is refused
before anything runs when the ownership is unclear, and otherwise ends up under tapeout/scratch/<lib>/: Undine's
export always writes tapeout/tt-sky130-analog/<top>-<stamp>/ (it cannot be told another folder), so finish moves the
bundle and its .zip to tapeout/scratch/<lib>/tt-sky130-analog/ right after; repo writes tapeout/scratch/<lib>/<top>/
and precheck checks that. tapeout/<top>/ is never touched.
"""
from __future__ import annotations

import json
import time

from kit import params as P
from kit.params import KitError
from kit.tt import pins as tp, place as tplace
from kit.tt.prepare import _env, library_registered, read_state

TARGET = "tt-sky130-analog"
BUSY = ("queued", "running")


def require_applied(tile: P.Tile, changeset: str | None) -> str:
    env = _env()
    cid = changeset or read_state(tile).get("changeset")
    if not cid:
        raise KitError(f"no prepare changeset recorded for {tile.lib} (.undine/kit/tt-{tile.lib}.json): run prepare, "
                       "have it applied, then finish (or name it: --changeset ID)")
    state = env.changeset_state(cid)
    if state != "applied":
        raise KitError(f"changeset {cid} is {state}, not applied: finish signs off the real design only. Review it "
                       "in Undine (Changesets) and apply it; the kit never does")
    if not library_registered(tile):            # applied, yet the library is not in project.json (reverted since?)
        raise KitError(f"changeset {cid} is applied but library {tile.lib} is not in project.json: was it reverted? "
                       "Run prepare (--create-library) again and have it applied")
    return cid


def gate_line(tile: P.Tile, cid: str, changeset: str | None) -> str:
    """The first line of finish. It names the changeset the gate checked (the last prepare's, or --changeset) and
    says that what is signed off is the design in the project now, so a later applied fix is included: the line is
    not a claim that this changeset was the last one applied."""
    which = f"changeset {cid} (--changeset)" if changeset else f"prepare changeset {cid}"
    return (f"{which} is applied; signing off {tile.lib}/{tile.cell} ({tile.top_module}) as it is in the project "
            "now, changes applied later included")


def connectivity(tile: P.Tile) -> dict:
    env = _env()
    tied = list((tile.connectivity or {}).get("tied") or [])
    body = {"tied": tied}
    for k in ("ground", "power"):
        if (tile.connectivity or {}).get(k):
            body[k] = list(tile.connectivity[k])
    rep = env.http("POST", f"l/{tile.lib}/tapeout/{tile.cell}/connectivity", body) or {}
    return rep


def _conn_problems(rep: dict) -> list[str]:
    if rep.get("ok") is True:
        return []
    out = []
    for k in ("problems", "errors", "shorts", "opens", "violations"):
        v = rep.get(k)
        if isinstance(v, list):
            out += [json.dumps(x)[:300] if not isinstance(x, str) else x for x in v]
    if not out and rep.get("ok") is False:
        out.append(json.dumps(rep)[:600])
    return out


def conn_warnings(rep: dict) -> list[str]:
    """What tt_connectivity reports without failing: placed instances bound to no schematic instance (their pins are
    not checked against any net), the schematic missing, and its own warnings."""
    out = []
    if rep.get("not_in_schematic"):
        out.append("placed instances that are not in the schematic (their nets are not checked): "
                   + ", ".join(map(str, rep["not_in_schematic"])))
    if rep.get("schematic") is False:
        out.append("no schematic connections: only the supplies and shorts were checked")
    out += [w if isinstance(w, str) else json.dumps(w)[:300] for w in (rep.get("warnings") or [])][:20]
    return out


def layout_checks(tile: P.Tile, params: dict) -> tuple[list[dict], list[str]]:
    env = _env()
    allow = dict((tile.signoff or {}).get("allow") or {})
    res = (env.http("POST", f"l/{tile.lib}/tapeout/{tile.cell}/check", {"target": TARGET, "params": params}) or {}
           ).get("checks") or []
    bad = []
    for c in res:
        if c.get("status") == "fail" or (c.get("status") != "pass" and c.get("id") not in allow):
            bad.append(f"{c.get('id')}={c.get('status')} {str(c.get('detail', ''))[:200]}")
    return res, bad


def suite(tile: P.Tile, poll_s: float = 30, timeout_s: float = 6 * 3600, log=print) -> list[dict]:
    """Starts the sign-off suite and polls it until no check is queued or running: every 2 s for the first minute
    (a small tile's jobs take about 2 s), then every poll_s."""
    env = _env()
    started = (env.http("POST", f"l/{tile.lib}/tapeout/{tile.cell}/suite", {"target": TARGET}) or {}).get("jobs") or []
    errs = [s for s in started if s.get("error")]
    for s in started:
        log(f"  suite {s.get('name')}: " + (f"ERROR {s['error']}" if s.get("error") else
                                           f"job {s.get('job')}" + (" (reused)" if s.get("reused") else "")))
    if errs:
        raise KitError("the sign-off suite could not start: " + "; ".join(f"{s['name']}: {s['error']}" for s in errs))
    t0 = time.time()
    while True:
        so = (env.http("GET", f"l/{tile.lib}/signoff/{tile.cell}?target={TARGET}") or {}).get("checks") or []
        busy = [c for c in so if c.get("state") in BUSY]
        if not busy:
            return so
        if time.time() - t0 > timeout_s:
            raise KitError(f"sign-off still running after {timeout_s / 3600:.1f} h: {[c['name'] for c in busy]}")
        # sign-off jobs of a small tile finish in about 2 s: poll every 2 s for the first minute, then every poll_s
        time.sleep(min(poll_s, 2.0) if time.time() - t0 < 60 else poll_s)


PLACEHOLDER = "(kit bench; set the limit)"         # kit/tt/tb.py kit_specs: the seeded text of each s_kit_* spec


def placeholder_specs(tile: P.Tile) -> list[str]:
    """The ids of the top intent's kit bench specs whose limits are still the seeded placeholders (their text still
    says "set the limit"): finish warns, it does not refuse (a person sets them, with add_intent)."""
    import yaml
    f = tile.lib_dir / tile.cell / f"{tile.cell}.intent.yaml"
    try:
        items = (yaml.safe_load(f.read_text()) or {}).get("items") or [] if f.is_file() else []
    except (OSError, yaml.YAMLError):
        return []
    return [str(it.get("id")) for it in items if isinstance(it, dict) and it.get("kind") == "spec"
            and PLACEHOLDER in str(it.get("text", ""))]


def run(tile_path, changeset: str | None = None, precheck: bool = True, poll_s: float = 30, echo: bool = True) -> str:
    """Prints each line as it goes (echo) and returns them all."""
    tile = tp.load(tile_path)
    ua = tp.ua_problems(tile)                   # K-12: TT's precheck would refuse the pins; say so before anything runs
    if ua:
        raise KitError("tile.yaml pins: " + "; ".join(ua))
    where = tplace.of(tile)                     # refuses an unclear owner before the server is asked anything
    cid = require_applied(tile, changeset)
    out = []
    log = lambda s: (out.append(s), print(s, flush=True) if echo else None)    # noqa: E731
    log(gate_line(tile, cid, changeset))
    if where.scratch:
        log(f"scratch tile ({where.why}): export, repo and precheck go to {where.rel(where.root)}/")
    ph = placeholder_specs(tile)
    if ph:
        log(f"  warning: the kit bench specs {', '.join(ph)} still have the seeded placeholder limits (their text says "
            f"'set the limit'): set real ones in the top intent before you rely on them")

    rep = connectivity(tile)
    probs = _conn_problems(rep)
    if probs:
        raise KitError("tt_connectivity: " + "; ".join(probs[:20]))
    log(f"tt_connectivity: ok (tied: {', '.join((tile.connectivity or {}).get('tied') or []) or 'none'})")
    for w in conn_warnings(rep):
        log(f"  warning: {w}")

    params = tp.export_params(tile)
    checks, bad = layout_checks(tile, params)
    allow = (tile.signoff or {}).get("allow") or {}
    for c in checks:
        note = f"  [accepted: {allow[c['id']]}]" if c.get("status") != "pass" and c.get("id") in allow else ""
        log(f"  check {c.get('status', ''):6} {c.get('id', ''):14} {str(c.get('detail', ''))[:120]}{note}")
    if bad:
        raise KitError("TT layout checks: " + "; ".join(bad) + " (a warn / manual is accepted only when tile.yaml "
                       "signoff.allow names it with the reason)")

    so = suite(tile, poll_s, log=log)
    for c in so:
        log(f"  signoff {c.get('name', ''):48} passed={c.get('passed')} fresh={c.get('fresh')} job={c.get('job')}")
    unclean = [c for c in so if not (c.get("passed") and c.get("fresh"))]
    if unclean or not so:
        raise KitError("sign-off not clean: " + ", ".join(f"{c.get('name')} (passed {c.get('passed')}, fresh "
                                                          f"{c.get('fresh')}, job {c.get('job')})" for c in unclean)
                       if so else "sign-off has no checks")

    env = _env()
    res = env.http("POST", f"l/{tile.lib}/tapeout/{tile.cell}/export", {"target": TARGET, "params": params}) or {}
    log(f"export: {res.get('dir')} ({len(res.get('files') or [])} files, zip {res.get('zip')})")
    if where.scratch:
        moved = tplace.move_bundle(where, str(res.get("dir") or ""))
        log(f"  moved to {where.rel(moved)} (+ .zip): a scratch export stays out of tapeout/{TARGET}/")

    from kit.tt import repo
    log(repo.run(tile_path).rstrip())
    if precheck:
        from kit.tt import precheck as pc
        rc = pc.run(tile_path)
        if rc:
            raise KitError(f"precheck failed (exit {rc}): see its log above")
        log("precheck: passed")
    return "\n".join(out) + "\n"
