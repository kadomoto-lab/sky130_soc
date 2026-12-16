"""tile.yaml: load and validate a TT analog tile's parameter file (kit/README, "tile.yaml reference").

tile.yaml holds names, pins, info, macros, blocks, ties, sign-off allows, simulation and precheck settings. It holds
no geometry (decision D9): placement, stripes, pads, diodes, power and routes are literal tool calls in the library's
assemble.py. The only sizes it takes are a macro's die and its pin sides, which are LibreLane inputs.

Conventions (plan section 3):
- bus ranges `name[a:b]` expand from a to b in that order (`div[0:2]` = div[0], div[1], div[2]);
- pin ranges `"0..7"` with `{i}` (or `{i-2}`, `{i+1}`) in the values;
- unknown keys are refused, and so is any geometry key anywhere (at, x, y, rot, routes, ...).

    from kit.params import load
    tile = load("libs/soc_tt_sar/tile.yaml")        # -> Tile, or KitError naming every problem
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

import yaml

try:                                    # the shared error type (kit/env.py, T1); this module stays importable without it
    from kit.env import KitError
except Exception:                       # pragma: no cover - only before kit/env.py exists
    class KitError(Exception):
        pass

KIND = "tt-analog-tile"
GROUPS = ("ui", "uo", "uio", "ua")      # the TT pin groups; their sizes come from Undine (kit/tt/pins.py)
TT_NAME = {"ui": "ui_in", "uo": "uo_out", "ua": "ua"}      # uio: uio_in / uio_out / uio_oe by direction

TOP_KEYS = {"kind", "project", "lib", "cell", "top_module", "tiles", "info", "pins", "macros", "blocks", "hooks",
            "connectivity", "signoff", "sim", "precheck", "scratch"}
REQUIRED = ("kind", "lib", "cell", "top_module", "tiles", "info", "pins")
INFO_KEYS = {"title", "author", "language", "clock_hz", "description", "datasheet", "discord"}
PIN_KEYS = {"net", "desc", "dir", "tie"}
PINS_KEYS = set(GROUPS) | {"unused_inputs", "unused_outputs"}
MACRO_KEYS = {"cell", "rtl", "sdc", "from", "params", "source", "flow", "die", "clock", "period_ns", "sides", "tt_pins",
              "pin_style"}
SIDE_KEYS = {"pins", "min_distance"}
HOOK_KEYS = {"assemble", "cells", "blocks", "benches"}
CONN_KEYS = {"tied", "ground", "power"}
SIGNOFF_KEYS = {"target", "allow"}
SIM_KEYS = {"pin_model", "loads", "reset_release_ns", "corners", "postlayout_options", "postlayout", "vectors",
            "stand_ins", "sources", "inputs", "supply"}
POSTLAYOUT_KEYS = {"extracted", "extract", "conditions"}
EXTRACT_KEYS = {"mode", "res_nets", "cthresh_ff", "res_threshold_ohm"}     # Undine's extract_parasitics arguments
PRECHECK_KEYS = {"tt_pdk", "template", "image", "tools"}
PIN_MODEL_KEYS = {"r_src", "c_pad", "r_mux", "c_tile"}
# keys that would put layout into tile.yaml (D9): refused anywhere. die / sides are allowed in a macro entry only.
GEOMETRY_KEYS = {"at", "x", "y", "xy", "rot", "rotation", "mirror", "origin", "position", "place", "placement", "stripes",
                 "routes", "route", "pads", "diodes", "diode", "bbox", "box", "coords", "coordinates", "offset",
                 "at_x", "at_y", "width", "height", "layer", "run_y", "hop"}

_RANGE = re.compile(r"^\s*(\d+)\s*\.\.\s*(\d+)\s*$")
_BUS = re.compile(r"^([A-Za-z_][A-Za-z0-9_]*)\[(\d+):(\d+)\]$")
_BIT = re.compile(r"^([A-Za-z_][A-Za-z0-9_]*)\[(\d+)\]$")
_NET = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*(\[\d+\])?$")
_IEXPR = re.compile(r"\{i\s*(?:([+-])\s*(\d+))?\}")
_TOP = re.compile(r"^tt_um_[A-Za-z0-9_]+$")
_NAME = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


@dataclass
class Pin:
    group: str              # ui uo uio ua
    index: int
    net: str | None = None  # the tile's net on this pin (None: tied or unused)
    desc: str = ""
    dir: str | None = None  # uio: in | out | inout
    tie: int | None = None  # outputs: 0 or 1 (tied); None: driven by the design

    @property
    def used(self) -> bool:
        return self.net is not None

    def tt(self, part: str | None = None) -> str:
        """The TT template pin name: ui_in[3], uo_out[0], ua[2]; uio: uio_out[1] (part out), uio_oe[1] (oe), uio_in[1] (in)."""
        if self.group == "uio":
            return f"uio_{part or ('in' if self.dir == 'in' else 'out')}[{self.index}]"
        return f"{TT_NAME[self.group]}[{self.index}]"


@dataclass
class Macro:
    cell: str
    kind: str                       # rtl | schematic | package
    die: tuple[float, float]
    flow: str
    rtl: str | None = None
    sdc: str | None = None
    source: str | None = None       # package cell lib/cell (kind package)
    params: dict = field(default_factory=dict)
    clock: dict = field(default_factory=dict)       # {port, period_ns} or {port: none}
    sides: dict = field(default_factory=dict)       # {N|S|E|W: {pins: [...], min_distance}}
    tt_pins: list[str] = field(default_factory=list)     # TT pins on the macro's N edge (template names)
    pin_style: str = "regex"        # regex (RTL ports, uo_out\[7\]) | plain (schematic bits, uo_out7)


@dataclass
class Tile:
    path: Path
    raw: dict
    lib: str
    cell: str
    top_module: str
    tiles: str
    info: dict
    pins: dict[str, dict[int, Pin]]
    unused_inputs: str
    macros: list[Macro]
    blocks: dict[str, str]          # instance -> lib/cell
    hooks: dict[str, str]
    connectivity: dict
    signoff: dict
    sim: dict
    precheck: dict
    project: str | None = None

    @property
    def lib_dir(self) -> Path:
        return self.path.parent

    @property
    def project_dir(self) -> Path:
        """The project checkout: tile.yaml sits at <project>/libs/<lib>/tile.yaml."""
        return self.path.parent.parent.parent

    def used(self, group: str) -> list[Pin]:
        return [p for p in self.pins[group].values() if p.used]

    def all_pins(self) -> list[Pin]:
        return [p for g in GROUPS for p in self.pins[g].values()]

    @property
    def analog_pins(self) -> int:
        """info.yaml's analog_pins: the highest used ua index + 1."""
        used = [p.index for p in self.pins["ua"].values() if p.used]
        return max(used) + 1 if used else 0


