# imu-odometry

Causal stance (zero-velocity) detection and ZUPT odometry for an IMU sewn above the heel of a firefighter boot. Python, processed sample by sample with a fixed-size state, so the algorithm maps directly to C on an MCU. Assignment, dataset notes and proposal are in `docs/`.

## Stance detector

- Features: exponential averages of |ω|² and (|a| − g)², time constant ~10 ms.
- Amplitude hysteresis: stance starts below 60 °/s and 2 m/s², ends above 5 m/s², or above 120 °/s together with at least 2 m/s².
- Time hysteresis: stance is declared after 50 ms of quiet; it ends immediately, so the velocity is never reset on a moving foot.
- Rotation alone does not end a stance. A foot twisted on the floor stays in stance, while a real heel-off always accelerates the heel as well.

Footfalls per segment, left / right boot. The reference counts swing peaks of the low-pass filtered pitch rate (offline, non-causal), so it counts forward strides only.

| segment             | detector | reference |
| ------------------- | -------- | --------- |
| corridor, walk out  | 73 / 73  | 73 / 73   |
| corridor, turn      | 3 / 3    | 0 / 0     |
| corridor, in place  | 0 / 1    | 0 / 0     |
| corridor, walk back | 72 / 72  | 72 / 72   |
| stairs up           | 65 / 66  | 65 / 65   |
| slow walk           | 78 / 78  | 78 / 78   |
| stairs down         | 69 / 69  | 68 / 68   |
| random walk         | 89 / 88  | 84 / 83   |
| run                 | 66 / 65  | 66 / 66   |

The extra footfalls in the turn and random walk are mostly real touchdowns without a forward swing (pivot steps, stepping in place).

## Odometry

Orientation is a quaternion integrated from the gyro. The initial tilt comes from the accelerometer, and heading starts at 0. In stance, depending on the scenario, the velocity is reset, pitch and roll are pulled towards the accelerometer, and the gyro bias is estimated.

Corridor (one leg ≈ 120 m), left / right boot:

| scenario            | distance per leg | end point to start |
| ------------------- | ---------------- | ------------------ |
| 1 plain integration | 2–80 km          | 34 / 131 km        |
| 2 ZUPT              | 108 / 110 m      | 83 / 47 m          |
| 3 ZUPT + gyro bias  | 106–110 m        | 9 / 16 m           |

Bias compensation barely changes the distance but fixes the heading drift. Estimating the bias in every stance makes running worse, because the foot rotates during a running stance.

Known issue: in the flat corridor the height drifts by about 0.15 m per stride; the cause is under investigation.

## Data notes

- The raw logs contain Bluetooth module messages, which are skipped, and truncated lines, after which samples are missing. The next sample is flagged as following a gap (2–4 per recording).
- The dataset is not part of the repository.

## Structure

```
src/zupt/    algorithm (detector.py, orientation.py, odometry.py, config.py)
             and offline tools (io.py, segments.py, reference.py, runner.py, plots.py)
experiments/ one script per figure or table
docs/        assignment, dataset notes, proposal
```

## Running

Put the dataset into `data-boots/`, then:

```sh
uv sync
uv run experiments/e01_raw_signals.py   # raw signals -> results/e01/
uv run experiments/e02_detector.py      # step counts and detection plots -> results/e02/
```
