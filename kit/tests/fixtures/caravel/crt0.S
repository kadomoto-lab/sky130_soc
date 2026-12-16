/* crt0.S: reset entry of the cf_rv32_mcu firmware (cf_mcu_core, reset PC 0x0).
 * Derived from sky130_ip scripts/soc_fw/crt0.S; the 1 KiB RAM has no room for
 * its 16-register trap frame, so mtvec points straight at trap_handler, a C
 * function with __attribute__((interrupt)) that saves only what it uses. */
  .section .text.init
  .globl _start
_start:
  la    sp, _stack_top
  la    t0, trap_handler        /* mtvec direct mode */
  csrw  mtvec, t0
  la    t0, _bss_start          /* zero .bss (also after a watchdog reset) */
  la    t1, _bss_end
1:
  bgeu  t0, t1, 2f
  sw    zero, 0(t0)
  addi  t0, t0, 4
  j     1b
2:
  call  main
3:
  j     3b
