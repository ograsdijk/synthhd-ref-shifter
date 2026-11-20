# Bring-up test plan - not yet performed

1. **Unpowered inspection.** Check D1 orientation (band toward the RF line), U1
   orientation (two pins toward R6, one toward the bottom edge), SMA and
   terminal soldering, and that no +6 V to GND short exists across J3.
   Ohmmeter checks (J3 open): J1 centre to GND about 154 ohm
   (R1 300 parallel R2 + R3 = 318). J2 centre to GND slowly rises toward about
   14 k (R4 + R8 + R6 + R7) as the meter charges C2/C5 (44 uF), with the red lead
   on the centre pin; reversed leads forward-bias D1 and read low.
2. **Bias only.** Feed 6 V into J3 with nothing on J1 or J2. Expect
   1.65 V +/-3 % at TP1 and TP2. Expected board current at 6 V is about 0.64 mA. Step the supply
   between 5.5 V and 6.5 V: TP1 should move by less than 2 mV (the old divider
   moved 270 mV).
3. **Signal without the SynthHD.** Connect a 50 ohm, 10 MHz sine source to J1.
   Set 0 V DC offset and +13 dBm into 50 ohm (2.83 Vpp across the load).
   Probe TP2
   with a 10x high-impedance probe (not a 50 ohm scope input, which would load
   the bias). Expect a clean sine, about 2.0 Vpp, about 0.65 V min and 2.65 V max.
   Record min, max, Vpp and the supply voltage.
4. **Power-up transient.** With the reference source connected, capture TP2 while switching
   the 6 V on. The minimum should not go below about -0.35 V (D1 clamp) and the
   waveform should settle within about 200 ms (44 ms time constant).
5. **Connect the SynthHD PRO.** Remove any external 50 ohm terminator from its
   REF input. Power it from the same 6 V adapter as J3. Set the reference to
   external, 10 MHz (`x0`, then the reference frequency command) and save.
   Confirm lock and compare the output frequency against the reference source with a
   counter. With the SynthHD connected, TP1 should stay within about 0.1 V of
   its unloaded value; a larger shift means its REF input draws more DC than
   expected.
6. **Phase noise comparison with an FS740 (optional).** Measure the SynthHD output phase noise with this
   board, and again with the FS740 PULSE output (10 MHz, 50 % duty) through a
   50 ohm feedthrough terminator. If they are the same, either source is fine.
   To confirm the bias is not a contributor, inject a little ripple on the 6 V
   supply and check that no spurs appear at that offset.

Record the source model and output level, supply voltage, TP1/TP2 readings and
SynthHD settings.
