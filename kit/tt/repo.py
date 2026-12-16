"""`repo`: tapeout/<top>/, the Tiny Tapeout project repository built from Undine's newest clean export bundle.

    python -m kit.tt libs/<lib>/tile.yaml repo [--out DIR]

A scratch tile (kit/tt/place.py: another library owns its top_module) uses tapeout/scratch/<lib>/<top>/ and its
bundles under tapeout/scratch/<lib>/tt-sky130-analog/ instead, and is refused tapeout/<top>/ even with --out.
From the bundle (tapeout/tt-sky130-analog/<top>-<stamp>/, #51: one top cell, sub-cells prefixed <top>__): gds/,
lef/, src/, info.yaml, report.json, vendor/. A bundle is clean when no TT check failed and every sign-off entry in
its report.json passed and is fresh; bundles with NOT_FOR_SUBMISSION or -rejected are skipped, and so are bundles
whose report.json names another library (a scratch tile's export before finish moved it).
From ttsky-analog-template at the kit's pinned commit (TAPEOUT_DEPS/ttsky-analog-template, checked): .github/,
test/, LICENSE, .gitignore.
From the library: its datasheet (tile.yaml info.datasheet, default info.md) as docs/info.md (Undine's export writes a
stub there until U3's docs= is merged) and the layout picture docs/<cell>_layout.png when `png` made one.
A README.md (generated) says where each part came from; the library's own notes for the repository (how to submit,
local tool versions, bundle vs repository: anything the kit cannot know) come from libs/<lib>/repo.md (REPO_NOTES,
design-owned, optional) and are appended to it as they are, so a rebuild keeps them. The folder is kit-owned: it is rebuilt from scratch, except
precheck/ (the last local precheck's results), which is kept. It is built in a sibling folder and swapped in by a
rename only when everything is there, so a missing datasheet or template leaves the existing repository as it was.
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path

from kit import params as P
from kit.params import KitError
from kit.tt import pins as tp, place as tplace
from kit.tt.pins_versions import for_tile

TARGET = "tt-sky130-analog"
FROM_BUNDLE = ("gds", "lef", "src", "info.yaml", "report.json", "vendor")
FROM_TEMPLATE = (".github", "test", "LICENSE", ".gitignore")
KEEP = ("precheck",)
REPO_NOTES = "repo.md"          # libs/<lib>/repo.md: the tile's own README sections, appended by readme()


def deps_dir() -> Path:
    try:
        from kit.env import TAPEOUT_DEPS
        return Path(TAPEOUT_DEPS)
    except Exception:                       # noqa: BLE001
        import os
        return Path(os.environ.get("TAPEOUT_DEPS", "~/tapeout-deps")).expanduser()


def clean(bundle: Path) -> list[str]:
    """Why a bundle is not clean ([] when it is)."""
    if bundle.name.endswith("-rejected") or (bundle / "NOT_FOR_SUBMISSION.txt").exists() \
            or bundle.with_name(bundle.name + ".NOT_FOR_SUBMISSION.txt").exists():
        return ["marked not for submission / rejected"]
    try:
        rep = json.loads((bundle / "report.json").read_text())
    except (OSError, ValueError):
        return ["no readable report.json"]
    out = [f"check {c.get('id')} failed" for c in rep.get("checks") or [] if c.get("status") == "fail"]
    so = rep.get("signoff") or []
    if not so:
        out.append("no sign-off entries")
    out += [f"sign-off {s.get('name')}: passed {s.get('passed')}, fresh {s.get('fresh')}" for s in so
            if not (s.get("passed") and s.get("fresh"))]
    return out


def newest_bundle(tile: P.Tile, where: "tplace.Place | None" = None) -> tuple[Path, list[str]]:
    where = where or tplace.of(tile)
    base = where.bundles
    cands = sorted((d for d in base.glob(f"{tile.top_module}-*") if d.is_dir()), key=lambda d: d.name, reverse=True)
    skipped = []
    for d in cands:
        lib = tplace.report_lib(d)
        why = [f"exported from library {lib}, not {tile.lib}"] if lib and lib != tile.lib else clean(d)
        if not why:
            return d, skipped
        skipped.append(f"{d.name}: {'; '.join(why)}")
    raise KitError(f"no clean export bundle of {tile.top_module} from {tile.lib} in {where.rel(base)}/ (run finish)"
                   + ("".join(f"\n  skipped {s}" for s in skipped)))


def template_dir(tile: P.Tile) -> tuple[Path, str]:
    v = for_tile(tile)
    d = deps_dir() / "ttsky-analog-template"
    want = v["TT_TEMPLATE_COMMIT"]
    try:
        have = subprocess.run(["git", "-C", str(d), "rev-parse", "HEAD"], capture_output=True, text=True,
                              check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        raise KitError(f"{d}: no ttsky-analog-template checkout (kit/tools/setup_tapeout_deps.sh)") from None
    if have != want:
        raise KitError(f"{d} is at {have}, the kit pins {want}: kit/tools/setup_tapeout_deps.sh --update")
    return d, want


def _copy(src: Path, dst: Path) -> None:
    if src.is_dir():
        shutil.copytree(src, dst, symlinks=False)
    else:
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)


def notes_file(tile: P.Tile) -> Path:
    return tile.lib_dir / REPO_NOTES


def readme(tile: P.Tile, bundle: Path, tcommit: str, v: dict, files: list[str], scratch: str = "") -> str:
    w, h = tp.die_um(tile.tiles)
    rel = bundle.relative_to(tile.project_dir).as_posix()
    rows = [("info.yaml", "project metadata and pinout (from Undine's export, tile.yaml's info and pins)"),
            (f"gds/{tile.top_module}.gds", f"the signed-off layout ({w:.2f} x {h:.2f} um), one top cell"),
            (f"lef/{tile.top_module}.lef", "the abstract"), ("src/project.v", "the port stub (analog tile)"),
            ("docs/info.md", f"the datasheet: libs/{tile.lib}/{tile.info.get('datasheet') or 'info.md'}"),
            (".github/, test/, LICENSE, .gitignore", f"ttsky-analog-template {tcommit[:12]} (CI {v['TT_GDS_ACTION_REF']})"),
            ("report.json", "Undine's export report: TT checks and the sign-off jobs"),
            ("vendor/", "attribution of the packaged cells in the GDS"),
            ("precheck/", "the last local TT precheck (python -m kit.tt <tile.yaml> precheck)")]
    out = [f"# {tile.top_module}: {tile.info.get('title', '')} (Tiny Tapeout analog, {tile.tiles} tiles)", "",
           f"Generated by `python -m kit.tt libs/{tile.lib}/tile.yaml repo` from the Undine project "
           f"`{tile.project or tile.project_dir.name}`, library `{tile.lib}`, cell `{tile.cell}`, bundle `{rel}`. "
           "Do not edit it: change the design and run finish (or repo) again.", "",
           *([f"**Scratch, not for submission**: {scratch}. The repository to submit is tapeout/{tile.top_module}/ "
              "of the library that owns the top_module.", ""] if scratch else []),
           "| Path | What |", "|---|---|"]
    out += [f"| `{p}` | {t} |" for p, t in rows if p.split("/")[0].split(",")[0] in {f.split("/")[0] for f in files}
            or p.startswith((".github", "precheck"))]
    out += ["", "## Precheck (local)", "", "```", f"python -m kit.tt libs/{tile.lib}/tile.yaml precheck", "```", "",
            f"TT's precheck (tt-support-tools {v['TT_TOOLS_COMMIT'][:12]}) on sky130A {v['TT_PDK_COMMIT']}, in "
            f"{v['TT_PRECHECK_IMAGE']}. Submitting is a person's step (push this folder as a repository, then "
            "app.tinytapeout.com).", ""]
    nf = notes_file(tile)
    if nf.is_file():
        notes = nf.read_text().strip("\n")
        if notes:
            out += [f"<!-- the sections below are libs/{tile.lib}/{REPO_NOTES} (the library's notes; edit them there) "
                    "-->", "", notes, ""]
    return "\n".join(out)


README_MARK = "Generated by `python -m kit.tt "


def guard(tile: P.Tile, dst: Path, where: "tplace.Place | None" = None) -> None:
    """repo rebuilds `dst` from scratch: refuse unless it is absent, or a TT project repository (its info.yaml names
    the tile's top_module, or its README.md is the kit's), and never the project, a library or a parent of either,
    another library's repository (its report.json names that library), or, for a scratch tile, tapeout/<top>/."""
    where = where or tplace.of(tile)
    dst = dst.resolve()
    prj = tile.project_dir.resolve()
    if dst == prj or prj.is_relative_to(dst) or dst.is_relative_to(prj / "libs") or dst == Path.home().resolve():
        raise KitError(f"{dst}: not a place for the TT repository (the project, a library, or above them)")
    if where.scratch and where.touches_published(dst):
        raise KitError(f"{dst}: {tile.lib} is a scratch tile ({where.why}); it never writes tapeout/{tile.top_module}/ "
                       f"(its repository is {where.rel(where.repo)})")
    if not dst.exists():
        return
    owner = tplace.report_lib(dst)
    if owner and owner != tile.lib:
        raise KitError(f"{dst}: the TT repository of library {owner} (its report.json), not {tile.lib}'s: repo would "
                       "delete it; give another --out")
    if owner == tile.lib:
        return
    if not dst.is_dir():
        raise KitError(f"{dst}: exists and is not a folder")
    rd = dst / "README.md"
    if rd.is_file() and README_MARK in rd.read_text(errors="replace"):
        return
    info = dst / "info.yaml"
    if info.is_file() and re.search(rf'^\s*top_module:\s*"?{re.escape(tile.top_module)}"?\s*$',
                                    info.read_text(errors="replace"), re.M):
        return
    if not any(dst.iterdir()):
        return
    raise KitError(f"{dst}: exists and is not this tile's TT repository (no kit README.md, no info.yaml with "
                   f"top_module {tile.top_module}): repo would delete it; give another --out or move it away")


