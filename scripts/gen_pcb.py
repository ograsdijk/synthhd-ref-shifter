"""Build SynthHD_Ref_Shifter_RevA.kicad_pcb with pcbnew.

Run through build.ps1 or with KiCad's bundled interpreter.
"""
import math
import os
import sys

import pcbnew

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import design
import gen_schematic
import padpos
import routes

FPBASE = os.path.join(os.environ.get("KICAD_BIN") or os.path.dirname(sys.executable),
                      "..", "share", "kicad", "footprints")
PRJ_FP = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "hardware", "RefShifter.pretty")
MM = pcbnew.FromMM
LAYER = {"F.Cu": pcbnew.F_Cu, "B.Cu": pcbnew.B_Cu}
HIDE_REF = {"TP1", "TP2", "TP3", "TP4", "H1", "H2", "H3", "H4"}
# Reference designators that would otherwise land on pads or traces.
REF_POS = {"J1": (9.0, 8.2), "J2": (35.0, 8.2), "J3": (5.6, 27.4),
           "R1": (9.2, 15.0), "R2": (13.5, 11.6), "R3": (15.2, 15.0), "C1": (19.5, 11.6),
           "R4": (24.3, 15.0), "D1": (27.0, 11.6), "R8": (16.7, 17.8), "R5": (16.5, 19.7),
           "R6": (19.35, 20.3), "R7": (25.6, 22.9), "U1": (18.5, 23.3), "C3": (23.9, 19.65),
           "C2": (25.5, 20.3), "C5": (27.5, 20.3), "C4": (7.2, 22.5)}


def vec(x, y):
    return pcbnew.VECTOR2I(MM(x), MM(y))


