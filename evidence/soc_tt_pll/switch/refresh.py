# B3: post-layout tt 27 C refresh (decision 5a) on the real soc_tt_pll/tt_pll: exactly sim-plan pass 3's
# lvs / netgen-lvs / extract_parasitics calls, then check_specs s1..s5, s46 fresh; waits on job ids, collects once.
import json, time, sys
from kit import env
t0 = time.time()
def log(*a):
    print(f"[{time.strftime('%H:%M:%S')} +{(time.time()-t0)/60:.1f}m]", *a, flush=True)
L, C = "soc_tt_pll", "pll_ana"
out = {"lvs": {}}
for route in ("lvs", "netgen-lvs"):
    st = env.http("POST", route, {"lib": L, "cell": C})
    jid = st["id"]
    st = env.wait_job(jid, poll_s=10)
    out["lvs"][route] = {"job": jid, "state": st.get("state"),
                         **{k: st.get(k) for k in ("result", "passed", "match", "summary") if k in st}}
    log(route, jid, st.get("state"), json.dumps(out["lvs"][route])[:400])
NETS = ["VCTRL", "VZ", "VCP", "UP", "DN", "MID"]
ex = env.call("extract_parasitics", lib=L, cell=C, mode="rc", res_nets=NETS)
job = ex.get("job")
st = env.wait_job(job, poll_s=15)
out["extract"] = {"job": job, "state": st.get("state"), "call": ex}
log("extract rc res_nets:", job, st.get("state"))
ids = ["s1", "s2", "s3", "s4", "s5", "s46"]
args = dict(lib=L, cell="tt_pll", ids=ids, corners=["tt"], temps=[27], extracted=[f"{L}/{C}"],
            conditions={"pll_glue_beh/Cvco.value": ["16f"]}, time_limit_s=7200)
r = env.call("check_specs", **dict(args, fresh=True))
out["start"] = r
log("start", r.get("met"), r.get("runs"), r.get("pending_jobs"))
json.dump(out, open(sys.argv[1], "w"), indent=1)
jobs = r.get("pending_jobs") or []
states = {}
for j in jobs:
    s = env.wait_job(j, poll_s=60)
    states[j] = s.get("state")
    log(j, s.get("state"), s.get("seconds"), s.get("error"), json.dumps(s.get("extracted")))
out["jobs"] = states
if jobs and all(v == "done" for v in states.values()):
    r = env.call("check_specs", **args)          # every run done: this only collects
    log("collect", r.get("met"), r.get("runs"), r.get("pending"))
else:
    log("NOT collecting (a run did not finish, or none started)", states)
out["result"] = r
json.dump(out, open(sys.argv[1], "w"), indent=1)
for s in r.get("specs", []):
    print(s["id"], s.get("measure"), s.get("status"), json.dumps({k: s.get(k) for k in ("value", "worst", "results", "why")})[:500], flush=True)
