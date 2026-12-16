# {{lib}}

{{title}}: a Tiny Tapeout {{tiles}} analog tile, top module `{{top_module}}`, cell `{{cell}}`, started blank
(`python -m kit.derive new-tile {{lib}} --blank`). Design-owned from now on.

| File | What | Owner |
|---|---|---|
| `tile.yaml` | names, pins, info, blocks, macros, ties, sign-off allows, simulation settings | you |
| `assemble.py` | the layout as literal tool calls (frame with the input labels, the ua[0] antenna diode, placement, routes, tie row) | you |
| `info.md` | the datasheet; its pin table is a kit block (`kit.tt ... docs`) | you (table: the kit) |

Steps (kit/tt/README.md):

    python -m kit.tt libs/{{lib}}/tile.yaml feasibility
    python -m kit.tt libs/{{lib}}/tile.yaml gen
    python -m kit.tt libs/{{lib}}/tile.yaml prepare      # -> "changeset N open: review and apply"
    # apply it in Undine (Changesets), then
    python -m kit.tt libs/{{lib}}/tile.yaml finish       # sign-off, export, tapeout/{{top_module}}/, precheck
