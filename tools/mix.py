"""Audio mixer: voice + music + one sound per visible event -> <episode>/build/audio/mix.wav

Usage: python tools/mix.py episodes/<name>     (run tools/get_audio.py once first)
Event times come from build/sfx_cues.json, which render.py writes.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import time
import wave
from pathlib import Path
import numpy as np

from common import FFMPEG

KIT = Path(__file__).resolve().parents[1]     # shared music + sounds live here
ROOT = Path(sys.argv[1]).resolve()             # the episode folder

SR = 48000
CHANNELS = 2
DURATION_S = float(json.loads((ROOT / "build" / "staging_final.json").read_text(encoding="utf-8"))["format"]["duration"])
TOTAL_SAMPLES = int(round(DURATION_S * SR))

MUSIC_RATIO = 0.38
SFX_RATIO = 0.19
PEAK_CEIL_DB = -1.0
PEAK_CEIL_LIN = 10.0 ** (PEAK_CEIL_DB / 20.0)

LICENCES = {
    "assets/audio/music/01_opalescent.mp3": "Mixkit Stock Music Free License (https://mixkit.co/license/)",
    "assets/audio/sfx/pop_soft.mp3": "Mixkit Sound Effects Free License (https://mixkit.co/license/)",
    "assets/audio/sfx/pop_bubble.mp3": "Mixkit Sound Effects Free License (https://mixkit.co/license/)",
    "assets/audio/sfx/pop_question.mp3": "Mixkit Sound Effects Free License (https://mixkit.co/license/)",
    "assets/audio/sfx/alert_bloop.mp3": "Mixkit Sound Effects Free License (https://mixkit.co/license/)",
    "assets/audio/sfx/stamp_thud.mp3": "Mixkit Sound Effects Free License (https://mixkit.co/license/)",
    "assets/audio/sfx/whoosh_soft.mp3": "Mixkit Sound Effects Free License (https://mixkit.co/license/)",
    "assets/audio/sfx/chime_sparkle.mp3": "Mixkit Sound Effects Free License (https://mixkit.co/license/)",
    "assets/audio/sfx/ticker_click.mp3": "Mixkit Sound Effects Free License (https://mixkit.co/license/)",
    "assets/audio/sfx/chalk_scratch.mp3": "Mixkit Sound Effects Free License (https://mixkit.co/license/)",
}


def decode_audio(path: Path) -> np.ndarray:
    """Decode an audio file to 48 kHz stereo float32 using ffmpeg (2 threads)."""
    cmd = [
        FFMPEG,
        "-threads", "2",
        "-v", "error",
        "-i", str(path),
        "-f", "f32le",
        "-acodec", "pcm_f32le",
        "-ac", str(CHANNELS),
        "-ar", str(SR),
        "pipe:1",
    ]
    raw = subprocess.check_output(cmd)
    return np.frombuffer(raw, dtype=np.float32).reshape(-1, CHANNELS).copy()


def db(x: float) -> float:
    return float(20.0 * np.log10(max(x, 1e-12)))


def active_rms(arr: np.ndarray, threshold_ratio: float = 0.05) -> float:
    """Compute RMS over the active (non-silent) portion of a signal."""
    env = np.mean(np.abs(arr), axis=1)
    pk = float(np.max(env))
    if pk <= 1e-9:
        return 1e-9
    mask = env > (threshold_ratio * pk)
    if not np.any(mask):
        return float(np.sqrt(np.mean(arr ** 2)))
    return float(np.sqrt(np.mean(arr[mask] ** 2)))


def trim_sfx(arr: np.ndarray) -> np.ndarray:
    """Trim leading/trailing silence so the transient lands on sample 0."""
    env = np.mean(np.abs(arr), axis=1)
    pk = float(np.max(env))
    if pk <= 1e-9:
        return arr
    thresh = 0.05 * pk
    pre_pad = int(0.002 * SR)  # 2 ms micro-lead
    post_pad = int(0.020 * SR)
    onset = max(0, int(np.argmax(env > thresh)) - pre_pad)
    last = len(env) - 1 - int(np.argmax(env[::-1] > thresh))
    end = min(len(arr), last + post_pad)
    trimmed = arr[onset:end].copy()
    # Apply 2 ms fade-in and 10 ms fade-out to prevent clicks
    fi = min(len(trimmed), int(0.002 * SR))
    fo = min(len(trimmed), int(0.010 * SR))
    if fi > 1:
        trimmed[:fi] *= np.linspace(0.0, 1.0, fi, dtype=np.float32)[:, None]
    if fo > 1:
        trimmed[-fo:] *= np.linspace(1.0, 0.0, fo, dtype=np.float32)[:, None]
    return trimmed


def pitch_shift_resample(arr: np.ndarray, ratio: float) -> np.ndarray:
    """Simple linear-interpolated speed/pitch shift for short percussive SFX."""
    if abs(ratio - 1.0) < 1e-4 or len(arr) < 4:
        return arr
    new_len = max(2, int(round(len(arr) / ratio)))
    x_old = np.arange(len(arr), dtype=np.float64)
    x_new = np.linspace(0.0, len(arr) - 1.0, new_len, dtype=np.float64)
    out = np.empty((new_len, arr.shape[1]), dtype=np.float32)
    for ch in range(arr.shape[1]):
        out[:, ch] = np.interp(x_new, x_old, arr[:, ch]).astype(np.float32)
    return out


def compute_ducking_envelope(voice: np.ndarray) -> np.ndarray:
    """Smooth sidechain ducking gain (~2.8 dB under active speech)."""
    # Block-wise RMS at 10 ms resolution for fast, smooth envelope
    hop = SR // 100  # 10 ms = 480 samples
    n_blocks = len(voice) // hop
    v_blk = voice[: n_blocks * hop].reshape(n_blocks, hop, CHANNELS)
    blk_rms = np.sqrt(np.mean(v_blk ** 2, axis=(1, 2)))

    # Speech active threshold (~ -38 dBFS)
    speech_lvl = np.clip((blk_rms - 0.008) / 0.030, 0.0, 1.0)
    target_gain = 1.0 - 0.28 * speech_lvl  # 0.72 (~ -2.85 dB) under speech

    # Asymmetric attack/release smoothing (attack ~50 ms, release ~300 ms)
    att = np.exp(-0.010 / 0.050)
    rel = np.exp(-0.010 / 0.300)
    env_blk = np.empty_like(target_gain)
    cur = 1.0
    for i, tg in enumerate(target_gain):
        if tg < cur:
            cur = att * cur + (1.0 - att) * tg
        else:
            cur = rel * cur + (1.0 - rel) * tg
        env_blk[i] = cur

    x_blk = np.arange(n_blocks, dtype=np.float64) * hop + hop * 0.5
    x_full = np.arange(len(voice), dtype=np.float64)
    return np.interp(x_full, x_blk, env_blk).astype(np.float32)[:, None]


def map_cue_from_sfx_cues(cue: dict) -> list[dict]:
    """Map a cue from build/sfx_cues.json to one or more concrete SFX placements."""
    t = float(cue["t"])
    ctype = str(cue.get("type", "pop")).lower()
    what = str(cue.get("what", "")).lower()
    out: list[dict] = []

    has_crowd = any(k in what for k in ("crowd", "cascade", "kits"))
    has_counter = ("counter" in what or "roll" in what or ctype == "tick")

    if ctype == "stamp" or "stamp" in what:
        out.append({"t": t, "file": "assets/audio/sfx/stamp_thud.mp3", "rel_gain": 1.15, "pitch": 1.0})
    elif "?" in what or ctype == "question":
        out.append({"t": t, "file": "assets/audio/sfx/pop_question.mp3", "rel_gain": 1.05, "pitch": 1.0})
    elif "chalk" in what or "tally" in what or ctype == "chalk":
        out.append({"t": t, "file": "assets/audio/sfx/chalk_scratch.mp3", "rel_gain": 1.0, "pitch": 1.0})
    elif "eyes" in what or "heart" in what or ctype in ("heart", "chime", "eyes"):
        out.append({"t": t, "file": "assets/audio/sfx/chime_sparkle.mp3", "rel_gain": 1.0, "pitch": 1.0})
    elif "red x" in what or "alert" in what or ctype == "alert":
        out.append({"t": t, "file": "assets/audio/sfx/alert_bloop.mp3", "rel_gain": 1.0, "pitch": 1.0})
    elif ctype == "whoosh" or any(k in what for k in ("slide", "glide", "zoom", "reach", "cut")):
        out.append({"t": t, "file": "assets/audio/sfx/whoosh_soft.mp3", "rel_gain": 0.95, "pitch": 1.0})
        if has_crowd:
            for i in range(6):
                out.append({
                    "t": t + 0.06 + i * 0.065,
                    "file": "assets/audio/sfx/pop_soft.mp3",
                    "rel_gain": 0.50,
                    "pitch": 0.94 + (i % 5) * 0.03,
                })
    elif has_counter:
        for i in range(6):
            out.append({
                "t": t + i * 0.075,
                "file": "assets/audio/sfx/ticker_click.mp3",
                "rel_gain": 0.65,
                "pitch": 0.98 + (i % 3) * 0.02,
            })
        if has_crowd:
            for i in range(6):
                out.append({
                    "t": t + 0.04 + i * 0.070,
                    "file": "assets/audio/sfx/pop_soft.mp3",
                    "rel_gain": 0.48,
                    "pitch": 0.94 + (i % 5) * 0.03,
                })
    elif has_crowd:
        for i in range(7):
            out.append({
                "t": t + i * 0.065,
                "file": "assets/audio/sfx/pop_soft.mp3",
                "rel_gain": 0.55,
                "pitch": 0.93 + (i % 5) * 0.035,
            })
    elif any(k in what for k in ("badge", "tag", "label", "pin", "nest box")) or ctype == "bloop":
        out.append({"t": t, "file": "assets/audio/sfx/pop_bubble.mp3", "rel_gain": 0.95, "pitch": 1.0})
    else:
        out.append({"t": t, "file": "assets/audio/sfx/pop_soft.mp3", "rel_gain": 1.0, "pitch": 1.0})

    return out


def derive_cues_from_staging(staging: dict) -> list[dict]:
    """Derive SFX cues from build/staging_final.json when sfx_cues.json is absent."""
    cues: list[dict] = []
    for shot in staging.get("shots", []):
        last_crowd_t = -1.0
        for el in shot.get("elements", []):
            role = el.get("role", "")
            m = el.get("motion", {})
            if not isinstance(m, dict):
                continue
            fn = str(m.get("fn", "")).lower()

            if "eyes_pop_t0" in m:
                cues.append({
                    "t": float(m["eyes_pop_t0"]),
                    "file": "assets/audio/sfx/chime_sparkle.mp3",
                    "rel_gain": 1.0,
                    "pitch": 1.0,
                })

            if "crowd_stagger_times" in m and isinstance(m["crowd_stagger_times"], list):
                for idx, ct in enumerate(m["crowd_stagger_times"]):
                    ct = float(ct)
                    if ct - last_crowd_t >= 0.065:
                        cues.append({
                            "t": ct,
                            "file": "assets/audio/sfx/pop_soft.mp3",
                            "rel_gain": 0.55,
                            "pitch": 0.93 + (idx % 5) * 0.035,
                        })
                        last_crowd_t = ct
                continue

            t0 = m.get("t0", m.get("start"))
            if t0 is None:
                continue
            t0 = float(t0)
            if role == "crowd":
                if t0 - last_crowd_t >= 0.065:
                    cues.append({
                        "t": t0,
                        "file": "assets/audio/sfx/pop_soft.mp3",
                        "rel_gain": 0.55,
                        "pitch": 0.93 + (len(cues) % 5) * 0.035,
                    })
                    last_crowd_t = t0
            elif "slide" in fn:
                cues.append({"t": t0, "file": "assets/audio/sfx/whoosh_soft.mp3", "rel_gain": 0.95, "pitch": 1.0})
            elif fn == "floating_heart":
                cues.append({"t": t0, "file": "assets/audio/sfx/chime_sparkle.mp3", "rel_gain": 1.0, "pitch": 1.0})
            elif fn != "idle_bob" and fn != "static":
                cues.append({"t": t0, "file": "assets/audio/sfx/pop_soft.mp3", "rel_gain": 1.0, "pitch": 1.0})

        for g in shot.get("graphics", []):
            m = g.get("motion", {}) if isinstance(g.get("motion"), dict) else {}
            t0 = m.get("t0", m.get("start", g.get("t0", g.get("start"))))
            if t0 is None:
                continue
            t0 = float(t0)
            gtype = str(g.get("type", "")).lower()
            gtext = str(g.get("text", "")).lower()
            if "stamp" in gtype:
                cues.append({"t": t0, "file": "assets/audio/sfx/stamp_thud.mp3", "rel_gain": 1.15, "pitch": 1.0})
            elif "question" in gtype or "?" in gtext:
                cues.append({"t": t0, "file": "assets/audio/sfx/pop_question.mp3", "rel_gain": 1.05, "pitch": 1.0})
            elif "red_x" in gtype or "alert" in gtype:
                cues.append({"t": t0, "file": "assets/audio/sfx/alert_bloop.mp3", "rel_gain": 1.0, "pitch": 1.0})
            elif "chalk" in gtype:
                cues.append({"t": t0, "file": "assets/audio/sfx/chalk_scratch.mp3", "rel_gain": 1.0, "pitch": 1.0})
            elif "counter" in gtype or m.get("fn") == "counter_value":
                for i in range(6):
                    cues.append({
                        "t": t0 + i * 0.075,
                        "file": "assets/audio/sfx/ticker_click.mp3",
                        "rel_gain": 0.65,
                        "pitch": 0.98 + (i % 3) * 0.02,
                    })
            else:
                cues.append({"t": t0, "file": "assets/audio/sfx/pop_bubble.mp3", "rel_gain": 0.95, "pitch": 1.0})

    cues.sort(key=lambda c: c["t"])
    return cues


def main() -> None:
    t_start = time.perf_counter()
    out_dir = ROOT / "build" / "audio"
    out_dir.mkdir(parents=True, exist_ok=True)

    # 1. Load voiceover (full level)
    voice_raw = decode_audio(ROOT / "script" / "voice" / "voiceover.mp3")
    voice = np.zeros((TOTAL_SAMPLES, CHANNELS), dtype=np.float32)
    n_copy = min(len(voice_raw), TOTAL_SAMPLES)
    voice[:n_copy] = voice_raw[:n_copy]
    voice_act_rms = active_rms(voice, threshold_ratio=0.05)

    # 2. Load & loop/trim music to the video length at x0.38 of voice level, ducked under speech, 0.5 s fade-out
    music_raw = decode_audio(KIT / "assets" / "audio" / "music" / "01_opalescent.mp3")
    if len(music_raw) < TOTAL_SAMPLES:
        reps = (TOTAL_SAMPLES // len(music_raw)) + 1
        music = np.tile(music_raw, (reps, 1))[:TOTAL_SAMPLES].copy()
    else:
        music = music_raw[:TOTAL_SAMPLES].copy()

    music_rms = float(np.sqrt(np.mean(music ** 2)))
    music_base_gain = (voice_act_rms / max(music_rms, 1e-9)) * MUSIC_RATIO
    duck_env = compute_ducking_envelope(voice)
    music *= music_base_gain * duck_env

    # 0.5 s fade-out at the end
    fade_len = int(round(0.5 * SR))
    music[-fade_len:] *= np.linspace(1.0, 0.0, fade_len, dtype=np.float32)[:, None]

    # 3. Load cues
    sfx_cues_path = ROOT / "build" / "sfx_cues.json"
    staging_path = ROOT / "build" / "staging_final.json"
    if sfx_cues_path.exists():
        cue_source = "sfx_cues.json"
        raw_cues = json.loads(sfx_cues_path.read_text(encoding="utf-8"))
        placed_cues: list[dict] = []
        for c in raw_cues:
            placed_cues.extend(map_cue_from_sfx_cues(c))
    else:
        cue_source = "staging_final.json"
        staging = json.loads(staging_path.read_text(encoding="utf-8"))
        placed_cues = derive_cues_from_staging(staging)

    # Deduplicate/assign slight pitch variation to consecutive identical pops
    pop_idx = 0
    for c in placed_cues:
        if c["file"].endswith("pop_soft.mp3") and abs(c["pitch"] - 1.0) < 1e-4:
            c["pitch"] = 0.94 + (pop_idx % 5) * 0.03
            pop_idx += 1

    # 4. Decode and normalize each referenced SFX (licence-checked)
    sfx_cache: dict[str, tuple[np.ndarray, float]] = {}
    for c in placed_cues:
        rel_path = c["file"]
        if rel_path not in LICENCES:
            raise RuntimeError(f"Unlicensed SFX file blocked: {rel_path}")
        if rel_path not in sfx_cache:
            arr = trim_sfx(decode_audio(KIT / rel_path))
            sfx_rms = active_rms(arr, threshold_ratio=0.05)
            sfx_cache[rel_path] = (arr, sfx_rms)

    # 5. Render SFX track on exact event samples
    sfx_bus = np.zeros((TOTAL_SAMPLES, CHANNELS), dtype=np.float32)
    cues_used: list[dict] = []

    for c in placed_cues:
        t = float(c["t"])
        sample_idx = int(round(t * SR))
        if sample_idx < 0 or sample_idx >= TOTAL_SAMPLES:
            continue
        arr, sfx_rms = sfx_cache[c["file"]]
        snd = pitch_shift_resample(arr, float(c.get("pitch", 1.0)))
        gain = (voice_act_rms / max(sfx_rms, 1e-9)) * SFX_RATIO * float(c.get("rel_gain", 1.0))
        end_idx = min(TOTAL_SAMPLES, sample_idx + len(snd))
        seg_len = end_idx - sample_idx
        if seg_len > 0:
            sfx_bus[sample_idx:end_idx] += snd[:seg_len] * gain
            cues_used.append({
                "time": round(sample_idx / SR, 4),
                "file": c["file"],
                "gain": round(float(gain), 5),
            })

    # 6. Sum mix and ensure peak < -1 dBFS
    mix = voice + music + sfx_bus
    peak_lin = float(np.max(np.abs(mix)))
    if peak_lin > PEAK_CEIL_LIN:
        # Soft-limit only samples above threshold? Better: check if global scale or soft clip
        # Gentle tanh soft-clipper above -2 dBFS ceiling to preserve voice level
        thresh = 10.0 ** (-2.0 / 20.0)
        over = np.abs(mix) > thresh
        if np.any(over):
            headroom = PEAK_CEIL_LIN - thresh
            mix = np.where(
                over,
                np.sign(mix) * (thresh + headroom * np.tanh((np.abs(mix) - thresh) / headroom)),
                mix,
            )

    # 7. Write 16-bit 48 kHz stereo WAV
    pcm = np.clip(mix * 32767.0, -32768.0, 32767.0).astype(np.int16)
    wav_path = out_dir / "mix.wav"
    with wave.open(str(wav_path), "wb") as wf:
        wf.setnchannels(CHANNELS)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())

    # 8. Write cues_used.json
    cues_used_path = out_dir / "cues_used.json"
    cues_used_path.write_text(json.dumps(cues_used, indent=2), encoding="utf-8")

    # 9. Compute diagnostics
    v_rms = float(np.sqrt(np.mean(voice ** 2)))
    v_pk = float(np.max(np.abs(voice)))
    m_rms = float(np.sqrt(np.mean(music ** 2)))
    m_pk = float(np.max(np.abs(music)))
    s_rms = float(np.sqrt(np.mean(sfx_bus ** 2)))
    s_pk = float(np.max(np.abs(sfx_bus)))
    mix_rms = float(np.sqrt(np.mean(mix ** 2)))
    mix_pk = float(np.max(np.abs(mix)))

    # 5 busiest seconds by SFX cue count and SFX RMS
    sec_counts = [0] * int(np.ceil(DURATION_S))
    for cu in cues_used:
        sec_idx = min(len(sec_counts) - 1, int(cu["time"]))
        sec_counts[sec_idx] += 1
    sec_stats = []
    for sec in range(len(sec_counts)):
        i0 = sec * SR
        i1 = min(TOTAL_SAMPLES, (sec + 1) * SR)
        sr_rms = float(np.sqrt(np.mean(sfx_bus[i0:i1] ** 2)))
        vr_rms = float(np.sqrt(np.mean(voice[i0:i1] ** 2)))
        sec_stats.append((sec_counts[sec], sr_rms, vr_rms, sec))
    sec_stats.sort(key=lambda x: (x[0], x[1]), reverse=True)

    used_files = sorted({"assets/audio/music/01_opalescent.mp3"} | {cu["file"] for cu in cues_used})
    elapsed = time.perf_counter() - t_start

    print(f"Cue source used: {cue_source}")
    print(f"Number of cues placed: {len(cues_used)}")
    print(f"Levels -> Voice: RMS {db(v_rms):.1f} dBFS (active {db(voice_act_rms):.1f}), Peak {db(v_pk):.1f} dBFS")
    print(f"Levels -> Music (x{MUSIC_RATIO}): RMS {db(m_rms):.1f} dBFS, Peak {db(m_pk):.1f} dBFS")
    print(f"Levels -> SFX (x{SFX_RATIO}): RMS {db(s_rms):.1f} dBFS, Peak {db(s_pk):.1f} dBFS")
    print(f"Loudness -> Voice-only RMS: {db(v_rms):.1f} dBFS | Full mix RMS: {db(mix_rms):.1f} dBFS (Peak: {db(mix_pk):.1f} dBFS)")
    print("5 busiest seconds:")
    for cnt, s_sec_rms, v_sec_rms, sec in sec_stats[:5]:
        print(f"  t={sec:2d}-{sec+1:2d}s: {cnt:2d} cues | SFX RMS {db(s_sec_rms):6.1f} dBFS | Voice RMS {db(v_sec_rms):6.1f} dBFS")
    print("Licences:")
    for uf in used_files:
        print(f"  {uf}: {LICENCES[uf]}")
    print(f"Wrote {wav_path} and {cues_used_path} in {elapsed:.2f} s")


if __name__ == "__main__":
    main()