def expand_bus(name: str) -> list[str]:
    """`div[0:2]` -> div[0], div[1], div[2]; `d[3:0]` -> d[3] .. d[0]; a plain name or bit stays as it is."""
    m = _BUS.match(name.strip())
    if not m:
        return [name.strip()]
    base, a, b = m.group(1), int(m.group(2)), int(m.group(3))
    step = 1 if b >= a else -1
    return [f"{base}[{i}]" for i in range(a, b + step, step)]


def _subst(text, i: int):
    if not isinstance(text, str):
        return text
    def one(m):
        if not m.group(1):
            return str(i)
        k = int(m.group(2))
        return str(i + k if m.group(1) == "+" else i - k)
    return _IEXPR.sub(one, text)


def _indices(key, n_hint: int = 64) -> list[int]:
    if isinstance(key, bool):
        raise ValueError(f"pin key {key!r}: give an index or a range 'a..b'")
    if isinstance(key, int):
        return [key]
    s = str(key).strip()
    m = _RANGE.match(s)
    if m:
        a, b = int(m.group(1)), int(m.group(2))
        if b < a:
            raise ValueError(f"pin range {s!r} runs backwards: write it low..high")
        return list(range(a, b + 1))
    if s.isdigit():
        return [int(s)]
    raise ValueError(f"pin key {key!r}: give an index (3) or a range ('0..7')")


