"""pads.yaml -> the pure pad-table copies of a Caravel design.

One table, libs/<lib>/pads.yaml, gives every user pad io[0..37] its signal, power-on mode and board requirement.
This module writes the files that are only copies of that table:

  user_defines.v        verilog/rtl/user_defines.v of the caravel_user_project tree (USER_CONFIG_GPIO_<n>_INIT),
                        given to the #53 export as `user_defines`                                       (CF_USER_DEFINES)
  loader pad header     <prefix>_pads.h: <prefix>_pads_setup() sets reg_mprj_io_<n> of every user pad the
                        management-core loader configures (it then applies them with reg_mprj_xfer)     (CF_PADS_HEADER)
  tb pad model          the board of a user_project_wrapper testbench: io_in = io_out where io_oeb = 0, else the
                        board's level (pull-ups, tb loopbacks); kit/fw/build.py puts it for @TB_PADS@   (CF_TB_PADS)
  datasheet table       a Markdown pin table for the library README                                     (CF_DATASHEET)

The pin mux RTL (iomux.sv) and user_project_wrapper.v stay hand-written; kit/caravel/check_pads.py checks them
against the same table.

pads.yaml:

  design: cf_rv32_mcu           # the tapeout name (comments only)
  prefix: cf_mcu                # cell prefix: <prefix>_pads_setup(), <PREFIX>_PADS_H
  pads:                         # keys: a pad index or a range "a..b"; {i} in a value is the pad index
    "0..4": caravel             # fixed by Caravel (JTAG, housekeeping SPI): not in user_defines.v
    5: {mode: MGMT_STD_INPUT_NOPULL, note: management UART rx}     # a management pad (no sig)
    8: {sig: uart_txd, mode: USER_STD_OUTPUT}
    9: {sig: uart_rxd, mode: USER_STD_INPUT_NOPULL, board: pull-up}
    15: {sig: i2c_scl, mode: USER_STD_BIDIRECTIONAL, open_drain: true, board: pull-up, note: "open drain, board pull-up"}
    "21..28": {sig: "gpio[{i-21}]", mode: USER_STD_BIDIRECTIONAL}
    "29..36": {sig: "gpio[{i-21}]", mode: USER_STD_BIDIRECTIONAL, tb: "loop {i-8}"}
    37: {sig: ext_irq, mode: USER_STD_INPUT_NOPULL, board: pull-down}

Pad fields: sig (the RTL signal; a user pad has one), mode (a Caravel GPIO_MODE_* without the prefix), note (text
for the user_defines.v comment and the datasheet), board (pull-up | pull-down | either: what the board must give an
input), open_drain (true: the pad drives only low, through io_oeb), tb (the testbench board: 0, 1 or "loop <k>",
default from board: pull-up 1, otherwise 0), rtl ({out, oe, in}: the iomux signal names when they do not follow
<sig> / <base>_out / <base>_oe / <base>_in; check_pads.py reads it). A pad that is not listed is an error.

  python -m kit.caravel.pads [--lib LIB] [--check] [--stdout user_defines|header|tb|datasheet]
    writes every output whose cf.env key is set (kit-owned, hash-guarded: kit/owners.py); --check only reports
    whether the files on disk are what pads.yaml gives (exit 1 if not).
"""
from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

from . import cfenv

N_PADS = 38
FIRST_CONFIGURABLE = 5           # io[0..4] are fixed by Caravel; user_defines.v starts at GPIO_5
GENERATOR = "kit.caravel.pads from pads.yaml"

# Caravel's GPIO mode encodings (caravel_user_project verilog/rtl/user_defines.v)
MODES = {
    "MGMT_STD_INPUT_NOPULL": "13'h0403",
    "MGMT_STD_INPUT_PULLDOWN": "13'h0c01",
    "MGMT_STD_INPUT_PULLUP": "13'h0801",
    "MGMT_STD_OUTPUT": "13'h1809",
    "MGMT_STD_BIDIRECTIONAL": "13'h1801",
    "MGMT_STD_ANALOG": "13'h000b",
    "USER_STD_INPUT_NOPULL": "13'h0402",
    "USER_STD_INPUT_PULLDOWN": "13'h0c00",
    "USER_STD_INPUT_PULLUP": "13'h0800",
    "USER_STD_OUTPUT": "13'h1808",
    "USER_STD_BIDIRECTIONAL": "13'h1800",
    "USER_STD_OUT_MONITORED": "13'h1802",
    "USER_STD_ANALOG": "13'h000a",
}
PAD_KEYS = {"sig", "mode", "note", "board", "open_drain", "tb", "rtl"}
BOARD = {"pull-up", "pull-down", "either"}


