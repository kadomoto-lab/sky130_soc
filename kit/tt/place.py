"""Where a tile's tape-out output goes: the export bundles, the TT repository and its precheck results.

A top_module names TT's repository (`tapeout/<top>/`) and Undine's bundles (`tapeout/tt-sky130-analog/<top>-<stamp>/`),
so two libraries with the same top_module (a scratch copy of a real tile, plan V1) would share them. One library
owns a top_module; every other one is a scratch tile and writes under `tapeout/scratch/<lib>/` instead:

    tapeout/scratch/<lib>/tt-sky130-analog/<top>-<stamp>/   (+ .zip)   its bundles (finish moves them there)
    tapeout/scratch/<lib>/<top>/                                       its repository (repo), precheck/ (precheck)

Which one owns it, in this order:
1. `scratch: true` in a tile.yaml: never the owner;
2. no other library under libs/ has a tile.yaml with this top_module: the owner;
3. the published repository tapeout/<top>/ says (its report.json "lib", from Undine's export): that library owns
   it, any other is scratch; a report.json naming a library that is not under libs/ with this top_module, or one
   that says `scratch: true`, is ignored (rule 4);
4. no (usable) published repository: the owner is the only library with this top_module whose tile.yaml does not say
   `scratch: true`; with two or more such libraries the kit refuses (say which one is scratch).
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

import yaml

from kit import params as P
from kit.params import KitError

TARGET = "tt-sky130-analog"
SCRATCH = ("tapeout", "scratch")


@dataclass(frozen=True)
class Place:
    project_dir: Path
    lib: str
    top: str
    scratch: bool
    why: str

    @property
    def root(self) -> Path:
        """tapeout/ for the owner, tapeout/scratch/<lib>/ for a scratch tile."""
        base = self.project_dir / "tapeout"
        return base / "scratch" / self.lib if self.scratch else base

    @property
    def bundles(self) -> Path:
        return self.root / TARGET

    @property
    def repo(self) -> Path:
        return self.root / self.top

    @property
    def published_repo(self) -> Path:
        """tapeout/<top>/: the owner's repository, which a scratch tile must never write."""
        return self.project_dir / "tapeout" / self.top

    def touches_published(self, d: Path) -> bool:
        """Whether folder `d` is tapeout/<top>/, inside it or above it."""
        d, pub = Path(d).resolve(), self.published_repo.resolve()
        return d == pub or pub.is_relative_to(d) or d.is_relative_to(pub)

    def rel(self, p: Path) -> str:
        try:
            return p.relative_to(self.project_dir).as_posix()
        except ValueError:
            return str(p)


def _raw_tiles(project_dir: Path) -> list[tuple[str, dict]]:
    """[(lib, raw tile.yaml)] of libs/*/tile.yaml (unreadable ones left out)."""
    out = []
    libs = project_dir / "libs"
    for f in sorted(libs.glob("*/tile.yaml")) if libs.is_dir() else []:
        try:
            raw = yaml.safe_load(f.read_text()) or {}
        except (OSError, yaml.YAMLError):
            continue
        if isinstance(raw, dict):
            out.append((str(raw.get("lib") or f.parent.name), raw))
    return out


def report_lib(d: Path) -> str | None:
    """The library Undine's export report names (report.json "lib") in a bundle or a TT repository built from one."""
    try:
        v = json.loads((d / "report.json").read_text()).get("lib")
    except (OSError, ValueError, AttributeError):
        return None
    return str(v) if v else None


def of(tile: P.Tile) -> Place:
    prj, top = tile.project_dir, tile.top_module
    mk = lambda scratch, why: Place(prj, tile.lib, top, scratch, why)          # noqa: E731
    if tile.raw.get("scratch") is True:
        return mk(True, f"libs/{tile.lib}/tile.yaml says scratch: true")
    others = [(lib, raw) for lib, raw in _raw_tiles(prj) if lib != tile.lib and raw.get("top_module") == top]
    if not others:
        return mk(False, f"no other library has top_module {top}")
    pub = report_lib(prj / "tapeout" / top)
    if pub == tile.lib:
        return mk(False, f"tapeout/{top}/report.json names {tile.lib}")
    if pub and any(lib == pub and raw.get("scratch") is not True for lib, raw in others):
        return mk(True, f"tapeout/{top}/ is {pub}'s (its report.json); {tile.lib} has the same top_module")
    # no published repository, or its report.json names a library that cannot own it (none under libs/ with this
    # top_module, or one that says scratch: true): decide by the scratch keys alone
    real = [lib for lib, raw in others if raw.get("scratch") is not True]
    if not real:
        return mk(False, f"the other libraries with top_module {top} ({', '.join(l for l, _ in others)}) say "
                         "scratch: true")
    seen = f" (it names {pub}, which cannot own it)" if pub else ""
    raise KitError(f"libraries {', '.join(sorted([tile.lib, *real]))} all have top_module {top} and no published "
                   f"tapeout/{top}/ says which one it is{seen}: put `scratch: true` into the tile.yaml of every library "
                   f"that is not the one to tape out (its output then goes to tapeout/scratch/<lib>/)")


def move_bundle(place: Place, res_dir: str) -> Path:
    """Moves a bundle Undine's export just wrote under tapeout/tt-sky130-analog/ (and its .zip and sidecar files)
    into the scratch tile's tapeout/scratch/<lib>/tt-sky130-analog/. Undine's #51 export cannot be told another
    folder (checks/tapeout.py _bundle_dir); repo's bundle lookup skips bundles of other libraries, so the moment it
    sits there no other library's repo can take it. Refuses unless the bundle's report.json names this library."""
    src = (place.project_dir / res_dir).resolve()
    base = (place.project_dir / "tapeout" / TARGET).resolve()
    if src.parent != base or not src.is_dir():
        raise KitError(f"export answered dir {res_dir!r}: not a bundle under tapeout/{TARGET}/")
    lib = report_lib(src)
    if lib != place.lib:
        raise KitError(f"{place.rel(src)}: its report.json names library {lib!r}, not {place.lib}: not moving it "
                       f"(it stays in tapeout/{TARGET}/)")
    place.bundles.mkdir(parents=True, exist_ok=True)
    dst = place.bundles / src.name
    if dst.exists():
        raise KitError(f"{place.rel(dst)} exists already: the new export stays in {place.rel(src)} (+ .zip); "
                       f"move it by hand (repo of another library skips it: its report.json names {place.lib})")
    side = [p for p in base.glob(f"{src.name}.*") if p.is_file()]          # .zip, .NOT_FOR_SUBMISSION.txt
    src.rename(dst)
    for p in side:
        p.rename(place.bundles / p.name)
    return dst
