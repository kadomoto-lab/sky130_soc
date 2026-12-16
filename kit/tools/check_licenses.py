"""check_licenses: the licence side of the pre-publish checklist (plan section 7.4).

    python3 -m kit.tools.check_licenses [--root DIR] [--deps DIR] [--json]

Fails (exit 1) on:
  - a missing LICENSE (Apache-2.0) or NOTICE;
  - a file that the repository tracks but that belongs to a fetched third-party tree: a byte-identical copy of a
    file of the TT analog template, tt-support-tools, the Caravel user-project template, mgmt_core_wrapper
    (caravel_mgmt_soc_litex), cf-precheck or the golden Caravel GDS (compared by git blob hash with their
    checkouts under TAPEOUT_DEPS), or a file at a path only those trees or build outputs own (`caravel_dv/`
    outside `caravel_dv/cf_mcu_boot/`, `user_defines.v` and `README.md`, `vendor/`, `tapeout/`, `runs/`);
  - third-party content that NOTICE does not name: SKY130 standard-cell or device copies (SkyWater PDK) and
    package-cell copies (sky130_ip) in libs/, per library (NOTICE names `libs/<lib>` for each library that holds
    them).

Warns (exit 0) when a TAPEOUT_DEPS tree is missing, because the content comparison then cannot run for it.

Python 3 standard library only; reads files, imports nothing from libs/.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

# Fetched trees that must never be committed here (directory names under TAPEOUT_DEPS, see
# kit/tools/setup_tapeout_deps.sh). Our files that are *derived* from them (user_defines.v, the boot test) are
# allowed as long as they are not byte-identical copies.
TEMPLATE_TREES = {
    "ttsky-analog-template": "Tiny Tapeout analog template",
    "tt-support-tools": "Tiny Tapeout support tools",
    "caravel_user_project": "ChipFoundry / efabless Caravel user-project template",
    "mgmt_core_wrapper": "Caravel management core wrapper (caravel_mgmt_soc_litex)",
    "src/cf-precheck": "ChipFoundry cf-precheck",
    "golden": "golden Caravel GDS (user_project_wrapper_empty)",
}
# Paths only a third-party tree or a build output owns. caravel_dv/cf_mcu_boot/ holds our own boot test. (The
# template's .github/workflows are caught by content; this repository may have workflows of its own.)
FORBIDDEN_PREFIXES = ("vendor/", "tapeout/", "runs/", ".undine/", "llm/")
CARAVEL_DV_OURS = "caravel_dv/cf_mcu_boot/"
# our own files directly in caravel_dv/: user_defines.v (written by kit.caravel.pads from pads.yaml, NOTICE) and its README
CARAVEL_DV_OWN_FILES = ("caravel_dv/user_defines.v", "caravel_dv/README.md")
# Files too generic to say anything when they match by content.
IGNORED_NAMES = {"LICENSE", "LICENSE.md", "LICENSE.txt", "COPYING", ".gitignore", ".gitattributes", "NOTICE",
                 ".gitkeep", "__init__.py"}
MIN_BYTES = 64

PDK_KINDS = (  # (what, the token NOTICE's item names, the path pattern)
    ("standard-cell", "sky130_fd_sc_hd", re.compile(r"(?:^|/)(?:[A-Z]{2}_)?sky130_(?:fd|ef)_sc_hd__[A-Za-z0-9_]+/")),
    ("device-layout", "sky130_fd_pr", re.compile(r"(?:^|/)sky130_fd_pr__[A-Za-z0-9_]+/")),
)
SKY130_CELL = re.compile(r"(?:^|/)(?:[A-Z]{2}_)?sky130_(?:fd|ef)_(?:sc_hd|pr)__[A-Za-z0-9_]+/")


class Finding:
    def __init__(self, level: str, kind: str, path: str, text: str):
        self.level, self.kind, self.path, self.text = level, kind, path, text

    def as_dict(self) -> dict:
        return {"level": self.level, "kind": self.kind, "path": self.path, "text": self.text}

    def __str__(self) -> str:
        where = f" {self.path}" if self.path else ""
        return f"[{self.level}] {self.kind}:{where} {self.text}"


def _deps_default() -> Path:
    try:  # kit.env is the one place for TAPEOUT_DEPS; fall back to the same default without it
        from kit import env  # type: ignore
        return Path(env.TAPEOUT_DEPS).expanduser()
    except Exception:
        return Path(os.environ.get("TAPEOUT_DEPS", "~/tapeout-deps")).expanduser()


def git_files(root: Path) -> list[tuple[str, str | None]]:
    """(path, blob sha or None) of every tracked file plus the untracked, not ignored ones (a fresh clone after
    the lead's commit holds exactly these)."""
    out: list[tuple[str, str | None]] = []
    staged = subprocess.run(["git", "-C", str(root), "ls-files", "-s", "-z"], capture_output=True, check=True).stdout
    for rec in staged.split(b"\0"):
        if not rec:
            continue
        meta, path = rec.split(b"\t", 1)
        out.append((path.decode(), meta.split()[1].decode()))
    others = subprocess.run(["git", "-C", str(root), "ls-files", "-o", "--exclude-standard", "-z"],
                            capture_output=True, check=True).stdout
    out += [(p.decode(), None) for p in others.split(b"\0") if p]
    return out


def blob_sha(path: Path) -> str:
    data = path.read_bytes()
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def tree_blobs(tree: Path) -> dict[str, str]:
    """blob sha -> path of every file of a checkout (git index if it is a git tree, else hashed by walking)."""
    blobs: dict[str, str] = {}
    if (tree / ".git").exists():
        r = subprocess.run(["git", "-C", str(tree), "ls-files", "-s", "-z"], capture_output=True)
        if r.returncode == 0:
            for rec in r.stdout.split(b"\0"):
                if rec:
                    meta, p = rec.split(b"\t", 1)
                    blobs.setdefault(meta.split()[1].decode(), p.decode())
            return blobs
    for p in tree.rglob("*"):
        if p.is_file() and ".git" not in p.parts:
            try:
                blobs.setdefault(blob_sha(p), str(p.relative_to(tree)))
            except OSError:
                pass
    return blobs


def package_cells(root: Path) -> dict[str, set[str]]:
    """package name -> exported cell names, from the installed dependencies' undine-package.toml."""
    out: dict[str, set[str]] = {}
    deps = root / ".undine" / "deps"
    if not deps.is_dir():
        return out
    for man in deps.glob("*/undine-package.toml"):
        text = man.read_text(errors="replace")
        m = re.search(r"^\s*cells\s*=\s*\[(.*?)\]", text, re.S | re.M)
        cells = set(re.findall(r'"([^"]+)"', m.group(1))) if m else set()
        # PCell variant / testbench folders are copied too; every folder of the package counts
        cells |= {d.name for d in man.parent.iterdir() if d.is_dir()}
        out[man.parent.name] = cells
    return out


def notice_section(notice: str, head: str) -> str:
    """The NOTICE paragraph(s) whose first line matches head (paragraphs are separated by blank lines)."""
    paras = re.split(r"\n\s*\n", notice)
    return "\n".join(p for p in paras if p.strip() and re.search(head, p.strip().splitlines()[0], re.I))


def notice_item(section: str, token: str) -> str:
    """The parts of a NOTICE section that speak about one kind of copy: from each mention of token up to the
    next mention of another kind's token (so "standard cells in libs/x/, and device layouts in libs/y/" gives
    libs/x/ to the standard cells only)."""
    text = re.sub(r"\s+", " ", section)
    others = [t for _, t, _ in PDK_KINDS if t != token]
    out = []
    for m in re.finditer(re.escape(token), text):
        end = min([k for k in (text.find(o, m.end()) for o in others) if k >= 0] or [len(text)])
        out.append(text[m.start():end])
    return " ".join(out)


def per_lib(paths: list[str]) -> dict[str, int]:
    out: dict[str, int] = {}
    for p in paths:
        parts = p.split("/")
        if parts[0] == "libs" and len(parts) > 2:
            out[parts[1]] = out.get(parts[1], 0) + 1
    return out


def names_lib(text: str, lib: str) -> bool:
    return re.search(rf"libs/{re.escape(lib)}(?![\w])", re.sub(r"\s+", " ", text)) is not None


def check(root: Path = ROOT, deps: Path | None = None) -> list[Finding]:
    deps = deps or _deps_default()
    f: list[Finding] = []
    lic = root / "LICENSE"
    if not lic.is_file():
        f.append(Finding("error", "license", "LICENSE", "missing"))
    elif "Apache License" not in lic.read_text(errors="replace")[:400]:
        f.append(Finding("error", "license", "LICENSE", "is not the Apache License 2.0 text"))
    notice_path = root / "NOTICE"
    notice = notice_path.read_text(errors="replace") if notice_path.is_file() else ""
    if not notice:
        f.append(Finding("error", "notice", "NOTICE", "missing or empty"))

    files = git_files(root)
    # 1. paths owned by third-party trees or build outputs
    for path, _ in files:
        if path.startswith(FORBIDDEN_PREFIXES) or "/vendor/" in path:
            f.append(Finding("error", "forbidden-path", path, "third-party or build-output path is tracked"))
        if "caravel_dv/" in path and CARAVEL_DV_OURS not in path and not path.endswith(CARAVEL_DV_OWN_FILES):
            f.append(Finding("error", "forbidden-path", path,
                             "caravel_dv/ holds only cf_mcu_boot/ (our test), user_defines.v and README.md"))

    # 2. byte-identical copies of template files
    for name, what in TEMPLATE_TREES.items():
        tree = deps / name
        if not tree.is_dir():
            f.append(Finding("warn", "template-tree-missing", str(tree),
                             f"{what} not found: content comparison skipped (run kit/tools/setup_tapeout_deps.sh)"))
            continue
        blobs = tree_blobs(tree)
        for path, sha in files:
            p = root / path
            if Path(path).name in IGNORED_NAMES or not p.is_file() or p.stat().st_size < MIN_BYTES:
                continue
            sha = sha or blob_sha(p)
            if sha in blobs:
                f.append(Finding("error", "template-copy", path,
                                 f"byte-identical to {name}/{blobs[sha]} ({what}); fetch it, do not commit it"))

    # 3. NOTICE names the third-party content that is committed
    paths = [p for p, _ in files]
    pdk = [p for p in paths if SKY130_CELL.search(p)]
    pdk_sec = notice_section(notice, r"SkyWater|SKY130 PDK")
    if pdk and not pdk_sec:
        f.append(Finding("error", "notice-coverage", "NOTICE",
                         f"{len(pdk)} tracked files are SKY130 PDK cell copies (e.g. {pdk[0]}); NOTICE does not "
                         "name the SkyWater PDK"))
    elif pdk:
        for kind, token, rx in PDK_KINDS:
            item = notice_item(pdk_sec, token)
            for lib, n in sorted(per_lib([p for p in pdk if rx.search(p)]).items()):
                if not names_lib(item, lib):
                    f.append(Finding("error", "notice-coverage", "NOTICE",
                                     f"libs/{lib} holds {n} files of SKY130 {kind} copies; the NOTICE SkyWater "
                                     f"item naming {token} does not name libs/{lib}/"))
    pk = package_cells(root)
    pkg_sec = notice_section(notice, r"sky130_ip")
    for pkg, cells in sorted(pk.items()):
        copies = [p for p in paths if p.startswith("libs/") and p.count("/") >= 3 and p.split("/")[2] in cells
                  and not SKY130_CELL.search(p)]
        if not copies:
            continue
        if pkg not in notice and "sky130_ip" not in notice:
            f.append(Finding("error", "notice-coverage", "NOTICE",
                             f"{len(copies)} files in libs/ are copies of {pkg} cells (e.g. {copies[0]}); "
                             f"NOTICE does not name {pkg} / sky130_ip"))
            continue
        for lib, n in sorted(per_lib(copies).items()):
            if not names_lib(pkg_sec or notice, lib):
                f.append(Finding("error", "notice-coverage", "NOTICE",
                                 f"libs/{lib} holds {n} files of {pkg} cell copies; NOTICE's sky130_ip section "
                                 f"does not name libs/{lib}/"))
    if not pk:
        f.append(Finding("warn", "packages-missing", ".undine/deps",
                         "dependencies not installed (undine pkg sync): package-copy coverage not checked"))
    return f


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--root", type=Path, default=ROOT)
    ap.add_argument("--deps", type=Path, default=None, help="TAPEOUT_DEPS (default: kit.env / $TAPEOUT_DEPS / "
                    "~/tapeout-deps)")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    found = check(a.root.resolve(), a.deps)
    if a.json:
        print(json.dumps([x.as_dict() for x in found], indent=1))
    else:
        for x in found:
            print(x)
        n = sum(x.level == "error" for x in found)
        print(f"check_licenses: {n} error(s), {len(found) - n} warning(s)")
    return 1 if any(x.level == "error" for x in found) else 0


if __name__ == "__main__":
    sys.exit(main())
