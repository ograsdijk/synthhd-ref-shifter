# Design notes - SynthHD Ref Shifter Rev A

## 1. Interface facts

The input design point is a 10 MHz sine centered at 0 V from a 50 ohm
source, at +13 dBm into 50 ohm. The FS740 is the example used for the
source-level tolerance and phase-noise calculations below.

| Quantity | Value | Source |
|---|---|---|
| FS740 rear 10 MHz output | +13 dBm +/-1.5 dB into 50 ohm (2.83 Vpp nominal), DC coupled, 50 ohm source, +/-5 VDC reverse protection | [SRS FS740 manual][fs740], "10 MHz Output" |
| FS740 PULSE output (alternative) | 1 mHz-25 MHz, +5 V CMOS, 50 ohm source, <50 ps rms jitter | same, "Pulse Output" |
| SynthHD PRO v1.4 supply | 5.5 / 6 / 6.5 V min/typ/max, 800 mA typ (370 mA per channel), 2.75 x 0.65 mm barrel | [Windfreak SynthHD PRO downloads][windfreak], v1.4 datasheet, section 1.1 |
| SynthHD PRO v1.4 external reference | 10-110 MHz, +10 dBm typ | same |
| SynthHD PRO v2 (for reference) | 5 V supply, +10 dBm ref, keep below 3.3 Vpp | [Windfreak SynthHD PRO downloads][windfreak], v2 datasheet |
| REF input lower limit 0 V | From the user's experience. Not stated in either Windfreak datasheet | - |
| REF input impedance | High impedance; the user's existing practice is an external 50 ohm termination | user |
| SynthHD PRO v1.4 PLL | ADF5356 (60 kHz loop filter), REFINA single-ended 0.4 V p-p to AVDD p-p, self-biased at AVDD/2, input current +/-100 uA, abs. max -0.3 V to AVDD + 0.3 V | [Windfreak phase-noise comparison][phase-noise] and [ADF5356 datasheet][adf5356] |
| TLV431B reference | 1.240 V, TLV431BI 1.221-1.265 V over temperature, 100 uA min cathode current, 6 V max cathode voltage, ~200-270 nV/rtHz equivalent input noise | [TI TLV431 datasheet][tlv431] (SLVS139Z) |
| FS740 phase noise | < -130 dBc/Hz at 10 Hz offset (OCXO and rubidium timebases) | [SRS FS740 manual][fs740] |

The REF SMA is "REF In/Out": in internal-reference mode the SynthHD drives its
own 10 or 27 MHz out of this port. Set it to external (`x0`) and save the setting.

## 2. Circuit

1. **3 dB pi pad (R1 300, R2 18, R3 300).** Brings +13 dBm down to +10 dBm
   (Windfreak's typical level), so the modeled high input level (+14.5 dBm) still
   fits inside 0-3.3 V. With R4 as its load, the pad presents 50.5 ohm to the
   source. Basic-class 300 ohm parts are used instead of the E96 294 ohm;
   the loss is still 3.00 dB.
2. **C1 100 nF DC block.** Its 32 kHz corner into 50 ohm is far below 10 MHz.
3. **R4 49.9 ohm termination to VBIAS.** VBIAS is an RF ground (C2 and C5,
   22 uF each, in parallel with C3 100 nF), so the source sees 50 ohm while
   the REF pin sits at VBIAS DC.
   No DC flows in R4 because C1 blocks it and the SynthHD input is high impedance.
4. **Regulated bias: U1 TLV431B shunt reference.** R5 6.8 k feeds it from
   +6 V; R6 3.3 k / R7 10 k set VREF = 1.24 V x (1 + 3.3/10) = 1.65 V, the
   ADF5356's own AVDD/2 input bias point. Cathode current is 0.37 mA at 5.0 V
   and 0.59 mA at 6.5 V, above the 100 uA minimum. VREF does not depend on the
   supply: the shunt's dynamic impedance (0.25 ohm typ, x 1.33 with the
   setpoint divider) against R5 attenuates supply ripple by about 86 dB.
   The TLV431 cathode is limited to 6 V, but it only ever sees 1.65 V.
5. **R8 1 k + C2/C5 2 x 22 uF filter, C3 100 nF.** VBIAS draws no DC (C1 blocks
   it and the SynthHD input is high impedance), so R8 costs no accuracy. The
   1 k x 44 uF pole is at 3.6 Hz and removes the reference's own noise (about
   0.2-0.3 uV/rtHz, SLVS139Z Figure 5-12, x 1.33). C3 keeps VBIAS an RF ground
   for the termination. R8 also keeps the large capacitance off the TLV431
   cathode: Figure 5-18 shows that 10 nF to 0.5 uF directly on the cathode can
   oscillate, while the device is stable with no load capacitor.
6. **D1 RB751S40 (2 pF) cathode to REF_OUT, anode to GND.** In operation it is
   reverse biased (REF_OUT never goes below about 0.3 V). During the first
   ~150 ms after power-up, before VBIAS settles (44 ms time constant), it
   clamps the swing at about -0.3 V rather than -1 V. Its 2 pF is 8 k ohm at
   10 MHz, negligible next to 50 ohm.
7. **J3 +6 V input, C4 1 uF.** Feeds the reference. At 6 V, nominal board
   current is (6 V − 1.65 V) / 6.8 kΩ, or about 0.64 mA. Take
   it from the same adapter as the SynthHD PRO, split off-board. Anything from
   5.0 V to 6.5 V works.

### Why regulate the bias

