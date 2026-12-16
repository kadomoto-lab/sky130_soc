#!/usr/bin/env python3
"""Builds the user-CPU programs of a Caravel design (dig_cpu_rv32i, loaded into its RAM by the management core) and
writes what the rest of the design reads from them.

  python3 kit/fw/build.py [--lib LIB] [--prefix riscv-none-elf-] [--f-clk HZ] [--baud B] [--check]
  python3 kit/fw/build.py [--lib LIB] --seed-loader DIR    seeds DIR/<CF_DV_TEST>.c from kit/fw/loader.c.in (only if
      absent: design-owned afterwards), with CF_DESIGN, CF_PREFIX, CF_MGMT_ID (the Wishbone ID register's value),
      CF_WB_BASE (default 0x30000000) and CF_LOADER_FLAG (three hex digits of the progress code, default 0xAB6)

Per program of CF_FW_PROGRAMS ("src.c:base:tb[:image] ...", sources in CF_FW_DIR), with kit/fw/crt0.S and the link
map kit/fw/link.ld.in for a RAM of CF_RAM_WORDS 32-bit words:
  - <base>.hex in CF_FW_DIR (one 32-bit word per line; committed, so a checkout without gcc can run the sims);
    <base>.elf / .bin / .dis under CF_FW_BUILD (default $CF_OUT/fw, not committed);
  - libs/<lib>/<tb>/<tb>.sv from CF_FW_DIR/<tb>.sv.in: @NWORDS@, @IMAGE@ (the words as 32'h.. lines), @BAUDDIV@,
    @F_CLK@, @BAUD@, and a line "  @TB_PADS@" (the tb pad model of pads.yaml, kit/caravel/pads.py), so the testbench's
    Wishbone BFM loads the image the way the management core does. @TB_PADS@ is the default board, the one pads.yaml
    describes (its `tb:` levels and loopbacks); it is rendered only into the templates that have the line, so a
    testbench with a board of its own (tb_cf_mcu_periph: MISO = ~MOSI, an I2C slave on io[15]/[16], no gpio
    loopback) keeps its pad model inline and does not use @TB_PADS@;
  - for the program marked `image`: CF_FW_IMAGE_HEADER, the image as a C array for the loader
    (<PREFIX>_IMAGE_WORDS, <prefix>_image[]).
The UART divisor BAUDDIV = round(f_clk / (16 baud)) - 1 (dig_apb_uart); a baud error above 2 % is refused. Defaults:
--f-clk CF_FW_F_CLK (10 MHz, the Caravel board clock), --baud CF_FW_BAUD (9600), --prefix CF_GCC_PREFIX, else
riscv-none-elf- / riscv64-unknown-elf- / riscv32-unknown-elf- on PATH, else the xPack under $TAPEOUT_DEPS or
~/opt/xpack. The generated files are kit-owned (kit/owners.py headers and hashes); --check compares without writing
them (it still compiles into CF_FW_BUILD, which is not committed).
"""
from __future__ import annotations

import argparse
import glob
import os
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent))
from kit.caravel import cfenv  # noqa: E402

GENERATOR = "kit/fw/build.py"
CFLAGS = ["-march=rv32i_zicsr", "-mabi=ilp32", "-Os", "-Wall", "-Wextra", "-nostdlib", "-nostartfiles",
          "-ffreestanding", "-fno-builtin", "-Wl,--no-warn-rwx-segments"]


class FwError(Exception):
    pass


def find_prefix(cfg: dict) -> str:
    if cfg.get("CF_GCC_PREFIX"):
        return cfg["CF_GCC_PREFIX"]
    for p in ("riscv-none-elf-", "riscv64-unknown-elf-", "riscv32-unknown-elf-"):
        if shutil.which(p + "gcc"):
            return p
    for d in (cfenv.tapeout_deps(), Path("~/opt/xpack").expanduser()):
        g = sorted(glob.glob(str(d / "xpack-riscv-none-elf-gcc-*" / "bin" / "riscv-none-elf-gcc")))
        if g:
            return g[-1][:-3]
    raise FwError("no RISC-V gcc found: set CF_GCC_PREFIX or pass --prefix")


def bauddiv(f_clk: int, baud: int) -> tuple[int, float]:
    d = (f_clk + 8 * baud) // (16 * baud) - 1
    return d, f_clk / (16 * (d + 1)) / baud - 1


