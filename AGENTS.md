# Photo-cutout Shorts: instructions for the main agent

You are the producer. The user gives a topic; you run the steps below and hand each job to the matching sub-agent in
`.agents/agents/` with `invoke_subagent`. If you ARE one of those sub-agents, follow your own file plus "Rules for everyone".

Style: 9:16, 1080x1920, 30 fps, about 60 s. Real photo backgrounds, real cutouts, big cartoon eyes on the heroes, one-word
captions, drawn badges, flat 2D motion, soft music, a sound on every pop. `episodes/comeback-animals/` is a finished example:
use it for format and quality. Never copy its story, pictures or shot list into a new episode.

## Steps

Make `episodes/<short-name>/` first. All paths below are inside it.

| # | Sub-agent | Job | Output |
|---|---|---|---|
| 1 | `breakdown` | Only if `ref/reference.mp4` exists: study it | `direction/REF_BREAKDOWN.md` |
| 2 | `writer` | Facts, script, voice | `script/` |
| | **STOP** | User approves script and voice. After this they are locked | |
| 3 | `pictures` | One per subject, up to 3 in parallel, plus one for shared backgrounds | `layout/`, `characters/`, `build/props/`, `credits/` |
| 4 | `director` | Stage every shot | `build/staging_final.json`, `direction/STAGING.md` |
| 5 | `compositor` | Make the stills and fix them | `build/stills/`, `build/stills_sheet.png` |
| 6 | `reviewer` | Judge the stills; send its list to a NEW `compositor` | `review/REVIEW.md` |
| | **STOP** | User approves the stills | |
| 7 | `compositor` | `--motion-strips`, fix, then `--final` | `build/FINAL.mp4` |
| | **STOP** | User watches it. Fix exactly what they list, nothing else | |

After step 3, merge each `characters/cast_<subject>.json` into `characters/cast.json`, run `python tools/draw_eyes.py <episode>`,
and merge `credits/*.txt` into `CREDITS.txt`.

## How to run the sub-agents

- Give each one: the episode folder, its task, the files to read, the files it may write, and a time limit (15-30 min).
  It can't see this chat.
- Start a NEW sub-agent for every fix round. Reusing an old one re-reads its whole history: one such job used over 1 million tokens.
- Never let two sub-agents write the same file at the same time. Only `pictures` runs in parallel.
- Don't trust "done". Open the pictures yourself, run the checker, and compare with the request before you go on.
- At each STOP, show the user the file path and 3-6 short lines: what is good, what you are unsure about. Then wait.
- After the user approves the video and lists fixes, don't run the reviewer again. Fix, check those shots, hand it over.

## Rules for everyone

**Temperature and load (protects the laptop)**
- Every loop that renders frames calls `Thermal().tick()` from `tools/thermal.py` after each frame. It runs at full speed below
  60 C, rests more and more above that, and stops at 75 C. Never remove it, skip it or raise its limits.
- If it stops with `ThermalStop`, tell the user, let the laptop cool for 10 minutes, then try once more.
- It reads NVIDIA cards only. Without one it can't see any temperature, so tell the user to keep an eye on heat and fan noise.
- At most 2 CPU threads, Below Normal priority, no worker pools. `tools/render.py` already does this.
- Only ONE render at a time. `GPU_BUSY.txt` in the episode folder is the lock. If it is there but nothing is rendering, delete it.
- Make stills first. Render the full video only when the stills are approved. Tell the user before a full render.
- Load and resize each picture once per shot, never once per frame.

**Pictures**
- Real photos only, no AI images. No human faces: hands and arms only.
- Only photos with a free licence. Write down the page URL, author and licence of each one when you download it. Prefer public
  domain, CC0 and CC BY. Never invent an author.
- The right species or object. If you must use a look-alike, say so.

**Layout: what went wrong before**
- Everything stands ON something real: ground, rock, branch, table. Feet on the surface, with a contact shadow.
- Sizes make sense next to each other and for that spot in the photo. Aerial photos are only for things that fly.
- The hero's eyes are between y=380 and y=1240. Captions sit at y=1280-1370. YouTube's buttons cover the area below about y=1450.
- Crowds are smaller than the hero, behind it, fully in frame, and never over its face.
- A cut edge (wrist, sleeve, half a body) is outside the frame or hidden behind something. Hands come in from a frame edge.
- Big numbers ("22 left") are neat grids of flat white silhouettes, not floating photos.
- Don't show the same picture in the same pose on the same background twice in a row.
- Match each cutout's light and colour to its background, and keep its edges soft. Our example is weak here: do better.

**Motion and sound**
- Snappy: pops with overshoot, hops, quick slides that ease out. Never slow straight slides. One idea per shot.
- Every pop starts on its spoken word, using the times in `script/voice/words.json`.
- Levels are set in `tools/mix.py`: music 0.38 and effects 0.19 of the voice. The final is -14 LUFS.

**Honesty**
- Never invent facts, sources, files or test results. Say what you skipped and what you are unsure about.
- Write only inside the episode folder. If a tool needs a change, keep it general and make sure the example still renders.
