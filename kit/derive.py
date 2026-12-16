"""kit.derive: start a design from this repository (plan section 1.2). No Undine change; the kit's own chores.

    python -m kit.derive --project NAME [--fresh] [--no-commit]   # a fresh fork/clone: project.json "name" (must
                                                                   # equal the folder), git-setup, pkg sync, doctor
    python -m kit.derive doctor [--json]                           # six checks, each with the exact fix
    python -m kit.derive new-tile LIB --blank [--tiles 1x2] [--top tt_um_<handle>_<x>] [--cell CELL]
    python -m kit.derive new-tile LIB --like soc_tt_sar|soc_tt_pll [--top ...] [--cell CELL]
    python -m kit.derive new-tile LIB (--blank | --like EX) --no-changeset ...   # seed only: one apply per tile, with
                                                                   # `kit.tt ... prepare --create-library`
    python -m kit.derive new-soc LIB --like soc_cf_mcu [--prefix P] [--design NAME] [--id 0x..] [--ram-words N]
    python -m kit.derive drop LIB --yes                            # remove a library (warns about upstream pulls)

new-tile / new-soc open a changeset with create_library (the library exists once a person applies it in Undine; the
kit never applies) and seed the library's files on disk, design-owned from then on: tile.yaml, assemble.py, info.md
and README.md from kit/tt/templates/blank/ (`{{lib}}`, `{{cell}}`, `{{top_module}}`, `{{tiles}}`, `{{project}}`,
`{{author}}`, `{{title}}` replaced), or from the example for --like. Cells are never copied: a new tile starts empty
and gets its blocks with `python -m kit.tt libs/<lib>/tile.yaml prepare`.

new-tile --no-changeset seeds the same files and opens nothing: `kit.tt <tile.yaml> prepare --create-library` then
creates the library in its own changeset, so the library and its layout are one changeset and one apply (a scratch
library, a migration). Two changesets (new-tile's, then prepare's) remain the default.

`python3 kit/derive.py ...` works too (the kit's parent folder is put on sys.path). Both need Undine's Python
environment for the server and CLI steps (kit/README.md, 'Running the kit').

A clone made inside a running server's root is seen by it at once: its netlist watch may rewrite tracked
*.netlist.yaml before `--project` installs the dependencies (their instances are dropped). `--project` therefore
lists every tracked file that changed apart from project.json and history/ and gives the `git checkout` that
restores them (once the dependencies are installed they stay clean). Cloning outside the root, running
`--project` there and then moving the folder in avoids it.
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

if __package__ in (None, ""):                     # python3 kit/derive.py
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from kit import env, owners  # noqa: E402
from kit.env import KitError  # noqa: E402

NAME = re.compile(r"^[A-Za-z0-9_][A-Za-z0-9_.+-]*$")      # Undine's check_name (projects and libraries)
TOP = re.compile(r"^tt_um_[A-Za-z0-9_]+$")                 # TT's top_module (checks/tapeout.py tt_top)
PREFIX = re.compile(r"^[a-z][a-z0-9_]*$")
TILE_EXAMPLES = ("soc_tt_sar", "soc_tt_pll")
SOC_EXAMPLES = ("soc_cf_mcu",)
TEMPLATE_FILES = ("tile.yaml", "assemble.py", "info.md", "README.md")


def say(*a) -> None:
    print(*a, flush=True)


def _git(d: Path, *args: str, check: bool = True) -> subprocess.CompletedProcess:
    r = subprocess.run(["git", "-C", str(d), *args], capture_output=True, text=True)
    if check and r.returncode:
        raise KitError(f"git {' '.join(args)}: {r.stderr.strip() or r.stdout.strip()}")
    return r


def _project_json(d: Path) -> dict:
    try:
        return json.loads((d / "project.json").read_text())
    except (OSError, ValueError) as e:
        raise KitError(f"{d}/project.json cannot be read: {e}") from None


def _save_project_json(d: Path, meta: dict) -> None:
    (d / "project.json").write_text(json.dumps(meta, indent=2) + "\n")      # as Undine writes it


# ------------------------------------------------------------------------------------------------ --project


def set_project(name: str, *, fresh: bool = False, commit: bool = True, project_dir: Path | None = None) -> int:
    """A fresh fork or clone: project.json "name" = NAME (the folder must already be NAME), --fresh drops the
    template's history/*.jsonl, a commit of that, `undine git-setup`, `undine pkg sync`, then doctor."""
    d = Path(project_dir or env.PROJECT_DIR)
    if not NAME.match(name):
        raise KitError(f"project name {name!r}: letters, digits, _ . + - (starting with a letter, digit or _)")
    if d.name != name:
        raise KitError(f"this checkout's folder is {d.name!r}, not {name!r}; Undine finds a project by its folder "
                       f"and needs project.json's name to match it: clone (or move) it to {d.parent / name} and run "
                       f"`python -m kit.derive --project {name}` there")
    meta = _project_json(d)
    old = meta.get("name")
    changed = []
    if old != name:
        meta["name"] = name
        _save_project_json(d, meta)
        changed.append("project.json")
        say(f"project.json: name {old!r} -> {name!r}")
    else:
        say(f"project.json: name is {name!r} already")
    in_git = _git(d, "rev-parse", "--show-toplevel", check=False).returncode == 0
    if fresh:
        hist = sorted((d / "history").glob("*.jsonl")) if (d / "history").is_dir() else []
        tracked = [p for p in hist if in_git and _git(d, "ls-files", "--error-unmatch", str(p), check=False).returncode == 0]
        if tracked:
            _git(d, "rm", "-q", "--", *[str(p) for p in tracked])
        for p in hist:
            p.unlink(missing_ok=True)
        if hist:
            changed.append("history/")
            say(f"--fresh: removed {len(hist)} history/*.jsonl of the template")
    if commit and changed and in_git:
        head = _git(d, "rev-parse", "--short", "HEAD", check=False).stdout.strip() or "?"
        _git(d, "add", "--", "project.json")
        r = _git(d, "commit", "-q", "-m", f"Derive {name} from {old}@{head}\n\nkit.derive --project{' --fresh' if fresh else ''}: "
                 f"project.json name{' and the template history removed' if fresh else ''}.", check=False)
        if r.returncode == 0:
            say("committed: " + _git(d, "log", "-1", "--format=%h %s").stdout.strip())
        else:
            why = (r.stderr or r.stdout).strip()
            why = ("git has no user identity (git config user.name / user.email)" if "identity" in why else
                   why.splitlines()[0][:200] if why else f"exit {r.returncode}")
            say(f"not committed: {why}; project.json is staged: commit it yourself before applying a changeset")
    elif changed and not commit:
        say("not committed (--no-commit): commit project.json before applying a changeset")
    for args in (("git-setup", name), ("pkg", "sync", name)):
        say(f"$ {env.fix_cmd(*args)}")
        r = env.undine_cli(*args)
        out = r.stdout.strip()
        if out:
            say("  " + "\n  ".join(out.splitlines()[-12:]))
        if r.returncode:
            raise KitError(f"`{env.fix_cmd(*args)}` failed ({r.returncode})")
    say("")
    rc = doctor(project_dir=d)
    changed_files = _tracked_changes(d) if in_git else []
    if changed_files:
        say("")
        say(f"FAIL: {len(changed_files)} tracked file(s) of the template changed in this fresh checkout, e.g. "
            + ", ".join(changed_files[:6]) + (" ..." if len(changed_files) > 6 else ""))
        say("  (most likely a running Undine server rewrote netlists before the dependencies were installed)")
        say(f"  fix: git -C {d} checkout -- " + " ".join(sorted({f.split('/', 1)[0] for f in changed_files})
                                                       if len(changed_files) > 20 else changed_files))
        rc = rc or 1
    return rc


