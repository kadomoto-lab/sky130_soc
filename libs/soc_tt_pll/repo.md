## Library cell and exported top cell

The layout is the cell `tt_pll` of the library `soc_tt_pll` (decision D4: the library names the design, not the
shuttle slot). Undine's export writes it as the top cell `tt_um_kadomoto_pll` (tile.yaml `top_module`), the name in
`info.yaml`, the GDS, the LEF and `src/project.v`. The GDS has one top cell; the design's own sub-cells are named
`tt_um_kadomoto_pll__<name>` (unique at shuttle merge), PDK cells and PDK PCell variants keep their names. The
written GDS is XOR-checked against the signed-off layout on all 42 layers (`report.json`, check `gds_written`).

## Local precheck and TT's CI

The local precheck does what the template's GitHub actions do: the `gds` job builds `tt_submission/` (GDS, OASIS,
LEF, the Verilog stub, `pdk.json`), the `precheck` job runs `tt-support-tools/precheck/precheck.py --gds
tt_submission/<top>.gds --tech sky130A` against the sky130A the precheck action pins. The tools live under
`TAPEOUT_DEPS` (default `~/tapeout-deps`, set up by `kit/tools/setup_tapeout_deps.sh`: tt-support-tools, the PDK
fetched with ciel, the Python requirements). The repository's `info.yaml` declares `tiles: 2x2`, `analog_pins: 1` and
`uses_vapwr: false`.

The decks and scripts are TT's own at the pinned commit (`kit/tt/pins.env` in the `sky130_soc` project), but
KLayout 0.30.12 and Magic 8.3.678 come from the pinned undine-eda container. These are not the binaries TT's CI
uses: the `precheck` job runs in tt-support-tools' `precheck/default.nix` shell (KLayout from nixpkgs ffa10e26, 0.30.8
or newer; magic-vlsi from nixpkgs cee01fe; `tool-versions.json` lists Magic 8.3.568 / KLayout 0.30.4), and nix is not
available on the build host. A difference would come only from the tools; the GitHub `gds` workflow after pushing is
the authoritative run. See `precheck/results.md` and `precheck/versions.txt`.

## Bundle and repository

Undine's export bundle (`tapeout/tt-sky130-analog/tt_um_kadomoto_pll-*`) holds the same GDS, LEF and `info.yaml`;
this directory adds the template's files, the datasheet (the bundle's `docs/info.md` is Undine's stub) and the layout
picture. `vendor/` attributes the packaged cells in the GDS (`sky130_ana_ip` and `sky130_dig_ip` 0.3.0:
`vendor.json`, `LICENSES.json` / `.md`, each package's licence).

## Before submitting

The datasheet's lock times are post-layout values and slower in the cold than the schematic's 10 us: the supported
reference range is `clk` 6.9 .. 9.5 MHz (10.6 MHz does not lock at ss -40 C). It is pre-silicon only; TT's CI has not
run on it.

## How to submit (not done here)

1. Create a GitHub repository from <https://github.com/TinyTapeout/ttsky-analog-template> ("Use this template"),
   and enable GitHub Actions and GitHub Pages (Settings -> Pages -> Source: GitHub Actions).
2. Copy this directory's contents over the template's files (`info.yaml`, `docs/`, `src/`, `gds/`, `lef/`, the
   workflows are the same). Fill in `discord` in `info.yaml` if you want the Discord role.
3. Push. The `gds` workflow must go green: it publishes `tt_submission`, runs the precheck (the same checks as the
   local run above) and renders the viewer; the `docs` workflow checks `docs/info.md`.
4. Analog projects need an analog slot on the shuttle: buy the tiles and the analog pins on
   <https://app.tinytapeout.com> (2x2 tiles, 1 analog pin), then submit the repository there before the shuttle
   closes. Check the current shuttle's rules for analog designs (pin limits, the 1.8 V template, whether
   `uses_vapwr` is allowed) at <https://tinytapeout.com/specs/analog/>.
5. After submission TT runs its own precheck and the full-chip DRC / LVS; keep the repository unchanged until the
   shuttle closes.
