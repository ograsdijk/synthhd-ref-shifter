"""Single source of truth for the SynthHD Ref Shifter Rev A.

FS740 rear 10 MHz (+13 dBm sine, 0 V centred, 50 ohm) -> 3 dB pi pad -> DC block
-> 49.9 ohm termination returned to a 1.65 V bias node -> SynthHD PRO REF input.
The bias is a TLV431B shunt reference set to 1.65 V, followed by a 1 k / 44 uF
low-pass, fed from the same +6 V supply that powers the SynthHD PRO v1.4 (J3);
splitting that supply between this board and the SynthHD is done off-board.

Every LCSC number was returned by tools/jlcpcb/jlc_search.py on STOCK_DATE.
"""
PROJECT = "SynthHD_Ref_Shifter_RevA"
TITLE = "FS740 10 MHz to SynthHD PRO Reference Level Shifter"
REV = "A"
DATE = "2026-10-27"
STOCK_DATE = DATE

# key: (MPN, LCSC, JLC class)
P = {
    "R49R9": ("0603WAF499JT5E", "C23185", "Basic"),
    "R300": ("0603WAF3000T5E", "C23025", "Basic"),
    "R18": ("0603WAF180JT5E", "C22830", "Extended"),
    "R6K8": ("0603WAF6801T5E", "C23212", "Basic"),
    "R3K3": ("0603WAF3301T5E", "C22978", "Basic"),
    "R10K": ("0603WAF1002T5E", "C25804", "Basic"),
    "R1K": ("0603WAF1001T5E", "C21190", "Basic"),
    "C22U": ("CL21A226MAQNNNE", "C45783", "Basic"),
    "TLV431": ("TLV431BIDBZR", "C398375", "Extended"),
    "C100N": ("CC0603KRX7R9BB104", "C14663", "Basic"),
    "C1U": ("CL10A105KB8NNNC", "C15849", "Basic"),
    "RB751": ("RB751S40T1G", "C232576", "Extended"),
    "SMA": ("BWSMA-KWE-Z001", "C496551", "Extended"),
    "TERM": ("DB128L-5.08-2P-GN-S", "C395868", "Extended"),
    "DNP": ("", "", "DNP"),
}
STOCK = {"C23185": 1653469, "C23025": 3076048, "C22830": 53870, "C23212": 1280144,
         "C22978": 5478376, "C25804": 39106084, "C21190": 33911404, "C45783": 4088988,
         "C398375": 14748, "C14663": 43572516, "C15849": 13566681,
         "C232576": 53193, "C496551": 126781, "C395868": 15287}

# JLC/EasyEDA package model vs. the KiCad footprint, read from the footprint
# drawings on the LCSC product pages on 2026-10-26. JLC rotation = KiCad rotation +
# offset (both counter-clockwise from above); "origin" is the footprint-local mm
# from the KiCad origin to the EasyEDA origin. Parts not listed match KiCad.
#   C496551 SMA: EasyEDA 0 deg has the barrel toward +X, KiCad toward -Y (up).
#   C395868 DB128L: EasyEDA 0 deg has wire entry toward -Y with the origin midway
#     between the pins; KiCad has entry toward +Y with the origin on pin 1. The
#     two pins are identical, so the 180 deg turn only swaps their numbering.
#   C232576 SOD-523: both put pad 1 (cathode) at -X; no correction.
#   C398375 SOT-23-3 (read 2026-10-27): EasyEDA has pins 1/2 on the +X side with
#     pin 1 at +Y; KiCad has them on the -X side with pin 1 at -Y. Same body centre.
JLC = {"C496551": {"rot": 90.0, "origin": (0.0, 0.0)},
       "C395868": {"rot": 180.0, "origin": (2.54, 0.0)},
       "C398375": {"rot": 180.0, "origin": (0.0, 0.0)}}

