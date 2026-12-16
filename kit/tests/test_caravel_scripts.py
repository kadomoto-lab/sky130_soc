"""kit/caravel and kit/fw: shell syntax, no absolute /home paths, no library imports, cf.env loading."""
import re
import subprocess
from pathlib import Path

import pytest

from kit.caravel import cfenv

KIT = Path(__file__).resolve().parent.parent
FILES = [p for d in ("caravel", "fw") for p in (KIT / d).rglob("*") if p.is_file() and "__pycache__" not in p.parts]


@pytest.mark.parametrize("sh", sorted(p.name for p in (KIT / "caravel").glob("*.sh")))
def test_bash_syntax(sh):
    r = subprocess.run(["bash", "-n", str(KIT / "caravel" / sh)], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr


def test_no_absolute_home_paths():
    bad = [f"{p.relative_to(KIT)}:{i + 1}" for p in FILES for i, l in enumerate(p.read_text(errors="replace").split("\n"))
           if re.search(r"/home/\w", l)]
    assert not bad, bad


def test_no_library_imports():
    bad = [str(p.relative_to(KIT)) for p in FILES if p.suffix == ".py"
           and re.search(r"^\s*(from|import)\s+libs\b", p.read_text(), re.M)]
    assert not bad


def test_cfenv_load(tmp_path, monkeypatch):
    (tmp_path / "libs" / "x").mkdir(parents=True)
    (tmp_path / "libs" / "x" / "cf.env").write_text(
        'CF_PREFIX=xx   # comment\nCF_TEMPLATE=$TAPEOUT_DEPS/cup\nCF_PADS=libs/$LIB/pads.yaml\nOTHER=1\n')
    monkeypatch.setenv("TAPEOUT_DEPS", str(tmp_path / "deps"))
    monkeypatch.delenv("CF_LIB", raising=False)
    assert cfenv.find_lib(None, tmp_path) == "x"
    cfg = cfenv.load(None, tmp_path)
    assert cfg["CF_PREFIX"] == "xx" and cfg["CF_TEMPLATE"] == str(tmp_path / "deps" / "cup")
    assert cfg["CF_PADS"] == "libs/x/pads.yaml" and "OTHER" not in cfg
    assert cfenv.path(cfg, "CF_PADS", prj=tmp_path) == tmp_path / "libs" / "x" / "pads.yaml"
    with pytest.raises(cfenv.CfEnvError):
        cfenv.find_lib("nope", tmp_path)


def test_tapeout_deps_matches_kit_env(monkeypatch):
    env = pytest.importorskip("kit.env")
    assert Path(env.TAPEOUT_DEPS).expanduser() == cfenv.tapeout_deps()


def test_example_keys_documented():
    """Every CF_* key a script reads is in cf.env.example."""
    ex = (KIT / "caravel" / "cf.env.example").read_text()
    used = set()
    for p in FILES:
        if p.suffix in (".py", ".sh"):
            used |= set(re.findall(r"\bCF_[A-Z][A-Z0-9_]*[A-Z0-9]\b", p.read_text()))
    internal = {"CF_ARGS", "CF_MACRO_RUN", "CF_PINS", "CF_PINS_OUT",
                "CF_GL_EXTRA", "CF_LIB", "CF_MCU"}
    missing = sorted(k for k in used - internal if k not in ex)
    assert not missing, missing