def _walk_geometry(node, where: str, errs: list[str], allow_here: frozenset = frozenset()) -> None:
    if isinstance(node, dict):
        for k, v in node.items():
            if isinstance(k, str) and k in GEOMETRY_KEYS and k not in allow_here:
                errs.append(f"{where}.{k}: geometry does not belong in tile.yaml (decision D9): put placement, "
                            "stripes, pads, diodes, power and routes in the library's assemble.py as literal tool calls")
            _walk_geometry(v, f"{where}.{k}", errs)
    elif isinstance(node, list):
        for i, v in enumerate(node):
            _walk_geometry(v, f"{where}[{i}]", errs)


def _unknown(d: dict, allowed: set, where: str, errs: list[str]) -> None:
    for k in d:
        if k not in allowed and k not in GEOMETRY_KEYS:
            errs.append(f"{where}: unknown key {k!r} (allowed: {', '.join(sorted(allowed))})")


def _pin(group: str, i: int, v, errs: list[str], where: str) -> Pin | None:
    if isinstance(v, str):
        s = v.strip()
        if s in ("tie0", "tie1"):
            if group in ("ui", "ua"):
                errs.append(f"{where}: {s} on an input / analog pin; only outputs (uo, uio) are tied")
                return None
            return Pin(group, i, tie=int(s[-1]), desc="tied low" if s == "tie0" else "tied high",
                       dir="out" if group == "uio" else None)
        if s in ("ignore", "unused"):
            return Pin(group, i)
        errs.append(f"{where}: {v!r}: give {{net, desc}} (and dir for uio), tie0 / tie1 or ignore")
        return None
    if not isinstance(v, dict):
        errs.append(f"{where}: give a mapping {{net: ..., desc: ...}}, tie0 / tie1 or ignore, not {type(v).__name__}")
        return None
    _unknown(v, PIN_KEYS, where, errs)
    net = _subst(v.get("net"), i)
    desc = _subst(v.get("desc", ""), i)
    d = v.get("dir")
    tie = v.get("tie")
    if desc is None:
        desc = ""
    if not isinstance(desc, str):
        errs.append(f"{where}.desc must be text")
        desc = str(desc)
    if tie is not None:
        if tie not in (0, 1) or isinstance(tie, bool):
            errs.append(f"{where}.tie must be 0 or 1")
            return None
        if group in ("ui", "ua"):
            errs.append(f"{where}: tie on an input / analog pin")
            return None
        if net is not None:
            errs.append(f"{where}: a tied pin has no net")
        return Pin(group, i, tie=tie, desc=desc or ("tied low" if tie == 0 else "tied high"),
                   dir="out" if group == "uio" else None)
    if net is None:
        errs.append(f"{where}: no net (give net, or tie0 / ignore)")
        return None
    if not isinstance(net, str) or not _NET.match(net):
        errs.append(f"{where}.net {net!r} is no net name (letters, digits, _ and one [index])")
        return None
    if group == "uio":
        if d not in ("in", "out", "inout"):
            errs.append(f"{where}: uio pins need dir: in, out or inout")
            return None
    elif d is not None:
        errs.append(f"{where}: dir is for uio pins only ({group} pins have a fixed direction)")
    return Pin(group, i, net=net, desc=desc, dir=d)


