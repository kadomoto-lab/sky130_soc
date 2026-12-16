`timescale 1ns/1ps
// tt_pll_glue: the digital glue of the tt_um_kadomoto_pll Tiny Tapeout tile (library soc_tt_pll).
//
// Every TT-facing digital pin of the tile goes through this macro (inputs get port diodes, outputs a driver), and it
// holds the PLL's digital parts that are not package cells:
// - VCO domain (vco, up to ~380 MHz at ff 125 C): a synchronous /8 prescaler. Its MSB is dclk (VCO/8), the clock of
//   the package's dig_clk_div and of this macro's dclk domain. div is ui_in[4:2] clamped to 2..4 (N = 8 x div = 16,
//   24 or 32): 0 and 1 select 2 (dig_clk_div itself treats div < 2 as 2), 5..7 select 4. Above N = 32 the loop filter
//   (designed for N = 16) leaves too little phase margin (README, tt_um_kadomoto_pll, "div settings").
// - dclk domain: the /64 monitor (VCO/64 = dclk/8), the reset release of dig_clk_div (drst_n), the divider enable
//   den (the loop's run request, synchronised), and the lock detector's FB tick counter (one tick per FB edge).
// - REF domain (clk, the TT clock = the PLL reference): loop_en (ui_in[0]) and ena synchronised into run; the REF
//   gate (sky130 dlclkp: REF reaches the PFD only while run = 1); fb_en, run delayed to the falling clk edge, which
//   gates FB (a second dlclkp clocked by fb). When run falls at REF edge j, edge j is the last REF edge to pass and
//   fb_en falls half a period later: the FB edge nearest edge j still passes and the next one is blocked, so the
//   tri-state PFD ends with UP = DN = 0 whichever input led (the paired-edge stop), as long as the loop was locked
//   (|phase error| < T/2). Only then is the divider held (den, two dclk cycles later).
// - PFD flush: six REF cycles after run fell (and six after every reset release while the loop is open) one pulse of
//   `flush` reaches BOTH PFD inputs through one OR gate each (ref_pfd = REF gate | flush, fb_pfd = FB gate | flush).
//   A tri-state PFD that gets a REF and an FB edge together ends with UP = DN = 0 from any state (both set and reset;
//   UP set: FB resets it; DN set: REF resets it, and the FB edge arrives inside the reset). That covers what the
//   paired-edge stop cannot: power-up with loop_en = 0, a TT rst_n pulse (which resets run and fb_en asynchronously),
//   opening a loop that never locked, and a runt pulse of u_fb_gate (fb_en is asynchronous to fb). The skew between
//   the two edges must stay below the PFD's reset delay (README: measured window).
// - lock detector: the REF domain marks windows of 256 REF cycles (a toggle, synchronised into dclk); the dclk
//   domain counts FB ticks between marks and judges the count (256 +- 1, 0.4 %); the verdict comes back
//   synchronised; lock = 1 after 2 good windows in a row, 0 at the first bad one or while the loop is open. Only
//   single bits cross (27 flops; a synchronised gray count took 58 and did not fit the macro).
// - reset synchronisers per domain; dig_sync2 (sky130_dig_ip) for the level crossings.
// - ties: uo_out[7:6] are driven by one sky130_fd_sc_hd__conb_1 each (LVS and the TT rule want every output driven by
//   a cell of its own). dig_clk_div's div[15:3] are tied to VGND in the tile, not here.
// - tap_en / tap_en_n: the VCTRL tap is a T-switch of three ana_tgate (two in series VZ - ua[0], the middle node to
//   VGND through the third): tap_en drives the series pair, tap_en_n the shunt.
//
// Pins: clk, rst_n, ena, ui_in[4:0] and uo_out[7:0] face the TT pins (side N); dclk, drst_n, den, div face
// dig_clk_div below (S); fb, fb_tick come back from it (W); vco, the PFD inputs and the tap enables face the analog
// block east of the glue (E).
module tt_pll_glue (
  input  logic       clk,        // TT clock = PLL reference (REF)
  input  logic       rst_n,      // TT reset, active low
  input  logic       ena,        // TT enable: REF is gated off while ena = 0
  input  logic [4:0] ui_in,      // [0] loop_en, [1] vctrl tap enable, [4:2] div
  output logic [7:0] uo_out,     // [0] FB at the PFD, [1] VCO/8, [2] VCO/64, [3] lock, [4] REF at the PFD, [5] run
  input  logic       vco,        // VCO output (ana_vco_cs OUT)
  input  logic       fb,         // divider output (dig_clk_div clk_out)
  input  logic       fb_tick,    // dig_clk_div tick: one dclk cycle per FB period
  output logic       ref_pfd,    // gated REF to ana_pfd REF
  output logic       fb_pfd,     // gated FB to ana_pfd FB
  output logic       dclk,       // VCO/8 to dig_clk_div clk
  output logic       drst_n,     // dig_clk_div rst_n (released synchronously to dclk)
  output logic       den,        // dig_clk_div en (0: counter cleared, clk_out low)
  output logic [2:0] div,        // dig_clk_div div[2:0]: ui_in[4:2] clamped to 2..4 (div[15:3] are tied in the tile)
  output logic       tap_en,     // T-switch series tgates EN (VZ <-> mid <-> ua[0])
  output logic       tap_en_n    // T-switch shunt tgate EN (mid -> VGND while the tap is off)
);
  // ---------------------------------------------------------------- VCO domain: /8 prescaler
  // reset synchronisers (asynchronous assert, release on the domain's clock); their output resets the domain's flops
  // asynchronously, which Verilator reports as SYNCASYNCNET: that is the intended pattern
  /* verilator lint_off SYNCASYNCNET */
  logic [1:0] rs_vco, rs_d, rs_r;
  always_ff @(posedge vco or negedge rst_n)
    if (!rst_n) rs_vco <= '0;
    else        rs_vco <= {rs_vco[0], 1'b1};
  /* verilator lint_on SYNCASYNCNET */
  logic rst_vco_n;
  assign rst_vco_n = rs_vco[1];
  logic [2:0] pre;
  always_ff @(posedge vco or negedge rst_vco_n)
    if (!rst_vco_n) pre <= '0;
    else            pre <= pre + 3'd1;
  // dclk leaves through a named clock buffer: the SDC defines the generated clock (VCO / 8) on its output pin
  sky130_fd_sc_hd__clkbuf_4 u_dclk_buf (.A(pre[2]), .X(dclk));

  // ---------------------------------------------------------------- dclk domain
  /* verilator lint_off SYNCASYNCNET */
  always_ff @(posedge dclk or negedge rst_n)
    if (!rst_n) rs_d <= '0;
    else        rs_d <= {rs_d[0], 1'b1};
  /* verilator lint_on SYNCASYNCNET */
  logic rst_d_n;
  assign rst_d_n = rs_d[1];
  assign drst_n = rst_d_n;

  logic [2:0] mon;                       // VCO/64 = dclk / 8
  always_ff @(posedge dclk or negedge rst_d_n)
    if (!rst_d_n) mon <= '0;
    else          mon <= mon + 3'd1;

  logic run;                             // REF domain, below
  dig_sync2 u_sy_den (.clk(dclk), .rst_n(rst_d_n), .d(run), .q(den));

  // lock detector, dclk half: FB ticks between two window marks of the REF half (win_t toggles every 256 REF
  // cycles); the count is judged here (256 +- 1: +-0.4 %, the +-1 covers the synchroniser's one-dclk uncertainty of
  // the window edges) and only the verdict crosses back. The counter saturates, so a far-off VCO never aliases to 256.
  logic win_t, win_s, win_d, win_ok;
  logic [9:0] fbn;
  dig_sync2 u_sy_win (.clk(dclk), .rst_n(rst_d_n), .d(win_t), .q(win_s));
  always_ff @(posedge dclk or negedge rst_d_n)
    if (!rst_d_n) begin
      win_d <= 1'b0; fbn <= '0; win_ok <= 1'b0;
    end else begin
      win_d <= win_s;
      if (!den) begin
        fbn <= '0; win_ok <= 1'b0;
      end else if (win_s != win_d) begin
        win_ok <= (fbn >= 10'd255) && (fbn <= 10'd257);
        fbn <= {9'd0, fb_tick};
      end else if (fb_tick && fbn != 10'h3ff) begin
        fbn <= fbn + 10'd1;
      end
    end

  // ---------------------------------------------------------------- REF domain
  /* verilator lint_off SYNCASYNCNET */
  always_ff @(posedge clk or negedge rst_n)
    if (!rst_n) rs_r <= '0;
    else        rs_r <= {rs_r[0], 1'b1};
  /* verilator lint_on SYNCASYNCNET */
  logic rst_r_n;
  assign rst_r_n = rs_r[1];
  dig_sync2 u_sy_run (.clk(clk), .rst_n(rst_r_n), .d(ui_in[0] & ena), .q(run));

  // REF gate: the latch of dlclkp is transparent while clk is low, so a change of run (after a rising edge) takes
  // effect from the next rising edge on, and the output never glitches
  logic ref_g, fb_g;
  sky130_fd_sc_hd__dlclkp_1 u_ref_gate (.CLK(clk), .GATE(run), .GCLK(ref_g));

  // FB gate: fb_en follows run on the falling clk edge (half a REF period later), latched while fb is low
  logic fb_en;
  always_ff @(negedge clk or negedge rst_r_n)
    if (!rst_r_n) fb_en <= 1'b0;
    else          fb_en <= run;
  sky130_fd_sc_hd__dlclkp_1 u_fb_gate (.CLK(fb), .GATE(fb_en), .GCLK(fb_g));

  // PFD flush: fl_cnt counts REF cycles with the loop open (from reset release or from the fall of run); at 5 the flop
  // `flush` is set for one cycle, and its one net drives an OR gate on each PFD input (same cell, same load), so the
  // REF and the FB edge of the flush leave the macro within tens of ps. By then the REF gate has been closed for six
  // cycles and the FB gate for 5.5 (fb_en), so no gated edge competes with the flush; it runs once per opening.
  logic [2:0] fl_cnt;
  logic       flush;
  always_ff @(posedge clk or negedge rst_r_n)
    if (!rst_r_n) begin
      fl_cnt <= '0; flush <= 1'b0;
    end else if (run) begin
      fl_cnt <= '0; flush <= 1'b0;
    end else begin
      if (fl_cnt != 3'd7) fl_cnt <= fl_cnt + 3'd1;
      flush <= (fl_cnt == 3'd5);
    end
  sky130_fd_sc_hd__or2_2 u_ref_or (.A(ref_g), .B(flush), .X(ref_pfd));
  sky130_fd_sc_hd__or2_2 u_fb_or (.A(fb_g), .B(flush), .X(fb_pfd));

  // lock detector, REF half: window marks every 256 REF cycles while run; at each mark the dclk half's verdict on
  // the previous window (synchronised, settled long before) counts; lock = 1 after 2 good verdicts in a row
  logic win_ok_s;
  dig_sync2 u_sy_ok (.clk(clk), .rst_n(rst_r_n), .d(win_ok), .q(win_ok_s));
  logic [7:0] rc;
  logic       good;
  logic       lock;
  always_ff @(posedge clk or negedge rst_r_n)
    if (!rst_r_n) begin
      rc <= '0; win_t <= 1'b0; good <= 1'b0; lock <= 1'b0;
    end else if (!run) begin
      rc <= '0; good <= 1'b0; lock <= 1'b0;
    end else begin
      rc <= rc + 8'd1;
      if (rc == 8'd255) begin
        win_t <= ~win_t;
        if (win_ok_s) begin
          if (good) lock <= 1'b1;
          else      good <= 1'b1;
        end else begin
          good <= 1'b0;
          lock <= 1'b0;
        end
      end
    end

  // ---------------------------------------------------------------- outputs and ties
  assign tap_en = ui_in[1];
  assign tap_en_n = ~ui_in[1];
  // div clamp: 0, 1 -> 2 (N = 16); 2..4 as given (N = 16, 24, 32); 5..7 -> 4 (N = 32)
  assign div = (ui_in[4:2] < 3'd2) ? 3'd2 : (ui_in[4:2] > 3'd4) ? 3'd4 : ui_in[4:2];
  assign uo_out[0] = fb_pfd;
  assign uo_out[1] = dclk;
  assign uo_out[2] = mon[2];
  assign uo_out[3] = lock;
  assign uo_out[4] = ref_pfd;
  assign uo_out[5] = run;
  // one conb_1 per tied output; their HI outputs are left open
  /* verilator lint_off PINCONNECTEMPTY */
  (* keep *) sky130_fd_sc_hd__conb_1 u_tie_uo6 (.HI(), .LO(uo_out[6]));
  (* keep *) sky130_fd_sc_hd__conb_1 u_tie_uo7 (.HI(), .LO(uo_out[7]));
  /* verilator lint_on PINCONNECTEMPTY */
endmodule
