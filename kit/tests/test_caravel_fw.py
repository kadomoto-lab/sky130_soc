"""V0 (Caravel): kit/fw (link map, divisor, testbench / image header rendering, the seeded loader)."""
import re
import shutil
import subprocess
from pathlib import Path

import pytest

from kit.fw import build
from kit.caravel import cfenv

FIX = Path(__file__).parent / "fixtures" / "caravel"


def _code(text):
    text = re.sub(r"/\*.*?\*/", "", text, flags=re.S)
    return [l.strip() for l in text.split("\n") if l.strip()]


def test_link_ld_equals_today():
    assert _code(build.link_ld(256)) == _code((FIX / "link.ld").read_text())


def test_crt0_equals_today():
    root = Path(build.__file__).parent
    assert _code((root / "crt0.S").read_text()) == _code((FIX / "crt0.S").read_text())


def test_bauddiv():
    assert build.bauddiv(10_000_000, 9600)[0] == 64
    assert abs(build.bauddiv(25_000_000, 9600)[1]) < 0.02


def test_testbench_and_header():
    tpl = "x @NWORDS@ @BAUDDIV@ @F_CLK@ @BAUD@\n  localparam logic [31:0] IMAGE [N] = '{\n    @IMAGE@\n  };\n  @TB_PADS@\nend\n"
    out = build.testbench(tpl, [1, 0xdeadbeef], 10_000_000, 9600, 64, "  // pads\n")
    assert out == "x 2 64 10000000 9600\n  localparam logic [31:0] IMAGE [N] = '{\n    32'h00000001,\n    32'hdeadbeef\n  };\n  // pads\nend\n"
    with pytest.raises(build.FwError):
        build.testbench(tpl, [1], 1, 1, 1, None)
    h = build.image_header("cf_mcu", list(range(7)), "main.c", 10_000_000, 9600, 64)
    assert "#define CF_MCU_IMAGE_WORDS 7\nstatic const unsigned int cf_mcu_image[CF_MCU_IMAGE_WORDS] = {\n" in h
    assert "  0x00000000, 0x00000001, 0x00000002, 0x00000003, 0x00000004, 0x00000005,\n  0x00000006,\n};\n" in h


def test_loader_render_matches_today():
    cfg = {"LIB": "soc_cf_mcu", "CF_PREFIX": "cf_mcu", "CF_DESIGN": "cf_rv32_mcu", "CF_DV_TEST": "cf_mcu_boot",
           "CF_MGMT_ID": "0xCF3C0100"}
    t = build.loader(cfg)
    assert not re.findall(r"@[A-Z_]+@", t)
    old = (FIX / "cf_mcu_loader.c").read_text()
    # the same protocol: base, register offsets, ID, progress codes, answer word
    for tok in ("0x30000000u", "0x1000u", "0x1004u", "0x1008u", "0x100Cu", "0x1010u", "0xCF3C0100u",
                "0x1234ABCD", "0x600D"):
        assert tok in t and tok in old, tok
    codes = lambda s: sorted(set(re.findall(r"0xAB6[0-9A-F]{5}", s)))
    assert codes(t) == codes(old) == ["0xAB600000", "0xAB610000", "0xAB620000", "0xAB6F0001", "0xAB6F0002", "0xAB6F0003"]
    assert "cf_mcu_pads_setup();" in t and '#include "cf_mcu_pads.h"' in t


def test_loader_compiles(tmp_path):
    """With gcc and mgmt_core_wrapper present: the seeded loader + generated headers compile for the management SoC."""
    mcw = cfenv.tapeout_deps() / "mgmt_core_wrapper" / "verilog"
    gcc = shutil.which("riscv-none-elf-gcc") or next(iter(sorted(Path("~/opt/xpack").expanduser().glob(
        "xpack-riscv-none-elf-gcc-*/bin/riscv-none-elf-gcc"))), None)
    if not mcw.is_dir() or not gcc:
        pytest.skip("no mgmt_core_wrapper / RISC-V gcc")
    pads_yaml = cfenv.PRJ / "libs" / "soc_cf_mcu" / "pads.yaml"
    if not pads_yaml.is_file():
        pytest.skip(f"{pads_yaml} is absent (a fork without the soc_cf_mcu example)")
    from kit.caravel import pads
    p = pads.load(pads_yaml)
    (tmp_path / "cf_mcu_pads.h").write_text(pads.pads_header(p))
    (tmp_path / "cf_mcu_image.h").write_text(build.image_header("cf_mcu", [0x13] * 4, "x.c", 1, 1, 1))
    cfg = {"LIB": "soc_cf_mcu", "CF_PREFIX": "cf_mcu", "CF_DV_TEST": "cf_mcu_boot", "CF_MGMT_ID": "0xCF3C0100"}
    (tmp_path / "cf_mcu_boot.c").write_text(build.loader(cfg))
    f = mcw / "dv" / "firmware"
    r = subprocess.run([str(gcc), f"-I{f}", f"-I{mcw}/dv/generated", f"-I{mcw}/dv", f"-I{mcw}/common", f"-I{tmp_path}",
                        "-march=rv32i_zicsr", "-mabi=ilp32", "-D__vexriscv__", f"-Wl,-Bstatic,-T,{f}/sections.lds,--strip-debug",
                        "-ffreestanding", "-nostdlib", "-o", str(tmp_path / "l.elf"), str(f / "crt0_vex.S"), str(f / "isr.c"),
                        str(tmp_path / "cf_mcu_boot.c")], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr[-2000:]