def _pins(raw, errs: list[str], sizes: dict[str, int] | None) -> tuple[dict[str, dict[int, Pin]], str]:
    pins: dict[str, dict[int, Pin]] = {g: {} for g in GROUPS}
    unused = "ignore"
    if not isinstance(raw, dict):
        errs.append("pins: give a mapping with ui, uo, uio, ua")
        return pins, unused
    _unknown(raw, PINS_KEYS, "pins", errs)
    unused = raw.get("unused_inputs", "ignore")
    if unused != "ignore":
        errs.append("pins.unused_inputs: only 'ignore' (unused TT inputs get no port and no net)")
    uo_default = raw.get("unused_outputs", "tie0")
    if uo_default not in ("tie0", "tie1"):
        errs.append("pins.unused_outputs: tie0 (default) or tie1")
        uo_default = "tie0"
    for g in GROUPS:
        grp = raw.get(g) or {}
        if not isinstance(grp, dict):
            errs.append(f"pins.{g}: give a mapping index -> pin")
            continue
        for k, v in grp.items():
            try:
                idx = _indices(k)
            except ValueError as e:
                errs.append(f"pins.{g}: {e}")
                continue
            for i in idx:
                if i in pins[g]:
                    errs.append(f"pins.{g}[{i}] is given twice")
                    continue
                p = _pin(g, i, v, errs, f"pins.{g}[{i}]")
                if p is not None:
                    pins[g][i] = p
    if sizes:
        for g in GROUPS:
            n = sizes[g]
            over = sorted(i for i in pins[g] if i >= n)
            if over:
                errs.append(f"pins.{g}: {g} has {n} pins ({g}[0] .. {g}[{n - 1}]); "
                            f"{', '.join(f'{g}[{i}]' for i in over)} do not exist (too many nets for {g}: "
                            "see the free-pin table of `python -m kit.tt <tile.yaml> feasibility`)")
            # outputs TT wants driven: the unmapped ones are tied (unused_outputs)
            if g in ("uo", "uio"):
                for i in range(n):
                    if i not in pins[g]:
                        pins[g][i] = Pin(g, i, tie=int(uo_default[-1]),
                                         desc="tied low" if uo_default == "tie0" else "tied high",
                                         dir="out" if g == "uio" else None)
                pins[g] = dict(sorted(pins[g].items()))
    nets: dict[str, str] = {}
    for g in GROUPS:
        for p in pins[g].values():
            if p.net:
                if p.net in nets and not (g == "uio" and p.dir == "inout"):
                    errs.append(f"net {p.net} is on two pins ({nets[p.net]} and {g}[{p.index}])")
                nets.setdefault(p.net, f"{g}[{p.index}]")
    return pins, unused


def _side(v, where: str, errs: list[str]) -> dict:
    if isinstance(v, list):
        return {"pins": v, "min_distance": None}
    if isinstance(v, dict):
        _unknown(v, SIDE_KEYS, where, errs)
        pins = v.get("pins") or []
        if not isinstance(pins, list):
            errs.append(f"{where}.pins: a list")
            pins = []
        md = v.get("min_distance")
        if md is not None and not isinstance(md, (int, float)):
            errs.append(f"{where}.min_distance: a number (um)")
            md = None
        return {"pins": pins, "min_distance": md}
    errs.append(f"{where}: a list of pins or {{pins: [...], min_distance: um}}")
    return {"pins": [], "min_distance": None}


