"""Downloads the music and sound effects from Mixkit (free licence: https://mixkit.co/license/).

They are not in the repo because the files themselves may not be re-shared. Run once: python tools/get_audio.py
"""
import urllib.request
from pathlib import Path

KIT = Path(__file__).resolve().parents[1]
FILES = {
    "assets/audio/music/01_opalescent.mp3": "https://assets.mixkit.co/music/593/593.mp3",
    "assets/audio/sfx/pop_soft.mp3": "https://assets.mixkit.co/active_storage/sfx/2356/2356-preview.mp3",
    "assets/audio/sfx/pop_bubble.mp3": "https://assets.mixkit.co/active_storage/sfx/2357/2357-preview.mp3",
    "assets/audio/sfx/pop_question.mp3": "https://assets.mixkit.co/active_storage/sfx/2354/2354-preview.mp3",
    "assets/audio/sfx/alert_bloop.mp3": "https://assets.mixkit.co/active_storage/sfx/2358/2358-preview.mp3",
    "assets/audio/sfx/stamp_thud.mp3": "https://assets.mixkit.co/active_storage/sfx/2182/2182-preview.mp3",
    "assets/audio/sfx/whoosh_soft.mp3": "https://assets.mixkit.co/active_storage/sfx/1489/1489-preview.mp3",
    "assets/audio/sfx/chime_sparkle.mp3": "https://assets.mixkit.co/active_storage/sfx/3108/3108-preview.mp3",
    "assets/audio/sfx/ticker_click.mp3": "https://assets.mixkit.co/active_storage/sfx/1109/1109-preview.mp3",
    "assets/audio/sfx/chalk_scratch.mp3": "https://assets.mixkit.co/active_storage/sfx/2372/2372-preview.mp3",
}

for rel, url in FILES.items():
    out = KIT / rel
    if out.exists():
        print("have", rel)
        continue
    out.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    out.write_bytes(urllib.request.urlopen(req, timeout=60).read())
    print("got", rel)
