`timescale 1ns/1ps
// tb_cf_mcu_iomux: unit test of cf_mcu_iomux, the pin map of cf_rv32_mcu. Walks a single 1 (and a single 0)
// through every peripheral-side input and every io_in bit and checks that exactly the mapped pad / signal moves:
//   outputs: uart_txd -> io[8], spi sclk / mosi / cs0 / cs1 -> io[10] / io[11] / io[13] / io[14], pwm[i] -> io[17+i],
//            gpio_out[i] -> io[21+i] with io_oeb[21+i] = ~gpio_oe[i]; those pads (but GPIO) always drive (oeb 0);
//   I2C (open drain): io_out[15] / io_out[16] are always 0, io_oeb = ~scl_oe / ~sda_oe;
//   inputs: io[9] -> uart_rxd, io[12] -> spi_miso, io[15] / io[16] -> i2c scl / sda, io[21+i] -> gpio_in[i],
//            io[37] -> ext_irq; every other pad (io[0..7] management, io[9], io[12], io[37]) has oeb 1 and out 0.
module tb_cf_mcu_iomux;
  logic        uart_txd, spi_sclk, spi_mosi, i2c_scl_oe, i2c_sda_oe;
  logic [1:0]  spi_cs_n;
  logic [3:0]  pwm;
  logic [15:0] gpio_out, gpio_oe;
  logic [37:0] io_in;
  wire         uart_rxd, spi_miso, i2c_scl_i, i2c_sda_i, ext_irq;
  wire  [15:0] gpio_in;
  wire  [37:0] io_out, io_oeb;

  cf_mcu_iomux dut (.*);

  int errors = 0, checks = 0;
  task automatic fail(input string m); errors++; $display("ERROR: %s", m); endtask

  // the reference pin map
  function automatic logic [37:0] exp_out();
    logic [37:0] o = '0;
    o[8] = uart_txd; o[10] = spi_sclk; o[11] = spi_mosi; o[13] = spi_cs_n[0]; o[14] = spi_cs_n[1];
    for (int i = 0; i < 4; i++) o[17 + i] = pwm[i];
    for (int i = 0; i < 16; i++) o[21 + i] = gpio_out[i];
    return o;
  endfunction
  function automatic logic [37:0] exp_oeb();
    logic [37:0] e = '1;
    e[8] = 0; e[10] = 0; e[11] = 0; e[13] = 0; e[14] = 0;
    e[15] = ~i2c_scl_oe; e[16] = ~i2c_sda_oe;
    for (int i = 0; i < 4; i++) e[17 + i] = 0;
    for (int i = 0; i < 16; i++) e[21 + i] = ~gpio_oe[i];
    return e;
  endfunction

  task automatic check(input string what);
    #1;
    checks++;
    if (io_out !== exp_out()) fail($sformatf("%s: io_out %010x, expected %010x", what, io_out, exp_out()));
    if (io_oeb !== exp_oeb()) fail($sformatf("%s: io_oeb %010x, expected %010x", what, io_oeb, exp_oeb()));
    if (uart_rxd !== io_in[9] || spi_miso !== io_in[12] || i2c_scl_i !== io_in[15] || i2c_sda_i !== io_in[16] ||
        gpio_in !== io_in[36:21] || ext_irq !== io_in[37])
      fail($sformatf("%s: inputs rxd %b miso %b scl %b sda %b gpio_in %04x ext %b for io_in %010x", what,
                     uart_rxd, spi_miso, i2c_scl_i, i2c_sda_i, gpio_in, ext_irq, io_in));
  endtask

  // all peripheral-side inputs as one vector: {uart_txd, sclk, mosi, cs_n[1:0], scl_oe, sda_oe, pwm, gpio_out, gpio_oe}
  localparam int NV = 1 + 1 + 1 + 2 + 1 + 1 + 4 + 16 + 16;
  task automatic set_vec(input logic [NV-1:0] v);
    {uart_txd, spi_sclk, spi_mosi, spi_cs_n, i2c_scl_oe, i2c_sda_oe, pwm, gpio_out, gpio_oe} = v;
  endtask

  initial begin
    for (int p = 0; p < 2; p++) begin
      automatic bit pol = (p != 0);
      io_in = '0;
      for (int i = 0; i < NV; i++) begin
        automatic logic [NV-1:0] v = '0;
        v[i] = 1'b1;
        set_vec(pol ? ~v : v);
        check($sformatf("peripheral bit %0d %s", i, pol ? "low" : "high"));
      end
      set_vec(pol ? '1 : '0);
      for (int i = 0; i < 38; i++) begin
        io_in = '0;
        io_in[i] = 1'b1;
        if (pol) io_in = ~io_in;
        check($sformatf("io_in[%0d] %s", i, pol ? "low" : "high"));
      end
    end
    // open drain: whatever the controller asks, the I2C pads never drive a 1
    for (int i = 0; i < 4; i++) begin
      {i2c_scl_oe, i2c_sda_oe} = 2'(i);
      #1 if (io_out[16:15] !== 2'b00) fail("I2C pad io_out not 0");
    end
    if (errors == 0) $display("PASS: tb_cf_mcu_iomux, %0d vectors", checks);
    else $error("FAIL: tb_cf_mcu_iomux, %0d errors", errors);
    $finish;
  end
endmodule
