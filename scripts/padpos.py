"""Pad coordinates derived from design.py placement, so routes never hand-derive them."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import design

# Pad offsets in footprint space, keyed by footprint name. Values copied from the
# KiCad 10.0.6 stock footprints; gen_pcb.py asserts them against the loaded pads.
_FP = {
    "R_0603_1608Metric": {"1": (-0.825, 0), "2": (0.825, 0)},
    "C_0603_1608Metric": {"1": (-0.775, 0), "2": (0.775, 0)},
    "C_0805_2012Metric": {"1": (-0.95, 0), "2": (0.95, 0)},
    "D_SOD-523": {"1": (-0.7, 0), "2": (0.7, 0)},
    "SOT-23": {"1": (-0.9375, -0.95), "2": (-0.9375, 0.95), "3": (0.9375, 0)},
    "SMA_BAT_Wireless_BWSMA-KWE-Z001": {"1": (0, 0)},
    "TerminalBlock_DB128L-5.08_1x02_P5.08mm_Horizontal": {"1": (0, 0), "2": (5.08, 0)},
    "TestPoint_Pad_D1.5mm": {"1": (0, 0)},
    "MountingHole_3.2mm_M3_Pad_Via": {"1": (0, 0)},
}

BY_REF = {c["ref"]: c for c in design.COMPONENTS}


def pad(ref, num):
    """Absolute (x, y) of one pad, in board coordinates."""
    c = BY_REF[ref]
    px, py = _FP[c["fp"].split(":")[1]][str(num)]
    x, y, rot, _ = c["pcb"]
    a = math.radians(rot)
    # KiCad footprint rotation is counter-clockwise on a y-down canvas.
    dx = px * math.cos(a) + py * math.sin(a)
    dy = -px * math.sin(a) + py * math.cos(a)
    return (round(x + dx, 4), round(y + dy, 4))


if __name__ == "__main__":
    for r in sys.argv[1:]:
        c = BY_REF[r]
        print(r, {n: pad(r, n) for n in _FP[c["fp"].split(":")[1]]})
