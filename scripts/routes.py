"""Explicit routing and copper plan. Two layers, GND poured on both."""
from design import BOARD_W, BOARD_H, SIG_Y, BIAS_Y, RAIL_Y
from padpos import pad as P

W_RF = 0.6     # 10 MHz: a 15 mm line is 1/2000 of a wavelength, so width is set for
               # low inductance, not for 50 ohm (that would be ~2.9 mm on 1.6 mm FR4)
W_SIG = 0.4
W_PWR = 0.8    # the reference draws about 0.5 mA; width is for robustness, not current

ROUTES = [
    ("RF_IN", "F.Cu", [P("J1", 1), P("R1", 1), P("R2", 1)], W_RF),
    ("PAD_OUT", "F.Cu", [P("R2", 2), P("R3", 1), P("C1", 1)], W_RF),
    ("REF_OUT", "F.Cu", [P("C1", 2), P("R4", 1), P("D1", 1), P("J2", 1)], W_RF),
    ("REF_OUT", "F.Cu", [(32.5, SIG_Y), P("TP2", 1)], W_SIG),
    ("VBIAS", "F.Cu", [P("R4", 2), P("C3", 1)], 0.5),
    ("VBIAS", "F.Cu", [P("R8", 2), P("C3", 1), P("C2", 1), P("C5", 1), P("TP1", 1)], 0.5),
    ("VREF", "F.Cu", [P("R5", 2), (18.0, RAIL_Y), P("R8", 1)], W_SIG),
    ("VREF", "F.Cu", [(18.0, RAIL_Y), (P("U1", 2)[0], RAIL_Y), P("U1", 2)], W_SIG),
    ("VREF", "F.Cu", [P("R6", 1), (P("R6", 1)[0], RAIL_Y)], W_SIG),
    ("VFB", "F.Cu", [P("R6", 2), (P("U1", 1)[0], P("R6", 2)[1]), P("U1", 1)], W_SIG),
    ("VFB", "F.Cu", [P("U1", 1), (P("R7", 1)[0], P("U1", 1)[1]), P("R7", 1)], W_SIG),
    ("+6V", "F.Cu", [P("J3", 1), (10.0, RAIL_Y), P("R5", 1)], W_PWR),
]
VIAS = []
EDGE = 0.4
FULL = [(EDGE, EDGE), (BOARD_W - EDGE, EDGE), (BOARD_W - EDGE, BOARD_H - EDGE), (EDGE, BOARD_H - EDGE)]
ZONES = [("GND", layer, FULL, 1, []) for layer in ("F.Cu", "B.Cu")]
# Plane-stitching candidates; the generator drops any that would land on other copper.
STITCH = [(x + 0.5, y + 0.5) for x in range(2, 44, 4) for y in range(2, 34, 4)]

SILK_LINES = []
SILK = [
    (22.0, 3.6, 1.1, "SynthHD Ref Shifter  Rev A"),
    (22.0, 5.6, 0.8, "50R IN: +13 dBm NOM / +14.5 dBm MAX"),
    (22.0, 8.6, 0.8, "R4 = 50R TERMINATION"),
    (22.0, 10.0, 0.8, "NO EXTERNAL 50R AT SYNTHHD"),
    (5.3, 19.6, 1.0, "10 MHz IN"),
    (38.2, 19.6, 1.0, "SYNTHHD REF"),
    (38.2, 21.0, 0.8, "SET EXT REF"),
    (12.54, 22.75, 0.8, "+  6V IN  -"),
    (13.0, 19.4, 0.8, "+6V"),
    (30.5, 18.7, 0.8, "VBIAS"),
    (32.5, 17.3, 0.8, "REF"),
    (35.5, 24.6, 0.8, "GND"),
    (28.5, 28.5, 0.8, "Designed by Olivier Grasdijk"),
]
