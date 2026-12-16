"""prepublish: the pre-publish checklist of the sky130_soc template (plan section 7.5) as one script.

    python3 -m kit.tools.prepublish [--root DIR] [--only CHECK,...] [--fresh-clone] [--undine CMD]
                                    [--accepted FILE] [--suggest-accept] [--out REPORT.tsv] [--refs N] [--json]

Checks (each prints its findings with file:line references; exit 1 if any check has an error):

  history   history/*.jsonl content review: secrets (API keys, tokens, private keys, passwords), host names
            (private IPv4 addresses, this machine's host name, names in $PREPUBLISH_HOSTS), personal data
            (e-mail addresses, absolute home paths, names in $PREPUBLISH_NAMES). The logs are kept and never
            edited (decision 3); each distinct match is reported with its count and lines (line = JSON line;
            seq, op and field given).
  secrets   the same secret / e-mail / host / name patterns over every other file a fresh clone would hold.
  licenses  kit/tools/check_licenses.py.
  paths     no absolute paths (home directories under /home or /Users, /root, the agent scratch folder under
            /tmp) outside history/ and docs/history/ (error); home-relative paths (~/<dir>, $HOME/<dir>; not the kit's own
            defaults ~/tapeout-deps, ~/undine-projects and ~/.ciel, not a bare $HOME) and Undine job
            ids outside the folders D6 allows (docs/history/, evidence/, investigations/) are listed per file
            for review (not blocking).
  pins      container images pinned by digest (no :latest, no floating tag) in every script the repository
            ships: registry-qualified references anywhere, and bare Docker Hub names where an image is expected
            (`docker|podman run|pull|create`, `image:` keys, `--image`, `*IMAGE*= / *IMG*=` assignments); and
            kit/env.py's image / template constants pinned to a digest or a commit.
  readme    every number in README.md / README.ja.md that sits on a line citing evidence/ (or docs/history/)
            occurs in the cited file; cited files exist; no TODO(evidence) marker is left.
  clone     (only with --fresh-clone) `git clone` into a temporary Undine root, `undine lib sync` and
            `undine lib status` there, and `git status` clean before and after.

Accepting findings: a secret is always an error. An e-mail address, private IP, host name, absolute home path
or listed name (in history/ or in any file) is an error too, unless a row of the accept file (default
kit/tools/prepublish-accepted.tsv, committed) accepts it: tab-separated `check  path-glob  match  reason`, with
`match` exactly as the finding prints it and a non-empty reason (who decided, and why). Accepted findings are
still printed (level "accepted"); accept rows that match nothing are reported as stale. `--suggest-accept` prints
a row with an empty reason for every unaccepted finding, for the human to fill in.

Environment: PREPUBLISH_HOSTS / PREPUBLISH_NAMES (comma lists of extra words to flag; nothing private is written
into this file), UNDINE_CLI (the Undine command for --fresh-clone, default `<this python> -m undine`).

Python 3 standard library only; imports nothing from libs/.
"""
from __future__ import annotations

import argparse
import ast
import collections
import fnmatch
import json
import os
import re
import shlex
import shutil
import socket
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
try:
    from kit.tools import check_licenses  # type: ignore
except Exception:  # run as a plain script
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import check_licenses  # type: ignore  # noqa: E402

CHECKS = ("history", "secrets", "licenses", "paths", "pins", "readme", "clone")
HISTORY_DIRS = ("history/", "docs/history/")
JOB_ID_DIRS = ("history/", "docs/history/", "evidence/", "investigations/")   # D6
ACCEPTED_DEFAULT = Path("kit/tools/prepublish-accepted.tsv")
# kinds that block unless a row of the accept file accepts the exact match
GATED = ("abs-home-path", "hostname", "private-ip", "email", "name")
BINARY_EXT = {".oas", ".gds", ".png", ".jpg", ".jpeg", ".gif", ".pdf", ".zip", ".gz", ".tgz", ".xz", ".bin", ".elf",
              ".raw", ".spef", ".odb", ".pyc"}

