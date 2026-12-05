# -*- coding: utf-8 -*-
"""Print the `lead` strings of the combat guide's topics, one per line."""
import io

src = io.open("crates/nexus-app/src/pages/combat.rs", encoding="utf-8").read()

out, buf, i, state = [], [], 0, None
while i < len(src):
    ch = src[i]
    if state is None:
        if src.startswith("lead: \"", i):
            state = "in"
            buf = []
            i += 7
            continue
    else:
        if ch == "\\":
            nxt = src[i + 1]
            if nxt == "\n":
                i += 2
                continue
            buf.append({"n": "\n", "t": "\t", "\\": "\\", '"': '"'}.get(nxt, nxt))
            i += 2
            continue
        if ch == '"':
            out.append("".join(buf))
            state = None
        else:
            buf.append(ch)
    i += 1

for t in out:
    print(t.strip())