def _macro(m, i: int, errs: list[str], lib: str) -> Macro | None:
    where = f"macros[{i}]"
    if not isinstance(m, dict):
        errs.append(f"{where}: a mapping")
        return None
    _unknown(m, MACRO_KEYS, where, errs)
    geo = {k: v for k, v in m.items() if k not in ("die", "sides")}
    _walk_geometry(geo, where, errs)
    cell = m.get("cell")
    if not isinstance(cell, str) or not _NAME.match(cell):
        errs.append(f"{where}.cell: a cell name")
        return None
    die = m.get("die")
    if (not isinstance(die, (list, tuple)) or len(die) != 2
            or not all(isinstance(x, (int, float)) and not isinstance(x, bool) and x > 0 for x in die)):
        errs.append(f"{where}.die: [width, height] in um (the LibreLane die)")
        return None
    kinds = [k for k in ("rtl", "from") if m.get(k)] + (["schematic"] if m.get("source") == "schematic" else [])
    if len(kinds) != 1:
        errs.append(f"{where}: give exactly one of rtl: <file>, from: <package lib/cell>, source: schematic")
        return None
    kind = {"rtl": "rtl", "from": "package", "schematic": "schematic"}[kinds[0]]
    if m.get("source") not in (None, "schematic"):
        errs.append(f"{where}.source: only 'schematic' (RTL is rtl:, a package cell from:)")
    if kind == "package" and not re.fullmatch(r"[A-Za-z0-9_]+/[A-Za-z0-9_]+", str(m.get("from"))):
        errs.append(f"{where}.from: <package library>/<cell>, e.g. sky130_dig_ip/dig_sar_ctrl")
    if m.get("params") and kind != "package":
        errs.append(f"{where}.params: only with from: (a package cell re-hardened with other parameters)")
    clock = m.get("clock")
    if clock is None:
        clock = {"port": "clk", "period_ns": float(m["period_ns"])} if m.get("period_ns") else {"port": "none"}
    elif not isinstance(clock, dict) or "port" not in clock:
        errs.append(f"{where}.clock: {{port: clk, period_ns: 20}} or {{port: none}}")
        clock = {"port": "none"}
    elif m.get("period_ns"):
        errs.append(f"{where}: give period_ns or clock, not both")
    sides = {}
    for s, v in (m.get("sides") or {}).items():
        if s not in ("N", "S", "E", "W"):
            errs.append(f"{where}.sides: {s!r} is no edge (N, S, E, W)")
            continue
        sides[s] = _side(v, f"{where}.sides.{s}", errs)
    style = m.get("pin_style") or ("plain" if kind == "schematic" else "regex")
    if style not in ("plain", "regex"):
        errs.append(f"{where}.pin_style: plain or regex")
    tt_pins = m.get("tt_pins") or []
    if not isinstance(tt_pins, list):
        errs.append(f"{where}.tt_pins: a list of TT pins (uo_out, ui_in[0:4], clk, ...)")
        tt_pins = []
    for v, nm in ((m.get("rtl"), "rtl"), (m.get("sdc"), "sdc")):
        if v is not None and (not isinstance(v, str) or v.startswith(("/", "~"))):
            errs.append(f"{where}.{nm}: a path relative to the library folder (libs/{lib}/), inside the project")
    flow = m.get("flow") or cell
    return Macro(cell=cell, kind=kind, die=(float(die[0]), float(die[1])), flow=str(flow), rtl=m.get("rtl"),
                 sdc=m.get("sdc"), source=m.get("from"), params=dict(m.get("params") or {}), clock=dict(clock),
                 sides=sides, tt_pins=[str(x) for x in tt_pins], pin_style=style)


def _blocks(raw, errs: list[str]) -> dict[str, str]:
    out: dict[str, str] = {}
    if raw is None:
        return out
    items = []
    if isinstance(raw, dict):
        items = list(raw.items())
    elif isinstance(raw, list):
        for x in raw:
            if isinstance(x, dict) and len(x) == 1:
                items.append(next(iter(x.items())))
            else:
                errs.append(f"blocks: {x!r}: give 'instance: lib/cell'")
    else:
        errs.append("blocks: a list of 'instance: lib/cell' (names only; assemble.py places them)")
    for k, v in items:
        if isinstance(v, dict):
            _walk_geometry(v, f"blocks.{k}", errs)
            errs.append(f"blocks.{k}: names only ('{k}: lib/cell'); placement is assemble.py's")
            continue
        if not isinstance(v, str) or not re.fullmatch(r"[A-Za-z0-9_]+/[A-Za-z0-9_]+", v):
            errs.append(f"blocks.{k}: {v!r} is no lib/cell")
            continue
        if k in out:
            errs.append(f"blocks: {k} twice")
        out[str(k)] = v
    return out


