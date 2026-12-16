"""Offline runner: feeds a recording sample by sample and logs the outputs."""

from dataclasses import dataclass

import numpy as np

from zupt.config import DetectorParams, OdometryParams
from zupt.detector import StanceDetector
from zupt.io import Recording
from zupt.odometry import Odometry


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


@dataclass
class OdometryLog:
    stance: np.ndarray  # (N,) bool
    vel: np.ndarray  # (N, 3) m/s, navigation frame
    pos: np.ndarray  # (N, 3) m
    heading: np.ndarray  # (N,) rad
    gyr_bias: np.ndarray  # (N, 3) rad/s
    distance: np.ndarray  # (N,) m, horizontal path length so far
    footfalls: np.ndarray  # indices where stance was entered
    stride_length: np.ndarray  # (steps,) m, stride that ended at each footfall
    stride_heading: np.ndarray  # (steps,) rad
    stride_height: np.ndarray  # (steps,) m
    zupt_residual: np.ndarray  # (steps,) m/s


def run_odometry(rec: Recording, params: OdometryParams) -> OdometryLog:
    odo = Odometry(params)
    n = len(rec.t)
    stance = np.zeros(n, dtype=bool)
    vel = np.zeros((n, 3))
    pos = np.zeros((n, 3))
    heading = np.zeros(n)
    gyr_bias = np.zeros((n, 3))
    distance = np.zeros(n)
    strides = []

    for i, (gyr, acc) in enumerate(zip(rec.gyr.tolist(), rec.acc.tolist())):
        stance[i] = odo.update(gyr, acc)
        vel[i] = odo.vel
        pos[i] = odo.pos
        heading[i] = odo.heading
        gyr_bias[i] = odo.gyr_bias
        distance[i] = odo.distance
        if i > 0 and stance[i] and not stance[i - 1]:
            strides.append((odo.stride_length, odo.stride_heading, odo.stride_height, odo.zupt_residual))

    footfalls = np.flatnonzero(stance[1:] & ~stance[:-1]) + 1
    strides = np.array(strides).reshape(-1, 4)
    return OdometryLog(stance, vel, pos, heading, gyr_bias, distance, footfalls,
                       strides[:, 0], strides[:, 1], strides[:, 2], strides[:, 3])
