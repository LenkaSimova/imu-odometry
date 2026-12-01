"""Raw calibrated signals of both boots in both experiments."""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from zupt import io
from zupt.plots import AXES, COLORS, GRID, INK, MUTED, use_style
from zupt.segments import ZOOM_START

OUT = Path(__file__).resolve().parents[1] / "results" / "e01"


ZOOM_LEN = 4.0  # s


def plot_recording(rec: io.Recording, t0: float = 0.0, t1: float = np.inf, title: str = "") -> plt.Figure:
    sel = (rec.t >= t0) & (rec.t <= t1)
    t = rec.t[sel]
    fig, axs = plt.subplots(4, 1, figsize=(14, 9), sharex=True, constrained_layout=True)
    side = "left" if rec.side == "L" else "right"
    fig.suptitle(f"{rec.name} – {side} boot (boot frame){title}", color=INK)

    panels = [
        (rec.acc[sel], "acc [m/s²]"),
        (np.rad2deg(rec.gyr[sel]), "gyro [°/s]"),
        (rec.mag[sel], "mag [raw]"),
    ]
    for ax, (data, label) in zip(axs, panels):
        for k in range(3):
            ax.plot(t, data[:, k], color=COLORS[k], label=AXES[k])
        ax.set_ylabel(label)
    axs[0].legend(loc="lower right", bbox_to_anchor=(1, 1), ncols=3)

    ax = axs[3]
    ax.plot(t, np.rad2deg(np.linalg.norm(rec.gyr[sel], axis=1)), color=COLORS[0], label="|ω|")
    ax.fill_between(t, 0, 1, where=rec.det[sel] > 0, transform=ax.get_xaxis_transform(),
                    color=GRID, step="mid", label="teacher's detector = 1 (unvalidated)")
    ax.set_ylabel("|ω| [°/s]")
    ax.set_xlabel("t [s]")
    ax.legend(loc="lower right", bbox_to_anchor=(1, 1), ncols=2)

    for t_gap in t[rec.gap[sel]]:
        for ax in axs:
            ax.axvline(t_gap, color=MUTED, linestyle=":", linewidth=1)
    return fig


def main() -> None:
    use_style()
    OUT.mkdir(parents=True, exist_ok=True)
    for name in ("chodba", "schody"):
        for side in ("L", "P"):
            rec = io.load(name, side)
            fig = plot_recording(rec)
            path = OUT / f"{name}-{side}.png"
            fig.savefig(path, dpi=130)
            plt.close(fig)
            print(f"{path.relative_to(OUT.parents[1])}: {len(rec.t)} samples, "
                  f"{rec.t[-1]:.1f} s, {rec.gap.sum()} gaps")

            for label, t0 in ZOOM_START[name].items():
                fig = plot_recording(rec, t0, t0 + ZOOM_LEN, f" – {label}")
                fig.savefig(OUT / f"{name}-{side}-{label.replace(' ', '-')}.png", dpi=130)
                plt.close(fig)


if __name__ == "__main__":
    main()
