# soc_tt_sar: Tiny Tapeout precheck, local

Source: `python -m kit.tt libs/soc_tt_sar/tile.yaml finish --changeset cs-ea795a` (its `precheck` step, then
`kit.tt ... repo` and `precheck` again after the final `libs/soc_tt_sar/repo.md`) on 2026-12-14, on the repository
the kit built from bundle tt_um_kadomoto_sar8-20261214-190311 (signoff.md, "Export"). Exit 0, failing rows 0,
`INFO: Precheck passed for .../tt_submission/tt_um_kadomoto_sar8.gds`. The docs check (`tt_tool.py --check-docs`):
`Documentation check passed successfully.` results.md and versions.txt are identical to the phase-2 run's
(`scripts/build_tt_sar8.py --steps precheck` on 2026-12-07, bundle tt_um_kadomoto_sar8-20261207-233718).

## results.md

| Check | Result |
|-----------|--------|
| Magic DRC | ✅ |
| Magic LEF read | ✅ |
| KLayout FEOL | ✅ |
| KLayout BEOL | ✅ |
| KLayout offgrid | ✅ |
| KLayout pin label overlapping drawing | ✅ |
| KLayout zero area | ✅ |
| KLayout Checks | ✅ |
| Pin check | ✅ |
| Boundary check | ✅ |
| Power pin check | ✅ |
| Layer check | ✅ |
| Cell name check | ✅ |
| urpm/nwell check | ✅ |
| hvtp/nwell check | ✅ |
| lvtn/nwell check | ✅ |
| Special CL check | ✅ |
| Analog pin check | ✅ |
| Verilog syntax check | ✅ |

## versions.txt

```
tt-support-tools 53ac72e47ea11d042505263ca35e0a7683d12a86
sky130A 0536d02d875c8f67dd7cca3902ac457e62f20005
image ghcr.io/kadomoto-lab/undine-eda@sha256:58000f0f9c32c3ac8529d3aa809f2a2eba7981c860cc9d0512c4f345503dfed6
KLayout 0.30.12
8.3.678
NOTE: the KLayout and Magic above are the image's, not the ones TT's CI runs. The 'precheck' job
(tt-gds-action/precheck) enters tt-support-tools' precheck/default.nix (precheck/tool-versions.json: {"klayout":"0.30.4","magic":"8.3.568"}).
The decks and scripts are TT's own at the commit above; the GitHub 'gds' / 'precheck' runs are the authoritative result.
```
