# -*- coding: utf-8 -*-
"""Dump the combat guide's topic titles, leads and bullet points, one per line."""
import io

src = io.open("crates/nexus-app/src/pages/combat.rs", encoding="utf-8").read()
for name in ("const TROUBLE",):
    start = src.find(name)
block = src[start : src.find("const ", start + 10)]

strings, buf, inside, i = [], [], False, 0
while i < len(block):
    ch = block[i]
    if not inside:
        if ch == '"':
            inside, buf = True, []
    elif ch == "\\":
        nxt = block[i + 1]
        if nxt == "\n":
            i += 2
            continue
        buf.append({"n": "\n", "t": "\t", "\\": "\\", '"': '"'}.get(nxt, nxt))
        i += 2
        continue
    elif ch == '"':
        inside = False
        strings.append("".join(buf))
    else:
        buf.append(ch)
    i += 1

for s in strings:
    text = s.strip()
    if text:
        print(text)
