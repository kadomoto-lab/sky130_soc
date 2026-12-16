"""Seeds the RTL skeleton of a new Caravel design from kit/caravel/rtl/*.in (kit/derive.py new-soc calls it).

  python -m kit.caravel.skeleton --lib LIB --prefix P [--design NAME] [--id 0xCF3C0100] [--ram-words 256]

Writes, only where absent (kit/owners.py seed_once: design-owned from then on), libs/<lib>/<P>_<cell>/<P>_<cell>.sv
for pin_in, wb, ram, iomux and core, and libs/<lib>/pads.yaml. The skeleton is a small microcontroller: dig_cpu_rv32i,
the RAM as its own macro, the management core's Wishbone slave (RAM window, CTRL.RUN, mailbox, ID), a UART on
io[8..9] and 16 GPIO on io[21..36]. Intents, flows and testbenches are not generated (kit/caravel/README.md).
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

from . import cfenv

RTL = Path(__file__).resolve().parent / "rtl"
CELLS = ("pin_in", "wb", "ram", "iomux", "core")


def render(name: str, prefix: str, design: str, ident: int, ram_words: int) -> str:
    aw = ram_words.bit_length() - 1
    if 1 << aw != ram_words:
        raise ValueError("ram_words must be a power of two")
    t = (RTL / name).read_text()
    for k, v in {"@PREFIX@": prefix, "@DESIGN@": design, "@ID@": f"32'h{ident >> 16:04X}_{ident & 0xFFFF:04X}",
                 "@RAM_WORDS@": str(ram_words), "@RAM_AW_1@": str(aw - 1), "@RAM_AW@": str(aw)}.items():
        t = t.replace(k, v)
    left = sorted(set(re.findall(r"@[A-Z_0-9]+@", t)))
    if left:
        raise ValueError(f"{name}: placeholders left: {left}")
    return t


def files(lib: str, prefix: str, design: str, ident: int, ram_words: int) -> dict[Path, str]:
    base = cfenv.PRJ / "libs" / lib
    out = {base / f"{prefix}_{c}" / f"{prefix}_{c}.sv": render(f"{c}.sv.in", prefix, design, ident, ram_words)
           for c in CELLS}
    out[base / "pads.yaml"] = render("pads.yaml.in", prefix, design, ident, ram_words)
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="python -m kit.caravel.skeleton", description=__doc__.split("\n\n")[0])
    ap.add_argument("--lib", required=True)
    ap.add_argument("--prefix", required=True)
    ap.add_argument("--design")
    ap.add_argument("--id", default="0x00000100")
    ap.add_argument("--ram-words", type=int, default=256)
    a = ap.parse_args(argv)
    if not re.fullmatch(r"[a-z][a-z0-9_]*", a.prefix):
        print("skeleton: --prefix: lower case letters, digits, _", file=sys.stderr)
        return 2
    from kit import owners
    for p, text in files(a.lib, a.prefix, a.design or a.lib, int(a.id, 0), a.ram_words).items():
        p.parent.mkdir(parents=True, exist_ok=True)
        print(f"skeleton: {p.relative_to(cfenv.PRJ)}: {'seeded' if owners.seed_once(p, text) else 'exists, left as it is'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
