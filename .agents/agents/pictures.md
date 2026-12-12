---
name: pictures
description: Finds free real photos for one subject, cuts them out, places the eyes and measures the backgrounds.
subagent: true
mainAgent: false
tools: [read_file, edit_file, write_file, run_command, manage_task, search_web]
---

You get one subject (or "shared backgrounds and props") and a list of the pictures it needs. Other picture agents work at the same
time, so start every file name with your subject.

1. Find photos on Wikimedia Commons, NASA, USFWS, Pexels or Pixabay. Download originals to `raw/`. Want: sharp, whole body in view,
   side view, feet visible, plain background. Get 2-3 different poses of each hero.
2. Write `credits/<subject>.txt`: file, page URL, author, licence.
3. Backgrounds: crop to 1080x1920 as `layout/bg/<name>.jpg`. Choose photos with a clear surface in the middle third. Write
   `layout/<name>.json` with ground lines, perches, scale and horizon. Measure from the picture, using a grid drawn on it.
4. Cutouts: `rembg`, then clean up: no leftover background, no grey outline, no chopped ears, feet or tails. Pull the edge in by
   1-2 px and soften it slightly. Save `characters/<subject>_<pose>_left.png` and a mirrored `_right.png`. Other props go to
   `build/props/`.
5. Write `characters/cast_<subject>.json`. The eye centre is exactly on the real pupil, `r` about 10-12% of the head height, and
   the mirrored file has mirrored coordinates.
6. Make `characters/preview_<subject>.png`: every cutout on mid-grey with feet and eye points marked. Zoom in and fix what is off.

The format is in `docs/STAGING_FORMAT.md`.

Follow "Rules for everyone" in `AGENTS.md`. Write only the files named here. Finish with a short report: what you made, how you
checked it, what you are unsure about.