def _sibling(dst: Path, tag: str) -> Path:
    """A hidden sibling of dst (same file system, so the swap is a rename); a leftover from a crash is removed."""
    p = dst.parent / f".{dst.name}.{tag}"
    if p.is_symlink() or p.is_file():
        p.unlink()
    elif p.exists():
        shutil.rmtree(p)
    return p


def _swap(new: Path, dst: Path) -> None:
    """Puts the built folder `new` in place of dst, carrying dst's KEEP folders over; dst is unchanged when it raises."""
    if not dst.exists():
        new.rename(dst)
        return
    old = _sibling(dst, "old")
    dst.rename(old)
    moved = []
    try:
        for k in KEEP:
            if (old / k).exists():
                (old / k).rename(new / k)
                moved.append(k)
        new.rename(dst)
    except BaseException:
        for k in moved:                             # undo: dst back as it was
            (new / k).rename(old / k)
        if not dst.exists():
            old.rename(dst)
        raise
    shutil.rmtree(old)


def run(tile_path, out_dir: str | None = None) -> str:
    """Everything is resolved (bundle, template, datasheet) and the repository is built in a sibling folder
    (.<name>.new) before dst is touched; then one rename swaps it in. A failure leaves dst as it was."""
    tile = tp.load(tile_path)
    where = tplace.of(tile)
    dst = Path(out_dir) if out_dir else where.repo
    guard(tile, dst, where)
    bundle, skipped = newest_bundle(tile, where)
    tdir, tcommit = template_dir(tile)
    v = for_tile(tile)
    info = tile.lib_dir / (tile.info.get("datasheet") or "info.md")
    if not info.is_file():
        raise KitError(f"{info.relative_to(tile.project_dir)}: no datasheet (gen seeds one; tile.yaml "
                       f"info.datasheet names another file); {where.rel(dst)} was not touched")
    png = tile.lib_dir / "docs" / f"{tile.cell}_layout.png"
    dst.parent.mkdir(parents=True, exist_ok=True)
    new = _sibling(dst, "new")
    try:
        new.mkdir()
        files = []
        for name in FROM_BUNDLE:
            if (bundle / name).exists():
                _copy(bundle / name, new / name)
                files.append(name)
        for name in FROM_TEMPLATE:
            if (tdir / name).exists():
                _copy(tdir / name, new / name)
                files.append(name)
        (new / "docs").mkdir(exist_ok=True)
        shutil.copy2(info, new / "docs" / "info.md")
        files.append("docs/info.md")
        if png.is_file():
            shutil.copy2(png, new / "docs" / png.name)
            files.append(f"docs/{png.name}")
        (new / "README.md").write_text(readme(tile, bundle, tcommit, v, files, where.why if where.scratch else ""))
        _swap(new, dst)
    finally:
        if new.exists():
            shutil.rmtree(new)
    lines = [f"{dst.relative_to(tile.project_dir) if dst.is_relative_to(tile.project_dir) else dst}: from "
             f"{bundle.relative_to(tile.project_dir)} + ttsky-analog-template {tcommit[:12]} + "
             f"libs/{tile.lib}/{info.name}" + (" + layout png" if png.is_file() else "")
             + (f" + libs/{tile.lib}/{REPO_NOTES}" if notes_file(tile).is_file() else "")]
    if where.scratch:
        lines.append(f"  scratch tile: {where.why}")
    lines += [f"  skipped {s}" for s in skipped]
    return "\n".join(lines) + "\n"
