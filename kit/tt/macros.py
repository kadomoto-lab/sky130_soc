"""Macros of a tile: LibreLane-hardened cells (a glue under the TT pin row, a re-hardened package cell).

A macro entry in tile.yaml (`macros:`) is one of
- `rtl: <file>`: RTL in the library (the glue template below seeds it once);
- `from: <package lib>/<cell>` with `params` (and a new `cell` name): the package RTL copied under the new name;
- `source: schematic`: a standard-cell schematic in the library (the SAR's glue), hardened without synthesis.

For each macro the kit writes (kit-owned, hash-guarded):
- `flows/<flow>.pins.cfg`: the N edge on the TT pins (from Undine's template: the pins the macro carries, `$N` virtual
  slots for the TT pins it skips, one spare slot), then the core-facing sides as listed;
- the kit's marked blocks of `flows/<flow>.yaml` (head: target, top, clock, die and the TT tile rules RT_MAX_LAYER met4 /
  FP_PDN_MULTILAYER false; pins: the met4 IO layers, the pin order file, DIODE_ON_PORTS in; sdc: the SDC as dir::).
  The rest of the flow file is the design's: seeded once with defaults, then never touched.
"""
from __future__ import annotations

import hashlib
import re
from pathlib import Path

import yaml

from kit import params as P
from kit.params import KitError
from kit.tt import pins as tp

MARK_OPEN = "# >>> kit.tt "
MARK_CLOSE = "# <<< kit.tt "
TEMPLATE = Path(__file__).with_name("glue_template.sv")


# ------------------------------------------------------------------------------------------------ pins.cfg


def _style(name: str, style: str) -> str:
    """A port name as pins.cfg matches it: regex style escapes the brackets (RTL ports, uo_out\\[7\\]); plain style
    drops them (the bit-blasted ports of a schematic macro, uo_out7)."""
    m = re.fullmatch(r"([A-Za-z_][A-Za-z0-9_]*)\[(\d+)\]", name)
    if not m:
        return name
    return f"{m.group(1)}\\[{m.group(2)}\\]" if style == "regex" else f"{m.group(1)}{m.group(2)}"


def _side_items(items: list, style: str, where: str) -> list[str]:
    """Side entries -> pins.cfg lines: names (bus ranges expanded), "$N" virtual slots, {every: k, pins: [...]}
    (each pin followed by k-1 virtual slots); consecutive virtual slots merge into one $N."""
    out: list = []
    def virt(n):
        if n <= 0:
            return
        if out and isinstance(out[-1], int):
            out[-1] += n
        else:
            out.append(n)
    for it in items:
        if isinstance(it, str) and re.fullmatch(r"\$\d+", it.strip()):
            virt(int(it.strip()[1:]))
        elif isinstance(it, str):
            out += [_style(n, style) for n in P.expand_bus(it)]
        elif isinstance(it, dict) and set(it) <= {"every", "pins"} and isinstance(it.get("every"), int) and it["every"] >= 1:
            for x in it.get("pins") or []:
                for n in P.expand_bus(str(x)):
                    out.append(_style(n, style))
                    virt(it["every"] - 1)
        else:
            raise KitError(f"{where}: {it!r}: a pin name, a bus name[a:b], '$N' or {{every: k, pins: [...]}}")
    return [f"${x}" if isinstance(x, int) else x for x in out]


def _num(v: float) -> str:
    return f"{v:g}"


def pins_cfg(tile: P.Tile, macro: P.Macro) -> str:
    """flows/<flow>.pins.cfg of the macro (no comments: LibreLane reads '#' lines as sides, #49 refuses them)."""
    lines: list[str] = []
    edge = tp.n_edge(tile, macro)
    if edge:
        if "N" in macro.sides:
            raise KitError(f"macro {macro.cell}: tt_pins put it under the TT pin row, so its N edge is the TT pins; "
                           "move sides.N to S / E / W")
        if edge["span"] > edge["slots"]:
            raise KitError(f"macro {macro.cell}: its N edge has {edge['slots']} slots on the {edge['pitch']} um TT pitch, "
                           f"but the TT pins it carries span {edge['span']}: widen the die to at least "
                           f"{tp.first_slot_um() + (edge['span'] - 1) * edge['pitch'] + tp.first_slot_um():.2f} um")
        if edge["span"] == edge["slots"]:
            raise KitError(f"macro {macro.cell}: the TT pins fill all {edge['slots']} slots of its N edge; LibreLane's "
                           "io_place asserts then: widen the die by one TT pitch so one slot stays spare")
        lines += ["#N", f"@min_distance={_num(edge['pitch'])}"]
        prev = None
        for name, i in zip(edge["pins"], edge["index"]):
            if prev is not None and i - prev > 1:
                lines.append(f"${i - prev - 1}")
            lines.append(_style(name, macro.pin_style))
            prev = i
    for side, spec in macro.sides.items():
        lines.append(f"#{side}")
        if spec.get("min_distance"):
            lines.append(f"@min_distance={_num(spec['min_distance'])}")
        lines += _side_items(spec["pins"], macro.pin_style, f"macro {macro.cell} sides.{side}")
    return "\n".join(lines) + "\n"


