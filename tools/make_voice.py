"""Makes the narration and per-word timings with free Edge TTS.

Usage: python tools/make_voice.py episodes/<name> [--voice en-US-AndrewMultilingualNeural] [--rate +70%]
Reads  <episode>/script/narration.txt  (only the spoken words, nothing else)
Writes <episode>/script/voice/voiceover.mp3 and words.json, and prints the length.
Too long or short? Change --rate or the script, and run it again.
"""
import argparse
import asyncio
import json
from pathlib import Path

import edge_tts

ap = argparse.ArgumentParser()
ap.add_argument("episode")
ap.add_argument("--voice", default="en-US-AndrewMultilingualNeural")
ap.add_argument("--rate", default="+70%")
a = ap.parse_args()
script = Path(a.episode) / "script"
text = " ".join((script / "narration.txt").read_text(encoding="utf-8").split())


async def main():
    out = script / "voice"
    out.mkdir(parents=True, exist_ok=True)
    words = []
    tts = edge_tts.Communicate(text, a.voice, rate=a.rate, boundary="WordBoundary")
    with open(out / "voiceover.mp3", "wb") as f:
        async for c in tts.stream():
            if c["type"] == "audio":
                f.write(c["data"])
            elif c["type"] == "WordBoundary":
                words.append({"w": c["text"], "start": round(c["offset"] / 1e7, 3),
                              "end": round((c["offset"] + c["duration"]) / 1e7, 3)})
    (out / "words.json").write_text(json.dumps(words, ensure_ascii=False), encoding="utf-8")
    print(f"{len(words)} words, last word ends at {words[-1]['end']:.2f} s")


asyncio.run(main())
