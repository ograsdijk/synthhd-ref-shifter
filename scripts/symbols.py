"""Self-contained symbols for the SynthHD Ref Shifter.

Everything the project needs is defined here rather than pulled from the stock KiCad
libraries, so the generated project has no external symbol-library dependencies and the
pin numbering is pinned to the datasheets in ../datasheets.

Pin geometry convention: `at` is the *connection point* (the pin tip); the angle points from
the tip toward the symbol body. 0 = body to the right (pin on the left edge), 180 = body to
the left (pin on the right edge), 270 = body below (pin on the top edge), 90 = body above
(pin on the bottom edge).
"""

FONT = '(effects (font (size 1.27 1.27)))'

# Filled in by build_library(): {symbol_name: {pin_number: (x, y, angle, length)}}
# in symbol space (+Y up). The schematic generator transforms these into sheet space.
PIN_TABLE = {}
_pending = []


def _pin(etype, x, y, angle, number, name, length=2.54, style="line", hide=False):
    h = "\n\t\t\t\t(hide yes)" if hide else ""
    _pending.append((number, float(x), float(y), int(angle), float(length)))
    return (f'\t\t\t(pin {etype} {style}\n'
            f'\t\t\t\t(at {x} {y} {angle})\n'
            f'\t\t\t\t(length {length}){h}\n'
            f'\t\t\t\t(name "{name}" {FONT})\n'
            f'\t\t\t\t(number "{number}" {FONT})\n'
            f'\t\t\t)')


def _rect(x1, y1, x2, y2, fill="none"):
    return (f'\t\t\t(rectangle\n\t\t\t\t(start {x1} {y1})\n\t\t\t\t(end {x2} {y2})\n'
            f'\t\t\t\t(stroke (width 0.254) (type default))\n'
            f'\t\t\t\t(fill (type {fill}))\n\t\t\t)')


def _poly(pts, width=0.254, fill="none"):
    p = " ".join(f"(xy {x} {y})" for x, y in pts)
    return (f'\t\t\t(polyline\n\t\t\t\t(pts {p})\n'
            f'\t\t\t\t(stroke (width {width}) (type default))\n'
            f'\t\t\t\t(fill (type {fill}))\n\t\t\t)')


def _circle(x, y, r, fill="none"):
    return (f'\t\t\t(circle\n\t\t\t\t(center {x} {y})\n\t\t\t\t(radius {r})\n'
            f'\t\t\t\t(stroke (width 0.254) (type default))\n'
            f'\t\t\t\t(fill (type {fill}))\n\t\t\t)')


def _prop(name, value, x, y, angle=0, hide=False, size=1.27):
    h = "\n\t\t\t(hide yes)" if hide else ""
    return (f'\t\t(property "{name}" "{value}"\n'
            f'\t\t\t(at {x} {y} {angle})\n\t\t\t(show_name no)\n\t\t\t(do_not_autoplace no){h}\n'
            f'\t\t\t(effects\n\t\t\t\t(font\n\t\t\t\t\t(size {size} {size})\n\t\t\t\t)\n\t\t\t)\n\t\t)')


def symbol(name, ref, value, footprint, datasheet, graphics, pins,
           hide_pin_numbers=False, pin_name_offset=0.508, extra_props=()):
    """Assemble one (symbol ...) block."""
    PIN_TABLE[name] = {n: (px, py, pa, pl) for n, px, py, pa, pl in _pending}
    _pending.clear()
    hp = ('\t\t(pin_numbers\n\t\t\t(hide yes)\n\t\t)\n' if hide_pin_numbers else
          '\t\t(pin_numbers\n\t\t\t(hide no)\n\t\t)\n')
    props = [
        _prop("Reference", ref, 0, 12.7),
        _prop("Value", value, 0, 10.16),
        _prop("Footprint", footprint, 0, -14, hide=True),
        _prop("Datasheet", datasheet, 0, -16, hide=True),
        _prop("Description", "", 0, -18, hide=True),
    ]
    for k, v in extra_props:
        props.append(_prop(k, v, 0, -20, hide=True))
    return (f'\t(symbol "{name}"\n'
            + hp
            + f'\t\t(pin_names\n\t\t\t(offset {pin_name_offset})\n\t\t)\n'
            + '\t\t(exclude_from_sim no)\n\t\t(in_bom yes)\n\t\t(on_board yes)\n'
            + '\t\t(in_pos_files yes)\n\t\t(duplicate_pin_numbers_are_jumpers no)\n'
            + "\n".join(props) + "\n"
            + f'\t\t(symbol "{name}_0_1"\n' + "\n".join(graphics) + "\n\t\t)\n"
            + f'\t\t(symbol "{name}_1_1"\n' + "\n".join(pins) + "\n\t\t)\n"
            + '\t)')


