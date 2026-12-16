"""Tile testbenches: the TT environment every tile bench needs (tb_common) and the kit's generic tile benches.

The TT analog pin model (tinytapeout.com/specs/analog: pad to ua[] "< 500 ohm", "< 5 pF"): each analog pin is an
ideal source -> R_SRC (the bench source / board) -> the pad node with C_PAD (pad, ESD, bond, most of the mux route)
-> R_MUX (the analog mux switches + route) -> the tile pin with C_TILE. The 5 pF sits mostly on the pad side, the
pessimistic split for a sampling switch, whose charge then crosses the 500 Ohm. Without it, a tile bench misattributes
errors (example A, phase 1). Every bench a kit tile writes goes through `tb_common`.

Nets follow the examples: the tile's TT pins on clk, rst_n, ena, ui<k>, uo<k>, uio<k> (unused outputs nc_*), each
analog pin's source / pad / tile-pin nodes <net>_src, <net>_pad, <net>_pin, VDPWR, ground 0.

A bench is data (`Bench`: instances and code) so it can be compared with a committed netlist view (the examples'
`.netlist.yaml`) and written by a schematic writer (kit/schgen.py, T1) through `emit`.
"""
from __future__ import annotations

import re

from dataclasses import dataclass, field

from kit import params as P
from kit.params import KitError
from kit.tt import pins as tp

TT_DEFAULT = {"r_src": "50", "c_pad": "4.5p", "r_mux": "500", "c_tile": "0.5p"}
VSRC, RES, CAP, CODE = "devices/vsource.sym", "devices/res.sym", "devices/capa.sym", "devices/code_shown.sym"


@dataclass
class Inst:
    symbol: str
    name: str
    pins: dict[str, str]
    props: dict[str, str]
    x: int = 0
    y: int = 0


@dataclass
class Bench:
    name: str
    insts: list[Inst] = field(default_factory=list)
    code: list[str] = field(default_factory=list)       # spice lines (.tran, .meas ...) of one code block
    notes: str = ""

    def netlist(self) -> dict:
        """The instances as Undine's netlist view lists them: {name: {symbol, props, pins}}."""
        return {i.name: {"symbol": i.symbol, "props": dict(i.props), "pins": dict(i.pins)} for i in self.insts}

    def emit(self, sch) -> None:
        """Puts the bench into a schematic writer with ttlib.Schematic's inst(symbol, name, x, y, conns, **props)."""
        count: dict[str, int] = {}
        for i in self.insts:
            for n in i.pins.values():
                count[n] = count.get(n, 0) + 1
        code = "\n".join(self.code)
        lone = {n for n, k in count.items() if k == 1 and n != "0" and not n.startswith("nc_")
                and not re.search(rf"\b{re.escape(n)}\b", code)}     # e.g. a tied uo_out without a load: open
        for i in self.insts:
            pins = {p: (f"nc_{n}" if n in lone else n) for p, n in i.pins.items()}
            sch.inst(i.symbol, i.name, i.x, i.y, pins, **i.props)
        if self.code:
            sch.inst(CODE, "s1", -400, 1600, {}, only_toplevel="false", value="\n".join(self.code))


def pin_model(tile: P.Tile) -> dict[str, str]:
    pm = tile.sim.get("pin_model", "tt_default")
    if pm == "tt_default":
        return dict(TT_DEFAULT)
    if not isinstance(pm, dict):
        raise KitError("sim.pin_model: tt_default or {r_src, c_pad, r_mux, c_tile}")
    return {**TT_DEFAULT, **{k: str(v) for k, v in pm.items()}}


def _ns(v: float) -> str:
    return f"{round(v, 4):g}n"


def clock_pulse(hz: int, delay_ns: float | None = None, edge_ns: float = 0.2) -> str:
    """clk as a PULSE: period 1/hz, first rising edge half a period in (the examples' 10 MHz: 50n, 49.8n, 100n)."""
    if not hz:
        return "0"
    t = 1e9 / hz
    d = t / 2 if delay_ns is None else delay_ns
    return f"PULSE(0 1.8 {_ns(d)} {_ns(edge_ns)} {_ns(edge_ns)} {_ns(t / 2 - edge_ns)} {_ns(t)})"


