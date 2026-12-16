"""kit.env: constants, pins, the CLI wrapper and the doctor checks that need no server."""
from __future__ import annotations

import re
import subprocess
import sys

import pytest

from kit import env
from kit.env import KitError

DIGEST = re.compile(r"@sha256:[0-9a-f]{64}$")
COMMIT = re.compile(r"^[0-9a-f]{40}$")


def test_constants():
    assert env.PROJECT_DIR == env.KIT_DIR.parent
    assert env.UNDINE_URL.startswith("http")
    assert env.MIN_UNDINE == "ae4d681"
    assert isinstance(env.TAPEOUT_DEPS, type(env.PROJECT_DIR))
    assert issubclass(env.KitError, Exception)


def test_images_are_pinned_by_digest_and_deps_by_commit():
    for what, ref in env.CONTAINERS.items():
        assert DIGEST.search(ref), (what, ref)
    for rel, pin, _, _ in env.TAPEOUT_DEPS_PINS:
        assert COMMIT.match(pin), rel


def test_pins_print_as_shell_assignments():
    r = subprocess.run([sys.executable, "-m", "kit.env", "pins"], cwd=env.PROJECT_DIR, capture_output=True, text=True)
    assert r.returncode == 0
    got = dict(line.split("=", 1) for line in r.stdout.splitlines())
    assert got["TT_PDK_COMMIT"] == env.TT_PDK_COMMIT and got["MIN_UNDINE"] == env.MIN_UNDINE


def test_check_is_a_three_tuple_with_detail():
    c = env.Check("x", False, "do this", "found that")
    name, ok, fix = c
    assert (name, ok, fix) == ("x", False, "do this") and c.detail == "found that"
    assert env.Check("y", True, "ignored").fix == ""


def test_http_to_nothing_is_a_kit_error():
    with pytest.raises(KitError, match="cannot be reached"):
        env.http("GET", "/api/health", url="http://127.0.0.1:9", timeout=2)


def test_check_server_reports_an_unreachable_server_with_a_fix(project):
    c = env.check_server(url="http://127.0.0.1:9", root=project.parent, project_dir=project)
    assert not c.ok and "serve" in c.fix


def test_check_name(project):
    assert env.check_name(project).ok
    (project / "project.json").write_text('{"name": "sky130_soc"}\n')
    c = env.check_name(project)
    assert not c.ok and "--project demo" in c.fix and "sky130_soc" in c.detail


def test_check_git_setup(project, git_project):
    c = env.check_git_setup(git_project)
    assert not c.ok and "git-setup demo" in c.fix
    subprocess.run(["git", "-C", str(git_project), "config", "merge.undine.driver", "true %O %A %B %P"], check=True)
    assert env.check_git_setup(git_project).ok


def test_check_git_setup_outside_git(tmp_path):
    d = tmp_path / "loose"
    d.mkdir()
    c = env.check_git_setup(d)
    assert not c.ok and "git init" in c.fix


def test_undine_cmd_honours_undine_cli(monkeypatch):
    monkeypatch.setenv("UNDINE_CLI", "umain --x")
    assert env.undine_cmd()[:2] == ["umain", "--x"] and env.undine_cmd()[2] == "--root"
    monkeypatch.delenv("UNDINE_CLI")
    assert env.undine_cmd()[:3] == [sys.executable, "-m", "undine"]


def test_check_deps_clean_and_not(project, fake_cli, monkeypatch):
    assert env.check_deps(project).ok
    assert "lib status demo" in fake_cli.read_text()
    monkeypatch.setenv("FAKE_STATUS", "  sky130_ana_ip dependency missing\\n! library sky130_ana_ip: missing: run x")
    monkeypatch.setenv("FAKE_RC", "1")
    c = env.check_deps(project)
    assert not c.ok and "pkg sync demo" in c.fix and "library sky130_ana_ip: missing" in c.fix


