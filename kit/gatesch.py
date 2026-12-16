"""kit.gatesch: the gate-level schematic of a hardened own-library macro, from LibreLane's final netlist.

scripts/gen_gatesch.py (itself an adapted copy of sky130_ip's gen_dig_gatesch.py) moved into the kit. Differences:
- the cell's symbol is kept by default (a tile schematic placed it already: a new symbol moves the pins under its
  labels); --symbol writes one (box symbol, the ports in the netlist's order, as the schematic);
- the files are kit-owned (kit.owners): regenerated freely, refused when someone edited them since; a schematic the
  legacy script wrote (its note says so) is taken over without --adopt when it equals this run's apart from the note;
- the project is the kit's (kit.env.PROJECT_DIR) or --project-dir, symbols resolve on Undine's symbol paths.
Unchanged: antenna diodes drawn (sky130_fd_sc_hd__diode_2 on their nets, DIODE pin only; the tile's Magic + Netgen
LVS extracts them), fill / decap / tap cells left out, ports in the intent's order then the netlist's, buses one pin
per bit MSB first, supplies from the intent, labels on every pin, no wires.

    python -m kit.gatesch --lib soc_tt_pll --netlist runs/<job>/runs/undine/final/nl/tt_pll_glue.nl.v tt_pll_glue

As a function (kit.tt macros): generate(cell, lib, netlist) -> stats.
"""
from __future__ import annotations

import argparse
import math
import re
import time
from pathlib import Path

from kit import owners
from kit.env import PROJECT_DIR, KitError
from kit.schgen import VERSION, cell_file, search_paths, symbol_text

STDLIB = "sky130_fd_sc_hd"
SUPPLY_SIDES = {"VPWR": "N", "VGND": "S"}
SIDES = ("N", "S", "E", "W")
GENERATOR = "kit.gatesch from the LibreLane netlist"
NOTE_MARK = "Written by kit.gatesch"
LEGACY_MARKS = ("Written by scripts/gen_gatesch.py", NOTE_MARK)


def natural(s: str):
    return [int(t) if t.isdigit() else t for t in re.split(r"(\d+)", s)]


# ------------------------------------------------------------------ the netlist


_ID = r"(?:\\\S+|[A-Za-z_][\w$]*)"
_REF = re.compile(rf"\s*({_ID})\s*(\[\s*\d+\s*\])?\s*$")
_DECL = re.compile(r"^\s*(input|output|inout|wire)\s+(?:\[\s*(\d+)\s*:\s*(\d+)\s*\]\s*)?(.*)$", re.S)
_INST = re.compile(rf"^\s*({_ID})\s+({_ID})\s*\((.*)\)\s*$", re.S)
_PIN = re.compile(rf"\.\s*({_ID})\s*\(\s*([^()]*?)\s*\)")


def _unescape(name: str) -> str:
    return name[1:] if name.startswith("\\") else name


def _ref(text: str, where: str) -> str:
    """A net reference (`a`, `a[3]`, `\\a.b[2] `) as a plain name `a[3]`."""
    m = _REF.match(text)
    if not m:
        raise KitError(f"{where}: cannot read net reference {text!r} (constants / concatenations are not handled)")
    return _unescape(m.group(1)) + (re.sub(r"\s", "", m.group(2)) if m.group(2) else "")


