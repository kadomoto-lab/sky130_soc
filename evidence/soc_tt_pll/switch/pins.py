# B3: the PLL's kit pins bench after K-1 (tt 27 C, schematic): do its measures evaluate?
import json, sys, time
from kit import env
r = env.call("run_simulation", lib="soc_tt_pll", cell="tb_tt_pll_kit_pins", corner="tt", temp=27, wait_s=1, time_limit_s=14400)
j = r.get("job") or r.get("id")
print("job", j, flush=True)
st = env.wait_job(j, poll_s=30)
print("state", st.get("state"), st.get("seconds"), flush=True)
r = env.call("run_simulation", lib="soc_tt_pll", cell="tb_tt_pll_kit_pins", job=j)
json.dump({"job": j, "state": st.get("state"), "result": r}, open(sys.argv[1], "w"), indent=1)
print(json.dumps({k: r.get(k) for k in ("measurements", "measurement_errors", "errors") if k in r})[:1500], flush=True)