def reset_pwl(release_ns: float, edge_ns: float = 0.2) -> str:
    return f"PWL(0 0 {_ns(release_ns)} 0 {_ns(release_ns + edge_ns)} 1.8)"


def _cap_value(pf: float) -> str:
    return f"{pf:g}p" if pf >= 1 else f"{pf * 1000:g}f"


def tile_symbol(tile: P.Tile) -> str:
    return f"{tile.lib}/{tile.cell}/{tile.cell}.sym"


def tile_pins(tile: P.Tile) -> dict[str, str]:
    """The tile instance's pin -> net map in a bench."""
    out = {}
    for name, _ in tp.ports(tile):
        if name in ("clk", "rst_n", "ena", "VDPWR"):
            out[name] = name
        elif name == "VGND":
            out[name] = "0"
        elif name.startswith("ui_in["):
            out[name] = f"ui{name[6:-1]}"
        elif name.startswith("uo_out["):
            out[name] = f"uo{name[7:-1]}"
        elif name.startswith("uio_out["):
            i = int(name[8:-1])
            p = tile.pins["uio"].get(i)
            out[name] = f"uio{i}" if p is not None and p.used and p.dir in ("out", "inout") else f"nc_uio{i}"
        elif name.startswith("uio_oe["):
            out[name] = f"nc_oe{name[7:-1]}"
        elif name.startswith("uio_in["):
            out[name] = f"uio{name[7:-1]}"
        elif name.startswith("ua["):
            p = tile.pins["ua"][int(name[3:-1])]
            out[name] = f"{p.net}_pin"
    return out


def _v(name, node, value, x=0, y=0) -> Inst:
    return Inst(VSRC, name, {"p": node, "m": "0"}, {"value": str(value), "savecurrent": "false"}, x, y)


def _r(name, a, b, value, x=0, y=0) -> Inst:
    return Inst(RES, name, {"P": a, "M": b}, {"value": str(value), "m": "1"}, x, y)


def _c(name, a, value, x=0, y=0) -> Inst:
    return Inst(CAP, name, {"p": a, "m": "0"}, {"value": str(value), "m": "1"}, x, y)


def tb_common(tile: P.Tile, sources: dict[str, str] | None = None, inputs: dict[str, str] | None = None,
              ena: str = "1.8", rst: str | None = None, vdd: str | None = None, clk: str | None = None,
              load_pf: float | None = None, r_mux: str | None = None, tile_inst: str = "x_tile") -> list[Inst]:
    """The tile in its TT environment: VDPWR (sim.supply, default 1.8 V), every used ua pin through the pin model from
    an ideal source (sources[net], default sim.sources), clk at info.clock_hz, rst_n released at sim.reset_release_ns,
    ena, a source on every used ui / uio input (inputs[net], default sim.inputs, else 0) and the TT output load
    (sim.loads.digital_pf) on every used output."""
    sim = tile.sim
    src = {**(sim.get("sources") or {}), **(sources or {})}
    ins = {**(sim.get("inputs") or {}), **(inputs or {})}
    pm = pin_model(tile)
    if r_mux is not None:
        pm["r_mux"] = r_mux
    out = [Inst(tile_symbol(tile), tile_inst, tile_pins(tile), {}, 0, 0)]
    out.append(_v("Vdd", "VDPWR", vdd or sim.get("supply") or "1.8", 600, 0))
    for j, p in enumerate(tile.used("ua")):
        n, y = p.net, 300 * (j + 1)
        if n not in src:
            raise KitError(f"sim.sources: no value for the analog pin net {n} (ua[{p.index}])")
        out.append(_v(f"V{n}", f"{n}_src", src[n], 600, y))
        out.append(_r(f"Rs{n}", f"{n}_src", f"{n}_pad", pm["r_src"], 750, y))
        out.append(_c(f"Cp{n}", f"{n}_pad", pm["c_pad"], 850, y))
        out.append(_r(f"Rm{n}", f"{n}_pad", f"{n}_pin", pm["r_mux"], 900, y))
        if str(pm["c_tile"]) not in ("0", "0p", "0f", ""):
            out.append(_c(f"Ct{n}", f"{n}_pin", pm["c_tile"], 1000, y))
    hz = int(tile.info.get("clock_hz") or 0)
    out.append(_v("Vclk", "clk", clk or clock_pulse(hz), 1200, 0))
    out.append(_v("Vrst", "rst_n", rst or reset_pwl(float(sim.get("reset_release_ns", 150))), 1200, 300))
    out.append(_v("Vena", "ena", ena, 1200, 600))
    for k, p in enumerate(tile.used("ui")):
        out.append(_v(f"Vui{p.index}", f"ui{p.index}", ins.get(p.net, "0"), 1200, 900 + 300 * k))
    for k, p in enumerate(q for q in tile.used("uio") if q.dir == "in"):
        out.append(_v(f"Vuio{p.index}", f"uio{p.index}", ins.get(p.net, "0"), 1350, 900 + 300 * k))
    loads = sim.get("loads") or {}
    pf = float(loads.get("digital_pf", 1.0)) if load_pf is None else load_pf
    every = loads.get("outputs", "used") == "all"          # all: tied uo_out too (example B's benches)
    for i, p in tile.pins["uo"].items():
        if p.used or every:
            out.append(_c(f"Cuo{i}", f"uo{i}", _cap_value(pf), 1500 + 150 * i, 0))
    for i, p in tile.pins["uio"].items():
        if p.used and p.dir in ("out", "inout"):
            out.append(_c(f"Cuio{i}", f"uio{i}", _cap_value(pf), 1500 + 150 * i, 300))
    return out


