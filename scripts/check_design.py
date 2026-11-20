"""Independent assertions on the finished PCB and the circuit's voltage window.

Run with KiCad's bundled Python. ERC/DRC prove the board matches the schematic;
this proves the schematic is the circuit we meant: exact pad membership of every
signal net, the clamp diode's and reference's pinning, SMA mating clearance,
connector overhang, fresh plane fill, the TLV431 operating point, and the REF_OUT
swing over reference, resistor and source-level tolerances.
"""
import math
import os
import sys
from itertools import product

import pcbnew

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import design

HERE = os.path.dirname(os.path.abspath(__file__))
PCB = os.path.join(HERE, "..", "hardware", design.PROJECT + ".kicad_pcb")
MM = pcbnew.ToMM

EXPECTED = {
    "/RF_IN": {"J1.1", "R1.1", "R2.1"},
    "/PAD_OUT": {"R2.2", "R3.1", "C1.1"},
    "/REF_OUT": {"C1.2", "R4.1", "D1.1", "J2.1", "TP2.1"},
    "/VBIAS": {"R4.2", "R8.2", "C3.1", "C2.1", "C5.1", "TP1.1"},
    "/VREF": {"R5.2", "R8.1", "R6.1", "U1.2"},
    "/VFB": {"R6.2", "R7.1", "U1.1"},
    "/+6V": {"J3.1", "C4.1", "R5.1", "TP4.1"},
}
# SynthHD PRO v1.4 datasheet: supply 5.5 / 6 / 6.5 V (5.0 V checked as a margin case).
SUPPLY = (5.0, 5.5, 6.0, 6.5)
# Nominal 50 ohm source level and modeled endpoints.
SOURCE_DBM = (11.5, 13.0, 14.5)
WINDOW = (0.2, 3.1)
# TLV431BI (TI SLVS139Z, 5.7): VREF 1.221-1.265 V over -40 to 85 C, Iref 0.5 uA max,
# minimum cathode current 100 uA, cathode voltage 6 V max.
VREF_TLV431 = (1.221, 1.24, 1.265)
IREF_MAX = 0.5e-6
IK_MIN = 100e-6
R_TOL = 0.01
# Apply the full ADF5356 REFINA current limit at the REF connector.
I_REFIN = 100e-6


def val(ref):
    s = next(c["value"] for c in design.COMPONENTS if c["ref"] == ref)
    s = s.lower().split()[0]
    mult = {"k": 1e3, "n": 1e-9, "u": 1e-6}
    return float(s[:-1]) * mult[s[-1]] if s[-1] in mult else float(s)


def par(a, b):
    return a * b / (a + b)


def rf_response(dbm, r1, r2, r3, r4):
    """Return input impedance and output peak voltage for a 50 ohm source."""
    load = par(r3, r4)
    zin = par(r1, r2 + load)
    source_peak = 2 * math.sqrt(2 * 10 ** (dbm / 10) / 1000 * 50)
    return zin, source_peak * zin / (50 + zin) * load / (r2 + load)