def _postlayout(pl, top: str, errs: list[str]) -> None:
    """sim.postlayout: {extracted: [lib/cell, ...] (default the top), extract: {lib/cell: {mode: c | rc, res_nets:
    [net, ...] (rc only), cthresh_ff, res_threshold_ohm}} (extract_parasitics' settings per extracted cell; default
    mode c), conditions: {...} (check_specs conditions)}."""
    if pl is None:
        return
    if not isinstance(pl, dict):
        errs.append("sim.postlayout: a mapping {extracted, extract, conditions}")
        return
    _unknown(pl, POSTLAYOUT_KEYS, "sim.postlayout", errs)
    ext = pl.get("extracted")
    if ext is not None and (not isinstance(ext, list) or not all(isinstance(e, str) and re.fullmatch(
            r"[A-Za-z0-9_]+/[A-Za-z0-9_]+", e) for e in ext)):
        errs.append("sim.postlayout.extracted: a list of lib/cell")
        ext = None
    cells = set(ext or [top])
    ex = pl.get("extract")
    if ex is None:
        return
    if not isinstance(ex, dict):
        errs.append("sim.postlayout.extract: {lib/cell: {mode, res_nets, cthresh_ff, res_threshold_ohm}}")
        return
    for c, v in ex.items():
        w = f"sim.postlayout.extract.{c}"
        if c not in cells:
            errs.append(f"{w}: not an extracted cell (sim.postlayout.extracted: {', '.join(sorted(cells))})")
        if not isinstance(v, dict):
            errs.append(f"{w}: {{mode: c | rc, res_nets: [...], cthresh_ff, res_threshold_ohm}}")
            continue
        _unknown(v, EXTRACT_KEYS, w, errs)
        mode = v.get("mode", "c")
        if mode not in ("c", "rc"):
            errs.append(f"{w}.mode: c or rc, not {mode!r}")
        rn = v.get("res_nets")
        if rn is not None:
            if not isinstance(rn, list) or not rn or not all(isinstance(n, str) and n for n in rn):
                errs.append(f"{w}.res_nets: a list of net names")
            elif mode != "rc":
                errs.append(f"{w}.res_nets: only with mode rc (the nets that get a resistor network)")
        for k in ("cthresh_ff", "res_threshold_ohm"):
            if k in v and (isinstance(v[k], bool) or not isinstance(v[k], (int, float)) or v[k] <= 0):
                errs.append(f"{w}.{k}: a positive number")
        if "res_threshold_ohm" in v and mode != "rc":
            errs.append(f"{w}.res_threshold_ohm: only with mode rc")