R = "Resistor_SMD:R_0603_1608Metric"
C = "Capacitor_SMD:C_0603_1608Metric"
C08 = "Capacitor_SMD:C_0805_2012Metric"
SOT23 = "Package_TO_SOT_SMD:SOT-23"
D = "Diode_SMD:D_SOD-523"
SMA = "Connector_Coaxial:SMA_BAT_Wireless_BWSMA-KWE-Z001"
TERM = "RefShifter:TerminalBlock_DB128L-5.08_1x02_P5.08mm_Horizontal"
TP = "TestPoint:TestPoint_Pad_D1.5mm"
MH = "MountingHole:MountingHole_3.2mm_M3_Pad_Via"

BOARD_W, BOARD_H = 44.0, 35.0
SIG_Y = 13.0          # RF centre line
BIAS_Y = 17.0         # VBIAS bus
RAIL_Y = 21.0         # +6V feed from J3 to the reference
TERM_Y = 29.4


def X(ref, sym, val, fp, part, nets, pcb, desc=""):
    m, l, j = P[part]
    return dict(ref=ref, sym=sym, value=val, fp=fp, mpn=m, lcsc=l, cls=j, nets=nets,
                pcb=pcb, dnp=(part == "DNP" and sym not in ("TestPoint", "MountingHole")),
                desc=desc)


COMPONENTS = []


def add(*a, **k):
    COMPONENTS.append(X(*a, **k))


# ---- RF path, left to right along SIG_Y ------------------------------------
# A rotation of 270 puts pad 1 of a 0603 / SOD-523 directly above pad 2, so every
# shunt part has pad 1 on the signal line and pad 2 dropping to its return.
add("J1", "Conn_Coax", "BWSMA-KWE-Z001", SMA, "SMA", {"1": "RF_IN", "2": "GND"},
    (4.5, SIG_Y, 90, "F"), "FS740 10 MHz IN. Right-angle THT SMA jack; barrel overhangs the left edge")
add("R1", "R", "300", R, "R300", {"1": "RF_IN", "2": "GND"}, (10.5, SIG_Y + 0.825, 270, "F"),
    "3 dB pi pad, input shunt")
add("R2", "R", "18", R, "R18", {"1": "RF_IN", "2": "PAD_OUT"}, (13.5, SIG_Y, 0, "F"),
    "3 dB pi pad, series arm")
add("R3", "R", "300", R, "R300", {"1": "PAD_OUT", "2": "GND"}, (16.5, SIG_Y + 0.825, 270, "F"),
    "3 dB pi pad, output shunt")
add("C1", "C", "100n", C, "C100N", {"1": "PAD_OUT", "2": "REF_OUT"}, (19.5, SIG_Y, 0, "F"),
    "DC block; 32 kHz high-pass corner into 50 ohm")
add("R4", "R", "49.9", R, "R49R9", {"1": "REF_OUT", "2": "VBIAS"}, (23.0, SIG_Y + 0.825, 270, "F"),
    "50 ohm termination returned to the AC-grounded bias node")
add("D1", "D_Schottky", "RB751S40", D, "RB751", {"1": "REF_OUT", "2": "GND"},
    (27.0, SIG_Y + 0.7, 270, "F"),
    "Clamps REF_OUT to about -0.3 V while VBIAS charges; reverse biased in operation")
add("J2", "Conn_Coax", "BWSMA-KWE-Z001", SMA, "SMA", {"1": "REF_OUT", "2": "GND"},
    (BOARD_W - 4.5, SIG_Y, 270, "F"), "SynthHD REF OUT. Right-angle THT SMA jack; barrel overhangs the right edge")

# ---- bias network ----------------------------------------------------------
# +6V -> R5 -> VREF (TLV431B shunt, 1.24 V x (1 + 3.3k/10k) = 1.65 V) -> R8 1k ->
# VBIAS, held by C2 + C5 (44 uF) and C3. No DC flows out of VBIAS, so R8 costs no
# accuracy and the 1 k / 44 uF pole (3.6 Hz) removes the reference's noise. No
# capacitor sits directly on the TLV431 cathode (datasheet Figure 5-18: 10 nF-0.5 uF
# there can oscillate); R8 isolates C2/C5 from it.
add("R5", "R", "6.8k", R, "R6K8", {"1": "+6V", "2": "VREF"}, (16.5, RAIL_Y, 0, "F"),
    "TLV431 feed: 0.37 mA cathode current at 5.0 V, 0.59 mA at 6.5 V")
