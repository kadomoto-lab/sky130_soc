// cf_mcu_boot_tb.v: Caravel-level test of cf_rv32_mcu (library soc_cf_mcu of the sky130_soc Undine project).
//
// The management core runs cf_mcu_boot.c (the loader) from the SPI flash model: it sets the user pad
// modes, checks the user project's ID, writes the CPU program (cf_mcu_image.h, the library's fw/cpu/main.c) through the Wishbone
// RAM window, reads it back, starts the CPU (CTRL.RUN), waits for the mailbox and answers through MBOX_IN. The user
// CPU then prints "hello\nmb=1234abcd\nok\n" on its UART (io[8]) and shows the done marker 0x3C on gpio[7:0]
// (io[21..28]).
//
// Checks:
//   - the loader's progress word (reg_mprj_datal[31:16], read from housekeeping's mgmt_gpio_data because io[16..31]
//     are user pads in this design): 0xAB60 start, 0xAB61 image loaded and verified, 0xAB62 mailbox 0x600D_xxxx
//     received; 0xAB6F_000n is a loader failure (1 ID / CPU state, 2 read-back, 3 self-test reported an error);
//   - port level: the UART transcript on mprj_io[8] (8N1, 16 x (BAUDDIV + 1) = 1040 user clocks per bit, BAUDDIV 64
//     of kit/fw/build.py's default f_clk, 10 MHz; the bit time is counted in wb_clk_i cycles, so the check does not
//     depend on the clock frequency) and the done marker on mprj_io[28:21];
//   - the board: gpio[7:0] (io[21..28]) is looped back to gpio[15:8] (io[29..36]) as on tb_cf_mcu_soc's board,
//     uart_rxd (io[9]) idles high, io[37] (ext_irq) is held low.
// The clock is 40 ns (25 MHz: the design's sign-off period), not the template's 25 ns.
// Build / run: kit/caravel/caravel_sim.sh in the sky130_soc project (iverilog in ChipFoundry's mpw_precheck image,
// Caravel RTL of the image's /opt/caravel, mgmt_core_wrapper RTL, the user project's gate-level netlists).
`default_nettype none
`timescale 1 ns / 1 ps

