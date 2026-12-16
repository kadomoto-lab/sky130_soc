# soc_tt_pll TT precheck (P1, 2026-12-07)

`python -m kit.tt libs/soc_tt_pll/tile.yaml precheck` on `tapeout/tt_um_kadomoto_pll/` (built by `kit.tt repo` from
the Undine #51 export `tt_um_kadomoto_pll-20261207-202710`, Undine main ae4d681; rerun after the P1 review fixes,
20:27). Exit 0. The earlier P1 run (bundle `-200024`, geometrically identical GDS) gave the same 19 / 19.

| Check | Result |
|-----------|--------|
| Magic DRC | pass |
| Magic LEF read | pass |
| KLayout FEOL | pass |
| KLayout BEOL | pass |
| KLayout offgrid | pass |
| KLayout pin label overlapping drawing | pass |
| KLayout zero area | pass |
| KLayout Checks | pass |
| Pin check | pass |
| Boundary check | pass |
| Power pin check | pass |
| Layer check | pass |
| Cell name check | pass |
| urpm/nwell check | pass |
| hvtp/nwell check | pass |
| lvtn/nwell check | pass |
| Special CL check | pass |
| Analog pin check | pass |
| Verilog syntax check | pass |

19 / 19 pass. Documentation check (`check-docs.log`): "Documentation check passed successfully."

Tools (`precheck/versions.txt`):

```
tt-support-tools 53ac72e47ea11d042505263ca35e0a7683d12a86
sky130A 0536d02d875c8f67dd7cca3902ac457e62f20005
image ghcr.io/kadomoto-lab/undine-eda@sha256:58000f0f9c32c3ac8529d3aa809f2a2eba7981c860cc9d0512c4f345503dfed6
KLayout 0.30.12
Magic 8.3.678
```

The KLayout and Magic are the image's, not the ones TT's CI runs (tt-support-tools precheck/tool-versions.json:
KLayout 0.30.4, Magic 8.3.568). The decks and scripts are TT's own at the commit above; the GitHub `gds` /
`precheck` runs are the authoritative result.