def _tracked_changes(d: Path) -> list[str]:
    """Tracked files that differ from HEAD (working tree or index), apart from what --project itself changes."""
    r = _git(d, "status", "--porcelain", "--untracked-files=no", check=False)
    out = []
    for ln in r.stdout.splitlines():
        path = ln[3:].split(" -> ")[-1].strip('"')
        if path == "project.json" or path.startswith("history/"):
            continue
        out.append(path)
    return out


# ------------------------------------------------------------------------------------------------ doctor


def doctor(project_dir: Path | None = None, as_json: bool = False) -> int:
    checks = env.doctor_checks(project_dir=project_dir)
    if as_json:
        print(json.dumps([{"name": c.name, "ok": c.ok, "fix": c.fix, "detail": c.detail} for c in checks], indent=1))
    else:
        d = Path(project_dir or env.PROJECT_DIR)
        say(f"kit doctor: {d} (Undine {env.UNDINE_URL}, root {env.UNDINE_ROOT}, min Undine {env.MIN_UNDINE})")
        for i, c in enumerate(checks, 1):
            say(f"  {i}. [{'ok' if c.ok else 'FAIL'}] {c.name}: {c.detail}")
            if not c.ok:
                say(f"       fix: {c.fix}")
        bad = sum(not c.ok for c in checks)
        say(f"{len(checks) - bad}/{len(checks)} ok" + ("" if not bad else f"; {bad} to fix (above)"))
    return 0 if all(c.ok for c in checks) else 1


