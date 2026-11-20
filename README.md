# SynthHD Reference Shifter · Rev A

This adapter takes a **10 MHz sine wave centered at 0 V** from a **50 Ω source** and drives the REF input of a Windfreak SynthHD PRO v1.4. It attenuates the sine wave by 3 dB and shifts its center to 1.65 V. A nominal input of **+13 dBm into 50 Ω** (2.83 Vpp across the load) gives an expected output of about **2.0 Vpp**, swinging from 0.65 V to 2.65 V.

![KiCad 3D render of the Rev A reference shifter PCB](docs/img/pcb_3d.png)

PCB design by Olivier Grasdijk.

[Schematic PDF](docs/schematic.pdf) · [PCB drawing](docs/pcb.pdf) · [Design notes](DESIGN_NOTES.md) · [Bring-up checklist](TEST_PLAN.md)

**Rev A status.** A Rev A board was bench-tested and worked with a SynthHD. The updated silkscreen now labels the generic 10 MHz input. The design also passed KiCad ERC and DRC under the project rules, schematic parity, and fabrication and assembly-file checks. The voltages and current listed below are calculated expectations.

## Hookup

```mermaid
flowchart LR
    SOURCE["10 MHz sine source"] -->|"0 V offset, 50 Ω → J1"| PCB["Ref Shifter Rev A"]
    PCB -->|"J2 → REF SMA"| SYNTH["SynthHD PRO v1.4"]
    PSU["6 V DC adapter"] -->|"Off-board split → J3"| PCB
    PSU -->|"Off-board split → power jack"| SYNTH
```

1. Set the source to a **10 MHz sine**, **0 V DC offset**, and **+13 dBm referenced to 50 Ω**. Connect it to **J1**, marked **10 MHz IN** on the updated silkscreen. The SRS FS740 rear 10 MHz output is one example.
2. Split the SynthHD's 6 V supply off-board and connect it to **J3**. Pin 1 (square pad) is **+6 V** and pin 2 is **GND**. Check polarity before powering up. The board draws about 0.64 mA at 6 V.
3. Follow the [bring-up checklist](TEST_PLAN.md) to verify the bias and waveform with J2 disconnected. Use a high-impedance probe at TP2.
4. Power both units and let the board bias settle. Set the SynthHD PRO v1.4 to **external reference, 10 MHz** and save the setting before connecting **J2 (REF OUT)** to its REF SMA. Confirm lock. The SynthHD drives that SMA as an output in internal-reference mode.

**Remove any external 50 Ω terminator at REF.** R4 provides the board's RF termination to the 1.65 V bias. An external 50 Ω load to ground pulls the DC bias down and lets the waveform swing below ground.

## Circuit and expected readings

C1 blocks DC, and R4 terminates the RF signal to the filtered bias. A TLV431B shunt reference sets the bias, and R8 with C2/C5 sets a nominal 3.6 Hz filter corner. D1 clamps negative excursions while the bias charges at startup.

The **+14.5 dBm MAX** marking is the modeled upper input level into 50 Ω. Start bring-up at the **+13 dBm** nominal level and confirm reference lock on the actual unit. A different source impedance changes the loaded signal level.

| Check | Nominal value |
| --- | --- |
| TP1 (VBIAS) | 1.65 V DC |
| TP2 (REF_OUT) with a +13 dBm input | 10 MHz, 2.0 Vpp, 0.65 V minimum and 2.65 V maximum |
| J3 supply current at 6 V | 0.64 mA |

The [design notes](DESIGN_NOTES.md) give the circuit rationale, tolerance estimates, PCB layout, and source references.

## Fabrication and assembly

Use the [Gerber and drill ZIP](fab/SynthHD_Ref_Shifter_RevA_gerbers.zip) for a **44 × 35 mm**, **2-layer** PCB with **1.6 mm FR-4** and **1 oz copper**. The design requires no controlled-impedance option. The board renders and [STEP export](fab/SynthHD_Ref_Shifter_RevA.step) omit the two SMA connector bodies because the exact models are missing from the KiCad library used for export. Use the [layout notes](DESIGN_NOTES.md#3-layout) for connector clearances.

For JLCPCB assembly, use the [BOM CSV](fab/BOM_jlcpcb.csv) and [placement CSV](fab/CPL_jlcpcb.csv). The files cover **18 placements**, comprising 15 SMT and three through-hole components. Confirm availability and acceptance of the through-hole lines at upload. In the placement preview, verify D1's cathode band, U1 pin 1, both SMA barrels pointing off the side edges, and J3 wire entry toward the lower edge. The [BOM notes](BOM.md) document the placement corrections.

## Open or rebuild the design

Open the [KiCad project](hardware/SynthHD_Ref_Shifter_RevA.kicad_pro) in KiCad 10. The Python generators in [scripts/](scripts/) define the design. Edit `design.py` for parts, nets, and placement, and `routes.py` for routing. A build regenerates the KiCad files and overwrites GUI edits to the schematic and board.

On Windows, install KiCad 10 with its standard libraries and bundled Python. The original export used 10.0.6, and the repository build was verified with 10.0.8. From a clean checkout, run the build with PowerShell.

```powershell
# For a non-default installation, set KICAD_BIN to KiCad's bin directory first.
.\build.ps1
```

The build runs ERC, refills the board zones, runs DRC and schematic parity, checks the design assumptions, exports the JLCPCB files, and verifies that the Gerber ZIP contains the expected layers and drill files. It also exports the PDFs, STEP model, and board renders. Use `-SkipRender` to skip the PNG exports. The saved [ERC](fab/erc.json), [DRC](fab/drc.json), [assembly audit](fab/assembly_audit.json), and [fabrication manifest](fab/release_manifest.json) are in the repo.

## License

The original hardware design, fabrication files, and project documentation are licensed under [CERN-OHL-P-2.0](LICENSES/CERN-OHL-P-2.0.txt). The build scripts and tools are licensed under [MIT](LICENSES/MIT.txt). KiCad library material carries its upstream terms. See [license scope and third-party notices](LICENSE.md).
