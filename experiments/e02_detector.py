"""Stance detector: step counts per segment and zoomed views of the detection."""

import csv
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from zupt import io
from zupt.config import DetectorParams
from zupt.plots import COLORS, INK, MUTED, STANCE, use_style
from zupt.reference import swing_peaks
from zupt.runner import DetectorLog, run_detector
from zupt.segments import SEGMENTS, ZOOM_START

OUT = Path(__file__).resolve().parents[1] / "results" / "e02"

ZOOM_LEN = 5.0  # s


def count_in(t: np.ndarray, idx: np.ndarray, t0: float, t1: float) -> int:
    return int(((t[idx] >= t0) & (t[idx] < t1)).sum())


def plot_zoom(rec: io.Recording, log: DetectorLog, ref: np.ndarray, params: DetectorParams,
              t0: float, title: str) -> plt.Figure:
    sel = (rec.t >= t0) & (rec.t <= t0 + ZOOM_LEN)
    t = rec.t[sel]
    fig, axs = plt.subplots(3, 1, figsize=(12, 7), sharex=True, constrained_layout=True)
    side = "left" if rec.side == "L" else "right"
    fig.suptitle(f"{rec.name} – {side} boot – {title}", color=INK)

    ax = axs[0]
    ax.plot(t, np.rad2deg(rec.gyr[sel, 1]), color=COLORS[1], label="gyro y (pitch rate)")
    ref_in = ref[sel[ref]]
    ax.plot(rec.t[ref_in], np.rad2deg(rec.gyr[ref_in, 1]), "v", color=INK, markersize=6,
            label="reference swing peak (offline)")
    ax.set_ylabel("[°/s]")

    ax = axs[1]
    ax.plot(t, np.rad2deg(np.sqrt(log.gyr_ms[sel])), color=COLORS[0], label="smoothed |ω|")
    ax.axhline(np.rad2deg(params.gyr_low), color=MUTED, linestyle="--", linewidth=1, label="low / high threshold")
    ax.axhline(np.rad2deg(params.gyr_high), color=MUTED, linestyle="--", linewidth=1)
    ax.set_ylabel("[°/s]")

    ax = axs[2]
    ax.plot(t, np.sqrt(log.acc_ms[sel]), color=COLORS[2], label="smoothed ||a| − g|")
    ax.axhline(params.acc_low, color=MUTED, linestyle="--", linewidth=1, label="low / high threshold")
    ax.axhline(params.acc_high, color=MUTED, linestyle="--", linewidth=1)
    ax.set_ylabel("[m/s²]")
    ax.set_xlabel("t [s]")

    for ax in axs:
        ax.fill_between(t, 0, 1, where=log.stance[sel], transform=ax.get_xaxis_transform(),
                        color=STANCE, step="mid", label="stance (detector)")
        ax.legend(loc="lower right", bbox_to_anchor=(1, 1), ncols=4)
    # the energies have long tails at heel strike, keep the thresholds readable
    axs[1].set_ylim(0, 4 * np.rad2deg(params.gyr_high))
    axs[2].set_ylim(0, 4 * params.acc_high)
    return fig


def main() -> None:
    use_style()
    OUT.mkdir(parents=True, exist_ok=True)
    params = DetectorParams()

    rows = []
    for name in ("chodba", "schody"):
        recs = {side: io.load(name, side) for side in ("L", "P")}
        logs = {side: run_detector(rec, params) for side, rec in recs.items()}
        refs = {side: swing_peaks(rec) for side, rec in recs.items()}

        for label, t0, t1 in SEGMENTS[name]:
            row = {"experiment": name, "segment": label}
            for side, rec in recs.items():
                row[f"det_{side}"] = count_in(rec.t, logs[side].footfalls, t0, t1)
                row[f"ref_{side}"] = count_in(rec.t, refs[side], t0, t1)
            rows.append(row)

        for label, t0 in ZOOM_START[name].items():
            for side, rec in recs.items():
                fig = plot_zoom(rec, logs[side], refs[side], params, t0, label)
                fig.savefig(OUT / f"{name}-{side}-{label.replace(' ', '-')}.png", dpi=130)
                plt.close(fig)

    with open(OUT / "step_counts.csv", "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)

    print(f"{'experiment':10s} {'segment':12s} {'det L':>6s} {'det P':>6s} {'ref L':>6s} {'ref P':>6s}")
    for r in rows:
        print(f"{r['experiment']:10s} {r['segment']:12s} {r['det_L']:6d} {r['det_P']:6d} "
              f"{r['ref_L']:6d} {r['ref_P']:6d}")


if __name__ == "__main__":
    main()
