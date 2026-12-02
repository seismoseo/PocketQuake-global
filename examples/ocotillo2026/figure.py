"""Draw the Ocotillo example map and sections from the downloadable catalog."""
from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REFERENCE = "ci41584152"
NOVEMBER = "ci41580392"


def draw_catalog():
    cat = pd.read_csv(HERE / "ocotillo2026_relocated.csv")
    time = pd.to_datetime(cat.time, format="mixed", utc=True)
    ref = cat.loc[cat.event == REFERENCE].iloc[0]
    dec = time.loc[cat.event == REFERENCE].iloc[0]
    color = np.select([time < pd.Timestamp("2026-11-26", tz="UTC"), time > dec],
                      ["#999999", "#0072B2"], default="#E69F00")
    rel = cat.dtcc_depth_km.notna()
    linked = cat.dtcc_p_observations + cat.dtcc_s_observations > 0

    def position(prefix):
        north = 111.195 * (cat[f"{prefix}_latitude"] - ref.comcat_latitude)
        east = 111.195 * np.cos(np.radians(ref.comcat_latitude)) * (cat[f"{prefix}_longitude"] - ref.comcat_longitude)
        return east.to_numpy(), north.to_numpy(), cat[f"{prefix}_depth_km"].to_numpy()

    def section(xyz, azimuth):
        if azimuth is None:
            return xyz[:2]
        theta = np.radians(azimuth)
        return xyz[0] * np.sin(theta) + xyz[1] * np.cos(theta), xyz[2]

    magnitude_area = 12 + 7 * cat.magnitude**2
    a, b = position("dtcc"), position("comcat")
    fig, axes = plt.subplots(1, 3, figsize=(9.4, 3.7), layout="constrained",
                             gridspec_kw={"width_ratios": [1.2, 1, 1]})
    for ax, azimuth in zip(axes, (None, 130, 220)):
        keep = rel if azimuth is None else linked
        ref_rows = np.ones(len(cat), dtype=bool) if azimuth is None else linked
        x, y = section(a, azimuth)
        bx, by = section(b, azimuth)
        ax.scatter(bx[ref_rows], by[ref_rows], s=magnitude_area[ref_rows], facecolors="none",
                   edgecolors="0.6", lw=.65, label="ComCat", zorder=2)
        for name, col in [("Earlier context", "#999999"), ("November to December", "#E69F00"), ("December after", "#0072B2")]:
            mask = keep & (color == col) & ~cat.event.isin([NOVEMBER, REFERENCE])
            ax.scatter(x[mask], y[mask], s=magnitude_area[mask], c=col, edgecolors="black", lw=.35, label=name, zorder=3)
        for event, name, col in [(NOVEMBER, "Nov 26 ML 3.61", "#E69F00"), (REFERENCE, "Dec 1 ML 3.64", "#D55E00")]:
            mask = keep & cat.event.eq(event)
            ax.scatter(x[mask], y[mask], s=140, marker="*", c=col, edgecolors="black", lw=.5, label=name, zorder=4)
        ax.set_aspect("equal")
        ax.grid(alpha=.17)
        if azimuth is None:
            ax.set(xlabel="East (km)", ylabel="North (km)", title="All catalog events")
        else:
            ax.set(xlabel=f"Toward {azimuth}° (km)", ylabel="Depth (km)" if azimuth == 130 else "",
                   xlim=(-.85, .85), ylim=(13.1, 9.3), title="Waveform-linked events")
    fig.legend(*axes[0].get_legend_handles_labels(), loc="outside upper center", ncol=3, fontsize=7.5, frameon=False)
    return fig


if __name__ == "__main__":
    draw_catalog().savefig(HERE.parents[1] / "docs/images/ocotillo2026.png", dpi=220, bbox_inches="tight")
