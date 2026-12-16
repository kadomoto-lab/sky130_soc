"""kit: the template kit of sky130_soc (plan 05-templates.md, sections 1-2).

What the example libraries share, with no design names in it and no import from libs/ (kit/tests/test_imports.py):

    kit.env        where Undine, the project and the tape-out dependencies are; call() one Undine tool;
                   changesets and jobs; doctor_checks()
    kit.owners     one owner per file (D8): kit-owned generated files are hash-guarded, design-owned ones seeded once
    kit.intentlib  spec(), item(), write_intent(), corner sets for .intent.yaml files
    kit.schgen     the one writer of kit-owned schematics (benches, a blank top)
    kit.gatesch    the gate-level schematic of a hardened macro from LibreLane's netlist
    kit.derive     fork chores: --project, doctor, new-tile, new-soc, drop
    kit.tt         TT analog tile steps (feasibility, gen, sim-plan, prepare, finish, ...)
    kit.caravel    generic Caravel scripts and pads.yaml copies

Runs in Undine's Python environment (pixi), see kit/README.md. Python standard library and PyYAML only, besides the
`undine` package of that environment, which the modules import only where they need it.
"""