# ------------------------------------------------------------------------------------------------ templates

def render(text: str, values: dict) -> str:
    """Replaces `{{key}}` (spaces allowed inside the braces) with values[key]; an unknown key is an error."""
    def sub(m):
        k = m.group(1)
        if k not in values:
            raise KitError(f"template placeholder {{{{{k}}}}} is unknown (known: {', '.join(sorted(values))})")
        return str(values[k])
    return re.sub(r"\{\{\s*([A-Za-z_][A-Za-z0-9_]*)\s*\}\}", sub, text)


def blank_templates() -> tuple[dict[str, str], str]:
    """{file: template text} from kit/tt/templates/blank/ (kit.tt's), and where they came from. No second copy
    here (D3): a kit without them is broken, and new-tile says so."""
    d = env.KIT_DIR / "tt" / "templates" / "blank"
    missing = [f for f in TEMPLATE_FILES if not (d / f).is_file()]
    if missing:
        raise KitError(f"{d} lacks {', '.join(missing)}: the kit is incomplete (restore kit/tt/templates/blank/ from "
                       "the template repository)")
    try:
        where = str(d.relative_to(env.PROJECT_DIR))
    except ValueError:
        where = str(d)
    return {f: (d / f).read_text() for f in TEMPLATE_FILES}, where


def _check_tiles(tiles: str) -> None:
    try:
        from undine.checks import tapeout
    except ImportError as e:
        raise KitError(f"the undine package is not importable ({e}): run the kit in Undine's environment") from None
    try:
        tapeout.tt_template(tiles)
    except ValueError as e:
        raise KitError(str(e)) from None


def _check_new_lib(d: Path, lib: str) -> None:
    if not NAME.match(lib):
        raise KitError(f"library name {lib!r}: letters, digits, _ . + - (starting with a letter, digit or _)")
    libs = _project_json(d).get("libraries") or {}
    if lib in libs:
        raise KitError(f"library {lib} exists in project.json: choose another name (or `drop` it first)")
    ld = d / "libs" / lib
    if ld.exists() and any(ld.iterdir()):
        raise KitError(f"{ld} exists and is not empty: move it away or choose another name")


def _open_with_library(lib: str, title: str, why: str) -> tuple[str, str | None]:
    """A changeset holding create_library(lib); (its id, the review URL)."""
    cid = env.changeset_open(title, reason=why)
    env.call("create_library", name=lib, reason=why)
    try:
        url = env._client().review_url(cid)
    except Exception:                    # noqa: BLE001  (only for the message)
        url = None
    return cid, url


def _replace_top_keys(text: str, values: dict[str, str]) -> str:
    """Sets the top-level `key: value` lines of a YAML text (comments and the rest kept)."""
    for k, v in values.items():
        pat = re.compile(rf"^{re.escape(k)}:[^\n#]*(#.*)?$", re.M)
        if pat.search(text):
            text = pat.sub(lambda m: f"{k}: {v}" + (f"  {m.group(1)}" if m.group(1) else ""), text, count=1)
        else:
            text = text.rstrip("\n") + f"\n{k}: {v}\n"
    return text


def _yaml_top(text: str, key: str) -> str | None:
    m = re.search(rf"^{re.escape(key)}:\s*([^\s#]+)", text, re.M)
    return m.group(1).strip("\"'") if m else None


def _rename_macros(text: str, ex_cell: str | None, cell: str) -> tuple[str, dict[str, str]]:
    """The example's tile.yaml with its macros' names (cell, flow, and the paths naming them) given the new tile's
    cell as prefix: tt_sar8_glue -> <cell>_glue (else <cell>_<name>, a shared tt_ dropped). Macro cells and flows are by name, and flows/
    is flat: a copy keeping them would make gen rewrite the example's flows/<flow>.* and prepare import a cell of the
    example's name into the new library (review K 3). Returns (text, {old: new})."""
    m = re.search(r"^macros:[^\n]*\n((?:[ \t#].*\n|\n)*)", text, re.M)
    if not m:
        return text, {}
    block = m.group(1)
    names = []
    for k in re.finditer(r"^\s*(?:-\s*)?(?:cell|flow):\s*[\"']?([A-Za-z0-9_]+)", block, re.M):
        if k.group(1) not in names:
            names.append(k.group(1))
    renamed = {}
    for n in names:
        if ex_cell and n.startswith(ex_cell) and n != ex_cell:
            new = cell + n[len(ex_cell):]                       # tt_sar8_glue -> tt_adc_glue
        elif n.startswith("tt_") and cell.startswith("tt_"):
            new = f"{cell}_{n[3:]}"                             # tt_pll_glue -> tt_clk_pll_glue
        else:
            new = f"{cell}_{n}"
        if new != n:
            renamed[n] = new
    for a, b in renamed.items():
        block = re.sub(rf"(?<![A-Za-z0-9_]){re.escape(a)}(?![A-Za-z0-9_])", b, block)
    return text[:m.start(1)] + block + text[m.end(1):], renamed


