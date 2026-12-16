"""What a TT analog tile can hold (kit/README, the same rules in prose): checks a tile.yaml before anything is built.

Refusals (any one fails the step):
- `supply`: a block needs 3.3 V: 5 V devices (g5v0d10v5, ...) in its netlist, or a 3.3 V supply in its intent. Undine
  exports for the 1.8 V analog template only (undine/checks/tapeout.py: uses_vapwr false).
- `external`: a block's integration constraints ask for an external part the tile cannot hold: a capacitor of nF size
  (on chip it would take more than the free area at the best density sky130 gives: nMOS gate under MIM), or a low-ESR
  part, or an "off-chip" component on one of its ports. Through a ua pin the path is ~500 Ohm / 4.5 pF (the TT analog
  mux), so it cannot be put outside either.
- `load`: a block is rated for a mA load (1 mA or more in its intent's headline, the first line of its notes, or in a
  constraint about its load / output current): the tile has nothing to load it with but a ua pin, ~500 Ohm / 4.5 pF,
  which drops 0.5 V per mA (plan section 4.1: "mA loads through ua").
- `area`: the blocks' and macros' bounding boxes add up to more than the tile.
- `pins`: more nets than a pin group has (ui / uo / uio 8, ua 6: Undine's TT_PIN_GROUPS).
- `ua`: no ua pin used, or a gap below the highest used one (kit/tt/pins.py ua_problems): TT's precheck takes
  analog_pins 0 as a digital project, whose template has no ua pins, but the frame and Undine's export always carry
  ua[0..7]; and it wants ua[0 .. analog_pins-1] each wired and described.
Warnings (printed, not refused): utilisation above 80 % (tt_floorplan's default), other mA figures in an intent's
notes (a glitch or a short-circuit current, not a rated load), blocks without a layout yet (area unknown).
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

import yaml

from kit import params as P
from kit.params import KitError
from kit.tt import pins as tp

# best on-chip capacitance density met in this project: sar_decap, nMOS gate capacitance under MIM, 11.9 pF in
# 17.1 x 107.9 um = 6.4 fF/um2 (MIM alone is 2 fF/um2). A required capacitor above what the free area holds at this
# density cannot be on chip.
CAP_DENSITY_FF_UM2 = 6.4
MAX_UTILISATION = 0.8            # tt_floorplan's default warning level
HV_DEVICES = re.compile(r"g5v0d10v5|g5v0d16v0|_05v0_|sky130_fd_sc_hvl")
V33 = re.compile(r"\b3\.3\s*V\b|\bVAPWR\b|\b3\.[0-6]\s*\.\.\s*3\.[0-9]\s*V\b", re.I)
CAP = re.compile(r"(\d+(?:\.\d+)?)\s*(?:\.\.\s*(\d+(?:\.\d+)?)\s*)?(nF|uF|µF)\b")
EXT = re.compile(r"\b(off-chip|external|low[- ]ESR|ESR\s*<)", re.I)
MA = re.compile(r"(\d+(?:\.\d+)?)\s*(?:\.\.\s*(\d+(?:\.\d+)?)\s*)?mA\b")
LOAD_WORDS = re.compile(r"\b(load|drive|drives|sourc|sink|output current|I ?OUT)", re.I)
UNIT = {"nF": 1e-9, "uF": 1e-6, "µF": 1e-6}


@dataclass
class Finding:
    rule: str
    block: str | None
    text: str
    refuse: bool = True


@dataclass
class Report:
    tile: P.Tile
    findings: list[Finding] = field(default_factory=list)
    area_um2: float = 0.0
    die_um2: float = 0.0
    areas: dict = field(default_factory=dict)
    pin_table: str = ""

    @property
    def ok(self) -> bool:
        return not any(f.refuse for f in self.findings)

    def text(self) -> str:
        out = [f"feasibility of {self.tile.lib}/{self.tile.cell} ({self.tile.tiles}, {self.tile.top_module})", ""]
        out.append("pins:")
        out += ["  " + ln for ln in self.pin_table.rstrip().split("\n")]
        out.append("")
        if self.die_um2:
            util = self.area_um2 / self.die_um2
            out.append(f"area: {self.area_um2:.0f} of {self.die_um2:.0f} um2 ({100 * util:.0f} %)")
            for k, v in self.areas.items():
                out.append(f"  {k}: " + (f"{v:.0f} um2" if isinstance(v, (int, float)) else str(v)))
            out.append("")
        if not self.findings:
            out.append("no findings: the tile fits the 1.8 V TT analog template")
        for f in self.findings:
            out.append(f"{'REFUSED' if f.refuse else 'warning'} [{f.rule}]{' ' + f.block if f.block else ''}: {f.text}")
        out.append("")
        out.append("result: " + ("feasible" if self.ok else "not feasible (see REFUSED)"))
        return "\n".join(out) + "\n"


def cell_dir(tile: P.Tile, libcell: str) -> Path | None:
    """The folder of lib/cell: the tile's own library or another library of the project, else a locked dependency."""
    lib, cell = libcell.split("/")
    for d in (tile.project_dir / "libs" / lib / cell, tile.project_dir / ".undine" / "deps" / lib / cell):
        if d.is_dir():
            return d
    return None


