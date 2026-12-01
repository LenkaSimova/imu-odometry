"""Offline runner: feeds a recording sample by sample and logs the outputs."""

from dataclasses import dataclass

import numpy as np

from zupt.config import DetectorParams
from zupt.detector import StanceDetector
from zupt.io import Recording


@dataclass
class DetectorLog:
    stance: np.ndarray  # (N,) bool
    gyr_ms: np.ndarray  # (N,)
    acc_ms: np.ndarray  # (N,)
    footfalls: np.ndarray  # indices where stance was entered


def run_detector(rec: Recording, params: DetectorParams) -> DetectorLog:
    det = StanceDetector(params)
    n = len(rec.t)
    stance = np.zeros(n, dtype=bool)
    gyr_ms = np.zeros(n)
    acc_ms = np.zeros(n)

    # plain lists of floats, as the MCU would get them from the sensor
    for i, (gyr, acc) in enumerate(zip(rec.gyr.tolist(), rec.acc.tolist())):
        stance[i] = det.update(gyr, acc)
        gyr_ms[i] = det.gyr_ms
        acc_ms[i] = det.acc_ms

    footfalls = np.flatnonzero(stance[1:] & ~stance[:-1]) + 1
    return DetectorLog(stance, gyr_ms, acc_ms, footfalls)