def build(out_path):
    board = pcbnew.BOARD()
    board.SetCopperLayerCount(2)
    ds = board.GetDesignSettings()
    ds.m_TrackMinWidth = MM(0.15)
    ds.m_ViasMinSize = MM(0.6)
    ds.m_MinThroughDrill = MM(0.3)
    ds.m_CopperEdgeClearance = MM(0.3)
    ds.m_NetSettings.GetDefaultNetclass().SetClearance(MM(0.2))

    # Root-sheet local labels appear in the netlist as "/NAME".
    netnames = sorted({n for c in design.COMPONENTS for n in c["nets"].values()})
    for nm in netnames:
        board.Add(pcbnew.NETINFO_ITEM(board, "/" + nm))
    nets = {nm: board.FindNet("/" + nm) for nm in netnames}

    placed = {}
    for c in design.COMPONENTS:
        lib, name = c["fp"].split(":")
        libdir = PRJ_FP if lib == "RefShifter" else os.path.join(FPBASE, lib + ".pretty")
        fp = pcbnew.FootprintLoad(libdir, name)
        if fp is None:
            raise SystemExit(f"footprint not found: {c['fp']}")
        fp.SetFPID(pcbnew.LIB_ID(lib, name))
        x, y, rot, side = c["pcb"]
        board.Add(fp)
        fp.SetPosition(vec(x, y))
        if rot:
            fp.SetOrientationDegrees(rot)
        if side == "B":
            fp.Flip(vec(x, y), False)
        fp.SetReference(c["ref"])
        fp.SetValue(c["value"])
        fp.SetDNP(c["dnp"])
        fp.SetPath(pcbnew.KIID_PATH("/" + gen_schematic.uid("sym", c["ref"])))
        for k, v in (("Description", c.get("desc", "")), ("LCSC", c["lcsc"]),
                     ("MPN", c["mpn"]), ("JLC_Class", c["cls"]), ("Datasheet", "")):
            fp.SetField(k, v)
        if c["lcsc"] in design.JLC:
            j = design.JLC[c["lcsc"]]
            fp.SetField("JLC Rotation", f"{(rot + j['rot']) % 360:g}")
            fp.SetField("JLC Offset", f"{j['origin'][0]:g},{j['origin'][1]:g}")
        for f in fp.GetFields():
            if f.GetName() != "Reference":
                f.SetVisible(False)
                f.SetLayer(pcbnew.F_Fab)
        for pad in fp.Pads():
            num = pad.GetNumber()
            if not num:
                continue
            pad.SetNet(nets[c["nets"][num]])
            # padpos.py drives every route; prove it agrees with the real footprint.
            want = padpos.pad(c["ref"], num) if num in padpos._FP[name] else None
            if want and pad.GetPosition() == fp.GetPosition() + (pad.GetPosition() - fp.GetPosition()):
                got = (round(pcbnew.ToMM(pad.GetPosition().x), 3), round(pcbnew.ToMM(pad.GetPosition().y), 3))
                if c["sym"] != "MountingHole" and (abs(got[0] - want[0]) > 0.01 or abs(got[1] - want[1]) > 0.01):
                    if not (c["sym"] == "Conn_Coax" and num == "2"):
                        raise SystemExit(f"padpos mismatch {c['ref']}.{num}: footprint {got}, padpos {want}")
        r = fp.Reference()
        r.SetTextSize(pcbnew.VECTOR2I(MM(0.8), MM(0.8)))
        r.SetTextThickness(MM(0.13))
        r.SetTextAngleDegrees(0)
        if c["ref"] in REF_POS:
            r.SetPosition(vec(*REF_POS[c["ref"]]))
        r.SetVisible(c["ref"] not in HIDE_REF)
        if c["sym"] in ("TestPoint", "MountingHole"):
            fp.SetAttributes(fp.GetAttributes() | pcbnew.FP_EXCLUDE_FROM_BOM | pcbnew.FP_EXCLUDE_FROM_POS_FILES)
        placed[c["ref"]] = fp

    W, H = design.BOARD_W, design.BOARD_H
    for a, b in [((0, 0), (W, 0)), ((W, 0), (W, H)), ((W, H), (0, H)), ((0, H), (0, 0))]:
        seg = pcbnew.PCB_SHAPE(board, pcbnew.SHAPE_T_SEGMENT)
        seg.SetStart(vec(*a))
        seg.SetEnd(vec(*b))
        seg.SetLayer(pcbnew.Edge_Cuts)
        seg.SetWidth(MM(0.1))
        board.Add(seg)

    for net, layer, pts, width in routes.ROUTES:
        for a, b in zip(pts, pts[1:]):
            if a == b:
                continue
            t = pcbnew.PCB_TRACK(board)
            t.SetStart(vec(*a))
            t.SetEnd(vec(*b))
            t.SetWidth(MM(width))
            t.SetLayer(LAYER[layer])
            t.SetNet(nets[net])
            board.Add(t)

    def add_via(net, x, y, dia=0.6, drill=0.3):
        v = pcbnew.PCB_VIA(board)
        v.SetPosition(vec(x, y))
        v.SetWidth(MM(dia))
        v.SetDrill(MM(drill))
        v.SetViaType(pcbnew.VIATYPE_THROUGH)
        v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
        v.SetNet(nets[net])
        board.Add(v)

    for net, x, y in routes.VIAS:
        add_via(net, x, y)

    # ---- collision model, so generated ground vias never land on other copper ---
    def seg_dist(p, a, b):
        dx, dy = b[0] - a[0], b[1] - a[1]
        L2 = dx * dx + dy * dy
        t = 0.0 if L2 == 0 else max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / L2))
        return math.hypot(p[0] - (a[0] + t * dx), p[1] - (a[1] + t * dy))

    obstacles = [(pts, net, width / 2) for net, _l, pts, width in routes.ROUTES]
    pad_boxes = []
    for ref, f in placed.items():
        for pad in f.Pads():
            bb = pad.GetBoundingBox()
            pad_boxes.append((pcbnew.ToMM(bb.GetCenter().x), pcbnew.ToMM(bb.GetCenter().y),
                              pcbnew.ToMM(bb.GetWidth()) / 2, pcbnew.ToMM(bb.GetHeight()) / 2,
                              pad.GetNetname().lstrip("/"), pad.GetDrillSize().x > 0))
    VIA_R, CLR = 0.3, 0.3
    ground_vias = []

    def blocked(x, y):
        if not (1.2 < x < W - 1.2 and 1.2 < y < H - 1.2):
            return True
        for pts, net, half in obstacles:
            if net == "GND":
                continue
            for a, b in zip(pts, pts[1:]):
                if seg_dist((x, y), a, b) < VIA_R + half + CLR:
                    return True
        for px, py, hw, hh, nm, tht in pad_boxes:
            dx = max(abs(x - px) - hw, 0.0)
            dy = max(abs(y - py) - hh, 0.0)
            # Keep vias off every drilled pad (hole-to-hole) and off other-net pads.
            if (nm != "GND" or tht) and math.hypot(dx, dy) < VIA_R + CLR:
                return True
        return any(math.hypot(x - gx, y - gy) < 1.2 for gx, gy in ground_vias)

    def place_ground_via(x, y):
        if blocked(x, y):
            return False
        ground_vias.append((x, y))
        add_via("GND", x, y)
        return True

    # A via beside every SMD GND pad gives each shunt its own path to the B.Cu plane.
    for c in design.COMPONENTS:
        f = placed[c["ref"]]
        for pad in f.Pads():
            if pad.GetNetname() != "/GND" or pad.GetDrillSize().x > 0:
                continue
            px, py = pcbnew.ToMM(pad.GetPosition().x), pcbnew.ToMM(pad.GetPosition().y)
            for r in (1.0, 1.2, 1.5):
                if any(place_ground_via(round(px + dx * r, 3), round(py + dy * r, 3))
                       for dx, dy in ((0, 1), (1, 0), (-1, 0), (0.7, 0.7), (-0.7, 0.7), (0, -1))):
                    break
    for x, y in routes.STITCH:
        place_ground_via(float(x), float(y))
    print(f"  ground vias placed: {len(ground_vias)}")

    for net, layer, poly, prio, holes in routes.ZONES:
        z = pcbnew.ZONE(board)
        z.SetLayer(LAYER[layer])
        z.SetNet(nets[net])
        z.SetAssignedPriority(prio)
        z.SetLocalClearance(MM(0.3))
        z.SetMinThickness(MM(0.2))
        # Thermal spokes on through-hole pads so the connectors and terminals
        # solder properly; SMD pads and vias connect solidly.
        z.SetPadConnection(pcbnew.ZONE_CONNECTION_THT_THERMAL)
        z.SetThermalReliefGap(MM(0.4))
        z.SetThermalReliefSpokeWidth(MM(0.5))
        ol = z.Outline()
        ol.NewOutline()
        for x, y in poly:
            ol.Append(MM(x), MM(y))
        board.Add(z)

    for mirrored, labels in ((False, routes.SILK), (True, routes.BACK_SILK)):
        layer = pcbnew.B_SilkS if mirrored else pcbnew.F_SilkS
        for x, y, size, txt in labels:
            t = pcbnew.PCB_TEXT(board)
            t.SetText(txt)
            t.SetPosition(vec(x, y))
            t.SetLayer(layer)
            t.SetMirrored(mirrored)
            t.SetTextSize(pcbnew.VECTOR2I(MM(size), MM(size)))
            t.SetTextThickness(MM(max(0.12, size * 0.15)))
            t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_CENTER)
            board.Add(t)

    pcbnew.ZONE_FILLER(board).Fill(board.Zones())
    board.BuildListOfNets()
    pcbnew.SaveBoard(out_path, board)
    # Reload, refill and save so the stored fill matches what KiCad computes on open.
    board = pcbnew.LoadBoard(out_path)
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())
    pcbnew.SaveBoard(out_path, board)
    print(f"wrote {out_path}: {len(placed)} footprints")


if __name__ == "__main__":
    build(sys.argv[1])
