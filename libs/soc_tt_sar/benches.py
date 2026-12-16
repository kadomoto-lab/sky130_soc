"""benches.py: the SAR ADC testbenches of example A, parameterised by the resolution N (libs/soc_tt_sar/tile.yaml
hooks.benches). At N = 8 they are today's 8-bit benches of tt_sar8 to the character (cells.py builds them: tb_tt_sar8_dc,
_vref, _ramp, _ramp_carry, _ctl); a derived ADC (10 bits, another clock, another code readout) builds its own from
the same functions. They are ADC-specific, so they live in this library, not in the kit (plan, newcomer M3): the
kit's generic tile benches (supply current, ena low, pin-model load) are kit/tt/tb.py's.

    import benches as B                                   # or load it by path (cells.py: _load("benches.py"))
    adc = B.Adc(tile_sym="soc_tt_sar/tt_sar8/tt_sar8.sym")              # N = 8, 1.8 V, 10 MHz, 2 sample cycles
    sch = ...                                             # a schematic writer with inst(sym, name, x, y, conns, **props)
    adc.dc(sch, [2, 17, 64, 100, 128, 192, 240, 253], cal=(17, 240))    # instances + the measure code block

What each bench measures (the spec ids are tt_sar8's, libs/soc_tt_sar/tt_sar8/tt_sar8.intent.yaml):
- dc: one conversion per DC input at a code centre: codes c<k>, errmax, cmax, range_ok, inlmax (end-point line),
  tconv (done rising edges 2 and 3), idd / iddabs, irp / irefabs; the sampling measures (ped<k>, ped_spread, vin_min,
  vin_min0, vcm0_err) and the quantisation-free calibrated measures (ea<k>, gain_pct, eamax, ecal<k>, calerr: the
  residual after a two-point calibration at `cal`; w<k>, cwin: the comparator decisions' consistency);
- ramp: a code-transition sweep, one conversion per 1/per_lsb LSB step, code widths w<c> and dnlmax; the readout is a
  tanh threshold (smooth: the step function stalls long transients), and the last code before the sweep's end is
  left out (the offset puts the sweep end inside it: an artefact, not DNL);
- vref: VREFP droop and recovery after the MSB decision (VIN at 2.5 LSB: the MSB trial is rejected);
- ctl: ena gating, a reset in mid-conversion and the recovery.

Timing (dig_sar_ctrl): rst_n released at 150 ns, clk rises at 50 ns + k T; the first edge out of reset (e0, 250 ns)
starts sampling; a conversion is `sample_cycles` + N clocks; conversion k samples from e0 + k C T to e0 + (k C + 2) T
and loads its code at e0 + (k + 1) C T (C the conversion's clocks). Each analog pin goes through the TT pin model (50 Ohm
source, 4.5 pF pad, 500 Ohm mux, 0.5 pF tile side), every bench defines diode_pw2nd_05v5 ahead of the model library
(DIODE_HDR) and includes the standard cells' SPICE (the gate-level controller and glue).
"""
from __future__ import annotations

from dataclasses import dataclass, field

