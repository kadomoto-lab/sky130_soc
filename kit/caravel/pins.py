"""The LibreLane pin order (IO_PIN_ORDER_CFG) of a macro under Caravel's user_project_wrapper.

  python -m kit.caravel.pins [--lib LIB] MACRO [--side SPEC]... [--rtl F] [--def F] [--out F] [--stdout | --check]

Each side is one SPEC (the sides are written in the order given):
  S=caravel     the macro ports that are also pins on the same edge of the template's wrapper (the fixed DEF of
                caravel_user_project), in the wrapper's order along that edge (west to east, south to north), so
                the fan-out from the macro to the wrapper pins does not cross; every bit of such a port must be
                on that edge
  E=pads        io_in / io_out / io_oeb by pad index, each pad's three bits together, pad 0 first
  N=mirror:FILE[:side=S][:prefix=P][:virtual=a,b]
                the order of a neighbour macro's side (its pin-order FILE, the side `side`, default its only
                side): each entry becomes P + entry, an entry named in `virtual` becomes one virtual slot ($1).
                With equal die widths and equal x in the wrapper, LibreLane's even spacing puts each pin at the x of
                the neighbour's pin it connects to, so the nets cross the gap straight
Every port bit of the macro (from its RTL module header, power pins left out) must fall on a side.

Defaults from libs/<lib>/cf.env: the sides from CF_PINS_<MACRO> (space-separated SPECs), the RTL from
libs/<lib>/<MACRO>/<MACRO>.sv, the DEF from $CF_TEMPLATE/openlane/user_project_wrapper/fixed_dont_change/
user_project_wrapper.def, the output from CF_PINS_OUT_<MACRO>, else flows/<MACRO>.pin_order.cfg.

The file is kit-owned (kit/owners.py) without a comment header: LibreLane reads every line starting with # as a
side, so its hash is kept in .kit-hashes.json. --adopt takes over a pin order written before the kit (once); --check
compares the file on disk with what would be written (exit 1 when it differs) and writes nothing.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

from . import cfenv
from .vpp import ports as rtl_ports

GENERATOR = "kit.caravel.pins"
WRAPPER_DEF = "openlane/user_project_wrapper/fixed_dont_change/user_project_wrapper.def"
EDGES = {"S", "N", "E", "W"}


class PinsError(Exception):
    pass


def def_pins(text: str) -> tuple[tuple[int, int, int, int], list[tuple[str, int, int]]]:
    die = re.search(r"DIEAREA \( (-?\d+) (-?\d+) \) \( (-?\d+) (-?\d+) \)", text)
    if not die:
        raise PinsError("no DIEAREA in the DEF")
    box = tuple(int(v) for v in die.groups())
    section = text[text.index("\nPINS "):text.index("END PINS")]
    pins = []
    for rec in re.split(r"\n\s*- ", section)[1:]:
        m = re.search(r"(?:PLACED|FIXED) \( (-?\d+) (-?\d+) \)", rec)
        if m:
            pins.append((rec.split()[0], int(m.group(1)), int(m.group(2))))
    return box, pins


def edge_order(text: str, edge: str, tol: int = 10000) -> list[str]:
    """The pin names on one edge of the DEF's die, west to east (N/S) or south to north (E/W)."""
    (x0, y0, x1, y1), pins = def_pins(text)
    on = {"S": lambda x, y: y - y0 < tol, "N": lambda x, y: y1 - y < tol,
          "W": lambda x, y: x - x0 < tol, "E": lambda x, y: x1 - x < tol}[edge]
    key = (lambda p: p[1]) if edge in "NS" else (lambda p: p[2])
    return [n for n, x, y in sorted((p for p in pins if on(p[1], p[2])), key=key)]


def read_side(cfg_text: str, side: str | None) -> list[str]:
    sides: dict[str, list[str]] = {}
    cur = None
    for line in cfg_text.split("\n"):
        s = line.strip()
        if not s:
            continue
        if s.startswith("#"):
            cur = s[1:].strip().split()[0] if s[1:].strip() else ""
            sides.setdefault(cur, [])
            continue
        if cur is None:
            raise PinsError("the neighbour's pin order has entries before its first #side")
        sides[cur].append(s)
    if side is None:
        if len(sides) != 1:
            raise PinsError(f"the neighbour's pin order has sides {sorted(sides)}: name one (side=...)")
        side = next(iter(sides))
    if side not in sides:
        raise PinsError(f"the neighbour's pin order has no side #{side}")
    return sides[side]


