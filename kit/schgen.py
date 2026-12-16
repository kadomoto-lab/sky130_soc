"""kit.schgen: the one writer of kit-owned schematics (generic benches, a blank tile's top), from scripts/ttlib.py's
Schematic. The examples keep their own writers until they migrate (plan, maintainer H1).

Every instance pin gets a net label (devices/lab_pin.sym) at the pin's exact position, so the drawing is fully
connected (Xschem's netlister and Undine both read it) without wires. Ports are ipin / opin / iopin symbols whose
`lab` is the net; their order is the subcircuit's pin order. Symbols resolve on the project's own symbol paths
(undine Project.symbol_paths: its libraries, .undine/deps, the PDK's xschem library, Xschem's devices).

    from kit.schgen import Schematic, sym_ref
    s = Schematic(PROJECT_DIR, "soc_tt_bgr", "tb_tt_bgr_ena")
    s.inst(sym_ref("soc_tt_bgr", "tt_bgr"), "x_tile", {"VDPWR": "VDPWR", "VGND": "0", ...})   # or ttlib's
    s.inst("devices/capa.sym", "C1", 1500, 0, {"p": "uo0", "m": "0"}, value="1p")             # x, y, conns order
    s.inst("devices/vsource.sym", "Vdd", {"p": "VDPWR", "m": "0"}, value="1.8")
    s.code("s1", ".param x=1")
    s.write(generator="kit.tt gen from tile.yaml")     # kit-owned: hash-guarded (kit.owners, sidecar)
    s.write(seed=True)                                 # design-owned (a top): written only if absent

Unknown symbol pins are an error (a typo must not leave a pin floating); pins left out get nc_<inst>_<pin> labels
(ttlib's behaviour), or are an error with allow_open=False. A net with one connection that is no port is an error.
Writes go to disk (plan 1.3: the HTTP API cannot replace a schematic); Undine picks the file up.
"""
from __future__ import annotations

import math
from pathlib import Path

from kit import owners
from kit.env import KitError

VERSION = "xschem version=3.4.5 file_version=1.2\n"


def sym_ref(lib: str, cell: str) -> str:
    """'<lib>/<cell>/<cell>.sym': how a schematic places a library cell (Undine's cellpath.sym_ref)."""
    from undine.store.cellpath import sym_ref as _sym_ref
    return _sym_ref(lib, cell)


def cell_file(lib_dir: Path, cell: str, suffix: str) -> Path:
    """lib_dir/<cell>/<cell><suffix> (Undine's cellpath.cell_file)."""
    from undine.store.cellpath import cell_file as _cell_file
    return _cell_file(Path(lib_dir), cell, suffix)


def _project(project_dir: Path):
    from undine.pdks.pdk import default_pdk_roots, discover
    from undine.store.project import Project
    return Project(Path(project_dir), discover(default_pdk_roots()), migrate=False)


def search_paths(project_dir: Path) -> list[Path]:
    """The project's symbol paths, as Undine resolves `lib/cell/cell.sym` and PDK / device symbols."""
    try:
        return list(_project(project_dir).symbol_paths())
    except Exception as e:                       # noqa: BLE001  (an unreadable project.json, no PDK found)
        raise KitError(f"cannot read the symbol paths of {project_dir}: {e}") from None


