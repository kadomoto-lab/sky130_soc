"""V0 (Caravel): kit/caravel/pads.py against soc_cf_mcu's hand-kept pad copies (frozen in fixtures/caravel)."""
import re
from pathlib import Path

import pytest
import yaml

from kit.caravel import pads, cfenv

FIX = Path(__file__).parent / "fixtures" / "caravel"
PADS_YAML = cfenv.PRJ / "libs" / "soc_cf_mcu" / "pads.yaml"


@pytest.fixture(scope="module")
def mcu():
    if not PADS_YAML.is_file():
        pytest.skip("no libs/soc_cf_mcu/pads.yaml (example dropped)")
    return pads.load(PADS_YAML)


def test_user_defines_byte_equal(mcu):
    """Byte equality from `default_nettype on (the leading comment lines are prose, and the kit adds its header)."""
    new = pads.user_defines(mcu)
    old = (FIX / "user_defines.v").read_text()
    cut = "`default_nettype none"
    assert new[new.index(cut):] == old[old.index(cut):]


def _io_modes(text):
    return {int(m.group(1)): m.group(2) for m in re.finditer(r"reg_mprj_io_(\d+)\s*=\s*(GPIO_MODE_\w+)\s*;", text)}


def test_loader_pad_header_semantic(mcu):
    """The header sets the same reg_mprj_io_<n> to the same modes as today's loader."""
    old = _io_modes((FIX / "cf_mcu_loader.c").read_text())
    new = _io_modes(pads.pads_header(mcu))
    assert old and new == old
    assert "static inline void cf_mcu_pads_setup(void)" in pads.pads_header(mcu)


def _board_bits(block):
    """{pad: value} of an always_comb `ext` block: '1', '0' or ('loop', k)."""
    bits = {i: "0" for i in range(38)}
    for m in re.finditer(r"ext\[(\d+)(?::(\d+))?\]\s*=\s*([^;]+);", block):
        hi = int(m.group(1)); lo = int(m.group(2)) if m.group(2) else hi
        rhs = re.sub(r"\s+", "", m.group(3))
        n = hi - lo + 1
        c = re.fullmatch(r"(?:\d+'b)?([01]+)", rhs)
        if c:
            v = c.group(1).rjust(n, c.group(1)[0])
            for j in range(n):
                bits[hi - j] = v[j]
            continue
        lp = re.fullmatch(r"io_out\[(\d+)(?::(\d+))?\]&~io_oeb\[\d+(?::\d+)?\]", rhs)
        assert lp, rhs
        shi = int(lp.group(1)); slo = int(lp.group(2)) if lp.group(2) else shi
        assert shi - slo == hi - lo
        for j in range(n):
            bits[lo + j] = ("loop", slo + j)
    return bits


def test_tb_pad_model_semantic(mcu):
    old = (FIX / "tb_cf_mcu_soc.sv.in").read_text()
    blk = old[old.index("board / pads"):old.index("assign io_in")]
    new = pads.tb_pads(mcu)
    assert _board_bits(new) == _board_bits(blk)
    assert "assign io_in = (io_out & ~io_oeb) | (ext & io_oeb);" in new and "assign io_in = (io_out & ~io_oeb) | (ext & io_oeb);" in old


def test_datasheet(mcu):
    t = pads.datasheet(mcu)
    assert "| `io[21..36]` | `gpio[0..15]` | bidir |" in t
    assert "| `io[15]` | `i2c_scl` (open drain, board pull-up) | open drain |" in t
    assert "| `io[37]` | `ext_irq` | in | `USER_STD_INPUT_NOPULL` | pull-down needed |" in t
    assert t.count("\n") == 2 + 15


@pytest.mark.parametrize("data, msg", [
    ({"prefix": "dd", "pads": {"0..4": "caravel"}}, "pads not listed"),
    ({"prefix": "dd", "pads": {"0..5": "caravel", "6..37": {"mode": "MGMT_STD_OUTPUT"}}}, "only io[0..4]"),
    ({"prefix": "dd", "pads": {"0..4": "caravel", "5..37": {"mode": "MGMT_STD_OUTPUT"}, 7: {"mode": "MGMT_STD_OUTPUT"}}},
     "listed twice"),
    ({"prefix": "dd", "pads": {"0..4": "caravel", "5..37": {"mode": "USER_STD_OUT"}}}, "mode"),
    ({"prefix": "dd", "pads": {"0..4": "caravel", "5..37": {"mode": "USER_STD_OUTPUT"}}}, "needs sig"),
    ({"prefix": "dd", "pads": {"0..4": "caravel", "5..37": {"mode": "MGMT_STD_OUTPUT", "pull": 1}}}, "unknown keys"),
    ({"prefix": "dd", "bogus": 1, "pads": {}}, "unknown keys"),
    ({"prefix": "dd", "pads": {"0..4": "caravel", "5..36": {"mode": "USER_STD_INPUT_NOPULL", "sig": "x[{i}]"},
                               37: {"mode": "USER_STD_INPUT_NOPULL", "sig": "y", "tb": "loop 5"}}}, "does not drive"),
    ({"prefix": "dd", "pads": {"0..4": "caravel", "5..37": {"mode": "USER_STD_INPUT_NOPULL", "sig": "same"}}},
     "more than one pad"),
])
def test_parse_refuses(data, msg):
    with pytest.raises(pads.PadsError, match=re.escape(msg)):
        pads.parse(data)


def test_range_substitution():
    p = pads.parse({"prefix": "dd", "pads": {"0..4": "caravel", "5..20": {"mode": "MGMT_STD_INPUT_NOPULL"},
                                             "21..37": {"sig": "g[{i-21}]", "mode": "USER_STD_BIDIRECTIONAL"}}})
    assert p.pads[21].sig == "g[0]" and p.pads[37].sig == "g[16]"
    assert pads.user_defines(p).count("USER_CONFIG_GPIO_") == 33


def test_live_outputs_up_to_date():
    """After the example migrates: the generated files in the library equal what pads.yaml gives (drift check)."""
    lib = cfenv.PRJ / "libs" / "soc_cf_mcu"
    if not (lib / "cf.env").is_file() or not PADS_YAML.is_file():
        pytest.skip("libs/soc_cf_mcu/cf.env not written yet")
    cfg = cfenv.load("soc_cf_mcu")
    p = pads.load(PADS_YAML)
    checked = 0
    for name, (fn, key) in pads.RENDER.items():
        f = cfenv.path(cfg, key)
        if f is None or not f.is_file():
            continue
        assert fn(p) in f.read_text(), f"{f} differs from pads.yaml: run python -m kit.caravel.pads"
        checked += 1
    if not checked:
        pytest.skip("no generated pad file in the library yet")