STDSPICE = "$::SKYWATER_STDCELLS/sky130_fd_sc_hd.spice"
STDCELLS = [f".include {STDSPICE}"]
# DIODE_HDR: the antenna diodes (diode_2, and the extracted sky130_fd_pr__diode_pw2nd_05v5 of a post-layout run) as a
# real junction diode with the PDK model's series resistance set to 0. With the PDK's rs (981 / area: 2.26 kOhm in
# series with the 0.68 fF junction, a 1.5 ps time constant) the node between them is stiff, and on a switching digital
# net it stopped the post-layout transient ("timestep too small" at the antenna diode on dout[2]). The subckt is a D
# element on a copy of the PDK's sky130_fd_pr__diode_pw2nd_05v5 model with rs = 0 (every other parameter the PDK's,
# including the corner's ajunction / pjunction multipliers). Checked with ngspice-47 (tt): -0.90 pA at 0.9 V reverse
# (the gmin floor), 5.9 nA at 0.5 V and 2.3 uA at 0.7 V forward, 0.68 fF at 0 V. rs = 0 changes only forward currents
# above ~10 uA, which no diode here carries. A modelling choice, not a workaround: undine-eda #52 keeps the PDK's rs
# and recommends a smaller maxstep instead (the post-layout runs use maxstep 0.05n as well). It is a header code block
# ahead of the model library, so the library's subckt of the same name is the one ngspice ignores ("redefinition ...
# ignored"); the .lib line is the testbench's own, so Undine sets its corner instead of adding one before the header,
# and the .model after it can use the corner's parameters. Every bench measures VCM before the first conversion
# (vcm0): a diode that leaked would pull VCM down through the 500 Ohm pin.
DIODE_HDR = "\n".join([
    "* sky130_fd_pr__diode_pw2nd_05v5 as a real junction diode with rs = 0 (scripts/gen_tt_sar8_cells.py, DIODE_HDR)",
    ".subckt sky130_fd_pr__diode_pw2nd_05v5 N P area=0.4347 perim=2.64",
    "D0 N P dpw2nd_05v5_rs0 area={area} pj={perim}",
    ".ends",
    ".lib $::UNDINE_MODEL_LIB tt",
    "* the PDK's sky130_fd_pr__diode_pw2nd_05v5 model (libs.ref/sky130_fd_pr/spice) with rs = 0",
    ".model dpw2nd_05v5_rs0 d level=3 tlevc=1 area=1e12",
    "+ cj='0.0013459*1e-12*sky130_fd_pr__nfet_01v8__ajunction_mult' mj=0.44 pb=0.729",
    "+ cjsw='3.6001e-011*1e-6*sky130_fd_pr__nfet_01v8__pjunction_mult' mjsw=0.0009 php=0.2",
    "+ cta=0.000792 ctp=1e-005 tpb=0.0012287 tphp=0 js=2.75e-015 jsw=6e-016 n=1.2928 rs=0",
    "+ ik='1.3e-009/1e-12' ikr='0/1e-12' bv=11.7 ibv=0.00106 trs=0 eg=1.05 xti=2.0 tref=30 tcv=0",
    "+ gap1=0.000473 gap2=1110.0"])

# TT analog pin model (tinytapeout.com/specs/analog: pad to ua[] "< 500 ohm", "< 5 pF", 4 mA max). Each analog pin
# is: an ideal source -> R_SRC (the bench source / board) -> the pad node with C_PAD (pad, ESD, bond, most of the
# mux route) -> R_MUX (the analog mux switches + route) -> the tile pin with C_TILE (the mux's tile-side
# junctions and the last route). The 5 pF is placed mostly on the pad side: the pessimistic split for the sampling
# switch, whose charge then has to cross the 500 Ohm.
R_SRC, C_PAD, R_MUX, C_TILE = "50", "4.5p", "500", "0.5p"


def fold(fn: str, terms: list[str]) -> str:
    """fn(fn(a,b),c)...: ngspice's max / min take two arguments."""
    return f"{fn}(" * (len(terms) - 1) + terms[0] + "".join(f",{t})" for t in terms[1:])


