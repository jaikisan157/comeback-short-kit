"""Draws the big cartoon eyes onto the cutouts.

Usage: python tools/draw_eyes.py episodes/<name>
For every entry in characters/cast.json that has "eyes" [{"x","y","r"}] (pixels in the cutout, centred on the REAL pupil)
it writes characters/<file>_eyes.png, sets "eyes_file", and makes characters/eyes_check.png (head without / with eye).
"""
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw

ep = Path(sys.argv[1])
cast_path = ep / "characters" / "cast.json"
cast = json.loads(cast_path.read_text(encoding="utf-8"))
S = 4                                   # draw big, shrink: smooth edges
rows = []
for name, c in cast.items():
    if not c.get("eyes"):
        continue
    raw = Image.open(ep / c["src"]).convert("RGBA")
    im = raw.copy()
    look = {"left": -0.18, "right": 0.18}.get(c.get("facing"), 0)
    for e in c["eyes"]:
        r = e["r"]
        n = int(2 * r + 4) * S
        eye = Image.new("RGBA", (n, n))
        d = ImageDraw.Draw(eye)
        m, R = n / 2, r * S
        d.ellipse([m - R, m - R, m + R, m + R], fill=(17, 17, 17, 255))
        R *= 0.88
        d.ellipse([m - R, m - R, m + R, m + R], fill="white")
        px, P = m + look * r * S, r * S * 0.45
        d.ellipse([px - P, m - P, px + P, m + P], fill=(17, 17, 17, 255))
        eye = eye.resize((n // S, n // S), Image.LANCZOS)
        layer = Image.new("RGBA", im.size)
        layer.paste(eye, (round(e["x"] - n / S / 2), round(e["y"] - n / S / 2)))
        im.alpha_composite(layer)
    c["eyes_file"] = c["src"].replace(".png", "_eyes.png")
    im.save(ep / c["eyes_file"])
    cx = sum(e["x"] for e in c["eyes"]) / len(c["eyes"])
    cy = sum(e["y"] for e in c["eyes"]) / len(c["eyes"])
    h = 4 * max(e["r"] for e in c["eyes"])
    row = Image.new("RGB", (620, 330), (110, 110, 110))
    for i, pic in enumerate((raw, im)):
        crop = pic.crop((int(cx - h), int(cy - h), int(cx + h), int(cy + h))).resize((290, 290))
        row.paste(crop, (10 + i * 305, 30), crop)
    ImageDraw.Draw(row).text((10, 8), name, fill="white")
    rows.append(row)
cast_path.write_text(json.dumps(cast, indent=1, ensure_ascii=False), encoding="utf-8")
if rows:
    sheet = Image.new("RGB", (620 * 2, 330 * ((len(rows) + 1) // 2)), (80, 80, 80))
    for i, row in enumerate(rows):
        sheet.paste(row, (620 * (i % 2), 330 * (i // 2)))
    sheet.save(ep / "characters" / "eyes_check.png")
print(f"{len(rows)} cutouts got eyes")
