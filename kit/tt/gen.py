"""`gen`: the kit's files of a tile, from tile.yaml (plan section 1.3).

Kit-owned (regenerated, hash-guarded): flows/<flow>.pins.cfg, the marked blocks of flows/<flow>.yaml, a package
macro's renamed RTL copy, the generic tile benches (tb_<cell>_kit_*: schematic + intent), the info.md pin table block.
Design-owned (seeded once when absent, then only checked): the top schematic (ports), the top intent (ports, supplies,
seed specs for the kit benches), info.md, a new flow file, an rtl macro's glue RTL (from kit/tt/glue_template.sv).
"""
from __future__ import annotations

import re
from pathlib import Path

import yaml

from kit import params as P
from kit.params import KitError
from kit.tt import files, macros, pins as tp, tb

GEN = "kit.tt gen"


def _gen_name(tile: P.Tile) -> str:
    return f"{GEN} from libs/{tile.lib}/{tile.path.name}"


def _rel(tile: P.Tile, p: Path) -> str:
    return p.resolve().relative_to(tile.project_dir.resolve()).as_posix()


# --------------------------------------------------------------------------------------------- schematics


def _schematic(tile: P.Tile, cell: str):
    """kit/schgen.Schematic (T1) for libs/<lib>/<cell>/<cell>.sch."""
    try:
        from kit.schgen import Schematic
    except Exception as e:                  # noqa: BLE001
        raise KitError(f"kit/schgen.py is missing or broken ({e}): it is the kit core's (track T1)") from None
    return Schematic(tile.project_dir, tile.lib, cell)


def _sch_text(sch, note: str = "") -> str:
    return sch.text(note)


def top_ports_now(tile: P.Tile) -> list[tuple[str, str]] | None:
    f = tile.lib_dir / tile.cell / f"{tile.cell}.netlist.yaml"
    if not f.is_file():
        return None
    nl = yaml.safe_load(f.read_text()) or {}
    return [(p["name"], p.get("type", "")) for p in nl.get("ports") or []]


def check_top(tile: P.Tile) -> list[str]:
    """Differences between the top schematic's ports (its netlist view) and tile.yaml's pins."""
    have = top_ports_now(tile)
    if have is None:
        return [f"libs/{tile.lib}/{tile.cell}/{tile.cell}.netlist.yaml: none yet (the schematic is seeded or not imported)"]
    want = tp.ports(tile)
    out = []
    hs, ws = dict(have), dict(want)
    for n, t in want:
        if n not in hs:
            out.append(f"port {n} ({t}) is in tile.yaml but not in the top schematic")
        elif hs[n] != t:
            out.append(f"port {n}: {hs[n]} in the schematic, {t} by tile.yaml")
    for n, t in have:
        if n not in ws:
            out.append(f"port {n} ({t}) is in the top schematic but tile.yaml has no pin for it")
    return out


def top_intent_seed(tile: P.Tile) -> dict:
    side = lambda n: "S" if n.startswith("ua[") else ("N" if n not in ("VDPWR", "VGND") else "E")
    kinds = {"ipin": "signal_in", "opin": "signal_out", "iopin": "analog"}
    ports = {}
    for n, t in tp.ports(tile):
        k = "clock" if n == "clk" else "supply" if n == "VDPWR" else "ground" if n == "VGND" else kinds[t]
        ports[n] = {"kind": k, "side": side(n)}
    return {"version": 1,
            "notes": f"{tile.top_module}: {tile.info.get('description', '')} (seeded by {GEN} from libs/{tile.lib}/"
                     "tile.yaml; yours from now on: add specs with add_intent)",
            "ports": ports, "supplies": {"VDPWR": "supply", "VGND": "ground"}, "items": tb.kit_specs(tile)}


def _spec_key(it) -> tuple[str, str] | None:
    sp = (it or {}).get("spec") if isinstance(it, dict) else None
    if not isinstance(sp, dict):
        return None
    return str(sp.get("testbench", "")), str(sp.get("measure", ""))


