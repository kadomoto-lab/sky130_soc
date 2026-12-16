"""The TT pins of a tile: expansion of tile.yaml's pin map, the pin-count check, the free-pin table, the export's
pin descriptions and the info.md pin table.

This module holds no pin table of its own (maintainer critique M2): the group sizes are Undine's
`undine.checks.tapeout.TT_PIN_GROUPS`, the pin rectangles and the die come from Undine's TT template data
(`tapeout.tt_template`, the same data `tt_frame` draws from), the analog pin rectangles from
`tapeout.tt_analog_pin_rects()`, and the pitch of the top-edge pins from `undine.layouts.ttassembly.TOP_PITCH`. When
one of these is missing, the Undine in use is too old for the kit (kit/README: minimum Undine commit): it refuses,
there is no fallback.
"""
from __future__ import annotations

import json
from functools import lru_cache

from kit import params as P
from kit.params import KitError


@lru_cache(maxsize=None)
def undine():
    """(tapeout, ttassembly) of the Undine on PYTHONPATH (run the kit in Undine's pixi env, kit/README)."""
    try:
        from undine.checks import tapeout
        from undine.layouts import ttassembly
    except Exception as e:                  # noqa: BLE001 - say what to do, whatever the import error is
        raise KitError(f"cannot import Undine ({e}): run the kit in Undine's pixi environment with the server on "
                       "PYTHONPATH (kit/README, 'Running the kit')") from None
    need = [(tapeout, "TT_PIN_GROUPS"), (tapeout, "tt_template"), (tapeout, "tt_analog_pin_rects"), (tapeout, "tt_info"),
            (ttassembly, "TOP_PITCH"), (ttassembly, "SITE"), (ttassembly, "TIED_GROUPS")]
    missing = [f"{m.__name__}.{n}" for m, n in need if not hasattr(m, n)]
    if missing:
        raise KitError(f"this Undine has no {', '.join(missing)}: it is older than the kit's minimum (PR #48, #51 "
                       "merged; kit/env.py MIN_UNDINE). Update Undine.")
    return tapeout, ttassembly


def sizes() -> dict[str, int]:
    return dict(undine()[0].TT_PIN_GROUPS)


def load(path) -> P.Tile:
    """tile.yaml, validated against Undine's pin groups and TT templates."""
    tile = P.load(path, sizes())
    template(tile.tiles)
    return tile


def template(tiles: str) -> dict:
    try:
        return undine()[0].tt_template(tiles)
    except ValueError as e:
        raise KitError(f"tiles: {e}") from None


def die_um(tiles: str) -> tuple[float, float]:
    w, h = template(tiles)["die"]
    return w / 1000.0, h / 1000.0


def _center_um(rect) -> tuple[float, float]:
    return (rect[0] + rect[2]) / 2000.0, (rect[1] + rect[3]) / 2000.0


def top_row(tiles: str) -> list[tuple[str, float]]:
    """The template pins on the top edge (the digital pins), left to right: [(name, x centre um)]."""
    tpl = template(tiles)
    h = tpl["die"][1]
    row = [(n, _center_um(p["rect"])[0]) for n, p in tpl["pins"].items() if p["rect"][1] > h / 2]
    row.sort(key=lambda t: t[1])
    pitch = undine()[1].TOP_PITCH
    steps = {round(b[1] - a[1], 3) for a, b in zip(row, row[1:])}
    if steps != {round(pitch, 3)}:
        raise KitError(f"the TT template's top pins are not on one {pitch} um pitch ({sorted(steps)}): the kit's "
                       "glue pin arithmetic assumes it; check Undine's template data")
    return row


def ua_rects(uses_vapwr: bool = False) -> list[tuple[float, float, float, float]]:
    return list(undine()[0].tt_analog_pin_rects(uses_vapwr))


# --------------------------------------------------------------------------------------------- the tile's pins


def tt_pins_of_group(name: str, tiles: str) -> list[str]:
    """'uo_out' -> uo_out[0..7]; 'ui_in[0:4]' -> ui_in[0] .. ui_in[4]; 'clk' -> clk (template names)."""
    names = {n for n, _ in top_row(tiles)}
    if name in names:
        return [name]
    out = [n for n in P.expand_bus(name) if n in names] if "[" in name else \
        sorted((n for n in names if n.split("[")[0] == name), key=lambda s: int(s.split("[")[1][:-1]))
    if not out:
        raise KitError(f"{name!r} is no TT top-edge pin or group (clk, ena, rst_n, ui_in, uo_out, uio_in, uio_out, "
                       "uio_oe, with [a:b] for a part)")
    return out


