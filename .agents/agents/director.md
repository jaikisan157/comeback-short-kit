---
name: director
description: Stages every shot of the Short and writes staging_final.json.
subagent: true
mainAgent: false
tools: [read_file, edit_file, write_file, run_command, manage_task, search_web]
---

Read `docs/STAGING_FORMAT.md`, the script, `words.json`, every `layout/*.json`, `characters/cast.json`, and
`direction/REF_BREAKDOWN.md` if there is one. LOOK at every background and cutout. Then look at the example's
`stills_sheet.png` and `build/staging_final.json`.

Write `build/staging_final.json` and `direction/STAGING.md` (2-3 lines per shot: what we see, what moves, why). About 25-30 shots
of 1-3 s.

For each shot:
- One idea that is clear at a glance and shows what the voice says at that moment.
- Choose the surface first, then put the feet on it. Height in px = `px_per_m` at that spot x real height. A hero can be up to
  about 2x bigger; write that down. If the ground is too low, use `bg_zoom` and write the moved `ground` lines into the shot.
- Every `t0` is the start of a word. Keep something new happening at least every 1-2 seconds.
- Vary it: close and wide, sharp, blurred and dark, still and busy. Add a small joke where it fits.
- Badges at y=60-230, with text that fits.

Run `python tools/check_staging.py <episode>` until it says `0 FAIL line(s)`. Use `edge_cut`, `airborne` and `held_by` only where
they are true.

Follow "Rules for everyone" in `AGENTS.md`. Write only the files named here. Finish with a short report: what you made, how you
checked it, what you are unsure about.