# --- patterns -------------------------------------------------------------------------------------------------
SECRET_PATTERNS = [
    ("anthropic-key", re.compile(r"sk-ant-[A-Za-z0-9_-]{16,}")),
    ("openai-style-key", re.compile(r"\bsk-[A-Za-z0-9]{32,}\b")),
    ("github-token", re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{20,})\b")),
    ("aws-key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("slack-token", re.compile(r"\bxox[abposr]-[A-Za-z0-9-]{10,}")),
    ("private-key", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("bearer", re.compile(r"(?i)authorization:\s*bearer\s+[A-Za-z0-9._~+/-]{12,}")),
    ("credential-assignment", re.compile(
        r"(?i)\b(?:api[_-]?key|secret|access[_-]?token|auth[_-]?token|password|passwd)\b\s*[=:]\s*"
        r"['\"]?(?!\$|\{|<|None|null|true|false)[A-Za-z0-9/+_.-]{8,}")),
]
EMAIL = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}\b")
EMAIL_OK = re.compile(r"(?i)(noreply@|no-reply@|@example\.(?:com|org)|@users\.noreply\.github\.com)")
PRIVATE_IP = re.compile(r"(?<![\d.])(?:10(?:\.\d{1,3}){3}|192\.168(?:\.\d{1,3}){2}|172\.(?:1[6-9]|2\d|3[01])"
                        r"(?:\.\d{1,3}){2})(?![\d.])")
# spelled in pieces so that this file does not match itself
ABS_PATH = re.compile("(?:" + "|".join(("/" + "home/[A-Za-z0-9_.-]+", "/" + "Users/[A-Za-z0-9_.-]+",
                                         "/" + "root/[A-Za-z0-9_.]", "/" + "tmp/claude-[0-9]+")) + ")")
HOME_REL = re.compile(r"(?:(?<![\w/$~.-])~|\$HOME\b|\$\{HOME\})/([A-Za-z0-9_.-]+)")
# home-relative defaults the kit and its tools document (TAPEOUT_DEPS, the usual UNDINE_ROOT, ciel): not flagged
HOME_REL_OK = {"tapeout-deps", "undine-projects", ".ciel"}   # .ciel: ciel's default PDK_ROOT
JOB_ID = re.compile(r"(?<![\w-])\d{8}-\d{6}-[0-9a-f]{4}(?![\w-])")
IMAGE_REF = re.compile(r"\b((?:docker\.io|ghcr\.io|quay\.io|registry\.[\w.-]+|localhost)/[A-Za-z0-9._/-]+"
                       r"(?::[A-Za-z0-9._-]+)?(?:@sha256:[0-9a-f]{64})?)")
# a bare image reference as a whole token: name[/name...][:tag][@digest] (lower case, as registries require)
IMAGE_TOKEN = re.compile(r"[a-z0-9][a-z0-9._-]*(?:/[a-z0-9._-]+)*(?::[A-Za-z0-9._-]+)?(?:@sha256:[0-9a-f]{64})?")
ENGINE_CMD = re.compile(r"\b(?:docker|podman)\b(?:\s+(?:--?[\w-]+(?:[= ]\S+)?))*?\s+(?:container\s+)?"
                        r"(?:run|pull|create)\b(.*)")
IMAGE_ASSIGN = re.compile(r"(?:\b[A-Z0-9_]*(?:IMAGE|IMG)[A-Z0-9_]*\s*(?:=|:-|:=)|(?:^|\s)(?i:image):\s|--(?i:image)[= ])"
                          r"\s*(.*)")
# docker/podman run options that take a separate value
ENGINE_VALUE_OPTS = {"-v", "--volume", "-e", "--env", "-w", "--workdir", "-u", "--user", "--name", "--mount",
                     "--network", "--net", "--entrypoint", "--platform", "-p", "--publish", "--env-file", "-l",
                     "--label", "--security-opt", "--userns", "--device", "--cap-add", "--cap-drop", "-h",
                     "--hostname", "--memory", "-m", "--cpus", "--shm-size", "--ulimit", "--tmpfs", "--add-host",
                     "--group-add", "--pull", "--arch", "--os", "--log-driver", "--ipc", "--pid", "--uts"}
NUM = re.compile(r"(?<![\w.])[-+]?\d+(?:\.\d+)?(?![\w])")
EV_LINK = re.compile(r"\((?:\./)?((?:evidence|docs/history)/[^)\s#]+)(?:#[^)]*)?\)")


def _words(env: str) -> list[str]:
    return [w.strip() for w in os.environ.get(env, "").split(",") if w.strip()]


def host_patterns() -> list[tuple[str, re.Pattern]]:
    pats = [("private-ip", PRIVATE_IP)]
    names = set(_words("PREPUBLISH_HOSTS"))
    try:
        h = socket.gethostname().split(".")[0]
        if h and h not in ("localhost",):
            names.add(h)
    except OSError:
        pass
    for n in sorted(names):
        pats.append((f"hostname", re.compile(rf"(?<![\w-]){re.escape(n)}(?![\w-])")))
    return pats


def personal_patterns() -> list[tuple[str, re.Pattern]]:
    pats = [("email", EMAIL), ("abs-home-path", ABS_PATH)]
    for n in _words("PREPUBLISH_NAMES"):
        pats.append(("name", re.compile(rf"(?i)(?<![\w]){re.escape(n)}(?![\w])")))
    return pats


def mask(kind: str, s: str) -> str:
    if kind in ("anthropic-key", "openai-style-key", "github-token", "aws-key", "slack-token", "bearer",
                "credential-assignment"):
        return s[:8] + "..." + f"({len(s)} chars)"
    return s


# --- findings ---------------------------------------------------------------------------------------------------
class Accepts:
    """Rows of the accept file: (check, path glob, match, reason). Only rows with a reason accept."""

    def __init__(self, path: Path | None) -> None:
        self.path = path
        self.rows: list[dict] = []
        self.problems: list[tuple[int, str]] = []
        if path is None or not path.is_file():
            return
        for ln, raw in enumerate(path.read_text(errors="replace").splitlines(), 1):
            if not raw.strip() or raw.lstrip().startswith("#"):
                continue
            parts = raw.split("\t")
            if len(parts) < 4 or not parts[3].strip():
                self.problems.append((ln, "needs 4 tab-separated fields with a non-empty reason: " + raw[:120]))
                continue
            if parts[0] == "check" and parts[2] == "match":      # header row
                continue
            self.rows.append(dict(line=ln, check=parts[0].strip(), glob=parts[1].strip(), match=parts[2],
                                  reason=parts[3].strip(), used=0))

    def find(self, check: str, path: str, match: str) -> dict | None:
        for r in self.rows:
            if r["check"] in (check, "*") and r["match"] == match and fnmatch.fnmatchcase(path, r["glob"]):
                r["used"] += 1
                return r
        return None


class Report:
    def __init__(self, accepts: Accepts | None = None) -> None:
        self.rows: list[dict] = []
        self.accepts = accepts or Accepts(None)

    def add(self, check: str, level: str, kind: str, path: str, line: int | str, text: str, **extra) -> None:
        if kind in GATED and level in ("review", "error") and "match" in extra:
            acc = self.accepts.find(check, path, extra["match"])
            if acc:
                level = "accepted"
                text += f"  [accepted, {self.accepts.path.name}:{acc['line']}: {acc['reason']}]"
            else:
                level = "error"
                text += "  [not accepted: decide, then add a row to the accept file]"
        self.rows.append(dict(check=check, level=level, kind=kind, path=path, line=line, text=text, **extra))

    def errors(self, check: str | None = None) -> int:
        return sum(r["level"] == "error" and (check is None or r["check"] == check) for r in self.rows)


def repo_files(root: Path) -> list[str]:
    return [p for p, _ in check_licenses.git_files(root)]


def is_text(p: Path) -> bool:
    if p.suffix.lower() in BINARY_EXT or not p.is_file():
        return False
    try:
        with p.open("rb") as fh:
            return b"\0" not in fh.read(8192)
    except OSError:
        return False


def scan_text(text: str, pats) -> list[tuple[str, str]]:
    hits = []
    for kind, rx in pats:
        for m in rx.finditer(text):
            s = m.group(0)
            if kind == "email" and EMAIL_OK.search(s):
                continue
            hits.append((kind, s))
    return hits


# --- check: history ---------------------------------------------------------------------------------------------
def _walk(obj, key=""):
    if isinstance(obj, str):
        yield key, obj
    elif isinstance(obj, dict):
        for k, v in obj.items():
            yield from _walk(v, f"{key}.{k}" if key else k)
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from _walk(v, f"{key}[{i}]")


def check_history(root: Path, rep: Report, refs: int) -> None:
    pats = SECRET_PATTERNS + host_patterns() + personal_patterns()
    logs = sorted((root / "history").glob("*.jsonl"))
    if not logs:
        rep.add("history", "info", "no-logs", "history/", "", "no history/*.jsonl")
    for log in logs:
        rel = str(log.relative_to(root))
        agg: dict[tuple[str, str], list] = collections.OrderedDict()
        fields: dict[tuple[str, str], collections.Counter] = collections.defaultdict(collections.Counter)
        nlines = 0
        for ln, raw in enumerate(log.open(encoding="utf-8", errors="replace"), 1):
            nlines = ln
            try:
                rec = json.loads(raw)
            except ValueError:
                rep.add("history", "error", "bad-json", rel, ln, "line is not JSON")
                continue
            for key, s in _walk(rec):
                for kind, hit in scan_text(s, pats):
                    k = (kind, hit)
                    agg.setdefault(k, []).append((ln, rec.get("seq"), rec.get("op")))
                    fields[k][re.sub(r"\[\d+\]", "[]", key)] += 1
        for (kind, hit), where in agg.items():
            level = "review" if kind in GATED else "error"
            lines = sorted({w[0] for w in where})
            shown = ", ".join(f"{w[0]}(seq {w[1]} {w[2]})" for w in where[:refs])
            more = f" ... +{len(lines) - min(refs, len(lines))} more lines" if len(lines) > refs else ""
            fld = ", ".join(f"{f} x{n}" for f, n in fields[(kind, hit)].most_common(4))
            rep.add("history", level, kind, rel, lines[0],
                    f"{mask(kind, hit)!r}: {len(where)} occurrence(s) on {len(lines)} of {nlines} lines "
                    f"[{fld}]; lines {shown}{more}", match=mask(kind, hit), lines=lines)


# --- check: secrets / paths over the other files -----------------------------------------------------------------
def check_files(root: Path, rep: Report, which: str) -> None:
    if which == "secrets":
        pats = SECRET_PATTERNS + host_patterns() + [("email", EMAIL)] + \
            [p for p in personal_patterns() if p[0] == "name"]
    else:
        pats = [("abs-home-path", ABS_PATH)]
    acc_rel = None                    # the accept file: each row quotes the match it accepts
    if rep.accepts.path is not None:
        try:
            acc_rel = rep.accepts.path.resolve().relative_to(root.resolve()).as_posix()
        except ValueError:
            pass
    for rel in repo_files(root):
        if rel.startswith(HISTORY_DIRS):
            continue
        p = root / rel
        if not is_text(p):
            continue
        try:
            text = p.read_text(errors="replace")
        except OSError:
            continue
        soft: dict[str, list] = collections.defaultdict(list)    # per-file review lists (paths check)
        for ln, line in enumerate(text.splitlines(), 1):
            cols = line.split("\t") if rel == acc_rel else []
            for kind, hit in scan_text(line, pats):
                if kind in GATED and len(cols) >= 4 and cols[2] == mask(kind, hit):
                    continue          # an accept row's own match column (secrets are not GATED: still errors)
                level = "review" if kind in GATED else "error"
                if which == "paths":
                    level = "error"           # an absolute home path outside history/ is never accepted
                    kind = "abs-path"
                rep.add(which, level, kind, rel, ln, f"{mask(kind, hit)!r}: {line.strip()[:160]}",
                        match=mask(kind, hit))
            if which == "paths":
                for m in HOME_REL.finditer(line):
                    if m.group(1) not in HOME_REL_OK:
                        soft["home-relative"].append((ln, m.group(0)))
                if not rel.startswith(JOB_ID_DIRS):
                    for m in JOB_ID.finditer(line):
                        soft["job-id"].append((ln, m.group(0)))
        for kind, hits in soft.items():
            lines = sorted({h[0] for h in hits})
            sample = ", ".join(sorted({h[1] for h in hits})[:4])
            why = ("machine-local path: say what it is, or use a kit constant (TAPEOUT_DEPS, UNDINE_ROOT)"
                   if kind == "home-relative" else "job id outside docs/history/, evidence/, investigations/ (D6)")
            rep.add(which, "review", kind, rel, lines[0],
                    f"{len(hits)} x on lines {','.join(map(str, lines[:12]))}{' ...' if len(lines) > 12 else ''}"
                    f" ({sample}): {why}", lines=lines)


# --- check: licenses --------------------------------------------------------------------------------------------
def check_lic(root: Path, rep: Report) -> None:
    for x in check_licenses.check(root):
        rep.add("licenses", x.level, x.kind, x.path, "", x.text)


# --- check: pins ------------------------------------------------------------------------------------------------
def _logical_lines(text: str):
    """(first line number, joined text) with shell backslash continuations joined."""
    buf, start = [], 0
    for ln, line in enumerate(text.splitlines(), 1):
        if not buf:
            start = ln
        if line.rstrip().endswith("\\"):
            buf.append(line.rstrip()[:-1])
            continue
        buf.append(line)
        yield start, " ".join(buf)
        buf = []
    if buf:
        yield start, " ".join(buf)


def _tokens(s: str) -> list[str]:
    try:
        return shlex.split(s, comments=True)
    except ValueError:
        return s.split()


def _bare_image(tok: str) -> str | None:
    """tok if it is a whole image reference (not a path, variable, option or URL)."""
    tok = tok.strip("'\"")
    if not tok or tok[0] in "/$~.-{" or "://" in tok or not IMAGE_TOKEN.fullmatch(tok):
        return None
    if "/" not in tok and ":" not in tok and "@" not in tok:
        return None                  # a bare word ("bash", "ubuntu"): image or not, nothing to say about pins
    return tok


def image_refs(line: str) -> set[str]:
    refs = {m.group(1) for m in IMAGE_REF.finditer(line)}
    m = ENGINE_CMD.search(line)
    if m:
        toks, skip = _tokens(m.group(1)), False
        for t in toks:
            if skip:
                skip = False
                continue
            if t.startswith("-"):
                skip = "=" not in t and t in ENGINE_VALUE_OPTS
                continue
            ref = _bare_image(t)
            if ref:
                refs.add(ref)
            break                    # the first positional argument is the image
    for m in IMAGE_ASSIGN.finditer(line):
        rhs = m.group(1)
        inner = re.match(r"\$\{\w+:?[-=]([^}]*)\}", rhs.strip().strip("'\""))     # ${VAR:-default}
        cand = inner.group(1) if inner else (_tokens(rhs)[:1] or [""])[0]
        ref = _bare_image(cand)
        if ref:
            refs.add(ref)
    # a registry-qualified match is also seen as a bare token: keep the longer spelling only
    return {r for r in refs if not any(o != r and o.endswith("/" + r) for o in refs)}


def check_pins(root: Path, rep: Report) -> None:
    for rel in repo_files(root):
        if rel.startswith(HISTORY_DIRS + ("investigations/", "kit/tests/")) or rel.endswith(".md"):
            continue                 # kit/tests/ plants unpinned references on purpose
        p = root / rel
        if not is_text(p):
            continue
        for ln, line in _logical_lines(p.read_text(errors="replace")):
            for ref in sorted(image_refs(line)):
                if "@sha256:" in ref:
                    continue
                tag = ref.rsplit("/", 1)[-1].partition(":")[2]
                why = "':latest'" if tag == "latest" else (f"floating tag ':{tag}'" if tag else "no tag or digest")
                legacy = " (legacy script, deleted on migration)" if rel.startswith("scripts/") else ""
                rep.add("pins", "error", "image-not-pinned", rel, ln, f"{ref}: {why}; pin a @sha256 digest{legacy}")
    env = root / "kit" / "env.py"
    if not env.is_file():
        rep.add("pins", "error", "env-missing", "kit/env.py", "", "kit/env.py missing: no image / template pins")
        return
    try:
        tree = ast.parse(env.read_text())
    except SyntaxError as e:
        rep.add("pins", "error", "env-syntax", "kit/env.py", e.lineno or "", str(e))
        return
    seen = 0
    for node in ast.walk(tree):
        if not isinstance(node, ast.Assign):
            continue
        for t in node.targets:
            if not isinstance(t, ast.Name) or not re.search(r"IMAGE|TEMPLATE|PRECHECK|TOOLS_COMMIT|_REV\b|_COMMIT\b",
                                                             t.id):
                continue
            vals = [c.value for c in ast.walk(node.value) if isinstance(c, ast.Constant) and isinstance(c.value, str)]
            if "IMAGE" in t.id:
                vals = [v for v in vals if "/" in v or ":" in v or "@" in v]
                if not vals:
                    continue         # IMAGES = {label: UNDINE_IMAGE, ...}: names only, checked where defined
            seen += 1
            pinned = any(re.search(r"@sha256:[0-9a-f]{64}|(?<![0-9a-f])[0-9a-f]{7,40}(?![0-9a-f])", v) for v in vals)
            if not pinned:
                rep.add("pins", "error", "env-not-pinned", "kit/env.py", node.lineno,
                        f"{t.id} = {vals!r}: no digest or commit hash")
            else:
                rep.add("pins", "info", "env-pinned", "kit/env.py", node.lineno, f"{t.id} = {vals[0]!r}")
    if not seen:
        rep.add("pins", "error", "env-no-pins", "kit/env.py", "",
                "no IMAGE / TEMPLATE constants found (decision 8: pin the mpw_precheck digest and the "
                "ttsky-analog-template head)")


# --- check: readme ----------------------------------------------------------------------------------------------
def check_readme(root: Path, rep: Report) -> None:
    for name in ("README.md", "README.ja.md"):
        p = root / name
        if not p.is_file():
            rep.add("readme", "error", "missing", name, "", "missing")
            continue
        cache: dict[str, str] = {}
        for ln, line in enumerate(p.read_text().splitlines(), 1):
            if "TODO(evidence" in line:
                rep.add("readme", "error", "todo-evidence", name, ln, line.strip()[:160])
            links = EV_LINK.findall(line)
            if not links:
                continue
            texts = []
            for rel in links:
                q = root / rel
                if rel not in cache:
                    if q.is_dir():
                        cache[rel] = "\n".join(x.read_text(errors="replace") for x in sorted(q.rglob("*"))
                                               if x.is_file() and is_text(x))
                    elif q.is_file():
                        cache[rel] = q.read_text(errors="replace")
                    else:
                        cache[rel] = ""
                        rep.add("readme", "error", "missing-evidence", name, ln, f"cites {rel}, which does not exist")
                texts.append(cache[rel])
            body = "\n".join(texts)
            if not body:
                continue
            plain = EV_LINK.sub("", re.sub(r"\[[^\]]*\]", "", line))
            for num in sorted(set(NUM.findall(plain)), key=lambda s: (len(s), s)):
                bare = num.lstrip("+")
                if bare in ("0", "1", "2", "3") or not re.search(rf"(?<![\d.]){re.escape(bare)}(?![\d])", body):
                    if bare in ("0", "1", "2", "3"):
                        continue
                    rep.add("readme", "error", "number-not-in-evidence", name, ln,
                            f"{num} not found in {', '.join(links)}: {line.strip()[:120]}")


# --- check: clone -----------------------------------------------------------------------------------------------
def _run(cmd, cwd=None, env=None, timeout=1800):
    return subprocess.run(cmd, cwd=cwd, env=env, capture_output=True, text=True, timeout=timeout)


def check_clone(root: Path, rep: Report, undine: str | None) -> None:
    try:
        name = json.loads((root / "project.json").read_text())["name"]
    except Exception as e:  # noqa: BLE001
        rep.add("clone", "error", "project-json", "project.json", "", f"unreadable: {e}")
        return
    dirty = _run(["git", "-C", str(root), "status", "--porcelain"]).stdout.splitlines()
    if dirty:
        rep.add("clone", "error", "work-tree-dirty", ".", "",
                f"{len(dirty)} uncommitted change(s) in the checkout (the clone tests HEAD only): "
                + "; ".join(dirty[:8]) + (" ..." if len(dirty) > 8 else ""))
    cmd = shlex.split(undine or os.environ.get("UNDINE_CLI", "") or f"{shlex.quote(sys.executable)} -m undine")
    tmp = Path(tempfile.mkdtemp(prefix="prepublish-"))
    try:
        dest = tmp / name
        r = _run(["git", "clone", "--quiet", str(root), str(dest)])
        if r.returncode:
            rep.add("clone", "error", "clone-failed", ".", "", r.stderr.strip()[-400:])
            return
        st = _run(["git", "-C", str(dest), "status", "--porcelain"]).stdout.strip()
        if st:
            rep.add("clone", "error", "clone-dirty", ".", "", f"fresh clone not clean: {st[:400]}")
        for step in (["lib", "sync", name], ["lib", "status", name]):
            try:
                r = _run(cmd + ["--root", str(tmp)] + step)
            except (OSError, subprocess.TimeoutExpired) as e:
                rep.add("clone", "error", "undine-unavailable", " ".join(cmd), "", f"{e}: set UNDINE_CLI or --undine")
                return
            out = (r.stdout + r.stderr).strip()
            if r.returncode:
                rep.add("clone", "error", f"lib-{step[1]}", " ".join(step), "", f"exit {r.returncode}: {out[-800:]}")
            else:
                rep.add("clone", "info", f"lib-{step[1]}", " ".join(step), "", out[-400:])
        st = _run(["git", "-C", str(dest), "status", "--porcelain"]).stdout.strip()
        if st:
            rep.add("clone", "error", "clone-dirty-after-sync", ".", "", f"lib sync left changes: {st[:400]}")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


# --- main -------------------------------------------------------------------------------------------------------
def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--root", type=Path, default=ROOT)
    ap.add_argument("--only", default="", help=f"comma list of {', '.join(CHECKS)}")
    ap.add_argument("--fresh-clone", action="store_true", help="also run the clone check (network, minutes)")
    ap.add_argument("--undine", default=None, help="Undine command for the clone check (default $UNDINE_CLI)")
    ap.add_argument("--refs", type=int, default=6, help="line references shown per history match")
    ap.add_argument("--accepted", type=Path, default=None,
                    help=f"accept file (default <root>/{ACCEPTED_DEFAULT})")
    ap.add_argument("--suggest-accept", action="store_true",
                    help="print an accept-file row (empty reason) for every unaccepted gated finding")
    ap.add_argument("--out", type=Path, help="write every finding (all line numbers) as TSV")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    root = a.root.resolve()
    want = [c for c in (a.only.split(",") if a.only else CHECKS) if c]
    bad = [c for c in want if c not in CHECKS]
    if bad:
        ap.error(f"unknown check(s): {bad}")
    if "clone" in want and not a.fresh_clone and not a.only:
        want.remove("clone")
    acc_path = a.accepted if a.accepted is not None else root / ACCEPTED_DEFAULT
    rep = Report(Accepts(acc_path))
    for c in want:
        if c == "history":
            check_history(root, rep, a.refs)
        elif c in ("secrets", "paths"):
            check_files(root, rep, c)
        elif c == "licenses":
            check_lic(root, rep)
        elif c == "pins":
            check_pins(root, rep)
        elif c == "readme":
            check_readme(root, rep)
        elif c == "clone":
            check_clone(root, rep, a.undine)
    acc = rep.accepts
    for ln, why in acc.problems:
        rep.add("accepted", "error", "accept-row", str(acc_path.name), ln, why)
    ran = set(want)
    for r in acc.rows:
        if not r["used"] and (r["check"] in ran or r["check"] == "*"):
            rep.add("accepted", "review", "accept-stale", str(acc_path.name), r["line"],
                    f"accepts {r['match']!r} in {r['glob']} ({r['check']}), which no finding matched")
    if any(r["check"] == "accepted" for r in rep.rows):
        want = list(want) + ["accepted"]
    if a.suggest_accept:
        seen: set[tuple] = set()
        for r in rep.rows:
            key = (r["check"], r["path"], r.get("match"))
            if r["kind"] in GATED and r["level"] == "error" and "match" in r and key not in seen:
                seen.add(key)
                print(f"{r['check']}\t{r['path']}\t{r['match']}\t")
        return 1 if rep.errors() else 0
    if a.out:
        with a.out.open("w") as fh:
            fh.write("check\tlevel\tkind\tpath\tline\ttext\tall_lines\n")
            for r in rep.rows:
                lines = ",".join(map(str, r.get("lines", []))) or str(r["line"])
                fh.write("\t".join(str(r[k]).replace("\t", " ").replace("\n", " ")
                                   for k in ("check", "level", "kind", "path", "line", "text")) + f"\t{lines}\n")
    if a.json:
        print(json.dumps([{k: v for k, v in r.items() if k != "lines"} for r in rep.rows], indent=1))
    else:
        for c in want:
            rows = [r for r in rep.rows if r["check"] == c]
            n_err = sum(r["level"] == "error" for r in rows)
            n_rev = sum(r["level"] == "review" for r in rows)
            n_acc = sum(r["level"] == "accepted" for r in rows)
            print(f"== {c}: {'PASS' if not n_err else 'FAIL'} ({n_err} error, {n_acc} accepted, {n_rev} to review, "
                  f"{len(rows) - n_err - n_rev - n_acc} other)")
            for r in rows:
                loc = f"{r['path']}:{r['line']}" if r["line"] != "" else r["path"]
                print(f"  [{r['level']}] {r['kind']} {loc}: {r['text']}")
    return 1 if rep.errors() else 0


if __name__ == "__main__":
    sys.exit(main())