def missing_kit_specs(tile: P.Tile) -> list[dict]:
    """The kit bench specs (tb.kit_specs) an existing top intent lacks, matched by testbench and measure (not by id:
    add_intent gives an item its own id). [] when the intent is absent (gen seeds it with them) or has them all."""
    f = tile.lib_dir / tile.cell / f"{tile.cell}.intent.yaml"
    if not f.is_file():
        return []
    try:
        have = yaml.safe_load(f.read_text()) or {}
    except yaml.YAMLError:
        return []
    keys = {_spec_key(it) for it in (have.get("items") or [])} - {None}
    ids = {str(it.get("id")) for it in (have.get("items") or []) if isinstance(it, dict)}
    return [s for s in tb.kit_specs(tile) if _spec_key(s) not in keys and s["id"] not in ids]


def kit_spec_calls(tile: P.Tile, specs: list[dict]) -> list[str]:
    """add_intent calls (Undine's tool, JSON arguments) that add `specs` to the top intent: run them in a changeset
    (MCP, or `undine call add_intent ...`), with real limits. gen itself never edits an existing intent."""
    import json
    out = []
    for s in specs:
        args = {"lib": tile.lib, "cell": tile.cell, "kind": "spec", "text": s["text"], "spec": s["spec"],
                "why": f"kit bench spec {s['id']}: set its limit",          # the item's reason (Undine add_intent)
                "reason": f"kit bench spec {s['id']} ({GEN} --kit-specs)"}  # the operation's reason
        out.append(f"add_intent {json.dumps(args)}")
    return out


# ------------------------------------------------------------------------------------------------ info.md


BLOCK = "tt-pins"
SKELETON = """## How it works

{desc}

## How to test

Which levels and sequences to apply, and what to measure.

## External hardware

None.

## Pins

"""


def info_skeleton(tile: P.Tile) -> str:
    return SKELETON.format(desc=tile.info.get("description", "Describe the circuit."))


def info_update(tile: P.Tile, path: Path, gen: str) -> bool:
    """Puts the pin table into info.md as kit block tt-pins (kit/owners.write_block: appended under a '## Pins'
    heading the first time, replaced in place afterwards; refused when someone edited the table)."""
    from kit import owners
    if owners.read_block(path, BLOCK) is None and "## Pins" not in path.read_text():
        path.write_text(path.read_text().rstrip("\n") + "\n\n## Pins\n")
    return owners.write_block(path, BLOCK, tp.info_md_table(tile), gen)


# ------------------------------------------------------------------------------------------------- gen


def example_flow(tile: P.Tile, macro: P.Macro) -> Path | None:
    """flows/<flow>.yaml of the example macro that new-tile --like renamed into `macro` (kit/derive.py like_record:
    .undine/kit/like-<lib>.json), when both are there; a new flow is seeded with its settings."""
    import json
    rec = tile.project_dir / ".undine" / "kit" / f"like-{tile.lib}.json"
    try:
        old = (json.loads(rec.read_text()).get("renamed") or {}).get(macro.flow)
    except (OSError, ValueError, AttributeError):
        return None
    f = tile.project_dir / "flows" / f"{old}.yaml" if old else None
    return f if f and f.is_file() else None


def flows_of_other_libraries(tile: P.Tile) -> dict[str, str]:
    """{macro cell or flow name: libs/<lib>/<file>} of the other libraries' tile*.yaml. flows/ is flat and macro
    cells are found by name, so two tiles naming the same macro would share (and regenerate) one flow (review K 3).
    A library whose tile.yaml says `scratch: true` (kit/tt/place.py: a scratch copy of a real tile, plan V1) is left
    out: the real tile's gen owns the flows they share, and the scratch copy's gen still refuses (it would rewrite the
    real tile's flows)."""
    out: dict[str, str] = {}
    libs = tile.project_dir / "libs"
    for f in sorted(libs.glob("*/tile*.yaml")) if libs.is_dir() else []:
        if f.parent.resolve() == tile.lib_dir.resolve():
            continue
        try:
            raw = yaml.safe_load(f.read_text()) or {}
        except (OSError, yaml.YAMLError):
            continue
        if isinstance(raw, dict) and raw.get("scratch") is True:
            continue
        for m in (raw.get("macros") or []) if isinstance(raw, dict) else []:
            if isinstance(m, dict):
                for n in {m.get("cell"), m.get("flow") or m.get("cell")} - {None}:
                    out.setdefault(str(n), f"libs/{f.parent.name}/{f.name}")
    return out


