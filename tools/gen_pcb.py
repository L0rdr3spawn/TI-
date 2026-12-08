"""Generate hardware/mr1.kicad_pcb from design.py. Run with /usr/bin/python3 (needs pcbnew).

Stages: place -> (export DSN -> Freerouting -> import SES) -> pour zones -> DRC.
  gen_pcb.py place          placement only (writes build/mr1_placed.kicad_pcb + DSN)
  gen_pcb.py finish X.ses   import routed session, pour, run DRC, write hardware/mr1.kicad_pcb
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pcbnew
import design
from kipcb import Board, mm, pt
from sexpr import parse, find, first

HW = os.path.join(HERE, "..", "hardware")
BUILD = os.path.join(HERE, "..", "build")
os.makedirs(BUILD, exist_ok=True)
W, H = design.BOARD_W, design.BOARD_H


def build():
    bd = Board(4)
    b = bd.b
    ds = b.GetDesignSettings()
    ds.SetBoardThickness(mm(1.6))
    ds.m_TrackMinWidth = mm(0.15)
    ds.m_MinClearance = mm(0.15)
    ds.m_ViasMinSize = mm(0.5)
    ds.m_MinThroughDrill = mm(0.3)
    ds.m_CopperEdgeClearance = mm(0.3)
    ns = ds.m_NetSettings
    default = ns.m_DefaultNetClass
    default.SetClearance(mm(0.18))
    default.SetTrackWidth(mm(0.2))
    default.SetViaDiameter(mm(0.6))
    default.SetViaDrill(mm(0.3))
    power = pcbnew.NETCLASS("Power")
    power.SetClearance(mm(0.2))
    power.SetTrackWidth(mm(0.5))
    power.SetViaDiameter(mm(0.8))
    power.SetViaDrill(mm(0.4))
    ns.m_NetClasses["Power"] = power

    rf = pcbnew.NETCLASS("RF")
    rf.SetClearance(mm(0.25))
    rf.SetTrackWidth(mm(0.35))
    rf.SetViaDiameter(mm(0.6))
    rf.SetViaDrill(mm(0.3))
    ns.m_NetClasses["RF"] = rf

    occupied = {"F": [], "B": []}   # x1, y1, x2, y2, ref

    def rect_of(fp):
        fp.BuildCourtyardCaches()
        bb = None
        for layer in (pcbnew.F_CrtYd, pcbnew.B_CrtYd):
            c = fp.GetCourtyard(layer).BBox()
            if c.GetWidth() > 0:
                bb = c
        if bb is None:
            bb = fp.GetBoundingBox(False, False)
        return (bb.GetLeft() / 1e6, bb.GetTop() / 1e6, bb.GetRight() / 1e6, bb.GetBottom() / 1e6)

    def register(p, fp, side):
        x1, y1, x2, y2 = rect_of(fp)
        holes = [pad for pad in fp.Pads() if pad.GetAttribute() in (pcbnew.PAD_ATTRIB_PTH, pcbnew.PAD_ATTRIB_NPTH)]
        both = bool(holes) or p["fp"] == design.SMA
        if both and p["fp"] != design.SMA:
            for pad in holes:
                px, py = pad.GetPosition().x / 1e6, pad.GetPosition().y / 1e6
                rr = max(pad.GetSize().x, pad.GetDrillSize().x) / 2e6 + 0.5
                occupied["B" if side == "F" else "F"].append((px - rr, py - rr, px + rr, py + rr, p["ref"]))
            occupied[side].append((x1, y1, x2, y2, p["ref"]))
        elif both:
            occupied["F"].append((x1, y1, x2, y2, p["ref"]))
            occupied["B"].append((x1, y1, x2, y2, p["ref"]))
        else:
            occupied[side].append((x1, y1, x2, y2, p["ref"]))

    def style(p, fp):
        fp.Value().SetVisible(False)
        if len(list(fp.Pads())) <= 6 and not p["ref"].startswith(("J", "SW", "H", "BT")):
            fp.Reference().SetTextSize(pcbnew.VECTOR2I(mm(0.6), mm(0.6)))
            fp.Reference().SetTextThickness(mm(0.1))

    sides = {}
    explicit = [p for p in design.PARTS if p["pcb"] is not None and p["pcb"][0] != "near"]
    auto = [p for p in design.PARTS if p["pcb"] is not None and p["pcb"][0] == "near"]
    def edge_place(p, side):
        """Put a connector on a board edge with its opening (the side away from the pads) facing out."""
        _, edge, along, overhang = p["pcb"]
        want = {"top": (0, -1), "bottom": (0, 1), "left": (-1, 0), "right": (1, 0)}[edge]
        fp = bd.add(p["ref"], p["fp"], p["value"], 40, 40, 0, p["nets"], side)
        for rot in (0, 90, 180, 270):
            fp.SetOrientationDegrees(rot)
            bb = fp.GetBoundingBox(False, False)
            px = sum(q.GetPosition().x for q in fp.Pads()) / len(list(fp.Pads()))
            py = sum(q.GetPosition().y for q in fp.Pads()) / len(list(fp.Pads()))
            dx, dy = bb.GetCenter().x - px, bb.GetCenter().y - py
            d = (1 if dx > 0 else -1, 0) if abs(dx) > abs(dy) else (0, 1 if dy > 0 else -1)
            if d == want:
                break
        else:
            raise AssertionError("no orientation for " + p["ref"])
        bb = fp.GetBoundingBox(False, False)
        pos = fp.GetPosition()
        if edge == "top":
            shift = (mm(along) - bb.GetCenter().x, mm(-overhang) - bb.GetTop())
        elif edge == "bottom":
            shift = (mm(along) - bb.GetCenter().x, mm(H + overhang) - bb.GetBottom())
        elif edge == "left":
            shift = (mm(-overhang) - bb.GetLeft(), mm(along) - bb.GetCenter().y)
        else:
            shift = (mm(W + overhang) - bb.GetRight(), mm(along) - bb.GetCenter().y)
        fp.SetPosition(pcbnew.VECTOR2I(int(pos.x + shift[0]), int(pos.y + shift[1])))
        return fp

    for p in explicit:
        side = p["side"] or "F"
        if p["pcb"][0] == "edge":
            fp = edge_place(p, side)
        else:
            x, y, rot = p["pcb"]
            x += design.XOFF
            fp = bd.add(p["ref"], p["fp"], p["value"], x, y, rot, p["nets"], side)
        style(p, fp)
        sides[p["ref"]] = side
        r0 = rect_of(fp)
        for o in occupied[side]:
            if r0[0] < o[2] and r0[2] > o[0] and r0[1] < o[3] and r0[3] > o[1] and p["fp"] != design.SMA:
                print("CLASH", p["ref"], "with", o[4], "on", side)
        register(p, fp, side)

    def free(side, r):
        if r[0] < 1.0 or r[1] < 1.0 or r[2] > W - 1.0 or r[3] > H - 1.0:
            return False
        for o in occupied[side]:
            if r[0] < o[2] and r[2] > o[0] and r[1] < o[3] and r[3] > o[1]:
                return False
        return True

    used_pads = set()
    weak = set(design.POWER_NETS) | {"GND"}
    for p in auto:
        anchor = bd.fps[p["pcb"][1]]
        side = p["side"] or sides[p["pcb"][1]]
        mynets = [n for n in p["nets"].values() if n]
        ax, ay = anchor.GetPosition().x / 1e6, anchor.GetPosition().y / 1e6
        best = None
        for pad in anchor.Pads():
            n = pad.GetNetname()
            if n in mynets and n != "GND":
                key = (p["pcb"][1], pad.GetNumber(), pad.GetPosition().x, pad.GetPosition().y)
                score = (n in weak, key in used_pads)
                if best is None or score < best[0]:
                    best = (score, key, pad)
        if best:
            used_pads.add(best[1])
            ax, ay = best[2].GetPosition().x / 1e6, best[2].GetPosition().y / 1e6
        fp = bd.add(p["ref"], p["fp"], p["value"], 0, 0, 0, p["nets"], side)
        style(p, fp)
        x1, y1, x2, y2 = rect_of(fp)
        hw, hh = (x2 - x1) / 2 + 0.12, (y2 - y1) / 2 + 0.12
        cands = []
        step = 0.25
        n = int(30 / step)
        for i in range(-n, n + 1):
            for j in range(-n, n + 1):
                cands.append((i * i + j * j, i * step, j * step))
        cands.sort()
        done = False
        for _, dx, dy in cands:
            cx, cy = round(ax + dx, 2), round(ay + dy, 2)
            for rot, (w2, h2) in ((0, (hw, hh)), (90, (hh, hw))):
                if free(side, (cx - w2, cy - h2, cx + w2, cy + h2)):
                    fp.SetPosition(pt(cx, cy))
                    fp.SetOrientationDegrees(rot)
                    occupied[side].append((cx - w2, cy - h2, cx + w2, cy + h2, p["ref"]))
                    done = True
                    break
            if done:
                break
        assert done, "no room for " + p["ref"]
        sides[p["ref"]] = side

    for n in design.RF_NETS:
        bd.net(n).SetNetClass(rf)
    bd.outline(W, H, 3.0)
    full = [(0, 0), (W, 0), (W, H), (0, H)]
    bd.zone("GND", pcbnew.In1_Cu, full)
    bd.zone("+3V3", pcbnew.In2_Cu, full)
    bd.zone("GND", pcbnew.F_Cu, full)
    bd.zone("GND", pcbnew.B_Cu, full)
    bd.text("MR-1 Handheld Multi-Radio  rev 0.3", 48, 143.5, 1.0, pcbnew.B_SilkS)
    for label, x, y in [("WIFI/BT", 15, 13.5), ("GNSS", 37, 19), ("LORA", 59, 25.5), ("WIFI6", 81, 13.5)]:
        bd.text(label, x, y, 0.9)
    return bd


def courtyard_check(bd):
    boxes = []
    for ref, fp in bd.fps.items():
        fp.BuildCourtyardCaches()
        for layer in (pcbnew.F_CrtYd, pcbnew.B_CrtYd):
            bb = fp.GetCourtyard(layer).BBox()
            if bb.GetWidth() > 0:
                boxes.append((ref, layer, bb))
    bad = []
    for i, (r1, l1, b1) in enumerate(boxes):
        if b1.GetLeft() < 0 or b1.GetTop() < 0 or b1.GetRight() > mm(W) or b1.GetBottom() > mm(H):
            if r1 not in ("J1", "J2", "J9", "J8", "J7", "D3", "U7", "J3", "J4", "J10", "J12", "SW9", "J16", "J17"):
                bad.append((r1, "outside board"))
        for r2, l2, b2 in boxes[i + 1:]:
            if l1 == l2 and b1.Intersects(b2):
                bad.append((r1, r2))
    return bad


def import_ses(bd, path):
    text = open(path).read().replace('(string_quote ")', "")
    ses = parse(text)
    routes = first(ses, "routes")
    res = float(first(routes, "resolution")[2])
    unit = {"um": 1e-3, "mm": 1.0, "mil": 0.0254}[str(first(routes, "resolution")[1])]
    k = unit / res
    layers = {"F.Cu": pcbnew.F_Cu, "In1.Cu": pcbnew.In1_Cu, "In2.Cu": pcbnew.In2_Cu, "B.Cu": pcbnew.B_Cu}
    nt = nv = 0
    for net in find(first(routes, "network_out"), "net"):
        name = str(net[1])
        for wire in find(net, "wire"):
            path_ = first(wire, "path")
            layer = layers[str(path_[1])]
            width = float(path_[2]) * k
            c = [float(v) * k for v in path_[3:]]
            pts = list(zip(c[0::2], c[1::2]))
            for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
                bd.track(name, layer, x1, -y1, x2, -y2, width)
                nt += 1
        for via in find(net, "via"):
            big = "Power" in str(via[1]) or "800" in str(via[1])
            bd.via(name, float(via[2]) * k, -float(via[3]) * k, 0.8 if big else 0.6, 0.4 if big else 0.3)
            nv += 1
    return nt, nv


if __name__ == "__main__":
    mode = sys.argv[1]
    bd = build()
    bad = courtyard_check(bd)
    print("courtyard problems:", bad)
    if mode == "place":
        bd.save(os.path.join(BUILD, "mr1_placed.kicad_pcb"))
        bd.save(os.path.join(HW, "mr1.kicad_pcb"))
        ok = pcbnew.ExportSpecctraDSN(bd.b, os.path.join(BUILD, "mr1.dsn"))
        print("dsn", ok)
    else:
        print("tracks, vias:", import_ses(bd, sys.argv[2]))
        bd.fill()
        out = os.path.join(HW, "mr1.kicad_pcb")
        bd.save(out)
        pcbnew.WriteDRCReport(bd.b, os.path.join(BUILD, "drc.rpt"), pcbnew.EDA_UNITS_MILLIMETRES, True)
        print("saved", out)
