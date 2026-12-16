"""residue_tt_sar8: the analog conversion error of tb_tt_sar8_dc runs below the 1 LSB code quantisation (review
finding 1, s3 attribution).

Just before the last strobe of each conversion the C-DAC holds the trial T = code | 1 and the top plate sits at
VCM + G (VIN_eff - T LSB): q = (v(top) - v(vcm_pin)) / LSB, x = T + q is the input the converter effectively sees, in
LSB, with the sampling pedestal, the C-DAC's gain (G, the top plate's parasitic) and the kickback the earlier strobes
left on the floating top plate included, and the comparator's own threshold not. err = x - (c + 0.5) for the test
input at the centre of code c. It is read at the falling clk edge of the last bit cycle minus 1 ns. Printed per run:
the codes, err, err after removing the line through the two calibration inputs (codes 17 and 240: what a two-point
calibration leaves, without the 1 LSB quantisation that the 8-code INL estimate inlmax carries), and the window of
x - code (s17: under 1 LSB plus the comparator threshold's variation from decision to decision).

    kpy investigations/residue_tt_sar8.py [--meas] <label>=<raw file or Undine job id> ...

(from the project directory in Undine's Python environment, kit/README.md "Running the kit"; a job id names a
folder under this checkout's runs/, which a clone does not have; ngspice from PATH, or NGSPICE.)

--meas (s3 re-spec, 2026-12-06): also evaluates tb_tt_sar8_dc's own s3 / s17 measures (ea0 .. ea7, gain_pct, eamax,
calerr, cwin: libs/soc_tt_sar/cells.py: benches.Adc.calibrated_meas at N = 8) on the same raw file with ngspice, as
check_specs would read them from a run of the current testbench: the FIND lines run on the loaded raw file (ngspice's
interactive meas), the param lines in a stub deck that takes those values. This recomputes the measure for runs made
before the testbench had it, and checks it against this script's numbers on the same waveforms.
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

from undine.simulation.sim import read_raw

RUNS = Path(__file__).resolve().parents[1] / "runs"          # the project checkout's Undine job folders
CODES = [2, 17, 64, 100, 128, 192, 240, 253]
CAL = (17, 240)                                           # the calibration inputs (libs/soc_tt_sar/cells.py CAL_CODES)
LSB = 1.8 / 256
E0, T = 250e-9, 100e-9


def vec(data: dict, name: str) -> np.ndarray:
    for k in data:
        if k.lower() in (f"v({name})", name):
            return np.asarray(data[k]).real
    raise KeyError(name)


def residues(raw: Path) -> list[tuple[int, float, float]]:
    d = read_raw(raw)["data"]
    t = np.asarray(d.get("time", d.get("TIME"))).real
    top, vcm, code = vec(d, "x_tile.top"), vec(d, "vcm_pin"), vec(d, "code")
    out = []
    for k, c in enumerate(CODES):
        t_last = E0 + (10 * k + 10) * T                      # the edge that loads the code
        if t_last + 50e-9 > t[-1]:                           # a run that stopped early: the conversions it has
            break
        ts = t_last - T / 2 - 1e-9                            # just before the last strobe
        q = (np.interp(ts, t, top) - np.interp(ts, t, vcm)) / LSB
        got = int(round(np.interp(t_last + 50e-9, t, code)))
        x = (got | 1) + q
        out.append((got, x, x - (c + 0.5)))
    return out


NGSPICE = Path(os.environ.get("NGSPICE") or shutil.which("ngspice") or "ngspice")   # Undine's pixi environment has it
_VAL = re.compile(r"^\s*(\w+)\s*=\s*([-+0-9.eE]+)", re.M)


def meas_values(raw: Path) -> dict[str, float]:
    """tb_tt_sar8_dc's s3 measures evaluated by ngspice on `raw` (see --meas)."""
    import importlib.util
    f = Path(__file__).resolve().parents[1] / "libs" / "soc_tt_sar" / "cells.py"   # the library's hook file
    spec = importlib.util.spec_from_file_location("soc_tt_sar_cells", f)
    cells = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = cells
    spec.loader.exec_module(cells)
    adc = cells.B.Adc(tile_sym="soc_tt_sar/tt_sar8/tt_sar8.sym", n_bits=8)   # tb_tt_sar8_dc's bench (cells.adc)
    finds = [f"meas tran c{k} FIND v(code) AT={adc.t_code(k) * 1e9:.1f}n" for k in range(len(cells.DC_CODES))]
    lines = adc.calibrated_meas(cells.DC_CODES, cells.CAL_CODES)
    finds += [ln[1:] for ln in lines if " FIND " in ln]
    params = [ln for ln in lines if " param=" in ln]
    with tempfile.TemporaryDirectory() as d:
        ctl = Path(d) / "find.sp"
        ctl.write_text("* FIND on the raw file\n.control\n" + f"load {raw}\n" + "\n".join(finds) + "\n.endc\n.end\n")
        out = subprocess.run([str(NGSPICE), "-b", str(ctl)], stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                             text=True).stdout
        vals = {k: float(v) for k, v in _VAL.findall(out)}
        # (ngspice prints param-only measures only after a run that has a measure of its own: hence the dummy FIND)
        stub = ["* the param chain on the FIND values", "V1 a 0 PWL(0 0 2n 1)", "R1 a 0 1k", ".tran 0.1n 2n",
                ".meas tran stub_dummy FIND v(a) AT=1n"]
        stub += [f".meas tran {k} param='{v!r}'" for k, v in vals.items()] + params + [".end"]
        deck = Path(d) / "param.cir"
        deck.write_text("\n".join(stub) + "\n")
        out = subprocess.run([str(NGSPICE), "-b", str(deck)], stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                             text=True).stdout
        if "calerr" not in out:
            raise RuntimeError(f"the stub deck gave no calerr:\n{deck.read_text()}\n{out[-3000:]}")
        vals.update({k: float(v) for k, v in _VAL.findall(out)})
    return vals


