"""Temperature-based pacing for GPU jobs.

Call `tick()` after every frame/step.
    from thermal import Thermal
    th = Thermal()
    for frame in ...:
        render(frame)
        th.tick()
Reads the GPU temperature from nvidia-smi and rests after each step for a share of the time that step took:
  < 60 C   no rest (full speed)         60-65 C  0 -> 0.4 (normal range)
  65-70 C  0.4 -> 1.5                   70-75 C  1.5 -> 4 (nearly paused)
  >= 75 C  stops: raises ThermalStop so the job ends and the user is told.
Only the GPU is read; keep CPU work capped at 2 threads separately.
"""
import subprocess
import time

BANDS = [(60, 0.0), (65, 0.4), (70, 1.5), (75, 4.0)]   # (temp C, rest share of the step's own time)
STOP_AT = 75


class ThermalStop(RuntimeError):
    pass


def gpu_temp():
    """Current GPU temperature in C (first GPU), or None if nvidia-smi can't be read."""
    try:
        out = subprocess.run(["nvidia-smi", "--query-gpu=temperature.gpu", "--format=csv,noheader,nounits"],
                             capture_output=True, text=True, timeout=5).stdout
        return float(out.strip().splitlines()[0])
    except Exception:
        return None


def rest_for(temp):
    """Rest share (0 = none) for a temperature; raises ThermalStop at STOP_AT or above."""
    if temp is None or temp < BANDS[0][0]:
        return 0.0
    if temp >= STOP_AT:
        raise ThermalStop(f"GPU at {temp:.0f} C (limit {STOP_AT} C) - stopped to protect the laptop")
    for (t0, r0), (t1, r1) in zip(BANDS, BANDS[1:]):
        if temp < t1:
            return r0 + (r1 - r0) * (temp - t0) / (t1 - t0)
    return BANDS[-1][1]


class Thermal:
    def __init__(self, read_every=1.0):
        self.t, self.read_every = time.time(), read_every
        self.last_read, self.temp, self.peak, self.rested = 0.0, None, 0.0, 0.0

    def tick(self):
        now = time.time()
        if now - self.last_read >= self.read_every:       # nvidia-smi costs ~50 ms; once a second is plenty
            self.temp, self.last_read = gpu_temp(), now
            if self.temp:
                self.peak = max(self.peak, self.temp)
        rest = (now - self.t) * rest_for(self.temp)
        time.sleep(rest)
        self.rested += rest
        self.t = time.time()

    def summary(self):
        return f"peak GPU {self.peak:.0f} C, rested {self.rested:.1f} s in total"
