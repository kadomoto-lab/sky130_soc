"""`prepare`: everything that changes the tile's layout or library, in ONE changeset, for a person to review.

    python -m kit.tt libs/<lib>/tile.yaml prepare [--changeset ID] [--create-library] [--skip librelane,blocks,assemble]

1. feasibility (refused tiles stop here) and the kit's files (`gen` must have run: the macros' pins.cfg and flow
   blocks are on disk, unedited);
2. a changeset "kit.tt prepare <lib>" (env.changeset_open), or the open one --changeset names (env.use_changeset);
   with --create-library, for a library seeded on disk but not in project.json yet (kit.derive new-tile
   --no-changeset), its first call is create_library: the library and its layout are then ONE changeset, one apply;
3. the library's blocks hook (hooks.blocks, e.g. blocks.py: its own analog layouts), `blocks(ctx)`;
4. each macro (every kind: rtl, package and schematic): run_librelane on its flow, wait, import_layout of the run's
   GDS into the library (replace: the macro's own cells); for rtl / package also its gate-level schematic
   (kit.gatesch) into the working copy. A `source: schematic` macro (the SAR glue) is hardened the same way (LibreLane
   places and routes the schematic's netlist, no synthesis) but keeps its schematic: it is already the gate-level
   one. Its schematic must exist by then: written by the library (cells hook) or by the blocks hook of step 3;
5. the library's assemble hook (hooks.assemble, assemble.py: literal #48 tool calls), `assemble(ctx)`;
6. the state into <project>/.undine/kit/tt-<lib>.json and the line "changeset N open: review and apply".

The kit never applies (D8): a person reviews the changeset in Undine and applies it; then `finish`.

prepare is not idempotent: the assemble hook draws from an empty cell (tt_frame, place_cell by instance name, the
routes), so prepare refuses (before opening anything) when the tile cell has a layout already, in the project or in
--changeset's working copy (framed_layouts, K-10). `--skip assemble` re-hardens the macros only; to redraw, delete the
cell's layout in a changeset first; a small change to a framed tile is a changeset of its own.

One apply per tile (--create-library). A changeset's working copy is a snapshot of the project's files when it is
opened, so the library's files (tile.yaml, hooks, the RTL and flows `gen` wrote) must be on disk before prepare opens
it; a changeset new-tile opened before `gen` ran would not hold them. So the one-apply route does not continue a
new-tile changeset: new-tile --no-changeset seeds the files only, then `gen`, a commit, and `prepare
--create-library` opens the single changeset (create_library, blocks, macros, assembly). prepare refuses when another
open changeset already creates the library (its working copy's project.json lists it): apply or discard that one
first, or continue it with --changeset when it is this route's own.

A hook is a plain function of one argument, ctx (Ctx below):

    def assemble(ctx):
        ctx.call("tt_frame", tiles="1x2")                       # lib / cell / reason filled in
        ctx.call("place_cell", child="ana_cdac8", child_lib="sky130_ana_ip", x=112, y=5, rot=90, name="x_dac")
        ctx.call("tt_tie_row")

ctx.call(tool, **args) adds lib=ctx.lib, cell=ctx.cell (for the tools that take them, unless given) and a reason,
and returns the tool's answer (KitError when it refuses); ctx.changeset is the id, ctx.tile the parsed tile.yaml,
ctx.work the changeset's working copy (a folder; files a hook writes there are in the changeset), ctx.log(text).
"""
from __future__ import annotations

import importlib.util
import json
import time
from dataclasses import dataclass, field
from pathlib import Path

from kit import params as P
from kit.params import KitError
from kit.tt import feasibility, files, macros, pins as tp

STATE_DIR = (".undine", "kit")
NO_CELL = {"open_changeset", "list_changesets", "get_changeset", "create_library", "run_librelane",
           "get_librelane_result", "import_layout", "run_checks", "wait_for", "batch"}
NO_LIBCELL_ARGS = {"run_librelane", "get_librelane_result", "run_checks", "open_changeset", "wait_for", "create_library",
                   "batch"}                 # batch takes ops and reason only: each op gets lib / cell (_fill)
