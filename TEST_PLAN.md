# Rev A bring-up checklist

A Rev A board was bench-tested successfully with a SynthHD. Use this
checklist when bringing up another board or changing the reference source.

Record the source model and loaded output level, the supply voltage, the
TP1 and TP2 readings, and the SynthHD settings. Use TP3 as the probe ground.

1. **Unpowered inspection.** Check D1 orientation (band toward the RF line), U1
   orientation (two pins toward R6, one toward the bottom edge), SMA and
   terminal soldering, and that no +6 V to GND short exists across J3.
   Ohmmeter checks (J3 open): J1 centre to GND about 154 ohm
   (R1 in parallel with R2 + R3). At J2, the reading with the positive
   lead on the centre pin can change as the bias capacitors charge.
   Reversing the leads can forward-bias D1 and give a low reading.
2. **Bias only.** Feed 6 V into J3 with nothing on J1 or J2. Expect
   1.65 V +/-3 % at TP1 and TP2. Expected board current at 6 V is about
   0.64 mA. With the board on its own supply, vary it from 5.5 V to 6.5 V
   and check for less than 2 mV of change at TP1 after settling.
3. **Signal without the SynthHD.** Connect a 50 ohm, 10 MHz sine source to J1.
   Set 0 V DC offset and +13 dBm into 50 ohm (2.83 Vpp across the load).
   Use a 10x high-impedance probe at TP2 to avoid loading the bias.
   Expect a clean sine, about 2.0 Vpp, about 0.65 V min and 2.65 V max.
   Record the minimum, maximum, and peak-to-peak voltage.
4. **Power-up transient.** Keep J2 disconnected from the SynthHD. With
   the reference source active, capture TP2 while switching the 6 V on.
   Record the minimum voltage and settling time. D1 limits the negative
   swing, and the model gives a nominal bias time constant of 44 ms.
5. **Connect the SynthHD PRO.** Remove any external 50 ohm terminator from
   its REF input. Power both units from the shared 6 V adapter and let the bias
   settle before connecting J2. Configure external reference at 10 MHz
   (`x0` and `*10.000` over serial) and save the setting. Connect J2 to REF,
   confirm lock, and compare the SynthHD output frequency against the source
   with a counter. Check that TP1 stays within about 0.1 V of its unloaded value.
   During bench power cycling, disconnect J2 from REF before switching off the 6 V.
   [Windfreak serial API reference][windfreak-api]
6. **Phase noise (optional).** Measure the SynthHD output phase noise with the
   board in the reference path. To check sensitivity to supply ripple, inject
   a small ripple on the 6 V rail and check for spurs at that offset.

[windfreak-api]: https://windfreaktech.com/wp-content/uploads/2016/12/WFT_SerialProgramming_API_10b.pdf
