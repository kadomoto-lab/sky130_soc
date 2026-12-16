"""libs/<lib>/cf.env, the one configuration file of the Caravel scripts (see kit/caravel/cf.env.example).

cf.env is a bash file of KEY=value lines. The shell scripts source it (kit/caravel/lib.sh); Python reads it the same
way, by letting bash source it, so both see the same values. While it is sourced, PRJ (the project checkout),
LIB (the library) and TAPEOUT_DEPS (default ~/tapeout-deps) are set, so values can be written as
"$TAPEOUT_DEPS/caravel_user_project" or "libs/$LIB/pads.yaml". Paths that are not absolute are relative to PRJ.

Standard library only.
"""
from __future__ import annotations

import os
import subprocess
from pathlib import Path

KIT_CARAVEL = Path(__file__).resolve().parent
PRJ = KIT_CARAVEL.parent.parent


class CfEnvError(Exception):
    pass


def tapeout_deps() -> Path:
    return Path(os.environ.get("TAPEOUT_DEPS") or "~/tapeout-deps").expanduser()


def find_lib(lib: str | None = None, prj: Path = PRJ) -> str:
    """The library: `lib`, else $CF_LIB, else the one library under libs/ that has a cf.env."""
    lib = lib or os.environ.get("CF_LIB")
    if lib:
        if not (prj / "libs" / lib / "cf.env").is_file():
            raise CfEnvError(f"libs/{lib}/cf.env not found (see kit/caravel/cf.env.example)")
        return lib
    found = sorted(p.parent.name for p in (prj / "libs").glob("*/cf.env"))
    if len(found) != 1:
        raise CfEnvError(f"name the library (--lib): libraries with a cf.env: {found or 'none'}")
    return found[0]


def _pdk(base: str) -> str:
    """base/sky130A, else the one ciel install base/ciel/sky130/versions/<commit>/sky130A (as lib.sh's _cf_pdk)."""
    b = Path(base)
    if (b / "sky130A").exists():
        return str(b / "sky130A")
    v = sorted(b.glob("ciel/sky130/versions/*/sky130A"))
    return str(v[0]) if len(v) == 1 else str(b / "sky130A")


def defaults(cfg: dict[str, str]) -> dict[str, str]:
    """The defaults of the keys cf.env may leave out: the same as kit/caravel/lib.sh's (the image pins excepted:
    kit/env.py has them)."""
    td, lib = cfg["TAPEOUT_DEPS"], cfg["LIB"]
    design = cfg.get("CF_DESIGN") or lib
    return {
        "CF_DESIGN": design, "CF_PREFIX": lib, "CF_CLOCK_PORT": "wb_clk_i",
        "CF_WRAPPER_FLOW": "user_project_wrapper",
        "CF_WRAPPER_V": f"libs/{lib}/user_project_wrapper/user_project_wrapper.v",
        "CF_TEMPLATE": f"{td}/caravel_user_project", "CF_MCW": f"{td}/mgmt_core_wrapper",
        "CF_PRECHECK_SRC": f"{td}/src/cf-precheck", "CF_PDK_PRECHECK": _pdk(f"{td}/pdks"),
        "CF_PDK_LVS": _pdk(f"{td}/pdks-lvs"), "CF_RUNS": "runs", "CF_OUT": f"tapeout/{design}",
        "CF_DEPS": ".undine/deps",
    }


def load(lib: str | None = None, prj: Path = PRJ, with_defaults: bool = True) -> dict[str, str]:
    """The CF_* values of libs/<lib>/cf.env (plus PRJ, LIB, TAPEOUT_DEPS), as bash sees them, with the defaults of
    the keys left out (defaults()); with_defaults=False: only what cf.env sets (a check that must tell a configured
    path from a default one)."""
    lib = find_lib(lib, prj)
    env = {k: v for k, v in os.environ.items() if not k.startswith("CF_")}
    env.update(PRJ=str(prj), LIB=lib, TAPEOUT_DEPS=str(tapeout_deps()))
    r = subprocess.run(["bash", "-c", 'set -a; . "$1" || exit 3; env -0', "cfenv", str(prj / "libs" / lib / "cf.env")],
                       env=env, cwd=prj, capture_output=True)
    if r.returncode != 0:
        raise CfEnvError(f"libs/{lib}/cf.env: {r.stderr.decode(errors='replace').strip()}")
    out = {}
    for item in r.stdout.split(b"\0"):
        k, sep, v = item.decode(errors="replace").partition("=")
        if sep and (k.startswith("CF_") or k in ("PRJ", "LIB", "TAPEOUT_DEPS")):
            out[k] = v
    if not with_defaults:
        return out
    for k, v in defaults(out).items():
        if not out.get(k):
            out[k] = v
    return out


def path(cfg: dict[str, str], key: str, default: str | None = None, prj: Path = PRJ) -> Path | None:
    """A path value: absolute as given, else relative to the project; None if unset and no default."""
    v = cfg.get(key) or default
    if not v:
        return None
    p = Path(v).expanduser()
    return p if p.is_absolute() else prj / p