class Netlist:
    def __init__(self, path: Path, header_only: bool = False):
        text = re.sub(r"//[^\n]*|/\*.*?\*/", " ", path.read_text(), flags=re.S)
        m = re.search(rf"\bmodule\s+({_ID})\s*\((.*?)\)\s*;(.*?)\bendmodule\b", text, re.S)
        if not m:
            raise KitError(f"{path}: no module")
        self.module = _unescape(m.group(1))
        self.port_order = [_unescape(p.strip()) for p in m.group(2).split(",") if p.strip()]
        self.ports: dict[str, tuple[str, list[str]]] = {}   # port -> (direction, its bits in declared order)
        self.insts: list[tuple[str, str, dict[str, str]]] = []   # (instance, cell, {pin: net})
        self.assigns: list[tuple[str, str]] = []
        for stmt in m.group(3).split(";"):
            s = stmt.strip()
            if not s:
                continue
            d = _DECL.match(s)
            if d:
                if d.group(1) == "wire":
                    continue
                for name in (_unescape(n.strip()) for n in d.group(4).split(",") if n.strip()):
                    if d.group(2) is None:
                        bits = [name]
                    else:
                        a, b = int(d.group(2)), int(d.group(3))
                        bits = [f"{name}[{i}]" for i in (range(a, b - 1, -1) if a >= b else range(a, b + 1))]
                    self.ports[name] = ({"input": "ipin", "output": "opin"}.get(d.group(1), "iopin"), bits)
                continue
            if header_only:
                continue
            if s.startswith("assign"):
                lhs, rhs = s[len("assign"):].split("=", 1)
                self.assigns.append((_ref(lhs, path.name), _ref(rhs, path.name)))
                continue
            i = _INST.match(s)
            if not i:
                raise KitError(f"{path.name}: cannot read statement {s[:120]!r}")
            pins = {_unescape(p): _ref(n, f"{path.name}: {i.group(2)}") for p, n in _PIN.findall(i.group(3)) if n}
            self.insts.append((_unescape(i.group(2)), _unescape(i.group(1)), pins))


def cell_kind(cell: str) -> str:
    """The standard cell's short name: sky130_fd_sc_hd__dfrtp_2 -> dfrtp_2."""
    return cell.split("__", 1)[1] if "__" in cell else cell


def is_physical(cell: str, keep_diodes: bool = True) -> bool:
    """Cells not drawn: fill / decap / tap (and diodes with keep_diodes=False)."""
    from undine.pdks.pdkprofile import PHYSICAL_CELLS
    k = cell_kind(cell)
    if keep_diodes and k.startswith("diode"):
        return False
    return bool(re.search(PHYSICAL_CELLS, k, re.I))


def std_count(nl: Netlist, keep_diodes: bool = True) -> dict:
    """Placed cells by class: logical, tap, diode (std = all but fill / decap, LibreLane's design__instance__count__stdcell)."""
    c = {"logic": 0, "tap": 0, "diode": 0, "fill_decap": 0}
    for _, cell, _ in nl.insts:
        k = cell_kind(cell)
        if not is_physical(cell, keep_diodes):
            c["logic"] += 1
        elif k.startswith("tap"):
            c["tap"] += 1
        elif "diode" in k:
            c["diode"] += 1
        else:
            c["fill_decap"] += 1
    c["std"] = c["logic"] + c["tap"] + c["diode"]
    return c


# ------------------------------------------------------------------ ports


def load_intent(lib_dir: Path, cell: str) -> dict:
    p = cell_file(lib_dir, cell, ".intent.yaml")
    if not p.is_file():
        return {}
    import yaml
    return yaml.safe_load(p.read_text()) or {}


def cell_ports(nl: Netlist, intent: dict) -> tuple[list[tuple[str, str]], dict[str, str], list[str]]:
    """([(port bit, ipin | opin | iopin)] in order, {port bit: side}, the supply ports)."""
    iports = intent.get("ports") or {}
    supplies = list((intent.get("supplies") or {"VPWR": "supply", "VGND": "ground"}).keys())
    names = [n for n in iports if n in nl.ports] + [n for n in nl.port_order if n not in iports and n not in supplies]
    missing = [n for n in iports if n not in nl.ports]
    if missing:
        print(f"  note: intent ports not in the netlist: {missing}")
    ports, sides = [], {}
    for n in names:
        kind, bits = nl.ports[n]
        side = (iports.get(n) or {}).get("side") if isinstance(iports.get(n), dict) else None
        for b in bits:
            ports.append((b, kind))
            if side in SIDES:
                sides[b] = side
    for s in supplies:
        ports.append((s, "iopin"))
        sides[s] = SUPPLY_SIDES.get(s, "N" if (intent.get("supplies") or {}).get(s) == "supply" else "S")
    return ports, sides, supplies


def supply_nets(supplies: list[str], intent: dict) -> tuple[str, str]:
    roles = intent.get("supplies") or {}
    hi = next((s for s in supplies if roles.get(s) == "supply"), "VPWR")
    lo = next((s for s in supplies if roles.get(s) == "ground"), "VGND")
    return hi, lo