def _intent(d: Path) -> dict:
    f = d / f"{d.name}.intent.yaml"
    if not f.is_file():
        return {}
    try:
        return yaml.safe_load(f.read_text()) or {}
    except yaml.YAMLError:
        return {}


def _netlist_text(d: Path) -> str:
    out = []
    for ext in (".netlist.yaml", ".sch", ".spice", ".spi"):
        f = d / f"{d.name}{ext}"
        if f.is_file():
            out.append(f.read_text(errors="replace"))
    return "\n".join(out)


def _children(tile: P.Tile, d: Path, seen: set) -> list[Path]:
    """The cells a schematic instantiates (its netlist view's symbols lib/cell/cell.sym), resolved, once each."""
    f = d / f"{d.name}.netlist.yaml"
    if not f.is_file():
        return []
    try:
        nl = yaml.safe_load(f.read_text()) or {}
    except yaml.YAMLError:
        return []
    out = []
    for inst in (nl.get("instances") or {}).values():
        sym = str((inst or {}).get("symbol", ""))
        parts = sym.split("/")
        if len(parts) == 3 and parts[0] not in ("devices", "sky130_fd_pr", "sky130_stdcells"):
            c = cell_dir(tile, f"{parts[0]}/{parts[1]}")
            if c is not None and c not in seen:
                seen.add(c)
                out.append(c)
    return out


def _bbox_um2(tile: P.Tile, d: Path) -> float | None:
    """The block's area: its prBoundary when it has one, else the bounding box of its whole hierarchy (the children
    of an Undine cell file are ghost cells: kit/tt/layout.py reads their files too)."""
    from kit.tt import layout as tl
    f = tl.cell_file(d.parent, d.name)
    if f is None:
        return None
    try:
        import klayout.db  # noqa: F401
    except Exception:            # noqa: BLE001 - no KLayout: area unknown
        return None
    ly, _missing = tl.load(f, tl.search_dirs(tile.project_dir, d.parent))
    c = ly.cell(d.name)
    if c is None:
        return None
    li = ly.find_layer(235, 4)            # prBoundary, if the cell itself has one (not only its children)
    b = c.dbbox_per_layer(li) if li is not None and not c.shapes(li).is_empty() else c.dbbox()
    return b.width() * b.height()


def _texts(intent: dict) -> list[tuple[str, str]]:
    """(where, text) of an intent: its notes, port notes, and must / should constraints."""
    out = []
    if isinstance(intent.get("notes"), str):
        out.append(("notes", intent["notes"]))
    for it in intent.get("items") or []:
        if isinstance(it, dict) and it.get("kind") == "constraint":
            out.append((f"constraint {it.get('id')} ({it.get('strength', '')})", str(it.get("text", ""))))
    return out


