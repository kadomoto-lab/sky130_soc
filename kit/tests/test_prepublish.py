"""kit/tools/prepublish.py and check_licenses.py on small planted fixtures (fast, no server, no network)."""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

import pytest

from kit.tools import check_licenses as CL
from kit.tools import prepublish as P

APACHE = "                                 Apache License\n                           Version 2.0, January 2004\n"
DIGEST = "@sha256:" + "a" * 64
# spelled in pieces, like prepublish.py, so that prepublish run on this repository does not flag this file
HOME = "/" + "home"
IP_A, IP_B = "10.1." + "2.3", "192.168." + "4.7"
AT = "@"
TILDE, DHOME, JOB = "~", "$" + "HOME", "20261205-" + "154503-006d"


@pytest.fixture(autouse=True)
def _no_local_names(monkeypatch):
    monkeypatch.setattr(P.socket, "gethostname", lambda: "testhost-nowhere")
    monkeypatch.delenv("PREPUBLISH_HOSTS", raising=False)
    monkeypatch.delenv("PREPUBLISH_NAMES", raising=False)


def make_repo(tmp: Path, files: dict[str, str]) -> Path:
    root = tmp / "repo"
    root.mkdir()
    subprocess.run(["git", "init", "-q", str(root)], check=True)
    base = {"LICENSE": APACHE, "NOTICE": "sky130_soc\n"}
    for rel, text in {**base, **files}.items():
        p = root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text)
    return root


def run(root: Path, check: str, accepted: str | None = None) -> P.Report:
    acc = None
    if accepted is not None:
        acc = root / "kit/tools/prepublish-accepted.tsv"
        acc.parent.mkdir(parents=True, exist_ok=True)
        acc.write_text(accepted)
    rep = P.Report(P.Accepts(acc))
    {"history": lambda: P.check_history(root, rep, 6), "secrets": lambda: P.check_files(root, rep, "secrets"),
     "paths": lambda: P.check_files(root, rep, "paths"), "pins": lambda: P.check_pins(root, rep),
     "readme": lambda: P.check_readme(root, rep)}[check]()
    return rep


def kinds(rep: P.Report, level: str) -> list[str]:
    return sorted(r["kind"] for r in rep.rows if r["level"] == level)


def jl(*recs) -> str:
    return "".join(json.dumps(r) + "\n" for r in recs)


# --- history and secrets: gated findings block unless accepted ---------------------------------------------------
def test_history_personal_data_blocks_until_accepted(tmp_path):
    log = jl({"seq": 1, "op": "import_cell", "args": {"path": HOME + "/carol/x.sch"}},
             {"seq": 2, "op": "note", "reason": "mail carol" + AT + "lab-example.ac.jp"})
    root = make_repo(tmp_path, {"history/a.jsonl": log})
    rep = run(root, "history")
    assert kinds(rep, "error") == ["abs-home-path", "email"]
    rep = run(root, "history", f"history\thistory/*.jsonl\t{HOME}/carol\tlead: build-machine path, kept (3a)\n")
    assert kinds(rep, "error") == ["email"] and kinds(rep, "accepted") == ["abs-home-path"]


def test_accept_row_needs_a_reason_and_stale_rows_are_reported(tmp_path, capsys):
    root = make_repo(tmp_path, {"history/a.jsonl": jl({"seq": 1, "op": "x", "t": IP_A})})
    acc = root / "kit/tools/prepublish-accepted.tsv"
    acc.parent.mkdir(parents=True)
    acc.write_text(f"history\thistory/*\t{IP_A}\t\nsecrets\t*\tnothing-matches\twhy not\n")
    code = P.main(["--root", str(root), "--only", "history"])
    out = capsys.readouterr().out
    assert code == 1 and "accept-row" in out and "accept-stale" not in out    # secrets did not run
    code = P.main(["--root", str(root), "--only", "history,secrets"])
    assert "accept-stale" in capsys.readouterr().out


def test_secret_is_an_error_even_when_listed(tmp_path):
    key = "api_key = " + "Zx9" * 6
    root = make_repo(tmp_path, {"tool.py": key + "\n", "notes.txt": f"ssh {IP_B} then mail a.b{AT}uni-x.jp\n"})
    rep = run(root, "secrets", "secrets\t*\t" + P.mask("credential-assignment", key[10:]) + "\tno\n")
    assert "credential-assignment" in kinds(rep, "error")
    assert {"private-ip", "email"} <= set(kinds(rep, "error"))


def test_accept_file_rows_do_not_flag_their_own_match(tmp_path):
    root = make_repo(tmp_path, {"log.txt": f"by a.b{AT}uni-x.jp in {HOME}/bob\n"})
    rows = (f"secrets\tlog.txt\ta.b{AT}uni-x.jp\tok\n"
            f"history\thistory/x.jsonl\t{HOME}/bob\tok, says c.d{AT}uni-x.jp\n")
    rep = run(root, "secrets", rows)
    assert kinds(rep, "accepted") == ["email"]
    assert [(r["kind"], r["path"], r["match"]) for r in rep.rows if r["level"] == "error"] == \
        [("email", "kit/tools/prepublish-accepted.tsv", f"c.d{AT}uni-x.jp")]      # only outside the match column
    rep = run(root, "paths", rows)
    errs = sorted((r["path"], r["line"]) for r in rep.rows if r["level"] == "error")
    assert errs == [("log.txt", 1)]                                  # the row's {HOME}/bob is its match column