# ------------------------------------------------------------------------------------------- flow marked blocks


def _rel_project(tile: P.Tile, rel_lib: str) -> str:
    """A tile.yaml path (relative to the library folder) as a project-relative path; refused outside the project."""
    p = (tile.lib_dir / rel_lib).resolve()
    try:
        return p.relative_to(tile.project_dir.resolve()).as_posix()
    except ValueError:
        raise KitError(f"{rel_lib}: outside the project") from None


def flow_blocks(tile: P.Tile, macro: P.Macro) -> dict[str, list[str]]:
    """The kit's blocks of flows/<flow>.yaml: {head, pins, sdc}, each a list of lines (without the markers)."""
    if macro.clock.get("port", "none") == "none":
        clock = "clock: {port: none}"
    else:
        clock = f"clock: {{port: {macro.clock['port']}, period_ns: {float(macro.clock['period_ns'])!r}}}"
    top_lib = tile.lib
    head = ["target: librelane", f"top: {{lib: {top_lib}, cell: {macro.cell}}}"]
    if macro.kind == "schematic":
        head.append("source: schematic")
    head += [clock, f"floorplan: {{die_area_um: [0, 0, {_num(macro.die[0])}, {_num(macro.die[1])}]}}", "variables:",
             "  RT_MAX_LAYER: met4", "  FP_PDN_MULTILAYER: false"]
    pins = ["  FP_IO_VLAYER: met4", "  FP_IO_HLAYER: met3", "  FP_IO_VLENGTH: 2",
            f"  IO_PIN_ORDER_CFG: dir::../../flows/{macro.flow}.pins.cfg", "  DIODE_ON_PORTS: in"]
    out = {"head": head, "pins": pins}
    if macro.sdc:
        rel = _rel_project(tile, macro.sdc)
        out["sdc"] = [f"  PNR_SDC_FILE: dir::../../{rel}", f"  SIGNOFF_SDC_FILE: dir::../../{rel}"]
    return out


def _sha(lines: list[str]) -> str:
    return hashlib.sha256("\n".join(lines).encode()).hexdigest()[:16]


def _indent(block: str) -> str:
    return "" if block == "head" else "  "


def marker_open(tile: P.Tile, block: str, lines: list[str]) -> str:
    rel = f"libs/{tile.lib}/tile.yaml"
    return (f"{_indent(block)}{MARK_OPEN}{block} (generated by kit.tt gen from {rel}: edit tile.yaml, not this "
            f"block) sha256:{_sha(lines)}")


def marker_close(block: str) -> str:
    return f"{_indent(block)}{MARK_CLOSE}{block}"


def find_blocks(text: str) -> dict[str, tuple[int, int, str | None]]:
    """{block: (first line after the open marker, close marker line, recorded sha)} of a flow file's text."""
    lines = text.split("\n")
    out, open_at = {}, {}
    for i, ln in enumerate(lines):
        s = ln.strip()
        if s.startswith(MARK_OPEN.strip()):
            name = s[len(MARK_OPEN.strip()):].split()[0]
            m = re.search(r"sha256:([0-9a-f]+)", s)
            open_at[name] = (i, m.group(1) if m else None)
        elif s.startswith(MARK_CLOSE.strip()):
            name = s[len(MARK_CLOSE.strip()):].split()[0]
            if name in open_at:
                start, sha = open_at.pop(name)
                out[name] = (start + 1, i, sha)
    if open_at:
        raise KitError(f"kit block(s) {', '.join(open_at)} opened but never closed")
    return out


# The design's settings a new flow starts with (seed_flow), in two groups: before the pins block, after it.
DEFAULTS_PRE = {"FP_PDN_VPITCH": 25, "FP_PDN_VOFFSET": 8, "FP_PDN_VWIDTH": 1.6, "FP_PDN_HPITCH": 25,
                "FP_PDN_HOFFSET": 5, "TOP_MARGIN_MULT": 2, "BOTTOM_MARGIN_MULT": 2}
