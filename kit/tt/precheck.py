"""`precheck`: Tiny Tapeout's precheck on tapeout/<top_module>/ (kit/tt/precheck.sh), with the kit's pinned image,
TT PDK and tt-support-tools, or tile.yaml's `precheck:` overrides. Results in tapeout/<top>/precheck/; a scratch tile
(kit/tt/place.py) checks tapeout/scratch/<lib>/<top>/ and is refused tapeout/<top>/ (another library's)."""
from __future__ import annotations

import os
import subprocess
from pathlib import Path

from kit.params import KitError
from kit.tt import pins as tp, place as tplace
from kit.tt.pins_versions import for_tile

SCRIPT = Path(__file__).with_name("precheck.sh")


def env_for(tile) -> dict[str, str]:
    v = for_tile(tile)
    e = dict(os.environ)
    e.setdefault("PRECHECK_IMAGE", v["TT_PRECHECK_IMAGE"])
    e.setdefault("TT_PDK", v["TT_PDK_COMMIT"])
    e.setdefault("TT_TOOLS", v["TT_TOOLS_COMMIT"])
    try:
        from kit.env import TAPEOUT_DEPS
        e.setdefault("TAPEOUT_DEPS", str(TAPEOUT_DEPS))
    except Exception:                       # noqa: BLE001
        pass
    return e


def run(tile_path, repo: str | None = None) -> int:
    tile = tp.load(tile_path)
    where = tplace.of(tile)
    d = Path(repo) if repo else where.repo
    if where.scratch and where.touches_published(d):
        raise KitError(f"{d}: {tile.lib} is a scratch tile ({where.why}); its repository is {where.rel(where.repo)}")
    owner = tplace.report_lib(d)
    if owner and owner != tile.lib:
        raise KitError(f"{d}: the TT repository of library {owner} (its report.json), not {tile.lib}'s")
    if not (d / "info.yaml").is_file():
        raise KitError(f"{d}: no TT repository (run repo, or finish)")
    return subprocess.run(["bash", str(SCRIPT), str(d)], env=env_for(tile)).returncode