def _move_lib_refs(text: str, like: str, lib: str, ex_cell: str | None, cell: str,
                   renamed: dict[str, str]) -> tuple[str, list[str]]:
    """The example's tile.yaml with its references to cells of the example's own library (`blocks:` entries such as
    soc_tt_sar/sar_decap, `sim.postlayout.extracted`, `sim.stand_ins`) moved to the new library: <like>/<x> ->
    <lib>/<x>, the example's tile cell and renamed macros by their new names. The new library's blocks hook builds
    them (a copy that kept them would place and extract the example's cells). Package references (sky130_ana_ip/...),
    paths (libs/<like>/...) and comments are kept. Returns (text, ["old -> new", ...])."""
    moved: list[str] = []

    def sub(m):
        x = m.group(1)
        new = f"{lib}/{cell if x == ex_cell else renamed.get(x, x)}"
        if f"{like}/{x} -> {new}" not in moved:
            moved.append(f"{like}/{x} -> {new}")
        return new
    pat = re.compile(rf"(?<![A-Za-z0-9_./-]){re.escape(like)}/([A-Za-z0-9_$+-]+)")
    out = []
    for ln in text.split("\n"):                 # comments are left as they are (they cite the example)
        if ln.lstrip().startswith("#"):
            out.append(ln)
            continue
        code, sep, comment = ln.partition(" #")
        out.append(pat.sub(sub, code) + sep + comment)
    return "\n".join(out), moved


def like_record(d: Path, lib: str) -> Path:
    """<project>/.undine/kit/like-<lib>.json: which example new-tile --like copied and its macro renames, so that
    `kit.tt gen` seeds a new flow with the example flow's own settings (kit/tt/gen.py)."""
    return d / ".undine" / "kit" / f"like-{lib}.json"


def _skeleton(key: str, name: str, ex: str, lib: str) -> str:
    """A hook file that defines the function kit.tt calls (tile.yaml hooks.<key>: `<key>(ctx)`, kit/tt/prepare.py)
    and refuses until it is written."""
    return (f'"""{lib}/{name}: the {key} hook of {lib} (tile.yaml hooks.{key}), to write. kit.tt calls {key}(ctx);\n'
            f'ctx.call(tool, **args) is one Undine tool call with lib / cell / reason filled in (kit/tt/prepare.py).\n'
            f'Its counterpart in the example is libs/{ex}/{name}: read it, do not import it (a fork may drop the\n'
            f'examples)."""\n\n\n'
            f'def {key}(ctx):\n'
            f'    raise NotImplementedError("libs/{lib}/{name}: write the {key} hook (or remove hooks.{key} from '
            f'tile.yaml)")\n')


