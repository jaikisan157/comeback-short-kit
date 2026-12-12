"""Finds ffmpeg and the caption font. Override with the env variables FFMPEG and CAPTION_FONT."""
import os
import shutil

FFMPEG = os.environ.get("FFMPEG") or shutil.which("ffmpeg")
if not FFMPEG:
    raise SystemExit("ffmpeg not found. Install it (Windows: winget install Gyan.FFmpeg), then open a new terminal.")
FONT_PATH = os.environ.get("CAPTION_FONT") or r"C:\Windows\Fonts\impact.ttf"
if not os.path.exists(FONT_PATH):
    raise SystemExit("Caption font not found. Set CAPTION_FONT to a bold condensed .ttf file (Impact, Anton...).")
