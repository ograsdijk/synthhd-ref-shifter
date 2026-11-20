# Bill of Materials - SynthHD_Ref_Shifter_RevA

Every LCSC number below came back from a live JLCPCB assembly-catalogue query
on 2026-10-25 (bias parts on 2026-10-27). The
stock column is JLCPCB **assembly** stock on that date, not LCSC retail stock.
Check it again before ordering.

The JLCPCB assembly files cover 18 placements across 14 BOM lines. At the
time of the catalogue query, five lines were classified as Extended.

| Qty | Refs | Value | Package | MPN | LCSC | Class | Stock 2026-10-25 |
|----:|------|-------|---------|-----|------|-------|------:|
| 2 | R1, R3 | 300 ohm 1 % | 0603 | 0603WAF3000T5E | C23025 | Basic | 3,076,048 |
| 1 | R2 | 18 ohm 1 % | 0603 | 0603WAF180JT5E | C22830 | Extended | 53,870 |
| 1 | R4 | 49.9 ohm 1 % | 0603 | 0603WAF499JT5E | C23185 | Basic | 1,653,469 |
| 1 | R5 | 6.8 k 1 % | 0603 | 0603WAF6801T5E | C23212 | Basic | 1,280,144 (10-27) |
| 1 | R6 | 3.3 k 1 % | 0603 | 0603WAF3301T5E | C22978 | Basic | 5,478,376 (10-27) |
| 1 | R7 | 10 k 1 % | 0603 | 0603WAF1002T5E | C25804 | Basic | 39,106,084 (10-27) |
| 1 | R8 | 1 k 1 % | 0603 | 0603WAF1001T5E | C21190 | Basic | 33,911,404 (10-27) |
| 2 | C1, C3 | 100 nF 50 V X7R | 0603 | CC0603KRX7R9BB104 | C14663 | Basic | 43,572,516 |
| 2 | C2, C5 | 22 uF 25 V X5R | 0805 | CL21A226MAQNNNE | C45783 | Basic | 4,088,988 (10-27) |
| 1 | C4 | 1 uF 50 V X5R | 0603 | CL10A105KB8NNNC | C15849 | Basic | 13,566,681 |
| 1 | U1 | TLV431B shunt reference, 0.5 % | SOT-23-3 | TLV431BIDBZR | C398375 | Extended | 14,748 (10-27) |
| 1 | D1 | RB751S40T1G Schottky, 2 pF | SOD-523 | RB751S40T1G | C232576 | Extended | 53,193 |
| 2 | J1, J2 | SMA jack, right-angle THT | BWSMA-KWE-Z001 | BWSMA-KWE-Z001 | C496551 | Extended | 126,781 |
| 1 | J3 | 2-pos 5.08 mm screw terminal | DB128L | DB128L-5.08-2P-GN-S | C395868 | Extended | 15,287 |

Not in the assembly BOM: test pads TP1-TP4 (bare copper) and M3 holes H1-H4.

## CPL orientation (JLCPCB placement)

The CPL rotations and positions are corrected to JLCPCB's own package models.
The offsets in `design.JLC` are based on the EasyEDA package drawings and the
KiCad footprints. `scripts/check_cpl.py` checks these positions and rotations:

| Ref | CPL | Why |
|-----|-----|-----|
| J1 | (4.5, -13.0), 180 deg | EasyEDA's SMA barrel points +X at 0 deg (KiCad: up), so +90 deg; barrel off the left edge |
| J2 | (39.5, -13.0), 0 deg | Same +90 deg correction; barrel off the right edge |
| J3 | (12.54, -29.4), 180 deg | EasyEDA's wire entry points up at 0 deg (KiCad: down), and its origin is midway between the pins (KiCad: pin 1), so +180 deg and a 2.54 mm shift. The two pins are identical, so the turn only swaps their numbers |
| D1 | (27.0, -13.7), 270 deg | Both models put pad 1 (cathode) at -X; no correction. Cathode band toward the RF line |
| U1 | (21.5, -23.0), 90 deg | EasyEDA's SOT-23-3 has pins 1/2 on +X with pin 1 at +Y; KiCad has them on -X with pin 1 at -Y, so +180 deg. Pins 1 (REF) and 2 (cathode) face up toward R6, pin 3 (anode) down |
| R*, C* | KiCad angles | Non-polarised; 180 deg differences are harmless |

Compare JLCPCB's placement preview with this table before confirming assembly.

You will also need the coax cables and any adapters for your source and SynthHD,
plus the 6 V supply and off-board power split. J3 accepts bare wire.

Check current availability for the SMA jacks (C496551) and terminal block
(C395868) and confirm through-hole assembly acceptance when uploading the BOM.
