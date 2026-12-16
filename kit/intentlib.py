"""kit.intentlib: build and write design intents (<cell>/<cell>.intent.yaml, Undine's design/intent.py format).

Factored from scripts/gen_tt_pll_intent.py (spec / item / write) and scripts/gen_tt_sar8_cells.py (write_intent,
the corner sets of the tile specs):

    from kit import intentlib as il
    items = [il.item("g1", "goal", "Lock within 10 us over the reference range"),
             il.spec("s1", "Lock time at most 10 us", "tlock", "tb_pll_lock", mx=10e-6, **il.corners(il.ALL3, il.T3))]
    model = il.model(notes="...", ports={"clk": il.port("clock", "N")}, supplies=il.TT_SUPPLIES, items=items)
    il.write_intent(lib_dir, "tt_bgr", model)                         # design-owned: seeded once
    il.write_intent(lib_dir, "tb_tt_bgr_ena", model, owner="kit", generator="kit.tt gen from tile.yaml")

A design-owned intent (the top's: its specs are the design's) is only seeded; later the design edits it with
add_intent / update_intent or the UI, and the kit compares it (diff_ports). A kit-owned one (a generic bench's) is
regenerated under kit.owners' hash guard; Undine adding item uids to it does not count as an edit.
"""
from __future__ import annotations

from copy import deepcopy
from pathlib import Path

import yaml

from kit import owners
from kit.env import KitError

# ------------------------------------------------------------------------------------------------ corner sets

ALL3 = ["tt", "ss", "ff"]                       # the MOS corners the tile specs run over
ALL5 = ["tt", "ss", "ff", "sf", "fs"]           # with the skewed ones (PLL: VCO / CP mismatch)
T3 = [-40, 27, 125]                             # temperatures (C)
TT27 = [["tt", 27]]
# the post-layout corner pairs of the examples (decision 5: tt 27 first, all five for a re-published layout)
POSTLAYOUT5 = [["tt", 27], ["ss", -40], ["ss", 125], ["ff", -40], ["ff", 125]]
TT_SUPPLIES = {"VDPWR": "supply", "VGND": "ground"}      # a TT analog tile (1.8 V template)
MACRO_SUPPLIES = {"VPWR": "supply", "VGND": "ground"}    # a LibreLane-hardened macro

KINDS = ("goal", "preference", "constraint", "spec", "context")
PORT_KINDS = ("signal_in", "signal_out", "inout", "bias_in", "clock", "supply", "ground")
SIDES = ("N", "S", "E", "W", "auto")


def corners(models=None, temps=None) -> dict:
    """The corners / temps fields of a spec: corners(ALL3, T3) -> {"corners": [...], "temps": [...]}."""
    out = {}
    if models:
        out["corners"] = list(models)
    if temps:
        out["temps"] = list(temps)
    return out


def corner_runs(models=None, temps=None) -> list[list]:
    """Every (model, temperature) pair a spec with these corners / temps runs: 3 x 3 = 9 for ALL3 x T3."""
    return [[m, t] for m in (models or ["tt"]) for t in (temps or [27])]


# ------------------------------------------------------------------------------------------------ items


def _source(by: str | None, source: dict | None) -> dict:
    if source is not None:
        return {"source": dict(source)}
    return {"source": {"by": by}} if by else {}


def spec(id_: str, text: str, measure: str, testbench: str, *, mn=None, mx=None, corners=None, temps=None,
         conditions=None, substitute=None, missing: str | None = "fail", by: str | None = None,
         source: dict | None = None, limits_first: bool = False, **extra) -> dict:
    """A spec item: {"id", "kind": "spec", "text", "spec": {measure, testbench, min, max, corners, temps, conditions,
    substitute, <extra: meas, analysis, output, extracted, ...>, missing}, "source"}; the key order is
    gen_tt_pll_intent's, or with limits_first=True gen_tt_sar8_cells' (measure, min, max, testbench, ...; with
    missing=None its whole form). The order matters: dump() keeps it, so it decides the file's bytes. mn / mx are the
    limits (min= / max= work too); missing "fail" (a .meas without a value
    fails, the examples' choice) or None to leave Undine's default ("unknown")."""
    if "min" in extra:
        mn = extra.pop("min")
    if "max" in extra:
        mx = extra.pop("max")
    if mn is None and mx is None:
        raise KitError(f"spec {id_}: needs a limit (mn= and / or mx=)")
    s = {"measure": measure} if limits_first else {"measure": measure, "testbench": testbench}
    if mn is not None:
        s["min"] = mn
    if mx is not None:
        s["max"] = mx
    if limits_first:
        s["testbench"] = testbench
    if corners:
        s["corners"] = corners if isinstance(corners, dict) else list(corners)
    if temps:
        s["temps"] = list(temps)
    if conditions:
        s["conditions"] = dict(conditions)
    if substitute:
        s["substitute"] = dict(substitute)
    s.update(extra)
    if missing is not None:
        if missing not in ("fail", "unknown"):
            raise KitError(f"spec {id_}: missing is fail or unknown, not {missing!r}")
        s["missing"] = missing
    return {"id": id_, "kind": "spec", "text": text, "spec": s, **_source(by, source)}


