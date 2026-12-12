# Photo-cutout Shorts with agy

Make ~60-second vertical Shorts in this style, on any topic: real photo backgrounds, real animals (or objects) cut out
with big cartoon eyes, one-word orange captions, pop-up badges, and a sound on every pop.

**See the style:** [episodes/comeback-animals/FINAL.mp4](episodes/comeback-animals/FINAL.mp4)

You talk to one agy agent. It runs the project and hands each job to a sub-agent. You only give the idea and say yes or no.

## Set up (once)

1. Install [Python 3.11+](https://www.python.org/downloads/), and ffmpeg (Windows: `winget install Gyan.FFmpeg`).
2. Open a new terminal in this folder and run:
   ```
   pip install -r requirements.txt
   python tools/get_audio.py
   ```
3. Check that it works. This makes 30 pictures of the example in `episodes/comeback-animals/build/`:
   ```
   python tools/render.py episodes/comeback-animals --stills
   ```

The tools were made and tested on Windows. On Mac or Linux, set `CAPTION_FONT` to a bold condensed font file first.

## Make a video

1. Start `agy` in this folder.
2. Paste this, with your own topic:
   > Read AGENTS.md. Make a new Short about: **3 foods that were invented by accident**.

   Want to copy the pacing of a Short you like? Save it as `episodes/<name>/ref/reference.mp4` and tell agy.
3. agy stops and asks you three times:

| It shows you | Check |
|---|---|
| The script and the voice | Is the story good? Does the voice sound right? |
| `stills_sheet.png`, one picture per shot | Is anything floating, cut off, too small or on top of something else? |
| `FINAL.mp4` | Watch it with sound |

   Say what's wrong by shot: "S07: the bird floats above the rock". Fix the pictures **before** the video; it's much faster.

Our first video took about a day, with a lot of trial and error. Those lessons are now in the instructions.

## Before you post

- Paste the episode's `CREDITS.txt` into the description. Many free photos require credit.
- Some photos are "share-alike" (CC BY-SA). That can mean your edited video must be shared under the same licence, so
  avoid them if you want to earn money from it.
- Check the facts in `script/FACTS.md` yourself.

## What's in here

| | |
|---|---|
| `AGENTS.md` | Instructions and rules for the main agent |
| `.agents/agents/` | The sub-agents: breakdown, writer, pictures, director, compositor, reviewer |
| `docs/STAGING_FORMAT.md` | The file that describes every shot |
| `tools/` | Voice, eyes, renderer, sound mix, layout checker, temperature guard |
| `episodes/comeback-animals/` | A finished example to copy from |
