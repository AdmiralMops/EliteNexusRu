# -*- coding: utf-8 -*-
"""Print the combat guide's English paragraphs, joined, one per line."""
import io
import sys

src = io.open("crates/nexus-app/src/pages/combat.rs", encoding="utf-8").read()


def strings_between(start, end):
    block = src[src.find(start):]
    block = block[: block.find(end)]
    out, buf, i, inside = [], [], 0, False
    while i < len(block):
        ch = block[i]
        if not inside:
            if ch == '"':
                inside = True
                buf = []
        else:
            if ch == "\\":
                nxt = block[i + 1]
                if nxt == "\n":
                    i += 2  # line continuation: join without space
                    continue
                buf.append({"n": "\n", "t": "\t", "\\": "\\", '"': '"'}.get(nxt, nxt))
                i += 2
                continue
            if ch == '"':
                inside = False
                out.append("".join(buf))
            else:
                buf.append(ch)
        i += 1
    return out


which = sys.argv[1] if len(sys.argv) > 1 else "short"
if which == "short":
    for t in strings_between("const SHORT", "];")[:3]:
        print(t.replace("\t", " ").strip())
else:
    for t in strings_between("const RULES_CHANGE", ";\n"):
        print(t.replace("\t", " ").strip())
