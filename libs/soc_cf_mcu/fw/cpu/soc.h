/* soc.h: memory map and register definitions of cf_rv32_mcu (cf_mcu_core,
 * library soc_cf_mcu). Derived from sky130_ip scripts/soc_fw/soc.h
 * (dig_soc_top): RAM 1 KiB at 0x0000_0000 (code + data + stack); APB
 * peripherals at 0x4000_0000 + n * 0x1000; SYS (mailbox, cf_mcu_wb) at
 * 0x4000_8000. All peripheral registers are 32-bit: use 32-bit accesses only
 * (APB3, no byte strobes). */
#ifndef SOC_H
#define SOC_H
#include <stdint.h>

#define REG32(a)        (*(volatile uint32_t *)(a))

#define RAM_BASE        0x00000000u
#define RAM_SIZE        0x00000400u
#define APB_BASE        0x40000000u
#define UART_BASE       (APB_BASE + 0x0000u)
#define GPIO_BASE       (APB_BASE + 0x1000u)
#define SPI_BASE        (APB_BASE + 0x2000u)
#define I2C_BASE        (APB_BASE + 0x3000u)
#define TIMER_BASE      (APB_BASE + 0x4000u)
#define WDT_BASE        (APB_BASE + 0x5000u)
#define CFG_BASE        (APB_BASE + 0x6000u)
#define IRQCTL_BASE     (APB_BASE + 0x7000u)
#define SYS_BASE        (APB_BASE + 0x8000u)   /* cf_mcu_wb, not APB: 2 bus cycles */

/* IRQ numbers (IRQCTL STATUS / ENABLE / PENDING bits) */
#define IRQ_UART        0
#define IRQ_GPIO        1
#define IRQ_SPI         2
#define IRQ_I2C         3
#define IRQ_TIMER       4
#define IRQ_WDT         5
#define IRQ_EXT         6
#define IRQ_MBOX        7   /* SYS STATUS.IN_PENDING */

/* UART (dig_apb_uart): baud = f_clk / (16 (BAUDDIV + 1)) */
#define UART_DATA       REG32(UART_BASE + 0x00)
#define UART_STATUS     REG32(UART_BASE + 0x04)
#define UART_CTRL       REG32(UART_BASE + 0x08)
#define UART_BAUDDIV    REG32(UART_BASE + 0x0C)
#define UART_IRQ_EN     REG32(UART_BASE + 0x10)
#define UART_ST_RX_NOT_EMPTY (1u << 0)
#define UART_ST_RX_FULL      (1u << 1)
#define UART_ST_TX_EMPTY     (1u << 2)
#define UART_ST_TX_FULL      (1u << 3)
#define UART_ST_TX_IDLE      (1u << 4)
#define UART_ST_FRAME_ERR    (1u << 5)
#define UART_ST_RX_OVERRUN   (1u << 6)

/* GPIO (dig_apb_gpio), 32 bits */
#define GPIO_OUT        REG32(GPIO_BASE + 0x00)
#define GPIO_OE         REG32(GPIO_BASE + 0x04)
#define GPIO_IN         REG32(GPIO_BASE + 0x08)
#define GPIO_RISE_IE    REG32(GPIO_BASE + 0x0C)
#define GPIO_FALL_IE    REG32(GPIO_BASE + 0x10)
#define GPIO_IRQ        REG32(GPIO_BASE + 0x14)   /* W1C */
#define GPIO_OUT_SET    REG32(GPIO_BASE + 0x18)
#define GPIO_OUT_CLR    REG32(GPIO_BASE + 0x1C)
#define GPIO_OUT_TGL    REG32(GPIO_BASE + 0x20)

/* SPI master (dig_apb_spi_master): SCLK = f_clk / (2 (DIV + 1)) */
#define SPI_CTRL        REG32(SPI_BASE + 0x00)
#define SPI_DIV         REG32(SPI_BASE + 0x04)
#define SPI_TXDATA      REG32(SPI_BASE + 0x08)
#define SPI_RXDATA      REG32(SPI_BASE + 0x0C)
#define SPI_STATUS      REG32(SPI_BASE + 0x10)
#define SPI_CS          REG32(SPI_BASE + 0x14)
#define SPI_IRQ_EN      REG32(SPI_BASE + 0x18)
#define SPI_CTRL_CPOL        (1u << 0)
#define SPI_CTRL_CPHA        (1u << 1)
#define SPI_CTRL_LSB_FIRST   (1u << 2)
#define SPI_CTRL_LEN8        (0u << 4)
#define SPI_CTRL_LEN16       (1u << 4)
#define SPI_CTRL_LEN32       (2u << 4)
#define SPI_CTRL_TX_FLUSH    (1u << 8)
#define SPI_CTRL_RX_FLUSH    (1u << 9)
#define SPI_ST_BUSY          (1u << 0)
#define SPI_ST_TX_FULL       (1u << 1)
#define SPI_ST_TX_EMPTY      (1u << 2)
#define SPI_ST_RX_FULL       (1u << 3)
#define SPI_ST_RX_NOT_EMPTY  (1u << 4)
#define SPI_ST_DONE          (1u << 5)
#define SPI_ST_RX_OVF        (1u << 6)