def main() -> None:
    args = sys.argv[1:]
    with_meas = "--meas" in args
    for arg in [a for a in args if a != "--meas"]:
        label, src = arg.split("=", 1)
        raw = Path(src) if src.endswith(".raw") else RUNS / src / "out.raw"
        r = residues(raw)
        if len(r) == len(CODES):
            print(f"{label:14s} codes {[g for g, _, _ in r]}")
        e = [x for _, _, x in r]
        if len(e) < len(CODES):
            print(f"{label:14s} codes {[g for g, _, _ in r]} (run ended after {len(e)} conversions)")
            print(f"{'':14s} err  {' '.join(f'{x:+.2f}' for x in e)}  (LSB, analog, at codes {CODES[:len(e)]})")
            continue
        i0, i1 = CODES.index(CAL[0]), CODES.index(CAL[1])
        line = [e[i0] + (e[i1] - e[i0]) * (c - CAL[0]) / (CAL[1] - CAL[0]) for c in CODES]
        res = [a - b for a, b in zip(e, line)]
        calmax = max(abs(x) for k, x in enumerate(res) if k not in (i0, i1))
        w = [x - g for g, x, _ in r]
        print(f"{'':14s} err  {' '.join(f'{x:+.2f}' for x in e)}  (LSB, analog, at codes {CODES})")
        print(f"{'':14s} after a two-point calibration at codes {CAL[0]} and {CAL[1]}: "
              f"{' '.join(f'{x:+.2f}' for x in res)}, max |{calmax:.2f}| LSB; end-to-end gain "
              f"{100 * (e[-1] - e[0]) / (CODES[-1] - CODES[0]):+.3f} %")
        print(f"{'':14s} x - code {min(w):.3f} .. {max(w):.3f} (window {max(w) - min(w):.3f} LSB; one common "
              f"comparator threshold th in [{max(w) - 1:.3f}, {min(w):.3f}] if the window is under 1)")
        if with_meas:
            m = meas_values(raw)
            ea = " ".join(f"{m['ea%d' % k]:+.4f}" for k in range(len(CODES)))
            ecal = " ".join(f"{m['ecal%d' % k]:+.4f}" for k in range(len(CODES)))
            print(f"{'':14s} .meas: ea   {ea}")
            print(f"{'':14s} .meas: ecal {ecal}")
            print(f"{'':14s} .meas: calerr {m['calerr']:.4f} LSB, eamax {m['eamax']:.4f} LSB, gain_pct {m['gain_pct']:+.4f} %, "
                  f"cwin {m['cwin']:.4f} LSB; this script: max |{calmax:.4f}|, max |e| {max(abs(x) for x in e):.4f}, "
                  f"window {max(w) - min(w):.4f}")


if __name__ == "__main__":
    main()
