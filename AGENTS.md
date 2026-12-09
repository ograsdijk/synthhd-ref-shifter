# Notes for agents working on this project

## Source of truth

* `scripts/` generates everything in `hardware/`:
  * `design.py`: parts, values, LCSC numbers, nets, placement and the JLC rotation and
    origin corrections (`design.JLC`).
  * `routes.py`: all copper.
  * `gen_footprints.py`, `symbols.py`, `gen_schematic.py`, `gen_pcb.py` write the KiCad files.
  * `check_design.py` (voltage window, bias filter, SMA clearance) and `check_cpl.py`
    (JLC placement corrections) are the design checks.
* `./build.ps1` regenerates the KiCad files, so edits made in the KiCad GUI are lost on the
  next build. Change the scripts instead.
* `DESIGN_NOTES.md` holds the circuit rationale and sources; `README.md` describes the board
  as it is now.

## Tools

* KiCad 10 at `%LOCALAPPDATA%/Programs/KiCad/10.0/bin` (or `KICAD_BIN`). Run every script
  that imports `pcbnew` with KiCad's bundled `python.exe`.
* `tools/` is a copy of the needed parts of
  [pcb-tools](https://github.com/ograsdijk/pcb-tools), so this repo builds on its own.

## Rules

* Rev A was built and bench-tested with a SynthHD PRO v1.4 (tag `rev-a`). Do not order
  anything; the user orders.
* Every part is JLCPCB-assembled; there is nothing to buy separately.
* R4 is the 50 ohm termination. Never tell the user to add an external 50 ohm terminator at
  the SynthHD: it pulls the bias to about 0.08 V.
* Keep every report self-contained: state the numbers being compared. Never present an
  estimate or an unverified value as verified.