def link_ld(ram_words: int, stack_min: int = 128) -> str:
    n = 4 * ram_words
    size = f"{n // 1024}K" if n % 1024 == 0 else str(n)
    return (HERE / "link.ld.in").read_text().replace("@RAM_BYTES@", size).replace("@STACK_MIN@", str(stack_min))


def image_header(prefix: str, words: list[int], src: str, f_clk: int, baud: int, div: int) -> str:
    up = prefix.upper()
    out = [f"/* {prefix}_image.h: the {prefix}_core program image ({src} with kit/fw/crt0.S),",
           f" * F_CLK_HZ {f_clk}, BAUD {baud} (BAUDDIV {div}). */",
           f"#define {up}_IMAGE_WORDS {len(words)}",
           f"static const unsigned int {prefix}_image[{up}_IMAGE_WORDS] = {{"]
    for i in range(0, len(words), 6):
        out.append("  " + ", ".join(f"0x{w:08x}" for w in words[i:i + 6]) + ",")
    out.append("};")
    return "\n".join(out) + "\n"


def testbench(tpl: str, words: list[int], f_clk: int, baud: int, div: int, tb_pads: str | None) -> str:
    image = ",\n".join(f"    32'h{w:08x}" for w in words)
    out = (tpl.replace("@NWORDS@", str(len(words))).replace("@BAUDDIV@", str(div))
              .replace("@F_CLK@", str(f_clk)).replace("@BAUD@", str(baud)).replace("    @IMAGE@", image))
    if "@TB_PADS@" in out:
        if tb_pads is None:
            raise FwError("the testbench template has @TB_PADS@ but the library has no pads.yaml")
        out = out.replace("  @TB_PADS@\n", tb_pads)
    return out


def loader(cfg: dict) -> str:
    prefix = cfg.get("CF_PREFIX") or cfg["LIB"]
    vals = {"@TEST@": cfg.get("CF_DV_TEST") or f"{prefix}_boot", "@DESIGN@": cfg.get("CF_DESIGN") or cfg["LIB"],
            "@PREFIX_UC@": prefix.upper(), "@PREFIX@": prefix, "@BASE@": cfg.get("CF_WB_BASE") or "0x30000000",
            "@FLAG@": cfg.get("CF_LOADER_FLAG") or "0xAB6"}
    if not cfg.get("CF_MGMT_ID"):
        raise FwError("CF_MGMT_ID (the ID register's value, e.g. 0xCF3C0100) is not set")
    vals["@ID@"] = cfg["CF_MGMT_ID"]
    t = (HERE / "loader.c.in").read_text()
    for k, v in vals.items():
        t = t.replace(k, v)
    return t