class Schematic:
    """One schematic: ports, instances (pins on labels), code blocks. x / y of inst() are optional: without them
    instances go on a grid in the order added."""

    COLW, ROWH = 400, 320

    def __init__(self, project_dir: Path, lib: str, cell: str, cols: int | None = None, paths: list[Path] | None = None):
        from undine.schematics import xschem
        self.project_dir = Path(project_dir)
        self.lib, self.cell = lib, cell
        self.lib_dir = self.project_dir / "libs" / lib
        self.resolver = xschem.SymbolResolver(paths or search_paths(self.project_dir))
        self.ports: list[tuple[str, str]] = []
        self.items: list[tuple[str, str, int | None, int | None, dict, dict, bool]] = []
        self.codes: list[tuple[str, str, str, dict]] = []
        self.cols = cols

    # ---- description
    def port(self, name: str, kind: str = "iopin") -> None:
        if kind not in ("ipin", "opin", "iopin"):
            raise KitError(f"{self.cell}: port {name}: kind is ipin, opin or iopin, not {kind!r}")
        if name in {n for n, _ in self.ports}:
            raise KitError(f"{self.cell}: port {name} given twice")
        self.ports.append((name, kind))

    def inst(self, sym: str, name: str, *args, conns: dict[str, str] | None = None, x: int | None = None,
             y: int | None = None, allow_open: bool = True, **props) -> None:
        """inst(sym, name, conns[, x, y]) or ttlib's order inst(sym, name, x, y, conns). Pins left out of conns get
        nc_<inst>_<pin> labels (ttlib.Schematic's behaviour) unless allow_open=False; an unknown pin is an error."""
        if len(args) == 3 and isinstance(args[2], dict):          # ttlib.Schematic: x, y, conns
            x, y, conns = args
        elif args and isinstance(args[0], dict) and len(args) in (1, 3):
            conns = args[0]
            if len(args) == 3:
                x, y = args[1], args[2]
        elif args:
            raise KitError(f"{self.cell}/{name}: inst(sym, name, conns[, x, y]) or inst(sym, name, x, y, conns)")
        conns = conns or {}
        if name in {it[1] for it in self.items}:
            raise KitError(f"{self.cell}: instance {name} given twice")
        if "as_" in props:
            props["as"] = props.pop("as_")
        self.items.append((sym, name, x, y, dict(conns), {k: str(v) for k, v in props.items()}, allow_open))

    def stdcell(self, kind: str, name: str, *args, vdd: str = "VDPWR", gnd: str = "VGND", **kw) -> None:
        """A sky130_fd_sc_hd cell (kind e.g. "buf_4") with its supply pins as properties, as ttlib.Schematic; the
        same argument orders as inst()."""
        self.inst(f"sky130_stdcells/{kind}.sym", name, *args, VGND=gnd, VNB=gnd, VPB=vdd, VPWR=vdd,
                  prefix="sky130_fd_sc_hd__", **kw)

    def code(self, name: str, text: str, shown: bool = True, **props) -> None:
        """A code block (devices/code_shown.sym or code.sym); props e.g. place="header"."""
        self.codes.append((name, text, "devices/code_shown.sym" if shown else "devices/code.sym",
                           {k: str(v) for k, v in props.items()}))

    # ---- drawing
    def build(self):
        from undine.schematics.schematic import sym_pins
        from undine.schematics.xschem import XComp, XFile
        f = XFile(version=VERSION)
        comps, labs = [], []
        for i, (pname, kind) in enumerate(self.ports):
            comps.append(XComp(f"devices/{kind}.sym", -400 if kind == "ipin" else -160, i * 40, 0, 0,
                               {"name": f"p{i + 1}", "lab": pname}))
        cols = self.cols or max(1, math.ceil(math.sqrt(max(1, len(self.items)))))
        nets: dict[str, int] = {}
        n = 0
        for k, (sym, name, x, y, conns, props, allow_open) in enumerate(self.items):
            if x is None or y is None:
                x, y = (k % cols) * self.COLW, (k // cols) * self.ROWH
            symf = self.resolver.load(sym, self.lib_dir)
            if symf is None:
                raise KitError(f"{self.cell}/{name}: symbol {sym} not found on the project's symbol paths")
            spins = sym_pins(symf)
            names = [p.name for p in spins]
            unknown = set(conns) - set(names)
            if unknown:
                raise KitError(f"{self.cell}/{name}: {sym} has no pin(s) {sorted(unknown)}; pins: {names}")
            missing = [p for p in names if p not in conns]
            if missing and not allow_open:
                raise KitError(f"{self.cell}/{name}: pins not connected: {missing} (allow_open=False)")
            comps.append(XComp(sym, x, y, 0, 0, {"name": name, **props}))
            for p in spins:
                net = conns.get(p.name, f"nc_{name}_{p.name}")
                n += 1
                rot, flip = ((1, 0) if p.y > 0 else (3, 0)) if abs(p.y) > abs(p.x) else ((0, 0) if p.x <= 0 else (0, 1))
                labs.append(XComp("devices/lab_pin.sym", x + p.x, y + p.y, rot, flip, {"name": f"l{n}", "lab": net}))
                nets[net] = nets.get(net, 0) + 1
        base_y = (math.ceil(len(self.items) / cols) + 1) * self.ROWH
        for i, (cname, text, sym, props) in enumerate(self.codes):
            comps.append(XComp(sym, -400 + i * 500, base_y, 0, 0,
                               {"name": cname, "only_toplevel": "false", **props, "value": text}))
        ports = {p for p, _ in self.ports}
        dangling = sorted(m for m, c in nets.items() if c == 1 and not m.startswith("nc_") and m not in ports
                          and m not in ("0", "GND"))
        if dangling:
            raise KitError(f"{self.cell}: nets with one connection: {dangling}")
        f.comps = comps + labs
        return f

    def text(self, note: str = "") -> str:
        from undine.schematics import xschem
        from undine.schematics.xschem import XText
        f = self.build()
        if note:
            f.texts = [XText(note, -400, -200, 0, 0, 0.5, 0.5, {})]
        return xschem.dump(f)

    def path(self) -> Path:
        return cell_file(self.lib_dir, self.cell, ".sch")

    def write(self, generator: str | None = None, *, seed: bool = False, note: str = "", adopt: bool = False) -> bool:
        """Writes <lib>/<cell>/<cell>.sch: kit-owned (generator given: hash-guarded, the hash in the library's
        .kit-hashes.json, the note names the generator) or design-owned (seed=True: only if absent). Returns whether
        the file was written."""
        if seed == bool(generator):
            raise KitError("write(generator=...) for a kit-owned schematic or write(seed=True) for a design-owned one")
        if generator and not note:
            note = f"{self.cell}: generated by {generator}, do not edit"
        text = self.text(note)
        if seed:
            return owners.seed_once(self.path(), text)
        return owners.write_generated(self.path(), text, generator, adopt=adopt)


def symbol_text(ports: list[tuple[str, str]], sides: dict[str, str] | None = None, extra_props: dict | None = None) -> str:
    """A box symbol for the ports (Undine's xschem.make_symbol). sides: port -> N / S / E / W."""
    from undine.schematics import xschem
    f = xschem.make_symbol(ports, sides)
    if extra_props:
        f.global_props.update(extra_props)
    return xschem.dump(f)


def write_symbol(lib_dir: Path, cell: str, ports: list[tuple[str, str]], sides: dict[str, str] | None = None,
                 extra_props: dict | None = None, *, generator: str | None = None, seed: bool = False,
                 adopt: bool = False) -> bool:
    """Writes <cell>.sym: kit-owned (generator) or seeded once (seed=True)."""
    if seed == bool(generator):
        raise KitError("write_symbol(generator=...) or write_symbol(seed=True)")
    p, text = cell_file(lib_dir, cell, ".sym"), symbol_text(ports, sides, extra_props)
    return owners.seed_once(p, text) if seed else owners.write_generated(p, text, generator, adopt=adopt)
