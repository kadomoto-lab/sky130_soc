/* cf_mcu_boot.c: Caravel management-core firmware that boots cf_rv32_mcu (the loader).
 *
 * This test folder (libs/soc_cf_mcu/caravel_dv/cf_mcu_boot) becomes verilog/dv/cf_mcu_boot/ of the
 * caravel_user_project tree (the dv of the #53 export), with cf_mcu_image.h (written by kit/fw/build.py). It uses the
 * management SoC's defs.h (reg_wb_enable, reg_mprj_io_*, reg_mprj_xfer, reg_la*_*), as the template's wb_port test
 * does. defs.h comes with Caravel's mgmt_core_wrapper: kit/caravel/caravel_sim.sh builds this file against it and
 * runs it in the Caravel testbench cf_mcu_boot_tb.v.
 *
 * The flow (caravel_dv/README.md of the library):
 *   1. configure the user pads io[8..37] (the same modes as user_defines.v; done here too so a test can change
 *      them) and apply them (reg_mprj_xfer);
 *   2. enable the user-area Wishbone (reg_wb_enable = 1);
 *   3. drive the LA inputs of the core: la[31:0] = STAT word, la[47:32] = gpio_in[31:16];
 *   4. check ID (0x3000_1010) and that the CPU is held (STATUS.CPU_RUNNING = 0; CTRL.RUN resets to 0);
 *   5. write the image word by word into the RAM window 0x3000_0000.. and read it back;
 *   6. set CTRL.RUN = 1 (the CPU leaves reset 2 clocks later and starts at 0x0);
 *   7. wait for the mailbox (user_irq[0], or poll STATUS.OUT_VALID), read MBOX_OUT, clear OUT_VALID (W1C), answer
 *      through MBOX_IN.
 * To reload: CTRL.RUN = 0 (the CPU and its peripherals are held in reset, the window opens again), then 5-6.
 */
#include <defs.h>
#include <stub.c>
#include "cf_mcu_image.h"

#define CF_BASE        0x30000000u
#define CF_RAM(i)      (*(volatile uint32_t *)(CF_BASE + 4u * (i)))
#define CF_CTRL        (*(volatile uint32_t *)(CF_BASE + 0x1000u))
#define CF_STATUS      (*(volatile uint32_t *)(CF_BASE + 0x1004u))
#define CF_MBOX_OUT    (*(volatile uint32_t *)(CF_BASE + 0x1008u))
#define CF_MBOX_IN     (*(volatile uint32_t *)(CF_BASE + 0x100Cu))
#define CF_ID          (*(volatile uint32_t *)(CF_BASE + 0x1010u))
#define CF_ID_VALUE    0xCF3C0100u
#define CF_ST_RUNNING  (1u << 0)
#define CF_ST_WDT_SEEN (1u << 1)
#define CF_ST_OUT      (1u << 2)

static void flag(uint32_t v) { reg_mprj_datal = v; }   /* progress code on the management GPIO word */

