"""Objective layout check for a staging json (read-only, writes nothing).

Usage:  python tools/check_staging.py episodes/<name>
Exit code 0 = no FAIL lines, 1 = at least one FAIL.

Per shot it uses the layout ground lines/perches from layout/<bg>.json, unless the shot itself carries
"ground" and/or "perches" (in 1080x1920 frame pixels, AFTER any background zoom/crop): then those win.

Element flags the compositor may set (they exempt an element from one check, so use them honestly):
  "edge_cut": true   -> the element's cut edge (arm, sleeve, body) deliberately runs off-frame: skip off-frame check
  "airborne": true   -> flying / thrown / infographic: skip the ground check
  "held_by": "<id>"  -> carried by another element (ferret in Shep's mouth, egg in a hand): skip the ground check
"""
import glob
import json
import os
import sys

W, H = 1080, 1920
CAPTION = (1280, 1370)
GROUND_TOL = 40          # feet must be within this many px of a ground line or perch
UI_ZONE_TOP = 1450       # a hero's eyes below this sit in the YouTube Shorts bottom UI (approximate)

if len(sys.argv) < 2:
    sys.exit(__doc__)
here = os.path.abspath(sys.argv[1])
path = os.path.join(here, "build", "staging_final.json")
data = json.load(open(path, encoding="utf-8"))
layouts = {os.path.basename(f)[:-5]: json.load(open(f, encoding="utf-8"))
           for f in glob.glob(os.path.join(here, "layout", "*.json"))}


def ground_dist(ground, perches, x, y):
    best = None
    for poly in ground:
        for (x0, y0), (x1, y1) in zip(poly, poly[1:]):
            if x1 != x0 and min(x0, x1) <= x <= max(x0, x1):
                gy = y0 + (y1 - y0) * (x - x0) / (x1 - x0)
                d = abs(gy - y)
                best = d if best is None else min(best, d)
    for px, py in perches:
        d = ((px - x) ** 2 + (py - y) ** 2) ** 0.5
        best = d if best is None else min(best, d)
    return best


def eyes_of(e):
    """Eye centres in frame px; falls back to a head point 18% down the bbox."""
    pts = e.get("eye_centers_px") or []
    if pts:
        return [tuple(p) for p in pts]
    b = e["bbox"]
    return [((b[0] + b[2]) / 2, b[1] + 0.18 * (b[3] - b[1]))]


fails = 0
for s in data["shots"]:
    bg = s["background"]
    name = os.path.basename(bg["file"]).rsplit(".", 1)[0]
    lay = layouts.get(name, {})
    ground = s.get("ground", lay.get("ground", []))
    perches = s.get("perches", lay.get("perches", []))
    out = []
    els = [e for e in s.get("elements", []) if e.get("role") in ("hero", "crowd", "prop") and e.get("bbox")]
    heroes = [e for e in els if e["role"] == "hero"]
    for e in els:
        b = e["bbox"]
        tag = f'{e["role"]} {e.get("cast") or e.get("src") or e.get("id") or "?"}'
        if "vector" in str(e.get("cast", "")) + str(e.get("src", "")):
            out.append(f"FAIL {tag}: drawn vector prop; rule = real photo cutouts only")
        if not e.get("edge_cut") and (b[0] < 0 or b[1] < 0 or b[2] > W or b[3] > H):
            out.append(f"FAIL {tag}: off-frame bbox {b} (set edge_cut only if the cut edge is meant to exit)")
        fa = e.get("feet_anchor")
        if fa and e["role"] != "prop" and not e.get("airborne") and not e.get("held_by"):
            d = ground_dist(ground, perches, *fa)
            if d is None:
                out.append(f"FAIL {tag}: feet {fa} but this shot has no traced ground/perch (add shot 'ground')")
            elif d > GROUND_TOL:
                out.append(f"FAIL {tag}: feet {fa} are {d:.0f}px from the nearest ground line/perch ('{e.get('surface')}')")
        if e["role"] == "hero":
            for ex, ey in eyes_of(e):
                if CAPTION[0] - 40 <= ey <= CAPTION[1] + 40:
                    out.append(f"FAIL {tag}: eye/head at y={ey:.0f} is under the caption band {CAPTION}")
                elif ey > UI_ZONE_TOP:
                    out.append(f"FAIL {tag}: eye/head at y={ey:.0f} is below the caption, in the Shorts UI zone")
        if e["role"] == "crowd" and not e.get("airborne_infographic"):
            for h in heroes:
                r = 0.12 * (h["bbox"][3] - h["bbox"][1])
                for ex, ey in eyes_of(h):
                    if b[0] < ex + r and b[2] > ex - r and b[1] < ey + r and b[3] > ey - r and \
                            e.get("layer", 0) >= h.get("layer", 0):
                        out.append(f"FAIL {tag}: drawn over the hero's face ({h.get('cast')})")
                    elif b[0] < ex and b[2] > ex and b[1] < ey and b[3] > ey:
                        out.append(f"WARN {tag}: box surrounds the hero's face ({h.get('cast')}); check it is really behind and hidden")
    if out:
        print(f"S{int(s['shot']):02d} {s['start']:.2f}-{s['end']:.2f}s [{name}]")
        for line in out:
            print("   ", line)
            fails += line.startswith("FAIL")
print(f"\n{fails} FAIL line(s) in {path}")
sys.exit(1 if fails else 0)
