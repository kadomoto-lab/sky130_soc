/* periph.c: peripheral test firmware of cf_rv32_mcu (cf_mcu_core), for the
 * system test tb_cf_mcu_periph (kit/fw/build.py builds it next to main.c).
 * It covers what main.c leaves out, through the real pads of the pin map:
 *   1. SPI (io[10] sclk, io[11] mosi, io[12] miso, io[13] cs0, io[14] cs1):
 *      mode 0, 8 bit, SCLK = f_clk / 4; 0xA5 on cs0 and 0x3C on cs1. The
 *      board of the testbench returns MISO = ~MOSI, so RX must be 0x5A / 0xC3;
 *   2. I2C (io[15] scl, io[16] sda, open drain): a dig_i2c_slave at 0x50 on
 *      the board; writes 0xC3 to its register 0x05, reads it back with a
 *      repeated start, and expects a NACK from the absent address 0x22;
 *   3. reports in MBOX_OUT (0x600D_0002 = pass, 0xBAD1_00ee = error bits ee,
 *      user_irq[0]) and on the UART ("ok\n" / "FAIL\n");
 *   4. watchdog: LOAD 2000 clk, EN + RST_EN, one kick, then no more kicks.
 *      The watchdog reset restarts the CPU (crt0 clears .bss again); on that
 *      boot WDT STATUS.TIMEOUT is set (the watchdog is on the power-on
 *      reset), so the firmware stops the watchdog, clears TIMEOUT, writes
 *      0x0D06_0001 to MBOX_OUT and prints "wdt\n". The management side sees
 *      user_irq[1] and STATUS.WDT_SEEN (cf_mcu_wb). */
#include "soc.h"

#define I2C_DEV    0x50u
#define I2C_ABSENT 0x22u

static void putc_(char c)
{
  while (UART_STATUS & UART_ST_TX_FULL) ;
  UART_DATA = (uint8_t)c;
}

static void puts_(const char *s)
{
  while (*s) putc_(*s++);
}

static void uart_drain(void)
{
  while (!(UART_STATUS & UART_ST_TX_IDLE)) ;
}

static uint32_t spi_xfer(uint32_t cs, uint32_t b)
{
  SPI_CS = cs;
  SPI_TXDATA = b;
  while (SPI_STATUS & SPI_ST_BUSY) ;
  SPI_CS = 0;
  return SPI_RXDATA;
}

/* one I2C command; returns STATUS once DONE (a CMD write clears DONE) */
static uint32_t i2c(uint32_t cmd, uint32_t d)
{
  uint32_t st;
  I2C_TXDATA = d;
  I2C_CMD = cmd;
  while (!((st = I2C_STATUS) & I2C_ST_DONE)) ;
  return st;
}

/* mtvec target (crt0): no interrupt is enabled in this program */
void __attribute__((interrupt("machine"))) trap_handler(void)
{
  IRQ_ENABLE = 0;
}

int main(void)
{
  if (WDT_STATUS & WDT_ST_TIMEOUT) {          /* boot after the watchdog reset */
    WDT_CTRL = 0;
    WDT_STATUS = WDT_ST_TIMEOUT;
    UART_BAUDDIV = UART_DIV_FOR(F_CLK_HZ, BAUD);
    UART_CTRL = 3;
    SYS_MBOX_OUT = 0x0D060001u;
    puts_("wdt\n");
    uart_drain();
    for (;;) ;
  }

  uint32_t err = 0;
  UART_BAUDDIV = UART_DIV_FOR(F_CLK_HZ, BAUD);
  UART_CTRL = 3;

  /* SPI, mode 0, MSB first, 8 bit, SCLK = f_clk / 4 */
  SPI_DIV = 1;
  SPI_CTRL = SPI_CTRL_LEN8;
  if (spi_xfer(1, 0xA5) != 0x5A) err |= 1;
  if (spi_xfer(2, 0x3C) != 0xC3) err |= 2;

  /* I2C, f_SCL = f_clk / 40 */
  I2C_PRESCALE = 9;
  I2C_CTRL = I2C_CTRL_EN;
  uint32_t nack = i2c(I2C_CMD_STA | I2C_CMD_WR, I2C_DEV << 1);
  nack |= i2c(I2C_CMD_WR, 0x05);
  nack |= i2c(I2C_CMD_WR | I2C_CMD_STO, 0xC3);
  nack |= i2c(I2C_CMD_STA | I2C_CMD_WR, I2C_DEV << 1);
  nack |= i2c(I2C_CMD_WR, 0x05);
  nack |= i2c(I2C_CMD_STA | I2C_CMD_WR, (I2C_DEV << 1) | 1);
  if (nack & I2C_ST_RX_NACK) err |= 4;
  i2c(I2C_CMD_RD | I2C_CMD_NACK | I2C_CMD_STO, 0);
  if ((I2C_RXDATA & 0xFF) != 0xC3) err |= 8;
  if (!(i2c(I2C_CMD_STA | I2C_CMD_WR | I2C_CMD_STO, I2C_ABSENT << 1) & I2C_ST_RX_NACK)) err |= 16;

  SYS_MBOX_OUT = err ? (0xBAD10000u | err) : 0x600D0002u;
  puts_(err ? "FAIL\n" : "ok\n");
  uart_drain();

  /* watchdog: expire and reset the CPU */
  WDT_LOAD = 2000;
  WDT_CTRL = WDT_CTRL_EN | WDT_CTRL_RST_EN;
  WDT_KICK = WDT_KICK_KEY;
  for (;;) ;
}
