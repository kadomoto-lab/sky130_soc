`timescale 1ns/1ps
// tb_cf_mcu_wb: unit test of cf_mcu_wb (the Wishbone slave, CPU control, RAM window and mailbox).
// A RAM model (synchronous read, byte enables, like dig_ram_sp) sits on the wb_ram_* port; cpu_rst_n is the
// testbench's (it follows CTRL.RUN 2 clk later, as cf_mcu_core's release chain does). Checks:
//   - reset values (ID, STATUS, CTRL, user_irq, wbs_dat_o = 0 outside the ack cycle);
//   - every Wishbone access is acknowledged after exactly one wait state (two for a RAM window access while the
//     CPU is held: the access is registered before it reaches the RAM), one ack per access;
//   - RAM window writes with byte selects and reads while the CPU is held; no alias above 1 KiB (0x400..0xFFF
//     reads 0, writes there leave the RAM alone); while the CPU runs: no RAM cs, read 0, STATUS.RAM_BUSY set, W1C;
//   - the wb_ram_* outputs change only on a clock edge (registered: no combinational path from wbs_*_i);
//   - CTRL.RUN; WDT_SEEN from a wdt_rst pulse, user_irq[1], W1C;
//   - mailbox: CPU MBOX_OUT write -> OUT_VALID / user_irq[0] -> W1C; management MBOX_IN write (byte selects)
//     -> IN_PENDING / mbox_irq -> CPU W1C; a write with no byte select changes nothing; a set in the same cycle
//     as a W1C wins;
//   - SYS read data and ready timing (one wait state, one ready per request); unmapped offsets read 0.
module tb_cf_mcu_wb;
  logic clk, rst_n = 0;
  initial begin clk = 1'b0; forever #5 clk = ~clk; end

  logic        stb = 0, cyc = 0, we = 0;
  logic [3:0]  sel = 0;
  logic [31:0] adr = 0, dat = 0;
  logic        ack;
  logic [31:0] dat_o;
  logic        cpu_run, cpu_rst_n, wdt_rst = 0;
  logic        ram_cs, ram_we;
  logic [3:0]  ram_be;
  logic [7:0]  ram_addr;
  logic [31:0] ram_wdata, ram_rdata;
  logic        sys_req = 0, sys_we = 0, sys_ready;
  logic [3:0]  sys_addr = 0;
  logic [31:0] sys_wdata = 0, sys_rdata;
  logic        mbox_irq;
  logic [2:0]  user_irq;

  cf_mcu_wb #(.RAM_AW(8)) dut (
    .clk, .rst_n, .wbs_stb_i(stb), .wbs_cyc_i(cyc), .wbs_we_i(we), .wbs_sel_i(sel), .wbs_adr_i(adr),
    .wbs_dat_i(dat), .wbs_ack_o(ack), .wbs_dat_o(dat_o), .cpu_run, .cpu_rst_n, .wdt_rst,
    .wb_ram_cs(ram_cs), .wb_ram_we(ram_we), .wb_ram_be(ram_be), .wb_ram_addr(ram_addr), .wb_ram_wdata(ram_wdata),
    .ram_rdata, .sys_req, .sys_we, .sys_addr, .sys_wdata, .sys_rdata, .sys_ready, .mbox_irq, .user_irq);

  // RAM model
  logic [31:0] mem [256];
  always_ff @(posedge clk)
    if (ram_cs) begin
      if (ram_we) begin
        for (int i = 0; i < 4; i++) if (ram_be[i]) mem[ram_addr][8*i +: 8] <= ram_wdata[8*i +: 8];
      end else ram_rdata <= mem[ram_addr];
    end

  // CPU reset follows CTRL.RUN 2 clk later
  logic run_d;
  initial begin run_d = 1'b0; cpu_rst_n = 1'b0; end
  always @(posedge clk) begin
    run_d     <= cpu_run;
    cpu_rst_n <= run_d & cpu_run;
  end

  int errors = 0, accesses = 0, sys_reqs = 0;
  int acks, readies, ram_cs_running, dat_o_bad;
  initial begin acks = 0; readies = 0; ram_cs_running = 0; dat_o_bad = 0; end
  task automatic fail(input string m); errors++; $display("[%0t] ERROR: %s", $time, m); endtask

  always @(posedge clk) begin
    if (ack) acks <= acks + 1;
    if (sys_ready) readies <= readies + 1;
    if (!ack && dat_o !== 32'h0) dat_o_bad <= dat_o_bad + 1;
    if (ram_cs && cpu_rst_n) ram_cs_running <= ram_cs_running + 1;
  end

  // the RAM port is registered: it must not move between clock edges (the BFM changes wbs_* at the negedge)
  int ram_comb;
  initial ram_comb = 0;
  always @(ram_cs, ram_we, ram_be, ram_addr, ram_wdata)
    if (clk === 1'b0 && rst_n) ram_comb++;

  task automatic wb(input logic w, input logic [31:0] a, input logic [31:0] d, input logic [3:0] s,
                    output logic [31:0] q);
    int wait_n = 0, exp_n;
    exp_n = (a[15:10] == 6'h0 && !cpu_rst_n) ? 3 : 2;
    @(negedge clk);
    adr = a; dat = d; sel = s; we = w; stb = 1; cyc = 1;
    accesses++;
    do begin @(posedge clk); wait_n++; end while (!ack);
    q = dat_o;
    if (wait_n != exp_n) fail($sformatf("ack at %08x after %0d edges, expected %0d", a, wait_n, exp_n));
    @(negedge clk);
    stb = 0; cyc = 0; we = 0;
  endtask
  task automatic wr(input logic [31:0] a, input logic [31:0] d, input logic [3:0] s = 4'hF);
    logic [31:0] q; wb(1, a, d, s, q);
  endtask
  task automatic rd(input logic [31:0] a, input logic [31:0] exp, input string what);
    logic [31:0] q; wb(0, a, 32'h0, 4'hF, q);
    if (q !== exp) fail($sformatf("%s: %08x at %08x, expected %08x", what, q, a, exp));
  endtask
  task automatic sys(input logic w, input logic [3:0] a, input logic [31:0] d, output logic [31:0] q);
    int n = 0;
    @(negedge clk);
    sys_req = 1; sys_we = w; sys_addr = a; sys_wdata = d;
    sys_reqs++;
    do begin @(posedge clk); n++; end while (!sys_ready);
    q = sys_rdata;
    if (n != 2) fail($sformatf("sys ready after %0d edges, expected 2", n));
    @(negedge clk);
    sys_req = 0; sys_we = 0;
  endtask

  localparam logic [31:0] B = 32'h3000_0000;
  logic [31:0] q;
  initial begin
    repeat (3) @(posedge clk);
    rst_n = 1;
    @(posedge clk);
    if (user_irq !== 3'b000 || mbox_irq !== 1'b0 || cpu_run !== 1'b0) fail("reset values");
    rd(B + 32'h1010, 32'hCF3C_0100, "ID");
    rd(B + 32'h1004, 32'h0, "STATUS reset");
    rd(B + 32'h1000, 32'h0, "CTRL reset");
    rd(B + 32'h1014, 32'h0, "unmapped register");
    rd(B + 32'h1100, 32'h0, "unmapped register page offset");
    rd(B + 32'h5000, 32'h0, "unmapped page");

    // RAM window, CPU held
    wr(B + 32'h0010, 32'h1122_3344);
    wr(B + 32'h0010, 32'hAA00_0055, 4'b1001);
    rd(B + 32'h0010, 32'hAA22_3355, "RAM byte selects");
    wr(B + 32'h03FC, 32'hDEAD_BEEF);
    rd(B + 32'h03FC, 32'hDEAD_BEEF, "RAM last word");
    rd(B + 32'h07FC, 32'h0, "no RAM alias above 1 KiB");
    wr(B + 32'h0000, 32'h1357_9BDF);
    wr(B + 32'h07FC, 32'h0);
    wr(B + 32'h0400, 32'h0);
    rd(B + 32'h03FC, 32'hDEAD_BEEF, "RAM last word after writes above 1 KiB");
    rd(B + 32'h0000, 32'h1357_9BDF, "RAM word 0 after writes above 1 KiB");

    // run: window closed
    wr(B + 32'h1000, 32'h1);
    if (cpu_run !== 1'b1) fail("CTRL.RUN");
    repeat (3) @(posedge clk);
    rd(B + 32'h1004, 32'h1, "STATUS running");
    wr(B + 32'h0010, 32'h0);
    rd(B + 32'h0010, 32'h0, "RAM window while running");
    rd(B + 32'h1004, 32'h11, "STATUS.RAM_BUSY");
    if (ram_cs_running != 0) fail("RAM cs while the CPU runs");
    wr(B + 32'h1004, 32'h10);
    rd(B + 32'h1004, 32'h1, "RAM_BUSY W1C");

    // watchdog seen
    @(negedge clk); wdt_rst = 1; @(negedge clk); wdt_rst = 0;
    if (user_irq !== 3'b010) fail("user_irq[1] after wdt_rst");
    rd(B + 32'h1004, 32'h3, "STATUS.WDT_SEEN");
    wr(B + 32'h1004, 32'h2);
    if (user_irq[1] !== 1'b0) fail("WDT_SEEN W1C");

    // mailbox CPU -> management
    sys(1, 4'h0, 32'h600D_F00D, q);
    if (user_irq !== 3'b001) fail("user_irq[0] after MBOX_OUT");
    sys(0, 4'h0, 32'h0, q); if (q !== 32'h600D_F00D) fail("SYS MBOX_OUT readback");
    sys(0, 4'h8, 32'h0, q); if (q !== 32'h1) fail("SYS STATUS.OUT_VALID");
    rd(B + 32'h1008, 32'h600D_F00D, "MBOX_OUT");
    rd(B + 32'h1004, 32'h5, "STATUS.OUT_VALID");
    wr(B + 32'h1004, 32'h4);
    if (user_irq[0] !== 1'b0) fail("OUT_VALID W1C");

    // mailbox management -> CPU, byte selects
    wr(B + 32'h100C, 32'h1234_5678);
    wr(B + 32'h100C, 32'hAB00_0000, 4'b1000);
    if (mbox_irq !== 1'b1) fail("mbox_irq after MBOX_IN");
    rd(B + 32'h100C, 32'hAB34_5678, "MBOX_IN readback");
    sys(0, 4'h4, 32'h0, q); if (q !== 32'hAB34_5678) fail("SYS MBOX_IN");
    sys(0, 4'h8, 32'h0, q); if (q !== 32'h2) fail("SYS STATUS.IN_PENDING");
    sys(0, 4'hC, 32'h0, q); if (q !== 32'hCF3C_0100) fail("SYS ID");
    sys(1, 4'h8, 32'h2, q);
    if (mbox_irq !== 1'b0) fail("IN_PENDING W1C by the CPU");
    wr(B + 32'h100C, 32'hFFFF_FFFF, 4'b0000);
    if (mbox_irq !== 1'b0) fail("MBOX_IN write without byte selects set IN_PENDING");
    rd(B + 32'h100C, 32'hAB34_5678, "MBOX_IN after a write without byte selects");

    // a set wins over a W1C in the same cycle: CPU W1C of IN_PENDING while management writes MBOX_IN
    fork
      wr(B + 32'h100C, 32'h0000_0001);
      begin @(negedge clk); sys_req = 1; sys_we = 1; sys_addr = 4'h8; sys_wdata = 32'h2; sys_reqs++;
            @(posedge clk); @(negedge clk); sys_req = 0; sys_we = 0; end
    join
    if (mbox_irq !== 1'b1) fail("set must win over the same-cycle W1C");

    // hold the CPU again: window open
    wr(B + 32'h1000, 32'h0);
    repeat (3) @(posedge clk);
    rd(B + 32'h0010, 32'hAA22_3355, "RAM after CTRL.RUN = 0");

    repeat (2) @(posedge clk);
    if (acks != accesses) fail($sformatf("%0d acks for %0d accesses", acks, accesses));
    if (readies != sys_reqs) fail($sformatf("%0d sys readies for %0d requests", readies, sys_reqs));
    if (ram_comb != 0) fail($sformatf("wb_ram_* changed %0d times between clock edges", ram_comb));
    if (dat_o_bad != 0) fail($sformatf("wbs_dat_o not 0 outside the ack cycle in %0d cycles", dat_o_bad));
    if (errors == 0) $display("PASS: tb_cf_mcu_wb, %0d Wishbone and %0d SYS accesses", accesses, sys_reqs);
    else $error("FAIL: tb_cf_mcu_wb, %0d errors", errors);
    $finish;
  end
endmodule
