"""Motion curves library matched to ref/reference.mp4 (30 fps).

Pure functions of time `t` (seconds) with zero rendering/PIL/numpy dependencies.
Designed to be imported directly by the compositor.
"""

from __future__ import annotations

import math
from typing import Sequence, Tuple


def clamp01(x: float) -> float:
    """Clamp float to [0.0, 1.0]."""
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    return x


def ease_out_cubic(u: float) -> float:
    """Cubic ease-out: fast start, smooth deceleration."""
    u = clamp01(u)
    inv = 1.0 - u
    return 1.0 - inv * inv * inv


def ease_in_quad(u: float) -> float:
    """Quadratic ease-in: gravity-like acceleration."""
    u = clamp01(u)
    return u * u


def ease_in_out_cubic(u: float) -> float:
    """Symmetric cubic ease-in-out (matches reference 2D pan/arc)."""
    u = clamp01(u)
    if u < 0.5:
        return 4.0 * u * u * u
    inv = -2.0 * u + 2.0
    return 1.0 - (inv * inv * inv) * 0.5


def pop_scale(
    t: float,
    t0: float,
    duration: float = 0.20,
    overshoot: float = 1.22,
) -> float:
    """Pop-in with overshoot for badges, tags, eggs, and animals.

    Measured in ref: 0% -> ~118-129% at ~55% duration -> 100% at t0 + duration.
    Returns 0.0 before t0, 1.0 after t0 + duration.
    """
    if t < t0:
        return 0.0
    if duration <= 0.0 or t >= t0 + duration:
        return 1.0
    u = (t - t0) / duration
    peak_u = 0.55
    if u <= peak_u:
        # Fast rise to overshoot
        return overshoot * ease_out_cubic(u / peak_u)
    # Settle from overshoot -> 1.0 with slight damped ease
    v = (u - peak_u) / (1.0 - peak_u)
    return overshoot + (1.0 - overshoot) * ease_in_out_cubic(v)


def caption_pop(
    t: float,
    t0: float,
    duration: float = 0.10,
    start_scale: float = 1.14,
) -> float:
    """Snappy word caption pop (114% -> 100% over ~3 frames / 0.10 s).

    Returns 0.0 before t0, 1.0 after t0 + duration.
    """
    if t < t0:
        return 0.0
    if duration <= 0.0 or t >= t0 + duration:
        return 1.0
    u = (t - t0) / duration
    return start_scale + (1.0 - start_scale) * ease_out_cubic(u)


def crowd_stagger_times(
    n: int,
    t0: float,
    stagger: float = 0.05,
) -> list[float]:
    """Return `n` staggered start times for crowd cascade pop-ins."""
    return [t0 + i * stagger for i in range(max(0, n))]


def slide_in(
    t: float,
    t0: float,
    duration: float = 0.33,
    p0: Tuple[float, float] = (-400.0, 0.0),
    p1: Tuple[float, float] = (0.0, 0.0),
) -> Tuple[float, float]:
    """Ease-out 2D translation from offscreen `p0` to `p1`."""
    if t <= t0:
        return p0
    if duration <= 0.0 or t >= t0 + duration:
        return p1
    e = ease_out_cubic((t - t0) / duration)
    return (
        p0[0] + (p1[0] - p0[0]) * e,
        p0[1] + (p1[1] - p0[1]) * e,
    )


def arc_point(
    t: float,
    t0: float,
    t1: float,
    p0: Tuple[float, float],
    p1: Tuple[float, float],
    height: float = 120.0,
) -> Tuple[float, float]:
    """Quadratic Bezier arc point (x, y) from p0 to p1 with upward apex `height`."""
    if t <= t0:
        return p0
    if t1 <= t0 or t >= t1:
        return p1
    u = ease_in_out_cubic((t - t0) / (t1 - t0))
    # Control point above midpoint (negative Y is up in image coords)
    cx = 0.5 * (p0[0] + p1[0])
    cy = 0.5 * (p0[1] + p1[1]) - height
    inv = 1.0 - u
    x = inv * inv * p0[0] + 2.0 * inv * u * cx + u * u * p1[0]
    y = inv * inv * p0[1] + 2.0 * inv * u * cy + u * u * p1[1]
    return (x, y)


