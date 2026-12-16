"""Orientation math with plain floats (maps directly to C on an MCU).

Quaternions are (w, x, y, z) tuples and rotate vectors from the boot frame to the
navigation frame. Both frames are x forward, y right, z down; at rest the
accelerometer reads (0, 0, -g) when the boot is level.
"""

import math


def cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def quat_multiply(a, b):
    aw, ax, ay, az = a
    bw, bx, by, bz = b
    return (
        aw * bw - ax * bx - ay * by - az * bz,
        aw * bx + ax * bw + ay * bz - az * by,
        aw * by - ax * bz + ay * bw + az * bx,
        aw * bz + ax * by - ay * bx + az * bw,
    )


def quat_normalize(q):
    n = math.sqrt(q[0] * q[0] + q[1] * q[1] + q[2] * q[2] + q[3] * q[3])
    return (q[0] / n, q[1] / n, q[2] / n, q[3] / n)


def quat_from_rotation_vector(r):
    """Rotation by angle |r| around the axis r / |r|."""
    angle = math.sqrt(r[0] * r[0] + r[1] * r[1] + r[2] * r[2])
    if angle < 1e-12:
        return (1.0, 0.5 * r[0], 0.5 * r[1], 0.5 * r[2])
    s = math.sin(0.5 * angle) / angle
    return (math.cos(0.5 * angle), s * r[0], s * r[1], s * r[2])


def quat_rotate(q, v):
    """Rotate vector v by quaternion q (boot frame -> navigation frame)."""
    w = q[0]
    u = (q[1], q[2], q[3])
    t = cross(u, v)
    t = (2.0 * t[0], 2.0 * t[1], 2.0 * t[2])
    ut = cross(u, t)
    return (v[0] + w * t[0] + ut[0], v[1] + w * t[1] + ut[1], v[2] + w * t[2] + ut[2])


def quat_from_tilt(acc):
    """Orientation of a boot at rest from its accelerometer reading; heading set to 0."""
    ax, ay, az = acc
    roll = math.atan2(-ay, -az)
    pitch = math.atan2(ax, math.sqrt(ay * ay + az * az))
    q_pitch = (math.cos(0.5 * pitch), 0.0, math.sin(0.5 * pitch), 0.0)
    q_roll = (math.cos(0.5 * roll), math.sin(0.5 * roll), 0.0, 0.0)
    return quat_multiply(q_pitch, q_roll)


def quat_heading(q):
    """Rotation around the vertical axis (yaw), rad."""
    w, x, y, z = q
    return math.atan2(2.0 * (w * z + x * y), 1.0 - 2.0 * (y * y + z * z))
