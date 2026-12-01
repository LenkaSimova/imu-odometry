# imu-odometry

Causal ZUPT stance detection and foot-mounted IMU odometry. Assignment and proposal are in `docs/`.

Put the dataset into `data-boots/` (not versioned), then:

```sh
uv sync
uv run experiments/e01_raw_signals.py   # -> results/e01/
uv run experiments/e02_detector.py      # -> results/e02/
```