class PadsError(Exception):
    pass


@dataclass
class Pad:
    index: int
    kind: str                     # caravel | mgmt | user
    sig: str | None = None
    mode: str | None = None
    note: str | None = None
    board: str | None = None
    open_drain: bool = False
    tb: str | None = None         # "0" | "1" | "loop <k>"
    rtl: dict = field(default_factory=dict)

    @property
    def direction(self) -> str:
        m = self.mode or ""
        if self.kind == "caravel":
            return "caravel"
        if self.kind == "mgmt":
            return "management"
        if "ANALOG" in m:
            return "analog"
        if "BIDIRECTIONAL" in m:
            return "open drain" if self.open_drain else "bidir"
        if "OUTPUT" in m or "OUT_MONITORED" in m:
            return "out"
        return "in"

    @property
    def tb_level(self) -> str:
        if self.tb is not None:
            return self.tb
        return "1" if self.board == "pull-up" else "0"


@dataclass
class Pads:
    design: str
    prefix: str
    pads: list[Pad]
    source: str = "pads.yaml"

    def user(self) -> list[Pad]:
        return [p for p in self.pads if p.kind == "user"]


def _expand(key) -> list[int]:
    if isinstance(key, int):
        return [key]
    m = re.fullmatch(r"\s*(\d+)\s*(?:\.\.\s*(\d+)\s*)?", str(key))
    if not m:
        raise PadsError(f"pad key {key!r}: a pad index or a range a..b")
    a, b = int(m.group(1)), int(m.group(2) or m.group(1))
    if b < a:
        raise PadsError(f"pad range {key!r} runs backwards")
    return list(range(a, b + 1))


def _subst(value, i: int):
    if not isinstance(value, str):
        return value

    def rep(m):
        expr = m.group(1).replace("i", str(i))
        if not re.fullmatch(r"[\d\s+\-*]+", expr):
            raise PadsError(f"{{{m.group(1)}}}: only i, digits, + - * are allowed")
        return str(eval(expr, {"__builtins__": {}}))       # checked above: digits and + - * only
    return re.sub(r"\{([^{}]+)\}", rep, value)


def parse(data: dict, source: str = "pads.yaml") -> Pads:
    if not isinstance(data, dict):
        raise PadsError(f"{source}: a mapping with design, prefix, pads")
    unknown = set(data) - {"design", "prefix", "pads"}
    if unknown:
        raise PadsError(f"{source}: unknown keys {sorted(unknown)}")
    prefix = data.get("prefix")
    if not prefix or not re.fullmatch(r"[a-z][a-z0-9_]*", str(prefix)):
        raise PadsError(f"{source}: prefix (lower case, the cell prefix) is required")
    table = data.get("pads") or {}
    seen: dict[int, Pad] = {}
    for key, val in table.items():
        for i in _expand(key):
            if not 0 <= i < N_PADS:
                raise PadsError(f"{source}: io[{i}] does not exist (0..{N_PADS - 1})")
            if i in seen:
                raise PadsError(f"{source}: io[{i}] is listed twice")
            seen[i] = _pad(i, val, source)
    missing = [i for i in range(N_PADS) if i not in seen]
    if missing:
        raise PadsError(f"{source}: pads not listed: {missing} (list every pad; 'caravel' for io[0..4])")
    pads = [seen[i] for i in range(N_PADS)]
    sigs = [p.sig for p in pads if p.sig]
    dup = sorted({s for s in sigs if sigs.count(s) > 1})
    if dup:
        raise PadsError(f"{source}: a signal on more than one pad: {dup}")
    for p in pads:
        if p.tb and p.tb.startswith("loop"):
            k = int(p.tb.split()[1])
            if not 0 <= k < N_PADS or pads[k].direction not in ("out", "bidir"):
                raise PadsError(f"{source}: io[{p.index}] tb loop from io[{k}], which the design does not drive")
    return Pads(str(data.get("design") or prefix), str(prefix), pads, source)


