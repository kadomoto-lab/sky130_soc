"""Checks the hand-written pad RTL of a Caravel design against libs/<lib>/pads.yaml.

  python -m kit.caravel.check_pads [--lib LIB] [--iomux F] [--wrapper F] [--core F] [--user-defines F]
  python -m kit.caravel.check_pads --pads PADS.yaml [--iomux F] [--wrapper F] [--core F] [--user-defines F]

What it checks (each file from cf.env when not given). With --pads and no --lib, cf.env is not read: only the files
named are checked. A file named on the command line or set in cf.env must exist (else exit 2: a typo or a moved file
must not turn a part of the check off); a key that is unset falls back to its default location (iomux, core, wrapper)
and is skipped with a note when nothing is there; at least one file must be checked (else exit 2).
  iomux (CF_IOMUX)          per pad: an output pad has io_out = its signal and io_oeb = 0; an input pad keeps
                            io_oeb = 1 and its signal reads io_in; a bidirectional pad has io_out = <sig>_out (open
                            drain: 0), io_oeb = ~<sig>_oe and is read; caravel / management / analog pads are left
                            alone (io_out 0, io_oeb 1, not read)
  IO_IN_USED (CF_CORE)      the localparam equals the set of pads the iomux reads
  wrapper (CF_WRAPPER_V)    the core instance gets io_in[k] at bit k for every pad the iomux reads, and an undriven
                            wire (no assign) at every other bit; io_out / io_oeb connected whole
  user_defines (CF_USER_DEFINES)  USER_CONFIG_GPIO_<n>_INIT equal to pads.yaml's modes

It reads the coding style of today's cf_mcu_iomux.sv: io_out[N] / io_oeb[N] assignments in an always_comb block
(also inside `for (int i = 0; i < K; i++)` with index A + i), `assign x = io_in[N]` or io_in[a:b]. Something it cannot
read is reported as an error, not skipped. Exit status 0 = consistent, 1 = differences, 2 = cannot check.
"""
from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

from . import cfenv, pads as padsmod
from .vpp import strip_comments

N = padsmod.N_PADS


class CheckError(Exception):
    pass


@dataclass
class Mux:
    out: dict[int, str] = field(default_factory=dict)     # io_out[k] = expr
    oeb: dict[int, str] = field(default_factory=dict)     # io_oeb[k] = expr (default '1)
    reads: dict[int, list[str]] = field(default_factory=dict)   # io_in[k] -> signals assigned from it


def _norm(e: str) -> str:
    return re.sub(r"\s+", "", e)


def _const(e: str) -> str | None:
    e = _norm(e)
    m = re.fullmatch(r"(?:\d*'[bh])?([01])", e)
    return m.group(1) if m else None