# ---------------------------------------------------------------------------------- the kit's generic benches


def settle_ns(tile: P.Tile, cycles: int = 20) -> tuple[float, float]:
    """(from, to) of the window the generic benches average over: from 10 clock cycles after reset release, for
    `cycles` cycles (2 us without a clock)."""
    hz = int(tile.info.get("clock_hz") or 0)
    t = 1e9 / hz if hz else 100.0
    t0 = float(tile.sim.get("reset_release_ns", 150)) + 10 * t
    return t0, t0 + cycles * t


def kit_benches(tile: P.Tile) -> list[Bench]:
    """The generic benches every tile gets: supply current running (sim.inputs as given), supply current with ena low,
    and the pin-model load check (how far each analog pin's tile side sits from its source: the current the tile
    draws through the TT mux, times 500 Ohm)."""
    t0, t1 = settle_ns(tile)
    stop = f".tran 0.1n {_ns(t1)}"
    win = f"FROM={_ns(t0)} TO={_ns(t1)}"
    out = []
    b = Bench(f"tb_{tile.cell}_kit_supply", tb_common(tile), notes="kit.tt: VDPWR current with the tile running "
              "(sim.inputs, sim.sources), averaged over 20 clock cycles after reset")
    b.code = [stop, f".meas tran idd_raw AVG i(Vdd) {win}", ".meas tran idd param='-idd_raw'",
              f".meas tran idd_peak_raw MIN i(Vdd) {win}", ".meas tran idd_peak param='-idd_peak_raw'"]
    out.append(b)
    b = Bench(f"tb_{tile.cell}_kit_ena", tb_common(tile, ena="0"), notes="kit.tt: VDPWR current with ena low "
              "(TT selects another design): the tile should be quiet")
    b.code = [stop, f".meas tran idd_raw AVG i(Vdd) {win}", ".meas tran idd_off param='-idd_raw'"]
    out.append(b)
    ua = tile.used("ua")
    if ua:
        b = Bench(f"tb_{tile.cell}_kit_pins", tb_common(tile), notes="kit.tt: each analog pin's drop across the TT "
                  "pin model (source minus tile pin): the tile's pin current times the mux and source resistance")
        b.code = [stop]
        for p in ua:
            b.code += pin_drop_lines(p.index, p.net, win)
        out.append(b)
    return out


def drop_node(index: int) -> str:
    """The pins bench's node that carries ua[index]'s drop (source minus tile pin), driven by a VCVS."""
    return f"kit_ua{index}_drop"


