`timescale 1ns/1ps
// cf_mcu_wb: the Caravel side of cf_mcu_core. A Wishbone (classic, B4) slave
// for the management core at 0x3000_0000, the CPU control register, the RAM
// window used to load the program while the CPU is held in reset, and a
// two-way mailbox between the management core and the user CPU.
//
// Wishbone map (byte addresses; wbs_adr_i[31:16] is not decoded: Caravel
// raises wbs_stb_i only for the user area 0x3000_0000..):
//   +0x0000..0x03FF RAM window (4*2^RAM_AW bytes, 1 KiB for 256 words): word
//                   adr[RAM_AW+1:2] of dig_ram_sp, 32-bit with byte selects.
//                   Read and written only while the CPU is held in reset
//                   (cpu_rst_n = 0); while it runs, reads give 0 and writes
//                   are dropped (STATUS.RAM_BUSY tells). Two wait states: the
//                   access is registered first (address, data, selects, we),
//                   then driven to the RAM from those flops, so no wbs_*_i
//                   input reaches the RAM pins combinationally (the RAM's
//                   input hold is met by flop-launched paths only).
//   +0x0400..0x0FFF unmapped (read 0, writes dropped): no alias of the RAM
//   +0x1000 CTRL     R/W [0] RUN: 1 releases the CPU reset (2 clk later),
//                    0 holds the CPU and every peripheral but the watchdog in
//                    reset. Resets to 0.
//   +0x1004 STATUS   R   [0] CPU_RUNNING (cpu_rst_n), [1] WDT_SEEN (a watchdog
//                    reset happened), [2] OUT_VALID (CPU wrote MBOX_OUT),
//                    [3] IN_PENDING (MBOX_IN not yet taken by the CPU),
//                    [4] RAM_BUSY (a RAM window access was dropped).
//                    W1C bits 1, 2 and 4.
//   +0x1008 MBOX_OUT R   last word the CPU wrote (CPU -> management)
//   +0x100C MBOX_IN  R/W word for the CPU; a write with at least one byte
//                    select sets IN_PENDING
//   +0x1010 ID       R   ID (0xCF3C_0100: cf_rv32_mcu version 1.0)
//   other offsets read 0, writes are dropped. Every access is acknowledged
//   (one wait state; two for a RAM window access the RAM takes), so the bus
//   never hangs.
// CPU side ("SYS" slot at 0x4000_8000 of the CPU's memory bus, valid/ready
// like dig_apb_bridge: ready one cycle after req, write done in the req
// cycle, read data registered):
//   +0x00 MBOX_OUT R/W a write stores the word and sets OUT_VALID
//   +0x04 MBOX_IN  R   the management core's word
//   +0x08 STATUS   R   [0] OUT_VALID, [1] IN_PENDING; W1C bit 1 (taken)
//   +0x0C ID       R   ID
// Interrupts: user_irq[0] = OUT_VALID (the management core reads MBOX_OUT and
// clears STATUS.OUT_VALID), user_irq[1] = WDT_SEEN, user_irq[2] = 0 (driven
// here so the wrapper output is no floating constant). mbox_irq = IN_PENDING
// goes to the CPU's IRQ controller (line 7).
// A set (new event) wins over a W1C clear in the same cycle.
module cf_mcu_wb #(
  parameter int          RAM_AW = 8,
  parameter logic [31:0] ID     = 32'hCF3C_0100
) (
  input  logic              clk,
  input  logic              rst_n,         // power-on reset, synchronous release
  // Wishbone slave (management core)
  input  logic              wbs_stb_i,
  input  logic              wbs_cyc_i,
  input  logic              wbs_we_i,
  input  logic [3:0]        wbs_sel_i,
  input  logic [31:0]       wbs_adr_i,
  input  logic [31:0]       wbs_dat_i,
  output logic              wbs_ack_o,
  output logic [31:0]       wbs_dat_o,
  // CPU control
  output logic              cpu_run,
  input  logic              cpu_rst_n,     // the CPU domain's reset: 0 = held
  input  logic              wdt_rst,       // watchdog reset pulse
  // RAM window: the Wishbone side of the RAM mux (used while cpu_rst_n = 0)
  output logic              wb_ram_cs,
  output logic              wb_ram_we,
  output logic [3:0]        wb_ram_be,
  output logic [RAM_AW-1:0] wb_ram_addr,
  output logic [31:0]       wb_ram_wdata,
  input  logic [31:0]       ram_rdata,
  // SYS slave on the CPU memory bus
  input  logic              sys_req,
  input  logic              sys_we,
  input  logic [3:0]        sys_addr,      // byte offset [3:0] (word aligned)
  input  logic [31:0]       sys_wdata,
  output logic [31:0]       sys_rdata,
  output logic              sys_ready,
  // interrupts
  output logic              mbox_irq,
  output logic [2:0]        user_irq
);
  logic [31:0] mbox_out, mbox_in, reg_q;
  logic        out_valid, in_pending, wdt_seen, ram_busy, ram_q;

  // ------------------------------------------------------------ Wishbone
  logic wb_req, hit_ram, hit_reg, ram_ok, ram_go, ram_pend;
  logic [2:0] widx;
  assign wb_req  = wbs_stb_i & wbs_cyc_i & ~wbs_ack_o & ~ram_pend;
  assign hit_ram = (wbs_adr_i[15:12] == 4'h0) && (wbs_adr_i[11:RAM_AW+2] == '0);
  assign hit_reg = (wbs_adr_i[15:12] == 4'h1) && (wbs_adr_i[11:5] == '0);
  assign widx    = wbs_adr_i[4:2];
  assign ram_ok  = ~cpu_rst_n;
  assign ram_go  = wb_req & hit_ram & ram_ok;

  // the RAM window access, registered: the RAM sees it one cycle after the request (wb_ram_cs = ram_pend)
  always_ff @(posedge clk or negedge rst_n) begin
    if (!rst_n) begin
      ram_pend     <= 1'b0;
      wb_ram_we    <= 1'b0;
      wb_ram_be    <= '0;
      wb_ram_addr  <= '0;
      wb_ram_wdata <= '0;
    end else begin
      ram_pend <= ram_go;
      if (ram_go) begin
        wb_ram_we    <= wbs_we_i;
        wb_ram_be    <= wbs_sel_i;
        wb_ram_addr  <= wbs_adr_i[RAM_AW+1:2];
        wb_ram_wdata <= wbs_dat_i;
      end
    end
  end
  assign wb_ram_cs = ram_pend;

  logic wb_wr_reg;
  assign wb_wr_reg = wb_req & wbs_we_i & hit_reg;

  logic sys_wr;
  assign sys_wr = sys_req & ~sys_ready & sys_we;

  always_ff @(posedge clk or negedge rst_n) begin
    if (!rst_n) begin
      wbs_ack_o  <= 1'b0;
      ram_q      <= 1'b0;
      reg_q      <= '0;
      cpu_run    <= 1'b0;
      mbox_out   <= '0;
      mbox_in    <= '0;
      out_valid  <= 1'b0;
      in_pending <= 1'b0;
      wdt_seen   <= 1'b0;
      ram_busy   <= 1'b0;
    end else begin
      wbs_ack_o <= (wb_req & ~ram_go) | ram_pend;
      if (ram_pend) ram_q <= ~wb_ram_we;
      if (wb_req) begin
        ram_q <= 1'b0;
        reg_q <= '0;
        if (hit_reg && !wbs_we_i) begin
          case (widx)
            3'd0: reg_q <= {31'b0, cpu_run};
            3'd1: reg_q <= {27'b0, ram_busy, in_pending, out_valid, wdt_seen, cpu_rst_n};
            3'd2: reg_q <= mbox_out;
            3'd3: reg_q <= mbox_in;
            3'd4: reg_q <= ID;
            default: reg_q <= '0;
          endcase
        end
      end
      // CTRL
      if (wb_wr_reg && widx == 3'd0 && wbs_sel_i[0]) cpu_run <= wbs_dat_i[0];
      // W1C status bits (an event in the same cycle wins below)
      if (wb_wr_reg && widx == 3'd1 && wbs_sel_i[0]) begin
        if (wbs_dat_i[1]) wdt_seen  <= 1'b0;
        if (wbs_dat_i[2]) out_valid <= 1'b0;
        if (wbs_dat_i[4]) ram_busy  <= 1'b0;
      end
      // MBOX_IN (management -> CPU)
      if (wb_wr_reg && widx == 3'd3 && |wbs_sel_i) begin
        for (int i = 0; i < 4; i++)
          if (wbs_sel_i[i]) mbox_in[8*i +: 8] <= wbs_dat_i[8*i +: 8];
        in_pending <= 1'b1;
      end else if (sys_wr && sys_addr[3:2] == 2'd2 && sys_wdata[1]) begin
        in_pending <= 1'b0;
      end
      // events
      if (wdt_rst) wdt_seen <= 1'b1;
      if (wb_req && hit_ram && !ram_ok) ram_busy <= 1'b1;
      if (sys_wr && sys_addr[3:2] == 2'd0) begin
        mbox_out  <= sys_wdata;
        out_valid <= 1'b1;
      end
    end
  end

  assign wbs_dat_o = !wbs_ack_o ? '0 : (ram_q ? ram_rdata : reg_q);

  // ------------------------------------------------------------ CPU side
  always_ff @(posedge clk or negedge rst_n) begin
    if (!rst_n) begin
      sys_ready <= 1'b0;
      sys_rdata <= '0;
    end else begin
      sys_ready <= sys_req & ~sys_ready;
      if (sys_req && !sys_ready) begin
        case (sys_addr[3:2])
          2'd0: sys_rdata <= mbox_out;
          2'd1: sys_rdata <= mbox_in;
          2'd2: sys_rdata <= {30'b0, in_pending, out_valid};
          default: sys_rdata <= ID;
        endcase
      end
    end
  end

  assign mbox_irq = in_pending;
  assign user_irq = {1'b0, wdt_seen, out_valid};

  logic unused;
  assign unused = ^{wbs_adr_i[31:16], wbs_adr_i[1:0], sys_addr[1:0]};
endmodule