def _pad(i: int, val, source: str) -> Pad:
    where = f"{source}: io[{i}]"
    if val == "caravel":
        if i >= FIRST_CONFIGURABLE:
            raise PadsError(f"{where}: only io[0..4] are fixed by Caravel")
        return Pad(i, "caravel")
    if i < FIRST_CONFIGURABLE:
        raise PadsError(f"{where}: io[0..4] are fixed by Caravel (JTAG, housekeeping SPI): write 'caravel'")
    if not isinstance(val, dict):
        raise PadsError(f"{where}: a mapping (sig, mode, ...) or 'caravel'")
    unknown = set(val) - PAD_KEYS
    if unknown:
        raise PadsError(f"{where}: unknown keys {sorted(unknown)}")
    v = {k: _subst(x, i) for k, x in val.items()}
    mode = v.get("mode")
    if mode not in MODES:
        raise PadsError(f"{where}: mode {mode!r} is none of {sorted(MODES)}")
    kind = "mgmt" if mode.startswith("MGMT_") else "user"
    sig = v.get("sig")
    if kind == "user" and not sig:
        raise PadsError(f"{where}: a user pad needs sig")
    if kind == "mgmt" and sig:
        raise PadsError(f"{where}: a management pad has no user signal (sig)")
    if sig and not re.fullmatch(r"[A-Za-z_]\w*(\[\d+\])?", sig):
        raise PadsError(f"{where}: sig {sig!r}: name or name[k]")
    board = v.get("board")
    if board is not None and board not in BOARD:
        raise PadsError(f"{where}: board {board!r} is none of {sorted(BOARD)}")
    od = bool(v.get("open_drain", False))
    if od and "BIDIRECTIONAL" not in mode:
        raise PadsError(f"{where}: open_drain needs a BIDIRECTIONAL mode")
    tb = v.get("tb")
    if tb is not None:
        tb = str(tb)
        if not re.fullmatch(r"[01]|loop \d+", tb):
            raise PadsError(f"{where}: tb {tb!r}: 0, 1 or 'loop <pad>'")
    rtl = v.get("rtl") or {}
    if not isinstance(rtl, dict) or set(rtl) - {"out", "oe", "in"}:
        raise PadsError(f"{where}: rtl takes out, oe, in")
    return Pad(i, kind, sig, mode, v.get("note"), board, od, tb, {k: _subst(x, i) for k, x in rtl.items()})


def load(path: Path) -> Pads:
    import yaml
    return parse(yaml.safe_load(path.read_text()) or {}, path.name)


# ---------------------------------------------------------------------------------------------------- renderers

def _comment(p: Pad) -> str:
    text = p.sig or ""
    if p.note:
        text = f"{text} ({p.note})" if text else p.note
    return text


def user_defines(pads: Pads) -> str:
    """verilog/rtl/user_defines.v: the mode table of the caravel_user_project template, then one
    USER_CONFIG_GPIO_<n>_INIT per configurable pad."""
    out = [f"// user_defines.v of {pads.design} (verilog/rtl/user_defines.v of the caravel_user_project tree): the",
           f"// power-on modes of the user pads from {pads.source}. io[0..4] are fixed by Caravel (JTAG / housekeeping",
           "// SPI) and not listed.",
           "`default_nettype none",
           "`ifndef __USER_DEFINES_H",
           "`define __USER_DEFINES_H",
           "`define GPIO_MODE_INVALID".ljust(43) + "13'hXXXX"]
    for name, val in MODES.items():
        out.append(f"`define GPIO_MODE_{name}".ljust(43) + val)
    for p in pads.pads:
        if p.kind == "caravel":
            continue
        line = f"`define USER_CONFIG_GPIO_{p.index}_INIT".ljust(33) + f"`GPIO_MODE_{p.mode}"
        c = _comment(p)
        out.append((line.ljust(69) + f"// {c}") if c else line)
    out.append("`endif // __USER_DEFINES_H")
    return "\n".join(out) + "\n"


