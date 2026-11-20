"""Generate the project-local footprint in hardware/RefShifter.pretty.

    TerminalBlock_DB128L-5.08_1x02_P5.08mm_Horizontal
        Derived from TerminalBlock_Phoenix:...MKDS-1,5-2-5.08... with one change:
        the drill is 1.6 mm, as DORABO's DB128L drawing specifies. The pin is
        0.8 x 1.05 mm (1.32 mm diagonal), which does not fit the stock 1.3 mm hole.
"""
import os
import re
import sys

STOCK = os.path.join(os.environ.get("KICAD_BIN") or os.path.dirname(sys.executable),
                     "..", "share", "kicad", "footprints")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "hardware", "RefShifter.pretty")
NAME = "TerminalBlock_DB128L-5.08_1x02_P5.08mm_Horizontal"


def main():
    src = "TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal"
    with open(os.path.join(STOCK, "TerminalBlock_Phoenix.pretty", src + ".kicad_mod"), encoding="utf-8") as f:
        s = f.read()
    s = s.replace(f'(footprint "{src}"', f'(footprint "{NAME}"', 1)
    s = re.sub(r'\(descr "[^"]*"', '(descr "DORABO DB128L-5.08-2P horizontal-entry terminal block. '
               'Phoenix MKDS-1,5-2-5.08 geometry with the 1.6 mm drill from the DB128L drawing '
               '(pin 0.8 x 1.05 mm)."', s, count=1)
    n = s.count("(drill 1.3)")
    assert n == 2, f"expected two 1.3 mm drills, found {n}"
    s = s.replace("(drill 1.3)", "(drill 1.6)")
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, NAME + ".kicad_mod"), "w", encoding="utf-8", newline="\n") as f:
        f.write(s)
    print("wrote", NAME)


if __name__ == "__main__":
    main()
