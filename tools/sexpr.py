"""Minimal S-expression reader/writer for KiCad files."""


class Sym(str):
    """Unquoted atom."""


def parse(text):
    pos = 0
    n = len(text)
    stack = [[]]
    while pos < n:
        c = text[pos]
        if c in " \t\r\n":
            pos += 1
        elif c == "(":
            new = []
            stack[-1].append(new)
            stack.append(new)
            pos += 1
        elif c == ")":
            stack.pop()
            pos += 1
        elif c == '"':
            j = pos + 1
            out = []
            while text[j] != '"':
                if text[j] == "\\":
                    j += 1
                    out.append({"n": "\n"}.get(text[j], text[j]))
                else:
                    out.append(text[j])
                j += 1
            stack[-1].append("".join(out))
            pos = j + 1
        else:
            j = pos
            while j < n and text[j] not in " \t\r\n()":
                j += 1
            stack[-1].append(Sym(text[pos:j]))
            pos = j
    return stack[0][0]


def dump(node, indent=0):
    if isinstance(node, list):
        simple = all(not isinstance(x, list) for x in node)
        if simple:
            return "(" + " ".join(dump(x) for x in node) + ")"
        pad = "\n" + "  " * (indent + 1)
        parts = []
        head = True
        for x in node:
            if isinstance(x, list):
                head = False
                parts.append(pad + dump(x, indent + 1))
            else:
                parts.append((" " if parts else "") + dump(x) if head else pad + dump(x))
        return "(" + "".join(parts) + "\n" + "  " * indent + ")"
    if isinstance(node, Sym):
        return str(node)
    if isinstance(node, str):
        return '"' + node.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n") + '"'
    if isinstance(node, float):
        s = ("%.4f" % node).rstrip("0").rstrip(".")
        return s if s not in ("-0", "") else "0"
    return str(node)


def find(node, key):
    return [x for x in node if isinstance(x, list) and x and x[0] == key]


def first(node, key):
    r = find(node, key)
    return r[0] if r else None
