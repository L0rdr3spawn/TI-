"""Generate a KiCad 7 schematic (labels-on-pins style) from a design description."""
import copy
import uuid

from sexpr import Sym, parse, dump, find, first

SYMDIR = "/usr/share/kicad/symbols/"
_libs = {}
NS = uuid.UUID("6f1d3c0a-5b7e-4d53-9a51-0c5a7e2b9f10")


def uid(*key):
    return str(uuid.uuid5(NS, "/".join(str(k) for k in key)))


def _lib(name):
    if name not in _libs:
        _libs[name] = parse(open(SYMDIR + name + ".kicad_sym").read())
    return _libs[name]


def load_symbol(lib_id, custom=None):
    """Return a flattened (no 'extends') library symbol renamed to lib_id."""
    lib, name = lib_id.split(":")
    if custom and lib_id in custom:
        return copy.deepcopy(custom[lib_id])
    syms = {s[1]: s for s in find(_lib(lib), "symbol")}
    sym = copy.deepcopy(syms[name])
    ext = first(sym, "extends")
    if ext:
        parent = copy.deepcopy(syms[ext[1]])
        props = {p[1]: p for p in find(sym, "property")}
        out = []
        for item in parent:
            if isinstance(item, list) and item[0] == "property" and item[1] in props:
                out.append(props.pop(item[1]))
            elif isinstance(item, list) and item[0] == "symbol":
                item[1] = name + item[1][len(ext[1]):]
                out.append(item)
            else:
                out.append(item)
        out[1] = name
        sym = out
    sym[1] = lib_id
    return sym


def symbol_pins(sym):
    """[(number, name, type, x, y, angle)] for unit 1 / common pins."""
    res = []
    for unit in find(sym, "symbol"):
        for p in find(unit, "pin"):
            at = first(p, "at")
            res.append((first(p, "number")[1], first(p, "name")[1], str(p[1]),
                        float(at[1]), float(at[2]), int(float(at[3])) if len(at) > 3 else 0))
    return res


def make_box_symbol(lib_id, ref_prefix, left, right, top=(), bottom=(), width=None, footprint=""):
    """Build a rectangular custom symbol. Each side: list of (number, name, type) or None gaps."""
    P = 2.54
    rows = max(len(left), len(right), 1)
    cols = max(len(top), len(bottom))
    longest = max([len(p[1]) for p in list(left) + list(right) if p] + [4])
    w = width or max(2 * (longest * 1.1 + 2.54), (cols + 1) * P, 15.24)
    w = round(w / (2 * P) + 0.499) * 2 * P
    h = (rows + 1) * P
    h = round(h / (2 * P) + 0.499) * 2 * P
    x0, y0 = -w / 2, h / 2
    name = lib_id.split(":")[1]
    pins = []

    def pin(p, x, y, ang):
        num, nm, typ = p
        return [Sym("pin"), Sym(typ), Sym("line"), [Sym("at"), x, y, ang], [Sym("length"), 2.54],
                [Sym("name"), nm, [Sym("effects"), [Sym("font"), [Sym("size"), 1.27, 1.27]]]],
                [Sym("number"), num, [Sym("effects"), [Sym("font"), [Sym("size"), 1.27, 1.27]]]]]

    for i, p in enumerate(left):
        if p:
            pins.append(pin(p, x0 - 2.54, y0 - P * (i + 1), 0))
    for i, p in enumerate(right):
        if p:
            pins.append(pin(p, -x0 + 2.54, y0 - P * (i + 1), 180))
    tx0 = -P * (len(top) - 1) / 2
    for i, p in enumerate(top):
        if p:
            pins.append(pin(p, tx0 + P * i, y0 + 2.54, 270))
    bx0 = -P * (len(bottom) - 1) / 2
    for i, p in enumerate(bottom):
        if p:
            pins.append(pin(p, bx0 + P * i, -y0 - 2.54, 90))

    def prop(k, v, y, hide=False):
        eff = [Sym("effects"), [Sym("font"), [Sym("size"), 1.27, 1.27]]]
        if hide:
            eff.append(Sym("hide"))
        return [Sym("property"), k, v, [Sym("at"), 0, y, 0], eff]

    return [Sym("symbol"), lib_id, [Sym("in_bom"), Sym("yes")], [Sym("on_board"), Sym("yes")],
            prop("Reference", ref_prefix, y0 + 5.08), prop("Value", name, -y0 - 5.08),
            prop("Footprint", footprint, 0, True), prop("Datasheet", "", 0, True),
            [Sym("symbol"), name + "_0_1",
             [Sym("rectangle"), [Sym("start"), x0, y0], [Sym("end"), -x0, -y0],
              [Sym("stroke"), [Sym("width"), 0.254], [Sym("type"), Sym("default")]],
              [Sym("fill"), [Sym("type"), Sym("background")]]]],
            [Sym("symbol"), name + "_1_1"] + pins]