def new_tile(lib: str, *, blank: bool, like: str | None, tiles: str | None, top: str | None, cell: str | None,
             author: str | None, title: str | None, dry_run: bool = False, project_dir: Path | None = None,
             changeset: bool = True) -> int:
    d = Path(project_dir or env.PROJECT_DIR)
    if blank == bool(like):
        raise KitError("new-tile needs --blank or --like EX (one of them)")
    _check_new_lib(d, lib)
    cell = cell or (lib[4:] if lib.startswith("soc_") else lib)
    if not NAME.match(cell) or cell == lib:
        raise KitError(f"cell name {cell!r}: give --cell (a neutral name; top_module sets tt_um_<...> at export, D4)")
    if top is None:
        top = "tt_um_" + re.sub(r"^tt_", "", cell)
        say(f"note: --top not given, top_module {top}: TT needs it unique, tt_um_<your handle>_<name> (edit tile.yaml)")
    if not TOP.match(top):
        raise KitError(f"--top {top!r}: tt_um_ then letters, digits, _ (TT's top_module)")
    values = {"lib": lib, "cell": cell, "top_module": top, "project": d.name, "author": author or "your-name",
              "title": title or f"{cell} tile"}
    files: dict[str, str] = {}
    if blank:
        values["tiles"] = tiles or "1x2"
        _check_tiles(values["tiles"])
        tpl, source = blank_templates()
        files = {f: render(t, values) for f, t in tpl.items()}
    else:
        if like not in TILE_EXAMPLES:
            raise KitError(f"--like {like}: one of {', '.join(TILE_EXAMPLES)}")
        ex = d / "libs" / like
        ty = ex / "tile.yaml"
        if not ty.is_file():
            raise KitError(f"{ty} is missing: the example has no tile.yaml yet (it migrates to the kit in P2); start "
                           "with --blank")
        text = ty.read_text()
        ex_cell, ex_top = _yaml_top(text, "cell"), _yaml_top(text, "top_module")
        values["tiles"] = tiles or _yaml_top(text, "tiles") or "1x2"
        _check_tiles(values["tiles"])
        text, renamed = _rename_macros(text, ex_cell, cell)
        text, moved = _move_lib_refs(text, like, lib, ex_cell, cell, renamed)
        files["tile.yaml"] = _replace_top_keys(text, {"project": d.name, "lib": lib, "cell": cell, "top_module": top,
                                                      "tiles": values["tiles"]})
        hooks = re.search(r"^hooks:\s*\{([^}]*)\}", text, re.M)
        hook_files = [tuple(x.strip() for x in h.split(":", 1)) for h in hooks.group(1).split(",") if ":" in h] \
            if hooks else []
        for key, hf in hook_files or [("assemble", "assemble.py")]:
            src = ex / hf
            if key == "assemble" and src.is_file():
                a = src.read_text()
                for old, new in ((ex_top, top), *renamed.items(), (ex_cell, cell), (like, lib)):
                    if old:
                        a = re.sub(rf"(?<![A-Za-z0-9_]){re.escape(old)}(?![A-Za-z0-9_])", new, a)
                files["assemble.py"] = (f"# {lib}/assemble.py: started as a copy of libs/{like}/assemble.py (kit.derive "
                                        f"new-tile --like {like}); its placements name {like}'s blocks: change them.\n" + a)
            else:
                files[hf] = _skeleton(key, hf, like, lib)
        tpl, source = blank_templates()
        for f in ("info.md", "README.md"):
            files[f] = render(tpl[f], values)
        source = f"libs/{like} (tile.yaml, assemble.py) + {source} (info.md, README.md)"
    ld = d / "libs" / lib
    say(f"new-tile {lib}: cell {cell}, top_module {top}, tiles {values['tiles']}; files from {source}")
    if not blank and renamed:
        say("  macros renamed (flows are flat, so a copy must not regenerate the example's flows/<flow>.*): "
            + ", ".join(f"{a} -> {b}" for a, b in renamed.items())
            + "; give each its own sdc / RTL if the example's macro had one (the paths in tile.yaml are renamed)")
    if not blank and moved:
        say(f"  references to {like}'s own cells moved to {lib} (blocks, sim; your blocks hook builds them): "
            + ", ".join(moved))
    if dry_run:
        for f, t in files.items():
            say(f"--- {ld / f} ({len(t.splitlines())} lines)")
        say("dry run: no changeset opened, nothing written")
        return 0
    if not blank:
        rec = like_record(d, lib)
        rec.parent.mkdir(parents=True, exist_ok=True)
        rec.write_text(json.dumps({"like": like, "renamed": {b: a for a, b in renamed.items()}}, indent=2) + "\n")
    if not changeset:
        wrote = [f for f, t in files.items() if owners.seed_once(ld / f, t)]
        say(f"seeded (design-owned): {', '.join(f'libs/{lib}/{f}' for f in wrote) or 'nothing'}; no changeset opened "
            f"(--no-changeset): {lib} is not in project.json until prepare --create-library's changeset is applied")
        say("next, by you (the kit never applies a changeset):")
        say(f"  1. edit libs/{lib}/tile.yaml and its hooks; python -m kit.tt libs/{lib}/tile.yaml gen")
        say(f"  2. `git add libs/{lib} flows && git commit` (the changeset's working copy is the project as it is when "
            "prepare opens it, and the apply wants a clean project)")
        say(f"  3. python -m kit.tt libs/{lib}/tile.yaml prepare --create-library   (one changeset: create_library, "
            "blocks, macros, assembly)")
        say("  4. review and apply that changeset in Undine, then finish")
        return 0
    cid, url = _open_with_library(lib, f"create {lib}", f"kit.derive new-tile {lib}: a new TT tile library "
                                                        f"({'blank' if blank else 'like ' + like})")
    wrote = [f for f, t in files.items() if owners.seed_once(ld / f, t)]
    _next_steps(lib, cid, url, d, wrote, f"python -m kit.tt libs/{lib}/tile.yaml prepare")
    return 0