STEPS = ("blocks", "librelane", "assemble")


def _env():
    try:
        from kit import env
    except Exception as e:                  # noqa: BLE001
        raise KitError(f"kit/env.py is missing or broken ({e}): it is the kit core's (track T1)") from None
    return env


def state_file(tile: P.Tile) -> Path:
    """<project>/.undine/kit/tt-<lib>.json (tt-<lib>-<stem>.json for a tile file not named tile.yaml)."""
    stem = "" if tile.path.name == "tile.yaml" else f"-{tile.path.stem}"
    return tile.project_dir.joinpath(*STATE_DIR) / f"tt-{tile.lib}{stem}.json"


def read_state(tile: P.Tile) -> dict:
    f = state_file(tile)
    try:
        return json.loads(f.read_text()) if f.is_file() else {}
    except ValueError:
        raise KitError(f"{f}: not JSON (delete it: it only records the last prepare's changeset)") from None


def write_state(tile: P.Tile, st: dict) -> None:
    f = state_file(tile)
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(st, indent=1) + "\n")


@dataclass
class Ctx:
    tile: P.Tile
    changeset: str
    work: Path
    reason: str
    calls: list = field(default_factory=list)
    lines: list = field(default_factory=list)
    dry: bool = False

    @property
    def lib(self) -> str:
        return self.tile.lib

    @property
    def cell(self) -> str:
        return self.tile.cell

    def log(self, text: str) -> None:
        self.lines.append(text)
        print(text, flush=True)

    def _fill(self, tool: str, args: dict) -> dict:
        if tool not in NO_LIBCELL_ARGS:
            args.setdefault("lib", self.lib)
            if tool not in NO_CELL:
                args.setdefault("cell", self.cell)
        return args

    def call(self, tool: str, **args) -> dict:
        self._fill(tool, args)
        if tool == "batch":                     # no top-level lib (the tool has none); the ops' own lib / cell kept
            args["ops"] = [{**op, "args": self._fill(op.get("tool"), dict(op.get("args") or {}))}
                           if isinstance(op, dict) else op for op in args.get("ops") or []]
        if tool not in ("run_librelane", "get_librelane_result", "run_checks", "wait_for"):
            args.setdefault("reason", self.reason)
        self.calls.append({"tool": tool, "args": args})
        if self.dry:
            self.log(f"  (dry) {tool} {json.dumps(args)[:200]}")
            return {}
        out = _env().call(tool, **args)
        self.log(f"  {tool}: {_short(out)}")
        return out


def _short(out: dict) -> str:
    for k in ("note", "summary", "result", "id", "job"):
        if k in out:
            return str(out[k])[:160]
    return json.dumps(out)[:160]


def load_hook(tile: P.Tile, name: str):
    """The function `name` of the library's hooks.<name> file (None when tile.yaml names none)."""
    rel = tile.hooks.get(name)
    if not rel:
        return None
    f = tile.lib_dir / rel
    if not f.is_file():
        raise KitError(f"hooks.{name}: {f.relative_to(tile.project_dir)} does not exist")
    spec = importlib.util.spec_from_file_location(f"kit_hook_{tile.lib}_{name}", f)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    fn = getattr(mod, name, None)
    if not callable(fn):
        raise KitError(f"{f.relative_to(tile.project_dir)} has no function {name}(ctx)")
    return fn


def library_registered(tile: P.Tile) -> bool:
    """Whether project.json lists the tile's library (a new-tile changeset not applied yet: it does not)."""
    try:
        libs = json.loads((tile.project_dir / "project.json").read_text()).get("libraries") or {}
    except (OSError, ValueError):
        return False
    return tile.lib in libs


def libraries_of(project_dir: Path) -> dict:
    try:
        return json.loads((Path(project_dir) / "project.json").read_text()).get("libraries") or {}
    except (OSError, ValueError):
        return {}