/* I2C master (dig_apb_i2c_master): f_SCL ~ f_clk / (4 (PRESCALE + 1)) */
#define I2C_PRESCALE    REG32(I2C_BASE + 0x00)
#define I2C_CTRL        REG32(I2C_BASE + 0x04)
#define I2C_CMD         REG32(I2C_BASE + 0x08)
#define I2C_TXDATA      REG32(I2C_BASE + 0x0C)
#define I2C_RXDATA      REG32(I2C_BASE + 0x10)
#define I2C_STATUS      REG32(I2C_BASE + 0x14)
#define I2C_CTRL_EN          (1u << 0)
#define I2C_CTRL_IRQ_EN      (1u << 1)
#define I2C_CMD_STA          (1u << 0)
#define I2C_CMD_STO          (1u << 1)
#define I2C_CMD_WR           (1u << 2)
#define I2C_CMD_RD           (1u << 3)
#define I2C_CMD_NACK         (1u << 4)
#define I2C_ST_BUSY          (1u << 0)
#define I2C_ST_RX_NACK       (1u << 1)
#define I2C_ST_ARB_LOST      (1u << 2)
#define I2C_ST_DONE          (1u << 3)

/* Timer / PWM (dig_apb_timer, 4 PWM channels) */
#define TIMER_CTRL       REG32(TIMER_BASE + 0x00)
#define TIMER_PRESCALE   REG32(TIMER_BASE + 0x04)
#define TIMER_CMP        REG32(TIMER_BASE + 0x08)
#define TIMER_COUNT      REG32(TIMER_BASE + 0x0C)
#define TIMER_STATUS     REG32(TIMER_BASE + 0x10)  /* W1C [0] MATCH */
#define TIMER_PWM_EN     REG32(TIMER_BASE + 0x14)
#define TIMER_PWM_PERIOD REG32(TIMER_BASE + 0x18)
#define TIMER_PWM_DUTY(i) REG32(TIMER_BASE + 0x20 + 4 * (i))
#define TIMER_CTRL_EN        (1u << 0)
#define TIMER_CTRL_AR        (1u << 1)
#define TIMER_CTRL_IRQ_EN    (1u << 2)
#define TIMER_CTRL_CLR       (1u << 3)

/* Watchdog (dig_apb_wdt), on the power-on reset */
#define WDT_CTRL        REG32(WDT_BASE + 0x00)
#define WDT_LOAD        REG32(WDT_BASE + 0x04)
#define WDT_WARN        REG32(WDT_BASE + 0x08)
#define WDT_KICK        REG32(WDT_BASE + 0x0C)
#define WDT_COUNT       REG32(WDT_BASE + 0x10)
#define WDT_STATUS      REG32(WDT_BASE + 0x14)    /* W1C */
#define WDT_LOCK        REG32(WDT_BASE + 0x18)
#define WDT_CTRL_EN          (1u << 0)
#define WDT_CTRL_WARN_IRQ_EN (1u << 1)
#define WDT_CTRL_RST_EN      (1u << 2)
#define WDT_ST_WARN          (1u << 0)
#define WDT_ST_TIMEOUT       (1u << 1)
#define WDT_ST_BADKICK       (1u << 2)
#define WDT_KICK_KEY    0x5A5AA5A5u
#define WDT_UNLOCK_KEY  0x1ACCE551u

/* Config regbank (dig_apb_regbank): 12 x 8-bit CFG -> la_data_out[95:0],
 * 4 x 8-bit STAT <- la_data_in[31:0] (2-FF synchronized) */
#define CFG_NREG        12
#define CFG_REG(i)      REG32(CFG_BASE + 4 * (i))           /* i = 0..11 */
#define STAT_REG(j)     REG32(CFG_BASE + 0x100 + 4 * (j))   /* j = 0..3  */

/* IRQ controller (dig_soc_irqctl) */
#define IRQ_STATUS      REG32(IRQCTL_BASE + 0x00)
#define IRQ_ENABLE      REG32(IRQCTL_BASE + 0x04)
#define IRQ_PENDING     REG32(IRQCTL_BASE + 0x08)
#define IRQ_SWI         REG32(IRQCTL_BASE + 0x0C)

/* SYS (cf_mcu_wb): mailbox to / from the Caravel management core */
#define SYS_MBOX_OUT    REG32(SYS_BASE + 0x00)   /* W: word for management, raises user_irq[0] */
#define SYS_MBOX_IN     REG32(SYS_BASE + 0x04)   /* R: word from management */
#define SYS_STATUS      REG32(SYS_BASE + 0x08)   /* [0] OUT_VALID [1] IN_PENDING (W1C) */
#define SYS_ID          REG32(SYS_BASE + 0x0C)
#define SYS_ST_OUT_VALID     (1u << 0)
#define SYS_ST_IN_PENDING    (1u << 1)

/* UART divisor for the build's clock and baud rate (kit/fw/build.py passes
 * F_CLK_HZ and BAUD): BAUDDIV = round(F_CLK_HZ / (16 BAUD)) - 1 */
#ifndef F_CLK_HZ
#define F_CLK_HZ        10000000u
#endif
#ifndef BAUD
#define BAUD            9600u
#endif
#define UART_DIV_FOR(f, b)  ((((f) + 8u * (b)) / (16u * (b))) - 1u)

/* CSR helpers */
#define csr_read(csr)        ({ uint32_t __v; __asm__ volatile ("csrr %0, " #csr : "=r"(__v)); __v; })
#define csr_write(csr, v)    __asm__ volatile ("csrw " #csr ", %0" :: "r"(v))
#define csr_set(csr, v)      __asm__ volatile ("csrs " #csr ", %0" :: "r"(v))
#define csr_clear(csr, v)    __asm__ volatile ("csrc " #csr ", %0" :: "r"(v))
#define MSTATUS_MIE     (1u << 3)
#define MIE_MEIE        (1u << 11)

#endif
