"""The pinned external versions of the TT steps: kit/tt/pins.env (shell syntax, one source for precheck.sh,
setup_tapeout_deps.sh and Python). tile.yaml's `precheck:` (tt_pdk, template, image, tools) overrides them per tile."""
from __future__ import annotations

from pathlib import Path

ENV_FILE = Path(__file__).with_name("pins.env")


def load() -> dict[str, str]:
    out = {}
    for ln in ENV_FILE.read_text().splitlines():
        ln = ln.strip()
        if ln and not ln.startswith("#") and "=" in ln:
            k, v = ln.split("=", 1)
            out[k.strip()] = v.strip()
    return out


PINS = load()
TT_TEMPLATE_COMMIT = PINS["TT_TEMPLATE_COMMIT"]
TT_TOOLS_COMMIT = PINS["TT_TOOLS_COMMIT"]
TT_PDK_COMMIT = PINS["TT_PDK_COMMIT"]
TT_PRECHECK_IMAGE = PINS["TT_PRECHECK_IMAGE"]


def for_tile(tile) -> dict[str, str]:
    """The pins with tile.yaml's precheck overrides (tt_pdk, template commit, image, tools commit)."""
    p = dict(PINS)
    pre = tile.precheck or {}
    if pre.get("tt_pdk"):
        p["TT_PDK_COMMIT"] = str(pre["tt_pdk"])
    if pre.get("template"):
        p["TT_TEMPLATE_COMMIT"] = str(pre["template"]).split("@")[-1]
    if pre.get("image"):
        p["TT_PRECHECK_IMAGE"] = str(pre["image"])
    if pre.get("tools"):
        p["TT_TOOLS_COMMIT"] = str(pre["tools"])
    return p
