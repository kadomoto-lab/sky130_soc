/* crt0.S: reset entry of a dig_cpu_rv32i program loaded into RAM at 0x0 (reset PC 0x0) by the management core.
 * kit/fw (template): mtvec points straight at trap_handler, a C function with __attribute__((interrupt)) that saves
 * only what it uses (a 1 KiB RAM has no room for a full trap frame). .bss is cleared on every reset, also after a
 * watchdog reset, which does not reload the image. */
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
