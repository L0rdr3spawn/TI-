"""Down-convert a KiCad 9 footprint (pads + lines only) to the KiCad 7 file format."""
import sys
from sexpr import Sym, parse, dump, find, first

src, dst = sys.argv[1], sys.argv[2]
fp = parse(open(src).read())
out = [Sym("footprint"), fp[1], [Sym("version"), 20221018], [Sym("generator"), Sym("multiradio_gen")],
       [Sym("layer"), "F.Cu"], first(fp, "descr"), first(fp, "tags"), [Sym("attr"), Sym("smd")]]
eff = [Sym("effects"), [Sym("font"), [Sym("size"), 1, 1], [Sym("thickness"), 0.15]]]
for p in find(fp, "property"):
    if p[1] in ("Reference", "Value"):
        out.append([Sym("fp_text"), Sym(p[1].lower()), p[2], first(p, "at"), first(p, "layer"), eff])
for ln in find(fp, "fp_line") + find(fp, "fp_rect") + find(fp, "fp_circle") + find(fp, "fp_poly"):
    out.append([x for x in ln if not (isinstance(x, list) and x[0] == "uuid")])
for t in find(fp, "fp_text"):
    out.append([x for x in t if not (isinstance(x, list) and x[0] in ("uuid", "unlocked"))])
for pad in find(fp, "pad"):
    out.append([x for x in pad if not (isinstance(x, list) and x[0] == "uuid")])
open(dst, "w").write(dump(out) + "\n")
