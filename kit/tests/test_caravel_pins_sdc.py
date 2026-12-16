"""V0 (Caravel): pins.py (generalised gen_cf_core_pins) and sdc.py (the Caravel boundary SDC) against today's files."""
import re
from pathlib import Path

import pytest

from kit.caravel import pins, sdc, vpp, cfenv

FIX = Path(__file__).parent / "fixtures" / "caravel"
TEMPLATE = cfenv.tapeout_deps() / "caravel_user_project"
need_template = pytest.mark.skipif(not (TEMPLATE / sdc.TEMPLATE_SDC).is_file(),
                                   reason="no caravel_user_project under $TAPEOUT_DEPS")

MINI = """module mini (
`ifdef USE_POWER_PINS
  inout vccd1,
`endif
  input  logic       a,
  input  logic [1:0] b,
  output logic       y,
  input  logic [1:0] io_in, output logic [1:0] io_out, output logic [1:0] io_oeb,
  output logic [2:0] n_q
);
endmodule
"""


def test_vpp_ports_and_pp():
    ps = vpp.ports(MINI, "mini")
    assert [(p.dir, p.name, p.width) for p in ps][:3] == [("input", "a", 1), ("input", "b", 2), ("output", "y", 1)]
    assert "vccd1" not in [p.name for p in ps]
    assert "vccd1" in [p.name for p in vpp.ports(MINI, "mini", {"USE_POWER_PINS": ""})]
    w = vpp.preprocess((FIX / "user_project_wrapper.v").read_text())
    assert "inout [28:0] analog_io" in w and "`" not in w


def test_pins_mini(tmp_path):
    (tmp_path / "nb.cfg").write_text("#S\nclk\nq\\[\\d+\\]\n")
    text, counts = pins.build(vpp.ports(MINI, "mini"),
                              ["N=mirror:nb.cfg:prefix=n_:virtual=clk", "S=caravel", "E=pads"],
                              (FIX / "mini.def").read_text(), tmp_path)
    # S: the macro ports on the DEF's bottom edge, west to east (b[0] 10, b[1] 30, a 50, y 70); "top" is not a port
    assert text == "#N\n$1\nn_q\\[\\d+\\]\n\n#S\nb\\[0\\]\nb\\[1\\]\na\ny\n\n#E\n" \
        "io_in\\[0\\]\nio_out\\[0\\]\nio_oeb\\[0\\]\nio_in\\[1\\]\nio_out\\[1\\]\nio_oeb\\[1\\]\n"
    assert counts == {"N": 2, "S": 4, "E": 6}


def test_pins_refuses_loose_bits(tmp_path):
    with pytest.raises(pins.PinsError, match="on no side"):
        pins.build(vpp.ports(MINI, "mini"), ["S=caravel", "E=pads"], (FIX / "mini.def").read_text(), tmp_path)


@need_template
def test_pins_byte_equal_today():
    text, counts = pins.build(vpp.ports((FIX / "cf_mcu_core.sv").read_text(), "cf_mcu_core"),
                              [f"N=mirror:{FIX / 'dig_ram_sp.pin_order.cfg'}:prefix=ram_:virtual=clk", "S=caravel", "E=pads"],
                              (TEMPLATE / pins.WRAPPER_DEF).read_text(), cfenv.PRJ)
    assert text == (FIX / "cf_mcu_core.pin_order.cfg").read_text()
    assert counts == {"N": 7, "S": 285, "E": 114}


def _constraints(text):
    out = set()
    for line in text.split("\n"):
        line = line.split("#")[0].strip()
        if line:
            line = re.sub(r"\s+", " ", line)
            line = re.sub(r"\{([^{}]*)\}", lambda m: "{" + " ".join(sorted(m.group(1).split())) + "}", line)
            out.add(line)
    return out


@need_template
@pytest.mark.parametrize("pnr, golden", [(False, "cf_mcu_core_signoff.sdc"), (True, "cf_mcu_core_pnr.sdc")])
def test_sdc_semantic_equal_today(pnr, golden):
    v = sdc.template_values((TEMPLATE / sdc.TEMPLATE_SDC).read_text())
    names = {p.name for p in vpp.ports((FIX / "cf_mcu_core.sv").read_text(), "cf_mcu_core")}
    text = sdc.macro_sdc(v, names, "wb_clk_i", 0.7, pnr, (FIX / "cf_mcu_core_extra.sdc").read_text(),
                         "sky130_fd_sc_hd__inv_2", "cf_mcu_core")
    assert _constraints(text) == _constraints((FIX / golden).read_text())


@need_template
def test_sdc_sta_mode():
    v = sdc.template_values((TEMPLATE / sdc.TEMPLATE_SDC).read_text())
    names = {p.name for p in vpp.ports(vpp.preprocess((FIX / "user_project_wrapper.v").read_text()), "user_project_wrapper")}
    t = sdc.sta_sdc(v, names, "wb_clk_i", 40)
    assert "create_clock [get_ports wb_clk_i] -name clk -period 40" in t
    assert "set_input_delay -min 0.3 -clock [get_clocks clk] [get_ports {la_oenb[*]}]" in t
    assert "set_input_delay 20 -clock [get_clocks clk] [get_ports {wb_rst_i}]" in t
    assert "$::env" not in t
