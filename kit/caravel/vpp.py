"""Small (System)Verilog helpers for the Caravel scripts: comment stripping, a preprocessor for the few directives a
Caravel wrapper uses (`define / `ifdef / `ifndef / `else / `endif and macro use), and the ANSI port list of a module.

Standard library only, so the shell scripts can run it with the host's python3 (`python3 kit/caravel/vpp.py ...`).
It is not a Verilog parser: it reads the coding style of a structural wrapper and of an ANSI module header.

  python3 kit/caravel/vpp.py pp FILE [-D NAME[=VALUE]]...   preprocessed text on stdout (directives removed)
  python3 kit/caravel/vpp.py ports FILE MODULE              one line per port: dir name msb lsb
"""
from __future__ import annotations

import re
import sys

__all__ = ["strip_comments", "preprocess", "ports", "Port"]


def strip_comments(text: str) -> str:
    """Removes // and /* */ comments, keeping strings and line breaks (line numbers stay)."""
    out, i, n = [], 0, len(text)
    while i < n:
        c = text[i]
        if c == '"':
            j = i + 1
            while j < n and text[j] != '"':
                j += 2 if text[j] == "\\" else 1
            out.append(text[i:j + 1])
            i = j + 1
        elif text.startswith("//", i):
            j = text.find("\n", i)
            i = n if j < 0 else j
        elif text.startswith("/*", i):
            j = text.find("*/", i + 2)
            j = n if j < 0 else j + 2
            out.append("\n" * text.count("\n", i, j))
            i = j
        else:
            out.append(c)
            i += 1
    return "".join(out)


_DIRECTIVE = re.compile(r"^\s*`(\w+)\b(.*)$")


def preprocess(text: str, defines: dict[str, str] | None = None) -> str:
    """`ifdef / `ifndef / `else / `endif and `define handled, macro uses substituted, every other directive line
    (`timescale, `default_nettype, `include, ...) dropped."""
    defs = dict(defines or {})
    out, stack = [], []          # stack: (active, any branch taken)
    for line in strip_comments(text).split("\n"):
        m = _DIRECTIVE.match(line)
        active = all(a for a, _ in stack)
        if m:
            d, rest = m.group(1), m.group(2).strip()
            if d in ("ifdef", "ifndef"):
                cond = (rest.split()[0] in defs) == (d == "ifdef")
                stack.append((cond, cond))
            elif d == "elsif":
                a, taken = stack.pop()
                cond = not taken and rest.split()[0] in defs
                stack.append((cond, taken or cond))
            elif d == "else":
                a, taken = stack.pop()
                stack.append((not taken, True))
            elif d == "endif":
                stack.pop()
            elif d == "define" and active:
                parts = rest.split(None, 1)
                defs[parts[0]] = parts[1].strip() if len(parts) > 1 else ""
            elif d == "undef" and active:
                defs.pop(rest.split()[0], None)
            out.append("")
            continue
        if not active:
            out.append("")
            continue
        out.append(re.sub(r"`(\w+)", lambda k: defs.get(k.group(1), k.group(0)), line))
    if stack:
        raise ValueError("unbalanced `ifdef")
    return fold_ranges("\n".join(out))


def fold_ranges(text: str) -> str:
    """[38-1:0] -> [37:0]: constant arithmetic in ranges (after macro substitution), for readers without it."""
    def one(e: str) -> str:
        e2 = e.strip()
        if not (re.fullmatch(r"[\d\s+\-*]+", e2) and re.search(r"[+\-*]", e2)):
            return e
        try:
            return str(eval(e2, {"__builtins__": {}}))      # digits and + - * only (checked)
        except SyntaxError:                                   # [8*i +: 8] and the like: left as written
            return e
    return re.sub(r"\[([^\[\]:]+):([^\[\]:]+)\]", lambda m: f"[{one(m.group(1))}:{one(m.group(2))}]", text)