DEFAULTS_POST = {"PL_TARGET_DENSITY_PCT": 55, "GRT_ALLOW_CONGESTION": False}
MARGIN_NOTE = ("  # TOP / BOTTOM_MARGIN_MULT count standard-cell rows (2.72 um) kept free at the die edge: a short die "
               "needs fewer (the SAR glue, 16.32 um = 6 rows, uses BOTTOM_MARGIN_MULT 1; with 2 its published layout "
               "does not come out)")


def kit_variables(tile: P.Tile, macro: P.Macro) -> set[str]:
    """The flow variables the kit's blocks set (never taken from an example's flow)."""
    return {ln.split(":", 1)[0].strip() for blk in flow_blocks(tile, macro).values() for ln in blk
            if ln.startswith("  ") and ":" in ln}


def example_variables(tile: P.Tile, macro: P.Macro, example_flow: Path) -> dict:
    """The `variables:` of an example's flow (the one new-tile --like copied the macro from) without those the kit's
    blocks set; {} when it cannot be read."""
    try:
        v = (yaml.safe_load(example_flow.read_text()) or {}).get("variables") or {}
    except (OSError, yaml.YAMLError, AttributeError):
        return {}
    if not isinstance(v, dict):
        return {}
    kit = kit_variables(tile, macro)
    return {k: x for k, x in v.items() if k not in kit}


def _var_lines(d: dict) -> list[str]:
    if not d:
        return []
    return ["  " + ln for ln in yaml.safe_dump(d, sort_keys=False, default_flow_style=False).rstrip("\n").split("\n")]


def seed_flow(tile: P.Tile, macro: P.Macro, example_flow: Path | None = None) -> str:
    """A new flows/<flow>.yaml: the kit's blocks plus the design's settings (PDN pitches, margins, density, and what
    else the design needs), which are the design's from then on. With `example_flow` (the example's flow of the
    macro new-tile --like renamed, kit/derive.py like_record) its settings are taken over as they are (the SAR
    glue's BOTTOM_MARGIN_MULT 1, the PLL glue's repair and corner settings); otherwise the kit's defaults, with a
    note on the margins."""
    b = flow_blocks(tile, macro)
    def blk(name):
        return [marker_open(tile, name, b[name]), *b[name], marker_close(name)]
    lines = [f"# {macro.cell}: LibreLane flow of the {tile.cell} tile's macro (libs/{tile.lib}/tile.yaml, macros).",
             "# The kit.tt blocks are regenerated by `python -m kit.tt <tile.yaml> gen`; the rest of this file is yours."]
    ex = example_variables(tile, macro, example_flow) if example_flow else {}
    if ex:
        rel = example_flow.name
        lines.append(f"# The settings outside the blocks are flows/{rel}'s (new-tile --like): check them for this macro.")
        pre = {k: x for k, x in ex.items() if k in DEFAULTS_PRE}
        post = {k: x for k, x in ex.items() if k not in DEFAULTS_PRE}
        lines += [*blk("head"), *_var_lines(pre), *blk("pins"), *_var_lines(post)]
    else:
        lines += [*blk("head"), MARGIN_NOTE, *_var_lines(DEFAULTS_PRE), *blk("pins"), *_var_lines(DEFAULTS_POST)]
    if "sdc" in b:
        lines += blk("sdc")
    return "\n".join(lines) + "\n"


def update_flow(tile: P.Tile, macro: P.Macro, text: str) -> str:
    """The flow file's text with the kit's blocks replaced. Refuses when a block was edited since the kit wrote it
    (its lines no longer match the hash in its marker) or when the file has no kit blocks (a legacy flow: add the
    markers once, by hand, around today's lines)."""
    found = find_blocks(text)
    want = flow_blocks(tile, macro)
    if not found:
        raise KitError(f"flows/{macro.flow}.yaml has no kit.tt blocks (a flow written before the kit). Put the lines of "
                       "each block between its markers once (`python -m kit.tt <tile.yaml> gen --show-blocks` prints "
                       "them); after that gen keeps them up to date")
    lines = text.split("\n")
    for name in want:
        if name not in found:
            raise KitError(f"flows/{macro.flow}.yaml lacks the kit.tt {name} block")
    for name, (a, b, sha) in found.items():
        if name not in want:
            raise KitError(f"flows/{macro.flow}.yaml has a kit.tt {name} block tile.yaml no longer makes: remove it")
        if sha is not None and _sha(lines[a:b]) != sha:
            raise KitError(f"flows/{macro.flow}.yaml: the kit.tt {name} block was edited since kit.tt wrote it. Move "
                           "the change into tile.yaml (or outside the block), then restore the block to regenerate")
    for name, (a, b, _) in sorted(found.items(), key=lambda t: -t[1][0]):
        lines[a - 1:b + 1] = [marker_open(tile, name, want[name]), *want[name], marker_close(name)]
    return "\n".join(lines)


