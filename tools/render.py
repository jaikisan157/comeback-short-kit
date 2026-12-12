"""2D cutout Short renderer.

Reads <episode>/build/staging_final.json, script/voice/words.json and characters/cast.json.

Usage (from the repo root):
  python tools/render.py episodes/<name> --stills         one still per shot + stills_sheet.png
  python tools/render.py episodes/<name> --motion-strips  6 frames per busy shot
  python tools/render.py episodes/<name> --video          silent.mp4 + sfx_cues.json
  python tools/render.py episodes/<name> --final          video + sound mix -> build/FINAL.mp4
"""
import os
for _var in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_var] = "2"

import sys
import json
import math
import time
import ctypes
import argparse
import subprocess
from collections import deque

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

# Below Normal priority on Windows
try:
    ctypes.windll.kernel32.SetPriorityClass(-1, 0x00004000)
except Exception:
    pass

TOOLS = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, TOOLS)
if len(sys.argv) < 2 or sys.argv[1].startswith("-"):
    sys.exit(__doc__)
HERE = os.path.abspath(sys.argv[1])   # the episode folder

from common import FFMPEG, FONT_PATH
from thermal import Thermal
import motion as M

W, H = 1080, 1920
FPS = 30.0
STAGING_PATH = os.path.join(HERE, "build", "staging_final.json")
WORDS_PATH = os.path.join(HERE, "script", "voice", "words.json")
CAST_PATH = os.path.join(HERE, "characters", "cast.json")
GPU_LOCK = os.path.join(HERE, "GPU_BUSY.txt")

# ---------------------------------------------------------------------------
# Global caches (loaded once)
# ---------------------------------------------------------------------------
_STAGING = json.load(open(STAGING_PATH, encoding="utf-8"))
_WORDS = json.load(open(WORDS_PATH, encoding="utf-8"))
_CAST = json.load(open(CAST_PATH, encoding="utf-8"))
_SHOTS = _STAGING["shots"]
DURATION = float(_STAGING["format"]["duration"])

_IMG_CACHE = {}
_BG_CACHE = {}
_FONT_CACHE = {}
_SIL_CACHE = {}
_SHADOW_CACHE = {}
_CAPTION_CACHE = {}
_GRAPHIC_CACHE = {}


def get_font(size: int) -> ImageFont.FreeTypeFont:
    size = max(10, int(round(size)))
    if size not in _FONT_CACHE:
        _FONT_CACHE[size] = ImageFont.truetype(FONT_PATH, size)
    return _FONT_CACHE[size]


def keep_largest_alpha_component(im: Image.Image) -> Image.Image:
    arr = np.array(im.convert("RGBA"))
    mask = arr[:, :, 3] > 15
    h, w = mask.shape
    sh, sw = max(1, h // 4), max(1, w // 4)
    small = np.array(Image.fromarray((mask * 255).astype(np.uint8)).resize((sw, sh), Image.NEAREST)) > 127
    visited = np.zeros_like(small, dtype=bool)
    best_comp = None
    best_size = 0
    for y in range(sh):
        for x in range(sw):
            if small[y, x] and not visited[y, x]:
                q = deque([(y, x)])
                visited[y, x] = True
                comp = []
                while q:
                    cy, cx = q.popleft()
                    comp.append((cy, cx))
                    for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                        ny, nx = cy + dy, cx + dx
                        if 0 <= ny < sh and 0 <= nx < sw and small[ny, nx] and not visited[ny, nx]:
                            visited[ny, nx] = True
                            q.append((ny, nx))
                if len(comp) > best_size:
                    best_size = len(comp)
                    best_comp = comp
    if best_comp is None:
        return im
    keep_small = np.zeros_like(small, dtype=np.uint8)
    for cy, cx in best_comp:
        keep_small[cy, cx] = 255
    keep_full = np.array(
        Image.fromarray(keep_small).resize((w, h), Image.NEAREST).filter(ImageFilter.MaxFilter(9))
    ) > 127
    arr[~keep_full, 3] = 0
    return Image.fromarray(arr, "RGBA")


def load_rgba(rel_path: str, size: tuple[int, int] | None = None, clean_kits: bool = False) -> Image.Image:
    key = (rel_path, size, clean_kits)
    if key not in _IMG_CACHE:
        p = os.path.join(HERE, rel_path)
        im = Image.open(p).convert("RGBA")
        if clean_kits or "ferret_kits" in rel_path:
            im = keep_largest_alpha_component(im)
        if size is not None and im.size != tuple(size):
            im = im.resize((max(1, int(size[0])), max(1, int(size[1]))), Image.LANCZOS)
        _IMG_CACHE[key] = im
    return _IMG_CACHE[key]


def make_silhouette(im: Image.Image, hex_color: str, opacity: float = 1.0) -> Image.Image:
    key = (id(im), hex_color, round(opacity, 2))
    if key not in _SIL_CACHE:
        c = hex_color.lstrip("#")
        r, g, b = int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16)
        arr = np.array(im)
        out = np.zeros_like(arr)
        out[:, :, 0] = r
        out[:, :, 1] = g
        out[:, :, 2] = b
        out[:, :, 3] = (arr[:, :, 3].astype(np.float32) * opacity).astype(np.uint8)
        _SIL_CACHE[key] = Image.fromarray(out, "RGBA")
    return _SIL_CACHE[key]


