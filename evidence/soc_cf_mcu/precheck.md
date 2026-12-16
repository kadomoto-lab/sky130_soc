# soc_cf_mcu: cf-precheck of the #53 tree (rerun 2026-12-16)

`kit/caravel/precheck.sh` on `tapeout/chipfoundry-caravel/user_project_wrapper-20261216-205219/caravel_user_project`
(the #53 export of 2026-12-16, `tree.md`; byte-identical to the 2026-12-07 tree apart from the GDS timestamps):
cf-precheck 1.4.0 installed from the local checkout into ChipFoundry's `mpw_precheck` image pinned by digest
(`sha256:14e87a52...0841`), golden Caravel of the image, KLayout 0.29.12, Magic 8.3.471, Netgen 1.5.272. Nothing is
uploaded (`cf precheck` of chipfoundry-cli is not used). Project commit 8968a5d, Undine main ae4d681.

## Full run: `-- --magic-drc`, PDK Open PDKs 3e0e31dc (the template's OPEN_PDKS_COMMIT)

20:52:58 to 21:15:38, 1361 s wall, exit 0.

| Check | Result (s) | Check | Result (s) |
|---|---|---|---|
| Top Cell | PASS (1.0) | Klayout Pin Label | PASS (11.1) |
| GPIO Defines | PASS (0.4) | Klayout ZeroArea | PASS (4.4) |
| XOR | PASS (35.7) | Spike Check | PASS (4.9) |
| Magic DRC | PASS (636.4) | Illegal Cellname | PASS (1.1) |
| Klayout FEOL | PASS (75.1) | OpenRAM SRAM | PASS (0.9) |
| Klayout BEOL | PASS (232.4) | LVS | PASS (278.2) |
| Klayout Offgrid | PASS (48.0) | OEB | PASS (4.4) |
| Klayout Metal Density | PASS (22.9) | ROM Image | PASS (0.9) |

**16 / 16 PASS** on the first run. OEB (CVC) warns only "GPIO 15 / 16: Warning: user output fixed at vssd*"
(open-drain I2C, by design; the same warning as in phase 2).

**Klayout FEOL.** On 2026-12-07 KLayout crashed twice in this check (signal 11, after the rules had run, no edge pair
reported) and passed on the third run; the same deck run directly in the image gave 0 items on this GDS. The crash
was KLayout's, not the layout's. This time it passed on the first run (0 items).

## LVS with the template's LVS PDK: `--lvs`, Open PDKs 6d4d1178 (OPEN_PDKS_COMMIT_LVS)

21:15:38 to 21:21:26, 347 s wall, exit 0. **PASS, "Final result: Circuits match uniquely."** (344 s, hierarchical,
against `verilog/gl`; the report is the 2026-12-07 one line for line apart from its time stamps). Unlike the suite's
run-netlist LVS it keeps the physical cells: the antenna diodes are compared in every cell, 345
`SB_sky130_fd_sc_hd__diode_2` in cf_mcu_core (merged 331), 272 `KW_..._diode_2` in cf_mcu_ram (249) and 116
`sky130_fd_sc_hd__diode_2` in the wrapper (112), and the decaps.

The full run's LVS (precheck PDK 3e0e31dc) also passed.

**Where the 16 / 16 record is.** In `precheck_results/16_DEC_2026___11_53_00/logs/` of the tree. The tree's
`.cf/project.json` holds only the `--lvs` run (lvs pass, magic_drc skip, 12:21:25Z): `precheck.sh --lvs` hard-linked
the whole tree, `.cf/` included, and cf-precheck rewrites `.cf/project.json` in place, so the `--lvs` run overwrote
the full run's record. No file `report.json` lists changed. `precheck.sh` now copies `.cf/` instead of linking it.
A second `--lvs` run with the fixed script (21:32 to 21:38, 352 s wall, exit 0) passed again (349.6 s), its
`lvs.report` identical to the 2026-12-07 one, and left the tree's `.cf/project.json` unchanged. That run replaced the
`.lvs` copy, so the first `--lvs` run's `precheck_results` are gone; its console output and the table above remain.
