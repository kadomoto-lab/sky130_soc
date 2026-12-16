# soc_cf_mcu timing (2026-12-07, rerun 2026-12-16; Undine main ae4d681)

OpenSTA in the LibreLane 3.0.17 image (pinned by digest in kit/env.py), sky130A 8afc8346a57f, clock 40 ns.
Slack in ns. Rerun on 2026-12-07 with the kit; the phase-2 scripts (scripts/cf_wrapper_sta.sh, cf_sta_macros.sh,
deleted in a720918) gave the same wrapper numbers at every corner. Rerun again on 2026-12-16 at commit 8968a5d
(wrapper_sta.sh 262 s, macro_sta.sh 57 s wall, both exit 0): every line below is the same to the last digit.

## Wrapper, per corner (`kit/caravel/wrapper_sta.sh --run 20261205-161422-0007`)

The wrapper netlist and the SPEF of the corner's RC, both macros as netlists with their own SPEF, the template's
sign-off SDC (0.25 ns clock uncertainty, 5 % early / late derate). in = from the Caravel inputs, out = at the
outputs; `mprj: hold->` = hold into the core, `hold<-` = hold out of it (into the RAM).

```
nom_tt_025C_1v80   setup  15.333 hold   0.256 | in: setup  15.333 hold  16.165 | out: setup  28.329 hold   1.784 | mprj: hold->   1.389 hold<-    0.51 | u_ram: hold->    0.51 hold<-   1.389
nom_tt_025C_1v80 slew/cap violators: 0
nom_ss_100C_1v60   setup   7.799 hold   0.811 | in: setup  16.176 hold  14.124 | out: setup  22.594 hold   4.186 | mprj: hold->   2.832 hold<-   1.322 | u_ram: hold->   1.322 hold<-   2.832
nom_ss_100C_1v60 slew/cap violators: 0
nom_ff_n40C_1v95   setup  14.958 hold   0.044 | in: setup  14.958 hold  17.020 | out: setup  30.634 hold   0.796 | mprj: hold->   0.832 hold<-   0.228 | u_ram: hold->   0.228 hold<-   0.832
nom_ff_n40C_1v95 slew/cap violators: 0
min_tt_025C_1v80   setup  15.307 hold   0.273 | in: setup  15.307 hold  16.241 | out: setup  28.534 hold   1.694 | mprj: hold->   1.332 hold<-   0.515 | u_ram: hold->   0.515 hold<-   1.332
min_tt_025C_1v80 slew/cap violators: 0
min_ss_100C_1v60   setup   8.368 hold   0.810 | in: setup  16.138 hold  14.233 | out: setup  22.919 hold   4.043 | mprj: hold->   2.734 hold<-   1.322 | u_ram: hold->   1.322 hold<-   2.734
min_ss_100C_1v60 slew/cap violators: 0
min_ff_n40C_1v95   setup  14.936 hold   0.056 | in: setup  14.936 hold  17.084 | out: setup  30.788 hold   0.728 | mprj: hold->   0.792 hold<-   0.231 | u_ram: hold->   0.231 hold<-   0.792
min_ff_n40C_1v95 slew/cap violators: 0
max_tt_025C_1v80   setup  15.371 hold   0.223 | in: setup  15.371 hold  16.077 | out: setup  28.103 hold   1.884 | mprj: hold->   1.441 hold<-   0.501 | u_ram: hold->   0.501 hold<-   1.441
max_tt_025C_1v80 slew/cap violators: 0
max_ss_100C_1v60   setup   7.233 hold   0.789 | in: setup  16.232 hold  13.998 | out: setup  22.248 hold   4.337 | mprj: hold->    2.92 hold<-   1.309 | u_ram: hold->   1.309 hold<-    2.92
max_ss_100C_1v60 slew/cap violators: 0
max_ff_n40C_1v95   setup  14.990 hold   0.021 | in: setup  14.990 hold  16.947 | out: setup  30.459 hold   0.874 | mprj: hold->    0.87 hold<-   0.221 | u_ram: hold->   0.221 hold<-    0.87
max_ff_n40C_1v95 slew/cap violators: 0
wrapper_sta: PASS (9/9 corners, worst setup 7.233, worst hold 0.021)
```

LibreLane's own STA of the run (`signoff/user_project_wrapper/sta_summary.rpt` of the exported tree): overall
hold +0.0212 ns, setup +7.2330 ns, 0 hold / setup / max-cap / max-slew violations at all 9 corners.

## Macros before the wrapper (`kit/caravel/macro_sta.sh`)

Core run 20261205-143416-0003 and RAM run 20261205-092116-000d, wired as user_project_wrapper.v wires them, ideal
wrapper wires.

```
nom_ff_n40C_1v95   setup  16.057 hold   0.044 | from la_data_in  18.031 wbs_*  18.899 | mprj: hold->   0.801 hold<-   0.206 | u_ram: hold->   0.206 hold<-   0.801
nom_tt_025C_1v80   setup  15.575 hold   0.256 | from la_data_in  17.181 wbs_*  18.170 | mprj: hold->   1.357 hold<-   0.476 | u_ram: hold->   0.476 hold<-   1.357
nom_ss_100C_1v60   setup   7.799 hold   0.811 | from la_data_in  15.146 wbs_*  16.436 | mprj: hold->   2.774 hold<-   1.256 | u_ram: hold->   1.256 hold<-   2.774
min_ff_n40C_1v95   setup  16.037 hold   0.056 | from la_data_in  18.068 wbs_*  18.928 | mprj: hold->   0.767 hold<-   0.211 | u_ram: hold->   0.211 hold<-   0.767
max_ss_100C_1v60   setup   7.233 hold   0.789 | from la_data_in  15.050 wbs_*  16.362 | mprj: hold->   2.859 hold<-   1.243 | u_ram: hold->   1.243 hold<-   2.859
macro_sta: PASS (5/5 corners, worst setup 7.233, worst hold 0.044)
```

Against the phase-2 `scripts/cf_sta_macros.sh`: the same hold and the same tt / ss setup; setup at ff 0.017 ns
higher (16.057 against 16.040 at nom_ff, 16.037 against 16.021 at min_ff). The kit also times hold into the RAM
(`hold<-` of mprj, +0.206 ns at nom_ff), which the phase-2 script left out ("none"); with the real wrapper wires it is
+0.221 ns at max_ff (wrapper table above).
