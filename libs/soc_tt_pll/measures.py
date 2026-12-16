"""measures.py: measurements the PLL tile's benches cannot make in ngspice's .meas, from the raw files.

flock: the frequency-based lock time of tt_um_kadomoto_pll lock runs, from the ngspice raw file (phase-2 review
finding 2). For each run: the VCO rising edges (v(x1.vco) crossing 0.9 V), the frequency over sliding windows of
`win` (0.5 us), and the lock time = the end of the last window whose |f / f_target - 1| exceeds the tolerance
(1e-3 and 1e-4 with 1 us windows). f_target is read from the testbench's '.meas tran ferr' line.

    python3 libs/soc_tt_pll/measures.py runs/<job> [runs/<job> ...]     (from the project folder; numpy)
"""
import re
import sys
from pathlib import Path

import numpy as np


def read_raw(p: Path):
    data = p.read_bytes()
    i = data.index(b"Binary:\n") + len(b"Binary:\n")
    head = data[:i].decode(errors="replace")
    nv = int(re.search(r"No. Variables: (\d+)", head).group(1))
    npnt = int(re.search(r"No. Points: (\d+)", head).group(1))
    names = re.findall(r"^\t(\d+)\t(\S+)\t", head, re.M)
    arr = np.frombuffer(data[i:i + 8 * nv * npnt], dtype="<f8").reshape(npnt, nv)
    return {n: arr[:, int(k)] for k, n in names}


def edges(t, v, th=0.9):
    s = v > th
    k = np.nonzero(~s[:-1] & s[1:])[0]
    return t[k] + (th - v[k]) * (t[k + 1] - t[k]) / (v[k + 1] - v[k])


def lock_time(te, ft, tol, win, t_end):
    # frequency over [t - win, t] for t on a 50 ns grid; lock time = end of the last window out of tolerance
    bad_end = None
    for t in np.arange(win + 0.3e-6, t_end + 1e-12, 50e-9):
        a, b = np.searchsorted(te, [t - win, t])
        if b - a < 3:
            bad_end = t
            continue
        f = (b - a - 1) / (te[b - 1] - te[a])
        if abs(f / ft - 1) > tol:
            bad_end = t
    return bad_end


def flock(dirs) -> None:
    """Prints the 0.1 % and 0.01 % frequency lock times of each lock run folder."""
    for d in dirs:
        d = Path(d)
        net = (d / "netlist.cir").read_text()
        m = re.search(r"\.meas tran ferr param='fout/([0-9.eE+-]+)-1'", net)
        ft = float(m.group(1))
        w = read_raw(d / "out.raw")
        t = w["time"]
        v = w.get("v(x1.vco)")
        if v is None:
            print(d.name, "no v(x1.vco)")
            continue
        te = edges(t, v)
        t_end = t[-1]
        l3 = lock_time(te, ft, 1e-3, 0.5e-6, t_end)
        l4 = lock_time(te, ft, 1e-4, 1.0e-6, t_end)
        fmt = lambda x: "none" if x is None else ("> end" if x >= t_end - 1e-9 else f"{x * 1e6:.2f}")
        print(f"{d.name} ftarget={ft / 1e6:.2f}MHz lock(0.1%)={fmt(l3)}us lock(0.01%)={fmt(l4)}us")


if __name__ == "__main__":
    flock(sys.argv[1:])
