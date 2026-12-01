"""Algorithm parameters."""

import math
from dataclasses import dataclass


@dataclass
class DetectorParams:
    # smoothing factor of the exponential averages, time constant = 1 / (alpha * fs);
    # 0.5 -> 10 ms, short enough for the ~0.1 s stance when running
    alpha: float = 0.5

    # amplitude hysteresis: enter stance below the low thresholds, leave above the high ones
    gyr_low: float = math.radians(60.0)  # rad/s
    gyr_high: float = math.radians(120.0)  # rad/s
    acc_low: float = 2.0  # m/s^2, deviation of |a| from g
    acc_high: float = 5.0  # m/s^2

    # time hysteresis, in samples (200 Hz): quiet this long before stance is declared (50 ms);
    # leaving stance is immediate, so the velocity is never reset on a moving foot
    min_stance: int = 10