add("U1", "TLV431", "TLV431B", SOT23, "TLV431", {"1": "VFB", "2": "VREF", "3": "GND"},
    (21.5, 23.0, 270, "F"), "Shunt reference, VREF = 1.24 V x (1 + R6/R7) = 1.65 V")
add("R6", "R", "3.3k", R, "R3K3", {"1": "VREF", "2": "VFB"}, (21.5, 20.3, 0, "F"),
    "Reference setpoint, upper")
add("R7", "R", "10k", R, "R10K", {"1": "VFB", "2": "GND"}, (24.0, 22.9, 270, "F"),
    "Reference setpoint, lower")
add("R8", "R", "1k", R, "R1K", {"1": "VREF", "2": "VBIAS"}, (18.0, BIAS_Y + 0.825, 90, "F"),
    "Bias filter: 1 k x 44 uF = 3.6 Hz; isolates C2/C5 from the TLV431")
add("C3", "C", "100n", C, "C100N", {"1": "VBIAS", "2": "GND"}, (23.0, BIAS_Y + 0.775, 270, "F"),
    "RF ground for the termination return")
add("C2", "C", "22u", C08, "C22U", {"1": "VBIAS", "2": "GND"}, (25.5, BIAS_Y + 0.95, 270, "F"),
    "Bias filter capacitor")
add("C5", "C", "22u", C08, "C22U", {"1": "VBIAS", "2": "GND"}, (27.5, BIAS_Y + 0.95, 270, "F"),
    "Bias filter capacitor")

# ---- power input -----------------------------------------------------------
add("J3", "Conn_01x02", "DB128L-5.08-2P", TERM, "TERM", {"1": "+6V", "2": "GND"}, (10.0, TERM_Y, 0, "F"),
    "+6V IN from the supply shared with the SynthHD PRO; draws about 0.5 mA")
add("C4", "C", "1u", C, "C1U", {"1": "+6V", "2": "GND"}, (9.225, RAIL_Y, 180, "F"),
    "+6V input decoupling at J3")

# ---- test points and mounting --------------------------------------------
add("TP1", "TestPoint", "VBIAS", TP, "DNP", {"1": "VBIAS"}, (30.0, BIAS_Y, 0, "F"))
add("TP2", "TestPoint", "REF_OUT", TP, "DNP", {"1": "REF_OUT"}, (32.5, SIG_Y + 2.6, 0, "F"))
add("TP3", "TestPoint", "GND", TP, "DNP", {"1": "GND"}, (35.5, 23.0, 0, "F"))
add("TP4", "TestPoint", "+6V", TP, "DNP", {"1": "+6V"}, (13.0, RAIL_Y, 0, "F"))
for i, (x, y) in enumerate([(3.5, 3.5), (BOARD_W - 3.5, 3.5), (3.5, BOARD_H - 3.5),
                            (BOARD_W - 3.5, BOARD_H - 3.5)], 1):
    add(f"H{i}", "MountingHole", "M3", MH, "DNP", {"1": "GND"}, (x, y, 0, "F"))

NO_CONNECTS = []
NOTES = [
    "FS740 rear 10 MHz: +13 dBm +/-1.5 dB sine into 50 ohm, 0 V centred.",
    "3 dB pad -> +10 dBm (2.0 Vpp) centred on VBIAS = 1.65 V (TLV431B): 0.65 V to 2.65 V.",
    "VBIAS is regulated: independent of the 5.0-6.5 V supply. Worst case 0.32 V to 3.01 V.",
    "R4 IS the 50 ohm termination. Do NOT add an external 50 ohm terminator at the SynthHD.",
    "Set the SynthHD to EXTERNAL reference; its REF port drives out in internal mode.",
]
