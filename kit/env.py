"""kit.env: where Undine, the project and the tape-out dependencies are, and one way to call Undine.

    from kit.env import call, changeset_open, changeset_state, wait_job, KitError
    cid = changeset_open("create soc_tt_bgr")              # this process's MCP session now writes into it
    call("create_library", name="soc_tt_bgr", reason="a new TT tile")
    changeset_state(cid)                                    # 'open' until a person applies (or discards) it

Every value can be set from the environment, so a fork, another machine or the Docker image needs no edit here:

    UNDINE_URL      the server (default http://127.0.0.1:8710)
    UNDINE_ROOT     the projects root the server and the CLI use (default: the folder that holds this project)
    UNDINE_PROJECT  the project's name on the server (default: this checkout's folder name, which Undine requires to
                    equal project.json "name"; `python -m kit.derive doctor` checks it)
    TAPEOUT_DEPS    TT / Caravel tape-out dependencies (default ~/tapeout-deps; kit/tools/setup_tapeout_deps.sh)
    UNDINE_CLI      the Undine command line (default: this Python with `-m undine`)
    UNDINE_AGENT    the agent name the kit's tool calls carry (default "kit")
    UNDINE_IMAGE, MPW_PRECHECK_IMAGE, LIBRELANE_IMAGE   override the pinned container images below

Tool calls (call) go over MCP, to the server's /mcp endpoint through Undine's own client (undine.client.Undine: the
MCP session, its bearer token from <root>/mcp-token, retries), not over the HTTP API: a changeset belongs to an MCP
session. Job and changeset reads (http, wait_job, changeset_state) use the HTTP API under /api. One MCP session per
process: a changeset opened (or continued with use_changeset) is the one later writes go to; the session ends when
the process exits (close).
The kit never applies a changeset (D8): that is the person's step in Undine's review.

The kit runs in Undine's Python environment; `undine` is imported only by the functions that need it, so the rest of
the kit (and its tests) also import without it.
"""
from __future__ import annotations

import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

# ------------------------------------------------------------------------------------------------ where things are

KIT_DIR = Path(__file__).resolve().parent
PROJECT_DIR = Path(os.environ.get("UNDINE_PROJECT_DIR") or KIT_DIR.parent).expanduser().resolve()
UNDINE_URL = os.environ.get("UNDINE_URL", "http://127.0.0.1:8710").rstrip("/")
UNDINE_ROOT = Path(os.environ.get("UNDINE_ROOT") or PROJECT_DIR.parent).expanduser()
PROJECT = os.environ.get("UNDINE_PROJECT") or PROJECT_DIR.name or "sky130_soc"
TAPEOUT_DEPS = Path(os.environ.get("TAPEOUT_DEPS", "~/tapeout-deps")).expanduser()
AGENT = os.environ.get("UNDINE_AGENT", "kit")

# The oldest Undine the kit supports: the merge of kadomoto-lab/undine-eda #53, the last of #42-#53 (D3: no
# compatibility layer; a step that needs a newer one refuses and names the PR).
MIN_UNDINE = "ae4d681"
MIN_UNDINE_NOTE = "kadomoto-lab/undine-eda main at ae4d681 (all of #42-#53 merged)"

# ------------------------------------------------------------------------------------------------ pins (decision 8)
# Container images by digest, tape-out dependencies by commit. setup_tapeout_deps.sh and the precheck scripts read
# these (python -m kit.env pins prints them as shell assignments).
# the published undine-eda image, tag sha-ae4d681 (= MIN_UNDINE); the same digest as TT_PRECHECK_IMAGE in kit/tt/pins.env
UNDINE_IMAGE = os.environ.get(
    "UNDINE_IMAGE",
    "ghcr.io/kadomoto-lab/undine-eda@sha256:58000f0f9c32c3ac8529d3aa809f2a2eba7981c860cc9d0512c4f345503dfed6")