def open_changesets_creating(tile: P.Tile) -> list[str]:
    """The open changesets of the project whose working copy lists the tile's library while project.json does not
    (a new-tile changeset, or an earlier prepare --create-library), from the records <project>/changesets/<id>.json."""
    out = []
    for rec in sorted((tile.project_dir / "changesets").glob("*.json")):
        try:
            meta = json.loads(rec.read_text())
        except (OSError, ValueError):
            continue
        cid = meta.get("id") or rec.stem
        if meta.get("status") != "open":
            continue
        if tile.lib in libraries_of(work_dir(cid, tile.project_dir)):
            out.append(cid)
    return out


def check_kit_files(tile: P.Tile) -> list[str]:
    """What `gen` has to (re)write before prepare: the macros' pins.cfg and flow blocks as tile.yaml says now."""
    out = []
    for m in tile.macros:
        cfg = tile.project_dir / "flows" / f"{m.flow}.pins.cfg"
        if not cfg.is_file() or cfg.read_text() != macros.pins_cfg(tile, m):
            out.append(f"flows/{cfg.name} is missing or not what tile.yaml gives: run gen")
        flow = tile.project_dir / "flows" / f"{m.flow}.yaml"
        if not flow.is_file():
            out.append(f"flows/{flow.name} is missing: run gen")
            continue
        text = flow.read_text()
        if macros.find_blocks(text):
            try:
                if macros.update_flow(tile, m, text) != text:
                    out.append(f"flows/{flow.name}: its kit blocks are not what tile.yaml gives: run gen")
            except KitError as e:
                out.append(str(e))
    return out


def _macro(ctx: Ctx, m: P.Macro, poll_s: float) -> None:
    env = _env()
    ctx.log(f"macro {m.cell}: run_librelane flow {m.flow}")
    if ctx.dry:
        ctx.call("run_librelane", flow=m.flow)
        ctx.call("import_layout", job="<job>", replace=[m.cell])
        return
    job = ctx.call("run_librelane", flow=m.flow).get("job")
    if not job:
        raise KitError(f"run_librelane {m.flow} gave no job id")
    t0 = time.time()
    st = env.wait_job(job, poll_s=poll_s, changeset=ctx.changeset)
    ctx.log(f"  LibreLane {job}: {st.get('state')} after {(time.time() - t0) / 60:.0f} min")
    if st.get("state") != "done":
        raise KitError(f"LibreLane {job} of {m.flow} ended {st.get('state')}: get_librelane_result {job} says why "
                       f"(the changeset {ctx.changeset} stays open: fix and run prepare --changeset {ctx.changeset} "
                       "again)")
    res = ctx.call("get_librelane_result", job=job)
    for k in ("drc", "lvs", "antenna", "setup_violations", "hold_violations"):
        v = (res.get("metrics") or res).get(k)
        if v not in (None, 0, "0"):
            ctx.log(f"  note: {m.flow} {k} = {v}")
    ctx.call("import_layout", job=job, replace=[m.cell])
    if m.kind == "schematic":
        ctx.log(f"  {m.cell}: source schematic, its schematic is the gate-level one (no kit.gatesch)")
        return
    nl = tile_netlist(ctx.tile, job, m.cell, work=ctx.work)
    if nl is None:
        ctx.log(f"  no final netlist of {m.cell} in runs/{job}: its gate-level schematic is not written")
        return
    try:
        from kit import gatesch
    except Exception as e:              # noqa: BLE001
        raise KitError(f"kit/gatesch.py is missing or broken ({e}) (track T1)") from None
    st = gatesch.generate(m.cell, ctx.lib, nl, project_dir=ctx.work, adopt=True)
    ctx.log(f"  gate-level schematic {st.get('schematic')}: {st.get('instances')} cells"
            + (f"; PROBLEMS {st['problems']}" if st.get("problems") else ""))


def tile_netlist(tile: P.Tile, job: str, cell: str, work: Path | None = None) -> Path | None:
    """The final netlist of a LibreLane job: in the changeset's working copy (work) first, where a job started in
    the changeset runs, then in the project."""
    dirs = ([Path(work) / "runs" / job] if work else []) + [tile.project_dir / "runs" / job]
    for d in dirs:
        hits = sorted(d.glob(f"**/final/nl/{cell}.nl.v"))
        if hits:
            return hits[-1]
    return None