def parse_iomux(text: str) -> Mux:
    src = strip_comments(text)
    mux = Mux()
    # defaults: io_out = '0, io_oeb = '1 (anything else as default is not this style)
    for m in re.finditer(r"\b(io_out|io_oeb)\s*=\s*([^;]+);", src):
        v = _norm(m.group(2))
        if m.group(1) == "io_out" and v not in ("'0", "38'b0", "'b0", "0"):
            raise CheckError(f"io_out default {v!r}: expected '0")
        if m.group(1) == "io_oeb" and v not in ("'1", "{38{1'b1}}"):
            raise CheckError(f"io_oeb default {v!r}: expected '1")
    body = src
    # for loops: expand  for (int i = 0; i < K; i++) begin ... end  (no nesting)
    loop = re.compile(r"for\s*\(\s*(?:int\s+|integer\s+|genvar\s+)?(\w+)\s*=\s*(\d+)\s*;\s*\1\s*<\s*(\d+)\s*;"
                      r"\s*\1\s*(?:\+\+|\+=\s*1|=\s*\1\s*\+\s*1)\s*\)\s*begin(.*?)\bend\b", re.S)

    def expand(m):
        var, a, b, inner = m.group(1), int(m.group(2)), int(m.group(3)), m.group(4)
        parts = []
        def index(k, v):
            e = re.sub(rf"\b{var}\b", str(v), k.group(1))
            if not re.fullmatch(r"[\d\s+\-*]+", e):
                raise CheckError(f"loop index [{k.group(1)}]: only {var} with + - * and numbers is read")
            return "[" + str(eval(e, {"__builtins__": {}})) + "]"      # digits and + - * only (checked)
        for v in range(a, b):
            parts.append(re.sub(rf"\[([^\]]*\b{var}\b[^\]]*)\]", lambda k: index(k, v), inner))
        return "\n".join(parts)
    body = loop.sub(expand, body)
    for m in re.finditer(r"\b(io_out|io_oeb)\s*\[\s*(\d+)\s*\]\s*=\s*([^;]+);", body):
        k = int(m.group(2))
        (mux.out if m.group(1) == "io_out" else mux.oeb)[k] = _norm(m.group(3))
    for m in re.finditer(r"\b(io_out|io_oeb)\s*\[\s*(\d+)\s*:\s*(\d+)\s*\]\s*=", body):
        raise CheckError(f"{m.group(0)}: slice assignment to {m.group(1)} is not read by check_pads (write per pad)")
    for m in re.finditer(r"\bassign\s+([\w\[\]: ]+?)\s*=\s*([^;]+);", body):
        lhs, rhs = _norm(m.group(1)), _norm(m.group(2))
        if "io_in" not in rhs:
            continue
        r = re.fullmatch(r"io_in\[(\d+)(?::(\d+))?\]", rhs)
        if not r:
            if lhs == "unused" or lhs.startswith("unused"):
                continue
            raise CheckError(f"assign {lhs} = {rhs}: expected io_in[k] or io_in[a:b]")
        hi = int(r.group(1))
        lo = int(r.group(2)) if r.group(2) else hi
        lo, hi = min(lo, hi), max(lo, hi)
        lb = re.fullmatch(r"(\w+)(?:\[(\d+)(?::(\d+))?\])?", lhs)
        base = lb.group(1)
        if hi == lo and not lb.group(2):
            mux.reads.setdefault(hi, []).append(base)
            continue
        off = int(lb.group(3) or lb.group(2) or 0) if lb.group(2) else 0
        for j, k in enumerate(range(lo, hi + 1)):
            mux.reads.setdefault(k, []).append(f"{base}[{off + j}]")
    return mux


def _names(sig: str, role: str, rtl: dict) -> set[str]:
    if role in rtl:
        return {_norm(rtl[role])}
    m = re.fullmatch(r"(\w+)\[(\d+)\]", sig)
    base, idx = (m.group(1), f"[{m.group(2)}]") if m else (sig, "")
    suf = {"out": ["", "_out", "_o"], "oe": ["_oe", "_oen"], "in": ["", "_in", "_i"]}[role]
    return {f"{base}{s}{idx}" for s in suf}


def check_iomux(p: padsmod.Pads, mux: Mux) -> list[str]:
    errs = []
    for pad in p.pads:
        k, d = pad.index, pad.direction
        out, oeb, reads = mux.out.get(k), mux.oeb.get(k, "1"), mux.reads.get(k, [])
        oeb_c = _const(oeb)
        here = f"io[{k}]" + (f" ({pad.sig}, {d})" if pad.sig else f" ({d})")
        if d in ("caravel", "management", "analog"):
            if out is not None and _const(out) != "0":
                errs.append(f"{here}: the iomux drives io_out = {out}")
            if oeb_c != "1":
                errs.append(f"{here}: io_oeb = {oeb}, expected 1 (not driven by the user project)")
            if reads:
                errs.append(f"{here}: io_in read into {reads}")
            continue
        want_out, want_oe, want_in = (_names(pad.sig, r, pad.rtl) for r in ("out", "oe", "in"))
        if d == "out":
            if out not in want_out:
                errs.append(f"{here}: io_out = {out or 'nothing'}, expected {sorted(want_out)[0]}")
            if oeb_c != "0":
                errs.append(f"{here}: io_oeb = {oeb}, expected 0 (output)")
            if reads:
                errs.append(f"{here}: an output pad whose io_in is read into {reads}")
        elif d == "in":
            if out is not None and _const(out) != "0":
                errs.append(f"{here}: an input pad with io_out = {out}")
            if oeb_c != "1":
                errs.append(f"{here}: io_oeb = {oeb}, expected 1 (input)")
            if not set(reads) & want_in:
                errs.append(f"{here}: io_in is read into {reads or 'nothing'}, expected {sorted(want_in)[0]}")
        else:   # bidir, open drain
            want_oeb = {f"~{n}" for n in want_oe}
            if d == "open drain":
                if out is not None and _const(out) != "0":
                    errs.append(f"{here}: an open-drain pad must keep io_out = 0, it has {out}")
            elif out not in want_out:
                errs.append(f"{here}: io_out = {out or 'nothing'}, expected {sorted(want_out)[0]}")
            if oeb not in want_oeb:
                errs.append(f"{here}: io_oeb = {oeb}, expected {sorted(want_oeb)[0]}")
            if not set(reads) & want_in:
                errs.append(f"{here}: io_in is read into {reads or 'nothing'}, expected {sorted(want_in)[0]}")
    return errs