# --- paths -------------------------------------------------------------------------------------------------------
def test_paths_absolute_error_home_relative_and_job_ids_review(tmp_path):
    root = make_repo(tmp_path, {
        "a.py": f"X = '{HOME}/bob/pdk'\n",
        "run.sh": f"cd {TILDE}/sar3\ncp {DHOME}/x .\nls {TILDE}/tapeout-deps\npodman run -v {DHOME}:{DHOME} i{DIGEST}\n",
        "libs/l/README.md": f"job {JOB}\n",
        "evidence/l/summary.md": f"job {JOB}\n",
        "docs/history/l.md": f"{HOME}/bob is fine here\n",
    })
    rep = run(root, "paths")
    assert [(r["kind"], r["path"]) for r in rep.rows if r["level"] == "error"] == [("abs-path", "a.py")]
    review = sorted((r["kind"], r["path"], r["line"]) for r in rep.rows if r["level"] == "review")
    assert review == [("home-relative", "run.sh", 1), ("job-id", "libs/l/README.md", 1)]
    assert "2 x on lines 1,2 " in [r for r in rep.rows if r["kind"] == "home-relative"][0]["text"]


# --- pins --------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("line,refs", [
    ("docker run -it efabless/openlane:latest make", {"efabless/openlane:latest"}),
    ("IMG=efabless/openlane:latest", {"efabless/openlane:latest"}),
    ("IMG2=efabless/openlane:latest", {"efabless/openlane:latest"}),
    ("IMAGE=${UNDINE_IMAGE:-localhost/undine-eda:pubC}", {"localhost/undine-eda:pubC"}),
    ('podman run --rm -v "$HOME:$HOME" -w "$OUT" "$IMG" bash -c "', set()),
    ("  image: ghcr.io/x/y:1.0", {"ghcr.io/x/y:1.0"}),
    ("docker pull ubuntu:22.04", {"ubuntu:22.04"}),
    ('img_path = "docs/x.png"', set()),
    ('podman image exists "$IMAGE" || podman pull $IMAGE', set()),
])
def test_image_refs(line, refs):
    assert P.image_refs(line) == refs


def test_pins(tmp_path):
    root = make_repo(tmp_path, {
        "a.sh": "podman run --rm \\\n  -v a:/b \\\n  efabless/openlane:latest sh\nX=docker.io/f/b" + DIGEST + "\n",
        "kit/env.py": f'U_IMAGE = "docker.io/f/b{DIGEST}"\nT_TEMPLATE_COMMIT = "main"\nIMAGES = {{"u": U_IMAGE}}\n',
    })
    rep = run(root, "pins")
    errs = [(r["kind"], r["path"], r["line"]) for r in rep.rows if r["level"] == "error"]
    assert errs == [("image-not-pinned", "a.sh", 1), ("env-not-pinned", "kit/env.py", 2)]


# --- readme ------------------------------------------------------------------------------------------------------
def test_readme_numbers_traced(tmp_path):
    root = make_repo(tmp_path, {
        "README.md": "| A | 0.17 LSB | [ev](evidence/l/summary.md) |\n| B | 9.7 us | [ev](evidence/l/summary.md) |\n"
                     "| C | 5 | [ev](evidence/l/nothing.md) |\nTODO(evidence) here\n",
        "README.ja.md": "nothing cited\n",
        "evidence/l/summary.md": "s3 = 0.17 LSB\n",
    })
    rep = run(root, "readme")
    got = sorted((r["kind"], r["line"]) for r in rep.rows if r["level"] == "error")
    assert got == [("missing-evidence", 3), ("number-not-in-evidence", 2), ("todo-evidence", 4)]


# --- licenses ----------------------------------------------------------------------------------------------------
def test_licenses_template_copy_and_notice_per_library(tmp_path):
    deps = tmp_path / "deps"
    (deps / "ttsky-analog-template").mkdir(parents=True)
    body = "this is a template file long enough to count as a copy of something\n" * 2
    (deps / "ttsky-analog-template" / "info.yaml").write_text(body)
    notice = ("x\n\nSkyWater SKY130 PDK\n  Apache\n  - standard cells (sky130_fd_sc_hd), in libs/a/;\n"
              "  - device layouts (sky130_fd_pr), in libs/a/ and libs/b/.\n")
    root = make_repo(tmp_path, {
        "NOTICE": notice, "info.yaml": body,
        "libs/a/sky130_fd_sc_hd__inv_1/layout.oas.txt": "x" * 80,
        "libs/b/sky130_fd_sc_hd__inv_1/layout.oas.txt": "x" * 80,
        "libs/b/sky130_fd_pr__nfet_01v8_A/layout.txt": "x" * 80,
        "tapeout/t/x.gds": "x",
    })
    found = CL.check(root, deps)
    errs = sorted((x.kind, x.path) for x in found if x.level == "error")
    assert ("template-copy", "info.yaml") in errs
    assert ("forbidden-path", "tapeout/t/x.gds") in errs
    cov = [x.text for x in found if x.kind == "notice-coverage"]
    assert len(cov) == 1 and "libs/b " in cov[0] and "standard-cell" in cov[0]
