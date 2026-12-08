"""Generate hardware/mr1.kicad_sch from design.py (shelf-packed blocks, labels on pins)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import design
from kisch import Schematic, symbol_pins

G = 1.27
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "hardware", "mr1.kicad_sch")


def snap(v):
    return round(round(v / G) * G, 4)


sch = Schematic("mr1", "MR-1 Handheld Multi-Radio", paper="A0", custom=design.CUSTOM, rev="0.2", date="2026-12-08")
blocks = {}
for p in design.PARTS:
    blocks.setdefault(p["block"], []).append(p)

PAGE_W, MARGIN = 1189.0, 20.0
by = MARGIN + 10
bx = MARGIN
row_h = 0
for title, parts in blocks.items():
    cells = []
    for p in parts:
        pins = symbol_pins(sch._sym(p["sym"]))
        xs = [q[3] for q in pins] or [0]
        ys = [q[4] for q in pins] or [0]
        horiz = any(q[5] in (0, 180) for q in pins)
        vert = any(q[5] in (90, 270) for q in pins)
        lx = 17 if horiz else 7
        ly = 16 if vert else 6
        if p["sym"].startswith("power:"):
            lx, ly = 9, 10
        cells.append((p, -min(xs) + lx, max(xs) + lx, max(ys) + ly, -min(ys) + ly))
    # big parts first, then shelf-pack inside a block of limited width
    cells.sort(key=lambda c: -(c[3] + c[4]))
    maxw = 360.0
    placed = []
    x = y = 0.0
    shelf = 0.0
    width = 0.0
    for p, l, rr, t, b in cells:
        if x + l + rr > maxw and x > 0:
            x = 0.0
            y += shelf
            shelf = 0.0
        placed.append((p, x + l, y + t))
        x += l + rr
        width = max(width, x)
        shelf = max(shelf, t + b)
    height = y + shelf
    bw, bh = width + 10, height + 16
    if bx + bw > PAGE_W - MARGIN and bx > MARGIN:
        bx = MARGIN
        by += row_h + 8
        row_h = 0
    sch.box(snap(bx), snap(by), snap(bx + bw), snap(by + bh))
    sch.text(title, snap(bx + 3), snap(by + 7), 3.0)
    for p, px, py in placed:
        sch.add(p["ref"], p["sym"], p["value"], p["fp"], snap(bx + 5 + px), snap(by + 11 + py), p["nets"],
                on_board=p["pcb"] is not None, in_bom=p["pcb"] is not None and not p["ref"].startswith("H"))
    bx += bw + 8
    row_h = max(row_h, bh)

single = {n: v for n, v in sch.netpins.items() if len(v) < 2}
assert not single, "nets with a single pin: %s" % single
sch.write(OUT)
print("wrote", OUT, len(design.PARTS), "parts,", len(sch.netpins), "nets; page used to y=%.0f" % (by + row_h))