void main()
{
    reg_spi_enable = 1;
    reg_wb_enable = 1;

    /* 1. user pads (cf_mcu_iomux pin map) */
    reg_mprj_io_8  = GPIO_MODE_USER_STD_OUTPUT;           /* uart_txd */
    reg_mprj_io_9  = GPIO_MODE_USER_STD_INPUT_NOPULL;     /* uart_rxd */
    reg_mprj_io_10 = GPIO_MODE_USER_STD_OUTPUT;           /* spi_sclk */
    reg_mprj_io_11 = GPIO_MODE_USER_STD_OUTPUT;           /* spi_mosi */
    reg_mprj_io_12 = GPIO_MODE_USER_STD_INPUT_NOPULL;     /* spi_miso */
    reg_mprj_io_13 = GPIO_MODE_USER_STD_OUTPUT;           /* spi_cs_n[0] */
    reg_mprj_io_14 = GPIO_MODE_USER_STD_OUTPUT;           /* spi_cs_n[1] */
    reg_mprj_io_15 = GPIO_MODE_USER_STD_BIDIRECTIONAL;    /* i2c_scl (open drain, external pull-up) */
    reg_mprj_io_16 = GPIO_MODE_USER_STD_BIDIRECTIONAL;    /* i2c_sda */
    reg_mprj_io_17 = GPIO_MODE_USER_STD_OUTPUT;           /* pwm[0..3] */
    reg_mprj_io_18 = GPIO_MODE_USER_STD_OUTPUT;
    reg_mprj_io_19 = GPIO_MODE_USER_STD_OUTPUT;
    reg_mprj_io_20 = GPIO_MODE_USER_STD_OUTPUT;
    reg_mprj_io_21 = GPIO_MODE_USER_STD_BIDIRECTIONAL;    /* gpio[0..15] */
    reg_mprj_io_22 = GPIO_MODE_USER_STD_BIDIRECTIONAL;
    reg_mprj_io_23 = GPIO_MODE_USER_STD_BIDIRECTIONAL;
    reg_mprj_io_24 = GPIO_MODE_USER_STD_BIDIRECTIONAL;
    reg_mprj_io_25 = GPIO_MODE_USER_STD_BIDIRECTIONAL;
    reg_mprj_io_26 = GPIO_MODE_USER_STD_BIDIRECTIONAL;
    reg_mprj_io_27 = GPIO_MODE_USER_STD_BIDIRECTIONAL;
    reg_mprj_io_28 = GPIO_MODE_USER_STD_BIDIRECTIONAL;
    reg_mprj_io_29 = GPIO_MODE_USER_STD_BIDIRECTIONAL;
    reg_mprj_io_30 = GPIO_MODE_USER_STD_BIDIRECTIONAL;
    reg_mprj_io_31 = GPIO_MODE_USER_STD_BIDIRECTIONAL;
    reg_mprj_io_32 = GPIO_MODE_USER_STD_BIDIRECTIONAL;
    reg_mprj_io_33 = GPIO_MODE_USER_STD_BIDIRECTIONAL;
    reg_mprj_io_34 = GPIO_MODE_USER_STD_BIDIRECTIONAL;
    reg_mprj_io_35 = GPIO_MODE_USER_STD_BIDIRECTIONAL;
    reg_mprj_io_36 = GPIO_MODE_USER_STD_BIDIRECTIONAL;
    reg_mprj_io_37 = GPIO_MODE_USER_STD_INPUT_NOPULL;     /* ext_irq */
    reg_mprj_xfer = 1;
    while (reg_mprj_xfer == 1);

    /* 3. LA: management drives la[47:0] into the core (oenb / iena 0 = output from management) */
    reg_la0_oenb = reg_la0_iena = 0x00000000;
    reg_la1_oenb = reg_la1_iena = 0x00000000;
    reg_la0_data = 0xC0FFEE42;                           /* STAT[3:0] */
    reg_la1_data = 0x00001234;                           /* gpio_in[31:16] */

    flag(0xAB600000);
    /* 4. the core is there and the CPU is held */
    if (CF_ID != CF_ID_VALUE || (CF_STATUS & CF_ST_RUNNING)) { flag(0xAB6F0001); return; }

    /* 5. load and verify */
    for (uint32_t i = 0; i < CF_MCU_IMAGE_WORDS; i++) CF_RAM(i) = cf_mcu_image[i];
    for (uint32_t i = 0; i < CF_MCU_IMAGE_WORDS; i++)
        if (CF_RAM(i) != cf_mcu_image[i]) { flag(0xAB6F0002); return; }
    flag(0xAB610000);

    /* 6. run */
    CF_CTRL = 1;

    /* 7. mailbox: the firmware's result, then an answer */
    while (!(CF_STATUS & CF_ST_OUT));
    uint32_t r = CF_MBOX_OUT;
    CF_STATUS = CF_ST_OUT;
    CF_MBOX_IN = 0x1234ABCD;
    flag((r >> 16) == 0x600D ? 0xAB620000 : 0xAB6F0003);  /* 0x600D_xxxx: the self-test passed */
}