MPW_PRECHECK_IMAGE = os.environ.get(
    "MPW_PRECHECK_IMAGE",
    "docker.io/chipfoundry/mpw_precheck@sha256:14e87a52cbc307e42f9ae65b0b420f1f8953d63021962ce59a77e257dd0f0841")
LIBRELANE_IMAGE = os.environ.get(
    "LIBRELANE_IMAGE",
    "ghcr.io/librelane/librelane@sha256:24640bd645ae992fa22d4a3e18fde10d728763c78fb140184f9975aa6c7d3e5e")  # 3.0.17
TT_TEMPLATE_COMMIT = "d774a89a9a5ff415f9c220ef304ccd0ee45256cc"      # TinyTapeout/ttsky-analog-template head
TT_TOOLS_COMMIT = "53ac72e47ea11d042505263ca35e0a7683d12a86"         # TinyTapeout/tt-support-tools
TT_PDK_COMMIT = "0536d02d875c8f67dd7cca3902ac457e62f20005"           # open_pdks of TT's precheck sky130A
CARAVEL_TEMPLATE_COMMIT = "b510613cec367828966b37583f9090ac5ddb6491"  # chipfoundry/caravel_user_project
MGMT_CORE_COMMIT = "503eda0790085712ffef7f4ad8934c7daed3237f"        # efabless/caravel_mgmt_soc_litex mgmt_core_wrapper

CONTAINERS = {"undine-eda (TT precheck tools)": UNDINE_IMAGE, "mpw_precheck (cf precheck)": MPW_PRECHECK_IMAGE,
          "librelane": LIBRELANE_IMAGE}
# TAPEOUT_DEPS layout: (path, pinned commit, what reads it, whether only Caravel designs need it)
TAPEOUT_DEPS_PINS = [
    ("ttsky-analog-template", TT_TEMPLATE_COMMIT, "TT repo files (kit.tt repo)", False),
    ("tt-support-tools", TT_TOOLS_COMMIT, "TT precheck (kit/tt/precheck.sh)", False),
    ("pdks-tt/sky130A", TT_PDK_COMMIT, "TT precheck's second sky130A (MR_licon.SP.6, gotcha L1)", False),
    ("caravel_user_project", CARAVEL_TEMPLATE_COMMIT, "Caravel wrapper template", True),
    ("mgmt_core_wrapper", MGMT_CORE_COMMIT, "Caravel simulation", True),
]

# The tools each kit step calls on the server, and the Undine PR that brought them (doctor names a missing one).
STEP_TOOLS = {
    "derive": {"open_changeset": None, "create_library": None, "list_changesets": None},
    "prepare": {"tt_frame": "#48", "tt_connect_pin": "#48", "tt_power": "#48", "tt_tie_row": "#48",
                "tt_antenna_diode": "#48", "place_cell": None, "import_layout": None, "run_librelane": None},
    "finish": {"tt_connectivity": "#48", "run_checks": None},
    "sim-plan": {"check_specs": None},
}
# What the kit needs from Undine (no fallback, D3), each a top-level name that its PR added: (module, name, PR, the
# PR's merge commit on main). Where Undine is no git checkout (the image, ~/undine/pubJ), doctor checks these in the
# source instead of the commit; test_env checks, in a checkout, that each name is absent at the merge's first parent.
UNDINE_FEATURES = [
    ("undine.design.integration", "collect", "#47 integration constraints / stand-ins", "108c445"),
    ("undine.agents.tt_tools", "tiles_of", "#48 TT tile assembly tools", "0c63db6"),
    ("undine.simulation.cellfix", "corrected", "#49 diode_2 scale / container cancel", "a3d6e65"),
    ("undine.checks.tapeout", "tt_submitted", "#51 TT export: one top cell, top_module", "626a0a0"),
    ("undine.checks.parasitics", "magic_scaled_params", "#52 Magic diode units / antenna evidence", "f9d2bb5"),
    ("undine.checks.caravel", "write_tree", "#53 Caravel wrapper sign-off", "ae4d681"),
]
# #50 (the image ships sky130_ip 0.3.0) adds no Undine source; check 4 (lib status) sees the dependency itself.
EDA_TOOLS = ("ngspice", "klayout", "xschem", "netgen", "magic")


