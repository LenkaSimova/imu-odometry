"""Offline loading of the boot recordings (not part of the MCU algorithm)."""

from dataclasses import dataclass
from pathlib import Path

import numpy as np
from scipy.io import loadmat

FS = 200.0  # Hz
G = 9.80665  # m/s^2, the sensor's unit "g"

DATA_DIR = Path(__file__).resolve().parents[2] / "data-boots"

_SIDES = {"L": ("leva", "L_CAL"), "P": ("prava", "P_CAL")}


@dataclass
class Recording:
    name: str  # "chodba" | "schody"
    side: str  # "L" | "P"
    t: np.ndarray  # (N,) s
    acc: np.ndarray  # (N, 3) m/s^2, boot frame
    gyr: np.ndarray  # (N, 3) rad/s, boot frame
    mag: np.ndarray  # (N, 3) raw magnetometer units, boot frame
    det: np.ndarray  # (N,) teacher's step detector, for comparison only
    gap: np.ndarray  # (N,) bool, an unknown number of samples was lost right before this one

    @property
    def fs(self) -> float:
        return FS


def _read_txt(path: Path) -> tuple[np.ndarray, np.ndarray]:
    """Parse a raw boot log.

    The logs contain Bluetooth module chatter ("ANNA< AT+...", "ANNA> OK"), which
    is interleaved without losing samples, and truncated lines, after which the
    signal jumps, i.e. samples were dropped. The chatter is skipped; truncated lines
    are dropped and the next sample is flagged as following a gap.
    """
    rows, gap = [], []
    pending_gap = False
    for line in path.read_text().splitlines():
        if line.startswith("ANNA"):
            continue
        fields = line.split(",")
        if len(fields) != 10:
            pending_gap = True
            continue
        rows.append([float(x) for x in fields])
        gap.append(pending_gap)
        pending_gap = False
    return np.array(rows), np.array(gap)


def load_calibration(side: str, data_dir: Path = DATA_DIR) -> tuple[np.ndarray, np.ndarray]:
    """Return (R_imu, R_mag): IMU -> boot and magnetometer -> IMU rotations."""
    cal = loadmat(data_dir / f"{_SIDES[side][1]}.mat")
    return cal["IMU"].astype(float), cal["MAG"].astype(float)


def load(name: str, side: str, data_dir: Path = DATA_DIR) -> Recording:
    """Load one boot of one experiment, rotated into the boot frame, in SI units."""
    raw, gap = _read_txt(data_dir / f"{name}-{_SIDES[side][0]}.txt")
    r_imu, r_mag = load_calibration(side, data_dir)

    # v_boot = R @ v_sensor, applied row-wise
    mag = raw[:, 0:3] @ (r_imu @ r_mag).T
    gyr = np.deg2rad(raw[:, 3:6]) @ r_imu.T
    acc = raw[:, 6:9] * G @ r_imu.T

    t = np.arange(len(raw)) / FS
    return Recording(name, side, t, acc, gyr, mag, raw[:, 9], gap)