def get_shot_bg(shot: dict) -> Image.Image:
    snum = shot["shot"]
    if snum in _BG_CACHE:
        return _BG_CACHE[snum]
    bg_cfg = shot["background"]
    im = Image.open(os.path.join(HERE, bg_cfg["file"])).convert("RGBA")
    if im.size != (W, H):
        im = im.resize((W, H), Image.LANCZOS)

    # Pictures glued onto the background (e.g. a globe on a star field)
    for ov in bg_cfg.get("overlays", []):
        ow, oh = ov["size"]
        im.alpha_composite(load_rgba(ov["file"], (ow, oh)), (ov["center"][0] - ow // 2, ov["center"][1] - oh // 2))

    # Apply bg_zoom (G1)
    bz = bg_cfg.get("bg_zoom")
    if bz and bz.get("scale", 1.0) > 1.0:
        z = float(bz["scale"])
        cw, ch = W / z, H / z
        cx = W * 0.5
        if bz.get("anchor") == "bottom":
            x0 = cx - cw * 0.5
            y0 = H - ch
            x1 = cx + cw * 0.5
            y1 = H
        elif bz.get("anchor") == "top":
            x0, y0, x1, y1 = cx - cw * 0.5, 0.0, cx + cw * 0.5, ch
        else:
            x0, y0, x1, y1 = cx - cw * 0.5, H * 0.5 - ch * 0.5, cx + cw * 0.5, H * 0.5 + ch * 0.5
        im = im.crop((x0, y0, x1, y1)).resize((W, H), Image.LANCZOS)

    treat = bg_cfg.get("treatment", "sharp")
    if treat.startswith("blurred_"):
        rad = int(treat.split("_")[1].replace("px", ""))
        im = im.filter(ImageFilter.GaussianBlur(radius=rad))
    elif treat.startswith("darkened_"):
        pct = int(treat.split("_")[1]) / 100.0
        black = Image.new("RGBA", (W, H), (0, 0, 0, int(255 * pct)))
        im = Image.alpha_composite(im, black)

    _BG_CACHE[snum] = im
    return im


def shot_at(t: float) -> dict:
    for s in _SHOTS:
        if s["start"] <= t < s["end"]:
            return s
    return _SHOTS[-1]


# ---------------------------------------------------------------------------
# Drawing helpers: shadows, graphics, captions
# ---------------------------------------------------------------------------
def draw_contact_shadow(canvas: Image.Image, fx: float, fy: float, width_px: float):
    sw = max(36, int(width_px * 0.62))
    sh = max(14, int(sw * 0.24))
    pad = 16
    key = (sw, sh)
    if key not in _SHADOW_CACHE:
        box_im = Image.new("RGBA", (sw + pad * 2, sh + pad * 2), (0, 0, 0, 0))
        d = ImageDraw.Draw(box_im)
        d.ellipse([pad, pad, pad + sw, pad + sh], fill=(0, 0, 0, 110))
        _SHADOW_CACHE[key] = box_im.filter(ImageFilter.GaussianBlur(radius=7))
    box_im = _SHADOW_CACHE[key]
    dx = int(round(fx - sw / 2 - pad))
    dy = int(round(fy - sh / 2 - pad))
    composite_clipped(canvas, box_im, dx, dy)


def composite_clipped(canvas: Image.Image, im: Image.Image, px: int, py: int):
    """Fast alpha_composite of `im` onto `canvas` at `(px, py)` with bounds clipping."""
    iw, ih = im.size
    if px >= W or py >= H or px + iw <= 0 or py + ih <= 0:
        return
    if px >= 0 and py >= 0 and px + iw <= W and py + ih <= H:
        canvas.alpha_composite(im, (px, py))
        return
    sx0 = max(0, -px)
    sy0 = max(0, -py)
    sx1 = min(iw, W - px)
    sy1 = min(ih, H - py)
    if sx1 <= sx0 or sy1 <= sy0:
        return
    dx0 = max(0, px)
    dy0 = max(0, py)
    canvas.alpha_composite(im, (dx0, dy0), (sx0, sy0, sx1, sy1))


def fit_text(text: str, max_w: int, max_h: int, start_size: int = 56) -> ImageFont.FreeTypeFont:
    for sz in range(start_size, 14, -2):
        f = get_font(sz)
        bb = f.getbbox(text)
        if (bb[2] - bb[0]) <= max_w and (bb[3] - bb[1]) <= max_h:
            return f
    return get_font(14)


def draw_outlined_text(draw: ImageDraw.ImageDraw, xy, text: str, font, fill, stroke_fill=(0, 0, 0, 255),
                       stroke_w: int = 4, anchor: str = "mm", shadow: bool = True):
    if shadow:
        draw.text((xy[0] + 3, xy[1] + 4), text, font=font, fill=(0, 0, 0, 160),
                  stroke_width=stroke_w, stroke_fill=(0, 0, 0, 160), anchor=anchor)
    draw.text(xy, text, font=font, fill=fill, stroke_width=stroke_w, stroke_fill=stroke_fill, anchor=anchor)


def render_graphic(canvas: Image.Image, g: dict, t: float):
    gtype = g["type"]
    t0 = float(g.get("t0", 0.0))
    if t < t0:
        return
    bbox = g["bbox"]
    x0, y0, x1, y1 = bbox
    bw, bh = max(1, x1 - x0), max(1, y1 - y0)
    cx, cy = (x0 + x1) * 0.5, (y0 + y1) * 0.5
    text = str(g.get("text", ""))
    mot = g.get("motion", {})
    mfn = mot.get("fn", "pop_scale")

    sc = 1.0
    if gtype == "ink_stamp" and "fn" not in mot:
        sc = M.marker_pop(t, t0, duration=0.14, slam_scale=1.65)
    elif mfn == "pop_scale":
        sc = M.pop_scale(t, t0, duration=0.18, overshoot=1.2)
    elif mfn == "marker_pop":
        sc = M.marker_pop(t, t0, duration=0.14, slam_scale=1.55)
    if sc <= 0.01:
        return

    if gtype == "floating_hearts":
        for k in range(3):
            ht0 = t0 + k * 0.18
            dx, dy, hsc, alpha = M.floating_heart(t, ht0, duration=0.85, rise_px=110, sway_px=14)
            if alpha <= 0.02 or hsc <= 0.02:
                continue
            hs = max(24, int(44 * hsc))
            him = Image.new("RGBA", (hs * 2, hs * 2), (0, 0, 0, 0))
            hd = ImageDraw.Draw(him)
            # Simple heart polygon
            r = hs * 0.45
            hcx, hcy = hs, hs
            hd.ellipse([hcx - r, hcy - r * 0.7, hcx, hcy + r * 0.3], fill=(255, 92, 138, int(255 * alpha)))
            hd.ellipse([hcx, hcy - r * 0.7, hcx + r, hcy + r * 0.3], fill=(255, 92, 138, int(255 * alpha)))
            hd.polygon([(hcx - r * 0.98, hcy - r * 0.05), (hcx + r * 0.98, hcy - r * 0.05), (hcx, hcy + r * 1.15)],
                       fill=(255, 92, 138, int(255 * alpha)))
            canvas.alpha_composite(him, (int(cx + dx - hs + (k - 1) * 28), int(cy + dy - hs)))
        return

    pad = 24
    gw, gh = bw + pad * 2, bh + pad * 2
    is_dynamic = gtype in ("measure_bar", "chalkboard") or (gtype == "counter_badge" and mfn == "counter_value")
    cache_key = (gtype, text, bw, bh)
    if not is_dynamic and cache_key in _GRAPHIC_CACHE:
        gim = _GRAPHIC_CACHE[cache_key]
    else:
        # Render graphic into local padded RGBA surface then scale around center
        gim = Image.new("RGBA", (gw, gh), (0, 0, 0, 0))
        gd = ImageDraw.Draw(gim)
        lx0, ly0, lx1, ly1 = pad, pad, pad + bw, pad + bh
        lcx, lcy = gw * 0.5, gh * 0.5

        if gtype == "story_badge":
            gd.ellipse([lx0 + 4, ly0 + 6, lx1 + 4, ly1 + 6], fill=(0, 0, 0, 140))
            gd.ellipse([lx0, ly0, lx1, ly1], fill=(255, 132, 24, 255), outline=(0, 0, 0, 255), width=6)
            f = fit_text(text, int(bw * 0.72), int(bh * 0.72), 68)
            draw_outlined_text(gd, (lcx, lcy), text, f, (255, 255, 255, 255), stroke_w=4)

        elif gtype == "name_tag":
            gd.rounded_rectangle([lx0 + 4, ly0 + 6, lx1 + 4, ly1 + 6], radius=24, fill=(0, 0, 0, 140))
            gd.rounded_rectangle([lx0, ly0, lx1, ly1], radius=24, fill=(255, 92, 138, 255), outline=(255, 255, 255, 255), width=5)
            f = fit_text(text, int(bw * 0.88), int(bh * 0.72), 48)
            draw_outlined_text(gd, (lcx, lcy), text, f, (255, 255, 255, 255), stroke_w=3, shadow=False)
            gim = gim.rotate(-2.0, resample=Image.BICUBIC, expand=False)

        elif gtype == "counter_badge":
            gd.rounded_rectangle([lx0 + 4, ly0 + 6, lx1 + 4, ly1 + 6], radius=20, fill=(0, 0, 0, 140))
            gd.rounded_rectangle([lx0, ly0, lx1, ly1], radius=20, fill=(24, 28, 34, 240), outline=(235, 240, 245, 255), width=4)
            disp = text
            if mfn == "counter_value":
                t_start = float(mot.get("t0", t0))
                t_end = float(mot.get("t1", t_start + 0.8))
                val = M.counter_value(t, t_start, t_end, int(mot.get("start_val", 0)), int(mot.get("end_val", 100)))
                if "4 -> 400" in text:
                    disp = f"4 -> {val}"
                elif "10,000+" in text:
                    disp = f"{val:,}+ BORN"
                elif "300+" in text:
                    disp = f"{val}+ RELEASED"
                elif "607" in text:
                    disp = f"{val} TOTAL"
                else:
                    disp = f"{val:,}"
            f = fit_text(disp, int(bw * 0.88), int(bh * 0.72), 54)
            draw_outlined_text(gd, (lcx, lcy), disp, f, (255, 200, 48, 255), stroke_w=3, shadow=False)

        elif gtype in ("callout_badge", "warning_badge"):
            bg_col = (180, 24, 24, 240) if gtype == "warning_badge" else (24, 28, 34, 240)
            out_col = (255, 210, 60, 255) if gtype == "warning_badge" else (235, 240, 245, 255)
            gd.rounded_rectangle([lx0 + 4, ly0 + 6, lx1 + 4, ly1 + 6], radius=18, fill=(0, 0, 0, 140))
            gd.rounded_rectangle([lx0, ly0, lx1, ly1], radius=18, fill=bg_col, outline=out_col, width=4)
            f = fit_text(text, int(bw * 0.88), int(bh * 0.72), 46)
            draw_outlined_text(gd, (lcx, lcy), text, f, (255, 255, 255, 255), stroke_w=3, shadow=False)

        elif gtype == "year_label":
            f = fit_text(text, int(bw * 0.95), int(bh * 0.90), 80)
            draw_outlined_text(gd, (lcx, lcy), text, f, (255, 255, 255, 255), stroke_w=6)

        elif gtype == "red_x":
            thick = max(14, int(min(bw, bh) * 0.20))
            gd.line([(lx0 + 10, ly0 + 10), (lx1 - 10, ly1 - 10)], fill=(0, 0, 0, 255), width=thick + 10)
            gd.line([(lx1 - 10, ly0 + 10), (lx0 + 10, ly1 - 10)], fill=(0, 0, 0, 255), width=thick + 10)
            gd.line([(lx0 + 10, ly0 + 10), (lx1 - 10, ly1 - 10)], fill=(235, 36, 36, 255), width=thick)
            gd.line([(lx1 - 10, ly0 + 10), (lx0 + 10, ly1 - 10)], fill=(235, 36, 36, 255), width=thick)

        elif gtype == "question_mark":
            f = fit_text("?", bw, bh, 96)
            draw_outlined_text(gd, (lcx, lcy), "?", f, (240, 42, 42, 255), stroke_w=6)

        elif gtype == "flag_pin":
            # Simple flag of horizontal bands; colours come from the graphic's "bands"
            gd.rectangle([lx0 + 4, ly0 + 6, lx1 + 4, ly1 + 6], fill=(0, 0, 0, 140))
            bands = [tuple(c) + (255,) for c in g["bands"]]
            band_h = bh / len(bands)
            for bi, bcol in enumerate(bands):
                gd.rectangle([lx0, ly0 + bi * band_h, lx1, ly0 + (bi + 1) * band_h], fill=bcol)
            gd.rectangle([lx0, ly0, lx1, ly1], outline=(255, 255, 255, 255), width=4)

        elif gtype == "measure_bar":
            frac = M.line_reveal(t, t0, duration=float(mot.get("duration", 0.45)))
            if frac > 0.01:
                mid_x = lcx
                half_w = (bw * 0.5) * frac
                gd.line([(mid_x - half_w, lcy), (mid_x + half_w, lcy)], fill=(0, 0, 0, 255), width=14)
                gd.line([(mid_x - half_w, lcy), (mid_x + half_w, lcy)], fill=(255, 215, 64, 255), width=8)
                for tx in (mid_x - half_w, mid_x + half_w):
                    gd.line([(tx, ly0), (tx, ly1)], fill=(255, 215, 64, 255), width=6)

        elif gtype == "ink_stamp":
            gd.rounded_rectangle([lx0, ly0, lx1, ly1], radius=14, outline=(215, 28, 28, 235), width=10)
            f = fit_text(text, int(bw * 0.88), int(bh * 0.72), 68)
            draw_outlined_text(gd, (lcx, lcy), text, f, (215, 28, 28, 235), stroke_fill=(255, 255, 255, 180), stroke_w=3, shadow=False)
            gim = gim.rotate(-6.0, resample=Image.BICUBIC, expand=False)

        elif gtype == "chalkboard":
            gd.rounded_rectangle([lx0 + 5, ly0 + 7, lx1 + 5, ly1 + 7], radius=16, fill=(0, 0, 0, 140))
            gd.rounded_rectangle([lx0, ly0, lx1, ly1], radius=16, fill=(32, 62, 46, 255), outline=(138, 86, 44, 255), width=14)
            f = fit_text(text, int(bw * 0.80), 46, 42)
            draw_outlined_text(gd, (lcx, ly0 + 48), text, f, (245, 245, 240, 255), stroke_w=0, shadow=False)
            tally_t0 = float(mot.get("tally_t0", t0))
            for k in range(3):
                frac = M.line_reveal(t, tally_t0 + k * 0.16, duration=0.18)
                if frac > 0.02:
                    tx = lx0 + 80 + k * 55
                    gd.line([(tx, ly0 + 100), (tx, ly0 + 100 + 110 * frac)], fill=(245, 245, 240, 240), width=10)
            gim = gim.rotate(-3.0, resample=Image.BICUBIC, expand=False)

        if not is_dynamic:
            _GRAPHIC_CACHE[cache_key] = gim

    if abs(sc - 1.0) > 0.01:
        nw, nh = max(1, int(round(gw * sc))), max(1, int(round(gh * sc)))
        gim_draw = gim.resize((nw, nh), Image.LANCZOS)
        composite_clipped(canvas, gim_draw, int(round(cx - nw * 0.5)), int(round(cy - nh * 0.5)))
    else:
        composite_clipped(canvas, gim, int(round(cx - gw * 0.5)), int(round(cy - gh * 0.5)))


def draw_caption(canvas: Image.Image, t: float):
    active = None
    for w in _WORDS:
        if w["start"] <= t < w["end"]:
            active = w
            break
    if active is None:
        return
    word_txt = active["w"].upper()
    sc = M.caption_pop(t, active["start"], duration=0.08, start_scale=1.14)
    if word_txt not in _CAPTION_CACHE:
        font = get_font(76)
        bb = font.getbbox(word_txt)
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
        pad = 28
        cw, ch = tw + pad * 2, th + pad * 2
        txt_mask = Image.new("L", (cw, ch), 0)
        md = ImageDraw.Draw(txt_mask)
        md.text((cw * 0.5, ch * 0.5), word_txt, font=font, fill=255, anchor="mm")

        arr = np.zeros((ch, cw, 4), dtype=np.uint8)
        ys = np.linspace(0.0, 1.0, ch)[:, None]
        arr[:, :, 0] = 255
        arr[:, :, 1] = np.clip(184 - 78 * ys, 106, 184).astype(np.uint8)
        arr[:, :, 2] = np.clip(48 - 48 * ys, 0, 48).astype(np.uint8)
        arr[:, :, 3] = np.array(txt_mask)
        grad = Image.fromarray(arr, "RGBA")

        out_im = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        od = ImageDraw.Draw(out_im)
        od.text((cw * 0.5 + 3, ch * 0.5 + 5), word_txt, font=font, fill=(0, 0, 0, 180),
                stroke_width=8, stroke_fill=(0, 0, 0, 180), anchor="mm")
        od.text((cw * 0.5, ch * 0.5), word_txt, font=font, fill=(0, 0, 0, 255),
                stroke_width=7, stroke_fill=(0, 0, 0, 255), anchor="mm")
        out_im.alpha_composite(grad)
        _CAPTION_CACHE[word_txt] = out_im

    out_im = _CAPTION_CACHE[word_txt]
    cw, ch = out_im.size
    if abs(sc - 1.0) > 0.01:
        nw, nh = max(1, int(round(cw * sc))), max(1, int(round(ch * sc)))
        scaled = out_im.resize((nw, nh), Image.LANCZOS)
        composite_clipped(canvas, scaled, int(round(540 - nw * 0.5)), int(round(1325 - nh * 0.5)))
    else:
        composite_clipped(canvas, out_im, int(round(540 - cw * 0.5)), int(round(1325 - ch * 0.5)))


# ---------------------------------------------------------------------------
# Main frame(t) function
# ---------------------------------------------------------------------------
def compute_element_motion(el: dict, t: float, shot_t0: float, id_map: dict) -> dict:
    """Return {dx, dy, scale_x, scale_y, angle_deg, visible, use_eyes}."""
    mot = el.get("motion", {})
    fn = mot.get("fn", "static")
    t0 = float(mot.get("t0", shot_t0))
    dx, dy, sx, sy, ang, vis = 0.0, 0.0, 1.0, 1.0, 0.0, True

    if el.get("held_by") and el["held_by"] in id_map:
        parent = compute_element_motion(id_map[el["held_by"]], t, shot_t0, id_map)
        return parent

    if mot.get("vanish_t0") and t >= float(mot["vanish_t0"]):
        vis = False
        return {"dx": dx, "dy": dy, "scale_x": sx, "scale_y": sy, "angle_deg": ang, "visible": vis, "use_eyes": False}

    if fn == "pop_scale":
        sc = M.pop_scale(t, t0, duration=float(mot.get("duration", 0.18)), overshoot=float(mot.get("overshoot", 1.2)))
        if sc <= 0.01:
            vis = False
        sx = sy = sc
    elif fn == "slide_in":
        p0 = mot.get("p0", [0, 0])
        p1 = mot.get("p1", [0, 0])
        dur = float(mot.get("duration", 0.4))
        cx, cy = M.slide_in(t, t0, dur, tuple(p0), tuple(p1))
        dx, dy = cx - p1[0], cy - p1[1]
        if mot.get("retract_t0") and t >= float(mot["retract_t0"]):
            rt0 = float(mot["retract_t0"])
            rdur = float(mot.get("retract_duration", 0.45))
            rx, ry = M.slide_in(t, rt0, rdur, tuple(p1), tuple(p0))
            dx, dy = rx - p1[0], ry - p1[1]
        if mot.get("with") == "hop_offset":
            hdx, hdy, hang = M.hop_offset(t, t0)
            dx += hdx
            dy += hdy
            ang += hang
        elif mot.get("then") == "idle_bob" and t >= t0 + dur:
            bdy, bsx, bsy = M.idle_bob(t, t0 + dur)
            dy += bdy
            sx *= bsx
            sy *= bsy
        elif mot.get("then") == "lunge_offset" and t >= t0 + dur:
            ldx, ldy, lang = M.lunge_offset(t, t0 + dur)
            dx += ldx
            dy += ldy
            ang += lang
    elif fn == "idle_bob":
        if mot.get("vanish_t0") and t >= float(mot["vanish_t0"]):
            vis = False
        else:
            bdy, bsx, bsy = M.idle_bob(t, t0)
            dy += bdy
            sx *= bsx
            sy *= bsy
    elif fn == "hop_offset":
        hdx, hdy, hang = M.hop_offset(t, t0)
        dx += hdx
        dy += hdy
        ang += hang
    elif fn == "stamp_slam":
        st = M.stamp_slam(t, t0)
        if not st["visible"]:
            vis = False
        dx, dy = st["x"], st["y"]
        sx, sy = st["scale_x"], st["scale_y"]
        ang = st["angle_deg"]
    elif fn == "eye_state":
        if mot.get("with") == "idle_bob":
            bdy, bsx, bsy = M.idle_bob(t, t0)
            dy += bdy
            sx *= bsx
            sy *= bsy

    use_eyes = bool(el.get("eyes", False))
    if use_eyes and "eyes_pop_t0" in mot and t < float(mot["eyes_pop_t0"]):
        use_eyes = False

    return {"dx": dx, "dy": dy, "scale_x": sx, "scale_y": sy, "angle_deg": ang, "visible": vis, "use_eyes": use_eyes}


def frame(t: float) -> Image.Image:
    s = shot_at(t)
    bg = get_shot_bg(s).copy()

    # Optional subtle 2D camera zoom on background
    cam = s["background"].get("camera", {})
    if cam.get("fn") == "camera_2d":
        z, px, py = M.camera_2d(t, s["start"], duration=max(0.4, s["end"] - s["start"]),
                                zoom0=1.0, zoom1=1.08, mode="ease_out")
        if z > 1.001:
            cw, ch = W / z, H / z
            cx, cy = W * 0.5 + px, H * 0.5 + py
            bg = bg.crop((cx - cw * 0.5, cy - ch * 0.5, cx + cw * 0.5, cy + ch * 0.5)).resize((W, H), Image.LANCZOS)

    canvas = bg
    id_map = {e["id"]: e for e in s.get("elements", []) if e.get("id")}

    # Combine elements + props and sort by (layer, feet_y)
    draw_items = []
    for e in s.get("elements", []):
        if e.get("bbox"):
            fy = e.get("feet_anchor", [0, e["bbox"][3]])[1]
            draw_items.append((int(e.get("layer", 1)), fy, "el", e))
    for p in s.get("props", []):
        if p.get("bbox"):
            draw_items.append((int(p.get("layer", 3)), p["bbox"][3], "prop", p))
    draw_items.sort(key=lambda item: (item[0], item[1]))

    for _, _, kind, item in draw_items:
        st = compute_element_motion(item, t, s["start"], id_map)
        if not st["visible"]:
            continue
        x0, y0, x1, y1 = item["bbox"]
        bw, bh = max(1, x1 - x0), max(1, y1 - y0)

        src = item.get("src")
        if not src and item.get("cast") in _CAST:
            src = _CAST[item["cast"]]["src"]
        if kind == "el" and st["use_eyes"] and item.get("cast") in _CAST and _CAST[item["cast"]].get("eyes_file"):
            src = _CAST[item["cast"]]["eyes_file"]
        if not src:
            continue

        im = load_rgba(src, (bw, bh))
        if item.get("silhouette"):
            im = make_silhouette(im, item["silhouette"], float(item.get("opacity", 1.0)))
        elif float(item.get("opacity", 1.0)) < 0.99:
            arr = np.array(im)
            arr[:, :, 3] = (arr[:, :, 3].astype(np.float32) * float(item["opacity"])).astype(np.uint8)
            im = Image.fromarray(arr, "RGBA")

        bfade = float(item.get("bottom_fade", 0.0))
        if bfade > 0.0:
            arr = np.array(im)
            fh = max(1, int(round(arr.shape[0] * min(1.0, bfade))))
            ramp = np.linspace(1.0, 0.0, fh, dtype=np.float32)[:, None]
            arr[-fh:, :, 3] = (arr[-fh:, :, 3].astype(np.float32) * ramp).astype(np.uint8)
            im = Image.fromarray(arr, "RGBA")

        # Contact shadow (G7) for grounded animals (and explicitly shadowed props like nest_box)
        if (kind == "el" and item.get("role") in ("hero", "crowd") and not item.get("airborne") and not item.get("held_by")) or item.get("shadow"):
            fa = item.get("feet_anchor", [(x0 + x1) * 0.5, y1])
            draw_contact_shadow(canvas, fa[0] + st["dx"], fa[1] + st["dy"], bw * st["scale_x"])

        # Transform (scale / rotate)
        if abs(st["scale_x"] - 1.0) > 0.01 or abs(st["scale_y"] - 1.0) > 0.01:
            nw = max(1, int(round(bw * st["scale_x"])))
            nh = max(1, int(round(bh * st["scale_y"])))
            im = im.resize((nw, nh), Image.LANCZOS)
        if abs(st["angle_deg"]) > 0.2:
            im = im.rotate(-st["angle_deg"], resample=Image.BICUBIC, expand=True)

        cx = (x0 + x1) * 0.5 + st["dx"]
        cy = (y0 + y1) * 0.5 + st["dy"]
        px = int(round(cx - im.width * 0.5))
        py = int(round(cy - im.height * 0.5))

        # Alpha composite safely (even if partially off-frame for edge_cut)
        composite_clipped(canvas, im, px, py)

        # Red highlight circle
        if item.get("red_circle"):
            d = ImageDraw.Draw(canvas)
            pad_c = 14
            d.ellipse([x0 - pad_c, y0 - pad_c, x1 + pad_c, y1 + pad_c], outline=(235, 36, 36, 255), width=8)

    # Graphics layer
    for g in s.get("graphics", []):
        render_graphic(canvas, g, t)

    # Caption layer (on top)
    draw_caption(canvas, t)
    return canvas.convert("RGB")


# ---------------------------------------------------------------------------
# Phase A: render 30 stills + side-by-side ref comparisons + 6x5 sheet
# ---------------------------------------------------------------------------
def render_stills():
    os.makedirs(os.path.join(HERE, "build", "stills"), exist_ok=True)
    os.makedirs(os.path.join(HERE, "build", "stills_vs_ref"), exist_ok=True)
    os.makedirs(os.path.join(HERE, "build", "_ref"), exist_ok=True)

    with open(GPU_LOCK, "w") as lf:
        lf.write("compositor\n")

    therm = Thermal()
    stills_imgs = []
    lbl_font = get_font(42)

    try:
        for s in _SHOTS:
            snum = s["shot"]
            t_still = s.get("still_t", max(s["start"] + 0.05, s["end"] - 0.15))

            im = frame(t_still)
            therm.tick()

            out_still = os.path.join(HERE, "build", "stills", f"S{snum:02d}.png")
            im.save(out_still)
            stills_imgs.append((snum, t_still, im))

            # Side-by-side with the reference (only if ref/reference.mp4 and the shot's "ref_t" exist)
            print(f"Rendered S{snum:02d} @ t={t_still:.2f}s")
            ref_t = s.get("ref_t")
            if ref_t is None or not os.path.exists(os.path.join(HERE, "ref", "reference.mp4")):
                continue
            ref_path = os.path.join(HERE, "build", "_ref", f"ref_{ref_t:05.2f}".replace(".", "_", 1) + ".png")
            if not os.path.exists(ref_path):
                subprocess.run([FFMPEG, "-y", "-ss", str(ref_t), "-i", os.path.join(HERE, "ref", "reference.mp4"),
                                "-frames:v", "1", "-vf", "scale=1080:1920:flags=lanczos", ref_path],
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            ref_im = Image.open(ref_path).convert("RGB")
            comp = Image.new("RGB", (W * 2 + 20, H + 70), (20, 20, 20))
            comp.paste(im, (0, 70))
            comp.paste(ref_im, (W + 20, 70))
            cd = ImageDraw.Draw(comp)
            cd.text((20, 14), f"OURS S{snum:02d} (t={t_still:.2f}s)", font=lbl_font, fill=(255, 220, 80))
            cd.text((W + 40, 14), f"REFERENCE (t={ref_t:.2f}s)", font=lbl_font, fill=(140, 220, 255))
            comp.save(os.path.join(HERE, "build", "stills_vs_ref", f"S{snum:02d}.png"))

        # Overview sheet, 6 per row
        cw, ch = 360, 640
        sheet = Image.new("RGB", (6 * cw, math.ceil(len(stills_imgs) / 6) * ch), (18, 18, 18))
        sd = ImageDraw.Draw(sheet)
        sf = get_font(28)
        for idx, (snum, t_still, im) in enumerate(stills_imgs):
            r, c = divmod(idx, 6)
            thumb = im.resize((cw, ch), Image.LANCZOS)
            sheet.paste(thumb, (c * cw, r * ch))
            sd.rectangle([c * cw + 6, r * ch + 6, c * cw + 150, r * ch + 42], fill=(0, 0, 0))
            sd.text((c * cw + 12, r * ch + 9), f"S{snum:02d} {t_still:.2f}s", font=sf, fill=(255, 220, 80))
        sheet.save(os.path.join(HERE, "build", "stills_sheet.png"))
        print("Saved build/stills_sheet.png")
    finally:
        if os.path.exists(GPU_LOCK):
            os.remove(GPU_LOCK)


def write_sfx_cues() -> str:
    """Write build/sfx_cues.json from the exact times the renderer uses."""
    cues = []
    for s in _SHOTS:
        snum = s["shot"]
        sil_idx = 0
        for el in s.get("elements", []):
            if el.get("held_by"):
                continue
            mot = el.get("motion", {})
            fn = mot.get("fn", "static")
            t0 = float(mot.get("t0", s["start"]))
            role = el.get("role", "element")
            cast = el.get("cast", el.get("id", "element"))

            if fn == "pop_scale":
                if role == "crowd":
                    sil_idx += 1
                    cues.append({
                        "t": round(t0, 3),
                        "type": "crowd_pop",
                        "what": f"S{snum:02d} silhouette {sil_idx}",
                    })
                else:
                    cues.append({
                        "t": round(t0, 3),
                        "type": "pop",
                        "what": f"S{snum:02d} {role} {cast}".strip(),
                    })
            elif fn == "slide_in":
                cues.append({
                    "t": round(t0, 3),
                    "type": "whoosh",
                    "what": f"S{snum:02d} {cast} slide-in",
                })
                if mot.get("retract_t0"):
                    cues.append({
                        "t": round(float(mot["retract_t0"]), 3),
                        "type": "whoosh",
                        "what": f"S{snum:02d} {cast} retract",
                    })

            if mot.get("eyes_pop_t0") is not None:
                cues.append({
                    "t": round(float(mot["eyes_pop_t0"]), 3),
                    "type": "chime",
                    "what": f"S{snum:02d} {cast} eyes pop",
                })

        for g in s.get("graphics", []):
            gtype = g["type"]
            t0 = float(g.get("t0", s["start"]))
            text = str(g.get("text", ""))
            mot = g.get("motion", {})
            mfn = mot.get("fn", "pop_scale")
            if gtype == "ink_stamp":
                ctype = "stamp"
            elif gtype == "question_mark":
                ctype = "question"
            elif gtype in ("red_x", "warning_badge"):
                ctype = "alert"
            elif gtype == "chalkboard":
                ctype = "chalk"
            elif gtype == "floating_hearts":
                ctype = "heart"
            elif gtype == "counter_badge" and mfn == "counter_value":
                ctype = "tick"
            elif gtype == "measure_bar":
                ctype = "whoosh"
            elif gtype in ("story_badge", "name_tag", "callout_badge", "year_label", "flag_pin"):
                ctype = "bloop"
            else:
                ctype = "pop"
            cues.append({
                "t": round(t0, 3),
                "type": ctype,
                "what": f"S{snum:02d} {gtype} {text}".strip(),
            })
            if gtype == "chalkboard" and mot.get("tally_t0") is not None:
                cues.append({
                    "t": round(float(mot["tally_t0"]), 3),
                    "type": "chalk",
                    "what": f"S{snum:02d} chalkboard tally",
                })

    cues.sort(key=lambda c: c["t"])
    out_path = os.path.join(HERE, "build", "sfx_cues.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(cues, f, indent=2)
    print(f"Wrote {len(cues)} cues to {out_path}")
    return out_path


def _probe_nvenc() -> bool:
    try:
        r = subprocess.run(
            [FFMPEG, "-y", "-f", "lavfi", "-i", "color=c=black:s=64x64:d=0.05",
             "-c:v", "h264_nvenc", "-f", "null", "-"],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=3,
        )
        return r.returncode == 0
    except Exception:
        return False


def _wait_gpu_lock():
    while os.path.exists(GPU_LOCK):
        time.sleep(2.0)
    with open(GPU_LOCK, "w") as lf:
        lf.write("compositor\n")


def render_video():
    write_sfx_cues()
    out_mp4 = os.path.join(HERE, "build", "silent.mp4")
    total_frames = int(DURATION * FPS)

    use_nvenc = _probe_nvenc()
    encoder = "h264_nvenc" if use_nvenc else "libx264"
    print(f"Using encoder: {encoder}")

    _wait_gpu_lock()
    therm = Thermal()
    t_start = time.time()

    cmd = [
        FFMPEG, "-y",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "30", "-i", "pipe:0",
        "-t", str(DURATION),
        "-c:v", encoder,
    ]
    if use_nvenc:
        cmd += ["-preset", "p4", "-cq", "19", "-pix_fmt", "yuv420p"]
    else:
        cmd += ["-threads", "2", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p"]
    cmd += [out_mp4]

    ffmpeg_log = os.path.join(HERE, "build", "ffmpeg_video.log")
    with open(ffmpeg_log, "w", encoding="utf-8") as logf:
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=logf)
        try:
            for idx in range(total_frames):
                t = idx / FPS
                im = frame(t)
                proc.stdin.write(im.tobytes())
                therm.tick()
                if (idx + 1) % 300 == 0:
                    el = time.time() - t_start
                    print(f"  frame {idx + 1}/{total_frames} ({(idx + 1) / el:.2f} fps)", flush=True)
            proc.stdin.close()
            ret = proc.wait()
            if ret != 0:
                err = open(ffmpeg_log, encoding="utf-8", errors="replace").read()
                raise RuntimeError(f"ffmpeg failed ({ret}): {err[-500:]}")
        finally:
            if os.path.exists(GPU_LOCK):
                os.remove(GPU_LOCK)

    elapsed = time.time() - t_start
    fps_actual = total_frames / max(elapsed, 1e-6)
    print(f"[done] {total_frames} frames, {elapsed:.2f} s, {fps_actual:.2f} fps", flush=True)
    print(f"[thermal] {therm.summary()}", flush=True)


def render_motion_strips():
    count = lambda s: len(s.get("elements", [])) + len(s.get("props", [])) + len(s.get("graphics", []))
    busy_shots = sorted(s["shot"] for s in sorted(_SHOTS, key=count, reverse=True)[:8])
    shot_map = {s["shot"]: s for s in _SHOTS}
    cw, ch = 270, 480
    pad_top = 48
    strip = Image.new("RGB", (6 * cw, len(busy_shots) * (ch + pad_top)), (18, 18, 18))
    sd = ImageDraw.Draw(strip)
    sf = get_font(26)
    therm = Thermal()

    for r_idx, snum in enumerate(busy_shots):
        s = shot_map[snum]
        t0, t1 = s["start"], s["end"]
        dur = max(0.1, t1 - t0)
        y_off = r_idx * (ch + pad_top)
        sd.text((10, y_off + 8), f"S{snum:02d} ({t0:.2f}s -> {t1:.2f}s)", font=sf, fill=(255, 220, 80))
        for c_idx in range(6):
            frac = 0.05 + 0.90 * (c_idx / 5.0)
            t = t0 + dur * frac
            im = frame(t).resize((cw, ch), Image.LANCZOS)
            therm.tick()
            x_off = c_idx * cw
            strip.paste(im, (x_off, y_off + pad_top))
            sd.rectangle([x_off + 4, y_off + pad_top + 4, x_off + 96, y_off + pad_top + 32], fill=(0, 0, 0))
            sd.text((x_off + 8, y_off + pad_top + 6), f"{t:.2f}s", font=get_font(20), fill=(255, 255, 255))

    out_path = os.path.join(HERE, "build", "motion_strips.png")
    strip.save(out_path)
    print(f"Saved {out_path}")


def render_final():
    render_video()
    subprocess.run([sys.executable, os.path.join(TOOLS, "mix.py"), HERE], check=True)
    out = os.path.join(HERE, "build", "FINAL.mp4")
    subprocess.run([FFMPEG, "-y", "-v", "error", "-i", os.path.join(HERE, "build", "silent.mp4"),
                    "-i", os.path.join(HERE, "build", "audio", "mix.wav"), "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                    "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-c:a", "aac", "-b:a", "192k",
                    "-t", str(DURATION), out], check=True)
    print("Saved", out)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("episode")
    parser.add_argument("--final", action="store_true")
    parser.add_argument("--stills", action="store_true", help="One still per shot + sheet")
    parser.add_argument("--video", action="store_true", help="Render the silent video + sfx_cues.json")
    parser.add_argument("--motion-strips", action="store_true", help="6 frames each of the 8 busiest shots")
    args = parser.parse_args()
    if args.stills:
        render_stills()
    if args.video:
        render_video()
    if args.final:
        render_final()
    if args.motion_strips:
        render_motion_strips()