LAYOUT_EXT = (".oas", ".gds")


def framed_layouts(tile: P.Tile, changeset: str | None = None, dry: bool = False) -> list[str]:
    """The tile cell's layout files that exist already: in the project, and in --changeset's working copy (an earlier
    prepare's assemble may have drawn there). assemble.py draws from an empty cell (tt_frame, place_cell by name ...),
    so prepare does not run it on a framed tile (K-10)."""
    out = [f"libs/{tile.lib}/{tile.cell}/{tile.cell}{e}" for e in LAYOUT_EXT
           if (tile.lib_dir / tile.cell / f"{tile.cell}{e}").is_file()]
    if changeset and not dry:
        try:
            w = work_dir(changeset)
        except Exception:                   # noqa: BLE001 - no server: the project's files decide
            w = None
        if w is not None:
            out += [f"{changeset}: libs/{tile.lib}/{tile.cell}/{tile.cell}{e}" for e in LAYOUT_EXT
                    if (w / "libs" / tile.lib / tile.cell / f"{tile.cell}{e}").is_file()]
    return out


def already_framed(tile: P.Tile, framed: list[str]) -> str:
    return (f"{tile.cell} has a layout already ({', '.join(framed)}): prepare runs the assemble hook on an empty cell "
            "only (tt_frame, place_cell by name and the routes would be drawn a second time; it is not idempotent). "
            "Re-harden the macros with --skip assemble, or delete the cell's layout in a changeset first and run "
            "prepare again; a small change to a framed tile is a changeset of its own (literal tool calls); no "
            "changeset was opened")


def work_dir(cid: str, project_dir: Path | None = None) -> Path:
    """The changeset's working copy of the project: <root>/.changesets/<project>/<id>/work (and the project's folder
    in it when the project is a subdirectory of its repository). project_dir: the project (default env's)."""
    env = _env()
    rel = Path(project_dir or env.PROJECT_DIR).resolve()
    root = Path(env.UNDINE_ROOT) / ".changesets" / (rel.name if project_dir else env.PROJECT) / cid / "work"
    # the project is the repository's top (sky130_soc) or a folder in it: the working copy mirrors that
    try:
        import subprocess
        top = subprocess.run(["git", "-C", str(rel), "rev-parse", "--show-toplevel"], capture_output=True,
                             text=True).stdout.strip()
        if top and Path(top).resolve() != rel:
            return root / rel.relative_to(Path(top).resolve())
    except (OSError, ValueError):
        pass
    return root