class Schematic:
    def __init__(self, project, title, paper="A1", custom=None, rev="A", date=""):
        self.project = project
        self.title = title
        self.paper = paper
        self.custom = custom or {}
        self.rev = rev
        self.date = date
        self.libsyms = {}
        self.items = []
        self.root = uid(project, "root")
        self.labels = set()
        self.netpins = {}

    def _sym(self, lib_id):
        if lib_id not in self.libsyms:
            self.libsyms[lib_id] = load_symbol(lib_id, self.custom)
        return self.libsyms[lib_id]

    def text(self, s, x, y, size=2.5):
        self.items.append([Sym("text"), s, [Sym("at"), x, y, 0],
                           [Sym("effects"), [Sym("font"), [Sym("size"), size, size], Sym("bold")],
                            [Sym("justify"), Sym("left"), Sym("bottom")]],
                           [Sym("uuid"), uid("text", s, x, y)]])

    def box(self, x1, y1, x2, y2):
        self.items.append([Sym("rectangle"), [Sym("start"), x1, y1], [Sym("end"), x2, y2],
                           [Sym("stroke"), [Sym("width"), 0.2], [Sym("type"), Sym("dash")]],
                           [Sym("fill"), [Sym("type"), Sym("none")]],
                           [Sym("uuid"), uid("box", x1, y1, x2, y2)]])

    def add(self, ref, lib_id, value, footprint, x, y, nets, in_bom=True, on_board=True):
        """nets: {pin number: net name or None}. Pins missing from nets get a no-connect flag."""
        sym = self._sym(lib_id)
        pins = symbol_pins(sym)
        xs = [p[3] for p in pins] or [0]
        ys = [p[4] for p in pins] or [0]
        small = len(pins) <= 2 and not lib_id.startswith("power:")

        def prop(k, v, px, py, hide=False, just=None):
            eff = [Sym("effects"), [Sym("font"), [Sym("size"), 1.27, 1.27]]]
            if just:
                eff.append([Sym("justify"), Sym(just)])
            if hide:
                eff.append(Sym("hide"))
            return [Sym("property"), k, v, [Sym("at"), px, py, 0], eff]

        if small:
            props = [prop("Reference", ref, x + 2.2, y - 1.2, just="left"),
                     prop("Value", value, x + 2.2, y + 1.2, just="left")]
        else:
            props = [prop("Reference", ref, x + min(xs), y - max(ys) - 3.2, just="left"),
                     prop("Value", value, x + min(xs), y - max(ys) - 1.3, just="left")]
        if lib_id.startswith("power:"):
            props = [prop("Reference", ref, x, y, hide=True), prop("Value", value, x, y - 5)]
        props += [prop("Footprint", footprint, x, y, hide=True), prop("Datasheet", "", x, y, hide=True)]
        node = [Sym("symbol"), [Sym("lib_id"), lib_id], [Sym("at"), x, y, 0], [Sym("unit"), 1],
                [Sym("in_bom"), Sym("yes" if in_bom else "no")],
                [Sym("on_board"), Sym("yes" if on_board else "no")], [Sym("dnp"), Sym("no")],
                [Sym("uuid"), uid("sym", ref)]] + props
        seen = set()
        for num, name, typ, px, py, ang in pins:
            if num in seen:
                continue
            seen.add(num)
            node.append([Sym("pin"), num, [Sym("uuid"), uid("pin", ref, num)]])
            ax, ay = round(x + px, 4), round(y - py, 4)
            net = nets.get(num)
            if net is None:
                if (ax, ay, "NC") not in self.labels and typ != "no_connect":
                    self.labels.add((ax, ay, "NC"))
                    self.items.append([Sym("no_connect"), [Sym("at"), ax, ay],
                                       [Sym("uuid"), uid("nc", ref, num)]])
                continue
            self.netpins.setdefault(net, []).append((ref, num))
            if (ax, ay, net) in self.labels:
                continue
            self.labels.add((ax, ay, net))
            lang = {0: 180, 180: 0, 90: 270, 270: 90}[ang]
            just = "right" if lang in (180, 270) else "left"
            self.items.append([Sym("label"), net, [Sym("at"), ax, ay, lang],
                               [Sym("effects"), [Sym("font"), [Sym("size"), 1.27, 1.27]],
                                [Sym("justify"), Sym(just), Sym("bottom")]],
                               [Sym("uuid"), uid("lbl", ref, num)]])
        extra = set(nets) - seen
        assert not extra, "%s: unknown pins %s" % (ref, extra)
        node.append([Sym("instances"), [Sym("project"), self.project,
                     [Sym("path"), "/" + self.root, [Sym("reference"), ref], [Sym("unit"), 1]]]])
        self.items.append(node)

    def write(self, path):
        doc = [Sym("kicad_sch"), [Sym("version"), 20230121], [Sym("generator"), Sym("multiradio_gen")],
               [Sym("uuid"), self.root], [Sym("paper"), self.paper],
               [Sym("title_block"), [Sym("title"), self.title], [Sym("date"), self.date],
                [Sym("rev"), self.rev]],
               [Sym("lib_symbols")] + list(self.libsyms.values())]
        doc += self.items
        doc.append([Sym("sheet_instances"), [Sym("path"), "/", [Sym("page"), "1"]]])
        open(path, "w").write(dump(doc) + "\n")
