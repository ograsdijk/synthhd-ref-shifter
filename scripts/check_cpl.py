"""Assert the exported JLC CPL places every orientation-sensitive part correctly.

Plain Python (no pcbnew). Expected values are written out by hand from the board
layout and the EasyEDA package conventions recorded in design.JLC, so a change to
placement, footprint or exporter that silently turns a part fails the build.
"""
import csv
import os
import sys

CPL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "fab", "CPL_jlcpcb.csv")
EXPECTED = {
    # ref: (x, y, rotation, why)
    "J1": (4.5, -13.0, 180.0, "SMA barrel toward -X, off the left edge"),
    "J2": (39.5, -13.0, 0.0, "SMA barrel toward +X, off the right edge"),
    "J3": (12.54, -29.4, 180.0, "wire entry toward the bottom edge; body centre between pins"),
    "D1": (27.0, -13.7, 270.0, "cathode (pad 1) toward the RF line above"),
    "U1": (21.5, -23.0, 90.0, "pins 1 (REF) and 2 (K) on top, anode pin 3 at the bottom"),
}


def main():
    with open(CPL, encoding="utf-8-sig", newline="") as f:
        rows = {r["Designator"]: r for r in csv.DictReader(f)}
    bad = []
    for ref, (x, y, rot, why) in EXPECTED.items():
        r = rows[ref]
        gx, gy, grot = float(r["Mid X"]), float(r["Mid Y"]), float(r["Rotation"]) % 360
        ok = abs(gx - x) < 0.01 and abs(gy - y) < 0.01 and abs(grot - rot) < 0.01
        print(f"{ref}: ({gx}, {gy}) {grot:g} deg  {'ok' if ok else 'WRONG'}  - {why}")
        if not ok:
            bad.append(ref)
    if bad:
        raise SystemExit(f"CPL orientation check failed for {bad}")
    print("check_cpl: orientation-sensitive placements match")


if __name__ == "__main__":
    main()
