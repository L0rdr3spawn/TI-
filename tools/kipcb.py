"""Small helpers around the pcbnew (KiCad 7) scripting API. Run with /usr/bin/python3."""
import os

import pcbnew

FPDIR = "/usr/share/kicad/footprints/"
HERE = os.path.dirname(os.path.abspath(__file__))
LOCAL = os.path.join(HERE, "..", "hardware", "lib")


def mm(v):
    return pcbnew.FromMM(float(v))


def pt(x, y):
    return pcbnew.VECTOR2I(mm(x), mm(y))


class Board:
    def __init__(self, layers=4):
        self.b = pcbnew.BOARD()
        self.b.SetCopperLayerCount(layers)
        self.nets = {}
        self.fps = {}

    def net(self, name):
        if name not in self.nets:
            ni = pcbnew.NETINFO_ITEM(self.b, name)
            self.b.Add(ni)
            self.nets[name] = ni
        return self.nets[name]

    def add(self, ref, fp_id, value, x, y, rot=0, nets=None, side="F"):
        lib, name = fp_id.split(":")
        path = os.path.join(LOCAL, lib + ".pretty")
        if not os.path.isdir(path):
            path = FPDIR + lib + ".pretty"
        fp = pcbnew.FootprintLoad(path, name)
        assert fp is not None, fp_id
        fp.SetFPID(pcbnew.LIB_ID(lib, name))
        fp.SetReference(ref)
        fp.SetValue(value)
        self.b.Add(fp)
        fp.SetPosition(pt(x, y))
        if side == "B":
            fp.Flip(pt(x, y), False)
        fp.SetOrientationDegrees(rot)
        padnames = set()
        for pad in fp.Pads():
            padnames.add(pad.GetNumber())
            n = (nets or {}).get(pad.GetNumber())
            if n:
                pad.SetNet(self.net(n))
        missing = {k for k, v in (nets or {}).items() if v} - padnames
        assert not missing, "%s (%s): pins without pad: %s" % (ref, fp_id, missing)
        self.fps[ref] = fp
        return fp

    def outline(self, w, h, r=3.0):
        def seg(x1, y1, x2, y2):
            s = pcbnew.PCB_SHAPE(self.b)
            s.SetShape(pcbnew.SHAPE_T_SEGMENT)
            s.SetStart(pt(x1, y1))
            s.SetEnd(pt(x2, y2))
            s.SetLayer(pcbnew.Edge_Cuts)
            s.SetWidth(mm(0.1))
            self.b.Add(s)

        def arc(cx, cy, sx, sy, ex, ey):
            s = pcbnew.PCB_SHAPE(self.b)
            s.SetShape(pcbnew.SHAPE_T_ARC)
            s.SetCenter(pt(cx, cy))
            s.SetStart(pt(sx, sy))
            s.SetEnd(pt(ex, ey))
            s.SetLayer(pcbnew.Edge_Cuts)
            s.SetWidth(mm(0.1))
            self.b.Add(s)

        seg(r, 0, w - r, 0)
        seg(w, r, w, h - r)
        seg(w - r, h, r, h)
        seg(0, h - r, 0, r)
        arc(w - r, r, w - r, 0, w, r)
        arc(w - r, h - r, w, h - r, w - r, h)
        arc(r, h - r, r, h, 0, h - r)
        arc(r, r, 0, r, r, 0)

    def zone(self, netname, layer, pts, clearance=0.25, min_w=0.2, priority=0, keepout=False):
        z = pcbnew.ZONE(self.b)
        z.SetLayer(layer)
        if keepout:
            z.SetIsRuleArea(True)
            z.SetDoNotAllowCopperPour(True)
            z.SetDoNotAllowTracks(True)
            z.SetDoNotAllowVias(True)
            z.SetDoNotAllowPads(False)
            z.SetDoNotAllowFootprints(False)
            ls = pcbnew.LSET()
            for l in layer if isinstance(layer, (list, tuple)) else [layer]:
                ls.AddLayer(l)
            z.SetLayerSet(ls)
        else:
            z.SetNet(self.net(netname))
            z.SetLocalClearance(mm(clearance))
            z.SetMinThickness(mm(min_w))
            z.SetAssignedPriority(priority)
            z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
            z.SetThermalReliefGap(mm(0.3))
            z.SetThermalReliefSpokeWidth(mm(0.4))
        ol = z.Outline()
        ol.NewOutline()
        for x, y in pts:
            ol.Append(mm(x), mm(y))
        self.b.Add(z)
        return z

    def text(self, s, x, y, size=1.0, layer=pcbnew.F_SilkS, rot=0):
        t = pcbnew.PCB_TEXT(self.b)
        t.SetText(s)
        t.SetPosition(pt(x, y))
        t.SetLayer(layer)
        t.SetTextSize(pcbnew.VECTOR2I(mm(size), mm(size)))
        t.SetTextThickness(mm(size * 0.15))
        t.SetTextAngleDegrees(rot)
        if layer == pcbnew.B_SilkS:
            t.SetMirrored(True)
        self.b.Add(t)
        return t

    def track(self, net, layer, x1, y1, x2, y2, w):
        t = pcbnew.PCB_TRACK(self.b)
        t.SetStart(pt(x1, y1))
        t.SetEnd(pt(x2, y2))
        t.SetWidth(mm(w))
        t.SetLayer(layer)
        t.SetNet(self.net(net))
        self.b.Add(t)

    def via(self, net, x, y, dia=0.6, drill=0.3):
        v = pcbnew.PCB_VIA(self.b)
        v.SetPosition(pt(x, y))
        v.SetWidth(mm(dia))
        v.SetDrill(mm(drill))
        v.SetNet(self.net(net))
        v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
        self.b.Add(v)

    def fill(self):
        pcbnew.ZONE_FILLER(self.b).Fill(self.b.Zones())

    def save(self, path):
        pcbnew.SaveBoard(path, self.b)