def test_check_tapeout_deps_names_what_is_missing(tmp_path):
    c = env.check_tapeout_deps(tmp_path / "nodeps")
    assert not c.ok and "setup_tapeout_deps.sh" in c.fix and "ttsky-analog-template missing" in c.fix
    d = tmp_path / "deps"
    (d / "pdks-tt" / "sky130A").mkdir(parents=True)
    (d / "pdks-tt" / "sky130A" / "SOURCES").write_text(f"open_pdks {env.TT_PDK_COMMIT}\n")
    c = env.check_tapeout_deps(d, caravel=False)
    assert "pdks-tt" not in c.fix and "tt-support-tools missing" in c.fix


def test_doctor_checks_are_six_in_order(project, fake_cli, monkeypatch, tmp_path):
    monkeypatch.setattr(env, "UNDINE_URL", "http://127.0.0.1:9")
    checks = env.doctor_checks(project_dir=project, url="http://127.0.0.1:9", root=project.parent,
                               deps=tmp_path / "nodeps")
    assert [c.name.split()[0] for c in checks] == ["server", "project", "git-setup", "deps", "TAPEOUT_DEPS", "tools"]
    for c in checks:
        assert c.ok or c.fix, c


def test_source_has_reads_undine_without_importing():
    from conftest import has_undine
    if not has_undine():
        pytest.skip("no undine package here")
    assert env._source_has("undine.checks.tapeout", "TT_PIN_GROUPS")
    assert not env._source_has("undine.checks.tapeout", "NO_SUCH_NAME_IN_UNDINE")


@pytest.mark.server
def test_doctor_against_the_server_reports_the_server_check():
    c = env.check_server()
    assert c.ok or c.fix, c


def _undine_git() -> "Path | None":
    """A git checkout of Undine main: the kit's own package when it is one, else $KIT_UNDINE_GIT."""
    import os
    from pathlib import Path
    for d in (env.undine_checkout(), os.environ.get("KIT_UNDINE_GIT")):
        if d and env._git(Path(d), "cat-file", "-e", f"{env.MIN_UNDINE}^{{commit}}") is not None:
            return Path(d)
    return None


def test_each_feature_proxy_is_new_in_its_pr():
    """Each UNDINE_FEATURES name is absent at its PR's merge's first parent and present at the merge (review M3)."""
    co = _undine_git()
    if co is None:
        pytest.skip("no git checkout of Undine with MIN_UNDINE (set KIT_UNDINE_GIT)")
    pat = lambda n: re.compile(rf"^(?:def|class)\s+{re.escape(n)}\b|^{re.escape(n)}\s*[:=]", re.M)  # noqa: E731
    for mod, name, pr, merge in env.UNDINE_FEATURES:
        f = "server/" + mod.replace(".", "/") + ".py"
        after = env._git(co, "show", f"{merge}:{f}") or ""
        before = env._git(co, "show", f"{merge}^1:{f}") or ""
        assert pat(name).search(after), (mod, name, pr)
        assert not pat(name).search(before), f"{mod}.{name} exists before {pr}: it cannot stand for it"
        assert env._git(co, "merge-base", "--is-ancestor", merge, env.MIN_UNDINE) is not None


def _health(monkeypatch, root, mcp=True):
    monkeypatch.setattr(env, "http", lambda method, path, *a, **k: {"root": str(root), "mcp": mcp})
    monkeypatch.setattr(env, "_TARGET_OK", False)