def run(cmd: list[str], **kw):
    print(" ".join(str(c) for c in cmd))
    subprocess.run([str(c) for c in cmd], check=True, **kw)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="kit/fw/build.py", description=__doc__.split("\n\n")[0])
    ap.add_argument("--lib")
    ap.add_argument("--prefix")
    ap.add_argument("--f-clk", type=int)
    ap.add_argument("--baud", type=int)
    ap.add_argument("--check", action="store_true", help="build (into CF_FW_BUILD only), compare the outputs with the "
                    "files on disk, write none of them")
    ap.add_argument("--seed-loader", metavar="DIR")
    ap.add_argument("--adopt", action="store_true", help="take over outputs that exist but are not kit-owned yet (once)")
    a = ap.parse_args(argv)
    if a.seed_loader:
        try:
            cfg = cfenv.load(a.lib)
            text = loader(cfg)
        except (cfenv.CfEnvError, FwError) as e:
            print(f"build.py: {e}", file=sys.stderr)
            return 2
        from kit import owners
        d = Path(a.seed_loader)
        d.mkdir(parents=True, exist_ok=True)
        f = d / f"{cfg.get('CF_DV_TEST') or (cfg.get('CF_PREFIX') or cfg['LIB']) + '_boot'}.c"
        print(f"build.py: {f}: {'seeded' if owners.seed_once(f, text) else 'exists, left as it is'}")
        return 0
    try:
        cfg = cfenv.load(a.lib)
        lib, prefix = cfg["LIB"], cfg.get("CF_PREFIX") or cfg["LIB"]
        fw = cfenv.path(cfg, "CF_FW_DIR")
        if fw is None or not fw.is_dir():
            raise FwError(f"CF_FW_DIR ({fw}) is not a directory")
        progs = [p.split(":") for p in cfg.get("CF_FW_PROGRAMS", "").split()]
        if not progs or any(len(p) not in (3, 4) for p in progs):
            raise FwError("CF_FW_PROGRAMS: 'src.c:base:tb[:image] ...'")
        ram_words = int(cfg.get("CF_RAM_WORDS", "0"))
        if ram_words <= 0:
            raise FwError("CF_RAM_WORDS (the RAM size in 32-bit words) is not set")
        f_clk = a.f_clk or int(cfg.get("CF_FW_F_CLK", 10_000_000))
        baud = a.baud or int(cfg.get("CF_FW_BAUD", 9600))
        div, err = bauddiv(f_clk, baud)
        print(f"F_CLK_HZ {f_clk}, BAUD {baud}: BAUDDIV {div}, baud error {100 * err:+.2f} %")
        if abs(err) > 0.02:
            raise FwError("baud error above 2 %: choose another baud rate")
        tool = a.prefix or find_prefix(cfg)
        build = cfenv.path(cfg, "CF_FW_BUILD", f"{cfg.get('CF_OUT') or 'tapeout/' + cfg.get('CF_DESIGN', lib)}/fw")
        build.mkdir(parents=True, exist_ok=True)
        (build / "link.ld").write_text(link_ld(ram_words))
        tb_pads = None
        if any("@TB_PADS@" in (fw / f"{p[2]}.sv.in").read_text() for p in progs if (fw / f"{p[2]}.sv.in").is_file()):
            from kit.caravel import pads as padsmod          # PyYAML: run in Undine's pixi env (kit/README.md)
            tb_pads = padsmod.tb_pads(padsmod.load(padsmod.pads_path(cfg)))
        hdr = cfenv.path(cfg, "CF_FW_IMAGE_HEADER")
        outputs: list[tuple[Path, str, bool]] = []      # (path, text, with a header: the .hex has none, its hash is in
                                                    # .kit-hashes.json)
        for p in progs:
            src, base, tb = p[:3]
            words = compile_one(tool, fw, build, src, base, f_clk, baud)
            if len(words) > ram_words:
                raise FwError(f"{src}: {len(words)} words, the RAM holds {ram_words}")
            outputs.append((fw / f"{base}.hex", "".join(f"{w:08x}\n" for w in words), False))
            tpl = fw / f"{tb}.sv.in"
            if tpl.is_file():
                outputs.append((cfenv.PRJ / "libs" / lib / tb / f"{tb}.sv",
                                testbench(tpl.read_text(), words, f_clk, baud, div, tb_pads), True))
            if len(p) == 4 and p[3] == "image":
                if hdr is None:
                    raise FwError("CF_FW_IMAGE_HEADER is not set (the loader's image header)")
                outputs.append((hdr, image_header(prefix, words, src, f_clk, baud, div), True))
            print(f"{src}: {len(words)} words ({4 * len(words)} of {4 * ram_words} bytes)")
    except (cfenv.CfEnvError, FwError, OSError, subprocess.CalledProcessError) as e:
        print(f"build.py: {e}", file=sys.stderr)
        return 2
    bad = 0
    from kit import owners
    for path, text, owned in outputs:
        rel = path.relative_to(cfenv.PRJ) if path.is_relative_to(cfenv.PRJ) else path
        if a.check:
            from kit.caravel.gencheck import status
            same, word = status(path, text)
            print(f"  {rel}: {word}")
            bad += not same
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        try:
            owners.write_generated(path, text, GENERATOR, header=owned, adopt=a.adopt)
        except Exception as e:      # owners.KitError: edited since the kit wrote it
            print(f"  {rel}: {e}", file=sys.stderr)
            bad += 1
            continue
        print(f"  wrote {rel}")
    return 1 if bad else 0


def compile_one(tool: str, fw: Path, build: Path, src: str, base: str, f_clk: int, baud: int) -> list[int]:
    elf, binf = build / f"{base}.elf", build / f"{base}.bin"
    run([tool + "gcc", *CFLAGS, f"-DF_CLK_HZ={f_clk}u", f"-DBAUD={baud}u", "-I", fw, "-T", build / "link.ld",
         "-o", elf, HERE / "crt0.S", fw / src])
    run([tool + "objcopy", "-O", "binary", elf, binf])
    with open(build / f"{base}.dis", "w") as f:
        subprocess.run([tool + "objdump", "-d", str(elf)], check=True, stdout=f)
    subprocess.run([tool + "size", str(elf)], check=True)
    data = binf.read_bytes()
    data += b"\0" * (-len(data) % 4)
    return [int.from_bytes(data[i:i + 4], "little") for i in range(0, len(data), 4)]


if __name__ == "__main__":
    sys.exit(main())