def ports(tile: P.Tile) -> list[tuple[str, str]]:
    """The tile cell's ports as Undine's netlist view lists them: clk, rst_n, ena, the used ui_in, every uo_out /
    uio_out / uio_oe (TT wants every output driven), the used uio_in, the used ua, VDPWR and VGND."""
    out = [("clk", "ipin"), ("rst_n", "ipin"), ("ena", "ipin")]
    out += [(p.tt(), "ipin") for p in tile.used("ui")]
    n = sizes()
    out += [(f"uo_out[{i}]", "opin") for i in range(n["uo"])]
    out += [(f"uio_out[{i}]", "opin") for i in range(n["uio"])]
    out += [(f"uio_oe[{i}]", "opin") for i in range(n["uio"])]
    out += [(f"uio_in[{p.index}]", "ipin") for p in tile.used("uio") if p.dir in ("in", "inout")]
    out += [(p.tt(), "iopin") for p in tile.used("ua")]
    return out + [("VDPWR", "iopin"), ("VGND", "iopin")]


def ua_problems(tile: P.Tile) -> list[str]:
    """Why TT's precheck would refuse the tile's analog pins (K-12), [] when it would not. TT's precheck
    (tt-support-tools precheck.py) takes info.yaml's analog_pins (the highest used ua index + 1, P.Tile.analog_pins):
    - analog_pins 0 makes the project digital: the pin check compares the LEF with tt_block_<tiles>_pg.def, which has
      no ua pins, but tt_frame draws ua[0..7] and Undine's TT export (checks/tapeout.py _lef) writes every template
      pin into the LEF: "Unexpected pin ua[0] .. ua[7]" (kit_scratch_t2's blank tile, its finish.log);
    - with analog_pins n >= 1 it compares with tt_analog_<tiles>.def (ua[0..7], so the LEF passes) and its analog pin
      check wants ua[0 .. n-1] each wired to metal and described, ua[n..] not wired: a gap below the highest used ua
      pin fails it."""
    used = sorted(p.index for p in tile.used("ua"))
    if not used:
        return ["no ua pin is used (analog_pins 0): TT's precheck then takes the tile as a digital project and checks "
                f"its LEF against tt_block_{tile.tiles}_pg.def, which has no ua pins, while tt_frame draws ua[0..7] and "
                "Undine's TT export writes all eight into the LEF (precheck: 'Unexpected pin ua[0..7]'). Use ua[0] at "
                "least: give tile.yaml pins.ua 0 a net and connect it in assemble.py (the blank template ties it to "
                "an antenna diode)"]
    gaps = [i for i in range(used[-1] + 1) if i not in used]
    if gaps:
        return [f"ua[{', '.join(map(str, gaps))}] unused below ua[{used[-1]}]: analog_pins is {used[-1] + 1}, and TT's "
                f"analog pin check wants every ua[0..{used[-1]}] wired to metal and described: use ua[0..n-1] "
                "without gaps"]
    return []


def oe_value(p: P.Pin) -> int:
    """uio_oe of a uio pin: 1 for an output, 0 for an input or a tied (unused) pin; inout is the design's."""
    return 1 if p.dir == "out" and p.used else 0


def tied_outputs(tile: P.Tile) -> list[tuple[str, int]]:
    """Every output that is tied by design: [(TT pin, 0 | 1)], uo_out, uio_out and uio_oe (uio_oe is 1 only on a
    uio output)."""
    out = []
    for p in tile.pins["uo"].values():
        if p.tie is not None:
            out.append((p.tt(), p.tie))
    for p in tile.pins["uio"].values():
        if p.tie is not None:
            out.append((p.tt("out"), p.tie))
        if p.dir != "inout":
            out.append((p.tt("oe"), oe_value(p)))
    return out


def descriptions(tile: P.Tile) -> dict[str, list[str]]:
    """The export's per-pin descriptions {ui, uo, uio, ua: [...]}, as info.yaml's pinout shows them."""
    n = sizes()
    out = {g: [""] * n[g] for g in P.GROUPS}
    for g in P.GROUPS:
        for p in tile.pins[g].values():
            if p.index >= n[g]:
                continue
            text = p.desc or (p.net or "")
            if g == "uio" and p.used and p.dir:
                text = f"{text} ({'output' if p.dir == 'out' else 'input' if p.dir == 'in' else 'bidirectional'})"
            out[g][p.index] = text
    out["ua"] = out["ua"][:tile.analog_pins]
    return out


def export_params(tile: P.Tile) -> dict:
    """The params of Undine's TT export (POST .../tapeout/<cell>/export, #51): top_module, tiles, analog_pins, the
    info texts and the pin descriptions, checked by Undine's own tt_info."""
    info = tile.info
    d = descriptions(tile)
    params = {"top_module": tile.top_module, "tiles": tile.tiles, "analog_pins": str(tile.analog_pins),
              "title": info.get("title", ""), "author": info.get("author", ""), "language": info.get("language", "Analog"),
              "clock_hz": int(info.get("clock_hz", 0)), "description": info.get("description", ""),
              "ui": d["ui"], "uo": d["uo"], "uio": d["uio"], "ua": d["ua"]}
    try:
        undine()[0].tt_info(params)
    except ValueError as e:
        raise KitError(f"{tile.path}: info / pin descriptions: {e}") from None
    return params


