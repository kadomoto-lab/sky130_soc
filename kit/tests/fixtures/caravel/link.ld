/* cf_rv32_mcu (cf_mcu_core): 1 KiB RAM at 0x0 (dig_ram_sp 256 x 32) holds
 * code, read-only data, .bss and the stack (top of RAM). The management core
 * loads the image through the Wishbone RAM window, so initialized .data is
 * loaded with it, but a watchdog reset does not reload it: keep mutable
 * globals zero-initialized (.bss, cleared by crt0 on every reset). */
OUTPUT_ARCH(riscv)
ENTRY(_start)
MEMORY { RAM (rwx) : ORIGIN = 0x00000000, LENGTH = 1K }
SECTIONS {
  .text : { *(.text.init) *(.text*) } > RAM
  .rodata : { *(.rodata*) *(.srodata*) } > RAM
  .data : { *(.data*) *(.sdata*) } > RAM
  . = ALIGN(4);
  _bss_start = .;
  .bss : { *(.bss*) *(.sbss*) *(COMMON) } > RAM
  . = ALIGN(4);
  _bss_end = .;
  _stack_top = ORIGIN(RAM) + LENGTH(RAM);
  ASSERT(_bss_end <= _stack_top - 128, "program + bss leave less than 128 B of stack")
}