class KitError(Exception):
    """A kit step cannot go on: the message says why and, where it can, what to do."""


# ------------------------------------------------------------------------------------------------ the HTTP API


def http(method: str, path: str, body=None, timeout: float = 120, url: str | None = None):
    """One request to the server's HTTP API (/api/...; a path without /api/ is the project's /api/p/<project>/...),
    as scripts/ttlib.py's Api.req: the parsed JSON answer, KitError with the server's text."""
    base = (url or UNDINE_URL).rstrip("/")
    full = base + (path if path.startswith("/api/") else f"/api/p/{PROJECT}/{path.lstrip('/')}")
    data = None if body is None else json.dumps(body).encode()
    req = urllib.request.Request(full, data=data, method=method, headers={"content-type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            text = resp.read()
    except urllib.error.HTTPError as e:
        raise KitError(f"{method} {path}: HTTP {e.code}: {e.read().decode(errors='replace')[:2000]}") from None
    except (urllib.error.URLError, OSError) as e:
        raise KitError(f"Undine at {base} cannot be reached ({getattr(e, 'reason', e)}): start it "
                       f"(`undine --root {UNDINE_ROOT} serve --port 8710 --mcp`) or set UNDINE_URL") from None
    return json.loads(text) if text else None


# ------------------------------------------------------------------------------------------------ tool calls

_CLIENT = None
_TARGET_OK = False


def _client():
    global _CLIENT
    if _CLIENT is None:
        try:
            from undine.client import Undine
        except ImportError as e:
            raise KitError(f"the undine package is not importable ({e}): run the kit in Undine's environment "
                           "(kit/README.md, 'Running the kit')") from None
        _CLIENT = Undine(project=PROJECT, url=UNDINE_URL, agent=AGENT, client="sky130_soc-kit")
        import atexit
        atexit.register(close)
    return _CLIENT


def close() -> None:
    """Ends this process's MCP session (registered at exit): the server lets go of the changeset it wrote, which stays
    open for review, and saves that working copy's open layouts into its files (a commit of the working copy), so
    what a later process reads there (kit.tt xor --changeset) is what the changeset holds."""
    global _CLIENT
    c, _CLIENT = _CLIENT, None
    if c is not None:
        try:
            c.close()
        except Exception:                     # noqa: BLE001  (exiting: the lease lapses by itself in 120 s)
            pass


def call(tool: str, **args) -> dict:
    """One Undine tool (the assistant's and MCP clients' tools: `undine tools` lists them) on PROJECT. The result as
    a dict (a tool answering a list or text: {"result": it}); KitError with the server's message when it refuses."""
    try:
        from undine.client import UndineError
    except ImportError as e:
        raise KitError(f"the undine package is not importable ({e}): run the kit in Undine's environment "
                       "(kit/README.md)") from None
    try:
        out = _client().call(tool, **args)
    except UndineError as e:                    # ToolError is one: the tool refused, its message says why
        raise KitError(f"{tool}: {e}") from None
    return out if isinstance(out, dict) else {"result": out}


def tool_names() -> set[str]:
    """The tools the server offers (MCP tools/list)."""
    try:
        from undine.client import UndineError
        return {t["name"] for t in _client().tools()}
    except ImportError as e:
        raise KitError(f"the undine package is not importable ({e})") from None
    except UndineError as e:
        raise KitError(str(e)) from None


def check_target() -> None:
    """Refuses to write through a server that would not write this checkout: the server's root / PROJECT must be
    PROJECT_DIR (a copy whose project.json names another project, or a server of another root, would edit that
    one). Done once per process, by changeset_open."""
    global _TARGET_OK
    if _TARGET_OK:
        return
    h = http("GET", "/api/health")
    there = Path(h.get("root") or "").expanduser() / PROJECT
    if not there.exists() or there.resolve() != PROJECT_DIR:
        raise KitError(f"the server at {UNDINE_URL} serves {there}, not this checkout {PROJECT_DIR}: set UNDINE_URL "
                       f"to a server whose root holds it (`undine --root {PROJECT_DIR.parent} serve --mcp`), or "
                       "UNDINE_PROJECT to its folder name")
    if not h.get("mcp"):
        raise KitError(f"the server at {UNDINE_URL} has MCP off: restart it with --mcp")
    name = _project_json_name(PROJECT_DIR)
    if name != PROJECT_DIR.name:
        raise KitError(f"project.json names the project {name!r}, its folder is {PROJECT_DIR.name!r}: run "
                       f"`python -m kit.derive --project {PROJECT_DIR.name}` first")
    _TARGET_OK = True


def changeset_open(title: str, reason: str | None = None) -> str:
    """Opens a changeset in this process's session (the one later call()s write into) and returns its id. A person
    applies it in Undine; the kit never does."""
    check_target()
    out = call("open_changeset", title=title, reason=reason or title)
    cid = out.get("id")
    if not cid:
        raise KitError(f"open_changeset gave no id: {out}")
    return cid


def use_changeset(cid: str) -> dict:
    """Continues an open changeset (opened by an earlier process) in this session: later writes go into it."""
    check_target()
    return call("open_changeset", id=cid)


def changeset_state(cid: str) -> str:
    """'open', 'applied', 'discarded', ... of a changeset of PROJECT (HTTP API)."""
    meta = http("GET", f"changesets/{cid}")
    return str((meta or {}).get("status") or "unknown")


TERMINAL = ("done", "failed", "cancelled", "interrupted", "unknown")      # Undine's (simulation/sim.py) today
ACTIVE = ("queued", "running")                    # wait_job waits only on these: any other state ends the wait


def wait_job(job_id: str, poll_s: float = 30, timeout_s: float | None = None, changeset: str | None = None) -> dict:
    """Polls a job of PROJECT, or with changeset of the preview PROJECT~changeset (a job started in an open
    changeset belongs to the preview; the main project answers 404), (simulation, check, LibreLane) until it is no longer queued or running and returns its
    status (with the last log lines). A job that failed is returned, not raised: its status says why. KitError on
    timeout_s. Long jobs: Undine's skill references/long-jobs.md."""
    t0 = time.time()
    while True:
        st = http("GET", f"/api/p/{PROJECT}~{changeset}/jobs/{job_id}" if changeset else f"jobs/{job_id}")
        if (st or {}).get("state") not in ACTIVE:
            return st
        if timeout_s is not None and time.time() - t0 > timeout_s:
            raise KitError(f"job {job_id} still {st.get('state')} after {timeout_s:.0f} s")
        time.sleep(poll_s)


# ------------------------------------------------------------------------------------------------ the CLI


def undine_cmd() -> list[str]:
    """The Undine command line with the projects root: $UNDINE_CLI, or this Python with -m undine."""
    cli = os.environ.get("UNDINE_CLI")
    base = shlex.split(cli) if cli else [sys.executable, "-m", "undine"]
    return base + ["--root", str(UNDINE_ROOT)]


def undine_cli(*args: str, check: bool = False, timeout: float = 1800) -> subprocess.CompletedProcess:
    """Runs `undine --root UNDINE_ROOT ARGS...` and returns it (stdout and stderr together in .stdout)."""
    cmd = undine_cmd() + list(args)
    try:
        r = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=timeout)
    except OSError as e:
        raise KitError(f"cannot run {' '.join(cmd[:3])}: {e}: set UNDINE_CLI") from None
    if check and r.returncode:
        raise KitError(f"`undine {' '.join(args)}` failed ({r.returncode}):\n{r.stdout[-3000:]}")
    return r


def fix_cmd(*args: str) -> str:
    """How a person runs `undine ARGS` (for a fix text)."""
    root = [] if UNDINE_ROOT == Path("~/undine-projects").expanduser() else ["--root", str(UNDINE_ROOT)]
    return " ".join(shlex.quote(a) for a in ["undine", *root, *args])


# ------------------------------------------------------------------------------------------------ doctor


class Check(tuple):
    """(name, ok, fix_text), plus .detail: what was found."""

    def __new__(cls, name: str, ok: bool, fix: str, detail: str = ""):
        t = super().__new__(cls, (name, bool(ok), "" if ok else fix))
        t.detail = detail
        return t

    name = property(lambda s: s[0])
    ok = property(lambda s: s[1])
    fix = property(lambda s: s[2])


def _project_json_name(d: Path) -> str | None:
    try:
        return json.loads((d / "project.json").read_text()).get("name")
    except (OSError, ValueError):
        return None


def _git(d: Path, *args: str) -> str | None:
    try:
        r = subprocess.run(["git", "-C", str(d), *args], capture_output=True, text=True, timeout=60)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return r.stdout.strip() if r.returncode == 0 else None


def _source_has(module: str, name: str) -> bool | None:
    """Whether Undine's module defines `name` at its top level (read from the source, nothing imported); None when
    the undine package is not found."""
    import importlib.util
    try:
        spec = importlib.util.find_spec(module)
    except (ImportError, ValueError):
        return None if importlib.util.find_spec("undine") is None else False
    if spec is None or not spec.origin:
        return None if importlib.util.find_spec("undine") is None else False
    try:
        text = Path(spec.origin).read_text()
    except OSError:
        return False
    return re.search(rf"^(?:def|class)\s+{re.escape(name)}\b|^{re.escape(name)}\s*[:=]", text, re.M) is not None


def undine_checkout() -> Path | None:
    """The Undine source tree the kit's `undine` package comes from (server/undine/__init__.py -> its top)."""
    import importlib.util
    spec = importlib.util.find_spec("undine")
    return Path(spec.origin).resolve().parents[2] if spec and spec.origin else None


def check_server(url: str | None = None, root: Path | None = None, project_dir: Path | None = None) -> Check:
    """(1) The server answers, serves this root with MCP on, offers every tool the kit's steps call, and the Undine
    the kit runs with is MIN_UNDINE or later (git ancestry in a checkout, else the features of #47-#53)."""
    url, root, pdir = url or UNDINE_URL, Path(root or UNDINE_ROOT), Path(project_dir or PROJECT_DIR)
    name = "server reachable, Undine >= " + MIN_UNDINE
    try:
        h = http("GET", "/api/health", url=url, timeout=15)
    except KitError as e:
        return Check(name, False, f"start Undine on this root: `{fix_cmd('serve', '--port', '8710', '--mcp')}`, or "
                                  f"set UNDINE_URL to the server that serves {root}", str(e))
    problems, fixes = [], []
    sroot = Path(h.get("root") or "")
    if sroot.expanduser().resolve() != root.expanduser().resolve():
        problems.append(f"the server serves {sroot}, not {root}")
        fixes.append(f"set UNDINE_URL to a server of {root}, or UNDINE_ROOT={sroot} with the project in it")
    elif not (sroot / pdir.name / "project.json").is_file() or (sroot / pdir.name).resolve() != pdir.resolve():
        problems.append(f"the server's root has no project {pdir.name} at {pdir}")
        fixes.append(f"clone the project into {sroot}")
    if not h.get("mcp"):
        problems.append("MCP is off")
        fixes.append("restart the server with --mcp")
    # the Undine package the kit imports: its commit, else its features
    co = undine_checkout()
    if co is None:
        problems.append("the undine package is not importable here")
        fixes.append("run the kit in Undine's environment (kit/README.md, 'Running the kit')")
    else:
        head = _git(co, "rev-parse", "HEAD")
        if head is not None:
            known = _git(co, "cat-file", "-e", f"{MIN_UNDINE}^{{commit}}") is not None
            if not known or _git(co, "merge-base", "--is-ancestor", MIN_UNDINE, "HEAD") is None:
                problems.append(f"Undine at {co} is {head[:9]}, not {MIN_UNDINE} or later")
                fixes.append(f"update Undine to {MIN_UNDINE_NOTE} or later (`git -C {co} pull`, then `pixi install`)")
        missing = [pr for mod, sym, pr, _ in UNDINE_FEATURES if not _source_has(mod, sym)]
        if missing:
            problems.append(f"Undine at {co} lacks {', '.join(dict.fromkeys(missing))}")
            fixes.append(f"update Undine to {MIN_UNDINE_NOTE} or later")
    if h.get("mcp") and co is not None:            # the tool list is read with the undine client
        try:
            have = tool_names() if url == UNDINE_URL else _tool_names_at(url)
        except KitError as e:
            have = None
            problems.append(f"the MCP tool list cannot be read ({e})")
            fixes.append("check the token in <root>/mcp-token (or $UNDINE_MCP_TOKEN)")
        if have is not None:
            gone = {f"{t} ({step}{', from ' + pr if pr else ''})" for step, ts in STEP_TOOLS.items()
                    for t, pr in ts.items() if t not in have}
            if gone:
                problems.append("the server lacks tools: " + ", ".join(sorted(gone)))
                fixes.append(f"update the server to {MIN_UNDINE_NOTE} or later and restart it")
    ok = not problems
    return Check(name, ok, "; ".join(dict.fromkeys(fixes)),
                 f"{url}: root {sroot}, mcp {'on' if h.get('mcp') else 'off'}" + ("" if ok else "; " + "; ".join(problems)))


def _tool_names_at(url: str) -> set[str]:
    try:
        from undine.client import Undine, UndineError
    except ImportError as e:
        raise KitError(str(e)) from None
    try:
        u = Undine(project=PROJECT, url=url, client="sky130_soc-kit")
        try:
            return {t["name"] for t in u.tools()}
        finally:
            u.close()
    except UndineError as e:
        raise KitError(str(e)) from None


def check_name(project_dir: Path | None = None) -> Check:
    """(2) project.json "name" equals the folder name (Undine finds a project by its folder)."""
    d = Path(project_dir or PROJECT_DIR)
    name = _project_json_name(d)
    ok = name == d.name
    return Check("project name == folder", ok,
                 f"`python -m kit.derive --project {d.name}` (sets project.json \"name\"), or rename the folder to "
                 f"{name}", f"project.json name {name!r}, folder {d.name!r}")


def check_git_setup(project_dir: Path | None = None) -> Check:
    """(3) The project is a git repository with Undine's merge driver configured (else changesets are refused)."""
    d = Path(project_dir or PROJECT_DIR)
    top = _git(d, "rev-parse", "--show-toplevel")
    name = "git-setup done (merge.undine.driver)"
    if top is None:
        return Check(name, False, f"`git init` (or clone the template), then `{fix_cmd('git-setup', d.name)}`",
                     f"{d} is in no git repository")
    drv = _git(d, "config", "--get", "merge.undine.driver")
    return Check(name, bool(drv), f"`{fix_cmd('git-setup', d.name)}`",
                 f"merge.undine.driver = {drv}" if drv else f"merge.undine.driver not set in {top}")


def undine_importable() -> bool:
    import importlib.util
    try:
        return importlib.util.find_spec("undine") is not None
    except (ImportError, ValueError):
        return False


NO_UNDINE_FIX = ("run the kit in Undine's Python environment (kit/README.md, 'Running the kit': pixi run ... python "
                 "-m kit.derive doctor), or set UNDINE_CLI")


def check_deps(project_dir: Path | None = None, name_ok: bool = True) -> Check:
    """(4) The dependencies are installed as undine.lock says (`undine lib status` clean). name_ok=False (check 2
    failed): Undine's own fix lines would name project.json's project, not this folder, so they are left out."""
    d = Path(project_dir or PROJECT_DIR)
    name = "deps synced (lib status clean)"
    if not os.environ.get("UNDINE_CLI") and not undine_importable():
        return Check(name, False, NO_UNDINE_FIX, "not checked: the undine package is not importable by "
                     f"{sys.executable} and UNDINE_CLI is not set")
    try:
        r = undine_cli("lib", "status", d.name, timeout=600)
    except (KitError, subprocess.TimeoutExpired) as e:
        return Check(name, False, "set UNDINE_CLI to the Undine command", str(e))
    out = r.stdout
    issues = [ln[2:] for ln in out.splitlines() if ln.startswith("! ")]
    ok = r.returncode == 0 and "as locked" in out and not issues and "no project" not in out
    if not name_ok:
        fix = f"fix check 2 first (project.json name), then `{fix_cmd('pkg', 'sync', d.name)}`"
    else:
        fix = f"`{fix_cmd('pkg', 'sync', d.name)}`" + (" (then " + "; ".join(issues[:3]) + ")" if issues else "")
    detail = "as locked" if ok else ("; ".join(i.split(": run")[0] for i in issues[:3]) if issues else
                                     (out.strip().splitlines() or ["no output"])[-1][:300])
    return Check(name, ok, fix, detail)


def check_tapeout_deps(deps: Path | None = None, caravel: bool = True) -> Check:
    """(5) TAPEOUT_DEPS holds the TT template, tt-support-tools and TT's sky130A (and, with caravel, the Caravel
    template and mgmt_core_wrapper) at their pinned commits."""
    deps = Path(deps or TAPEOUT_DEPS)
    name = f"TAPEOUT_DEPS present ({deps})"
    bad = []
    for rel, pin, what, cv in TAPEOUT_DEPS_PINS:
        if cv and not caravel:
            continue
        p = deps / rel
        if not p.exists():
            bad.append(f"{rel} missing ({what})")
            continue
        if (p / "SOURCES").is_file():                           # a PDK tree: open_pdks commit in SOURCES
            if pin not in (p / "SOURCES").read_text(errors="replace"):
                bad.append(f"{rel} is not open_pdks {pin[:8]}")
            continue
        head = _git(p, "rev-parse", "HEAD")
        if head != pin:
            bad.append(f"{rel} at {(head or 'no commit')[:9]}, pinned {pin[:9]}")
    return Check(name, not bad, f"run kit/tools/setup_tapeout_deps.sh (TAPEOUT_DEPS={deps}): " + "; ".join(bad),
                 "all pinned dependencies present" if not bad else "; ".join(bad))


def container_runtime() -> str | None:
    for rt in ("podman", "docker"):
        if shutil.which(rt):
            return rt
    return None


def image_present(ref: str, runtime: str | None = None) -> bool:
    rt = runtime or container_runtime()
    if not rt:
        return False
    try:
        return subprocess.run([rt, "image", "inspect", ref], capture_output=True, timeout=60).returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        return False


def check_tools(url: str | None = None) -> Check:
    """(6) The EDA tools the server runs (ngspice, KLayout, Xschem, Netgen, Magic), LibreLane, a container runtime and
    the pinned images."""
    name = "tools and images available"
    bad, fixes, unknown = [], [], []
    have = None
    try:
        have = http("GET", "/api/tools", url=url, timeout=30)
    except KitError:
        pass
    if have is None and not undine_importable():
        unknown.append(f"{', '.join(EDA_TOOLS)} (no server answer, and the undine package that locates them is not "
                       "importable here)")
    for t in EDA_TOOLS if have is not None or undine_importable() else ():
        if have and t in have:
            ok = bool(have.get(t))
        elif undine_importable():                  # the server does not list it: where Undine would find it here
            ok = shutil.which(t) is not None or _undine_locates(t)
        else:
            unknown.append(f"{t} (the server does not list it and the undine package is not importable here)")
            continue
        if not ok:
            bad.append(t)
    if bad:
        fixes.append(f"install {', '.join(bad)} (`pixi install` in Undine's checkout; `python -m undine doctor` "
                     "says how)")
    ll = _server_librelane(url) if have is not None else None        # the server runs LibreLane: ask it
    if ll is None:
        # The server is the one that runs LibreLane; when it cannot be asked (not reachable, another root, this
        # project not served there, no undine package here) the local environment says nothing about it.
        unknown.append(f"librelane (the server at {url or UNDINE_URL} cannot be asked for this project; see check 1"
                       + ("" if undine_importable() else "; and the undine package is not importable here") + ")")
    elif not ll.get("available"):
        bad.append("librelane")
        fixes.append(f"LibreLane: {ll.get('reason')}; start the server with UNDINE_LIBRELANE set to a launcher (e.g. a "
                     "podman wrapper of LIBRELANE_IMAGE)")
    rt = container_runtime()
    if rt is None:
        bad.append("podman/docker")
        fixes.append("install podman (the precheck images run in it)")
    else:
        for what, ref in CONTAINERS.items():
            if not image_present(ref, rt):
                bad.append(f"image {what}")
                fixes.append(f"`{rt} pull {ref}`" if not ref.startswith("localhost/") else
                             f"build or load the Undine image ({ref}; or set UNDINE_IMAGE)")
    detail = ("all present" if not unknown else "nothing missing") if not bad else "missing: " + ", ".join(bad)
    if unknown:
        detail += "; unknown: " + ", ".join(unknown)
    return Check(name, not bad, "; ".join(fixes), detail)


def _server_librelane(url: str | None) -> dict | None:
    """The server's own answer (list_flows: librelane {available, command | reason}), None when it cannot be asked
    (another server than UNDINE_URL, PROJECT not served there, no MCP)."""
    if url not in (None, UNDINE_URL):
        return None
    try:
        out = call("list_flows")
    except KitError:
        return None
    ll = out.get("librelane")
    return ll if isinstance(ll, dict) else None


def _undine_locates(tool: str) -> bool:
    try:
        from undine import tools
        return bool(tools.locate(tool))
    except Exception:
        return False


def doctor_checks(project_dir: Path | None = None, url: str | None = None, root: Path | None = None,
                  deps: Path | None = None) -> list[Check]:
    """The six checks of `python -m kit.derive doctor`, in order, each (name, ok, fix_text) with .detail."""
    name = check_name(project_dir)
    return [check_server(url, root, project_dir), name, check_git_setup(project_dir),
            check_deps(project_dir, name_ok=name.ok), check_tapeout_deps(deps), check_tools(url)]


def _main(argv: list[str]) -> int:
    if argv[:1] == ["pins"]:                       # shell assignments for scripts: eval "$(python -m kit.env pins)"
        for k in ("UNDINE_IMAGE", "MPW_PRECHECK_IMAGE", "LIBRELANE_IMAGE", "TT_TEMPLATE_COMMIT", "TT_TOOLS_COMMIT",
                  "TT_PDK_COMMIT", "CARAVEL_TEMPLATE_COMMIT", "MGMT_CORE_COMMIT", "MIN_UNDINE"):
            print(f"{k}={shlex.quote(str(globals()[k]))}")
        for k in ("UNDINE_URL", "UNDINE_ROOT", "PROJECT", "PROJECT_DIR", "TAPEOUT_DEPS"):
            print(f"{k}={shlex.quote(str(globals()[k]))}")
        return 0
    print("usage: python -m kit.env pins", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(_main(sys.argv[1:]))
