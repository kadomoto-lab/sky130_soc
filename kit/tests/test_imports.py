"""The kit imports nothing from libs/ (plan section 8 rules, maintainer M6): a fork that drops the examples still
runs it. And the kit core imports without the undine package (Undine is imported where it is needed)."""
from __future__ import annotations

import ast
import importlib
import subprocess
import sys
from pathlib import Path

import pytest

KIT = Path(__file__).resolve().parents[1]
CORE = ["kit", "kit.env", "kit.owners", "kit.intentlib", "kit.schgen", "kit.gatesch", "kit.derive"]


def _imports(tree: ast.AST):
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for a in node.names:
                yield node.lineno, a.name
        elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
            yield node.lineno, node.module
        elif isinstance(node, ast.Call) and getattr(node.func, "attr", getattr(node.func, "id", "")) in (
                "import_module", "__import__") and node.args and isinstance(node.args[0], ast.Constant):
            yield node.lineno, str(node.args[0].value)


def test_no_module_under_kit_imports_from_libs():
    bad = []
    for p in sorted(KIT.rglob("*.py")):
        if "__pycache__" in p.parts:
            continue
        try:
            tree = ast.parse(p.read_text(), str(p))
        except SyntaxError as e:
            bad.append(f"{p.relative_to(KIT.parent)}: cannot parse ({e})")
            continue
        for ln, mod in _imports(tree):
            if mod == "libs" or mod.startswith("libs.") or mod.startswith("soc_"):
                bad.append(f"{p.relative_to(KIT.parent)}:{ln}: imports {mod}")
        # a sys.path entry into libs/ is an import from libs/ too
        for node in ast.walk(tree):
            f = getattr(node, "func", None)
            if (isinstance(node, ast.Call) and isinstance(f, ast.Attribute) and f.attr in ("insert", "append")
                    and isinstance(f.value, ast.Attribute) and f.value.attr == "path"
                    and getattr(f.value.value, "id", "") == "sys"):
                args = "".join(ast.get_source_segment(p.read_text(), a) or "" for a in node.args)
                if "libs" in args:
                    bad.append(f"{p.relative_to(KIT.parent)}:{node.lineno}: puts libs/ on sys.path")
    assert not bad, "\n".join(bad)


@pytest.mark.parametrize("mod", CORE)
def test_core_modules_import(mod):
    importlib.import_module(mod)


def test_core_imports_without_undine(tmp_path):
    """In a Python where `undine` cannot be imported, the core modules still import."""
    blocker = tmp_path / "undine"
    blocker.mkdir()
    (blocker / "__init__.py").write_text("raise ImportError('blocked by the test')\n")
    code = ";".join(f"import {m}" for m in CORE) + ";print('ok')"
    r = subprocess.run([sys.executable, "-c", code], cwd=KIT.parent, capture_output=True, text=True,
                       env={"PYTHONPATH": f"{tmp_path}:{KIT.parent}", "PATH": "/usr/bin:/bin", "HOME": str(tmp_path)})
    assert r.returncode == 0 and "ok" in r.stdout, r.stderr