def build_library():
    syms = []

    syms.append(symbol(
        "R", "R", "R", "", "~",
        [_rect(-1.016, -2.54, 1.016, 2.54)],
        [_pin("passive", 0, 3.81, 270, "1", "~", 1.27),
         _pin("passive", 0, -3.81, 90, "2", "~", 1.27)],
        hide_pin_numbers=True, pin_name_offset=0))

    syms.append(symbol(
        "C", "C", "C", "", "~",
        [_poly([(-2.032, 0.762), (2.032, 0.762)], 0.508),
         _poly([(-2.032, -0.762), (2.032, -0.762)], 0.508)],
        [_pin("passive", 0, 3.81, 270, "1", "~", 2.794),
         _pin("passive", 0, -3.81, 90, "2", "~", 2.794)],
        hide_pin_numbers=True, pin_name_offset=0))

    # RB751S40T1G: pin 1 = cathode (polarity band), pin 2 = anode. Cathode on top.
    syms.append(symbol(
        "D_Schottky", "D", "D_Schottky", "", "~",
        [_poly([(-1.27, 1.27), (1.27, 1.27)]),
         _poly([(-1.27, 1.27), (-1.27, 1.778), (-0.762, 1.778)]),
         _poly([(1.27, 1.27), (1.27, 0.762), (0.762, 0.762)]),
         _poly([(0, 1.27), (-1.27, -1.27), (1.27, -1.27), (0, 1.27)])],
        [_pin("passive", 0, 3.81, 270, "1", "K", 2.54),
         _pin("passive", 0, -3.81, 90, "2", "A", 2.54)],
        hide_pin_numbers=False, pin_name_offset=0))

    # TLV431B (DBZ, SOT-23-3): pin 1 = REF, pin 2 = CATHODE, pin 3 = ANODE
    # (TI SLVS139Z Table 4-1). Shunt-regulator symbol, cathode on top.
    syms.append(symbol(
        "TLV431", "U", "TLV431", "", "~",
        [_poly([(-1.27, 1.27), (1.27, 1.27)]),
         _poly([(1.27, 1.27), (1.27, 1.778)]),
         _poly([(0, 1.27), (-1.27, -1.27), (1.27, -1.27), (0, 1.27)]),
         _poly([(-2.54, 0), (-0.635, 0)])],
        [_pin("passive", 0, 3.81, 270, "2", "K", 2.54),
         _pin("passive", 0, -3.81, 90, "3", "A", 2.54),
         _pin("input", -5.08, 0, 0, "1", "REF", 2.54)],
        hide_pin_numbers=False, pin_name_offset=0))

    syms.append(symbol(
        "TestPoint", "TP", "TestPoint", "", "~",
        [_circle(0, 3.302, 0.762)],
        [_pin("passive", 0, 0, 90, "1", "1", 2.54)],
        hide_pin_numbers=True, pin_name_offset=0))

    syms.append(symbol(
        "MountingHole", "H", "MountingHole", "", "~",
        [_circle(0, 2.54, 1.27)],
        [_pin("passive", 0, 0, 90, "1", "1", 1.27)],
        hide_pin_numbers=True, pin_name_offset=0))

    # SMA jack: pin 1 = centre contact, pin 2 = all four body legs.
    syms.append(symbol(
        "Conn_Coax", "J", "Conn_Coax", "", "~",
        [_circle(0, 0, 3.302), _circle(0, 0, 0.762, fill="outline"),
         _poly([(0, -3.302), (0, -5.08)])],
        [_pin("passive", -7.62, 0, 0, "1", "In"),
         _pin("passive", 0, -7.62, 90, "2", "Ext")],
        pin_name_offset=0.508))

    syms.append(symbol("Conn_01x02", "J", "Conn_01x02", "", "~",
        [_rect(-1.27, -3.81, 1.27, 3.81)],
        [_pin("passive", -5.08, 1.27, 0, "1", "Pin_1"),
         _pin("passive", -5.08, -1.27, 0, "2", "Pin_2")], pin_name_offset=1.27))

    return ('(kicad_symbol_lib\n\t(version 20251024)\n'
            '\t(generator "ref_shifter_generator")\n\t(generator_version "10.0")\n'
            + "\n".join(syms) + "\n)\n")


if __name__ == "__main__":
    import sys, os
    out = sys.argv[1] if len(sys.argv) > 1 else "RefShifter.kicad_sym"
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    open(out, "w", encoding="utf-8").write(build_library())
    print("wrote", out)