def blocks_in(text: str) -> dict[str, list[str]]:
    """The lines of each kit block of a flow file's text (for checks)."""
    lines = text.split("\n")
    return {n: lines[a:b] for n, (a, b, _) in find_blocks(text).items()}


# ----------------------------------------------------------------------------------------- the glue template


def glue_rtl(tile: P.Tile, macro: P.Macro) -> str:
    """The glue RTL seeded once for an rtl macro (libs/<lib>/<rtl>): the TT ports the macro carries, the core ports
    from its sides, ena gating, one tie cell per tied output, a buf_4 on each TT output. Yours after that."""
    edge = tp.n_edge(tile, macro)
    tt_in, tt_out = [], []
    for n in edge.get("pins", []):
        (tt_in if n in ("clk", "rst_n", "ena") or n.startswith(("ui_in", "uio_in")) else tt_out).append(n)
    def bus(names):
        groups: dict[str, list[int]] = {}
        order = []
        for n in names:
            m = re.fullmatch(r"(\w+)\[(\d+)\]", n)
            b, i = (m.group(1), int(m.group(2))) if m else (n, -1)
            if b not in groups:
                order.append(b)
            groups.setdefault(b, []).append(i)
        return [(b, max(groups[b]) if groups[b] != [-1] else None) for b in order]
    ports = [f"    input  wire {f'[{w}:0] ' if w is not None else ''}{b}" for b, w in bus(tt_in)]
    ports += [f"    output wire {f'[{w}:0] ' if w is not None else ''}{b}" for b, w in bus(tt_out)]
    core = []
    for side, spec in macro.sides.items():
        for it in spec["pins"]:
            if isinstance(it, dict):
                core += [n for x in it.get("pins") or [] for n in P.expand_bus(str(x))]
            elif isinstance(it, str) and not it.startswith("$"):
                core += P.expand_bus(it)
    core_ports = [f"    inout  wire {f'[{w}:0] ' if w is not None else ''}{b}  // core-facing: give it a direction"
                  for b, w in bus(core)]
    tied = dict(tp.tied_outputs(tile))
    ties, bufs = [], []
    for n in tt_out:
        ident = re.sub(r"\W", "_", n).strip("_")
        if n in tied:
            ties.append(f"    (* keep *) sky130_fd_sc_hd__conb_1 tie_{ident} (.LO({n if tied[n] == 0 else 'unused_lo_' + ident}), "
                        f".HI({n if tied[n] == 1 else 'unused_hi_' + ident}));")
        else:
            bufs.append(f"    (* keep *) sky130_fd_sc_hd__buf_4 obuf_{ident} (.A({ident}_d), .X({n}));")
    text = TEMPLATE.read_text()
    return (text.replace("{{MODULE}}", macro.cell).replace("{{TILE}}", f"{tile.lib}/{tile.cell}")
            .replace("{{PORTS}}", ",\n".join(ports + core_ports))
            .replace("{{TIES}}", "\n".join(ties) or "    // no tied outputs on this macro")
            .replace("{{BUFS}}", "\n".join(bufs) or "    // no driven TT outputs on this macro")
            .replace("{{DRIVEN}}", "\n".join(f"    wire {re.sub(chr(92) + 'W', '_', n).strip('_')}_d;  // drive {n}"
                                             for n in tt_out if n not in tied) or "    // (none)"))


def package_rtl(tile: P.Tile, macro: P.Macro) -> dict[str, str]:
    """{file name: text} of a package cell's RTL copied under the macro's name (from: lib/cell, params): the module
    renamed, its parameters set as the module's defaults. Read from the project's locked dependency."""
    lib, cell = macro.source.split("/")
    src_dir = tile.project_dir / ".undine" / "deps" / lib / cell
    files = sorted(p for p in src_dir.glob("*.sv")) + sorted(p for p in src_dir.glob("*.v"))
    if not files:
        raise KitError(f"macro {macro.cell}: no RTL in {src_dir} (is {lib} a dependency, and `undine pkg sync` run?)")
    out = {}
    for f in files:
        t = f.read_text()
        t = re.sub(rf"\bmodule\s+{cell}\b", f"module {macro.cell}", t)
        for k, v in macro.params.items():
            t, n = re.subn(rf"(parameter\s+(?:\w+\s+)?{re.escape(k)}\s*=\s*)[^,;)\n]+", rf"\g<1>{v}", t)
            if not n:
                raise KitError(f"macro {macro.cell}: {cell} has no parameter {k}")
        name = f.name.replace(cell, macro.cell)
        out[name] = t
    return out
