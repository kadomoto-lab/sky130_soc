"""kit/tt/precheck.sh: one precheck at a time per TAPEOUT_DEPS (a flock on precheck-ws/.lock), each with its own
workspace (integrate T4 L4: two runs shared precheck-ws/<top> and tt-support-tools' reports folder)."""
from __future__ import annotations

import fcntl
import os
import shutil
import subprocess
import time
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "tt" / "precheck.sh"
pytestmark = pytest.mark.skipif(shutil.which("flock") is None, reason="no flock(1)")


@pytest.fixture
def repo(tmp_path):
    r = tmp_path / "tt_um_x"
    r.mkdir()
    (r / "info.yaml").write_text('project:\n  top_module: "tt_um_x"\n')
    return r


def _run(repo, deps, **env):
    e = {**os.environ, "TAPEOUT_DEPS": str(deps), **env}
    return subprocess.run(["bash", str(SCRIPT), str(repo)], capture_output=True, text=True, env=e, timeout=60)


def test_a_held_lock_makes_a_second_run_wait_then_give_up(repo, tmp_path):
    deps = tmp_path / "deps"
    (deps / "precheck-ws").mkdir(parents=True)
    with open(deps / "precheck-ws" / ".lock", "a") as f:
        fcntl.flock(f, fcntl.LOCK_EX)                        # another precheck runs
        t0 = time.time()
        r = _run(repo, deps, PRECHECK_LOCK_WAIT="2")
        assert r.returncode == 4, r.stdout + r.stderr
        assert "another precheck holds" in r.stdout and "still held" in r.stdout
        assert time.time() - t0 >= 1.5
    r = _run(repo, deps)                                   # free: it goes on to the dependency checks
    assert r.returncode == 2 and "missing in" in r.stdout and "another precheck" not in r.stdout
    assert not any(p.name.startswith("tt_um_x") for p in (deps / "precheck-ws").iterdir())   # no workspace left


STUB = """#!/bin/bash
# a stand-in podman: `image exists` yes; `run` records the workspaces it sees and when, writes a report, sleeps
[ "$1" = image ] && exit 0
echo "start $(date +%s.%N) $(ls "$STUB_DEPS/precheck-ws" | tr '\\n' ' ')" >> "$STUB_DEPS/seen.txt"
echo "| check | pass |" > "$STUB_DEPS/tt-support-tools/precheck/reports/results.md"
sleep "${STUB_SLEEP:-0}"
echo "end $(date +%s.%N)" >> "$STUB_DEPS/seen.txt"
exit "${STUB_RC:-0}"
"""


@pytest.fixture
def stub(repo, tmp_path):
    """Fake dependencies (PDK folder, a tt-support-tools git repository), a fake podman on PATH, a repo's files."""
    deps = tmp_path / "deps"
    (deps / "pdks-tt" / "ciel" / "sky130" / "versions" / "pdk1").mkdir(parents=True)
    tools = deps / "tt-support-tools"
    (tools / "precheck" / "reports").mkdir(parents=True)
    g = lambda *a: subprocess.run(["git", "-C", str(tools), *a], check=True, capture_output=True, text=True)  # noqa: E731
    g("init", "-q")
    g("-c", "user.email=k@example.com", "-c", "user.name=k", "commit", "-q", "--allow-empty", "-m", "x")
    head = g("rev-parse", "HEAD").stdout.strip()
    bin_ = tmp_path / "bin"
    bin_.mkdir()
    (bin_ / "podman").write_text(STUB)
    (bin_ / "podman").chmod(0o755)
    for d, f in (("gds", "tt_um_x.gds"), ("lef", "tt_um_x.lef"), ("src", "project.v"), ("docs", "info.md")):
        (repo / d).mkdir(exist_ok=True)
        (repo / d / f).write_text("x")
    env = {"TT_PDK": "pdk1", "TT_TOOLS": head, "PATH": f"{bin_}:{os.environ['PATH']}", "STUB_DEPS": str(deps)}
    return deps, env


def _left(deps):
    return sorted(p.name for p in (deps / "precheck-ws").iterdir() if p.name.startswith("tt_um_x"))


def test_a_run_has_its_own_workspace_and_removes_it(repo, stub):
    deps, env = stub
    r = _run(repo, deps, **env)
    assert r.returncode == 0, r.stdout + r.stderr
    seen = (deps / "seen.txt").read_text()
    assert "tt_um_x." in seen and seen.split()[2].startswith("tt_um_x.")       # precheck-ws/<top>.<pid> during it
    assert _left(deps) == [] and (repo / "precheck" / "results.md").is_file()
    r = _run(repo, deps, **env, PRECHECK_KEEP="1")
    assert r.returncode == 0 and len(_left(deps)) == 1                             # kept on request


def test_a_failing_run_still_removes_its_workspace(repo, stub):
    deps, env = stub
    r = _run(repo, deps, **env, STUB_RC="1")
    assert r.returncode == 1 and "precheck exit 1" in r.stdout
    assert _left(deps) == []


def test_two_runs_at_once_take_turns(repo, stub, tmp_path):
    deps, env = stub
    repo2 = tmp_path / "copy" / "tt_um_x"                  # the same top from another checkout
    shutil.copytree(repo, repo2)
    e = {**os.environ, "TAPEOUT_DEPS": str(deps), **env, "STUB_SLEEP": "2"}
    a = subprocess.Popen(["bash", str(SCRIPT), str(repo)], stdout=subprocess.PIPE, text=True, env=e)
    time.sleep(0.7)
    b = subprocess.Popen(["bash", str(SCRIPT), str(repo2)], stdout=subprocess.PIPE, text=True, env=e)
    oa, ob = a.communicate(timeout=60)[0], b.communicate(timeout=60)[0]
    assert a.returncode == 0 and b.returncode == 0, oa + ob
    assert "another precheck holds" in ob
    ev = [ln.split() for ln in (deps / "seen.txt").read_text().splitlines()]
    assert [x[0] for x in ev] == ["start", "end", "start", "end"]                 # not overlapping
    assert float(ev[1][1]) <= float(ev[2][1])
    assert len(ev[2]) == 3                                                         # the 2nd saw only its own workspace
    assert _left(deps) == []


def test_the_workspace_is_per_run():
    text = SCRIPT.read_text()
    assert 'WS=$DEPS/precheck-ws/$TOP.$$' in text and "flock" in text
    assert text.index("flock -n 9") < text.index('rm -rf "$WS"; mkdir')     # locked before the workspace is made