def used_pads(p: padsmod.Pads) -> set[int]:
    return {x.index for x in p.pads if x.direction in ("in", "bidir", "open drain")}


def check_io_in_used(p: padsmod.Pads, core_text: str) -> list[str]:
    m = re.search(r"\bIO_IN_USED\s*=\s*(\d+)'([hbd])([0-9A-Fa-f_]+)", strip_comments(core_text))
    if not m:
        return ["core: no localparam IO_IN_USED = <n>'h... found"]
    val = int(m.group(3).replace("_", ""), {"h": 16, "b": 2, "d": 10}[m.group(2)])
    have = {i for i in range(N) if val >> i & 1}
    want = used_pads(p)
    errs = []
    if have != want:
        want_v = sum(1 << i for i in want)
        errs.append(f"core: IO_IN_USED = {m.group(1)}'{m.group(2)}{m.group(3)} has pads {sorted(have)}; pads.yaml reads "
                    f"{sorted(want)} (38'h{want_v:010X}): extra {sorted(have - want)}, missing {sorted(want - have)}")
    return errs


def _concat_bits(expr: str, widths: dict[str, int]) -> list[str]:
    """MSB-first list of the bits of a concatenation (io_in[k], or '<wire>[j]' for other nets)."""
    e = _norm(expr)
    if e.startswith("{") and e.endswith("}"):
        items = e[1:-1].split(",")
    else:
        items = [e]
    bits: list[str] = []
    for it in items:
        m = re.fullmatch(r"(\w+)(?:\[(\d+)(?::(\d+))?\])?", it)
        if not m:
            raise CheckError(f"cannot read {it!r} in a port connection")
        name = m.group(1)
        if m.group(2) is None:
            w = widths.get(name, 1)
            bits += [f"{name}[{j}]" for j in range(w - 1, -1, -1)] if w > 1 else [name]
        else:
            hi = int(m.group(2))
            lo = int(m.group(3)) if m.group(3) else hi
            step = -1 if hi >= lo else 1
            bits += [f"{name}[{j}]" for j in range(hi, lo + step, step)]
    return bits


def check_wrapper(p: padsmod.Pads, text: str) -> list[str]:
    src = strip_comments(text)
    widths: dict[str, int] = {}
    for m in re.finditer(r"\bwire\s*(?:\[\s*(\d+)\s*:\s*(\d+)\s*\])?\s*([\w\s,]+);", src):
        w = abs(int(m.group(1)) - int(m.group(2))) + 1 if m.group(1) else 1
        for n in m.group(3).split(","):
            if n.strip():
                widths[n.strip()] = w
    driven = set()
    for m in re.finditer(r"\bassign\s+(\w+)", src):
        driven.add(m.group(1))
    errs = []
    insts = list(re.finditer(r"\.io_in\s*\(", src))
    if not insts:
        return ["wrapper: no instance with an io_in connection"]
    want = used_pads(p)
    for m in insts:
        depth, k = 1, m.end()
        while depth:
            depth += {"(": 1, ")": -1}.get(src[k], 0)
            k += 1
        bits = _concat_bits(src[m.end():k - 1], widths)
        if len(bits) != N:
            errs.append(f"wrapper: the io_in connection has {len(bits)} bits, expected {N}")
            continue
        for pos, b in enumerate(bits):
            idx = N - 1 - pos
            if idx in want:
                if b != f"io_in[{idx}]":
                    errs.append(f"wrapper: core io_in[{idx}] ({p.pads[idx].sig}) is connected to {b}, expected io_in[{idx}]")
            else:
                if b.startswith("io_in["):
                    errs.append(f"wrapper: core io_in[{idx}] (unused pad, {p.pads[idx].direction}) is connected to {b}: "
                                f"leave it on an undriven wire (a long net gets a repeater whose gate floats: cf-precheck OEB)")
                elif b.split("[")[0] in driven:
                    errs.append(f"wrapper: core io_in[{idx}] is on {b}, which an assign drives (no assign in the wrapper)")
    for port in ("io_out", "io_oeb"):
        mm = re.search(rf"\.{port}\s*\(\s*([^)]*?)\s*\)", src)
        if not mm:
            errs.append(f"wrapper: {port} is not connected")
        elif _norm(mm.group(1)) not in (port, f"{port}[37:0]", f"{port}[`MPRJ_IO_PADS-1:0]"):
            errs.append(f"wrapper: {port} connected to {mm.group(1)}, expected the whole {port}")
    return errs


