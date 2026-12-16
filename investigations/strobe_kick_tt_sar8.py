"""strobe_kick_tt_sar8.py JOB: strobe disturbance on the top plate and VCM from a tb_tt_sar8_dc run's out.raw.

    python3 investigations/strobe_kick_tt_sar8.py <job id of a tb_tt_sar8_dc run>

(from the project directory, with numpy; the job id names a folder under this checkout's runs/, which a clone does
not have)

For every comparator strobe (clk falling edge = cmp_clk rising, during the 8 bit cycles of each conversion) it takes
the step of v(x_tile.top) and v(vcm_pin) from 1 ns before the edge to 3 ns after it, and the residue top - vcm
1 ns before; and VCM's range over the whole run after the first conversion starts."""
import os, sys
import numpy as np

def read_raw(path):
    f = open(path, "rb")
    hdr = {}
    names = []
    while True:
        line = f.readline().decode("latin-1")
        if line.startswith("Variables:"):
            nv = int(hdr["No. Variables"])
            for _ in range(nv):
                parts = f.readline().decode("latin-1").split()
                names.append(parts[1])
            continue
        if line.startswith("Binary:"):
            break
        if ":" in line:
            k, v = line.split(":", 1)
            hdr[k.strip()] = v.strip()
    nv, npnt = int(hdr["No. Variables"]), int(hdr["No. Points"])
    data = np.frombuffer(f.read(nv * npnt * 8), dtype=np.float64).reshape(npnt, nv)
    return names, data

root = os.path.join(os.path.dirname(os.path.abspath(__file__)), os.pardir, "runs")   # the checkout's job folders
names, d = read_raw(f"{root}/{sys.argv[1]}/out.raw")
low = [n.lower() for n in names]
def col(n):
    return d[:, low.index(n.lower())]
t = col("time")
top, vcm, clk = col("v(x_tile.top)"), col("v(vcm_pin)"), col("v(clk)")
def at(x, tt):
    return np.interp(tt, t, x)
# clk: PULSE(0 1.8 50n ...100n): falling edges at 100n*k + 100n (approx 50n + 50n)
T, t0 = 100e-9, 150e-9
fall = [50e-9 + 0.2e-9 + 49.8e-9 + k * T for k in range(int(t[-1] / T))]
# a conversion: 2 sample clocks + 8 bit clocks; conversions start every 1 us after reset; bit strobes are the falling
# edges while busy and not sampling: take every falling edge after 400 ns and record both
dtop, dvcm, res = [], [], []
for tf in fall:
    if tf < 400e-9 or tf + 3e-9 > t[-1]:
        continue
    dtop.append(at(top, tf + 3e-9) - at(top, tf - 1e-9))
    dvcm.append(at(vcm, tf + 3e-9) - at(vcm, tf - 1e-9))
    res.append(at(top, tf - 1e-9) - at(vcm, tf - 1e-9))
dtop, dvcm = np.array(dtop) * 1e3, np.array(dvcm) * 1e3
m = t > 400e-9
print(f"strobes {len(dtop)}: top step mV mean {dtop.mean():+.2f} min {dtop.min():+.2f} max {dtop.max():+.2f}; "
      f"vcm step mV mean {dvcm.mean():+.3f} min {dvcm.min():+.3f} max {dvcm.max():+.3f}; "
      f"vcm range mV {1e3*(vcm[m].min()-0.9):+.3f} .. {1e3*(vcm[m].max()-0.9):+.3f}")
