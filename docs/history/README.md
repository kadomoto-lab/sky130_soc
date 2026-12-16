# docs/history/

How the three examples got to where they are. The library READMEs describe the current design and its results;
everything about the way there is here: status paragraphs of earlier phases, review findings and how they were
fixed, trials that were dropped, job-id lists, the stories behind a spec change.

| File | Library |
|---|---|
| [soc_tt_sar.md](soc_tt_sar.md) | example A, `tt_um_kadomoto_sar8` (8-bit SAR ADC, TT 1x2 analog tile) |
| [soc_tt_pll.md](soc_tt_pll.md) | example B, `tt_um_kadomoto_pll` (integer-N PLL, TT 2x2 analog tile) |
| [soc_cf_mcu.md](soc_cf_mcu.md) | example C, `cf_rv32_mcu` (RV32I microcontroller in the Caravel user area) |

## Commit hashes

Commit hashes of this repository cited in `docs/history/`, `evidence/` and a few library READMEs and comments
(for example "proved on commit 8968a5d", "applied as b3b724f") are from the development history before
publication (2026-12-04 to 2026-12-17). That history was squashed into this repository's first public commit, whose
tree equals its last commit, and is not published; the changeset ids (`cs-xxxxxx`) name changesets of that history.
The records are kept as they were written. `libs/` and `flows/` in the first public commit are byte-identical to
those at the last proofs (8968a5d for soc_cf_mcu, b3b724f for soc_tt_bgr). Hashes of other repositories (Undine,
sky130_ip, open_pdks, the TT and Caravel templates) resolve in those repositories.

## Two kinds of history

- **`docs/history/*.md`** (this folder): written by people and agents, in prose, per library. Job ids
  (`YYYYMMDD-HHMMSS-xxxx`) appear here, in `evidence/` and in `investigations/` only (decision D6); they name Undine job folders under `runs/`, which a
  clone does not have, so they are references for the record, not links.
- **`history/<lib>.jsonl`** (top level): Undine's operation log, one JSON line per schematic or layout edit (who:
  `actor` user or agent, what: `op` and `args`, why: `reason`, in which changeset, and the effect). Undine writes it,
  merges it with its own git merge driver (`.gitattributes`), and its UI shows it per cell. These logs are kept in
  the public repository after a content review (next section); `kit/derive.py --project NAME --fresh` drops
  them for a new design that wants to start without them.

## Reviewing history/*.jsonl before publishing

`python3 -m kit.tools.prepublish --only history` scans every string of every JSON line for secrets (API keys,
tokens, private keys, credentials), host names (private IPv4 addresses, the machine's own name, and any names given
in `PREPUBLISH_HOSTS`), and personal data (e-mail addresses, absolute home-directory paths, names given in
`PREPUBLISH_NAMES`). It reports each distinct match with its count and the JSON line numbers (with `seq` and `op`),
and `--out FILE.tsv` lists every line. It never edits a log: an operation log is append-only, and rewriting it
would break the cells' history and the merge driver. If a finding has to go, the choice is between keeping it
(harmless, for example a path of the machine the design was made on) and publishing without the logs
(`--fresh`), decided by the maintainer.
