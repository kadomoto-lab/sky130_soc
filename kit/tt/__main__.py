"""python -m kit.tt libs/<lib>/tile.yaml <step> [options]

Steps (kit/tt/README.md, plan section 4.1):
  feasibility   what the tile can hold: 3.3 V blocks, external parts, area, pins (refuses, exit 2)
  gen           the kit's files from tile.yaml (pins.cfg, flow blocks, kit benches, info.md pin table; seeds)
  sim-plan      the check_specs calls to run, stand-ins first, longest first
  prepare       blocks hook, macros, assemble.py: all in ONE changeset; stops for you to apply it
  finish        after you applied it: connectivity, TT checks, sign-off suite, export, repo (refuses before)
  repo          tapeout/<top_module>/ from the newest clean bundle and the pinned TT template
                (a scratch tile, kit/tt/place.py: tapeout/scratch/<lib>/<top_module>/, its own bundles)
  precheck      TT's precheck on that repository (pinned image, PDK, tools)
  mirrors       the library's package copies against the locked packages (XOR)
  xor           a cell (the tile's, of the project or of a changeset's working copy) against a GDS, flattened
  png           a PNG of the tile's layout for the docs
  docs          the info.md pin table and the free-pin table
"""
from __future__ import annotations

import argparse
import sys

from kit.params import KitError

STEPS = ("feasibility", "gen", "sim-plan", "prepare", "finish", "repo", "precheck", "mirrors", "xor", "png", "docs")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="python -m kit.tt", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("tile", help="libs/<lib>/tile.yaml")
    ap.add_argument("step", choices=STEPS)
    ap.add_argument("--dry-run", action="store_true", help="gen: say what would change, write nothing; prepare: print "
                    "the tool calls, call nothing")
    ap.add_argument("--show-blocks", action="store_true", help="gen: print each flow's kit blocks, write nothing")
    ap.add_argument("--kit-specs", action="store_true", help="gen: print the add_intent calls of the kit bench specs "
                    "(s_kit_*) the existing top intent lacks, write nothing (run them in a changeset)")
    ap.add_argument("--changeset", help="prepare: continue this open changeset; finish: check this one; xor: compare "
                    "this changeset's working copy (its preview) instead of the project")
    ap.add_argument("--create-library", action="store_true",
                    help="prepare: the library is not in project.json yet (new-tile --no-changeset): create it in the "
                    "same changeset, so the tile is one apply")
    ap.add_argument("--against", metavar="GDS", help="xor: the GDS / OASIS to compare with (a file, or REV:PATH of "
                    "this repository, e.g. HEAD:tapeout/<top>/gds/<top>.gds)")
    ap.add_argument("--cell", help="xor: the cell on our side (default the tile's cell)")
    ap.add_argument("--against-cell", help="xor: the cell in --against (default: its only top cell, else top_module, "
                    "else --cell)")
    ap.add_argument("--ignore", default="", help="xor: layers left out, e.g. 235/4,81/23")
    ap.add_argument("--skip", default="", help="prepare: steps to leave out (blocks,librelane,assemble)")
    ap.add_argument("--no-precheck", action="store_true", help="finish: stop after the repo")
    ap.add_argument("--postlayout", choices=("refresh", "full"), default="refresh",
                    help="sim-plan: post-layout at tt / 27 C (refresh, decision 5a) or the full corner set (full)")
    ap.add_argument("--out", help="png: the PNG file; repo / precheck: the repository folder")
    a = ap.parse_args(argv)
    try:
        if a.step == "feasibility":
            from kit.tt import feasibility
            rep = feasibility.run(a.tile)
            print(rep.text(), end="")
            return 0 if rep.ok else 2
        if a.step == "gen":
            from kit.tt import gen
            for ln in gen.run(a.tile, show_blocks=a.show_blocks, dry=a.dry_run, kit_specs=a.kit_specs):
                print(ln)
            return 0
        if a.step == "sim-plan":
            from kit.tt import simplan
            print(simplan.run(a.tile, a.postlayout), end="")
            return 0
        if a.step == "prepare":
            from kit.tt import prepare
            print(prepare.run(a.tile, changeset=a.changeset, skip=a.skip, dry=a.dry_run,
                              create_library=a.create_library), end="")
            return 0
        if a.step == "finish":
            from kit.tt import finish
            finish.run(a.tile, changeset=a.changeset, precheck=not a.no_precheck)    # it prints as it goes
            return 0
        if a.step == "repo":
            from kit.tt import repo
            print(repo.run(a.tile, a.out), end="")
            return 0
        if a.step == "precheck":
            from kit.tt import precheck
            return precheck.run(a.tile, a.out)
        if a.step == "mirrors":
            from kit.tt import mirrors
            return mirrors.run(a.tile)
        if a.step == "xor":
            from kit.tt import xor
            if not a.against:
                raise KitError("xor needs --against GDS")
            rep = xor.run(a.tile, a.against, changeset=a.changeset, cell=a.cell, against_cell=a.against_cell,
                          ignore=a.ignore)
            print(rep.text(), end="")
            return 0 if rep.ok else 1
        if a.step == "png":
            from kit.tt import png
            print(png.run(a.tile, a.out))
            return 0
        if a.step == "docs":
            from kit.tt import docs
            print(docs.run(a.tile), end="")
            return 0
    except KitError as e:
        print(f"kit.tt {a.step}: {e}", file=sys.stderr)
        return 2
    return 1


if __name__ == "__main__":
    sys.exit(main())
