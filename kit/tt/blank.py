"""The blank tile's files (kit/tt/templates/blank): tile.yaml (every output tied low, inputs ignored, ua[0] on an
antenna diode, nothing else placed), assemble.py (tt_frame with the input labels, tt_antenna_diode + tt_connect_pin on
ua[0], tt_tie_row), info.md and README.md, with {{lib}}, {{cell}}, {{top_module}}, {{tiles}},
{{project}}, {{title}}, {{author}} filled in. kit.derive's `new-tile --blank` writes them
(design-owned: seeded once); `files(...)` gives their text.

    from kit.tt.blank import files
    for name, text in files(lib="soc_tt_bgr", cell="tt_bgr", top="tt_um_kadomoto_bgr", tiles="1x2").items(): ...
"""
from __future__ import annotations

import re
from pathlib import Path

from kit.params import KitError

DIR = Path(__file__).with_name("templates") / "blank"
NAMES = ("tile.yaml", "assemble.py", "info.md", "README.md")      # kit.derive's TEMPLATE_FILES


def files(lib: str, cell: str, top: str, tiles: str = "1x2", project: str = "sky130_soc", title: str = "",
          author: str = "") -> dict[str, str]:
    if not re.fullmatch(r"tt_um_[a-z0-9_]+", top):
        raise KitError(f"top {top!r}: TT top modules are tt_um_<handle>_<name> (lower case, digits, _)")
    if tiles not in ("1x2", "2x2"):
        raise KitError(f"tiles {tiles!r}: 1x2 or 2x2 (the analog templates)")
    for k, v in (("lib", lib), ("cell", cell)):
        if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", v):
            raise KitError(f"{k} {v!r}: letters, digits, _")
    sub = {"lib": lib, "cell": cell, "top_module": top, "tiles": tiles, "project": project,
           "title": title or f"{cell} tile", "author": author or top.split("_")[2]}
    out = {}
    for n in NAMES:
        text = (DIR / n).read_text()
        out[n] = re.sub(r"\{\{\s*([a-z_]+)\s*\}\}", lambda m: sub[m.group(1)], text)
    return out
