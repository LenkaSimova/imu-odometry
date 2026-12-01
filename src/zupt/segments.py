"""Hand-labelled motion segments, for offline evaluation only.

Boundaries were placed in rest periods that both boots share.
Each segment starts and ends with the foot at rest.
"""

# (label, t_start [s], t_end [s])
SEGMENTS = {
    "chodba": [
        ("walk out", 0.0, 81.0),
        ("turn", 81.0, 90.0),
        ("in place", 90.0, 145.0),
        ("walk back", 145.0, 240.0),
    ],
    "schody": [
        ("stairs up", 0.0, 86.0),
        ("slow walk", 86.0, 188.0),
        ("stairs down", 188.0, 270.0),
        ("random walk", 270.0, 385.0),
        ("run", 385.0, 470.0),
    ],
}

# start [s] of a few representative seconds in each segment, for zoomed plots
ZOOM_START = {
    "chodba": {
        "walk out": 20.0,
        "turn": 84.0,
        "in place": 94.0,  # twisting the foot
        "walk back": 160.0,
    },
    "schody": {
        "stairs up": 20.0,
        "slow walk": 120.0,
        "stairs down": 220.0,
        "random walk": 277.0,  # stepping in place before the walk itself
        "run": 410.0,
    },
}