def pin_drop_lines(index: int, net: str, win: str) -> list[str]:
    """The pins bench's lines for one analog pin. A differential vector v(a,b) cannot be measured under Undine's .save
    list (simulation/sim.py save_cards: ngspice then stores v(a) and v(b), and `.meas ... v(a,b)` fails with "no such
    vector", jobs 20261209-055458-0000 / -060238-000f; par('v(a)-v(b)') fails the same way). So each node is measured
    on its own and the average drop is their difference (exact: the average is linear); the peaks of the difference
    are not the difference of the peaks, so a VCVS (E element, no load on either node) puts the drop on a node of the
    bench's top level, which Undine saves (an element's nodes) and the MAX / MIN read."""
    d, i = drop_node(index), index
    return [f"E_kit_ua{i} {d} 0 {net}_src {net}_pin 1",
            f".meas tran ua{i}_src AVG v({net}_src) {win}",
            f".meas tran ua{i}_pin AVG v({net}_pin) {win}",
            f".meas tran ua{i}_drop param='ua{i}_src-ua{i}_pin'",
            f".meas tran ua{i}_drop_max MAX v({d}) {win}",
            f".meas tran ua{i}_drop_min MIN v({d}) {win}"]


def kit_bench_intent(tile: P.Tile, b: Bench) -> dict:
    """The intent of a kit bench (the bench cell's own: what it is for)."""
    return {"version": 1, "notes": b.notes + f". Written by kit.tt gen from libs/{tile.lib}/tile.yaml; the specs that "
            "use it are the tile's (its intent seeds s_kit_*)."}


def kit_specs(tile: P.Tile) -> list[dict]:
    """Seed specs of the tile intent for the kit benches (written into a new top intent only; yours afterwards)."""
    out = [{"id": "s_kit_idd", "kind": "spec", "text": "VDPWR current while running (kit bench; set the limit)",
            "spec": {"measure": "idd", "testbench": f"tb_{tile.cell}_kit_supply", "max": 0.001,
                     "corners": ["tt"], "temps": [27]}},
           {"id": "s_kit_idd_off", "kind": "spec", "text": "VDPWR current with ena low (kit bench; set the limit)",
            "spec": {"measure": "idd_off", "testbench": f"tb_{tile.cell}_kit_ena", "max": 0.0001,
                     "corners": ["tt"], "temps": [27]}}]
    for p in tile.used("ua"):
        out.append({"id": f"s_kit_ua{p.index}", "kind": "spec",
                    "text": f"ua[{p.index}] ({p.net}): drop across the TT pin model (kit bench; set the limit)",
                    "spec": {"measure": f"abs(ua{p.index}_drop)", "testbench": f"tb_{tile.cell}_kit_pins",
                             "max": 0.005, "corners": ["tt"], "temps": [27]}})
    return out


# ------------------------------------------------------------------------------- comparison with a netlist view


def _norm(nets: dict[str, str]) -> tuple:
    return tuple(sorted((k, "nc_*" if str(v).startswith("nc_") else str(v)) for k, v in nets.items()))


def signature(netlist: dict) -> list[tuple]:
    """A netlist view's instances without their names: (symbol, props, pins) each, unconnected nets as nc_*."""
    out = []
    for inst in netlist.values():
        props = tuple(sorted((k, str(v)) for k, v in (inst.get("props") or {}).items()))
        pins = dict(inst.get("pins") or {})
        if inst["symbol"] == RES and set(pins) == {"P", "M"}:        # a resistor has no polarity
            a, b = sorted((str(pins["P"]), str(pins["M"])))
            pins = {"P": a, "M": b}
        out.append((inst["symbol"], props, _norm(pins)))
    return sorted(out)


def missing_from(bench: list[Inst], netlist: dict, rename: dict[str, str] | None = None) -> tuple[list, list]:
    """(kit instances the netlist lacks, netlist instances the kit does not make), ignoring instance names, comparing
    symbols, props and pin nets (`rename`: kit net -> the netlist's, for a bench with other node names)."""
    rn = rename or {}
    kit = signature({i.name: {"symbol": i.symbol, "props": i.props,
                              "pins": {k: rn.get(v, v) for k, v in i.pins.items()}} for i in bench})
    have = signature(netlist)
    left = list(have)
    miss = []
    for s in kit:
        if s in left:
            left.remove(s)
        else:
            miss.append(s)
    return miss, left
