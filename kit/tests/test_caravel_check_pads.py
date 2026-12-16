"""V0 (Caravel): check_pads is green on today's cf_mcu_iomux.sv / user_project_wrapper.v / cf_mcu_core.sv /
user_defines.v and red on a broken copy of each."""
from pathlib import Path

import pytest

from kit.caravel import check_pads as cp, pads, cfenv, skeleton

FIX = Path(__file__).parent / "fixtures" / "caravel"
PADS_YAML = cfenv.PRJ / "libs" / "soc_cf_mcu" / "pads.yaml"


@pytest.fixture(scope="module")
def mcu():
    if not PADS_YAML.is_file():
        pytest.skip("no libs/soc_cf_mcu/pads.yaml (example dropped)")
    return pads.load(PADS_YAML)


def t(name):
    return (FIX / name).read_text()


def test_green_on_today(mcu):
    assert cp.check_iomux(mcu, cp.parse_iomux(t("cf_mcu_iomux.sv"))) == []
    assert cp.check_io_in_used(mcu, t("cf_mcu_core.sv")) == []
    assert cp.check_wrapper(mcu, t("user_project_wrapper.v")) == []
    assert cp.check_user_defines(mcu, t("user_defines.v")) == []


def test_main_green(mcu):
    rc = cp.main(["--pads", str(PADS_YAML), "--iomux", str(FIX / "cf_mcu_iomux.sv"), "--core", str(FIX / "cf_mcu_core.sv"),
                  "--wrapper", str(FIX / "user_project_wrapper.v"), "--user-defines", str(FIX / "user_defines.v")])
    assert rc == 0


def test_red_iomux(mcu):
    errs = cp.check_iomux(mcu, cp.parse_iomux(t("broken_iomux.sv")))
    assert any("io[10] (spi_sclk, out): io_oeb = 1, expected 0" in e for e in errs), errs
    assert any(e.startswith("io[9] (uart_rxd, in): io_in is read into nothing") for e in errs), errs
    assert any("io[8] (uart_txd, out): an output pad whose io_in is read" in e for e in errs), errs


def test_red_wrapper(mcu):
    errs = cp.check_wrapper(mcu, t("broken_user_project_wrapper.v"))
    assert len(errs) == 2 and all("unused pad" in e for e in errs), errs


def test_red_core(mcu):
    errs = cp.check_io_in_used(mcu, t("broken_core.sv"))
    assert len(errs) == 1 and "extra [0]" in errs[0]


def test_red_user_defines(mcu):
    errs = cp.check_user_defines(mcu, t("broken_user_defines.v"))
    assert errs == ["user_defines: GPIO_9 is USER_STD_OUTPUT, pads.yaml says USER_STD_INPUT_NOPULL"]


def test_main_red(mcu):
    rc = cp.main(["--pads", str(PADS_YAML), "--iomux", str(FIX / "broken_iomux.sv"), "--core", str(FIX / "cf_mcu_core.sv"),
                  "--wrapper", str(FIX / "user_project_wrapper.v")])
    assert rc == 1


def test_unreadable_style_is_an_error(mcu):
    with pytest.raises(cp.CheckError):
        cp.parse_iomux("module m; always_comb begin io_out = '0; io_oeb = '1; io_out[3:0] = x; end endmodule")


def test_skeleton_consistent():
    """The new-soc skeleton's iomux and core agree with its own pads.yaml."""
    import yaml
    fs = {p.name: s for p, s in skeleton.files("kt_lib", "kt", "kt_design", 0xCF3C0100, 256).items()}
    p = pads.parse(yaml.safe_load(fs["pads.yaml"]))
    assert cp.check_iomux(p, cp.parse_iomux(fs["kt_iomux.sv"])) == []
    assert cp.check_io_in_used(p, fs["kt_core.sv"]) == []


def test_live_library():
    """The live soc_cf_mcu files (wherever cf.env says they are) agree with pads.yaml."""
    if not (cfenv.PRJ / "libs" / "soc_cf_mcu" / "cf.env").is_file():
        pytest.skip("libs/soc_cf_mcu/cf.env not written yet")
    assert cp.main(["--lib", "soc_cf_mcu"]) == 0
