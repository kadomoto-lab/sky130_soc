# soc_tt_bgr TT precheck (P3b stage 3, 2026-12-16)

`python -m kit.tt libs/soc_tt_bgr/tile.yaml finish` ran `precheck` on `tapeout/tt_um_kadomoto_bgr/` (built by
`kit.tt repo` from the export `tt_um_kadomoto_bgr-20261216-193839` of the applied design, commit b3b724f: cs-f8b892,
the MR_licon.SP.6 fix, applied). 2026-12-16 19:39, exit 0, "precheck: passed". Results: the repository's
`precheck/results.md`, `results.xml` (19 test cases, 0 failures), `check-docs.log`, `versions.txt`.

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

KLayout FEOL passes because of the fix: the first finish (2026-12-16 16:49, export `-164923`, layout of cs-2a2147
alone) failed it with 467 x `MR_licon.SP.6_overlap` ("licon and psdm must not overlap"): 462 in bgr_core (ana_bgr's
psdm boxes over two pfet gate-contact rows) and 40 contacts in ana_vbuf (5 reported per cell in deep mode), 18 / 19.
Undine's sign-off deck (sky130A 8afc8346) has no MR_licon.SP.6, so the suite passed them (kit/tt/README.md, "Passes
Undine, fails TT"). The fix and why it is electrically neutral: summary.md.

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