def arc_trail_progress(t: float, t0: float, t1: float) -> float:
    """Progress [0.0, 1.0] for drawing the dashed trail behind `arc_point`."""
    if t <= t0:
        return 0.0
    if t1 <= t0 or t >= t1:
        return 1.0
    return ease_in_out_cubic((t - t0) / (t1 - t0))


def counter_value(
    t: float,
    t0: float,
    t1: float,
    start_val: int,
    end_val: int,
) -> int:
    """Ease-out integer roll-up from `start_val` to `end_val`."""
    if t <= t0:
        return int(start_val)
    if t1 <= t0 or t >= t1:
        return int(end_val)
    e = ease_out_cubic((t - t0) / (t1 - t0))
    return int(round(start_val + (end_val - start_val) * e))


def stamp_slam(
    t: float,
    t0: float,
    drop_dur: float = 0.25,
    hold_dur: float = 0.12,
    lift_dur: float = 0.18,
    start_pos: Tuple[float, float] = (-180.0, -420.0),
    target_pos: Tuple[float, float] = (0.0, 0.0),
    shake_amp: float = 16.0,
) -> dict:
    """Stamp slam: accelerating drop -> squash + camera shake on impact -> lift-off.

    Returns dict with keys: x, y, scale_x, scale_y, angle_deg, shake_x, shake_y,
    impact_alpha (0..1 for radial impact burst), visible (bool).
    """
    t_impact = t0 + drop_dur
    t_lift = t_impact + hold_dur
    t_end = t_lift + lift_dur

    if t < t0 or t > t_end:
        return {
            "x": start_pos[0],
            "y": start_pos[1],
            "scale_x": 1.0,
            "scale_y": 1.0,
            "angle_deg": -12.0,
            "shake_x": 0.0,
            "shake_y": 0.0,
            "impact_alpha": 0.0,
            "visible": False,
        }

    if t < t_impact:
        u = (t - t0) / max(drop_dur, 1e-6)
        e = ease_in_quad(u)
        x = start_pos[0] + (target_pos[0] - start_pos[0]) * e
        y = start_pos[1] + (target_pos[1] - start_pos[1]) * e
        return {
            "x": x,
            "y": y,
            "scale_x": 1.0,
            "scale_y": 1.0,
            "angle_deg": -10.0 * (1.0 - e),
            "shake_x": 0.0,
            "shake_y": 0.0,
            "impact_alpha": 0.0,
            "visible": True,
        }

    if t < t_lift:
        u = (t - t_impact) / max(hold_dur, 1e-6)
        # Squash at impact then recover
        squash = math.exp(-6.0 * u)
        scale_x = 1.0 + 0.14 * squash
        scale_y = 1.0 - 0.14 * squash
        # High-freq damped camera shake
        shake_x = shake_amp * squash * math.sin(u * math.pi * 5.0)
        shake_y = shake_amp * squash * math.cos(u * math.pi * 4.0)
        impact_alpha = max(0.0, 1.0 - u * 1.2)
        return {
            "x": target_pos[0],
            "y": target_pos[1],
            "scale_x": scale_x,
            "scale_y": scale_y,
            "angle_deg": 0.0,
            "shake_x": shake_x,
            "shake_y": shake_y,
            "impact_alpha": impact_alpha,
            "visible": True,
        }

    # Lift back up-left
    u = (t - t_lift) / max(lift_dur, 1e-6)
    e = ease_in_quad(u)
    x = target_pos[0] + (start_pos[0] - target_pos[0]) * e
    y = target_pos[1] + (start_pos[1] - target_pos[1]) * e
    return {
        "x": x,
        "y": y,
        "scale_x": 1.0,
        "scale_y": 1.0,
        "angle_deg": -14.0 * e,
        "shake_x": 0.0,
        "shake_y": 0.0,
        "impact_alpha": 0.0,
        "visible": True,
    }