def run(tile_path, changeset: str | None = None, skip: str = "", dry: bool = False, poll_s: float = 30,
        create_library: bool = False) -> str:
    tile = tp.load(tile_path)
    skips = {s.strip() for s in skip.split(",") if s.strip()}
    bad = skips - set(STEPS)
    if bad:
        raise KitError(f"--skip {','.join(sorted(bad))}: the steps are {', '.join(STEPS)}")
    registered = library_registered(tile)
    if create_library and registered:
        raise KitError(f"--create-library: library {tile.lib} is in project.json already; run prepare without it")
    if not registered and not create_library:
        raise KitError(f"library {tile.lib} is not in project.json yet: apply the changeset that creates it (kit.derive "
                       f"new-tile) first, in Undine; or, for one apply per tile, seed it with `kit.derive new-tile "
                       f"--no-changeset` and run prepare --create-library (it creates the library in its own "
                       "changeset); no changeset was opened")
    creating = [] if dry or registered else [c for c in open_changesets_creating(tile) if c != changeset]
    if creating:
        raise KitError(f"open changeset{'s' * (len(creating) > 1)} {', '.join(creating)} already create{'s' * (len(creating) == 1)} "
                       f"library {tile.lib}: apply or discard {'it' if len(creating) == 1 else 'them'} in Undine first "
                       f"(or continue the one an earlier prepare --create-library opened with --changeset ID); no changeset "
                       "was opened")
    if create_library and changeset and not dry:
        # continue only this route's own changeset: one prepare --create-library opened after gen (its state records
        # it). A new-tile changeset, opened before gen, lacks the flows / pins.cfg / glue RTL gen writes (review K 2).
        prev = read_state(tile)
        if prev.get("changeset") != changeset or not prev.get("creates_library"):
            raise KitError(f"--create-library --changeset {changeset}: {changeset} is not the changeset a prepare "
                           f"--create-library of {tile.lib} opened (.undine/kit/tt-{tile.lib}.json records "
                           f"{prev.get('changeset') or 'none'}{'' if prev.get('creates_library') else ', not creating the library'}); "
                           f"a new-tile changeset was opened before gen wrote the flows: apply or discard {changeset} "
                           "in Undine, then run prepare --create-library without --changeset; no changeset was used")
    rep = feasibility.check(tile)
    if not rep.ok:
        raise KitError("not feasible:\n" + rep.text())
    todo = check_kit_files(tile)
    if todo:
        raise KitError("the kit's files are not up to date:\n  " + "\n  ".join(todo))
    framed = [] if "assemble" in skips or not tile.hooks.get("assemble") else framed_layouts(tile, changeset, dry)
    if framed and not dry:
        raise KitError(already_framed(tile, framed))
    env = None if dry else _env()
    rel = f"libs/{tile.lib}/{tile.path.name}"
    title = f"kit.tt prepare {tile.lib}" + ("" if tile.path.name == "tile.yaml" else f" ({tile.path.name})")
    if dry:
        cid = changeset or "<new>"
    elif changeset:
        env.use_changeset(changeset)
        cid = changeset
    else:
        prev = read_state(tile)
        if prev.get("changeset") and env.changeset_state(prev["changeset"]) == "open":
            raise KitError(f"changeset {prev['changeset']} of an earlier prepare is still open: review and apply "
                           f"(or discard) it, or continue it with --changeset {prev['changeset']}")
        cid = env.changeset_open(title, f"{title}: blocks, macros, assembly from {rel}")
    ctx = Ctx(tile, cid, work_dir(cid) if not dry else tile.project_dir, f"{title} ({rel})",
              dry=dry)
    ctx.log(f"changeset {cid}: {title}")
    if framed:
        ctx.log("warning: " + already_framed(tile, framed))
    st = {"changeset": cid, "lib": tile.lib, "cell": tile.cell, "opened": time.strftime("%Y-%m-%dT%H:%M:%S"),
          "steps": []}
    if create_library:
        st["creates_library"] = True
    if not dry:
        write_state(tile, st)
    if create_library:
        if not dry and tile.lib in libraries_of(ctx.work):
            ctx.log(f"create_library: {tile.lib} exists in the working copy of {cid} already")
        else:
            ctx.call("create_library", name=tile.lib)

    def step(name: str, fn):
        if name in skips:
            ctx.log(f"{name}: skipped (--skip)")
            return
        fn()
        st["steps"].append(name)
        if not dry:
            write_state(tile, st)

    def blocks():
        h = load_hook(tile, "blocks")
        if h is None:
            ctx.log("blocks: no hooks.blocks")
            return
        ctx.log(f"blocks: {tile.hooks['blocks']}")
        h(ctx)

    def librelane():
        hard = list(tile.macros)
        if not hard:
            ctx.log("macros: none to harden")
        for m in hard:
            _macro(ctx, m, poll_s)

    def assemble():
        h = load_hook(tile, "assemble")
        if h is None:
            ctx.log("assemble: no hooks.assemble (the tile is not drawn)")
            return
        ctx.log(f"assemble: {tile.hooks['assemble']}")
        h(ctx)

    step("blocks", blocks)
    step("librelane", librelane)
    step("assemble", assemble)
    st["calls"] = len(ctx.calls)
    st["finished"] = time.strftime("%Y-%m-%dT%H:%M:%S")
    if not dry:
        write_state(tile, st)
    for w in [f for f in rep.findings if not f.refuse]:
        ctx.log(f"feasibility warning [{w.rule}]: {w.text}")
    return (f"changeset {cid} open: review and apply\n"
            f"  (Undine: Changesets, {title}; {len(ctx.calls)} tool calls. The kit never applies it. After applying: "
            f"python -m kit.tt {rel} finish)\n")