@dataclass
class Adc:
    """An N-bit SAR ADC tile in its TT bench environment. tile_sym: the tile's symbol (lib/cell/cell.sym); code: the
    tile ports carrying the code, LSB first (default uo_out[0 .. N-1]); monitors: the monitored uio outputs (done,
    busy, sample, cmp on uio_out[0..3])."""
    tile_sym: str
    n_bits: int = 8
    vrefp: float = 1.8
    vcm: float = 0.9
    t_clk: float = 100e-9
    sample_cycles: int = 2
    code: list[str] = field(default_factory=list)
    monitors: int = 4
    t_set_ahead: float = 400e-9     # a DC input changes this long before the next sample (during the bits)

    def __post_init__(self):
        if not self.code:
            self.code = [f"uo_out[{i}]" for i in range(self.n_bits)]
        if len(self.code) != self.n_bits:
            raise ValueError(f"{len(self.code)} code ports for {self.n_bits} bits")

    @property
    def lsb(self) -> float:
        return self.vrefp / (1 << self.n_bits)

    @property
    def cycles(self) -> int:
        """Clocks per conversion (dig_sar_ctrl: SAMPLE_CYCLES + N)."""
        return self.sample_cycles + self.n_bits

    @property
    def full(self) -> int:
        return (1 << self.n_bits) - 1

    @staticmethod
    def e0() -> float:
        """The first rising clk edge after reset: clk rises at 50n + k*100n; rst_n is released at 150 ns, so the edge
        at 250 ns is the first one the controller sees out of reset (IDLE -> SAMPLE)."""
        return 250e-9

    # ---------------------------------------------------------------------------------------------- environment
    def common(self, sch, vin_value: str, smooth: bool = False, ena: str = "1.8",
               rst: str = "PWL(0 0 150n 0 150.2n 1.8)", r_mux: str = R_MUX) -> None:
        """The tile with its TT environment: VDPWR 1.8 V, the three analog pins through the TT pin model from ideal
        sources, clk 10 MHz, rst_n released at 150 ns, ui_in[0] = ena = 1 (continuous conversion) unless given; the
        code on the code pins as a voltage v(code) (1 V per LSB)."""
        code_net = {p: f"uo{i}" for i, p in enumerate(self.code)}
        conns = {"clk": "clk", "rst_n": "rst_n", "ena": "ena", "ui_in[0]": "ui0",
                 **{f"uo_out[{i}]": code_net.get(f"uo_out[{i}]", f"nc_uo{i}") for i in range(8)},
                 **{f"uio_out[{i}]": code_net.get(f"uio_out[{i}]", f"uio{i}" if i < self.monitors else f"nc_uio{i}")
                    for i in range(8)},
                 **{f"uio_oe[{i}]": f"nc_oe{i}" for i in range(8)},
                 "ua[0]": "vcm_pin", "ua[1]": "vrefp_pin", "ua[2]": "vin_pin", "VDPWR": "VDPWR", "VGND": "0"}
        sch.inst(self.tile_sym, "x_tile", 0, 0, conns)
        v = lambda name, x, y, p, value: sch.inst("devices/vsource.sym", name, x, y, {"p": p, "m": "0"}, value=value,
                                                   savecurrent="false")
        r = lambda name, x, y, a, b, value: sch.inst("devices/res.sym", name, x, y, {"P": a, "M": b}, value=value, m=1)
        c = lambda name, x, y, a, value: sch.inst("devices/capa.sym", name, x, y, {"p": a, "m": "0"}, value=value, m=1)
        v("Vdd", 600, 0, "VDPWR", "1.8")
        for j, (tag, val) in enumerate((("rp", f"{self.vrefp:g}"), ("cm", f"{self.vcm:g}"), ("in", vin_value))):
            node = {"rp": "vrefp", "cm": "vcm", "in": "vin"}[tag]
            y = 300 * (j + 1)
            v(f"V{tag}", 600, y, f"{node}_src", val)
            r(f"Rs{tag}", 750, y, f"{node}_src", f"{node}_pad", R_SRC)
            c(f"Cp{tag}", 850, y, f"{node}_pad", C_PAD)
            r(f"R{tag}", 900, y, f"{node}_pad", f"{node}_pin", r_mux)
            c(f"Ct{tag}", 1000, y, f"{node}_pin", C_TILE)
        half = self.t_clk / 2 * 1e9
        v("Vclk", 1200, 0, "clk", f"PULSE(0 1.8 {half:g}n 0.2n 0.2n {half - 0.2:g}n {self.t_clk * 1e9:g}n)")
        v("Vrst", 1200, 300, "rst_n", rst)
        v("Vena", 1200, 600, "ena", ena)
        v("Vui0", 1200, 900, "ui0", "1.8")
        # TT output load: a few pF of mux / wire on each monitored digital output
        for i in range(self.n_bits):
            sch.inst("devices/capa.sym", f"Cuo{i}", 1500 + 150 * i, 0, {"p": f"uo{i}", "m": "0"}, value="1p", m=1)
        for i in range(self.monitors):
            sch.inst("devices/capa.sym", f"Cuio{i}", 1500 + 150 * i, 300, {"p": f"uio{i}", "m": "0"}, value="1p", m=1)
        # smooth: a tanh threshold instead of u(): the step function's discontinuity can stall a long transient
        # ("timestep too small", tb_tt_sar8_ramp at 45.85 us); the outputs sit at the rails when the code is read
        if smooth:
            func = "+".join(f"{1 << i}*0.5*(1+tanh(20*(v(uo{i})-0.9)))" for i in range(self.n_bits))
        else:
            func = "+".join(f"{1 << i}*u(v(uo{i})-0.9)" for i in range(self.n_bits))
        sch.inst("devices/bsource.sym", "Bcode", 1500, 600, {"p": "code", "m": "0"}, VAR="V", FUNC=func)
        sch.inst("devices/capa.sym", "Ccode", 1800, 600, {"p": "code", "m": "0"}, value="1f", m=1)
        sch.inst("devices/code_shown.sym", "s0", -400, 1600, {}, only_toplevel="false", place="header", value=DIODE_HDR)

    def steps_pwl(self, vins: list[float]) -> str:
        """VIN as a PWL: vins[k] for conversion k, each changed t_set_ahead before conversion k samples."""
        e0, pts, prev = self.e0(), [], None
        for k, vin in enumerate(vins):
            if k:
                ts = e0 + self.cycles * k * self.t_clk - self.t_set_ahead
                pts.append(f"{ts * 1e9:.1f}n {prev:.6f}")
                pts.append(f"{ts * 1e9 + 1:.1f}n {vin:.6f}")
            else:
                pts.append(f"0 {vin:.6f}")
            prev = vin
        return "PWL(" + " ".join(pts) + ")"

    def t_code(self, k: int) -> float:
        """Half a clock after conversion k's code is loaded: when it is read."""
        return self.e0() + (self.cycles * k + self.cycles) * self.t_clk + 50e-9

    # --------------------------------------------------------------------------------------------------- measures
    def sampling_meas(self, n: int, vins: list[float]) -> list[str]:
        """The sampling measures of n back-to-back conversions (conversion k samples from e0 + C k T to
        e0 + (C k + sample_cycles) T):
        - ped<k>: the top plate's voltage 5 ns after SAMPLE falls minus the source voltage (the sampled error: charge
          injection, the bootstrap circuit's kick of the VIN node, incomplete settling); ped_spread = largest -
          smallest over the inputs (its VIN-dependent part is a gain / linearity error, the common part an offset);
        - vin_min / vin_max: the VIN tile pin's extremes while sampling, after the first conversion (the first one
          starts from the power-up state of the top plate), and vin_min0 for the first one;
        - vcm0: VCM at the pin before the first conversion (testbench sanity, see DIODE_HDR)."""
        e0, T, C = self.e0(), self.t_clk, self.cycles
        out = []
        for k in range(n):
            tf = e0 + (C * k + self.sample_cycles) * T
            out.append(f".meas tran ped{k} FIND v(x_tile.top) AT={(tf + 5e-9) * 1e9:.1f}n")
            out.append(f".meas tran pedv{k} param='ped{k}-{vins[k]:.6f}'")
        peds = [f"pedv{k}" for k in range(n)]
        out.append(".meas tran ped_hi param='" + fold("max", peds) + "'")
        out.append(".meas tran ped_lo param='" + fold("min", peds) + "'")
        out.append(".meas tran ped_spread param='ped_hi-ped_lo'")
        out.append(".meas tran ped_abs param='max(abs(ped_hi),abs(ped_lo))'")
        t1, t2 = (e0 + C * T) * 1e9, (e0 + C * n * T) * 1e9
        out.append(f".meas tran vin_min MIN v(vin_pin) FROM={t1:.0f}n TO={t2:.0f}n")
        out.append(f".meas tran vin_max MAX v(vin_pin) FROM={t1:.0f}n TO={t2:.0f}n")
        out.append(f".meas tran vin_min0 MIN v(vin_pin) FROM={e0 * 1e9:.0f}n TO={(e0 + self.sample_cycles * T) * 1e9:.0f}n")
        # (no per-conversion kick measures: phase 1's kick1..7 / kick_max (MAX of par('abs(v(vin_pin)-v(vin_src))'))
        # failed in ngspice and no spec used them; the kick figures come from the saved vin_pin / vin_src waveforms)
        out.append(".meas tran vcm0 AVG v(vcm_pin) FROM=100n TO=150n")
        out.append(f".meas tran vcm0_err param='abs(vcm0-{self.vcm:g})'")
        return out

    def calibrated_meas(self, codes: list[int], cal: tuple[int, int]) -> list[str]:
        """The analog DC error below the LSB, what a two-point calibration at the inputs of codes `cal` leaves of it
        and the codes' consistency with it (investigations/residue_tt_sar8.py --meas evaluates the same lines on any
        run's raw file). Conversion k (test input at the centre of code c = codes[k]) loads its code at
        t_last = e0 + (C k + C) T. Its last comparator strobe is the falling clk edge half a clock before; 1 ns before
        that strobe the C-DAC holds the last trial code T = code | 1 and the top plate sits at VCM + G (VIN_eff - T
        LSB). So
        - vtop<k>, vcms<k>: v(top) and v(ua[0]) at t_last - T / 2 - 1 ns;
        - ea<k> = (vtop - vcms) / LSB + (c<k> | 1) - (c + 0.5): the input the converter effectively resolves minus
          the test input, in LSB, unquantised: the sampling pedestal, the C-DAC's gain (its top plate's parasitic)
          and weight errors and the kickback the earlier strobes left on the floating top plate are in it, the
          comparator's own threshold (and its noise) is not. c<k> | 1 is floor(c<k> / 2 + 0.25) * 2 + 1;
        - gain_pct = 100 (ea_last - ea_0) / (codes[-1] - codes[0]): the end-to-end gain error, uncalibrated (%);
        - eamax = max |ea<k>|: the uncalibrated analog error (offset + gain + INL, without the comparator threshold);
        - ecal<k> = ea<k> minus the line through ea at the two calibration inputs; calerr = max |ecal<k>| over the
          other inputs, the end inputs (extrapolated) included. The calibration inputs' own ecal is 0;
        - w<k> = ea<k> + (c + 0.5) - c<k>: the effective input minus the output code. A comparator with one common
          threshold th gives code = floor(x - th), so every w<k> lies in [th, th + 1); cwin = max w - min w exceeds
          1 LSB only by the decision-to-decision variation of the threshold (or a wrong bit decision)."""
        e0, T, C, LSB = self.e0(), self.t_clk, self.cycles, self.lsb
        n, lo, hi = len(codes), codes[0], codes[-1]
        i0, i1 = codes.index(cal[0]), codes.index(cal[1])
        c0, c1 = cal
        out = [f"* s3 / s17: analog DC error before the last strobe, its residual after a two-point calibration at "
               f"codes {c0} and {c1}, and the codes' consistency with it"]
        for k, c in enumerate(codes):
            ts = e0 + (C * k + C) * T - T / 2 - 1e-9
            out.append(f".meas tran vtop{k} FIND v(x_tile.top) AT={ts * 1e9:.1f}n")
            out.append(f".meas tran vcms{k} FIND v(vcm_pin) AT={ts * 1e9:.1f}n")
            out.append(f".meas tran ea{k} param='(vtop{k}-vcms{k})/{LSB!r}+floor(c{k}/2+0.25)*2+1-{c + 0.5!r}'")
        out.append(f".meas tran gain_pct param='100*(ea{n - 1}-ea0)/{hi - lo}'")
        out.append(".meas tran eamax param='" + fold("max", [f"abs(ea{k})" for k in range(n)]) + "'")
        for k, c in enumerate(codes):
            out.append(f".meas tran ecal{k} param='ea{k}-(ea{i0}+(ea{i1}-ea{i0})*({c - c0})/{c1 - c0})'")
        others = [k for k in range(n) if k not in (i0, i1)]
        out.append(".meas tran calerr param='" + fold("max", [f"abs(ecal{k})" for k in others]) + "'")
        for k, c in enumerate(codes):
            out.append(f".meas tran w{k} param='ea{k}+{c + 0.5!r}-c{k}'")
        ws = [f"w{k}" for k in range(n)]
        out.append(".meas tran cwin param='" + fold("max", ws) + "-" + fold("min", ws) + "'")
        return out

    # ---------------------------------------------------------------------------------------------------- benches
    def dc(self, sch, codes: list[int], cal: tuple[int, int], range_codes: tuple[int, int] = (3, None)) -> None:
        """DC conversions at code centres (VIN = (code + 0.5) LSB), one per conversion, the input changed during
        the previous conversion's bits. range_ok: the first code at most range_codes[0], the last at least
        range_codes[1] (default full scale - 3)."""
        e0, T, C, LSB = self.e0(), self.t_clk, self.cycles, self.lsb
        self.common(sch, self.steps_pwl([(c + 0.5) * LSB for c in codes]))
        n = len(codes)
        stop = e0 + (C * n + 1) * T
        top_hi = self.full - 3 if range_codes[1] is None else range_codes[1]
        meas = [f"* DC inputs at code centres: codes {codes} (VIN = (code + 0.5) * {self.vrefp:g} / {1 << self.n_bits}), "
                "one per conversion",
                f".tran 0.1n {stop * 1e9:.0f}n",
                ".options method=gear reltol=1e-3",
                *STDCELLS,
                ".save v(code) " + " ".join(f"v(uio{i})" for i in range(self.monitors)) + " v(clk) v(vin_pin) "
                "v(vin_src) v(vrefp_pin) v(vcm_pin) v(x_tile.top) i(Vdd) i(Vrp)"]
        errs, cs = [], []
        for k, c in enumerate(codes):
            meas.append(f".meas tran c{k} FIND v(code) AT={self.t_code(k) * 1e9:.1f}n")
            cs.append(f"c{k}")
            errs.append(f"abs(c{k}-{c})")
        meas.append(".meas tran errmax param='" + fold("max", errs) + "'")
        meas.append(".meas tran cmax param='" + fold("max", cs) + "'")
        meas.append(f".meas tran range_ok param='(c0<={range_codes[0]})*(c{n - 1}>={top_hi})'")
        # INL estimate: deviation from the end-point line through (code0, c0) and (code_last, c_last)
        c0, cl = codes[0], codes[-1]
        inl = [f"abs(c{k}-(c0+(c{n - 1}-c0)*({c}-{c0})/{cl - c0}))" for k, c in enumerate(codes)]
        meas.append(".meas tran inlmax param='" + fold("max", inl) + "'")
        # conversion time: done (uio_out[0]) rising edges 2 and 3
        meas.append(".meas tran td2 WHEN v(uio0)=0.9 RISE=2")
        meas.append(".meas tran td3 WHEN v(uio0)=0.9 RISE=3")
        meas.append(".meas tran tconv param='td3-td2'")
        meas.append(f".meas tran idd AVG i(Vdd) FROM={(e0 + C * T) * 1e9:.0f}n TO={(stop - T) * 1e9:.0f}n")
        meas.append(".meas tran iddabs param='-idd'")
        # the reference's average current (charge the C-DAC takes from VREFP per second; not part of VDPWR)
        meas.append(f".meas tran irp AVG i(Vrp) FROM={(e0 + C * T) * 1e9:.0f}n TO={(stop - T) * 1e9:.0f}n")
        meas.append(".meas tran irefabs param='abs(irp)'")
        meas += self.sampling_meas(n, [(c + 0.5) * LSB for c in codes])
        meas += self.calibrated_meas(codes, cal)
        sch.inst("devices/code_shown.sym", "s1", 0, 1600, {}, only_toplevel="false", value="\n".join(meas))

    def vref(self, sch) -> None:
        """VREFP droop and recovery: VIN near 0 (code 2) so the MSB trial is rejected and half the units switch back;
        VREFP at the tile pin, and its error against the settled value at the strobe (falling clk edge) of the
        next bit's trial. Conversion 1 (the first after a full hold phase): its MSB trial cycle starts at edge
        e0 + (C + sample_cycles) T, the next bit's trial (MSB rejected: the largest VREFP charge step) one clock later,
        strobed half a clock after that."""
        e0, T, C, LSB = self.e0(), self.t_clk, self.cycles, self.lsb
        self.common(sch, f"{2.5 * LSB:.6f}")
        t13 = e0 + (C + self.sample_cycles + 1) * T
        ts = e0 + (C + self.sample_cycles + 1.5) * T
        stop = e0 + (2 * C + 1) * T
        meas = ["* VREFP droop after the MSB decision (VIN = 2.5 LSB: MSB rejected), clk 10 MHz, 500 Ohm + sar_decap",
                f".tran 0.05n {stop * 1e9:.0f}n",
                ".options method=gear reltol=1e-3",
                *STDCELLS,
                ".save v(vrefp_pin) v(vcm_pin) v(clk) v(x_tile.top) v(code) v(uio2) v(uio3) i(Vrp)",
                # the reference's settled value before the next bit's switching (end of the MSB cycle) and at the strobe
                f".meas tran vpre FIND v(vrefp_pin) AT={(t13 - 1e-9) * 1e9:.1f}n",
                f".meas tran vmin MIN v(vrefp_pin) FROM={t13 * 1e9:.1f}n TO={(ts) * 1e9:.1f}n",
                f".meas tran vstb FIND v(vrefp_pin) AT={(ts - 0.5e-9) * 1e9:.1f}n",
                f".meas tran vend FIND v(vrefp_pin) AT={(t13 + T - 1e-9) * 1e9:.1f}n",
                ".meas tran droop param='vpre-vmin'",
                ".meas tran vref_err param='max(abs(vstb-vend),abs(vstb-vpre))'",
                f".meas tran vcm_min MIN v(vcm_pin) FROM={t13 * 1e9:.1f}n TO={ts * 1e9:.1f}n",
                f".meas tran vcm_max MAX v(vcm_pin) FROM={t13 * 1e9:.1f}n TO={ts * 1e9:.1f}n",
                f".meas tran qref INTEG i(Vrp) FROM={t13 * 1e9:.1f}n TO={(t13 + T) * 1e9:.1f}n",
                f".meas tran c1 FIND v(code) AT={(e0 + (2 * C + 0.5) * T) * 1e9:.1f}n"]
        sch.inst("devices/code_shown.sym", "s1", 0, 1600, {}, only_toplevel="false", value="\n".join(meas))

    def ramp(self, sch, lo: float, hi: float, per_lsb: int = 4, codes: list[int] | None = None) -> None:
        """Code-transition sweep: VIN steps by 1/per_lsb LSB per conversion from code lo to hi; every conversion's code
        is measured; DNL from the number of conversions per code (each code's width in steps). codes: the codes whose
        width is measured (default lo+1 .. hi-2: the last code before hi is left out, the sweep ends inside it)."""
        e0, T, C, LSB = self.e0(), self.t_clk, self.cycles, self.lsb
        n = int((hi - lo) * per_lsb) + 1
        self.common(sch, self.steps_pwl([(lo + k / per_lsb) * LSB for k in range(n)]), smooth=True)
        stop = e0 + (C * n + 1) * T
        meas = [f"* ramp: VIN from code {lo} to {hi} in {1 / per_lsb} LSB steps, one conversion per step ({n} conversions)",
                f".tran 0.1n {stop * 1e9:.0f}n",
                ".options method=gear reltol=1e-3",
                *STDCELLS,
                ".save v(code) v(vin_pin) v(uio0)"]
        for k in range(n):
            meas.append(f".meas tran r{k} FIND v(code) AT={self.t_code(k) * 1e9:.1f}n")
        # DNL per code c in [lo+1, hi-2]: width = number of steps converting to c, divided by per_lsb, minus 1. The
        # last code before hi is left out: with the ADC's ~+0.6 LSB offset the sweep ends inside it (a first run read
        # it as -0.5 LSB wide: an artefact of the sweep end, not of the ADC)
        dnl_terms = []
        for c in (codes or range(int(lo) + 1, int(hi) - 1)):
            cnt = "+".join(f"(abs(r{k}-{c})<0.5)" for k in range(n))
            meas.append(f".meas tran w{c} param='({cnt})/{per_lsb}-1'")
            dnl_terms.append(f"abs(w{c})")
        meas.append(".meas tran dnlmax param='" + fold("max", dnl_terms) + "'")
        sch.inst("devices/code_shown.sym", "s1", 0, 1600, {}, only_toplevel="false", value="\n".join(meas))

    def ctl(self, sch, code: int = 100) -> None:
        """ena gating, the first conversion, a reset in mid-conversion and the recovery (the glue's ena gate and rst_n
        path with the real controller): ena low for the first 1.2 us (ui_in[0] high): no conversion may start; ena
        high: the first code; rst_n pulsed low in the middle of the second conversion: busy and the code drop to 0 at
        once; after the release: a correct code. Timed for a 10-clock conversion at 10 MHz."""
        self.common(sch, f"{(code + 0.5) * self.lsb:.6f}", ena="PWL(0 0 1200n 0 1200.2n 1.8)",
                    rst="PWL(0 0 150n 0 150.2n 1.8 2620n 1.8 2620.2n 0 2800n 0 2800.2n 1.8)")
        meas = [f"* ena gating, first conversion, reset in mid-conversion and recovery; VIN = {code + 0.5:g} LSB",
                ".tran 0.1n 4000n",
                ".options method=gear reltol=1e-3",
                *STDCELLS,
                ".save v(code) v(uio0) v(uio1) v(uio2) v(clk) v(vcm_pin) v(vin_pin) v(vrefp_pin)",
                ".meas tran busy_dis MAX v(uio1) FROM=200n TO=1240n",
                ".meas tran samp_dis MAX v(uio2) FROM=200n TO=1240n",
                ".meas tran c_en FIND v(code) AT=2300n",
                ".meas tran busy_rst FIND v(uio1) AT=2760n",
                ".meas tran c_rst FIND v(code) AT=2760n",
                ".meas tran c_rec FIND v(code) AT=3900n",
                f".meas tran ctl_ok param='(busy_dis<0.2)*(samp_dis<0.2)*(abs(c_en-{code})<=1)*(busy_rst<0.2)*(c_rst<0.5)"
                f"*(abs(c_rec-{code})<=1)'"]
        sch.inst("devices/code_shown.sym", "s1", 0, 1600, {}, only_toplevel="false", value="\n".join(meas))
