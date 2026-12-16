"""loop.py: linear loop analysis of the PLL tile (tt_um_kadomoto_pll) for the chosen pll_lf values (cells.py VALUES).

    python3 libs/soc_tt_pll/loop.py

It needs numpy and scipy: run it with a system python3 that has them (Undine's pixi env has no scipy). It imports
nothing from Undine.

G(s) = Icp Kvco Z(s) / (N s) (Kvco in Hz/V: the 2 pi of the VCO and the 1 / 2 pi of the PFD / CP cancel), Z the
third-order filter at VCTRL (C2 || (R1 + C1) || (R3 + C3), times the R3 / C3 divider). The sampling of the PFD / CP
adds a lag of about e^(-s T / 2) (T = 1 / fref): its phase at fc is subtracted for the "sampled" margin. K = Icp x
Kvco from the measured corners (tb_pll_icp, tb_pll_vco; README, loop design). Phase 2 values: C1 = 90.4 pF is its
value at VZ = 0.9 V (nMOS gate capacitance + 6 MIMs; 24 pF + 11 pF at 0 V), R1 11 kOhm, C2 2.33 pF, R3 7 kOhm, C3
0.49 pF. The K set is the one the filter was designed with (Kvco 214 .. 375 MHz/V); tb_pll_vco's corrected windows
give 242 .. 376 MHz/V (327.5 at tt 27 C), so the real K range is narrower at the slow end ("tt 27 C, Kvco 327.5").
The transistor-level check of the same numbers is tb_pll_loop_ac (pll_lf specs s3..s13, with the R / C spread
stand-ins); the tile's lock specs simulate the loop itself at every N and fref the clamp allows.
"""
import math
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import brentq

HERE = Path(__file__).resolve().parent


def _values() -> dict:
    """cells.py's VALUES, loaded by path (cells.py imports Undine only when it writes, so a plain python3 reads it)."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("soc_tt_pll_cells", HERE / "cells.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.VALUES


VALUES = _values()
FREF, KS, LF = VALUES["fref"], VALUES["ks"], VALUES["loop_rc"]


def G(f, K, N, R1, C1, C2, R3, C3):
    s = 2j * np.pi * f
    Z1 = R1 + 1 / (s * C1)
    Zp = 1 / (1 / Z1 + s * C2 + 1 / (R3 + 1 / (s * C3)))
    H3 = (1 / (s * C3)) / (R3 + 1 / (s * C3))
    return K * Zp * H3 / (N * s)


def fc_pm(K, N, fref, lf):
    fc = brentq(lambda f: abs(G(f, K, N, **lf)) - 1, 1e3, 1e9)
    pm = 180 + math.degrees(np.angle(G(fc, K, N, **lf)))
    lag = 360 * fc / fref / 2                       # e^(-s T/2) at fc, degrees
    return fc, pm, pm - lag


if __name__ == "__main__":
    lf = LF
    print(f"R1 {lf['R1']:.3g}  C1 {lf['C1']:.3g}  C2 {lf['C2']:.3g}  R3 {lf['R3']:.3g}  C3 {lf['C3']:.3g}")
    print(f"fz {1 / (2 * math.pi * lf['R1'] * lf['C1']) / 1e3:.0f} kHz, "
          f"fp2 {1 / (2 * math.pi * lf['R1'] * lf['C1'] * lf['C2'] / (lf['C1'] + lf['C2'])) / 1e6:.2f} MHz, "
          f"fp3 {1 / (2 * math.pi * lf['R3'] * lf['C3']) / 1e6:.1f} MHz")
    cases = [(16, 6.9e6), (16, FREF), (16, 10.6e6), (24, 140e6 / 24), (32, 140e6 / 32)]
    for N, fref in cases:
        print(f"N = {N}, fref = {fref / 1e6:.3g} MHz")
        for name, K in KS.items():
            fc, pm, pms = fc_pm(K, N, fref, lf)
            print(f"  K {K:5d} {name:28s} fc {fc / 1e3:6.0f} kHz (fref / {fref / fc:4.1f})  PM {pm:5.1f} deg, "
                  f"sampled {pms:5.1f} deg")
    # process spread of the filter (R +-20 %, C +-10 %, uncorrelated): the worst margins over K and the N = 16 fref range
    print("filter spread, N = 16, fref 6.9 .. 10.6 MHz: worst PM (continuous) / worst sampled PM over K")
    for rk in (0.8, 1.0, 1.2):
        for ck in (0.9, 1.0, 1.1):
            l2 = dict(R1=lf["R1"] * rk, C1=lf["C1"] * ck, C2=lf["C2"] * ck, R3=lf["R3"] * rk, C3=lf["C3"] * ck)
            r = [fc_pm(K, 16, f, l2) for K in KS.values() for f in (6.9e6, FREF, 10.6e6)]
            print(f"  R x {rk:.1f}, C x {ck:.1f}: PM >= {min(x[1] for x in r):5.1f} deg, sampled >= {min(x[2] for x in r):5.1f} deg")