def pinout_lines(tile: P.Tile) -> list[str]:
    """info.yaml's pinout block as Undine's export writes it (one `  ui[0]: "..."` line per pin)."""
    tapeout = undine()[0]
    info = tapeout.tt_info(export_params(tile))
    q = lambda s: json.dumps(s, ensure_ascii=False)
    n = tile.analog_pins
    return [f"  {k}[{i}]: {q(info[k][i] if k != 'ua' or i < n else '')}"
            for k, cnt in tapeout.TT_PIN_GROUPS.items() for i in range(cnt)]


def info_md_table(tile: P.Tile) -> str:
    """The datasheet's pin table (the rows Undine's export stub would show), with the tile net of each pin."""
    cell = lambda s: s.replace("\\", "\\\\").replace("|", "\\|")
    d = descriptions(tile)
    rows = ["| Pin | Net | Description |", "|---|---|---|"]
    for g in P.GROUPS:
        for p in tile.pins[g].values():
            if p.index >= len(d[g]) or not d[g][p.index]:
                continue
            name = {"ui": "ui_in", "uo": "uo_out", "uio": "uio", "ua": "ua"}[g] + f"[{p.index}]"
            desc = d[g][p.index]
            if p.net:
                net = f"`{p.net}`"
            else:                   # one wording for every tied pin; a description that only repeats it is dropped
                net = "tied low" if p.tie == 0 else "tied high" if p.tie == 1 else ""
                if desc.strip().lower() in ("0", "1", "tied low", "tied high", "low", "high", "tie0", "tie1"):
                    desc = ""
            rows.append(f"| `{name}` | {net} | {cell(desc)} |".replace("|  |", "| |"))
    return "\n".join(rows) + "\n"


def count_table(tile: P.Tile) -> tuple[list[dict], list[str]]:
    """Per pin group: size, used (nets), tied, free; and the overflows (nets that do not fit) as messages."""
    n = sizes()
    rows, errs = [], []
    for g in P.GROUPS:
        ps = list(tile.pins[g].values())
        used = [p for p in ps if p.used and p.index < n[g]]
        tied = [p for p in ps if p.tie is not None and p.index < n[g]]
        over = [p for p in ps if p.index >= n[g]]
        free = [i for i in range(n[g]) if not any(p.index == i and (p.used or p.tie is not None) for p in ps)]
        rows.append({"group": g, "size": n[g], "used": len(used), "tied": len(tied), "free": free,
                     "nets": [p.net for p in used]})
        if over:
            errs.append(f"{g}: {len(used) + len(over)} nets for {n[g]} pins ({', '.join(p.net or '?' for p in over)} "
                        "do not fit)")
    return rows, errs


def free_pin_table(tile: P.Tile) -> str:
    rows, _ = count_table(tile)
    out = ["| group | pins | used | tied | free |", "|---|---|---|---|---|"]
    for r in rows:
        free = ", ".join(f"{r['group']}[{i}]" for i in r["free"]) or "-"
        out.append(f"| {r['group']} | {r['size']} | {r['used']} | {r['tied']} | {free} |")
    return "\n".join(out) + "\n"


# ------------------------------------------------------------------------------- a macro under the TT pin row


def first_slot_um() -> float:
    """Where the first met4 pin track of a macro lies, from the macro's left edge: one site (LibreLane's met4 tracks
    start half a pitch in; the glue macros of A and B both land on it)."""
    return float(undine()[1].SITE)


def n_edge(tile: P.Tile, macro: P.Macro) -> dict:
    """The N edge of a macro that sits under the TT pin row: its template pins in left-to-right order, the slots
    between them, the macro's x in the tile (first pin's centre minus the first slot) and the slot count."""
    if not macro.tt_pins:
        return {}
    pitch = float(undine()[1].TOP_PITCH)
    row = top_row(tile.tiles)
    want = []
    for g in macro.tt_pins:
        want += tt_pins_of_group(g, tile.tiles)
    pos = {n: x for n, x in row}
    order = [n for n, _ in row if n in set(want)]
    x0 = pos[order[0]] - first_slot_um()
    slots = int((macro.die[0] - first_slot_um()) / pitch + 1e-6) + 1
    idx = [round((pos[n] - pos[order[0]]) / pitch) for n in order]
    used_span = idx[-1] + 1
    return {"pins": order, "slots": slots, "index": idx, "x_um": round(x0, 3), "span": used_span, "pitch": pitch}
