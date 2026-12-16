# soc_tt_pll: key numbers

Each row names the file in this folder that holds it. Sign-off, export and precheck: 2026-12-07, Undine main
ae4d681. Spec campaigns: phase 2, 2026-12-05 (post-layout: pll_ana extracted mode rc, job 20261205-143723-000a,
glue stand-in Cvco 16f), with P1 smokes at tt 27 C on 2026-12-07 that repeat them.

| number | value | source |
|---|---|---|
| DRC (4 KLayout decks, Magic) / antenna | 0 / 0 violations, fresh | signoff.md |
| KLayout LVS, no waiver | Match, 2682 nets ok, 47 MatchWithWarning | signoff.md, lvs.out.tail |
| Netgen LVS | Circuits match uniquely, 5330 devices, 2709 nets | signoff.md, lvs.out.tail |
| tt_connectivity | 0 errors, 6206 labels, 35 top nets; without `tied` exactly the 14 ties by design | signoff.md |
| TT checks | pass; accepted cellnames (41 names, 21 renamed), tt_metal (14 tied labels), tt_verilog manual | signoff.md |
| TT precheck | 19 / 19, docs check passed | precheck.md |
| tile specs, schematic | 62 / 62 met (132 run x spec rows) | specs-schematic.csv |
| schematic tt 27 C lock (P1 smoke) | ferr -1.922e-05, settle 6.668e-06 s, ripple 0.000303 V, offset 47.23 ps | specs-schematic.csv |
| post-layout tt 27 C lock (phase 2 and P1 smoke) | ferr 9.58e-06, settle 7.47e-06 s, ripple 0.000233 V, offset 125 ps | specs-postlayout.csv |
| post-layout points not met | 23 of the (point, spec) rows, all at -40 C or 10.6 MHz ss / sf, and Kvco ss -40 C | specs-postlayout.csv |
| post-layout frequency lock (0.01 %), tt 27 C, 8.75 MHz | 9.65us | flock-postlayout.txt |
| post-layout frequency lock (0.01 %), worst -40 C, 9.5 MHz | 15.20us (ss) | flock-postlayout.txt |
| schematic frequency lock (0.01 %), 8.75 MHz, worst over tt / ss / ff x 3 temps | 10.95us (ss -40 C) | flock-schematic.txt |

## Post-layout detail

Moved here from the library README (P1). Phase 2 campaign, pll_ana extraction job 20261205-143723-000a (mode rc).

pll_ana is extracted with R and C (VCTRL, VZ, VCP, UP, DN and mid as resistor networks) and
simulated in the tile benches in place of its schematic (`check_specs ... extracted={"soc_tt_pll/pll_ana": <job>}`),
with the glue stand-in's vco load set to the tile's (`conditions={"pll_glue_beh/Cvco.value": ["16f"]}`, from the
tile extraction). Coverage: the lock benches (8.75, 6.9, 9.5, 10.6 MHz) over 5 corners x -40 / 27 / 125 °C, Kvco and
N = 32 over tt / ss / ff x 3 temps, s8 at 125 °C with ua[0] = 1.8 V over 5 corners
(`evidence/soc_tt_pll/specs-postlayout.csv`, `flock-postlayout.txt`). A tt 27 °C lock run on Undine main
with diode_2 itself repeats every value (9.65 µs).

| clk / N, frequency within 0.01 % | tt 27 °C | worst at 27 / 125 °C | worst at -40 °C |
|---|---|---|---|
| 8.75 MHz, N = 16 | 9.65 µs | 11.3 µs (ss 27) | 14.35 µs (sf) |
| 6.9 MHz | 9.9 µs | 10.5 µs | 13.0 µs (sf) |
| 9.5 MHz | 9.65 µs | 11.45 µs (ss 27) | 15.2 µs (ss) |
| 10.6 MHz | 10.25 µs | 12.55 µs (ss 27) | > 20 µs (ss); 15.4 µs otherwise |
| 8.75 MHz, N = 32 (tt / ss / ff) | 14.5 µs | 17.2 µs (ss 27) | 21.45 µs (ss) |

| spec | post-layout worst | status |
|---|---|---|
| s1 / s21 / s23 / s60: ferr at 19.5..20 µs, within 1e-4 | 3.9e-5 (8.75 MHz), 2.0e-5, 3.8e-4 (10.6 MHz ss -40), 2.5e-5 | met except 10.6 MHz ss -40 °C |
| s2: VCTRL settle to 5 mV, <= 10 µs, 8.75 MHz | 9.75 µs (sf -40) | met |
| s22 / s61 / s24: the same at 6.9 / 9.5 / 10.6 MHz | 9.6 / 12.1 (ss -40), 10.1 (sf -40) / 15.5 µs (ss -40), 11.9 (sf -40) | 9.5 and 10.6 MHz miss at -40 °C |
| s46 / s47 / s62 / s48: ferr at 9.5..10 µs within 1e-3 | fails at -40 °C at most corners (up to 1.2e-2, 1.5e-3, 4.3e-2, 4.0e-2) | schematic-only target |
| s3: ripple <= 5 mV | 0.83 mV (ss 125) | met |
| s4: phase offset <= 500 ps | 204 ps (ss -40) | met |
| s8 / s9: T-switch off, ua[0] = 1.8 V, 125 °C, 5 corners | 185 ps (ss) / 3.8e-5 | met |
| s11: Kvco 200..450 MHz/V | tt 27 271, ss -40 **196**, ss 27 228, ff 27 309 | ss -40 °C 2 % under the bound |
| s12..s15 | VCTRL - ua[0] <= 1 mV, UP / DN <= 0.3 mV | met |
| s51 / s53 / s54: N = 32 lock <= 15 µs, ripple, offset | 15.9 µs (ss -40) / 0.47 mV / 218 ps | lock misses at ss -40 °C |

The bias / filter-spread stacks are schematic-only: a substitute cannot reach inside an extracted cell.

**Why the cold lock is slower: acquisition slew, not charge-pump headroom.** At 1.4 V the pump's UP current is 0.9968
of its 0.9 V value at ss -40 °C (0.9973 at sf -40 °C, 0.9814 at ff 125 °C), 13.7 µA at ss -40 °C. The extracted VCO
at ss -40 °C runs 58.0 / 94.5 / 136.5 MHz at 0.7 / 0.9 / 1.1 V, so VCTRL must reach 1.1..1.26 V; charging C1 = 91 pF
that far at about 13 µA takes 8 µs or more. **Decision:** the supported reference range is 6.9..9.5 MHz; 10.6 MHz is
a documented limit; the 10 µs lock / ferr targets are schematic results and the datasheet gives the post-layout lock
times. The 0.2..0.8 mV ripple is the CP's reference feedthrough, not coupling.