def main():
    failures = []
    b = pcbnew.LoadBoard(PCB)
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())

    members = {}
    for p in b.GetPads():
        if p.GetNumber():
            members.setdefault(p.GetNetname(), set()).add(
                f"{p.GetParentFootprint().GetReference()}.{p.GetNumber()}")
    for net, want in EXPECTED.items():
        got = members.get(net, set())
        print(f"{net:10s} {sorted(got)}")
        if got != want:
            failures.append(f"{net}: pads {sorted(got)}, expected {sorted(want)}")
    gnd = members.get("/GND", set())
    for must in ("R1.2", "R3.2", "R7.2", "U1.3", "C2.2", "C3.2", "C4.2", "C5.2", "D1.2",
                 "J1.2", "J2.2", "J3.2"):
        if must not in gnd:
            failures.append(f"{must} is not on GND")

    # RB751S40T1G pin 1 is the cathode (polarity band). Cathode must face REF_OUT.
    d1 = b.FindFootprintByReference("D1")
    k = next(p for p in d1.Pads() if p.GetNumber() == "1")
    if k.GetNetname() != "/REF_OUT":
        failures.append("D1 cathode is not on REF_OUT")
    # TLV431 DBZ: pin 1 REF, pin 2 cathode, pin 3 anode (SLVS139Z Table 4-1).
    u1 = {p.GetNumber(): p.GetNetname() for p in b.FindFootprintByReference("U1").Pads()}
    if u1 != {"1": "/VFB", "2": "/VREF", "3": "/GND"}:
        failures.append(f"U1 pins {u1}")

    # A mated SMA plug must tighten fully. BWSMA-KWE-Z001 drawing: barrel axis 6.4 mm
    # above the board, 8.5 mm barrel beyond the 6 mm body, threads on its outer
    # 5.5 mm. A plug coupling nut is 8 mm hex (9.24 mm across corners).
    axis_h, barrel, thread, nut_r = 6.4, 8.5, 5.5, 9.24 / 2
    if nut_r >= axis_h:
        failures.append("SMA plug nut would reach the board surface")
    for ref, edge in (("J1", 0.0), ("J2", design.BOARD_W)):
        cx = MM(b.FindFootprintByReference(ref).GetPosition().x)
        face_inset = abs(cx - edge) - 3.0           # body face to board edge
        thread_start = (barrel - thread) - face_inset  # threads begin this far past the edge
        print(f"{ref} body face {face_inset:.2f} mm inside edge; threads start "
              f"{thread_start:.2f} mm beyond it; axis {axis_h} mm above board")
        if thread_start < 0.5:
            failures.append(f"{ref}: plug nut would overlap the board")

    # Both SMA barrels must overhang their board edge.
    for ref, edge, sign in (("J1", 0.0, -1), ("J2", design.BOARD_W, +1)):
        f = b.FindFootprintByReference(ref)
        xs = [MM(g.GetBoundingBox().GetLeft() if sign < 0 else g.GetBoundingBox().GetRight())
              for g in f.GraphicalItems() if g.GetLayer() == pcbnew.F_CrtYd]
        reach = min(xs) if sign < 0 else max(xs)
        print(f"{ref} courtyard reaches x = {reach:.2f} (edge {edge})")
        if (reach - edge) * sign < 3.0:
            failures.append(f"{ref} barrel does not clear the board edge")

    for z in b.Zones():
        for layer in (pcbnew.F_Cu, pcbnew.B_Cu):
            if z.IsOnLayer(layer):
                area = z.GetFilledPolysList(layer).Area() / 1e12
                print(f"GND fill {b.GetLayerName(layer)}: {area:.0f} mm^2")
                if area < 0.5 * design.BOARD_W * design.BOARD_H:
                    failures.append(f"GND fill on {b.GetLayerName(layer)} is only {area:.0f} mm^2")

    # Voltage window at REF_OUT over supply and source tolerance.
    rs, rp1, rp2, rt = val("R2"), val("R1"), val("R3"), val("R4")
    zin, vpk = rf_response(SOURCE_DBM[1], rp1, rs, rp2, rt)
    print(f"pad input impedance {zin:.1f} ohm")
    if abs(zin - 50) > 2.5:
        failures.append(f"pad input impedance {zin:.1f} ohm")
    # Bias: TLV431 setpoint with reference and 1 % resistor tolerance, plus the
    # ADF5356 input current through R8 and R4.
    r5, r6, r7, r8 = val("R5"), val("R6"), val("R7"), val("R8")
    limits = (1 - R_TOL, 1 + R_TOL)
    vbs = []
    for vr, k6, k7, iref in product(VREF_TLV431, limits, limits, (0, IREF_MAX)):
        vbs.append(vr * (1 + r6 * k6 / (r7 * k7)) + iref * r6 * k6)
    vb_nom = VREF_TLV431[1] * (1 + r6 / r7)
    bias_drop = I_REFIN * r8 * limits[-1]
    print(f"VBIAS nominal {vb_nom:.3f} V; worst case "
          f"{min(vbs) - bias_drop:.3f} to {max(vbs) + bias_drop:.3f} V")
    for vs in SUPPLY:
        for k5 in limits:
            ik = ((vs - max(vbs)) / (r5 * k5)
                  - max(vbs) / ((r6 + r7) * limits[0]) - I_REFIN - IREF_MAX)
            if ik < IK_MIN * 1.5:
                failures.append(f"TLV431 cathode current {ik * 1e6:.0f} uA at {vs} V")
        if vs in (SUPPLY[0], SUPPLY[-1]):
            print(f"TLV431 cathode current at {vs} V: {((vs - vb_nom) / r5 - vb_nom / (r6 + r7)) * 1e3:.2f} mA")
    print(f"nominal: VBIAS {vb_nom:.3f} V, {2 * vpk:.2f} Vpp, "
          f"{vb_nom - vpk:.2f} to {vb_nom + vpk:.2f} V")
    # The highest source level sets the extreme steady-state voltages.
    peak_with_dc_drop = max(
        rf_response(SOURCE_DBM[-1], rp1 * k1, rs * k2, rp2 * k3, rt * k4)[1]
        + bias_drop + I_REFIN * rt * k4
        for k1, k2, k3, k4 in product(limits, repeat=4)
    )
    lo, hi = min(vbs) - peak_with_dc_drop, max(vbs) + peak_with_dc_drop
    print(f"worst case REF_OUT: {lo:.2f} to {hi:.2f} V (window {WINDOW[0]} to {WINDOW[1]} V)")
    if lo < WINDOW[0] or hi > WINDOW[1]:
        failures.append(f"REF_OUT swing {lo:.2f}..{hi:.2f} V leaves {WINDOW}")
    cf = val("C2") + val("C5") + val("C3")
    fc = 1 / (2 * math.pi * r8 * cf)
    print(f"bias filter: {r8:.0f} ohm x {cf * 1e6:.1f} uF, corner {fc:.2f} Hz, "
          f"settling time constant {r8 * cf * 1e3:.0f} ms")
    if fc > 5:
        failures.append(f"bias filter corner {fc:.1f} Hz")

    if failures:
        print("FAIL:\n  " + "\n  ".join(failures))
        raise SystemExit(1)
    print("check_design: all assertions passed")


if __name__ == "__main__":
    main()