def build(macro_ports, specs: list[str], def_text: str | None, prj: Path) -> tuple[str, dict[str, int]]:
    bits = [b for p in macro_ports for b in p.bits()]
    names = {p.name: p for p in macro_ports}
    out: list[str] = []
    counts: dict[str, int] = {}
    for spec in specs:
        side, _, how = spec.partition("=")
        if side not in EDGES or not how:
            raise PinsError(f"side spec {spec!r}: <N|S|E|W>=caravel|pads|mirror:FILE[...]")
        lines: list[str]
        if how == "caravel":
            if def_text is None:
                raise PinsError("caravel side: no template DEF (set CF_TEMPLATE or --def)")
            edge = edge_order(def_text, side)
            on_edge = set(edge)
            facing = [p for p in macro_ports if any(b in on_edge for b in p.bits())]
            missing = [b for p in facing for b in p.bits() if b not in on_edge]
            if missing:
                raise PinsError(f"not on the wrapper's {side} edge: {missing}")
            want = {b for p in facing for b in p.bits()}
            lines = [re.escape(n) for n in edge if n in want]
        elif how == "pads":
            need = ("io_in", "io_out", "io_oeb")
            if not all(n in names for n in need):
                raise PinsError("pads side: the macro has no io_in / io_out / io_oeb")
            w = names["io_in"].width
            lines = [re.escape(f"{n}[{i}]") for i in range(w) for n in need]
        elif how.startswith("mirror:"):
            parts = how[len("mirror:"):].split(":")
            f, opts = parts[0], dict(o.split("=", 1) for o in parts[1:])
            bad = set(opts) - {"side", "prefix", "virtual"}
            if bad:
                raise PinsError(f"mirror options {sorted(bad)}: side, prefix, virtual")
            fp = Path(f) if Path(f).is_absolute() else prj / f
            virtual = set(filter(None, opts.get("virtual", "").split(",")))
            pre = opts.get("prefix", "")
            lines = ["$1" if r in virtual else pre + r for r in read_side(fp.read_text(), opts.get("side"))]
        else:
            raise PinsError(f"side spec {spec!r}: unknown kind {how!r}")
        if out:
            out.append("")
        out += [f"#{side}"] + lines
        counts[side] = len(lines)
    regexes = [re.compile(l) for l in out if l and not l.startswith("#") and l != "$1"]
    loose = [b for b in bits if not any(r.fullmatch(b) for r in regexes)]
    if loose:
        raise PinsError(f"port bits on no side: {loose[:12]}{' ...' if len(loose) > 12 else ''}")
    return "\n".join(out) + "\n", counts


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="python -m kit.caravel.pins", description=__doc__.split("\n\n")[0])
    ap.add_argument("macro")
    ap.add_argument("--lib")
    ap.add_argument("--side", action="append", help="a side SPEC (repeat); default CF_PINS_<MACRO>")
    ap.add_argument("--rtl")
    ap.add_argument("--def", dest="deffile")
    ap.add_argument("--out")
    ap.add_argument("--stdout", action="store_true")
    ap.add_argument("--check", action="store_true", help="compare the pin order on disk, write nothing")
    ap.add_argument("--adopt", action="store_true", help="take over an existing pin order the kit did not write (once)")
    a = ap.parse_args(argv)
    try:
        cfg = cfenv.load(a.lib)
        lib = cfg["LIB"]
        specs = a.side or cfg.get(f"CF_PINS_{a.macro}", "").split()
        if not specs:
            raise PinsError(f"no sides: give --side or CF_PINS_{a.macro} in libs/{lib}/cf.env")
        rtl = Path(a.rtl) if a.rtl else cfenv.PRJ / "libs" / lib / a.macro / f"{a.macro}.sv"
        dpath = Path(a.deffile) if a.deffile else (cfenv.path(cfg, "CF_TEMPLATE") or Path("/nonexistent")) / WRAPPER_DEF
        def_text = dpath.read_text() if dpath.is_file() else None
        text, counts = build(rtl_ports(rtl.read_text(), a.macro), specs, def_text, cfenv.PRJ)
    except (cfenv.CfEnvError, PinsError, OSError, ValueError) as e:
        print(f"pins: {e}", file=sys.stderr)
        return 2
    if a.stdout:
        sys.stdout.write(text)
        return 0
    out = Path(a.out) if a.out else cfenv.path(cfg, f"CF_PINS_OUT_{a.macro}", f"flows/{a.macro}.pin_order.cfg")
    if a.check:
        from .gencheck import status
        ok, word = status(out, text)
        print(f"pins: {out}: {word}")
        return 0 if ok else 1
    from kit import owners          # kit-owned: no header (LibreLane reads # lines), the hash in .kit-hashes.json
    try:
        changed = owners.write_generated(out, text, GENERATOR, header=False, adopt=a.adopt)
    except Exception as e:          # owners.KitError
        print(f"pins: {e}", file=sys.stderr)
        return 1
    print(f"pins: {out}: {', '.join(f'{s} {n}' for s, n in counts.items())} entries"
          f" ({'written' if changed else 'unchanged'})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
