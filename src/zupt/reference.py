"""Offline reference step counter (non-causal, for evaluation only).

Each forward swing of the foot shows up as a positive plateau of the pitch rate
(gyro y, toe rotating up). After a zero-phase low-pass filter it becomes one clean
peak per stride. Twisting the foot on the spot or pivoting during a turn rotates
mainly about z, so it is not counted.
"""

import numpy as np
from scipy.signal import butter, filtfilt, find_peaks

from zupt.io import Recording

CUTOFF = 3.0  # Hz
MIN_PEAK = np.deg2rad(100.0)  # rad/s
MIN_DISTANCE = 0.5  # s, shorter than a running stride (~0.75 s)


def swing_peaks(rec: Recording) -> np.ndarray:
    """Indices of the swing peaks, one per stride."""
    b, a = butter(2, CUTOFF / (rec.fs / 2))
    pitch_rate = filtfilt(b, a, rec.gyr[:, 1])
    peaks, _ = find_peaks(pitch_rate, height=MIN_PEAK, distance=MIN_DISTANCE * rec.fs)
    return peaks
