"""Causal stance (zero-velocity) detector. Processes one sample at a time with a
fixed-size state, so it maps directly to C on an MCU."""

import math

from zupt.config import DetectorParams

G = 9.80665  # m/s^2


class StanceDetector:
    def __init__(self, params: DetectorParams):
        self.p = params

        # smoothed signals
        self.gyr_ms = 0.0  # exponential average of |w|^2, (rad/s)^2
        self.acc_ms = 0.0  # exponential average of (|a| - g)^2, (m/s^2)^2

        # the boot is assumed to start at rest
        self.stance = True
        self.quiet_samples = 0  # consecutive samples below both low thresholds
        self.steps = 0  # footfalls, i.e. swing -> stance transitions

    def update(self, gyr, acc) -> bool:
        """Feed one sample (gyro in rad/s, acc in m/s^2, boot frame). Returns True in stance."""
        p = self.p
        gx, gy, gz = gyr
        ax, ay, az = acc

        w2 = gx * gx + gy * gy + gz * gz

        a_dev = math.sqrt(ax * ax + ay * ay + az * az) - G

        self.gyr_ms += p.alpha * (w2 - self.gyr_ms)
        self.acc_ms += p.alpha * (a_dev * a_dev - self.acc_ms)

        if self.stance:
            # Leave stance on a strong acceleration, or on rotation with at least mild
            # acceleration. Rotation alone (twisting or pivoting the foot on the floor)
            # keeps the stance; a real heel-off always accelerates the heel too.
            rotating = self.gyr_ms > p.gyr_high**2
            accelerating = self.acc_ms > p.acc_low**2
            if self.acc_ms > p.acc_high**2 or (rotating and accelerating):
                self.stance = False
                self.quiet_samples = 0
        else:
            quiet = self.gyr_ms < p.gyr_low**2 and self.acc_ms < p.acc_low**2
            self.quiet_samples = self.quiet_samples + 1 if quiet else 0

            # enter stance only after a long enough quiet period
            if self.quiet_samples >= p.min_stance:
                self.stance = True
                self.steps += 1

        return self.stance