# ------------------------------------------------------------------ the schematic


_GROUPS = [("sequential", re.compile(r"^(df|dl[a-z]*x|dlx|dlr|sdf|edf)")),   # flops / latches (dlygate is a buffer)
           ("tie", re.compile(r"^conb")),
           ("buffers and clock tree", re.compile(r"^(buf|clkbuf|clkdlybuf|dlygate|dlymetal|bufbuf|clkinv|probe)")),
           ("logic", re.compile(r""))]


def group_of(cell: str) -> int:
    k = cell_kind(cell)
    return next(i for i, (_, rx) in enumerate(_GROUPS) if rx.match(k))


class _UF:
    def __init__(self):
        self.p: dict[str, str] = {}

    def find(self, a: str) -> str:
        self.p.setdefault(a, a)
        while self.p[a] != a:
            self.p[a] = self.p[self.p[a]]
            a = self.p[a]
        return a

    def union(self, a: str, b: str) -> None:
        self.p[self.find(a)] = self.find(b)


def _grid10(v: float) -> int:
    return int(math.ceil(v / 10) * 10)


def _safe(name: str) -> str:
    return re.sub(r"[^A-Za-z0-9_]", "_", name)


def build_schematic(cell: str, nl: Netlist, intent: dict, project_dir: Path, lib_dir: Path,
                    keep_diodes: bool = True):
    from undine.schematics import xschem
    from undine.schematics.schematic import sym_pins
    from undine.schematics.xschem import XComp, XFile, XText
    ports, _sides, supplies = cell_ports(nl, intent)
    hi, lo = supply_nets(supplies, intent)
    port_bits = {p for p, _ in ports}
    problems: list[str] = []

    # nets: an assign joins its two sides under the port's name
    uf = _UF()
    for a, b in nl.assigns:
        uf.union(a, b)
    classes: dict[str, list[str]] = {}
    for n in list(uf.p):
        classes.setdefault(uf.find(n), []).append(n)
    alias: dict[str, str] = {}
    for members in classes.values():
        on_ports = sorted((m for m in members if m in port_bits), key=natural)
        if len(on_ports) > 1:
            problems.append(f"ports {on_ports} are one net in the netlist (assign): only {on_ports[0]} is drawn on it")
        name = on_ports[0] if on_ports else sorted(members, key=natural)[0]
        for m in members:
            alias[m] = name
    used: set[str] = set(port_bits)
    renamed: dict[str, str] = {}

    def net_name(n: str) -> str:
        n = alias.get(n, n)
        if n in port_bits:
            return n
        if n not in renamed:          # an inner net: a plain name (escaped names, hierarchy dots, bit selects)
            base = _safe(n)
            cand, k = base, 1
            while cand in used:
                k += 1
                cand = f"{base}_{k}"
            used.add(cand)
            renamed[n] = cand
        return renamed[n]

    resolver = xschem.SymbolResolver(search_paths(project_dir))
    logical = [(i, c, p) for i, c, p in nl.insts if not is_physical(c, keep_diodes)]
    skipped = len(nl.insts) - len(logical)
    logical.sort(key=lambda t: (group_of(t[1]), natural(cell_kind(t[1])), natural(t[0])))

    syms = {}
    for _, c, _ in logical:
        if c in syms:
            continue
        if not c.startswith(STDLIB + "__"):
            raise KitError(f"{cell}: {c} is not a {STDLIB} cell")
        ref = f"sky130_stdcells/{cell_kind(c)}.sym"
        f = resolver.load(ref, lib_dir)
        if f is None:
            raise KitError(f"{cell}: no symbol {ref}")
        pins = sym_pins(f)
        xs = [v for l in f.lines for v in (l[1], l[3])] + [v for b in f.boxes for v in (b[1], b[3])]
        ys = [v for l in f.lines for v in (l[2], l[4])] + [v for b in f.boxes for v in (b[2], b[4])]
        syms[c] = (ref, pins, (min(xs), min(ys), max(xs), max(ys)))

    # the grid: one pitch for all (the widest symbol plus room for its labels on both sides)
    longest = max([len(net_name(n)) for _, _, p in logical for n in p.values()] + [8])
    lab_w = 20 + 7 * min(longest, 28)
    colw = int(math.ceil((max(b[2] - b[0] for _, _, b in syms.values()) + 2 * lab_w) / 20) * 20)
    rowh_all = int(math.ceil((max(b[3] - b[1] for _, _, b in syms.values()) + 80) / 20) * 20)
    cols = max(1, min(40, math.ceil(math.sqrt(len(logical) * rowh_all / colw * 1.6))))

    comps: list = []
    labs: list = []
    texts: list = []
    # ports first, in order (the subcircuit's pin order): inputs left of the grid, the rest right of it
    pin_x = {"ipin": -lab_w - 200, "opin": cols * colw + 160, "iopin": cols * colw + 160}
    rows_at = {"ipin": 0, "opin": 0, "iopin": 0}
    for i, (pname, kind) in enumerate(ports):
        side = "ipin" if kind == "ipin" else "opin"
        y = rows_at[side] * 40
        rows_at[side] += 1
        comps.append(XComp(f"devices/{kind}.sym", pin_x[kind], y, 0, 0, {"name": f"p{i + 1}", "lab": pname}))
    texts.append(XText(f"{cell}: gate-level schematic of its hardened layout (LibreLane final netlist, "
                       f"{len(logical)} cells drawn incl. antenna diodes; {skipped} fill / decap / tap cells not drawn). "
                       f"{NOTE_MARK}: regenerate, do not edit.",
                       -lab_w - 200, -200, 0, 0, 0.6, 0.6, {}))

    y0, n, k = 0, 0, 0
    stats: dict[str, int] = {}
    for g in range(len(_GROUPS)):
        members = [t for t in logical if group_of(t[1]) == g]
        if not members:
            continue
        rowh = int(math.ceil((max(syms[c][2][3] - syms[c][2][1] for _, c, _ in members) + 80) / 20) * 20)
        texts.append(XText(f"{_GROUPS[g][0]} ({len(members)})", 0, y0 - 60, 0, 0, 0.5, 0.5, {}))
        for j, (iname, c, pins) in enumerate(members):
            ref, spins, (bx0, by0, bx1, by1) = syms[c]
            x = (j % cols) * colw + lab_w + _grid10(-bx0)
            y = y0 + (j // cols) * rowh + _grid10(-by0)
            names = {p.name for p in spins}
            unknown = set(pins) - names
            if unknown:
                raise KitError(f"{cell}/{iname}: {ref} has no pin(s) {sorted(unknown)}")
            k += 1
            comps.append(XComp(ref, x, y, 0, 0, {"name": f"x{_safe(iname)}", "VGND": lo, "VNB": lo, "VPB": hi,
                                                 "VPWR": hi, "prefix": f"{STDLIB}__"}))
            stats[cell_kind(c)] = stats.get(cell_kind(c), 0) + 1
            for p in spins:
                net = net_name(pins[p.name]) if p.name in pins else f"nc_{_safe(iname)}_{p.name}"
                px, py = x + p.x, y + p.y
                if abs(p.y) > abs(p.x):
                    rot, flip = (1, 0) if p.y > 0 else (3, 0)
                else:
                    rot, flip = (0, 0) if p.x <= 0 else (0, 1)
                n += 1
                labs.append(XComp("devices/lab_pin.sym", px, py, rot, flip, {"name": f"l{n}", "lab": net}))
        y0 += (math.ceil(len(members) / cols)) * rowh + 160

    names = [c.props["name"] for c in comps if c.sym.startswith("sky130_stdcells/")]
    if len(set(names)) != len(names):
        raise KitError(f"{cell}: instance names collide after making them plain")
    f = XFile(version=VERSION)
    f.comps = comps + labs
    f.texts = texts
    return f, {"instances": k, "skipped_physical": skipped, "labels": n, "ports": len(ports), "cols": cols,
               "cells": dict(sorted(stats.items())), "problems": problems}


# ------------------------------------------------------------------ files and main


def _without_note(text: str) -> list[str]:
    """The schematic's lines without its note (the T {...} text line naming the generator)."""
    return [ln for ln in text.splitlines() if not (ln.startswith("T {") and any(m in ln for m in LEGACY_MARKS))]


def _owned_write(path: Path, text: str, adopt: bool) -> bool:
    """A kit-owned write. A schematic nothing records yet that the legacy gen_gatesch (or this module) wrote is
    adopted without --adopt only when it is what this run draws apart from the note line, so a hand edit made after
    the legacy script ran is refused (as any unrecorded file) instead of overwritten."""
    if not adopt and path.is_file() and not owners.check_generated(path):
        cur = path.read_text(errors="replace")
        adopt = (any(m in cur for m in LEGACY_MARKS) and not owners.is_kit_owned(path, cur)
                 and _without_note(cur) == _without_note(text))
    return owners.write_generated(path, text, GENERATOR, adopt=adopt)


def write_sym(lib_dir: Path, cell: str, nl: Netlist, intent: dict, adopt: bool = False) -> Path:
    ports, sides, _ = cell_ports(nl, intent)
    p = cell_file(lib_dir, cell, ".sym")
    owners.write_generated(p, symbol_text(ports, sides), GENERATOR, adopt=adopt)
    return p


def generate(cell: str, lib: str, netlist: Path, *, project_dir: Path | None = None, symbol: bool = False,
             symbol_only: bool = False, diodes: bool = True, adopt: bool = False) -> dict:
    """Writes libs/<lib>/<cell>/<cell>.sch (and with symbol=True its .sym) from `netlist`; returns the counts."""
    from undine.schematics import xschem
    project_dir = Path(project_dir or PROJECT_DIR)
    lib_dir = project_dir / "libs" / lib
    path = Path(netlist)
    intent = load_intent(lib_dir, cell)
    nl = Netlist(path, header_only=symbol_only)
    if nl.module != cell:
        raise KitError(f"{path}: module {nl.module}, not {cell}")
    out = {"cell": cell, "counts": std_count(nl, diodes)}
    if not symbol_only:
        f, st = build_schematic(cell, nl, intent, project_dir, lib_dir, diodes)
        sch = cell_file(lib_dir, cell, ".sch")
        out.update(st, schematic=str(sch), written=_owned_write(sch, xschem.dump(f), adopt))
    if symbol or symbol_only:
        out["symbol"] = str(write_sym(lib_dir, cell, nl, intent, adopt))
    return out


def main(argv=None) -> None:
    ap = argparse.ArgumentParser(prog="python -m kit.gatesch", description=__doc__.split("\n\n")[0])
    ap.add_argument("cell")
    ap.add_argument("--lib", required=True, help="the own library of the macro, e.g. soc_tt_pll")
    ap.add_argument("--netlist", required=True, help="LibreLane's final netlist (runs/undine/final/nl/<cell>.nl.v)")
    ap.add_argument("--project-dir", default=None, help=f"the project (default {PROJECT_DIR.name}, the kit's)")
    ap.add_argument("--symbol", action="store_true", help="also write <cell>.sym (default: keep the symbol)")
    ap.add_argument("--symbol-only", action="store_true", help="write only <cell>.sym")
    ap.add_argument("--no-diodes", action="store_true", help="leave the antenna diodes out (as gen_dig_gatesch)")
    ap.add_argument("--adopt", action="store_true", help="take over existing files nothing records as kit-owned")
    a = ap.parse_args(argv)
    t0 = time.time()
    try:
        st = generate(a.cell, a.lib, Path(a.netlist), project_dir=Path(a.project_dir) if a.project_dir else None,
                      symbol=a.symbol, symbol_only=a.symbol_only, diodes=not a.no_diodes, adopt=a.adopt)
    except KitError as e:
        raise SystemExit(f"kit.gatesch: {e}")
    print(f"{a.cell}: {st['counts']}")
    if "schematic" in st:
        print(f"{a.cell}: {st['schematic']}{'' if st['written'] else ' (unchanged)'}: {st['instances']} cells, "
              f"{st['labels']} labels, {st['ports']} ports ({st['skipped_physical']} physical cells not drawn)")
        for p in st["problems"]:
            print(f"  PROBLEM: {p}")
    if "symbol" in st:
        print(f"{a.cell}: {st['symbol']}")
    print(f"({time.time() - t0:.1f} s)")


if __name__ == "__main__":
    main()