def check_macro_names(tile: P.Tile) -> list[str]:
    """The macros of `tile` whose cell or flow another library's tile.yaml names already."""
    other = flows_of_other_libraries(tile)
    errs = []
    for m in tile.macros:
        for what, n in (("cell", m.cell), ("flow", m.flow)):
            if n in other:
                errs.append(f"macro {what} {n} is {other[n]}'s too: give this tile's macro its own cell / flow "
                            f"(tile.yaml macros[].cell, .flow), or gen would rewrite flows/{m.flow}.* of both")
    return sorted(set(errs))


def show_blocks_of(tile: P.Tile) -> list[str]:
    """`gen --show-blocks`: each macro flow's kit blocks as gen would write them, between their markers. Writes
    nothing."""
    log: list[str] = []
    for m in tile.macros:
        flow = tile.project_dir / "flows" / f"{m.flow}.yaml"
        for name, lines in macros.flow_blocks(tile, m).items():
            log += [f"--- {flow.name}: kit.tt {name}", macros.marker_open(tile, name, lines), *lines,
                    macros.marker_close(name)]
    if not log:
        log.append(f"{tile.lib}: no macros, so no flow blocks")
    return log


def run(tile_path, show_blocks: bool = False, dry: bool = False, kit_specs: bool = False) -> list[str]:
    """The kit's files of the tile. dry: write nothing and report only what would change (a file that is already as
    gen writes it is 'unchanged'). show_blocks: print the flow blocks only, write nothing. kit_specs: print the
    add_intent calls of the kit bench specs the existing top intent lacks (K-2), write nothing."""
    tile = tp.load(tile_path)
    if show_blocks:
        return show_blocks_of(tile)
    if kit_specs:
        miss = missing_kit_specs(tile)
        if not (tile.lib_dir / tile.cell / f"{tile.cell}.intent.yaml").is_file():
            return [f"no top intent yet: gen seeds libs/{tile.lib}/{tile.cell}/{tile.cell}.intent.yaml with the kit "
                    "bench specs (s_kit_*)"]
        if not miss:
            return [f"the top intent has every kit bench spec ({len(tb.kit_specs(tile))})"]
        return ([f"# {len(miss)} kit bench spec(s) the top intent lacks: run these in a changeset (MCP or `undine call "
                 "add_intent ...`); the limits are placeholders (s_kit_*: set the real ones)"]
                + kit_spec_calls(tile, miss))
    clash = check_macro_names(tile)
    if clash:
        raise KitError("gen: " + "; ".join(clash) + "; nothing written")
    rows, over = tp.count_table(tile)
    if over:
        raise KitError("too many nets: " + "; ".join(over) + "\n" + tp.free_pin_table(tile))
    log: list[str] = []
    prj = tile.project_dir
    gen = _gen_name(tile)

    def kit(path: Path, text: str):
        if dry:
            what = files.preview_kit(path, text)
            if what != "unchanged":
                log.append(f"{what}: {_rel(tile, path)}")
            return
        log.append(f"{files.write_kit(path, text, gen, tile.lib_dir, prj)}: {_rel(tile, path)}")

    def seed(path: Path, text: str):
        if dry:
            if not path.exists():
                log.append(f"would seed {_rel(tile, path)}")
            return
        log.append(("seeded" if files.seed(path, text) else "kept (design-owned)") + f": {_rel(tile, path)}")

    for m in tile.macros:
        flow = prj / "flows" / f"{m.flow}.yaml"
        kit(prj / "flows" / f"{m.flow}.pins.cfg", macros.pins_cfg(tile, m))
        if not flow.exists():
            ex = example_flow(tile, m)
            if ex:
                log.append(f"seeding {_rel(tile, flow)} with the settings of {_rel(tile, ex)} (new-tile --like)")
            seed(flow, macros.seed_flow(tile, m, ex))
        else:
            text = flow.read_text()
            if not macros.find_blocks(text):
                log.append(f"left alone: {_rel(tile, flow)} has no kit.tt blocks yet (a flow from before the kit): "
                           "`gen --show-blocks` prints them; put them in once")
            else:
                new = macros.update_flow(tile, m, text)
                if new != text:
                    if not dry:
                        flow.write_text(new)
                    log.append(("would update kit blocks" if dry else "updated kit blocks") + f": {_rel(tile, flow)}")
                elif not dry:
                    log.append(f"kit blocks unchanged: {_rel(tile, flow)}")
        if m.kind == "rtl":
            rtl = tile.lib_dir / m.rtl
            if not rtl.exists():
                seed(rtl, macros.glue_rtl(tile, m))
        elif m.kind == "package":
            for name, text in macros.package_rtl(tile, m).items():
                kit(tile.lib_dir / m.cell / name, text)
        edge = tp.n_edge(tile, m)
        if edge and not dry:
            log.append(f"macro {m.cell}: place it at x = {edge['x_um']:g} um under the TT pin row (first N pin "
                       f"{edge['pins'][0]}; {edge['span']} of {edge['slots']} slots used): assemble.py")
    # the top (design-owned: seeded when absent) first, its symbol too: the generic benches (kit-owned) place it
    try:
        top_sch = tile.lib_dir / tile.cell / f"{tile.cell}.sch"
        top_sym = tile.lib_dir / tile.cell / f"{tile.cell}.sym"
        if not top_sch.exists():
            sch = _schematic(tile, tile.cell)
            for n, t in tp.ports(tile):
                sch.port(n, t)
            seed(top_sch, _sch_text(sch))
        if not top_sym.exists():
            sides = {n: ("S" if n.startswith("ua[") or n == "VGND" else "N" if n == "VDPWR" else
                         "W" if t == "ipin" else "E") for n, t in tp.ports(tile)}
            if dry:
                log.append(f"would seed {_rel(tile, top_sym)}")
            else:
                from kit.schgen import symbol_text
                seed(top_sym, symbol_text(tp.ports(tile), sides))
        if dry and not top_sym.exists():
            log.append("would write the kit benches (tb_<cell>_kit_*) once the top symbol is seeded")
        else:
            for b in tb.kit_benches(tile):
                d = tile.lib_dir / b.name
                sch = _schematic(tile, b.name)
                b.emit(sch)
                kit(d / f"{b.name}.sch", _sch_text(sch, f"{b.name}: generated by {gen}, do not edit"))
                kit(d / f"{b.name}.intent.yaml", yaml.safe_dump(tb.kit_bench_intent(tile, b), sort_keys=False,
                                                                width=110))
    except KitError as e:
        log.append(f"skipped the schematics: {e}")
    top_int = tile.lib_dir / tile.cell / f"{tile.cell}.intent.yaml"
    if not top_int.exists():
        seed(top_int, yaml.safe_dump(top_intent_seed(tile), sort_keys=False, width=110))
    else:
        miss = missing_kit_specs(tile)
        if miss:
            log.append(f"offer: the top intent has no spec on the kit benches for {', '.join(s['id'] for s in miss)} "
                       f"(gen seeds them only into a new intent and never edits one): `gen --kit-specs` prints the "
                       "add_intent calls to run in a changeset, with real limits")
    for d in check_top(tile):
        log.append(f"check: {d}")
    for d in tp.ua_problems(tile):
        log.append(f"check: {d}")
    # info.md pin table (a kit block inside the design-owned datasheet)
    info = tile.lib_dir / (tile.info.get("datasheet") or "info.md")
    if dry:
        from kit import owners
        if not info.exists():
            log.append(f"would seed {_rel(tile, info)} and its pin table")
        else:
            old = owners.read_block(info, BLOCK)
            table = tp.info_md_table(tile)
            if old is None or old != (table if table.endswith("\n") else table + "\n"):
                log.append(f"would update the pin table of {_rel(tile, info)}")
        if not any(ln.startswith(("would", "seeding")) for ln in log):
            log.insert(0, "dry run: nothing would change")
    else:
        if not info.exists():
            seed(info, info_skeleton(tile))
        log.append(("updated the pin table" if info_update(tile, info, gen) else "pin table unchanged")
                   + f": {_rel(tile, info)}")
    return log


def check_flow_text(tile: P.Tile, macro: P.Macro, text: str) -> dict[str, bool]:
    """For a committed flow file without markers: whether each kit block's lines appear in it as they are."""
    lines = text.split("\n")
    out = {}
    for name, blk in macros.flow_blocks(tile, macro).items():
        n = len(blk)
        out[name] = any(lines[i:i + n] == blk for i in range(len(lines) - n + 1))
    return out


