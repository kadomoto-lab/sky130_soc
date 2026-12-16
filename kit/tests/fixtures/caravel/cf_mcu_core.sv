`timescale 1ns/1ps
// cf_mcu_core: the logic macro of cf_rv32_mcu, an RV32I microcontroller in the
// ChipFoundry Caravel user area. Hardened flat as one macro (flow
// cf_mcu_core, caravel role macro) from this fabric plus the RTL of
// sky130_dig_ip: dig_cpu_rv32i, dig_apb_bridge, dig_apb_uart, dig_apb_gpio,
// dig_apb_spi_master, dig_apb_i2c_master, dig_apb_timer, dig_apb_wdt,
// dig_apb_regbank, dig_soc_irqctl, dig_reset_sync, dig_sync2. The 1 KiB RAM
// (cf_mcu_ram: dig_ram_sp 256 x 32) is a separate macro in user_project_wrapper
// on the ram_* port (the RAM port is the N edge of this macro).
//
// CPU memory map (as dig_soc_top_1k, plus the SYS slot):
//   0x0000_0000..0x0000_03FF RAM 1 KiB (code, data, stack), 1 wait state
//   0x4000_0000 UART  0x4000_1000 GPIO  0x4000_2000 SPI  0x4000_3000 I2C
//   0x4000_4000 TIMER (4 PWM)  0x4000_5000 WDT  0x4000_6000 CFG (12 CFG
//   bytes -> la_data_out[95:0], 4 STAT bytes <- la_data_in[31:0])
//   0x4000_7000 IRQCTL
//   0x4000_8000 SYS (cf_mcu_wb: mailbox to / from the management core)
//   other addresses: read 0 (dig_apb_bridge error response, ignored)
// IRQ lines: 0 UART 1 GPIO 2 SPI 3 I2C 4 TIMER 5 WDT warning 6 ext_irq
//   (io[37], 2-FF synchronized) 7 mailbox (MBOX_IN pending).
// Management side: Wishbone slave at 0x3000_0000 (cf_mcu_wb): RAM window,
//   CTRL.RUN, STATUS, mailbox, ID; user_irq[0] mailbox, [1] watchdog reset.
// Resets: wb_rst_i -> dig_reset_sync -> por_n (Wishbone slave, watchdog).
//   sys_rst_n (CPU, bridge, other peripherals, RAM glue) is low while por_n
//   is low, CTRL.RUN = 0 or the watchdog pulses, released 2 clk later.
//   While sys_rst_n = 0 the RAM belongs to the Wishbone window (its accesses
//   registered in cf_mcu_wb: every ram_* output is launched by a flop of this
//   macro, none is a combinational path from a wbs_*_i pin).
// Pins: cf_mcu_iomux (UART io[8..9], SPI io[10..14], I2C io[15..16], PWM
//   io[17..20], GPIO[15:0] io[21..36], ext_irq io[37]); GPIO[31:16] inputs
//   from la_data_in[47:32]; la_data_out = {gpio_out[31:0], cfg[95:0]}.
// Clock: wb_clk_i for everything (one domain), 40 ns target.
// Caravel inputs (wbs_stb/cyc/we/sel/adr/dat_i, la_data_in) are sampled on
// the falling edge of wb_clk_i before any rising-edge logic sees them.
// Caravel launches them on the rising edge, so the falling-edge flop sees the
// value the rising-edge logic would have sampled at the next rising edge: the
// cycle behaviour is unchanged, but the hold check at the Caravel boundary
// becomes a half-period check (20 ns) instead of one against this macro's
// clock insertion delay (1.5 ns ff .. 3.4 ns ss, against Caravel's minimum
// input delays of 0.18 .. 1.86 ns), which would need up to 4 ns of hold
// buffers at ss on 112 inputs (they did not route, phase-1 trial 3). The
// setup budget is half a period minus the Caravel delay (<= 4.74 ns).
// Antenna: every Caravel input the logic reads (wb_rst_i, wbs_*_i, la_data_in,
// the io_in bits of the pin map) passes cf_mcu_pin_in first (inv_16 + inv_2),
// so the macro pin, the end of a pad wire of up to ~3 mm in the wrapper,
// sees 3.96 um2 of gate instead of an input buffer's 0.25 um2 (the wrapper
// has no rows for diodes; phase-2 wrapper run 20261205-094806-000e: 16 pins
// over the limit, up to 2.12x).
module cf_mcu_core (
`ifdef USE_POWER_PINS
  inout  wire          vccd1,
  inout  wire          vssd1,