def _next_steps(lib: str, cid: str, url: str | None, d: Path, wrote: list[str], then: str) -> None:
    say(f"changeset {cid} open: create_library {lib} (review: {url or 'the History panel in Undine'})")
    say(f"seeded (design-owned): {', '.join(f'libs/{lib}/{f}' for f in wrote) or 'nothing'}")
    say("next, by you (the kit never applies a changeset):")
    say(f"  1. review the seeded files, then `git add libs/{lib} && git commit` (so the project is clean when the "
        "changeset is applied)")
    say(f"  2. review and apply changeset {cid} in Undine")
    say(f"  3. {then}")


# ------------------------------------------------------------------------------------------------ new-soc


def new_soc(lib: str, *, like: str, prefix: str | None, design: str | None = None, ident: int = 0x00000100,
            ram_words: int = 256, dry_run: bool = False, project_dir: Path | None = None) -> int:
    """Seeds a Caravel SoC library like soc_cf_mcu: the RTL skeleton (kit.caravel.skeleton: <P>_pin_in / wb / ram /
    iomux / core as cells of the library, and pads.yaml, rendered), cf.env from kit/caravel/cf.env.example, and the
    example's flow recipes renamed to the new prefix. All design-owned (seeded once). Kit-owned flow files (a
    pin_order.cfg kit.caravel.pins writes) are not copied: regenerate them. A full soc.yaml generator is deferred (D2)."""
    d = Path(project_dir or env.PROJECT_DIR)
    if like not in SOC_EXAMPLES:
        raise KitError(f"--like {like}: one of {', '.join(SOC_EXAMPLES)}")
    _check_new_lib(d, lib)
    ex_prefix = like[4:] if like.startswith("soc_") else like             # cf_mcu
    prefix = prefix or (lib[4:] if lib.startswith("soc_") else lib)
    if not PREFIX.match(prefix):
        raise KitError(f"--prefix {prefix!r}: lower-case letters, digits, _ (flow and cell names start with it)")
    if prefix == ex_prefix:
        raise KitError(f"--prefix {prefix} is the example's: choose another (flows are flat, names must not clash)")
    design = design or lib
    if not NAME.match(design):
        raise KitError(f"--design {design!r}: letters, digits, _ . + -")

    def ren(t: str) -> str:
        t = re.sub(rf"(?<![A-Za-z0-9_]){re.escape(like)}(?![A-Za-z0-9_])", "\0LIB\0", t)
        t = re.sub(rf"(?<![A-Za-z0-9]){re.escape(ex_prefix)}", prefix, t)
        return t.replace("\0LIB\0", lib)

    try:
        from kit.caravel import skeleton
    except Exception as e:                      # noqa: BLE001
        raise KitError(f"kit/caravel/skeleton.py is missing or broken ({e}): the kit is incomplete") from None
    try:
        rendered = skeleton.files(lib, prefix, design, ident, ram_words)
    except (OSError, ValueError) as e:
        raise KitError(f"the Caravel skeleton cannot be rendered: {e}") from None
    base = Path(skeleton.cfenv.PRJ)
    texts: dict[Path, tuple[str, str]] = {}      # destination -> (text, where it came from)
    for p, text in rendered.items():
        texts[d / Path(p).relative_to(base)] = (text, "kit/caravel/rtl (rendered)")
    example_env = env.KIT_DIR / "caravel" / "cf.env.example"
    if not example_env.is_file():
        raise KitError(f"{example_env} is missing: the kit is incomplete")
    cf = ren(example_env.read_text())
    cf = re.sub(r"^CF_DESIGN=\S*", f"CF_DESIGN={design}", cf, count=1, flags=re.M)
    if (d / "flows" / "user_project_wrapper.yaml").is_file():   # the wrapper flow is seeded prefixed (below)
        cf = re.sub(r"^CF_WRAPPER_FLOW=\S*(\s*#.*)?$", f"CF_WRAPPER_FLOW={prefix}_user_project_wrapper",
                    cf, count=1, flags=re.M)
    cf = (f"# libs/{lib}/cf.env: seeded by kit.derive new-soc from kit/caravel/cf.env.example ({ex_prefix} -> {prefix}); "
          "design-owned: check every value.\n" + cf)
    texts[d / "libs" / lib / "cf.env"] = (cf, "kit/caravel/cf.env.example")
    kit_owned: list[str] = []
    flows = sorted(p for p in (d / "flows").glob(f"{ex_prefix}_*") if p.is_file())
    wrapper = d / "flows" / "user_project_wrapper.yaml"
    for src, dst in [(p, d / "flows" / ren(p.name)) for p in flows] + \
            ([(wrapper, d / "flows" / f"{prefix}_user_project_wrapper.yaml")] if wrapper.is_file() else []):
        if owners.check_generated(src):          # kit-owned: its generator writes the new one (kit.caravel.pins ...)
            kit_owned.append(str(src.relative_to(d)))
            continue
        try:
            text = src.read_text()
        except UnicodeDecodeError:
            raise KitError(f"{src}: not a text file; a flow recipe is expected") from None
        hdr, keep, body = owners.split_header(text)
        texts[dst] = (ren(keep + body if hdr else text), str(src.relative_to(d)))
    left = [str(p.relative_to(d)) for p, (t, _) in texts.items() if p.suffix in (".sv", ".v", ".yaml")
            and re.search(r"@[A-Z][A-Z_0-9]*@", t)]
    if left:
        raise KitError(f"placeholders left in {', '.join(left)}")
    clash = [str(p.relative_to(d)) for p in texts if p.exists()]
    if clash:
        raise KitError(f"would overwrite: {', '.join(clash)}")
    say(f"new-soc {lib} like {like}: prefix {ex_prefix} -> {prefix}, design {design}, id 0x{ident:08X}, RAM "
        f"{ram_words} words; {len(texts)} files")
    for p, (_, src) in texts.items():
        say(f"  {p.relative_to(d)}  <- {src}")
    if kit_owned:
        say(f"  not copied (kit-owned, regenerate them for {prefix}): {', '.join(kit_owned)}")
    if dry_run:
        say("dry run: no changeset opened, nothing written")
        return 0
    cid, url = _open_with_library(lib, f"create {lib}", f"kit.derive new-soc {lib} --like {like}: a new Caravel SoC "
                                                        "library")
    wrote = [p for p, (t, _) in texts.items() if owners.seed_once(p, t)]
    say(f"changeset {cid} open: create_library {lib} (review: {url or 'the History panel in Undine'})")
    say(f"seeded (design-owned): {len(wrote)} files under libs/{lib}/ and flows/{prefix}_*")
    say("next, by you (the kit never applies a changeset):")
    say(f"  1. review the seeded files, then `git add libs/{lib} flows/{prefix}_*` and commit")
    say(f"  2. review and apply changeset {cid} in Undine")
    say(f"  3. edit libs/{lib}/pads.yaml, libs/{lib}/cf.env and the core RTL, then the Caravel steps of "
        "kit/caravel/README.md (kit.caravel.pads, check_pads, pins, ...)")
    return 0