def pads_header(pads: Pads) -> str:
    """The loader's pad set-up: reg_mprj_io_<n> = GPIO_MODE_<mode> for every user pad (the management pads keep the
    modes the management core gives them). Uses defs.h of mgmt_core_wrapper (include it first)."""
    guard = f"{pads.prefix.upper()}_PADS_H"
    out = [f"/* {pads.prefix}_pads.h: the user-pad power-on modes of {pads.design} for the management-core loader,",
           f" * from {pads.source} (the same modes as user_defines.v). Include after <defs.h>; call",
           f" * {pads.prefix}_pads_setup(), then apply them with reg_mprj_xfer = 1. */",
           f"#ifndef {guard}", f"#define {guard}", "",
           f"static inline void {pads.prefix}_pads_setup(void)", "{"]
    for p in pads.user():
        stmt = f"    reg_mprj_io_{p.index} = GPIO_MODE_{p.mode};".ljust(56)
        out.append(f"{stmt}/* {_comment(p)} */")
    out += ["}", "", f"#endif /* {guard} */"]
    return "\n".join(out) + "\n"


def _runs(pads: Pads, pred) -> list[tuple[int, int]]:
    """Contiguous runs of pad indices for which pred(pad) holds, low to high."""
    runs, start = [], None
    for p in pads.pads + [None]:
        ok = p is not None and pred(p)
        if ok and start is None:
            start = p.index
        if not ok and start is not None:
            runs.append((start, (p.index if p else N_PADS) - 1))
            start = None
    return runs


def _sl(a: int, b: int) -> str:
    return f"[{a}]" if a == b else f"[{b}:{a}]"


def tb_pads(pads: Pads) -> str:
    """The testbench board of user_project_wrapper's pads (SystemVerilog, inside the tb module; needs io_out,
    io_oeb as wires and io_in as the wrapper's input): ext holds the board's level of each pad, a pad the design
    drives (io_oeb = 0) reads back its own io_out."""
    out = [f"  // ------------------------------------------------------------ board / pads ({pads.source})",
           "  logic [37:0] ext;", "  always_comb begin", "    ext = '0;"]
    ones = _runs(pads, lambda p: p.kind == "user" and p.tb_level == "1")
    for a, b in ones:
        sigs = ", ".join(pads.pads[i].sig for i in range(a, b + 1))
        why = sorted({pads.pads[i].board or "tb" for i in range(a, b + 1)})
        out.append(f"    ext{_sl(a, b)}".ljust(15) + f"= {b - a + 1}'b{'1' * (b - a + 1)};".ljust(36)
                   + f"// {sigs}: {', '.join(why)}")
    # loopbacks, merged where both ends are contiguous
    loops = [(p.index, int(p.tb.split()[1])) for p in pads.pads if p.tb and p.tb.startswith("loop")]
    groups: list[list[tuple[int, int]]] = []
    for d, s in loops:
        if groups and groups[-1][-1][0] == d - 1 and groups[-1][-1][1] == s - 1:
            groups[-1].append((d, s))
        else:
            groups.append([(d, s)])
    for g in groups:
        (d0, s0), (d1, s1) = g[0], g[-1]
        ds, ss = _sl(d0, d1), _sl(s0, s1)
        what = f"{_span(pads, d0, d1)} <- {_span(pads, s0, s1)}"
        out.append(f"    ext{ds}".ljust(15) + f"= io_out{ss} & ~io_oeb{ss};".ljust(36) + f"// {what} (tb loopback)")
    out += ["  end", "  assign io_in = (io_out & ~io_oeb) | (ext & io_oeb);"]
    return "\n".join(out) + "\n"


def _base(sig: str) -> tuple[str, int | None]:
    m = re.fullmatch(r"(\w+)\[(\d+)\]", sig)
    return (m.group(1), int(m.group(2))) if m else (sig, None)


def _span(pads: Pads, a: int, b: int) -> str:
    """The signals of pads a..b: gpio[15:8] for one bus, else the names."""
    if a == b:
        return pads.pads[a].sig
    (ba, ka), (bb, kb) = _base(pads.pads[a].sig), _base(pads.pads[b].sig)
    if ba == bb and ka is not None and kb is not None:
        return f"{ba}[{kb}:{ka}]"
    return ", ".join(pads.pads[i].sig for i in range(a, b + 1))


