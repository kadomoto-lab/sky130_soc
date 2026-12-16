`timescale 1ns/1ps
// tb_tt_pll_glue: RTL testbench of tt_pll_glue with the package's dig_clk_div (its RTL, a module of the sky130_dig_ip
// dependency) and an event model of the tri-state ana_pfd (UP / DN set by the rising edges of REF / FB, both reset
// 0.5 ns after both are high).
//
// The "VCO" is an ideal clock of period TV = TR / (8 x div), i.e. a locked loop; the phase error e = FB edge - REF
// edge is set by stretching the VCO period for a while (a phase slew), and measured at the PFD inputs.
// Checks (each prints PASS / FAIL lines; the run ends with "PASS tb_tt_pll_glue" only when every check passed):
//  0. power-up with loop_en = 0 and the PFD model starting latched (UP = 1, then DN = 1 after a second reset): the
//     flush after reset release leaves UP = DN = 0, with exactly one REF and one FB edge, coincident;
//  1. ties and pass-throughs: div = ui_in[4:2] clamped to 2..4 (all 8 codes), tap_en = ui_in[1], tap_en_n = its
//     inverse, uo_out[7:6] = 0;
//  2. dclk = VCO / 8 and uo_out[2] = VCO / 64 (periods measured), uo_out[1] = dclk;
//  3. after loop_en rises: run (uo_out[5]), den, REF and FB reach the PFD; lock (uo_out[3]) rises within 6 windows
//     of 256 REF cycles and stays high while locked;
//  4. paired-edge stop: for 24 phase errors e across (-T/2 + 6 ns .. T/2 - 6 ns), loop_en falls at a random point;
//     right after the stop no REF / FB edge reaches the PFD, lock = 0, den = 0 (whether the paired stop alone left
//     UP = DN = 0 is counted and printed as INFO); then the flush gives exactly one REF and one FB edge, coincident,
//     and UP = DN = 0; nothing after that;
//  5. a VCO 1 % off frequency (unlocked): lock stays 0 over 4 windows; opening this unlocked loop at 8 random moments
//     leaves UP = DN = 0 after the flush (the paired stop alone cannot);
//  6. ena = 0 stops REF at the PFD (run falls), and loop_en with ena = 1 starts it again;
//  7. a TT rst_n pulse (20..300 ns) at 8 random moments of a locked loop with loop_en = 0 held afterwards: UP = DN = 0
//     after the flush;
//  8. lock at div = 3 and div = 4 (N = 24, 32; the clamp's other settings).
module tb_tt_pll_glue;
  localparam real TR = 112.0;           // REF period (8.93 MHz)
  logic clk = 0, rst_n = 0, ena = 1;
  logic [4:0] ui_in = 5'b01000;        // div = 2, tap off, loop_en off
  logic [7:0] uo_out;
  logic vco = 0, fb, fb_tick, ref_pfd, fb_pfd, dclk, drst_n, den, tap_en, tap_en_n;
  logic [2:0] div;
  logic fb_raw;
  real tv = TR / 16.0;                  // VCO period
  int errors = 0;
  int n_paired_ok = 0;                  // check 4: trials where the paired-edge stop alone left UP = DN = 0

  always #(TR / 2) clk = ~clk;
  always #(tv / 2) vco = ~vco;

  tt_pll_glue dut (.clk(clk), .rst_n(rst_n), .ena(ena), .ui_in(ui_in), .uo_out(uo_out), .vco(vco), .fb(fb),
                   .fb_tick(fb_tick), .ref_pfd(ref_pfd), .fb_pfd(fb_pfd), .dclk(dclk), .drst_n(drst_n), .den(den),
                   .div(div), .tap_en(tap_en), .tap_en_n(tap_en_n));
  dig_clk_div u_div (.clk(dclk), .rst_n(drst_n), .en(den), .div({13'd0, div}), .clk_out(fb_raw), .tick(fb_tick));
  assign fb = fb_raw;

  // tri-state PFD
  logic up = 0, dn = 0, pfd_rst = 0;
  always @(posedge ref_pfd or posedge pfd_rst) if (pfd_rst) up <= 0; else up <= 1;
  always @(posedge fb_pfd or posedge pfd_rst) if (pfd_rst) dn <= 0; else dn <= 1;
  always @(up or dn) pfd_rst <= #0.5 (up & dn);

  int nref = 0, nfb = 0;
  real t_ref = 0, t_fb = 0;
  always @(posedge ref_pfd) begin nref++; t_ref = $realtime; end
  always @(posedge fb_pfd) begin nfb++; t_fb = $realtime; end

  // waits for the flush after the loop opened (or reset released) and checks it: exactly one REF and one FB edge,
  // coincident, then UP = DN = 0 and nothing more
  task automatic check_flush(input string what);
    int nr, nf;
    nr = nref; nf = nfb;
    wait_ref(12);
    check(nref == nr + 1 && nfb == nf + 1 && t_ref == t_fb && up === 1'b0 && dn === 1'b0,
          $sformatf("%s: flush gave %0d REF / %0d FB edge(s), FB - REF %.3f ns, then UP %b DN %b", what,
                    nref - nr, nfb - nf, t_fb - t_ref, up, dn));
    nr = nref; nf = nfb;
    wait_ref(8);
    check(nref == nr && nfb == nf && up === 1'b0 && dn === 1'b0, $sformatf("%s: nothing after the flush", what));
  endtask

  task automatic check(input bit ok, input string what);
    if (ok) $display("PASS %s", what);
    else begin $display("FAIL %s", what); errors++; end
  endtask

  // period of dclk (which = 0) or uo_out[2] (which = 1), averaged over n rising edges
  task automatic period(input int which, input int n, output real p);
    real t0;
    if (which == 0) @(posedge dclk); else @(posedge uo_out[2]);
    t0 = $realtime;
    for (int k = 0; k < n; k++) begin
      if (which == 0) @(posedge dclk); else @(posedge uo_out[2]);
    end
    p = ($realtime - t0) / n;
  endtask

  task automatic wait_ref(input int n);
    repeat (n) @(posedge clk);
  endtask

  initial begin
    real p;
    int lock_t;
    $dumpfile("wave.vcd"); $dumpvars(0, tb_tt_pll_glue);
    // 0. power-up with loop_en = 0, the PFD latched with UP = 1 (as a power-up may leave it)
    #1 up = 1;
    #299 rst_n = 1;
    check(up === 1'b1 && dn === 1'b0, "0 power-up: PFD model starts latched (UP = 1)");
    check_flush("0 power-up, loop_en = 0, UP latched");
    // the same with DN latched, after a second reset
    rst_n = 0; #50 dn = 1; #50 rst_n = 1;
    check_flush("0 reset, loop_en = 0, DN latched");
    // 1. ties and pass-throughs
    for (int d = 0; d < 8; d++) begin
      automatic logic [2:0] want = d < 2 ? 3'd2 : d > 4 ? 3'd4 : 3'(d);
      ui_in[4:2] = 3'(d); #1;
      check(div === want, $sformatf("1 ui_in[4:2] = %0d gives div = %0d (want %0d)", d, div, want));
    end
    ui_in[4:2] = 3'd2; ui_in[1] = 1; #1;
    check(tap_en === 1'b1 && tap_en_n === 1'b0, "1 tap_en / tap_en_n follow ui_in[1] = 1");
    ui_in[1] = 0; #1;
    check(tap_en === 1'b0 && tap_en_n === 1'b1 && uo_out[7:6] === 2'b00, "1 tap_en = 0, tap_en_n = 1, uo_out[7:6] = 0");
    check(den === 1'b0 && ref_pfd === 1'b0 && fb_pfd === 1'b0 && uo_out[5] === 1'b0,
          "1 loop open after reset: den = 0, no REF / FB at the PFD, run = 0");
    // 2. prescaler and monitor
    period(0, 16, p);
    check(p > 8 * tv - 0.01 && p < 8 * tv + 0.01, $sformatf("2 dclk period %.3f ns = 8 x VCO", p));
    period(1, 4, p);
    check(p > 64 * tv - 0.01 && p < 64 * tv + 0.01, $sformatf("2 uo_out[2] period %.3f ns = 64 x VCO", p));
    @(posedge dclk); #0.5;
    check(uo_out[1] === dclk, "2 uo_out[1] = dclk");
    // 3. close the loop
    @(negedge clk); ui_in[0] = 1;
    wait_ref(4);
    check(uo_out[5] === 1'b1, "3 run = 1 two REF cycles after loop_en");
    repeat (8) @(posedge dclk);
    check(den === 1'b1, "3 den = 1");
    nref = 0; nfb = 0;
    wait_ref(20);
    check(nref >= 19 && nref <= 21 && nfb >= 19 && nfb <= 21, $sformatf("3 REF / FB reach the PFD (%0d / %0d in 20 cycles)", nref, nfb));
    lock_t = -1;
    for (int k = 0; k < 6 * 256; k++) begin
      @(posedge clk);
      if (uo_out[3] && lock_t < 0) lock_t = k;
    end
    check(lock_t >= 0, $sformatf("3 lock rises (after %0d REF cycles)", lock_t));
    begin
      automatic bit stayed = 1;
      for (int k = 0; k < 3 * 256; k++) begin @(posedge clk); if (!uo_out[3]) stayed = 0; end
      check(stayed, "3 lock stays high for 3 more windows");
    end
    // 4. paired-edge stop over the phase error
    for (int j = 0; j < 24; j++) begin
      real e, em;
      int nr, nf;
      // e from -T/2 + 6 to +T/2 - 6 ns; set by slewing the VCO phase (FB already has its own offset: measure it)
      e = -TR / 2 + 6.0 + j * (TR - 12.0) / 23.0;
      // restart: open, set delay, close, wait for lock
      ui_in[0] = 0; wait_ref(8);
      begin
        real tr0, tf0, off, delta;
        ui_in[0] = 1; wait_ref(12);
        @(posedge ref_pfd); tr0 = $realtime;
        @(posedge fb_pfd); tf0 = $realtime;
        off = tf0 - tr0;                       // FB - REF with no added delay, in [0, T)
        while (off >= TR / 2) off -= TR;
        // slew the VCO phase: 512 VCO periods, each longer by delta / 512, delay FB by delta
        delta = e - off;
        // the PFD pairs each FB edge with the REF edge it followed since the loop closed: move the phase continuously
        // (at most T/64 per REF cycle) and the short way, so that the pairing is that of a locked loop at e
        while (delta >= TR / 2) delta -= TR;
        while (delta < -TR / 2) delta += TR;
        tv = TR / 16.0 + delta / 512.0;
        repeat (512) @(posedge vco);
        tv = TR / 16.0;
        wait_ref(8);
      end
      begin
        real tr1, tf1;
        @(posedge ref_pfd); tr1 = $realtime;
        @(posedge fb_pfd); tf1 = $realtime;
        em = tf1 - tr1;
        while (em >= TR / 2) em -= TR;
      end
      // loop_en falls at an arbitrary point of the period
      #($urandom_range(0, 111));
      ui_in[0] = 0;
      wait_ref(4);
      nr = nref; nf = nfb;
      wait_ref(2);
      check(nref == nr && nfb == nf && den === 1'b0 && uo_out[3] === 1'b0,
            $sformatf("4 e = %6.1f ns (set %6.1f): stopped (den %b, REF / FB edges after stop %0d / %0d, last FB - last REF %.2f ns)",
                      em, e, den, nref - nr, nfb - nf, t_fb - t_ref));
      // the paired-edge stop alone: reported, not required (the flush below is the guarantee)
      if (up === 1'b0 && dn === 1'b0) n_paired_ok++;
      else $display("INFO 4 e = %6.1f ns: the paired-edge stop alone left UP %b DN %b (the flush clears it)", em, up, dn);
      check_flush($sformatf("4 e = %6.1f ns", em));
    end
    $display("INFO 4 the paired-edge stop alone left UP = DN = 0 in %0d of 24 trials", n_paired_ok);
    // 5. unlocked: VCO 1 % fast
    tv = TR / 16.0 / 1.01;
    ui_in[0] = 1;
    begin
      automatic bit never = 1;
      for (int k = 0; k < 4 * 256; k++) begin @(posedge clk); if (uo_out[3]) never = 0; end
      check(never, "5 lock stays 0 with the VCO 1 % off");
    end
    for (int j = 0; j < 8; j++) begin
      ui_in[0] = 1; wait_ref(40 + j * 7);
      #($urandom_range(0, 111));
      ui_in[0] = 0;
      wait_ref(4);
      check_flush($sformatf("5 unlocked loop opened (trial %0d)", j));
    end
    tv = TR / 16.0;
    // 6. ena (loop_en = 1)
    ui_in[0] = 1; wait_ref(8);
    ena = 0; wait_ref(4);
    check(uo_out[5] === 1'b0, "6 ena = 0: run = 0");
    check_flush("6 ena = 0 stops REF at the PFD");
    ena = 1; wait_ref(6);
    begin
      automatic int n0 = nref;
      wait_ref(4);
      check(nref >= n0 + 3, "6 ena = 1 restarts REF");
    end
    // 7. TT rst_n pulses in a locked loop, loop_en = 0 afterwards (open-loop measurement after a reset)
    for (int j = 0; j < 8; j++) begin
      ui_in[0] = 1; wait_ref(30);
      #($urandom_range(0, 111));
      rst_n = 0; ui_in[0] = 0;
      #($urandom_range(20, 300));
      rst_n = 1;
      check_flush($sformatf("7 rst_n pulse in a locked loop (trial %0d)", j));
    end
    // 8. lock at div = 3, 4
    for (int d = 3; d <= 4; d++) begin
      ui_in[0] = 0; wait_ref(16);
      ui_in[4:2] = 3'(d); tv = TR / (8.0 * d);
      ui_in[0] = 1;
      lock_t = -1;
      for (int k = 0; k < 6 * 256; k++) begin
        @(posedge clk);
        if (uo_out[3] && lock_t < 0) lock_t = k;
      end
      check(lock_t >= 0, $sformatf("8 lock at div = %0d (N = %0d) after %0d REF cycles", d, 8 * d, lock_t));
    end
    if (errors == 0) $display("PASS tb_tt_pll_glue");
    else $display("FAIL tb_tt_pll_glue: %0d errors", errors);
    $finish;
  end
endmodule