# ------------------------------------------------------------------------------------------------ drop


def drop(lib: str, yes: bool, project_dir: Path | None = None) -> int:
    """Removes one of the project's own libraries: libs/<lib>/, its project.json entry and history/<lib>.jsonl. Undine
    has no tool that deletes a library, so this is a file change outside any changeset, to be committed. Flow recipes
    that still name the library are listed, not removed (a flow can serve several libraries)."""
    d = Path(project_dir or env.PROJECT_DIR)
    meta = _project_json(d)
    libs = meta.get("libraries") or {}
    if lib not in libs or not isinstance(libs[lib], str):
        raise KitError(f"{lib} is not one of this project's own libraries ({', '.join(k for k, v in libs.items() if isinstance(v, str))})")
    pat = re.compile(rf"(?<![A-Za-z0-9_]){re.escape(lib)}(?![A-Za-z0-9_])")
    flows = sorted(str(p.relative_to(d)) for p in (d / "flows").glob("*") if p.is_file()
                   and pat.search(p.read_text(errors="replace"))) if (d / "flows").is_dir() else []
    hist = d / "history" / f"{lib}.jsonl"
    say(f"drop {lib}: removes libs/{lib}/, its project.json entry and history/{lib}.jsonl. Warning: a later "
        f"`git pull upstream` that changes libs/{lib} conflicts (modify/delete); keeping the examples costs ~10 MB and "
        "avoids that. Nothing in kit/ imports a library, so the kit keeps working (only --like needs the example).")
    if flows:
        say(f"flows that name {lib} (not removed; delete or edit them yourself): {', '.join(flows)}")
    if not yes:
        say("not done: add --yes")
        return 1
    in_git = _git(d, "rev-parse", "--show-toplevel", check=False).returncode == 0
    for rel, is_dir in ((f"libs/{lib}", True), (f"history/{lib}.jsonl", False)):
        p = d / rel
        if not p.exists():
            continue
        if in_git and _git(d, "ls-files", "--error-unmatch", rel, check=False).returncode == 0:
            _git(d, "rm", "-r", "-q", "--", rel)
        if is_dir:
            shutil.rmtree(p, ignore_errors=True)
        else:
            p.unlink(missing_ok=True)
    libs.pop(lib)
    _save_project_json(d, meta)
    say(f"dropped {lib}. This is outside any changeset (Undine has no delete-library tool): commit it now "
        f"(git add project.json; git commit)" + ("; and see the flows listed above" if flows else ""))
    return 0