A DC shift dV on a sine of peak A moves its zero crossings by dV / A radians.
Here A = 1.0 V, so 1 mV of bias movement is 1 mrad of reference phase, and the
SynthHD's PLL multiplies it by N (60 dB at 10 GHz) inside its loop bandwidth.
The previous 27 k / 10 k divider passed 27 % of any supply change below 20 Hz
straight into the bias. With the TLV431 the bias no longer follows the supply.

Estimated bias noise at the REF pin (typical TLV431 data, not measured):

| Offset | TLV431 at VREF | After 3.6 Hz filter | Phase noise from bias | FS740 spec |
|---|---|---|---|---|
| 10 Hz | ~360 nV/rtHz | ~120 nV/rtHz | about -141 dBc/Hz | < -130 dBc/Hz |
| 100 Hz | ~270 nV/rtHz | ~10 nV/rtHz | about -163 dBc/Hz | - |
| 1 kHz | ~270 nV/rtHz | ~1 nV/rtHz | negligible | - |

So the bias adds well below the FS740's own 10 Hz phase noise and is
negligible further out. R8's thermal noise (4 nV/rtHz) is also negligible.

### Voltage window at REF_OUT (computed by `scripts/check_design.py`)

VBIAS nominal 1.649 V. Worst case 1.52 V to 1.79 V covers the TLV431BI full
temperature range (1.221-1.265 V), 1 % resistors, and +/-100 uA of ADF5356 REFIN
input current flowing through R8 (+/-0.1 V). It is the same at any supply from
5.0 V to 6.5 V.

| Case | REF_OUT |
|---|---|
| Nominal (+13 dBm) | 2.00 Vpp, 0.65 V to 2.65 V |
| Modeled extremes (+14.5 dBm, all tolerances) | 0.33 V to 2.98 V |

The 0.2 V to 3.1 V window the check enforces stays clear of 0 V and of the
ADF5356's 3.3 V p-p input limit (absolute maximum AVDD + 0.3 V).

## 3. Layout

- Two layers, GND poured on both, stitching vias on a 4 mm grid plus one via
  beside every SMD ground pad. Through-hole pads use thermal spokes so JLCPCB's
  THT soldering wets properly.
- The RF line is 0.6 mm wide and about 35 mm long. At 10 MHz the guided
  wavelength on FR-4 is about 16 m, so the line is electrically short and is not
  built as a 50 ohm line.
- J1 and J2 are BAT Wireless BWSMA-KWE-Z001 right-angle THT SMA jacks on KiCad's
  stock footprint, which matches the vendor drawing (5.1 mm square leg pitch,
  1.4 mm holes). Both barrels point straight out of the side edges and overhang
  them by about 7.5 mm.
- SMA mating clearance (vendor drawing; asserted by `check_design.py`): the barrel
  axis is 6.4 mm above the board, and the 6 mm body face is 1.5 mm inside the
  edge. The barrel runs 8.5 mm beyond the body with threads on its outer 5.5 mm,
  so the threads start 1.5 mm past the board edge. A mated plug's 8 mm coupling
  nut (9.24 mm across corners, radius 4.6 mm) and an 8 mm torque wrench sit
  entirely off the board. The nut would clear the board surface even if it
  overlapped it, because the axis is 6.4 mm up.
- J3 is a DORABO DB128L 5.08 mm terminal block on a project-local footprint
  (`hardware/RefShifter.pretty`, made by `scripts/gen_footprints.py`). It is
  the stock Phoenix MKDS-1,5-2-5.08 geometry with the drill changed from 1.3 mm
  to the vendor's 1.6 mm, because the 0.8 x 1.05 mm pin has a 1.32 mm diagonal
  and would not fit a 1.3 mm hole. Wire entry faces the bottom edge.
  Pin 1 (left, square pad) is +6 V.
- The bias network sits between the RF line and J3: U1 (SOT-23), its setpoint
  resistors R6/R7, the feed resistor R5 on the +6 V rail, and R8 feeding the
  VBIAS bus (C3, C2, C5, TP1) that R4 returns to. C4 decouples +6 V at J3.
- Four M3 holes on GND, at 3.5 mm from each corner.

## 4. Use

- Unscrew or omit any external 50 ohm terminator at the SynthHD.
- Feed J3 from the same 6 V adapter as the SynthHD (split off-board). Observe
  polarity: there is no reverse protection. Reversed, U1 conducts as a diode
  through R5 and the bias goes to about -0.7 V, and the SynthHD would also be
  reverse-powered from the shared supply.
- A shielded enclosure is not required at these levels. If used, the SMA
  barrels need panel cut-outs.

## 5. No-circuit alternative

The FS740 PULSE output set to 10 MHz, 50 % duty gives a 0 to 2.5 V square wave
into 50 ohm, which already meets the 0 V minimum. Its <50 ps rms jitter is
specified but its close-in phase noise is not. Comparing SynthHD output phase
noise with both sources would show whether this board is needed at all.

[fs740]: https://www.thinksrs.com/downloads/PDFs/Manuals/FS740m.pdf
[windfreak]: https://windfreaktech.com/product/microwave-signal-generator-synthhd-pro/
[phase-noise]: https://windfreaktech.com/wp-content/uploads/2018/08/WFTSynthHD1_4Phasenoise.pdf
[adf5356]: https://www.analog.com/media/en/technical-documentation/data-sheets/adf5356.pdf
[tlv431]: https://www.ti.com/lit/ds/symlink/tlv431.pdf
