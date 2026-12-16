# evidence/

The results behind every number the READMEs state, kept in the repository because a clone (and the Undine image)
has no `runs/` and no `tapeout/`. Each file is a small text extract of an Undine job or a tool run, copied here by
the example's track when the result is final. Job ids may appear only here, in `docs/history/` and in
`investigations/` (decision D6); `python3 -m kit.tools.prepublish --only paths` lists every other file that has
them.

```
evidence/
├── README.md                this file
└── <lib>/                   one folder per library (soc_tt_sar, soc_tt_pll, soc_cf_mcu, and a derived design's)
    ├── summary.md           the key numbers the top README cites, one table, each row naming its source file below
    ├── signoff.md           Undine sign-off suite per entry (DRC / LVS / antenna / TT checks), accepted findings
    ├── lvs.out.tail         the end of the LVS report (Netgen "Circuits match uniquely" or KLayout's verdict)
    ├── precheck.md          TT precheck results.md (19 checks) or cf-precheck's summary (16 checks) and the tools used
    ├── sta.md               setup / hold / slew / cap per corner (hardened macros, the Caravel wrapper)
    ├── specs-schematic.csv  check_specs per spec x corner (schematic)
    ├── specs-postlayout.csv check_specs per spec x corner (post-layout: extraction mode, corners run)
    ├── sim/*.log            short logs of RTL / gate-level / Caravel simulations (pass lines, transcripts)
    └── derive-proof.json    the template proof of section 6 of the plan (V1, V1b, V2, V3), written by the kit
```

The file names above are the convention; a track may add files, and the top README links whichever file holds a
number.

Commit hashes of this repository in these records are from the unpublished development history, squashed into the
first public commit: see [docs/history/README.md](../docs/history/README.md#commit-hashes).

Rules:

- **One source per number.** A number in `README.md` or `README.ja.md` sits on a line that links the evidence file
  it comes from, and that file contains the number as written. `python3 -m kit.tools.prepublish --only readme`
  checks both, and fails on any `TODO(evidence)` marker left in the READMEs.
- **Extracts, not dumps.** Keep each file small (a summary table, the tail of a log); the full job folder stays in
  `runs/`, which is not shipped. Say in each file which job (id, date, Undine commit) it came from.
- **No local paths, host names or personal data**: replace `$HOME`-based paths by paths relative to the
  repository or to `TAPEOUT_DEPS`. `prepublish` checks this folder like every other.
- **Refresh, do not accumulate.** When a result is rerun, replace the file; the change is in git, and the story of
  why belongs to `docs/history/<lib>.md`.

Each `evidence/<lib>/` belongs to its library: whoever changes the library's results updates its folder in the same
commit.