def hop_offset(
    t: float,
    t0: float = 0.0,
    speed: float = 3.2,
    hop_height: float = 22.0,
    tilt_deg: float = 7.0,
) -> Tuple[float, float, float]:
    """2D walk/hop cycle returning (dx, dy, angle_deg).

    `dy` is negative (upward) on each hop; `angle_deg` alternates left/right.
    """
    if t < t0:
        return (0.0, 0.0, 0.0)
    phase = (t - t0) * speed * math.pi
    dy = -hop_height * abs(math.sin(phase))
    angle = tilt_deg * math.sin(phase)
    dx = 0.0
    return (dx, dy, angle)


def lunge_offset(
    t: float,
    t0: float = 0.0,
    period: float = 0.36,
    forward_px: float = 24.0,
    tilt_deg: float = 8.0,
) -> Tuple[float, float, float]:
    """Comedic forward rock/lunge loop (like Diego at the fence), returning (dx, dy, angle_deg)."""
    if t < t0 or period <= 0.0:
        return (0.0, 0.0, 0.0)
    u = ((t - t0) % period) / period
    # Sharp forward thrust, quick recoil
    wave = 0.5 * (1.0 - math.cos(2.0 * math.pi * u))
    thrust = wave ** 1.5
    dx = forward_px * thrust
    dy = -0.35 * forward_px * math.sin(math.pi * u)
    angle = tilt_deg * thrust
    return (dx, dy, angle)


def idle_bob(
    t: float,
    t0: float = 0.0,
    freq: float = 1.6,
    amp_y: float = 4.5,
    amp_scale: float = 0.018,
) -> Tuple[float, float, float]:
    """Subtle idle breathing/bob returning (dy, scale_x, scale_y)."""
    s = math.sin(2.0 * math.pi * freq * max(0.0, t - t0))
    dy = amp_y * s
    scale_y = 1.0 + amp_scale * s
    scale_x = 1.0 - 0.5 * amp_scale * s
    return (dy, scale_x, scale_y)


def eye_state(
    t: float,
    blink_times: Sequence[float] = (),
    blink_dur: float = 0.14,
    look_keyframes: Sequence[Tuple[float, float, float]] = (),
    droop: float = 0.0,
) -> Tuple[float, float, float]:
    """Cartoon eye animation returning (open_ratio, pupil_dx, pupil_dy).

    - `open_ratio`: 1.0 = fully open, ~0.08 = closed blink, reduced by `droop` (0..1).
    - `pupil_dx`, `pupil_dy`: normalized offset in [-1.0, 1.0] relative to max pupil travel.
    - `look_keyframes`: sequence of (time, dx, dy) stepped/smoothed with fast 0.08s ease.
    """
    open_ratio = max(0.08, 1.0 - clamp01(droop))
    for bt in blink_times:
        if bt <= t <= bt + blink_dur:
            u = (t - bt) / blink_dur
            # Down fast, open fast
            blink_val = abs(2.0 * u - 1.0)
            open_ratio = min(open_ratio, 0.08 + (1.0 - 0.08) * blink_val)

    pdx, pdy = 0.0, 0.0
    if look_keyframes:
        prev_t, prev_x, prev_y = look_keyframes[0]
        if t <= prev_t:
            pdx, pdy = prev_x, prev_y
        else:
            pdx, pdy = prev_x, prev_y
            for kf_t, kf_x, kf_y in look_keyframes[1:]:
                if t < kf_t:
                    break
                dt = t - kf_t
                trans = 0.08
                if dt < trans:
                    e = ease_out_cubic(dt / trans)
                    pdx = prev_x + (kf_x - prev_x) * e
                    pdy = prev_y + (kf_y - prev_y) * e
                else:
                    pdx, pdy = kf_x, kf_y
                prev_x, prev_y = kf_x, kf_y

    return (open_ratio, pdx, pdy)


