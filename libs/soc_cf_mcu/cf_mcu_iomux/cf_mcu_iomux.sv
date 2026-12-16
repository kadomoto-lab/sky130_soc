`timescale 1ns/1ps
// cf_mcu_iomux: fixed pin map of cf_rv32_mcu onto the Caravel user I/O pads
// (mprj_io). Combinational. io_oeb is active low (0 = the pad drives io_out).
//
//   io[0..7]   management (JTAG, housekeeping SPI, management UART, ...):
//              io_out 0, io_oeb 1 here; user_defines.v gives them to the
//              management core, so these values are never seen
//   io[8]      uart_txd            out
//   io[9]      uart_rxd            in
//   io[10]     spi_sclk            out
//   io[11]     spi_mosi            out
//   io[12]     spi_miso            in
//   io[13]     spi_cs_n[0]         out
//   io[14]     spi_cs_n[1]         out
//   io[15]     i2c_scl             open drain: io_out 0, io_oeb = ~scl_oe
//   io[16]     i2c_sda             open drain: io_out 0, io_oeb = ~sda_oe
//   io[17..20] pwm[0..3]           out
//   io[21..36] gpio[0..15]         per bit: io_out = gpio_out, io_oeb = ~gpio_oe
//   io[37]     ext_irq             in (synchronized in the core)
// Inputs that are not listed have io_oeb 1. The I2C pads need pull-ups on
// the board: fw/mgmt/user_defines.v gives io[15..16]
// GPIO_MODE_USER_STD_BIDIRECTIONAL, and Caravel's bidirectional mode has no
// pull-up (the pad's weak pull-up exists only in the input modes).
module cf_mcu_iomux (
  // peripherals
  input  logic        uart_txd,
  output logic        uart_rxd,
  input  logic        spi_sclk,
  input  logic        spi_mosi,
  output logic        spi_miso,
  input  logic [1:0]  spi_cs_n,
  input  logic        i2c_scl_oe,
  input  logic        i2c_sda_oe,
  output logic        i2c_scl_i,
  output logic        i2c_sda_i,
  input  logic [3:0]  pwm,
  input  logic [15:0] gpio_out,
  input  logic [15:0] gpio_oe,
  output logic [15:0] gpio_in,
  output logic        ext_irq,
  // pads
  input  logic [37:0] io_in,
  output logic [37:0] io_out,
  output logic [37:0] io_oeb
);
  always_comb begin
    io_out = '0;
    io_oeb = '1;
    io_out[8]  = uart_txd;    io_oeb[8]  = 1'b0;
    io_out[10] = spi_sclk;    io_oeb[10] = 1'b0;
    io_out[11] = spi_mosi;    io_oeb[11] = 1'b0;
    io_out[13] = spi_cs_n[0]; io_oeb[13] = 1'b0;
    io_out[14] = spi_cs_n[1]; io_oeb[14] = 1'b0;
    io_oeb[15] = ~i2c_scl_oe;
    io_oeb[16] = ~i2c_sda_oe;
    for (int i = 0; i < 4; i++) begin
      io_out[17 + i] = pwm[i];
      io_oeb[17 + i] = 1'b0;
    end
    for (int i = 0; i < 16; i++) begin
      io_out[21 + i] = gpio_out[i];
      io_oeb[21 + i] = ~gpio_oe[i];
    end
  end

  assign uart_rxd  = io_in[9];
  assign spi_miso  = io_in[12];
  assign i2c_scl_i = io_in[15];
  assign i2c_sda_i = io_in[16];
  assign gpio_in   = io_in[36:21];
  assign ext_irq   = io_in[37];

  logic unused;
  assign unused = ^{io_in[14:13], io_in[11:10], io_in[8:0], io_in[20:17]};
endmodule