def item(id_: str, kind: str, text: str, *, by: str | None = None, source: dict | None = None, **kw) -> dict:
    """Any other item (goal, preference, constraint with strength / rule / serves, context with rule ...)."""
    if kind not in KINDS:
        raise KitError(f"item {id_}: kind is one of {', '.join(KINDS)}, not {kind!r}")
    return {"id": id_, "kind": kind, "text": text, **kw, **_source(by, source)}


def port(kind: str, side: str | None = None, **kw) -> dict:
    """A port entry: port("clock", "N") -> {"kind": "clock", "side": "N"}."""
    if kind not in PORT_KINDS:
        raise KitError(f"port kind is one of {', '.join(PORT_KINDS)}, not {kind!r}")
    if side is not None and side not in SIDES:
        raise KitError(f"port side is one of {', '.join(SIDES)}, not {side!r}")
    return {"kind": kind, **({"side": side} if side else {}), **kw}


def model(*, notes: str | None = None, ports: dict | None = None, supplies: dict | None = None,
          items: list | None = None, views: dict | None = None) -> dict:
    """A whole intent: {version: 1, notes, ports, supplies, items, views}, empty parts left out. Item ids must be
    unique (Undine's rule, over the cell and its views)."""
    out: dict = {"version": 1}
    if notes:
        out["notes"] = notes
    if ports:
        out["ports"] = ports
    if supplies:
        out["supplies"] = supplies
    if items:
        out["items"] = list(items)
    if views:
        out["views"] = views
    ids = [it["id"] for it in out.get("items", [])] + [it["id"] for v in (views or {}).values()
                                                       for it in (v or {}).get("items", [])]
    dup = sorted({i for i in ids if ids.count(i) > 1})
    if dup:
        raise KitError(f"intent: item ids used twice: {dup}")
    return out


# ------------------------------------------------------------------------------------------------ files


def dump(m: dict) -> str:
    """The YAML text of an intent, as the example generators write it (key order kept, width 118, unicode)."""
    m = m if "version" in m else {"version": 1, **m}
    return yaml.safe_dump(m, sort_keys=False, width=118, allow_unicode=True)


def path_of(lib_dir: Path, cell: str) -> Path:
    """libs/<lib>/<cell>/<cell>.intent.yaml (project format 4 cell folders)."""
    return Path(lib_dir) / cell / f"{cell}.intent.yaml"


def _strip(m):
    """An intent without what Undine adds by itself (item uids, the header comment): for comparing."""
    if isinstance(m, dict):
        return {k: _strip(v) for k, v in m.items() if k != "uid"}
    if isinstance(m, list):
        return [_strip(v) for v in m]
    return m


def same_intent(a: str, b: str) -> bool:
    """Whether two intent YAML texts say the same (parsed, ignoring item uids and comments)."""
    try:
        return _strip(yaml.safe_load(a)) == _strip(yaml.safe_load(b))     # comments (a header) parse away
    except yaml.YAMLError:
        return False


def write_intent(lib_dir: Path, cell: str, m: dict, *, owner: str = "design", generator: str | None = None,
                 adopt: bool = False) -> tuple[Path, bool]:
    """Writes <cell>.intent.yaml; returns (path, written). owner "design" (default): seeded once, never overwritten
    (seed_once). owner "kit": regenerated under the hash guard (generator required)."""
    p = path_of(lib_dir, cell)
    text = dump(m)
    if owner == "design":
        return p, owners.seed_once(p, text)
    if owner != "kit":
        raise KitError(f"owner is design or kit, not {owner!r}")
    if not generator:
        raise KitError("a kit-owned intent needs its generator's name")
    # the hash goes into the sidecar, not a header comment: Undine rewrites an intent it edits (uids, add_intent)
    # without comments, and the record must survive that
    return p, owners.write_generated(p, text, generator, header=False, adopt=adopt, equivalent=same_intent)


def load(lib_dir: Path, cell: str) -> dict:
    """A cell's intent as data ({} when it has none)."""
    p = path_of(lib_dir, cell)
    if not p.is_file():
        return {}
    return yaml.safe_load(p.read_text()) or {}


def diff_ports(have: dict, want: dict) -> list[str]:
    """What differs between two intents' ports and supplies (a design-owned top intent against what tile.yaml
    implies): human-readable lines, [] when they agree. Specs are the design's and are not compared."""
    out = []
    hp, wp = have.get("ports") or {}, want.get("ports") or {}
    for n in wp:
        if n not in hp:
            out.append(f"port {n}: missing (want {wp[n]})")
        elif (hp[n] or {}).get("kind") != (wp[n] or {}).get("kind"):
            out.append(f"port {n}: kind {(hp[n] or {}).get('kind')}, want {(wp[n] or {}).get('kind')}")
    for n in hp:
        if n not in wp:
            out.append(f"port {n}: not in tile.yaml")
    hs, ws = have.get("supplies") or {}, want.get("supplies") or {}
    if ws and hs != ws:
        out.append(f"supplies {hs}, want {ws}")
    return out


def items_by_id(m: dict) -> dict[str, dict]:
    """{id: item} over the cell items and every view's."""
    out = {it["id"]: it for it in m.get("items") or []}
    for v in (m.get("views") or {}).values():
        out.update({it["id"]: it for it in (v or {}).get("items") or []})
    return out


def with_source(items: list[dict], by: str) -> list[dict]:
    """A copy of items, each with source {"by": by} unless it has one."""
    return [{**deepcopy(it), "source": it.get("source") or {"by": by}} for it in items]