def floating_heart(
    t: float,
    t0: float,
    duration: float = 0.75,
    rise_px: float = 130.0,
    sway_px: float = 16.0,
    freq: float = 1.6,
) -> Tuple[float, float, float, float]:
    """Floating pink heart returning (dx, dy, scale, alpha).

    Drifts upward, sways horizontally in a sine wave, pops in, and fades out.
    """
    if t < t0 or t > t0 + duration or duration <= 0.0:
        return (0.0, 0.0, 0.0, 0.0)
    u = (t - t0) / duration
    dy = -rise_px * ease_out_cubic(u)
    dx = sway_px * math.sin(2.0 * math.pi * freq * (t - t0))
    scale = pop_scale(t, t0, duration=min(0.15, duration * 0.25), overshoot=1.2)
    alpha = 1.0 if u < 0.65 else clamp01(1.0 - (u - 0.65) / 0.35)
    return (dx, dy, scale, alpha)


def camera_2d(
    t: float,
    t0: float,
    duration: float = 0.45,
    zoom0: float = 1.0,
    zoom1: float = 1.25,
    pan0: Tuple[float, float] = (0.0, 0.0),
    pan1: Tuple[float, float] = (0.0, 0.0),
    mode: str = "ease_out",
) -> Tuple[float, float, float]:
    """Quick 2D zoom/pan cut returning (zoom, pan_x, pan_y).

    `mode='ease_out'` matches quick zoom-in/out cuts (~0.33-0.42 s).
    `mode='ease_in_out'` matches horizontal pans (~0.45-0.50 s).
    """
    if t <= t0:
        return (zoom0, pan0[0], pan0[1])
    if duration <= 0.0 or t >= t0 + duration:
        return (zoom1, pan1[0], pan1[1])
    u = (t - t0) / duration
    e = ease_in_out_cubic(u) if mode == "ease_in_out" else ease_out_cubic(u)
    return (
        zoom0 + (zoom1 - zoom0) * e,
        pan0[0] + (pan1[0] - pan0[0]) * e,
        pan0[1] + (pan1[1] - pan0[1]) * e,
    )


def marker_pop(
    t: float,
    t0: float,
    duration: float = 0.14,
    slam_scale: float = 1.65,
) -> float:
    """Red X / ? slam-pop: starts oversized (165%) -> 94% -> 100% over ~4 frames."""
    if t < t0:
        return 0.0
    if duration <= 0.0 or t >= t0 + duration:
        return 1.0
    u = (t - t0) / duration
    if u < 0.60:
        v = u / 0.60
        return slam_scale + (0.94 - slam_scale) * ease_out_cubic(v)
    v = (u - 0.60) / 0.40
    return 0.94 + (1.0 - 0.94) * ease_in_out_cubic(v)


def gravity_fall(
    t: float,
    t0: float,
    duration: float = 0.55,
    drop_px: float = 700.0,
    spin_deg: float = 140.0,
) -> Tuple[float, float]:
    """Accelerating fall with rotation, returning (dy, angle_deg)."""
    if t <= t0:
        return (0.0, 0.0)
    u = clamp01((t - t0) / max(duration, 1e-6))
    e = ease_in_quad(u)
    return (drop_px * e, spin_deg * e)


def bar_grow(t: float, t0: float, duration: float = 0.65) -> float:
    """Horizontal bar-chart width fraction [0.0, 1.0]."""
    if t <= t0:
        return 0.0
    if duration <= 0.0 or t >= t0 + duration:
        return 1.0
    return ease_out_cubic((t - t0) / duration)


def line_reveal(t: float, t0: float, duration: float = 0.25) -> float:
    """Stroke reveal fraction [0.0, 1.0] for chalk tallies, tree lines, or rulers."""
    if t <= t0:
        return 0.0
    if duration <= 0.0 or t >= t0 + duration:
        return 1.0
    return ease_out_cubic((t - t0) / duration)