def datasheet(pads: Pads) -> str:
    """A Markdown table of the pads, contiguous pads with the same bus, mode and board merged into one row."""
    rows: list[list] = []
    for p in pads.pads:
        base, k = _base(p.sig) if p.sig else (None, None)
        key = (p.kind, base if k is not None else p.sig, p.mode, p.board, p.open_drain, p.note)
        if rows and rows[-1][0] == key and p.kind != "mgmt" and (
                p.kind == "caravel" or (k is not None and rows[-1][3] is not None and rows[-1][3] == k - 1)):
            rows[-1][2], rows[-1][3] = p.index, k
            continue
        rows.append([key, p.index, p.index, k, p])
    out = ["| Pad | Signal | Dir | Power-on mode | Board |", "|---|---|---|---|---|"]
    for key, a, b, k_last, p in rows:
        pad = f"`io[{a}]`" if a == b else f"`io[{a}..{b}]`"
        if p.kind == "caravel":
            sig = "Caravel (JTAG, housekeeping SPI)"
        elif p.kind == "mgmt":
            sig = f"management core{f' ({p.note})' if p.note else ''}"
        else:
            base, k0 = _base(p.sig)
            sig = f"`{p.sig}`" if a == b or k0 is None else f"`{base}[{k0}..{k_last}]`"
            if p.note:
                sig += f" ({p.note})"
        mode = f"`{p.mode}`" if p.mode else "-"
        board = {"pull-up": "pull-up needed", "pull-down": "pull-down needed",
                 "either": "a pull either way"}.get(p.board or "", "-")
        out.append(f"| {pad} | {sig} | {p.direction} | {mode} | {board} |")
    return "\n".join(out) + "\n"


RENDER = {"user_defines": (user_defines, "CF_USER_DEFINES"), "header": (pads_header, "CF_PADS_HEADER"),
          "tb": (tb_pads, "CF_TB_PADS"), "datasheet": (datasheet, "CF_DATASHEET")}


def pads_path(cfg: dict) -> Path:
    return cfenv.path(cfg, "CF_PADS", f"libs/{cfg['LIB']}/pads.yaml")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="python -m kit.caravel.pads", description=__doc__.split("\n\n")[0])
    ap.add_argument("--lib")
    ap.add_argument("--pads", help="pads.yaml (default CF_PADS, else libs/<lib>/pads.yaml)")
    ap.add_argument("--stdout", choices=sorted(RENDER), help="print one output instead of writing files")
    ap.add_argument("--check", action="store_true", help="only compare the files on disk with pads.yaml")
    ap.add_argument("--adopt", action="store_true", help="take over files that exist but are not kit-owned yet "
                    "(the legacy outputs, once, at migration)")
    a = ap.parse_args(argv)
    try:
        cfg = cfenv.load(a.lib) if not (a.pads and a.stdout) else {}
        pads = load(Path(a.pads) if a.pads else pads_path(cfg))
    except (cfenv.CfEnvError, PadsError, OSError) as e:
        print(f"pads: {e}", file=sys.stderr)
        return 2
    if a.stdout:
        sys.stdout.write(RENDER[a.stdout][0](pads))
        return 0
    from kit import owners          # kit core (T1): hash-guarded writes of kit-owned files
    bad = 0
    for name, (fn, key) in RENDER.items():
        p = cfenv.path(cfg, key)
        if p is None:
            print(f"pads: {name}: {key} not set in cf.env, skipped")
            continue
        text = fn(pads)
        if a.check:
            from .gencheck import status
            ok, word = status(p, text)
            print(f"pads: {name}: {p.relative_to(cfenv.PRJ) if p.is_relative_to(cfenv.PRJ) else p}: "
                  f"{word}{'' if ok else ' from pads.yaml (run python -m kit.caravel.pads)'}")
            bad += not ok
            continue
        p.parent.mkdir(parents=True, exist_ok=True)
        try:
            owners.write_generated(p, text, GENERATOR, adopt=a.adopt)
        except Exception as e:      # owners.KitError: the file was edited since the kit wrote it
            print(f"pads: {name}: {e}", file=sys.stderr)
            bad += 1
            continue
        print(f"pads: wrote {p}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