# ------------------------------------------------------------------------------------------------ main


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="python -m kit.derive", description=__doc__.split("\n\n")[0],
                                 formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__.split("\n\n", 1)[1])
    ap.add_argument("--project", metavar="NAME", help="set up a fresh fork/clone as project NAME (== its folder)")
    ap.add_argument("--fresh", action="store_true", help="with --project: drop the template's history/*.jsonl")
    ap.add_argument("--no-commit", action="store_true", help="with --project: do not commit project.json")
    sub = ap.add_subparsers(dest="cmd")
    p = sub.add_parser("doctor", help="six checks, each with its fix")
    p.add_argument("--json", action="store_true")
    p = sub.add_parser("new-tile", help="a new TT tile library (changeset + seeded files)")
    p.add_argument("lib")
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--blank", action="store_true", help="every pin tied, no blocks, no glue (the default start)")
    g.add_argument("--like", choices=TILE_EXAMPLES, help="start from an example's tile.yaml and assemble.py")
    p.add_argument("--tiles", help="1x2 (default) or 2x2")
    p.add_argument("--top", help="top_module, tt_um_<handle>_<name>")
    p.add_argument("--cell", help="the tile's (neutral) cell name; default LIB without soc_")
    p.add_argument("--author")
    p.add_argument("--title")
    p.add_argument("--no-changeset", action="store_true",
                   help="seed the files only; `kit.tt <tile.yaml> prepare --create-library` creates the library in "
                   "its changeset (one apply per tile)")
    p.add_argument("--dry-run", action="store_true")
    p = sub.add_parser("new-soc", help="a new Caravel SoC library like soc_cf_mcu")
    p.add_argument("lib")
    p.add_argument("--like", required=True, choices=SOC_EXAMPLES)
    p.add_argument("--prefix", help="cell / flow prefix (default LIB without soc_)")
    p.add_argument("--design", help="the tape-out name (default LIB)")
    p.add_argument("--id", default="0x00000100", help="the 32-bit ID register value (default 0x00000100)")
    p.add_argument("--ram-words", type=int, default=256, help="RAM words, a power of two (default 256)")
    p.add_argument("--dry-run", action="store_true")
    p = sub.add_parser("drop", help="remove a library (warns about upstream pulls)")
    p.add_argument("lib")
    p.add_argument("--yes", action="store_true")
    a = ap.parse_args(argv)
    try:
        if a.project:
            rc = set_project(a.project, fresh=a.fresh, commit=not a.no_commit)
            if not a.cmd or a.cmd == "doctor":
                return rc
        if a.cmd == "doctor":
            return doctor(as_json=a.json)
        if a.cmd == "new-tile":
            return new_tile(a.lib, blank=a.blank, like=a.like, tiles=a.tiles, top=a.top, cell=a.cell, author=a.author,
                            title=a.title, dry_run=a.dry_run, changeset=not a.no_changeset)
        if a.cmd == "new-soc":
            try:
                ident = int(a.id, 0)
            except ValueError:
                raise KitError(f"--id {a.id!r}: a number (0x...)") from None
            return new_soc(a.lib, like=a.like, prefix=a.prefix, design=a.design, ident=ident, ram_words=a.ram_words,
                           dry_run=a.dry_run)
        if a.cmd == "drop":
            return drop(a.lib, a.yes)
        ap.print_help()
        return 2
    except KitError as e:
        print(f"kit.derive: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