class Port:
    def __init__(self, direction: str, name: str, msb: int | None, lsb: int | None):
        self.dir, self.name, self.msb, self.lsb = direction, name, msb, lsb

    @property
    def width(self) -> int:
        return 1 if self.msb is None else abs(self.msb - self.lsb) + 1

    def bits(self) -> list[str]:
        if self.msb is None:
            return [self.name]
        lo, hi = sorted((self.msb, self.lsb))
        return [f"{self.name}[{i}]" for i in range(lo, hi + 1)]

    def __repr__(self):
        return f"Port({self.dir} {self.name}{'' if self.msb is None else f'[{self.msb}:{self.lsb}]'})"


def _int(expr: str, params: dict[str, int]) -> int:
    e = expr
    for k, v in params.items():
        e = re.sub(rf"\b{k}\b", str(v), e)
    if not re.fullmatch(r"[\d\s+\-*/()]+", e):
        raise ValueError(f"cannot evaluate the range bound {expr!r}")
    return int(eval(e, {"__builtins__": {}}))   # digits and arithmetic only (checked above)


def ports(text: str, module: str, defines: dict[str, str] | None = None) -> list[Port]:
    """The ANSI port list of `module` (power pins under `ifdef USE_POWER_PINS left out unless defined)."""
    src = preprocess(text, defines)
    m = re.search(rf"\bmodule\s+{re.escape(module)}\b", src)
    if not m:
        raise ValueError(f"no module {module}")
    i = m.end()
    params: dict[str, int] = {}
    rest = src[i:].lstrip()
    if rest.startswith("#"):
        j = src.index("(", i)
        depth, k = 0, j
        while True:
            depth += {"(": 1, ")": -1}.get(src[k], 0)
            if depth == 0:
                break
            k += 1
        for pm in re.finditer(r"parameter\s+(?:\w+\s+)?(?:\[[^\]]*\]\s*)?(\w+)\s*=\s*(\d+)", src[j:k]):
            params[pm.group(1)] = int(pm.group(2))
        i = k + 1
    j = src.index("(", i)
    depth, k = 0, j
    while True:
        depth += {"(": 1, ")": -1}.get(src[k], 0)
        if depth == 0:
            break
        k += 1
    body = src[j + 1:k]
    out: list[Port] = []
    cur_dir, cur_rng = None, None
    for item in body.split(","):
        item = " ".join(item.split())
        if not item:
            continue
        pm = re.match(r"^(?:(input|output|inout)\s+)?(?:(?:wire|logic|reg|var|signed|unsigned)\s+)*"
                      r"(?:\[([^:\]]+):([^\]]+)\]\s*)?(\w+)$", item)
        if not pm:
            raise ValueError(f"cannot read the port declaration {item!r} of {module}")
        d, a, b, name = pm.groups()
        if d:
            cur_dir, cur_rng = d, ((a, b) if a is not None else None)
        elif a is not None:
            cur_rng = (a, b)
        if cur_dir is None:
            raise ValueError(f"{module}: non-ANSI port list (port {name} without a direction)")
        rng = (a, b) if a is not None else (cur_rng if not d else None)
        msb = lsb = None
        if rng:
            msb, lsb = _int(rng[0], params), _int(rng[1], params)
        out.append(Port(cur_dir, name, msb, lsb))
    return out


def main(argv: list[str]) -> int:
    if len(argv) >= 2 and argv[0] == "pp":
        defs = {}
        for a in argv[2:]:
            if a.startswith("-D"):
                k, _, v = a[2:].partition("=")
                defs[k] = v
        sys.stdout.write(preprocess(open(argv[1]).read(), defs) + "\n")
        return 0
    if len(argv) == 3 and argv[0] == "ports":
        for p in ports(open(argv[1]).read(), argv[2]):
            print(p.dir, p.name, "" if p.msb is None else p.msb, "" if p.lsb is None else p.lsb)
        return 0
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
