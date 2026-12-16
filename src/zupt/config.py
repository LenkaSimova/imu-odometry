"""Algorithm parameters."""

import math
from dataclasses import dataclass, field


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


@dataclass
class OdometryParams:
    detector: DetectorParams = field(default_factory=DetectorParams)
    dt: float = 1.0 / 200.0  # s

    # what is done in stance; the assignment's scenarios are combinations of these
    use_zupt: bool = True  # reset the velocity to zero
    use_tilt: bool = True  # pull pitch and roll towards the accelerometer
    use_bias: bool = True  # estimate the gyro bias and subtract it

    # fraction of the tilt error corrected per stance sample (time constant ~0.1 s)
    tilt_gain: float = 0.05
    # smoothing factor of the bias estimate per stance sample (time constant ~0.5 s)
    bias_alpha: float = 0.01


SCENARIOS = {
    "1 plain integration": OdometryParams(use_zupt=False, use_tilt=False, use_bias=False),
    "2 ZUPT": OdometryParams(use_bias=False),
    "3 ZUPT + gyro bias": OdometryParams(),
}