def check_user_defines(p: padsmod.Pads, text: str) -> list[str]:
    have = {int(m.group(1)): m.group(2) for m in
            re.finditer(r"`define\s+USER_CONFIG_GPIO_(\d+)_INIT\s+`GPIO_MODE_(\w+)", text)}
    errs = []
    for pad in p.pads:
        if pad.kind == "caravel":
            if pad.index in have:
                errs.append(f"user_defines: GPIO_{pad.index} is fixed by Caravel and must not be listed")
            continue
        if have.get(pad.index) != pad.mode:
            errs.append(f"user_defines: GPIO_{pad.index} is {have.get(pad.index)}, pads.yaml says {pad.mode}")
    return errs


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="python -m kit.caravel.check_pads", description=__doc__.split("\n\n")[0])
    ap.add_argument("--lib")
    ap.add_argument("--pads")
    ap.add_argument("--iomux")
    ap.add_argument("--wrapper")
    ap.add_argument("--core")
    ap.add_argument("--user-defines")
    a = ap.parse_args(argv)
    try:
        # --pads without --lib: only the files named (no other library's cf.env is mixed in)
        cfg = {} if a.pads and not a.lib else cfenv.load(a.lib)
        p = padsmod.load(Path(a.pads) if a.pads else padsmod.pads_path(cfg))
    except (cfenv.CfEnvError, padsmod.PadsError, OSError) as e:
        print(f"check_pads: {e}", file=sys.stderr)
        return 2
    lib = cfg.get("LIB", "")
    try:
        given = cfenv.load(a.lib, with_defaults=False) if cfg else {}     # the keys cf.env itself sets
    except cfenv.CfEnvError as e:
        print(f"check_pads: {e}", file=sys.stderr)
        return 2

    def pick(arg, key, rel=None):
        """(path, required): a path given or configured must exist; a default location may be empty."""
        if arg:
            return Path(arg), True
        if not cfg:
            return None, False
        if given.get(key):
            return cfenv.path(given, key), True
        return cfenv.path(cfg, key, rel), False

    files = {
        "iomux": pick(a.iomux, "CF_IOMUX", f"libs/{lib}/{p.prefix}_iomux/{p.prefix}_iomux.sv"),
        "core": pick(a.core, "CF_CORE", f"libs/{lib}/{p.prefix}_core/{p.prefix}_core.sv"),
        "wrapper": pick(a.wrapper, "CF_WRAPPER_V"),
        "user_defines": pick(a.user_defines, "CF_USER_DEFINES"),
    }
    missing = [f"{name}: {f} does not exist" for name, (f, req) in files.items() if req and not f.is_file()]
    if missing:
        for m in missing:
            print(f"check_pads: cannot check: {m}", file=sys.stderr)
        return 2
    errs: list[str] = []
    checked = 0
    try:
        for name, (f, _req) in files.items():
            if f is None or not f.is_file():
                print(f"check_pads: {name}: {f or 'not configured'} not found, skipped")
                continue
            checked += 1
            t = f.read_text()
            if name == "iomux":
                errs += check_iomux(p, parse_iomux(t))
            elif name == "core":
                errs += check_io_in_used(p, t)
            elif name == "wrapper":
                errs += check_wrapper(p, t)
            else:
                errs += check_user_defines(p, t)
            print(f"check_pads: {name}: {f} read")
    except CheckError as e:
        print(f"check_pads: cannot check: {e}", file=sys.stderr)
        return 2
    if not checked:
        print("check_pads: cannot check: no file to check (name them, or set CF_IOMUX / CF_CORE / CF_WRAPPER_V / "
              "CF_USER_DEFINES in cf.env)", file=sys.stderr)
        return 2
    for e in errs:
        print(f"  FAIL {e}")
    print(f"check_pads: {'OK, consistent with ' + p.source if not errs else f'{len(errs)} difference(s)'}")
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main())