def validate(raw: dict, path: Path, sizes: dict[str, int] | None = None) -> Tile:
    """The parsed, checked tile.yaml. `sizes`: the TT pin group sizes (Undine's TT_PIN_GROUPS) to check indices
    against; kit/tt passes them. Raises KitError listing every problem found."""
    errs: list[str] = []
    if not isinstance(raw, dict):
        raise KitError(f"{path}: not a YAML mapping")
    _unknown(raw, TOP_KEYS, "tile.yaml", errs)
    for k in REQUIRED:
        if k not in raw:
            errs.append(f"tile.yaml: {k} is missing")
    top_geo = {k: v for k, v in raw.items() if k not in ("macros", "blocks")}
    _walk_geometry(top_geo, "tile.yaml", errs)
    if raw.get("kind", KIND) != KIND:
        errs.append(f"kind: {raw.get('kind')!r}; kit.tt reads kind: {KIND}")
    lib, cell, top = raw.get("lib"), raw.get("cell"), raw.get("top_module")
    for k, v in (("lib", lib), ("cell", cell)):
        if v is not None and (not isinstance(v, str) or not _NAME.match(v)):
            errs.append(f"{k}: {v!r} is no name")
    if top is not None and (not isinstance(top, str) or not _TOP.match(top)):
        errs.append(f"top_module: {top!r}: Tiny Tapeout wants tt_um_<handle>_<name> (letters, digits, _)")
    if lib and path.parent.name != lib:
        errs.append(f"lib: {lib} but tile.yaml is in libs/{path.parent.name}/")
    tiles = str(raw.get("tiles", ""))
    if raw.get("tiles") is not None and not re.fullmatch(r"\d+x\d+", tiles):
        errs.append(f"tiles: {tiles!r}: 1x2 or 2x2")
    info = raw.get("info") or {}
    if not isinstance(info, dict):
        errs.append("info: a mapping (title, author, language, clock_hz, description, datasheet)")
        info = {}
    _unknown(info, INFO_KEYS, "info", errs)
    for k in ("title", "author", "description"):
        if k in info and not isinstance(info[k], str):
            errs.append(f"info.{k}: text")
    if "clock_hz" in info and (not isinstance(info["clock_hz"], int) or isinstance(info["clock_hz"], bool)
                               or info["clock_hz"] < 0):
        errs.append("info.clock_hz: the clk frequency in Hz, a whole number (0: no clock)")
    pins, unused = _pins(raw.get("pins"), errs, sizes)
    macros = []
    mraw = raw.get("macros") or []
    if not isinstance(mraw, list):
        errs.append("macros: a list")
        mraw = []
    for i, m in enumerate(mraw):
        mm = _macro(m, i, errs, str(lib))
        if mm:
            macros.append(mm)
    if len({m.cell for m in macros}) != len(macros):
        errs.append("macros: a cell is listed twice")
    blocks = _blocks(raw.get("blocks"), errs)
    hooks = raw.get("hooks") or {}
    if not isinstance(hooks, dict):
        errs.append("hooks: a mapping {assemble: assemble.py, cells: cells.py, blocks: blocks.py}")
        hooks = {}
    _unknown(hooks, HOOK_KEYS, "hooks", errs)
    for k, v in hooks.items():
        if not isinstance(v, str) or not v.endswith(".py") or "/" in v:
            errs.append(f"hooks.{k}: a Python file in the library folder, e.g. {k}.py")
    conn = raw.get("connectivity") or {}
    if not isinstance(conn, dict):
        errs.append("connectivity: {tied: [...]}")
        conn = {}
    _unknown(conn, CONN_KEYS, "connectivity", errs)
    tied = []
    for t in conn.get("tied") or []:
        tied += expand_bus(str(t))
    conn = {**conn, "tied": tied}
    signoff = raw.get("signoff") or {}
    if not isinstance(signoff, dict):
        errs.append("signoff: {target, allow}")
        signoff = {}
    _unknown(signoff, SIGNOFF_KEYS, "signoff", errs)
    signoff = {"target": signoff.get("target", "tt-sky130-analog"), "allow": dict(signoff.get("allow") or {})}
    if signoff["target"] != "tt-sky130-analog":
        errs.append(f"signoff.target: {signoff['target']!r}: the TT kit exports for 'tt-sky130-analog' only")
    for k, v in signoff["allow"].items():
        if not isinstance(v, str) or not v.strip():
            errs.append(f"signoff.allow.{k}: give the reason the warning is accepted")
    sim = raw.get("sim") or {}
    if not isinstance(sim, dict):
        errs.append("sim: a mapping")
        sim = {}
    _unknown(sim, SIM_KEYS, "sim", errs)
    pm = sim.get("pin_model", "tt_default")
    if isinstance(pm, dict):
        _unknown(pm, PIN_MODEL_KEYS, "sim.pin_model", errs)
    elif pm != "tt_default":
        errs.append("sim.pin_model: tt_default or {r_src, c_pad, r_mux, c_tile}")
    _postlayout(sim.get("postlayout"), f"{lib}/{cell}", errs)
    if "scratch" in raw and not isinstance(raw["scratch"], bool):
        errs.append("scratch: true or false (true: a scratch copy, never the library that tapes out its top_module; "
                    "kit/tt/place.py)")
    pre = raw.get("precheck") or {}
    if not isinstance(pre, dict):
        errs.append("precheck: a mapping")
        pre = {}
    _unknown(pre, PRECHECK_KEYS, "precheck", errs)
    if errs:
        raise KitError(f"{path}:\n  " + "\n  ".join(errs))
    return Tile(path=path.resolve(), raw=raw, lib=lib, cell=cell, top_module=top, tiles=tiles, info=info, pins=pins,
                unused_inputs=unused, macros=macros, blocks=blocks, hooks=dict(hooks), connectivity=conn,
                signoff=signoff, sim=sim, precheck=pre, project=raw.get("project"))


def load(path, sizes: dict[str, int] | None = None) -> Tile:
    """Reads and validates libs/<lib>/tile.yaml."""
    p = Path(path)
    if not p.is_file():
        raise KitError(f"{p}: no such file")
    try:
        raw = yaml.safe_load(p.read_text())
    except yaml.YAMLError as e:
        raise KitError(f"{p}: not valid YAML: {e}") from None
    return validate(raw, p, sizes)