module cf_mcu_boot_tb;
	reg clock;
	reg RSTB;
	reg CSB;
	reg power1, power2;
	reg power3, power4;

	wire gpio;
	wire [37:0] mprj_io;

	localparam BIT_CLK = 16 * (64 + 1);
	localparam [8*21-1:0] EXPECT = "hello\nmb=1234abcd\nok\n";
	localparam NEXP = 21;

	assign mprj_io[3] = 1'b1;              // housekeeping SPI CSB high
	assign mprj_io[9] = 1'b1;              // uart_rxd idle
	assign mprj_io[37] = 1'b0;             // ext_irq (board pull-down)
	assign mprj_io[36:29] = mprj_io[28:21];  // GPIO loopback on the board

	always #20 clock <= (clock === 1'b0);
	initial clock = 0;

	wire [15:0] progress = uut.chip_core.housekeeping.mgmt_gpio_data[31:16];
	wire uclk = uut.chip_core.mprj.wb_clk_i;    // the user project's clock port

	integer cycles = 0;
	reg [8*32-1:0] got = 0;
	integer nch = 0, k;
	reg [7:0] ch;
	always #1000000 begin                    // heartbeat every 1 ms; keeps the log current (vvp buffers its output)
		$display("[%t] user clk %0d, loader progress %h, %0d UART characters", $realtime, cycles, progress, nch);
		$fflush;
	end
	always @(posedge uclk) cycles <= cycles + 1;

	initial begin
		$timeformat(-6, 3, " us", 12);
		if ($test$plusargs("dump")) begin
			$dumpfile("cf_mcu_boot.vcd");
			$dumpvars(0, cf_mcu_boot_tb);
		end
		repeat (4000) begin                  // 160 ms of 40 ns clocks (the loader runs from the SPI flash: ~0.1 ms per RAM word)
			repeat (1000) @(posedge clock);
		end
		$display("Monitor: Timeout, cf_mcu_boot (progress %h, uart \"%0s\") Failed", progress, got);
		$finish;
	end

	// progress of the management-core loader
	always @(progress) begin
		$display("[%t, user clk %0d] loader progress %h", $realtime, cycles, progress);
		if (progress[15:4] == 12'hAB6 && progress[3:0] == 4'hF) begin
			$display("Monitor: cf_mcu_boot loader failure (%h) Failed", progress);
			#1000 $finish;
		end
	end

	// UART decoder on io[8] (the user CPU's uart_txd)
	initial begin
		wait (progress == 16'hAB61);         // the pad modes are set (io[8] driven by the user project)
		forever begin
			@(negedge mprj_io[8]);
			repeat (BIT_CLK / 2) @(posedge uclk);
			if (mprj_io[8] === 1'b0) begin
				for (k = 0; k < 8; k = k + 1) begin
					repeat (BIT_CLK) @(posedge uclk);
					ch[k] = mprj_io[8];
				end
				repeat (BIT_CLK) @(posedge uclk);
				if (mprj_io[8] !== 1'b1) begin
					$display("Monitor: UART stop bit is 0, cf_mcu_boot Failed");
					$finish;
				end
				got = {got[8*31-1:0], ch};
				nch = nch + 1;
				$display("[%t, user clk %0d] uart %h '%c'", $realtime, cycles, ch, ch == 8'h0a ? 8'h20 : ch);
			end
		end
	end

	// pass: the loader saw 0x600D, the transcript is complete and the done marker is on the GPIO pads
	initial begin
		wait (progress == 16'hAB62);
		$display("Monitor: loader received MBOX_OUT 0x600D_xxxx");
		wait (nch == NEXP);
		if (got[8*NEXP-1:0] !== EXPECT) begin
			$display("Monitor: UART transcript \"%0s\" differs, cf_mcu_boot Failed", got[8*NEXP-1:0]);
			$finish;
		end
		repeat (3 * BIT_CLK) @(posedge uclk);
		if (mprj_io[28:21] !== 8'h3C) begin
			$display("Monitor: done marker on io[28:21] is %h, expected 3c, cf_mcu_boot Failed", mprj_io[28:21]);
			$finish;
		end
		`ifdef GL_USER
			$display("Monitor: cf_mcu_boot (user project at gate level) Passed, %0d user clocks", cycles);
		`elsif GL
			$display("Monitor: cf_mcu_boot (GL) Passed, %0d user clocks", cycles);
		`else
			$display("Monitor: cf_mcu_boot (RTL) Passed, %0d user clocks", cycles);
		`endif
		$finish;
	end

	initial begin
		RSTB <= 1'b0;
		CSB  <= 1'b1;
		#2000;
		RSTB <= 1'b1;
		#100000;
		CSB = 1'b0;
	end

	initial begin
		power1 <= 1'b0;
		power2 <= 1'b0;
		power3 <= 1'b0;
		power4 <= 1'b0;
		#200;
		power1 <= 1'b1;
		#200;
		power2 <= 1'b1;
		#200;
		power3 <= 1'b1;
		#200;
		power4 <= 1'b1;
	end

	wire flash_csb;
	wire flash_clk;
	wire flash_io0;
	wire flash_io1;

	wire VDD3V3 = power1;
	wire VDD1V8 = power2;
	wire USER_VDD3V3 = power3;
	wire USER_VDD1V8 = power4;
	wire VSS = 1'b0;

	caravel uut (
		.vddio	  (VDD3V3),
		.vddio_2  (VDD3V3),
		.vssio	  (VSS),
		.vssio_2  (VSS),
		.vdda	  (VDD3V3),
		.vssa	  (VSS),
		.vccd	  (VDD1V8),
		.vssd	  (VSS),
		.vdda1    (USER_VDD3V3),
		.vdda1_2  (USER_VDD3V3),
		.vdda2    (USER_VDD3V3),
		.vssa1	  (VSS),
		.vssa1_2  (VSS),
		.vssa2	  (VSS),
		.vccd1	  (USER_VDD1V8),
		.vccd2	  (USER_VDD1V8),
		.vssd1	  (VSS),
		.vssd2	  (VSS),
		.clock    (clock),
		.gpio     (gpio),
		.mprj_io  (mprj_io),
		.flash_csb(flash_csb),
		.flash_clk(flash_clk),
		.flash_io0(flash_io0),
		.flash_io1(flash_io1),
		.resetb	  (RSTB)
	);

	spiflash #(
		.FILENAME("cf_mcu_boot.hex")
	) spiflash (
		.csb(flash_csb),
		.clk(flash_clk),
		.io0(flash_io0),
		.io1(flash_io1),
		.io2(),
		.io3()
	);

endmodule
`default_nettype wire
