# -*- coding: utf-8 -*-
"""Look for module names inside the game binary, in UTF-8 and UTF-16LE."""
import io
import sys

path = r"I:\SteamLibrary\steamapps\common\Elite Dangerous\Products\elite-dangerous-odyssey-64\EliteDangerous64.exe"
data = io.open(path, "rb").read()

needles = [
    "Frame Shift Drive",
    "Power Plant",
    "Прыжковый двигатель",
    "Энергоустановка",
    "Топливозаборник",
]

for n in needles:
    u8 = n.encode("utf-8")
    u16 = n.encode("utf-16-le")
    print(n, "utf8:", data.count(u8), "utf16:", data.count(u16))