`endif
  input  logic         wb_clk_i,
  input  logic         wb_rst_i,
  // Wishbone slave (management core)
  input  logic         wbs_stb_i,
  input  logic         wbs_cyc_i,
  input  logic         wbs_we_i,
  input  logic [3:0]   wbs_sel_i,
  input  logic [31:0]  wbs_dat_i,
  input  logic [31:0]  wbs_adr_i,
  output logic         wbs_ack_o,
  output logic [31:0]  wbs_dat_o,
  // logic analyzer
  input  logic [47:0]  la_data_in,
  output logic [127:0] la_data_out,
  // pads
  input  logic [37:0]  io_in,
  output logic [37:0]  io_out,
  output logic [37:0]  io_oeb,
  output logic [2:0]   user_irq,
  // RAM macro (cf_mcu_ram 256 x 32; its clk is wb_clk_i in the wrapper)
  output logic         ram_cs,
  output logic         ram_we,
  output logic [3:0]   ram_be,
  output logic [7:0]   ram_addr,
  output logic [31:0]  ram_wdata,
  input  logic [31:0]  ram_rdata
);
  localparam int RAM_AW = 8;
  localparam int RAM_AB = RAM_AW + 2;
  localparam int NSLV   = 8;
  localparam int NCFG   = 12;

  logic clk;
  assign clk = wb_clk_i;

  // ---------------------------------------------------------------- antenna-protected inputs
  // the io_in bits cf_mcu_iomux reads: 9 uart_rxd, 12 spi_miso, 15 / 16 I2C, 21..36 GPIO, 37 ext_irq; the others
  // reach no gate (outputs and management pads), so they need no stage
  localparam logic [37:0] IO_IN_USED = 38'h3F_FFE1_9200;
  logic        wb_rst_b, wbs_stb_b, wbs_cyc_b, wbs_we_b;
  logic [3:0]  wbs_sel_b;
  logic [31:0] wbs_dat_b, wbs_adr_b;
  logic [47:0] la_in_b;
  logic [37:0] io_in_b;
  cf_mcu_pin_in #(.W(120)) u_pin_cv (
    .a({wb_rst_i, wbs_stb_i, wbs_cyc_i, wbs_we_i, wbs_sel_i, wbs_dat_i, wbs_adr_i, la_data_in}),
    .y({wb_rst_b, wbs_stb_b, wbs_cyc_b, wbs_we_b, wbs_sel_b, wbs_dat_b, wbs_adr_b, la_in_b}));
  for (genvar i = 0; i < 38; i++) begin : g_io
    if (IO_IN_USED[i]) begin : g_pin
      cf_mcu_pin_in #(.W(1)) u_pin (.a(io_in[i]), .y(io_in_b[i]));
    end else begin : g_nc
      assign io_in_b[i] = io_in[i];
    end
  end

  // ---------------------------------------------------------------- resets
  logic por_n, wdt_rst, cpu_run, sys_meta, sys_q, sys_rst_n;
  logic cpu_meta, cpu_q, cpu_held;   // a copy of the release chain, used as data (separate regs: lint SYNCASYNCNET)
  dig_reset_sync #(.STAGES(2)) u_rst_por (.clk(clk), .rst_n(~wb_rst_b), .rst_n_out(por_n));

  always_ff @(posedge clk or negedge por_n) begin
    if (!por_n) begin
      sys_meta <= 1'b0;
      sys_q    <= 1'b0;
    end else if (wdt_rst || !cpu_run) begin
      sys_meta <= 1'b0;
      sys_q    <= 1'b0;
    end else begin
      sys_meta <= 1'b1;
      sys_q    <= sys_meta;
    end
  end
  assign sys_rst_n = sys_q;

  // the same chain again, for the logic that reads the CPU's reset state as data (the RAM mux, STATUS and the
  // Wishbone RAM window); it equals sys_q in every cycle
  always_ff @(posedge clk or negedge por_n) begin
    if (!por_n) begin
      cpu_meta <= 1'b0;
      cpu_q    <= 1'b0;
    end else if (wdt_rst || !cpu_run) begin
      cpu_meta <= 1'b0;
      cpu_q    <= 1'b0;
    end else begin
      cpu_meta <= 1'b1;
      cpu_q    <= cpu_meta;
    end
  end
  assign cpu_held = ~cpu_q;

  // ---------------------------------------------------------------- Caravel inputs, falling edge
  logic        wbs_stb_q, wbs_cyc_q, wbs_we_q;
  logic [3:0]  wbs_sel_q;
  logic [31:0] wbs_dat_q, wbs_adr_q;
  logic [47:0] la_in_q;
  always_ff @(negedge clk or negedge por_n) begin
    if (!por_n) begin
      wbs_stb_q <= 1'b0;
      wbs_cyc_q <= 1'b0;
    end else begin
      wbs_stb_q <= wbs_stb_b;
      wbs_cyc_q <= wbs_cyc_b;
    end
  end
  always_ff @(negedge clk) begin
    wbs_we_q  <= wbs_we_b;
    wbs_sel_q <= wbs_sel_b;
    wbs_dat_q <= wbs_dat_b;
    wbs_adr_q <= wbs_adr_b;
    la_in_q   <= la_in_b;
  end

  // ---------------------------------------------------------------- CPU
  logic        mem_req, mem_we, mem_ready, cpu_irq;
  logic [31:0] mem_addr, mem_wdata, mem_rdata;
  logic [3:0]  mem_be;

  dig_cpu_rv32i #(.RESET_ADDR(32'h0000_0000)) u_cpu (
    .clk(clk), .rst_n(sys_rst_n),
    .mem_req(mem_req), .mem_we(mem_we), .mem_addr(mem_addr), .mem_wdata(mem_wdata),
    .mem_be(mem_be), .mem_rdata(mem_rdata), .mem_ready(mem_ready), .irq(cpu_irq));

  logic ram_sel, sys_sel;
  assign ram_sel = (mem_addr[31:RAM_AB] == '0);
  assign sys_sel = (mem_addr[31:12] == 20'h4000_8);

  // ---------------------------------------------------------------- RAM port
  // One wait state, as dig_soc_top: cs in the request cycle, ready and the
  // synchronous read data one cycle later. While the CPU is in reset the
  // Wishbone window drives the RAM instead.
  logic        ram_ready;
  logic        wb_ram_cs, wb_ram_we;
  logic [3:0]  wb_ram_be;
  logic [RAM_AW-1:0] wb_ram_addr;
  logic [31:0] wb_ram_wdata;

  always_ff @(posedge clk or negedge sys_rst_n) begin
    if (!sys_rst_n) ram_ready <= 1'b0;
    else            ram_ready <= mem_req & ram_sel & ~ram_ready;
  end

  always_comb begin
    if (cpu_held) begin
      ram_cs    = wb_ram_cs;
      ram_we    = wb_ram_we;
      ram_be    = wb_ram_be;
      ram_addr  = wb_ram_addr;
      ram_wdata = wb_ram_wdata;
    end else begin
      ram_cs    = mem_req & ram_sel;
      ram_we    = mem_we;
      ram_be    = mem_be;
      ram_addr  = mem_addr[RAM_AB-1:2];
      ram_wdata = mem_wdata;
    end
  end

  // ---------------------------------------------------------------- Wishbone / SYS
  logic        sys_ready, mbox_irq;
  logic [31:0] sys_rdata;

  cf_mcu_wb #(.RAM_AW(RAM_AW)) u_wb (
    .clk(clk), .rst_n(por_n),
    .wbs_stb_i(wbs_stb_q), .wbs_cyc_i(wbs_cyc_q), .wbs_we_i(wbs_we_q), .wbs_sel_i(wbs_sel_q),
    .wbs_adr_i(wbs_adr_q), .wbs_dat_i(wbs_dat_q), .wbs_ack_o(wbs_ack_o), .wbs_dat_o(wbs_dat_o),
    .cpu_run(cpu_run), .cpu_rst_n(cpu_q), .wdt_rst(wdt_rst),
    .wb_ram_cs(wb_ram_cs), .wb_ram_we(wb_ram_we), .wb_ram_be(wb_ram_be), .wb_ram_addr(wb_ram_addr),
    .wb_ram_wdata(wb_ram_wdata), .ram_rdata(ram_rdata),
    .sys_req(mem_req & sys_sel), .sys_we(mem_we), .sys_addr(mem_addr[3:0]), .sys_wdata(mem_wdata),
    .sys_rdata(sys_rdata), .sys_ready(sys_ready),
    .mbox_irq(mbox_irq), .user_irq(user_irq));

  // ---------------------------------------------------------------- APB
  logic              br_ready, br_err;
  logic [31:0]       br_rdata;
  logic [NSLV-1:0]   psel, pready, pslverr;
  logic              penable, pwrite;
  logic [11:0]       paddr;
  logic [31:0]       pwdata;
  logic [3:0]        pstrb;
  logic [NSLV*32-1:0] prdata;

  dig_apb_bridge #(.NSLV(NSLV), .BASE(32'h4000_0000)) u_bridge (
    .clk(clk), .rst_n(sys_rst_n),
    .req(mem_req & ~ram_sel & ~sys_sel), .we(mem_we), .addr(mem_addr), .wdata(mem_wdata), .be(mem_be),
    .rdata(br_rdata), .ready(br_ready), .err(br_err),
    .psel(psel), .penable(penable), .pwrite(pwrite), .paddr(paddr), .pwdata(pwdata), .pstrb(pstrb),
    .prdata(prdata), .pready(pready), .pslverr(pslverr));

  assign mem_ready = ram_sel ? ram_ready : sys_sel ? sys_ready : br_ready;
  assign mem_rdata = ram_sel ? ram_rdata : sys_sel ? sys_rdata : br_rdata;

  // ---------------------------------------------------------------- peripherals
  logic [7:0]  irq_lines;
  logic        ext_irq, ext_irq_s, wdt_irq;
  logic        uart_txd, uart_rxd, spi_sclk, spi_mosi, spi_miso;
  logic [3:0]  spi_cs_n, pwm;
  logic        i2c_scl_i, i2c_scl_oe, i2c_sda_i, i2c_sda_oe;
  logic [31:0] gpio_in, gpio_out, gpio_oe;
  logic [NCFG*8-1:0] cfg;
  logic [NCFG-1:0]   cfg_wr;
  logic [3:0]  stat_rd;

  dig_apb_uart u_uart (
    .clk(clk), .rst_n(sys_rst_n),
    .psel(psel[0]), .penable(penable), .pwrite(pwrite), .paddr(paddr), .pwdata(pwdata),
    .prdata(prdata[0*32 +: 32]), .pready(pready[0]), .pslverr(pslverr[0]),
    .irq(irq_lines[0]), .txd(uart_txd), .rxd(uart_rxd));

  dig_apb_gpio u_gpio (
    .clk(clk), .rst_n(sys_rst_n),
    .psel(psel[1]), .penable(penable), .pwrite(pwrite), .paddr(paddr), .pwdata(pwdata),
    .prdata(prdata[1*32 +: 32]), .pready(pready[1]), .pslverr(pslverr[1]),
    .irq(irq_lines[1]), .gpio_in(gpio_in), .gpio_out(gpio_out), .gpio_oe(gpio_oe));

  dig_apb_spi_master u_spi (
    .clk(clk), .rst_n(sys_rst_n),
    .psel(psel[2]), .penable(penable), .pwrite(pwrite), .paddr(paddr), .pwdata(pwdata),
    .prdata(prdata[2*32 +: 32]), .pready(pready[2]), .pslverr(pslverr[2]),
    .irq(irq_lines[2]), .sclk(spi_sclk), .mosi(spi_mosi), .miso(spi_miso), .cs_n(spi_cs_n));

  dig_apb_i2c_master u_i2c (
    .clk(clk), .rst_n(sys_rst_n),
    .psel(psel[3]), .penable(penable), .pwrite(pwrite), .paddr(paddr), .pwdata(pwdata),
    .prdata(prdata[3*32 +: 32]), .pready(pready[3]), .pslverr(pslverr[3]),
    .irq(irq_lines[3]), .scl_i(i2c_scl_i), .scl_o_en(i2c_scl_oe), .sda_i(i2c_sda_i), .sda_o_en(i2c_sda_oe));

  dig_apb_timer #(.NPWM(4)) u_timer (
    .clk(clk), .rst_n(sys_rst_n),
    .psel(psel[4]), .penable(penable), .pwrite(pwrite), .paddr(paddr), .pwdata(pwdata),
    .prdata(prdata[4*32 +: 32]), .pready(pready[4]), .pslverr(pslverr[4]),
    .irq(irq_lines[4]), .pwm_out(pwm));

  // the watchdog is on the power-on reset: its STATUS.TIMEOUT survives the
  // watchdog reset it causes
  dig_apb_wdt #(.RST_CYCLES(16)) u_wdt (
    .clk(clk), .rst_n(por_n),
    .psel(psel[5]), .penable(penable), .pwrite(pwrite), .paddr(paddr), .pwdata(pwdata),
    .prdata(prdata[5*32 +: 32]), .pready(pready[5]), .pslverr(pslverr[5]),
    .irq(wdt_irq), .wdt_rst(wdt_rst));
  assign irq_lines[5] = wdt_irq;

  dig_apb_regbank #(.NREG(NCFG), .NSTAT(4), .RST_VAL('0), .STAT_SYNC(1'b1)) u_cfg (
    .clk(clk), .rst_n(sys_rst_n),
    .psel(psel[6]), .penable(penable), .pwrite(pwrite), .paddr(paddr), .pwdata(pwdata),
    .prdata(prdata[6*32 +: 32]), .pready(pready[6]), .pslverr(pslverr[6]),
    .cfg(cfg), .cfg_wr(cfg_wr), .stat(la_in_q[31:0]), .stat_rd(stat_rd));

  dig_sync2 #(.WIDTH(1)) u_ext_sync (.clk(clk), .rst_n(sys_rst_n), .d(ext_irq), .q(ext_irq_s));
  assign irq_lines[6] = ext_irq_s;
  assign irq_lines[7] = mbox_irq;

  dig_soc_irqctl #(.NIRQ(8)) u_irqctl (
    .clk(clk), .rst_n(sys_rst_n),
    .psel(psel[7]), .penable(penable), .pwrite(pwrite), .paddr(paddr), .pwdata(pwdata),
    .prdata(prdata[7*32 +: 32]), .pready(pready[7]), .pslverr(pslverr[7]),
    .irq_in(irq_lines), .irq(cpu_irq));

  // ---------------------------------------------------------------- pins
  logic [15:0] gpio_pad_in;
  cf_mcu_iomux u_iomux (
    .uart_txd(uart_txd), .uart_rxd(uart_rxd),
    .spi_sclk(spi_sclk), .spi_mosi(spi_mosi), .spi_miso(spi_miso), .spi_cs_n(spi_cs_n[1:0]),
    .i2c_scl_oe(i2c_scl_oe), .i2c_sda_oe(i2c_sda_oe), .i2c_scl_i(i2c_scl_i), .i2c_sda_i(i2c_sda_i),
    .pwm(pwm), .gpio_out(gpio_out[15:0]), .gpio_oe(gpio_oe[15:0]), .gpio_in(gpio_pad_in),
    .ext_irq(ext_irq), .io_in(io_in_b), .io_out(io_out), .io_oeb(io_oeb));

  assign gpio_in     = {la_in_q[47:32], gpio_pad_in};
  assign la_data_out = {gpio_out, cfg};

  logic unused;
  assign unused = ^{br_err, pstrb, stat_rd, cfg_wr, spi_cs_n[3:2], gpio_oe[31:16]};
endmodule
