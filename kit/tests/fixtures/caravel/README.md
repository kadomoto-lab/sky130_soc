# kit/tests/fixtures/caravel

Frozen copies of soc_cf_mcu's files at sky130_soc cc8c2cf (before the kit), the goldens of the V0 Caravel tests
(kit/tests/test_caravel_*.py): user_defines.v, cf_mcu_loader.c, tb_cf_mcu_soc.sv.in, cf_mcu_iomux.sv,
user_project_wrapper.v, cf_mcu_core.sv, cf_mcu_core_{signoff,pnr}.sdc (and cf_mcu_core_extra.sdc: the design part of
the signoff SDC, from its "the RAM macro" block on), cf_mcu_core.pin_order.cfg, dig_ram_sp.pin_order.cfg, link.ld,
crt0.S. `broken_*` are the same files with one deliberate error each, for check_pads. `mini.def` is a hand-written
DEF with a few pins. No file of the Caravel template is copied here: the tests that need its DEF or signoff.sdc read
them from $TAPEOUT_DEPS/caravel_user_project and are skipped without it.