def test_check_target_refuses_a_server_of_another_checkout(project, monkeypatch, tmp_path):
    monkeypatch.setattr(env, "PROJECT_DIR", project)
    monkeypatch.setattr(env, "PROJECT", "demo")
    _health(monkeypatch, tmp_path / "elsewhere")
    with pytest.raises(KitError, match="not this checkout"):
        env.check_target()
    _health(monkeypatch, project.parent, mcp=False)
    with pytest.raises(KitError, match="MCP off"):
        env.check_target()
    # a copy named after the real project: UNDINE_PROJECT=sky130_soc would reach another folder
    real = project.parent / "sky130_soc"
    real.mkdir()
    monkeypatch.setattr(env, "PROJECT", "sky130_soc")
    _health(monkeypatch, project.parent)
    with pytest.raises(KitError, match="not this checkout"):
        env.check_target()
    monkeypatch.setattr(env, "PROJECT", "demo")
    (project / "project.json").write_text('{"name": "sky130_soc", "libraries": {}}')
    _health(monkeypatch, project.parent)
    with pytest.raises(KitError, match="kit.derive --project demo"):
        env.check_target()
    (project / "project.json").write_text('{"name": "demo", "libraries": {}}')
    _health(monkeypatch, project.parent)
    env.check_target()
    assert env._TARGET_OK


def test_changeset_open_checks_the_target_first(monkeypatch):
    def refuse():
        raise KitError("wrong server")
    called = []
    monkeypatch.setattr(env, "check_target", refuse)
    monkeypatch.setattr(env, "call", lambda tool, **a: called.append(tool) or {"id": "cs1"})
    with pytest.raises(KitError, match="wrong server"):
        env.changeset_open("x")
    assert called == []


def test_wait_job_ends_on_any_state_but_queued_or_running(monkeypatch):
    states = iter(["queued", "running", "error"])
    monkeypatch.setattr(env, "http", lambda *a, **k: {"state": next(states)})
    monkeypatch.setattr(env.time, "sleep", lambda s: None)
    assert env.wait_job("j1", poll_s=0)["state"] == "error"


def test_check_deps_drops_undines_lines_when_the_name_is_wrong(project, fake_cli, monkeypatch):
    monkeypatch.setenv("FAKE_STATUS", "! library sky130_ana_ip: missing: run `python -m undine lib sync sky130_soc`")
    monkeypatch.setenv("FAKE_RC", "1")
    c = env.check_deps(project, name_ok=False)
    assert not c.ok and "fix check 2 first" in c.fix and "sky130_soc" not in c.fix


def test_check_deps_without_undine_says_where_to_run(project, monkeypatch):
    monkeypatch.delenv("UNDINE_CLI", raising=False)
    monkeypatch.setattr(env, "undine_importable", lambda: False)
    c = env.check_deps(project)
    assert not c.ok and "Undine's Python environment" in c.fix


def test_check_tools_does_not_fail_librelane_it_cannot_ask_about(monkeypatch):
    monkeypatch.setattr(env, "http", lambda *a, **k: {t: True for t in env.EDA_TOOLS})
    monkeypatch.setattr(env, "_server_librelane", lambda url: None)
    monkeypatch.setattr(env, "container_runtime", lambda: "podman")
    monkeypatch.setattr(env, "image_present", lambda ref, rt=None: True)
    c = env.check_tools()
    assert c.ok and "unknown: librelane" in c.detail
    monkeypatch.setattr(env, "_server_librelane", lambda url: {"available": False, "reason": "not set"})
    c = env.check_tools()
    assert not c.ok and "librelane" in c.detail and "UNDINE_LIBRELANE" in c.fix


def test_check_tools_without_undine_reports_unknown_not_missing(monkeypatch):
    """review L3: outside Undine's environment a tool the server does not list is unknown, not missing."""
    monkeypatch.setattr(env, "http", lambda *a, **k: {t: True for t in env.EDA_TOOLS if t != "magic"})
    monkeypatch.setattr(env, "undine_importable", lambda: False)
    monkeypatch.setattr(env, "_server_librelane", lambda url: None)
    monkeypatch.setattr(env, "container_runtime", lambda: "podman")
    monkeypatch.setattr(env, "image_present", lambda ref, rt=None: True)
    c = env.check_tools()
    assert c.ok and "magic" in c.detail and "unknown" in c.detail and "missing:" not in c.detail