def check_block(tile: P.Tile, inst: str, libcell: str, free_um2: float, rep: Report) -> None:
    d = cell_dir(tile, libcell)
    if d is None:
        rep.findings.append(Finding("block", inst, f"{libcell}: no such cell in the project or its dependencies "
                                    "(is the package added and `undine pkg sync` run?)"))
        return
    seen = {d}
    cells = [d] + _children(tile, d, seen)
    i = 0
    while i < len(cells):              # the whole hierarchy below the block
        cells += _children(tile, cells[i], seen)
        i += 1
    hv = sorted({c.name for c in cells if HV_DEVICES.search(_netlist_text(c))})
    if hv:
        rep.findings.append(Finding("supply", inst, f"{libcell} uses 5 V devices (g5v0d10v5) in {', '.join(hv)}: it "
                                    "needs a 3.3 V supply, and Undine exports for the 1.8 V TT analog template only"))
    intent = _intent(d)
    for where, text in _texts(intent):
        first = text.split("\n")[0] if where == "notes" else text
        if V33.search(first) and (where == "notes" or "supply" in first.lower() or "VIN" in first):
            rep.findings.append(Finding("supply", inst, f"{libcell} {where}: runs from 3.3 V ({first.strip()[:120]}): "
                                        "the 1.8 V template has no 3.3 V supply (VAPWR)"))
            break
    for where, text in _texts(intent):
        lines = [text] if where.startswith("constraint") else \
            [ln for ln in text.split("\n") if EXT.search(ln) or "not in the cell" in ln]
        hit = False
        for ln in lines:
            for m in CAP.finditer(ln):
                lo = float(m.group(1)) * UNIT[m.group(3)]
                area = lo / (CAP_DENSITY_FF_UM2 * 1e-15)
                if area > free_um2:
                    rep.findings.append(Finding(
                        "external", inst,
                        f"{libcell} {where} asks for {m.group(0)} ({ln.strip()[:100]}): on chip that is "
                        f"{area / 1e6:.2f} mm2 at {CAP_DENSITY_FF_UM2} fF/um2, more than the {free_um2:.0f} um2 the tile "
                        "has free; off chip it would sit behind the ~500 Ohm / 4.5 pF ua path"))
                    hit = True
                    break
            if hit:
                break
        if not hit and where.startswith("constraint") and EXT.search(text):
            rep.findings.append(Finding("external", inst, f"{libcell} {where}: names an external part "
                                        f"({text.strip()[:120]}); through a ua pin the path is ~500 Ohm / 4.5 pF: check "
                                        "it works from there", refuse=False))
    for where, text in _texts(intent):
        rated = where == "notes" or LOAD_WORDS.search(text)
        for m in MA.finditer(text.split("\n")[0] if where == "notes" else text):
            hi = float(m.group(2) or m.group(1))
            if hi >= 1.0:
                rep.findings.append(Finding(
                    "load", inst, f"{libcell} {where}: rated for {m.group(0)} ({text.split(chr(10))[0].strip()[:100]}): "
                    "the only load a tile can have outside is behind a ua pin, ~500 Ohm / 4.5 pF, which drops ~0.5 V "
                    "per mA; use a block that drives a load inside the tile", refuse=bool(rated)))
                break
    a = _bbox_um2(tile, d)
    rep.areas[f"{inst} ({libcell})"] = a if a is not None else "no layout yet (area unknown)"
    if a is None:
        rep.findings.append(Finding("area", inst, f"{libcell} has no layout yet: its area is not counted", refuse=False))
    else:
        rep.area_um2 += a


def check(tile: P.Tile) -> Report:
    rep = Report(tile)
    rep.pin_table = tp.free_pin_table(tile)
    _, over = tp.count_table(tile)
    for o in over:
        rep.findings.append(Finding("pins", None, o))
    for o in tp.ua_problems(tile):
        rep.findings.append(Finding("ua", None, o))
    w, h = tp.die_um(tile.tiles)
    rep.die_um2 = w * h
    for m in tile.macros:
        a = m.die[0] * m.die[1]
        rep.areas[f"{m.cell} (macro)"] = a
        rep.area_um2 += a
    for inst, libcell in tile.blocks.items():
        check_block(tile, inst, libcell, max(0.0, rep.die_um2 - rep.area_um2), rep)
    if rep.area_um2 > rep.die_um2:
        rep.findings.append(Finding("area", None, f"the blocks and macros take {rep.area_um2:.0f} um2, more than the "
                                    f"{tile.tiles} tile's {rep.die_um2:.0f} um2 ({w:g} x {h:g} um): use a larger tile "
                                    "or smaller blocks"))
    elif rep.area_um2 > MAX_UTILISATION * rep.die_um2:
        rep.findings.append(Finding("area", None, f"utilisation {100 * rep.area_um2 / rep.die_um2:.0f} % (above "
                                    f"{100 * MAX_UTILISATION:.0f} %): routing channels get tight", refuse=False))
    return rep


def run(tile_path) -> Report:
    try:
        tile = tp.load(tile_path)
    except KitError as e:
        if "do not exist (too many nets" in str(e):
            raw = yaml.safe_load(Path(tile_path).read_text())
            tile = P.validate(raw, Path(tile_path), None)
            rep = check(tile)
            return rep
        raise
    return check(tile)
