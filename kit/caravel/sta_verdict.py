"""The verdict of a kit STA report (kit/caravel/macro_sta.sh, wrapper_sta.sh): PASS only when every corner printed its
line, no slack on it is negative, the overall setup and hold were timed, no OpenSTA error was printed and (wrapper)
every corner has 0 max-slew / max-capacitance violators.

  python3 kit/caravel/sta_verdict.py --corners "c1 c2 ..." [--violators] REPORT

Prints one line "<name>: PASS ..." or "<name>: FAIL ..." (with each reason before it) and exits 0 / 1. The report's
lines starting with # (the scripts' header) are ignored. Standard library only.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

# every "<label> <slack>" pair of a result line (setup, hold, hold->, la_data_in, wbs_*, ...), with the section it is in
VALUE = re.compile(r"(\S+)\s+(-?\d+(?:\.\d+)?|none)(?=\s|$)")


def verdict(lines: list[str], corners: list[str], violators: bool = False) -> tuple[bool, list[str], dict]:
    """(passed, reasons, {corner: (worst setup, worst hold)})."""
    reasons: list[str] = []
    worst: dict[str, tuple[str, str]] = {}
    body = [ln.rstrip("\n") for ln in lines if ln.strip() and not ln.startswith("#")]
    for ln in body:
        if re.search(r"\bError\b", ln):
            reasons.append(f"OpenSTA: {ln.strip()}")
    for c in corners:
        rows = [ln for ln in body if re.match(rf"{re.escape(c)}\s+setup\s", ln)]
        if not rows:
            reasons.append(f"{c}: no result (OpenSTA printed no slack line for this corner)")
            continue
        vals = []                   # (section | label, slack)
        for part in rows[-1][len(c):].split("|"):
            sec = part.split(":", 1)[0].strip() if ":" in part else ""
            body_part = part.split(":", 1)[1] if ":" in part else part
            vals += [(f"{sec + ' ' if sec else ''}{lab}", v) for lab, v in VALUE.findall(body_part)]
        if len(vals) < 2 or vals[0][0] != "setup" or vals[1][0] != "hold":
            reasons.append(f"{c}: unreadable result line: {rows[-1].strip()}")
            continue
        worst[c] = (vals[0][1], vals[1][1])
        for i, (label, v) in enumerate(vals):
            if v == "none":
                if i < 2:
                    reasons.append(f"{c}: no timed path for the overall {label} (constraints not applied?)")
                continue
            if float(v) < 0:
                reasons.append(f"{c}: {label} slack {v} < 0")
        if violators:
            vr = [ln for ln in body if re.match(rf"{re.escape(c)}\s+slew/cap violators:", ln)]
            if not vr:
                reasons.append(f"{c}: no slew/cap violator count")
            else:
                n = int(re.search(r"violators:\s*(\d+)", vr[-1]).group(1)) if re.search(r"violators:\s*\d+", vr[-1]) else -1
                if n != 0:
                    reasons.append(f"{c}: {n if n >= 0 else '?'} max-slew / max-capacitance violator(s)")
    return not reasons, reasons, worst


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="kit/caravel/sta_verdict.py", description=__doc__.split("\n\n")[0])
    ap.add_argument("report")
    ap.add_argument("--corners", required=True)
    ap.add_argument("--violators", action="store_true", help="also require 0 slew/cap violators per corner")
    ap.add_argument("--name", default="sta")
    a = ap.parse_args(argv)
    try:
        lines = Path(a.report).read_text().splitlines()
    except OSError as e:
        print(f"{a.name}: FAIL: {e}")
        return 1
    corners = a.corners.split()
    ok, reasons, worst = verdict(lines, corners, a.violators)
    for r in reasons:
        print(f"  FAIL {r}")
    setups = [float(s) for s, _ in worst.values() if s != "none"]
    holds = [float(h) for _, h in worst.values() if h != "none"]
    summary = (f"{len(worst)}/{len(corners)} corners, worst setup {min(setups):.3f}, worst hold {min(holds):.3f}"
               if setups and holds else f"{len(worst)}/{len(corners)} corners")
    print(f"{a.name}: {'PASS' if ok else 'FAIL'} ({summary}{'' if ok else f'; {len(reasons)} problem(s)'})")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
