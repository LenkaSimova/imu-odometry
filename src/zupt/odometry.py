"""Causal foot-mounted inertial odometry with zero-velocity updates (ZUPT).

One call of `update` per sample, fixed-size state, plain floats; this is the
part that would run on the MCU.
"""

import math

from zupt.config import OdometryParams
from zupt.detector import G, StanceDetector
from zupt.orientation import (
    cross,
    quat_from_rotation_vector,
    quat_from_tilt,
    quat_heading,
    quat_multiply,
    quat_normalize,
    quat_rotate,
)


class Odometry:
    def __init__(self, params: OdometryParams):
        self.p = params
        self.detector = StanceDetector(params.detector)

        self.q = None  # orientation, boot -> navigation; set from the first sample
        self.vel = (0.0, 0.0, 0.0)  # m/s, navigation frame (x, y horizontal, z down)
        self.pos = (0.0, 0.0, 0.0)  # m
        self.gyr_bias = (0.0, 0.0, 0.0)  # rad/s
        self.distance = 0.0  # m, horizontal path length
        self.was_stance = True

        # the last completed stride, updated at every footfall
        self.stride_start = (0.0, 0.0, 0.0)
        self.stride_length = 0.0  # m, horizontal
        self.stride_heading = 0.0  # rad, direction of the stride
        self.stride_height = 0.0  # m, change of height (positive = up)
        self.zupt_residual = (
            0.0  # m/s, speed that the velocity reset removed at the footfall
        )

    def update(self, gyr, acc) -> bool:
        """Feed one sample (gyro in rad/s, acc in m/s^2, boot frame). Returns True in stance."""
        p = self.p
        dt = p.dt
        stance = self.detector.update(gyr, acc)
        footfall = (
            stance and not self.was_stance
        )  # True on the first sample of a stance phase
        self.was_stance = stance

        # the boot is assumed to start at rest, so the first sample gives its tilt
        if self.q is None:
            self.q = quat_from_tilt(acc)

        # orientation: rotate by the (bias-corrected) angular rate over one sample
        if p.use_bias:
            gyr = (
                gyr[0] - self.gyr_bias[0],
                gyr[1] - self.gyr_bias[1],
                gyr[2] - self.gyr_bias[2],
            )
        dq = quat_from_rotation_vector((gyr[0] * dt, gyr[1] * dt, gyr[2] * dt))
        self.q = quat_normalize(quat_multiply(self.q, dq))

        # acceleration in the navigation frame; the accelerometer measures -g at rest
        f = quat_rotate(self.q, acc)
        a = (f[0], f[1], f[2] + G)

        # velocity and position
        v = self.vel
        self.vel = (v[0] + a[0] * dt, v[1] + a[1] * dt, v[2] + a[2] * dt)
        v = self.vel
        self.pos = (
            self.pos[0] + v[0] * dt,
            self.pos[1] + v[1] * dt,
            self.pos[2] + v[2] * dt,
        )
        self.distance += math.sqrt(v[0] * v[0] + v[1] * v[1]) * dt

        if stance:
            if footfall:
                self._end_stride()
            if p.use_zupt:
                self.vel = (0.0, 0.0, 0.0)
            if p.use_tilt:
                self._correct_tilt(f)
            if p.use_bias:
                self._update_bias(gyr)

        return stance

    def _end_stride(self):
        v = self.vel
        self.zupt_residual = math.sqrt(v[0] * v[0] + v[1] * v[1] + v[2] * v[2])
        dx = self.pos[0] - self.stride_start[0]
        dy = self.pos[1] - self.stride_start[1]
        dz = self.pos[2] - self.stride_start[2]
        self.stride_length = math.sqrt(dx * dx + dy * dy)
        self.stride_heading = math.atan2(dy, dx)
        self.stride_height = -dz
        self.stride_start = self.pos

    def _correct_tilt(self, f):
        # At rest the measured force points straight up, so -f should point along +z (down).
        # The cross product gives the small rotation that would align the two; it has no
        # z component, so the heading is never touched.
        n = math.sqrt(f[0] * f[0] + f[1] * f[1] + f[2] * f[2])
        down = (-f[0] / n, -f[1] / n, -f[2] / n)
        error = cross(down, (0.0, 0.0, 1.0))
        k = self.p.tilt_gain
        dq = quat_from_rotation_vector((k * error[0], k * error[1], k * error[2]))
        self.q = quat_normalize(quat_multiply(dq, self.q))

    def _update_bias(self, gyr_corrected):
        # in stance the foot should not rotate, so whatever the gyro still reads is bias
        b = self.gyr_bias
        k = self.p.bias_alpha
        self.gyr_bias = (
            b[0] + k * gyr_corrected[0],
            b[1] + k * gyr_corrected[1],
            b[2] + k * gyr_corrected[2],
        )

    @property
    def heading(self) -> float:
        return quat_heading(self.q)
