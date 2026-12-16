"""Shared fixtures of the kit tests. Fast (seconds), no Undine server unless a test is marked @pytest.mark.server
(run them with `pytest -m server kit/tests`; they are skipped when no server answers at UNDINE_URL)."""
from __future__ import annotations

import json
import subprocess
import sys
import textwrap
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]          # the project checkout holding kit/
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def pytest_configure(config):
    config.addinivalue_line("markers", "server: needs a running Undine server at UNDINE_URL")


def pytest_collection_modifyitems(config, items):
    if any(it.get_closest_marker("server") for it in items):
        from kit import env
        try:
            env.http("GET", "/api/health", timeout=3)
            up = True
        except Exception:                            # noqa: BLE001
            up = False
        if not up:
            skip = pytest.mark.skip(reason=f"no Undine server at {env.UNDINE_URL}")
            for it in items:
                if it.get_closest_marker("server"):
                    it.add_marker(skip)


def has_undine() -> bool:
    import importlib.util
    return importlib.util.find_spec("undine") is not None


@pytest.fixture
def project(tmp_path) -> Path:
    """A minimal project folder `demo` (project.json, libs/, flows/) under a scratch root."""
    d = tmp_path / "root" / "demo"
    (d / "libs").mkdir(parents=True)
    (d / "flows").mkdir()
    (d / "project.json").write_text(json.dumps({"name": "demo", "format": 4, "pdk": "sky130A@8afc8346a57f",
                                                "libraries": {}}, indent=2) + "\n")
    return d


@pytest.fixture
def git_project(project) -> Path:
    """`project` as a git repository with one commit."""
    run = lambda *a: subprocess.run(["git", "-C", str(project), *a], check=True, capture_output=True)  # noqa: E731
    run("init", "-q")
    run("config", "user.email", "kit-test@example.com")
    run("config", "user.name", "kit test")
    run("add", "-A")
    run("commit", "-q", "-m", "init")
    return project


@pytest.fixture
def fake_cli(tmp_path, monkeypatch):
    """UNDINE_CLI pointing at a script that logs its arguments and answers `lib status` with $FAKE_STATUS."""
    log = tmp_path / "cli.log"
    script = tmp_path / "fake_undine"
    script.write_text(textwrap.dedent(f"""\
        #!/bin/sh
        echo "$@" >> {log}
        case "$*" in
          *"lib status"*) printf '%b\\n' "${{FAKE_STATUS:-as locked}}"; exit ${{FAKE_RC:-0}};;
        esac
        echo ok
        """))
    script.chmod(0o755)
    monkeypatch.setenv("UNDINE_CLI", str(script))
    return log


def missing_package_cells(tile_yaml: Path) -> list[str]:
    """The blocks of an example tile.yaml (lib/cell) that are neither in the project nor in its synced packages
    (.undine/deps): a checkout without `undine pkg sync` lacks the package cells (K-11)."""
    import yaml
    raw = yaml.safe_load(Path(tile_yaml).read_text()) or {}
    prj = Path(tile_yaml).resolve().parents[2]
    out = []
    blocks = raw.get("blocks") or []
    if isinstance(blocks, dict):                             # params._blocks also takes {inst: lib/cell}
        blocks = [{k: v} for k, v in blocks.items()]
    for b in blocks:
        for libcell in (b.values() if isinstance(b, dict) else [b]):
            lib, _, cell = str(libcell).partition("/")
            if not any((d / lib / cell).is_dir() for d in (prj / "libs", prj / ".undine" / "deps")):
                out.append(str(libcell))
    return out


def skip_without_packages(tile_yaml: Path) -> None:
    """Skips the calling test when an example's package cells are missing (not synced)."""
    if not Path(tile_yaml).is_file():
        pytest.skip(f"no {tile_yaml}")
    miss = missing_package_cells(tile_yaml)
    if miss:
        pytest.skip(f"package cells missing ({', '.join(miss[:3])}): run `undine pkg sync` in the project")
