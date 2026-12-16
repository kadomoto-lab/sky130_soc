/* main.c: bring-up / self-test firmware of cf_rv32_mcu (cf_mcu_core).
 *
 * Loaded by the Caravel management core into the 1 KiB RAM through the
 * Wishbone RAM window (caravel_dv), started with CTRL.RUN = 1. It
 *   1. prints "hello\n" on the UART (io[8], 8N1, BAUD at F_CLK_HZ);
 *   2. GPIO: drives 0xA5 on gpio[7:0] (io[21..28]) and reads it back on
 *      gpio[15:8] (io[29..36], looped back outside the chip), drives
 *      0xC0DE on gpio_out[31:16] (la_data_out[127:112]) and reads gpio_in
 *      [31:16] (la_data_in[47:32], set by the management core);
 *   3. CFG: writes 12 bytes (pattern (i * 0x11) ^ 0xA5) -> la_data_out[95:0],
 *      reads them back; reads the 4 STAT bytes (la_data_in[31:0]);
 *   4. timer: 3 compare interrupts (CMP 399, auto reload), then PWM0 at
 *      period 10, duty 3 on io[17];
 *   5. mailbox: writes 0x600D_xxxx (xxxx = gpio_in[31:16]) or 0xBAD0_00ee
 *      (ee = error bits) to MBOX_OUT, which raises user_irq[0]; waits for the
 *      management core's MBOX_IN word, answers with the STAT word in MBOX_OUT
 *      (user_irq[0] again) and prints "mb=<word>\n";
 *   6. prints "ok\n" or "FAIL\n", and shows 0x3C on gpio[7:0] (done marker).
 * The RAM is 1 KiB: keep it small (see kit/fw/build.py's size report). */
#include "soc.h"

#define GPIO_TEST     0xA5u
#define GPIO_HI_OUT   0xC0DEu
#define CFG_PATTERN(i) ((((i) * 0x11u) ^ 0xA5u) & 0xFFu)
#define DONE_MARK     0x3Cu

static volatile uint32_t ticks;

static void putc_(char c)
{
  while (UART_STATUS & UART_ST_TX_FULL) ;
  UART_DATA = (uint8_t)c;
}

static void puts_(const char *s)
{
  while (*s) putc_(*s++);
}

static void puthex(uint32_t v)
{
  for (int i = 28; i >= 0; i -= 4) {
    uint32_t d = (v >> i) & 0xF;
    putc_(d < 10 ? '0' + d : 'a' + d - 10);
  }
}

/* mtvec (crt0): only the timer interrupt is enabled (IRQ_ENABLE); an
 * exception is not expected and returns to the faulting instruction */
void __attribute__((interrupt("machine"))) trap_handler(void)
{
  uint32_t p = IRQ_PENDING;
  if (p & (1u << IRQ_TIMER)) { TIMER_STATUS = 1; ticks++; }
  if (p & ~(1u << IRQ_TIMER)) IRQ_ENABLE &= ~p;   /* not expected: mask it */
}

int main(void)
{
  uint32_t err = 0;

  UART_BAUDDIV = UART_DIV_FOR(F_CLK_HZ, BAUD);
  UART_CTRL = 3;
  puts_("hello\n");

  /* GPIO */
  GPIO_OE = 0xFFFF00FFu;
  GPIO_OUT = (GPIO_HI_OUT << 16) | GPIO_TEST;
  uint32_t in = GPIO_IN;     /* the APB read itself waits out gpio_in's 2-FF sync */
  if (((in >> 8) & 0xFF) != GPIO_TEST) err |= 1;

  /* CFG -> LA, STAT <- LA */
  for (uint32_t i = 0; i < CFG_NREG; i++) CFG_REG(i) = CFG_PATTERN(i);
  for (uint32_t i = 0; i < CFG_NREG; i++)
    if (CFG_REG(i) != CFG_PATTERN(i)) err |= 2;
  uint32_t st = 0;
  for (int j = 3; j >= 0; j--) st = (st << 8) | (STAT_REG(j) & 0xFF);

  /* timer interrupts, then PWM */
  IRQ_ENABLE = 1u << IRQ_TIMER;
  TIMER_PRESCALE = 0;
  TIMER_CMP = 399;
  TIMER_CTRL = TIMER_CTRL_EN | TIMER_CTRL_AR | TIMER_CTRL_IRQ_EN | TIMER_CTRL_CLR;
  csr_set(mie, MIE_MEIE);
  csr_set(mstatus, MSTATUS_MIE);
  for (uint32_t n = 0; ticks < 3; n++)
    if (n > 100000) { err |= 4; break; }
  csr_clear(mstatus, MSTATUS_MIE);
  TIMER_PWM_PERIOD = 9;
  TIMER_PWM_DUTY(0) = 3;
  TIMER_PWM_EN = 1;
  TIMER_CTRL = TIMER_CTRL_EN | TIMER_CTRL_AR;

  /* mailbox */
  SYS_MBOX_OUT = err ? (0xBAD00000u | err) : (0x600D0000u | (in >> 16));
  while (!(SYS_STATUS & SYS_ST_IN_PENDING)) ;
  uint32_t mb = SYS_MBOX_IN;
  SYS_STATUS = SYS_ST_IN_PENDING;
  SYS_MBOX_OUT = st;         /* second message: the STAT word */
  puts_("mb="); puthex(mb); putc_('\n');
  puts_(err ? "FAIL\n" : "ok\n");
  while (!(UART_STATUS & UART_ST_TX_IDLE)) ;
  GPIO_OUT = (GPIO_HI_OUT << 16) | DONE_MARK;
  for (;;) ;
}
